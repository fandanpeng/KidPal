"""KidPal 星星积分确定性执行器 — 唯一 writer / 原子写与重算 / 两类幂等 / 目标存储 / keyset 分页
(TaskPackage 261104-k1-points-ledger-core；在同一文件上正式化 K0 最小路径)。

语义权威 = 冻结验收 server/acceptance/test_points_ledger_core.acceptance.py 文件头
FROZEN OFFLINE CONTRACT 节（A 段）——本模块的模块级常量、函数名、参数形状与拒绝语义
逐条对齐该节，偏离即红；K0 冻结件 server/acceptance/test_points_e2e_spike.acceptance.py
（14 断言）保持全绿（add/deduct 既有调用形态零放宽，command_id 为 keyword-only 可选）。

D-10（模型只产薄意图，确定性模块写账）的本包落地：LLM 只发
`control/add_points {points, reason}` / `control/deduct_points {points, reason}`；余额、分录 id、
前后余额、revision、激活目标、游标全部由本模块计算并持久化，模型 API 形状上不存在这些入口。

261128-pfd-cloud-deduct（W1）：负向写入入口 = `deduct_points`（任意金额任意名目、三护栏
= 单笔 ≤ 当前余额 / 事由必填 / 永不扣成负）；旧 `redeem_points`（带目标锁的兑换门）退役
（ADR-021）。

归属边界（K1/K2/K3/K4）：
  - K1（本包）在同一 `points.py` 上正式化单 writer——进程间 `.lock` 文件锁、tmp+os.replace
    原子替换、余额与逐条前后余额全量重算、删除重推、两类幂等、目标配置存储、keyset 分页。
    不另起第二账本、第二余额算法。
  - K2 = 完整积分 UI / 详细账本交互；K3 = 正式 QQ 家长通道（CLI / 稳定 command_id）；
    K4 = 目标配置的 QQ 交互与设备刻度联动。本包只提供执行器面与回执形状。
  - 本模块**零 fastapi / 零 gateway-front 依赖**：纯 stdlib，任何位置可离线导入
    （story.py / schedule.py / display_schema.py 同款先例）。

state 文件形状（本包正式形态；K0 三键形态为其子集，向后兼容）：
    {"revision": int, "balance": int, "entries": [<六键分录>, ...]
     [, "targets": [<四键自定义目标>, ...]      # 仅当存在自定义目标时落盘
      , "active_target": "<目标 id>"            # 仅当非出厂默认时落盘
      , "preset_points": {"<预置 id>": int}    # 仅当存在预置分值覆盖时落盘
      , "receipts": {"<command_id>": <六键分录>        # add / deduct 的传输幂等回执
                     "delete:<command_id>": {"id", "deleted": True,
                                             "revision", "balance"}}]}  # delete 回执
`preset_points` = 「代码内出厂种子 + state 内稀疏覆盖」的覆盖族：键 = 预置 id、值 = 该预置项
的生效分值；缺席即按 PRESET_TARGETS 的种子解释（零迁移），出厂态绝不落该键（arch §5.4 / ADR-020）。
`entries` 恒为 (occurred_at, id) 时间倒序；`balance` 恒等于全部 delta 之和
（read_state 从分录重算，不信任磁盘上的 balance 副本）；逐条 balance_before/
balance_after 由写入路径按**时间序**全量重算（删除亦然，允许负余额 —— OQ-1）。
`receipts` 两族共表、键前缀隔离：add/deduct 走裸 command_id，delete 走
`delete:<command_id>`——`_replay_receipt`（只看裸键）永远看不到删除回执，反之
本模块读删除回执时也校验 `deleted` 键在场，两族不串味。
"""

from __future__ import annotations

import base64
import contextlib
import json
import logging
import os
import re
import sys
import threading
import unicodedata
import uuid
from datetime import datetime, timedelta, timezone

# 进程间文件锁：POSIX = fcntl.flock，Windows = msvcrt.locking（stdlib，无第三方位依赖）。
try:  # pragma: no cover — 平台分支
    import fcntl
except ImportError:  # pragma: no cover — Windows
    fcntl = None
try:  # pragma: no cover — 平台分支
    import msvcrt
except ImportError:  # pragma: no cover — POSIX
    msvcrt = None

log = logging.getLogger("kidpal-gateway.points")

# --------------------------------------------------------------------------- #
# 冻结常量（FROZEN OFFLINE CONTRACT A 段；K1 正式化面）                          #
# --------------------------------------------------------------------------- #

# 短窗语义去重窗口（S-F6.3-AC5：起步 10 分钟；真机调优定数后由后续包回填）。
DEDUP_WINDOW_SECONDS = 600

# 四预置奖励场景（requirements S-F6.5-AC1；形态与分值单源 = 本元组，arch §5.4 数据行与尾段
# + ADR-020：预置项的名称/场景美术/数量由代码内种子拥有且不可改不可删，分值 = 种子被 state
# 稀疏覆盖逐项替换。id 命名沿契约 §1.3⑦ 示例 "preset-playground" 的 preset-* 形态扩展冻结）。
PRESET_TARGETS = (
    {"id": "preset-choco", "name": "巧克力", "points": 20, "asset": "sc-choco"},
    {"id": "preset-movie", "name": "看电影", "points": 30, "asset": "sc-movie"},
    {"id": "preset-playground", "name": "游乐场", "points": 100, "asset": "sc-wheel"},
    {"id": "preset-gift", "name": "礼物", "points": 50, "asset": "sc-gift"},
)

# 出厂激活目标 = 从种子表按 id 取游乐场一项派生（消除第二份分值字面，PPC-E3）。形状与符号冻结
# （K0 冻结件依赖）；值 = 代码内出厂种子（本批 = 游乐场 100），生效值 = 种子被 state 稀疏覆盖
# 逐项替换后的结果（arch §5.4 / ADR-020）。dict(...) 复制不可省——否则本常量与 PRESET_TARGETS
# 中的同一项共享同一可变对象；按 id 查找不可改成位置索引（预置序被重排时 import 期
# StopIteration 硬失败，fail-loud 免费拿到）。
DEFAULT_TARGET = dict(
    next(t for t in PRESET_TARGETS if t["id"] == "preset-playground"))

# 自定义目标边界（OQ-3：5–200 正整数，含端点）与通用标记图（契约 §1.3⑦ asset 闭集）。
CUSTOM_TARGET_MIN_POINTS = 5
CUSTOM_TARGET_MAX_POINTS = 200
CUSTOM_TARGET_ASSET = "sc-flag"

# state 文件路径 env 名单源（front_app.POINTS_STATE_PATH 与 CLI 共用同一个名字）。
POINTS_STATE_ENV = "KIDPAL_POINTS_STATE"

# points_home.recent 时间倒序最多三条（契约 §1.3⑦）。
HOME_RECENT_MAX = 3

# 分页 limit 允许区间（契约 §四 kidpal_points_page：缺省 6、允许 1–50）。
PAGE_LIMIT_DEFAULT = 6
PAGE_LIMIT_MIN = 1
PAGE_LIMIT_MAX = 50

# QQ 家长通道 recent 回执行数（261104-k3；缺省 5、区间与分页同一把尺 1–50）。
RECENT_LIMIT_DEFAULT = 5

# 分录六键统一形状（契约 §1.3⑦⑧ 共用；写盘/校验/形状自检同一处单源）。
ENTRY_KEYS = frozenset(
    {"id", "delta", "reason", "occurred_at", "balance_before", "balance_after"})
# 目标四键统一形状（契约 §1.3⑦ target 形状）。
TARGET_KEYS = ("id", "name", "points", "asset")

# 进程内串行化（跨进程互斥另由 state 同目录 `.lock` 文件锁承载——两层都在，见 _critical）。
_STATE_LOCK = threading.Lock()

_CLI_INT_RE = re.compile(r"^[0-9]+$")
# 分录 id 形状（执行器生成 = "pt_" + uuid4().hex；QQ 通道回执的稳定定位把据此校验）。
_POINT_ENTRY_ID_RE = re.compile(r"^pt_[0-9a-f]+$")


# --------------------------------------------------------------------------- #
# 宠物状态 / 五件商品 / 购买 / 故事加分（261214-pet-k1a-cloud；ADR-023；契约
# §1.3⑥ data.pet / §1.4 buy_pet_item；需求 v1.79 F7 引言状态阶梯与商品表初值）   #
# --------------------------------------------------------------------------- #

# 需求 v1.79 F7 状态阶梯（GAP-EP-6：冻结初值；真机调优后的时长数值由固件收口包统一
# 登记，届时走 tighten-only 修订窗口同步本文件与验收，不静默改判据）。
PET_FED_FULL_AFTER = timedelta(days=1)      # 吃饱：距上次喂食 < 1 天
PET_HUNGRY_SOON_AFTER = timedelta(days=1)   # 有点饿：1–2 天（face 与三项都好共用 happy）
PET_HUNGRY_AFTER = timedelta(days=2)        # 好饿：2–3 天
PET_HIBERNATE_AFTER = timedelta(days=3)     # 冬眠：满 3 天未喂食（只有不喂食才冬眠）
PET_MOOD_FULL_AFTER = timedelta(days=2)     # 开心满：玩后 < 2 天
PET_BORED_AFTER = timedelta(days=4)         # 好无聊：≥ 4 天（2–4 天 = 有点无聊）
PET_CLEAN_AFTER = timedelta(days=3)         # 脏兮兮：距上次洗澡满 3 天
PET_DIRTY_PLAYS = 2                         # 脏兮兮：自上次洗澡玩满 2 次

# 状态阶梯气泡逐字初值（GAP-EP-5；话术调优须走 tighten-only 修订窗口）。
PET_BUBBLES = {
    "happy": "我今天很开心！",
    "hungry_soon": "肚子有点咕咕叫",
    "hungry": "我好饿呀，想吃小鱼干",
    "bored_soon": "陪我玩一会儿嘛",
    "bored": "好无聊，陪我玩嘛",
    "dirty": "我想洗澡澡",
    "sleeping": "Zzz… 我在冬眠，买点吃的叫醒我",
}

# 五件固定价商品目录单源（需求 F7「商品与固定价格」表初值；front 不持目录、设备不持
# 价格表——价格/展示名/事由全部出自本表，EP-A5）。
PET_ITEMS = (
    {"id": "fish", "name": "小鱼干", "price": 1},
    {"id": "milk", "name": "牛奶", "price": 2},
    {"id": "yarn", "name": "毛线球", "price": 3},
    {"id": "can", "name": "罐头", "price": 5},
    {"id": "bath", "name": "洗澡", "price": 5},
)
PET_ITEM_BY_ID = {item["id"]: item for item in PET_ITEMS}

# 商品效果 → face act 映射（契约 §1.3⑥ act 闭集 eat/play/bath）。
PET_ACT_BY_ITEM = {"fish": "eat", "milk": "eat", "can": "eat",
                   "yarn": "play", "bath": "bath"}

# 判据第一层「商品能否改善状态」未过时的逐件拒绝话术（S-F7.2-AC2 一句话只给一个原因；
# milk/can =「两项都满才拒」（human 2026-12-13 裁），话术并陈两件事实）。
PET_NO_IMPROVE_SPEECH = {
    "fish": "我现在饱饱的，等会儿再吃吧",
    "yarn": "我现在很开心，等会儿再玩吧",
    "bath": "我干干净净的，不用洗澡",
    "milk": "我现在饱饱的，也很开心，等会儿再吃吧",
    "can": "我现在饱饱的，也很开心，等会儿再吃吧",
}

# 购买回执在 state.receipts 里的键命名空间（ADR-023 ⑤ 传输幂等；kind="pet-buy" 与
# add/deduct 裸键、delete:/target:/story-award: 前缀族互不串味）。
_PET_BUY_RECEIPT_PREFIX = "petbuy:"

# 故事加分回执键命名空间（幂等键 = 实际保存的 saved_id；D-1 / S-F7.3 补充规则）。
_STORY_AWARD_RECEIPT_PREFIX = "story-award:"
STORY_AWARD_REASON = "讲了个故事"
STORY_AWARD_POINTS = 1


def _load_pet(raw: dict):
    """校验并返回 pet 存储形状（缺席 = None；畸形 fail-loud 不静默重置）。

    pet 在场须为 dict；三个时间基准键缺席/None 允许（旧状态文件/初始化失败的部分缺席
    形态，读取时按「当下」解释，EP-A4）；在场值须为字符串；play_count 非负整数
    （bool 排除）；purchase_ids = 字符串列表。未知键原样保留（不静默丢弃）。
    """
    pet = raw.get("pet")
    if pet is None:
        return None
    if not isinstance(pet, dict):
        raise ValueError("points state pet must be an object")
    for key in ("last_fed_at", "last_played_at", "last_bathed_at"):
        value = pet.get(key)
        if value is not None and not isinstance(value, str):
            raise ValueError(
                f"points state pet.{key} must be an ISO timestamp string or null")
    play_count = pet.get("play_count", 0)
    if play_count is not None and (not _is_int(play_count) or play_count < 0):
        raise ValueError(
            "points state pet.play_count must be a non-negative integer")
    purchase_ids = pet.get("purchase_ids", [])
    if purchase_ids is None:
        purchase_ids = []
    if (not isinstance(purchase_ids, list)
            or not all(isinstance(item, str) for item in purchase_ids)):
        raise ValueError(
            "points state pet.purchase_ids must be a list of entry-id strings")
    return dict(pet)


def _pet_timestamp(pet: dict, key: str, now_dt: datetime) -> datetime:
    """pet 时间基准 -> datetime；缺席/None = 按「当下」解释（三项全满，§5.10 O4）。

    在场但不可解析 = ValueError（畸形 fail-loud，不静默当当下——数据丢失面同款纪律）。
    """
    value = pet.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        return now_dt
    if not isinstance(value, str):
        raise ValueError(f"points state pet.{key} must be an ISO timestamp string")
    dt = _occurred_datetime(value)
    if dt is None:
        raise ValueError(
            f"points state pet.{key} unparseable timestamp {value!r} (fail-loud)")
    return dt


def _pet_elapsed(pet: dict, key: str, now_dt: datetime, *, cap_at=None) -> timedelta:
    """「当下 − 时间基准」流逝量；负流逝（时钟回拨）一律按零钳（§5.10 O-c）。

    cap_at（冬眠冻结用）：流逝以 min(now, cap_at) 为参考点——开心/干净停在进入冬眠
    时刻的水平不随等待下降（EP-A3 / S-F7.1-AC3）。
    """
    reference = now_dt if cap_at is None else min(now_dt, cap_at)
    raw = (reference - _pet_timestamp(pet, key, now_dt)).total_seconds()
    return timedelta(seconds=max(0.0, raw))


def _load_full_pet(pet_raw, now_dt: datetime) -> dict:
    """判据/效果共用的存储形状物化：缺席时间基准物化为 now 的 ISO 串（与 derive
    「缺席 = 按当下解释」同一语义，EP-A4「缺席基准成交时被补成确定值、不落未来」）；
    畸形 fail-loud。"""
    if pet_raw is None:
        pet_raw = {}
    if not isinstance(pet_raw, dict):
        raise ValueError("points state pet must be an object")
    eff = dict(pet_raw)
    for key in ("last_fed_at", "last_played_at", "last_bathed_at"):
        value = eff.get(key)
        if value is None or (isinstance(value, str) and not value.strip()):
            eff[key] = now_dt.isoformat()
        elif not isinstance(value, str):
            raise ValueError(f"points state pet.{key} must be an ISO timestamp string")
        else:
            dt = _occurred_datetime(value)
            if dt is None:
                raise ValueError(
                    f"points state pet.{key} unparseable timestamp {value!r} (fail-loud)")
    play_count = eff.get("play_count", 0)
    if play_count is None:
        play_count = 0
    if not _is_int(play_count) or play_count < 0:
        raise ValueError("points state pet.play_count must be a non-negative integer")
    eff["play_count"] = int(play_count)
    purchase_ids = eff.get("purchase_ids")
    if purchase_ids is None:
        purchase_ids = []
    if not isinstance(purchase_ids, list):
        raise ValueError("points state pet.purchase_ids must be a list")
    eff["purchase_ids"] = list(purchase_ids)
    return eff


def derive_pet_state(pet, now=None) -> dict:
    """宠物状态纯函数（零 IO；注入时钟；读取时现算——D-13 不建后台调度器）。

    入参 pet = 存储形状 {last_fed_at, last_played_at, last_bathed_at: ISO 带时区
    字符串, play_count: int, purchase_ids: list}；时间戳缺席/None = 按当下解释（三项
    全满）；「当下−时间戳」为负（时钟回拨）一律按零处理。返回至少含
    {"face": 闭集 {happy,wilted,dirty,sleeping}, "bubble": 非空 str}，另附
    hibernating / fed / mood / clean（front 摘要消费三项状态与冬眠事实——不只含
    最高优先级气泡）。分档与优先级 = 需求 F7 状态阶梯（冬眠>好饿>脏兮兮>好无聊>
    有点饿>有点无聊>都没问题；有点饿/有点无聊 face 与三项都好共用 happy，靠气泡区分）。
    """
    if not isinstance(pet, dict):
        raise ValueError("derive_pet_state pet must be a storage-shaped dict")
    now_dt = _coerce_now(now)
    fed = _pet_elapsed(pet, "last_fed_at", now_dt)
    play_count = pet.get("play_count")
    if play_count is None:
        play_count = 0
    if not _is_int(play_count) or play_count < 0:
        raise ValueError("points state pet.play_count must be a non-negative integer")
    play_count = int(play_count)
    hibernating = fed >= PET_HIBERNATE_AFTER
    if hibernating:
        # 冻结参考点 = 进入冬眠时刻（last_fed + 3 天）：开心/干净按该时刻现算。
        entry = _pet_timestamp(pet, "last_fed_at", now_dt) + PET_HIBERNATE_AFTER
        mood_elapsed = _pet_elapsed(pet, "last_played_at", now_dt, cap_at=entry)
        bath_elapsed = _pet_elapsed(pet, "last_bathed_at", now_dt, cap_at=entry)
    else:
        mood_elapsed = _pet_elapsed(pet, "last_played_at", now_dt)
        bath_elapsed = _pet_elapsed(pet, "last_bathed_at", now_dt)
    # 吃饱四档。
    if fed < PET_FED_FULL_AFTER:
        fed_band = "饱"
    elif fed < PET_HUNGRY_AFTER:
        fed_band = "有点饿"
    else:
        fed_band = "好饿"
    # 开心三档。
    if mood_elapsed < PET_MOOD_FULL_AFTER:
        mood_band = "满"
    elif mood_elapsed < PET_BORED_AFTER:
        mood_band = "有点无聊"
    else:
        mood_band = "好无聊"
    # 干净两档（玩满 2 次（自上次洗澡）或距上次洗澡满 3 天 = 脏兮兮）。
    dirty = (play_count >= PET_DIRTY_PLAYS or bath_elapsed >= PET_CLEAN_AFTER)
    clean_band = "脏兮兮" if dirty else "正常"
    # 优先级（同一时刻只说最要紧的一件，需求 S-F7.1-AC2）。
    if hibernating:
        face, bubble = "sleeping", PET_BUBBLES["sleeping"]
    elif fed_band == "好饿":
        face, bubble = "wilted", PET_BUBBLES["hungry"]
    elif dirty:
        face, bubble = "dirty", PET_BUBBLES["dirty"]
    elif mood_band == "好无聊":
        face, bubble = "wilted", PET_BUBBLES["bored"]
    elif fed_band == "有点饿":
        face, bubble = "happy", PET_BUBBLES["hungry_soon"]
    elif mood_band == "有点无聊":
        face, bubble = "happy", PET_BUBBLES["bored_soon"]
    else:
        face, bubble = "happy", PET_BUBBLES["happy"]
    return {
        "face": face,
        "bubble": bubble,
        "hibernating": bool(hibernating),
        "fed": fed_band,
        "mood": mood_band,
        "clean": clean_band,
    }


def read_pet_state(path, *, now=None) -> dict:
    """宠物只读接口（普通只读不落盘）。

    pet 缺席（旧状态文件/新设备）= 返回确定初值（三时间基准 = now、play_count=0、
    purchase_ids=[] 的存储形状，升级/新设备三项全满，S-F7.1 补充规则）；pet 在场 =
    原样返回（副本）；state 文件损坏/形状违约 = ValueError（fail-loud 不静默重置）。
    """
    full = _load_full(path)
    now_dt = _coerce_now(now)
    pet = full.get("pet")
    if pet is None:
        return {
            "last_fed_at": now_dt.isoformat(),
            "last_played_at": now_dt.isoformat(),
            "last_bathed_at": now_dt.isoformat(),
            "play_count": 0,
            "purchase_ids": [],
        }
    return dict(pet)


def ensure_pet_bootstrap(path, *, now=None) -> dict:
    """幂等初始化（升级/新设备三项全满）：pet 缺席 -> 一次原子写补三时间基准=now +
    play_count=0 + purchase_ids=[]（revision +1，真实写入如实计版本）；pet 在场 =
    原样返回不重写。front 连接期在恢复推送前调用（EP-A1 / 契约 B 段）。"""
    now_dt = _coerce_now(now)
    with _critical(path):
        full = _load_full(path)
        if full.get("pet") is not None:
            return dict(full["pet"])
        full["pet"] = {
            "last_fed_at": now_dt.isoformat(),
            "last_played_at": now_dt.isoformat(),
            "last_bathed_at": now_dt.isoformat(),
            "play_count": 0,
            "purchase_ids": [],
        }
        full["revision"] = int(full["revision"]) + 1
        _write_state(path, full)
        pet = dict(full["pet"])
        revision = int(full["revision"])
    log.info("pet_bootstrap corr_id=%s revision=%d", uuid.uuid4().hex, revision)
    return pet


def _pet_purchase_judge(eff: dict, item_id, balance: int, now_dt: datetime) -> dict:
    """购买判据单源（preview 与真写共用；判据顺序 = 可改善 → 冬眠限制 → 余额，
    S-F7.2 补充规则）。拒绝以结构化 PointsReject（code + 可播报原因）上抛、零写入。
    """
    item = PET_ITEM_BY_ID.get(item_id)
    if item is None:
        raise ValueError(
            f"buy_pet_item unknown item {item_id!r} "
            "(closed set: fish/milk/yarn/can/bath)")
    view = derive_pet_state(eff, now_dt)
    hibernating = bool(view["hibernating"])
    fed_full = view["fed"] == "饱"
    mood_full = view["mood"] == "满"
    dirty = view["clean"] == "脏兮兮"
    can_improve = {
        "fish": not fed_full,
        "milk": (not fed_full) or (not mood_full),
        "can": (not fed_full) or (not mood_full),
        "yarn": not mood_full,
        "bath": dirty,
    }[item_id]
    if hibernating and item_id in ("yarn", "bath"):
        # 冬眠限制（S-F7.1-AC3 / EP-A6b fixture）：冬眠中买玩具或洗澡一律拒——冬眠中
        # 开心/干净冻结、玩具与洗澡对冬眠态不存在「可改善」解释，拒绝话术恒为冬眠
        # （先于可改善判据与余额判据；买 fish/milk/can 唤醒放行）。
        raise PointsReject(
            "pet_hibernating", "我在冬眠呢，先给我买点吃的吧")
    if not can_improve:
        code = {
            "fish": "pet_fed_full",
            "yarn": "pet_mood_full",
            "bath": "pet_clean_full",
            "milk": "pet_both_full",
            "can": "pet_both_full",
        }[item_id]
        raise PointsReject(code, PET_NO_IMPROVE_SPEECH[item_id])
    price = int(item["price"])
    if balance < price:
        raise PointsReject(
            "pet_insufficient",
            f"积分还不够哦，现在只有 {balance} 分",
            balance=balance, requested=price)
    return item


def _pet_apply_wake_shift(eff: dict, now_dt: datetime) -> None:
    """冬眠唤醒时钟换算（ADR-023 ① / EP-A3）：把开心/干净基准前移睡眠时长（基准 <
    冬眠进入时刻的才前移；前移量 = now − 进入时刻，结果恒 ≤ now 不落未来，EP-A4b）。
    商品效果随后覆盖（叠加顺序 = 先冻结换算、再商品效果，§5.10 v0.3 O-a）。"""
    fed_ts = _pet_timestamp(eff, "last_fed_at", now_dt)
    entry_point = fed_ts + PET_HIBERNATE_AFTER
    if now_dt < entry_point:
        return
    shift = now_dt - entry_point
    for key in ("last_played_at", "last_bathed_at"):
        ts = _pet_timestamp(eff, key, now_dt)
        if ts < entry_point:
            eff[key] = (ts + shift).isoformat()


def _pet_apply_item_effect(eff: dict, item_id: str, now_dt: datetime) -> None:
    """商品效果改写（架构 §5.4 写入约定 / EP-A5b 分档换算）：
    fish/milk/can: last_fed=now；milk 另把开心基准按档回拨（满→不动封顶当下、有点无聊
    →回满、好无聊→落到有点无聊区间起点）；can/yarn: last_played=now；bath:
    last_bathed=now 且 play_count=0（洗澡重置玩耍计数）；yarn 另 play_count+1。"""
    if item_id in ("fish", "milk"):
        eff["last_fed_at"] = now_dt.isoformat()
    if item_id == "milk":
        played = _pet_timestamp(eff, "last_played_at", now_dt)
        elapsed = max(0.0, (now_dt - played).total_seconds())
        if elapsed >= PET_BORED_AFTER.total_seconds():
            # 好无聊 → 有点无聊（落到该档区间起点，EP-A5b 好无聊+牛奶→有点无聊）。
            eff["last_played_at"] = (now_dt - PET_MOOD_FULL_AFTER).isoformat()
        elif elapsed >= PET_MOOD_FULL_AFTER.total_seconds():
            # 有点无聊 → 回满；满档不前进（封顶当下）。
            eff["last_played_at"] = now_dt.isoformat()
    if item_id in ("can", "yarn"):
        eff["last_played_at"] = now_dt.isoformat()
    if item_id == "yarn":
        eff["play_count"] = int(eff.get("play_count") or 0) + 1
    if item_id == "bath":
        eff["last_bathed_at"] = now_dt.isoformat()
        eff["play_count"] = 0


def preview_pet_purchase(path, item_id, *, now=None) -> dict:
    """购买只读预览（state 字节不变）：复核判据顺序 = 可改善 → 冬眠限制 → 余额。

    通过 -> {item_id, item_name, price, reason, balance, balance_after}；拒绝以
    PointsReject 家族上抛（front 装配语音、不建 pending、不写账）。确认环 front 半
    用本缝构造 points_confirm（价格取目录单源、事由 front/执行器生成——模型不产）。
    """
    now_dt = _coerce_now(now)
    full = _load_full(path)
    eff = _load_full_pet(full.get("pet"), now_dt)
    item = _pet_purchase_judge(eff, item_id, int(full["balance"]), now_dt)
    price = int(item["price"])
    return {
        "item_id": item["id"],
        "item_name": item["name"],
        "price": price,
        "reason": f"给小伴买{item['name']}",
        "balance": int(full["balance"]),
        "balance_after": int(full["balance"]) - price,
    }


def buy_pet_item(path, item_id, *, now=None, command_id=None) -> dict:
    """购买专用写入入口（与 preview 同判据、临界区内重读重判）。

    拒绝同 preview（PointsReject 家族，零写入）；成交 = 追加 delta=−price 六键分录 +
    宠物时间基准改写 + 分录 id 登记进 pet.purchase_ids + command_id 回执，**一次
    _write_state 原子替换**——执行器内任何异常不得留下单边写入（ADR-023 ②）。
    传输幂等检查**先于**业务判据且**跳过短窗语义去重**（连买两次牛奶是真实意愿，
    D-1 / ADR-023 ⑤）；同 command_id 重放返回首次结果。
    返回 {item_id, item_name, price, reason, entry(六键), pet(成交后存储形状),
    balance_after}。
    """
    now_dt = _coerce_now(now)
    command_id = _coerce_command_id(command_id)
    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            receipt_key = _PET_BUY_RECEIPT_PREFIX + command_id
            stored = full["receipts"].get(receipt_key)
            if isinstance(stored, dict) and stored.get("kind") == "pet-buy":
                log.info(
                    "pet_buy_replay corr_id=%s command_id=%s entry_id=%s revision=%d",
                    uuid.uuid4().hex, command_id, stored.get("id"), full["revision"])
                stored_entry = dict(stored.get("entry") or {})
                return {
                    "item_id": stored.get("item_id"),
                    "item_name": stored.get("item_name"),
                    "price": int(stored.get("price", 0)),
                    "reason": stored.get("reason"),
                    "entry": stored_entry,
                    "pet": dict(full.get("pet") or {}),
                    "balance_after": int(stored_entry.get(
                        "balance_after", full["balance"])),
                }
        eff = _load_full_pet(full.get("pet"), now_dt)
        item = _pet_purchase_judge(eff, item_id, int(full["balance"]), now_dt)
        price = int(item["price"])
        entry = {
            "id": _new_entry_id(),
            "delta": -price,
            "reason": f"给小伴买{item['name']}",
            "occurred_at": now_dt.isoformat(),
            "balance_before": 0,
            "balance_after": -price,
        }
        _pet_apply_wake_shift(eff, now_dt)
        _pet_apply_item_effect(eff, item["id"], now_dt)
        eff["purchase_ids"] = list(eff.get("purchase_ids") or []) + [entry["id"]]
        full["pet"] = eff
        full["entries"] = _recompute_chain(full["entries"] + [entry])
        stored_entry = _find_entry(full["entries"], entry["id"])
        full["revision"] = int(full["revision"]) + 1
        if command_id is not None:
            receipt_key = _PET_BUY_RECEIPT_PREFIX + command_id
            existing = full["receipts"].get(receipt_key)
            if isinstance(existing, dict) and existing.get("kind") != "pet-buy":
                # 病态撞键（与 add/deduct 裸键回执同款守卫）：绝不覆盖既有回执。
                log.warning(
                    "pet_buy_receipt_key_collision corr_id=%s command_id=%s",
                    uuid.uuid4().hex, command_id)
            else:
                full["receipts"][receipt_key] = {
                    "id": entry["id"],
                    "kind": "pet-buy",
                    "item_id": item["id"],
                    "item_name": item["name"],
                    "price": price,
                    "reason": entry["reason"],
                    "entry": dict(stored_entry),
                }
        _write_state(path, full)
        pet_after = dict(full["pet"])
        balance_after = int(stored_entry["balance_after"])
        revision = int(full["revision"])
        entry_id = stored_entry["id"]

    log.info(
        "pet_buy corr_id=%s entry_id=%s item=%s price=%d balance_after=%d revision=%d",
        uuid.uuid4().hex, entry_id, item["id"], price, balance_after, revision)
    return {
        "item_id": item["id"],
        "item_name": item["name"],
        "price": price,
        "reason": entry["reason"],
        "entry": dict(stored_entry),
        "pet": pet_after,
        "balance_after": balance_after,
    }


def award_story_points(path, saved_id, *, now=None) -> dict:
    """故事专用加分入口（D-1 / S-F7.3）：加分 1 分、reason = 讲了个故事、command_id
    以 saved_id 派生（story-award:<saved_id> 命名空间回执）、**豁免十分钟短窗去重**
    （S-F7.3-AC3：短窗语义只服务孩子重复表达，存几篇加几分）。

    返回 {"awarded": bool, ...}——首次写入 awarded=True；同 saved_id 重放（同名覆盖
    重存）awarded=False 且不重复加分（幂等回执区分新写入与重放，ADR-023 ⑤）。
    """
    if not isinstance(saved_id, str) or not saved_id.strip():
        raise ValueError(
            f"award_story_points saved_id must be a non-empty string, got {saved_id!r}")
    now_dt = _coerce_now(now)
    with _critical(path):
        full = _load_full(path)
        receipt_key = _STORY_AWARD_RECEIPT_PREFIX + saved_id
        stored = full["receipts"].get(receipt_key)
        if isinstance(stored, dict) and stored.get("kind") == "story-award":
            log.info(
                "story_award_replay corr_id=%s saved_id=%s entry_id=%s revision=%d",
                uuid.uuid4().hex, saved_id, stored.get("id"), full["revision"])
            return {"awarded": False, "entry_id": stored.get("id"), "replayed": True}
        entry = {
            "id": _new_entry_id(),
            "delta": STORY_AWARD_POINTS,
            "reason": STORY_AWARD_REASON,
            "occurred_at": now_dt.isoformat(),
            "balance_before": 0,
            "balance_after": STORY_AWARD_POINTS,
        }
        full["entries"] = _recompute_chain(full["entries"] + [entry])
        stored_entry = _find_entry(full["entries"], entry["id"])
        full["revision"] = int(full["revision"]) + 1
        existing = full["receipts"].get(receipt_key)
        if isinstance(existing, dict) and existing.get("kind") != "story-award":
            log.warning(
                "story_award_receipt_key_collision corr_id=%s saved_id=%s",
                uuid.uuid4().hex, saved_id)
        else:
            full["receipts"][receipt_key] = {
                "id": entry["id"], "kind": "story-award"}
        _write_state(path, full)
        entry_id = stored_entry["id"]
        balance_after = int(stored_entry["balance_after"])
        revision = int(full["revision"])

    log.info(
        "story_award corr_id=%s entry_id=%s saved_id=%s balance_after=%d revision=%d",
        uuid.uuid4().hex, entry_id, saved_id, balance_after, revision)
    return {
        "awarded": True,
        "entry_id": entry_id,
        "entry": dict(stored_entry),
        "balance_after": balance_after,
        "revision": revision,
    }



# --------------------------------------------------------------------------- #
# 基础工具                                                                      #
# --------------------------------------------------------------------------- #


def _is_int(value) -> bool:
    """整数判定——bool 是 int 子类（JSON 布尔不得冒充整数余额/版本号/分值）。"""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_positive_int(value) -> bool:
    """正整数判定——bool 是 int 子类，必须显式排除（契约 §1.4：points 为正整数）。"""
    return _is_int(value) and value > 0


def _occurred_seconds(value) -> float:
    """occurred_at -> epoch 秒（keyset 排序键的时间半）。

    生产侧只写 `datetime.isoformat()`（带时区）；解析失败保守取 0.0（退化为按 id 排序），
    绝不让一条脏时间炸掉分页。
    """
    dt = _occurred_datetime(value)
    return 0.0 if dt is None else dt.timestamp()


def _occurred_datetime(value):
    """occurred_at -> 带时区 datetime；不可解析 -> None。"""
    if not isinstance(value, str) or not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _entry_sort_key(entry: dict) -> tuple:
    """(occurred_at, id) 时间倒序键（契约 §四：keyset 定位，不用 offset）。"""
    return (_occurred_seconds(entry.get("occurred_at")), str(entry.get("id") or ""))


def _sorted_desc(entries) -> list:
    return sorted(entries, key=_entry_sort_key, reverse=True)


def _entry_shape_error(entry) -> "str | None":
    """校验一条分录是否满足六键冻结形状；通过 -> None，否则 -> 原因串。"""
    if not isinstance(entry, dict):
        return "entry must be an object"
    if set(entry.keys()) != ENTRY_KEYS:
        return f"entry keys must be exactly {sorted(ENTRY_KEYS)}"
    if not isinstance(entry["id"], str) or not entry["id"]:
        return "entry.id must be a non-empty string"
    for key in ("delta", "balance_before", "balance_after"):
        if not _is_int(entry[key]):
            return f"entry.{key} must be an integer"
    if not isinstance(entry["reason"], str):
        return "entry.reason must be a string"
    if not isinstance(entry["occurred_at"], str) or not entry["occurred_at"]:
        return "entry.occurred_at must be a non-empty string"
    return None


def _target_shape_error(target) -> "str | None":
    """校验一个目标是否满足四键冻结形状（契约 §1.3⑦ target 形状）。"""
    if not isinstance(target, dict):
        return "target must be an object"
    if set(target.keys()) != set(TARGET_KEYS):
        return f"target keys must be exactly {list(TARGET_KEYS)}"
    for key in ("id", "name", "asset"):
        if not isinstance(target[key], str) or not target[key].strip():
            return f"target.{key} must be a non-empty string"
    if not _is_int(target["points"]) or target["points"] <= 0:
        return "target.points must be a positive integer"
    return None


def _new_entry_id() -> str:
    """分录 id 唯一由执行器生成（模型不产——D-10）。"""
    return "pt_" + uuid.uuid4().hex


def _new_target_id() -> str:
    """自定义目标 id 由执行器生成（模型不产 id —— FROZEN CONTRACT A 段）。"""
    return "target-" + uuid.uuid4().hex[:16]


def _coerce_now(now) -> datetime:
    """注入时钟归一：None = UTC 墙钟；naive 视为 UTC；非 datetime 拒绝（不写账）。"""
    if now is None:
        return datetime.now(timezone.utc)
    if not isinstance(now, datetime):
        raise ValueError("now must be a datetime when provided")
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc)
    return now


def _coerce_command_id(command_id):
    """传输幂等载体：None = 无传输幂等语义（K0 兼容）；在场须非空 str。"""
    if command_id is None:
        return None
    if not isinstance(command_id, str) or not command_id.strip():
        raise ValueError("command_id must be a non-empty string when provided")
    return command_id


def _normalize_reason(reason: str) -> str:
    """短窗去重的保守归一化（arch §6.5-2）：NFKC 全半角统一 + 去全部空白 + 去标点。

    不改时间前缀、不引入模型相似分或模糊阈值——归一化后**逐字相等**才算同事由。
    """
    text = unicodedata.normalize("NFKC", reason)
    return "".join(
        ch for ch in text
        if not ch.isspace() and not unicodedata.category(ch).startswith("P"))


# --------------------------------------------------------------------------- #
# 进程间锁（state 同目录 `.lock`；arch §5.1.2 / §5.3.2 / §6.5）                  #
# --------------------------------------------------------------------------- #


def _lock_path(path: str) -> str:
    """锁文件恒在 state 同目录（部署形态 = /opt/kidpal/points/{state.json,.lock}）。"""
    parent = os.path.dirname(os.path.abspath(path))
    return os.path.join(parent, ".lock") if parent else ".lock"


@contextlib.contextmanager
def _file_lock(path: str):
    """跨进程互斥：`<state 同目录>/.lock` 上的排他文件锁（POSIX flock / Windows locking）。

    锁文件常驻不删（unlink-while-held 是经典竞态；K1L-A1 亦以「.lock 在位」作机制锚）。
    本进程内层仍由 `_STATE_LOCK` 串行化——文件锁只兜跨进程覆盖面（front API 与 QQ CLI）。
    """
    lock_path = _lock_path(path)
    parent = os.path.dirname(lock_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        if fcntl is not None:  # POSIX
            fcntl.flock(fd, fcntl.LOCK_EX)
        elif msvcrt is not None:  # Windows
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        yield
    finally:
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_UN)
            elif msvcrt is not None:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        except OSError:  # pragma: no cover — 解锁失败不掩盖主写入结果
            pass
        finally:
            os.close(fd)


@contextlib.contextmanager
def _critical(path: str):
    """写入临界区：进程内锁 + 跨进程文件锁（读最新状态→校验→重算→原子替换→存回执）。"""
    with _STATE_LOCK:
        with _file_lock(path):
            yield


# --------------------------------------------------------------------------- #
# state 持久化                                                                  #
# --------------------------------------------------------------------------- #


def _default_active_id() -> str:
    return DEFAULT_TARGET["id"]


def _preset_targets() -> list:
    """四预置的防御性副本（返回值可被调用方改写而不污染模块常量）。"""
    return [dict(t) for t in PRESET_TARGETS]


def _all_targets(full: dict) -> list:
    """预置四项恒在 + 自定义目标（顺序：预置按冻结序、自定义按登记序）。

    预置项的生效分值 = 代码内出厂种子被 full["preset_points"] 稀疏覆盖逐项替换后的结果
    ——**这是全模块唯一的预置分值合并位**（_resolve_active 经此取值，故 list_targets /
    get_active_target / build_points_home 三处自动共用同一结果；arch §5.4 / §5.1.2 读侧单源）。
    """
    overrides = full.get("preset_points") or {}
    presets = _preset_targets()
    if overrides:
        for target in presets:
            if target["id"] in overrides:
                target["points"] = int(overrides[target["id"]])
    return presets + [dict(t) for t in full["custom_targets"]]


def _resolve_active(full: dict) -> dict:
    """当前激活目标（四键副本）；state 校验期已保证 id 落在预置/自定义集合内。"""
    active_id = full["active_target"]
    for target in _all_targets(full):
        if target["id"] == active_id:
            return target
    # _load_full 已拒绝未知 id；此处为不可能分支的保守回退（出厂默认恒在）。
    return dict(DEFAULT_TARGET)  # pragma: no cover


def _empty_full() -> dict:
    return {
        "revision": 0,
        "balance": 0,
        "entries": [],
        "custom_targets": [],
        "active_target": _default_active_id(),
        "preset_points": {},
        "receipts": {},
    }


def _load_custom_targets(raw: dict) -> list:
    """校验并返回自定义目标列表（缺省 = 无自定义）。"""
    targets = raw.get("targets", [])
    if targets is None:
        targets = []
    if not isinstance(targets, list):
        raise ValueError("points state targets must be a list")
    preset_ids = {t["id"] for t in PRESET_TARGETS}
    seen = set()
    out = []
    for target in targets:
        problem = _target_shape_error(target)
        if problem is not None:
            raise ValueError(f"points state corrupt target: {problem}")
        if target["id"] in preset_ids or target["id"] in seen:
            raise ValueError(f"points state duplicate/reserved target id {target['id']!r}")
        seen.add(target["id"])
        out.append(dict(target))
    return out


def _load_receipts(raw: dict) -> dict:
    """命令回执（传输幂等，arch §6.5-1）：缺省空表；形状违约 -> ValueError。"""
    receipts = raw.get("receipts", {})
    if receipts is None:
        receipts = {}
    if not isinstance(receipts, dict):
        raise ValueError("points state receipts must be an object")
    for key, value in receipts.items():
        if not isinstance(key, str) or not key:
            raise ValueError("points state receipt key must be a non-empty string")
        if not isinstance(value, dict) or not isinstance(value.get("id"), str):
            raise ValueError("points state receipt value must carry an entry id")
    return {key: dict(value) for key, value in receipts.items()}


def _load_preset_points(raw: dict) -> dict:
    """校验并返回预置分值覆盖映射（缺省 = 无覆盖；形状违约 -> ValueError）。

    形状 = 扁平稀疏对象（预置 id -> int 分值）；明确拒绝更富的形状（id -> {points,…}），
    那会重新打开 arch §5.4 逐字封死的「改预置名 / 换预置图」这条需求未开放的路。
    七条口径（全部 load 时 fail-loud，不静默退回种子、不静默删键）：
      ① 键缺席 / None -> {}（零迁移的落点，绝不报错）；② 非 dict -> ValueError；
      ③ 键非非空 str -> ValueError；④ 键 ∉ 预置 id 集 = 状态损坏 -> ValueError；
      ⑤ 值非整数（_is_int 已排除 bool）-> ValueError；⑥ 值越 CUSTOM_TARGET 区间 -> ValueError；
      ⑦ 不做等值归一化删键（ADR-020 决策② + OQ-3「暂按保留实施」，显式值跨换代存活）。
    """
    overrides = raw.get("preset_points", {})
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, dict):
        raise ValueError("points state preset_points must be an object")
    preset_ids = {t["id"] for t in PRESET_TARGETS}
    out = {}
    for key, value in overrides.items():
        if not isinstance(key, str) or not key:
            raise ValueError("points state preset_points key must be a non-empty string")
        if key not in preset_ids:
            raise ValueError(
                f"points state preset_points unknown preset id {key!r} "
                "(state corrupt, refusing to load — fail-loud, 不静默退回种子)")
        if not _is_int(value):
            raise ValueError(
                "points state preset_points value must be an integer, "
                f"got {value!r} (bool excluded)")
        if value < CUSTOM_TARGET_MIN_POINTS or value > CUSTOM_TARGET_MAX_POINTS:
            raise ValueError(
                "points state preset_points value must be within "
                f"{CUSTOM_TARGET_MIN_POINTS}-{CUSTOM_TARGET_MAX_POINTS}, got {value}")
        out[key] = int(value)
    return out


def _load_full(path) -> dict:
    """读取并校验完整状态（含目标/回执）；文件不存在 = 出厂零状态。

    文件存在但不可解析 / 形状违约 -> ValueError（绝不静默当空账覆盖真账本——数据丢失面）。
    """
    if not isinstance(path, str) or not path:
        raise ValueError("points state path must be a non-empty string")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except FileNotFoundError:
        return _empty_full()
    except (OSError, ValueError) as exc:
        raise ValueError(f"points state file unreadable/corrupt: {exc!r}") from exc

    if not isinstance(raw, dict):
        raise ValueError("points state root must be a JSON object")
    entries = raw.get("entries")
    if not isinstance(entries, list):
        raise ValueError("points state entries must be a list")
    for entry in entries:
        problem = _entry_shape_error(entry)
        if problem is not None:
            raise ValueError(f"points state corrupt entry: {problem}")
    revision = raw.get("revision", 0)
    if not _is_int(revision) or revision < 0:
        raise ValueError("points state revision must be a non-negative integer")

    custom_targets = _load_custom_targets(raw)
    active_target = raw.get("active_target", _default_active_id())
    if not isinstance(active_target, str) or not active_target:
        raise ValueError("points state active_target must be a non-empty string")
    known_ids = {t["id"] for t in PRESET_TARGETS} | {t["id"] for t in custom_targets}
    if active_target not in known_ids:
        raise ValueError(f"points state active_target {active_target!r} is unknown")
    receipts = _load_receipts(raw)
    preset_points = _load_preset_points(raw)
    pet = _load_pet(raw)  # 宠物状态（EP-A1 双白名单读取半；缺席 = None）

    ordered = _sorted_desc(entries)
    full = {
        "revision": int(revision),
        "balance": sum(int(entry["delta"]) for entry in ordered),
        "entries": ordered,
        "custom_targets": custom_targets,
        "active_target": active_target,
        "preset_points": preset_points,
        "receipts": receipts,
    }
    if pet is not None:
        full["pet"] = pet
    return full


def read_state(path) -> dict:
    """读取账本状态：{"revision", "balance", "entries", "custom_targets", "active_target"}。

    文件不存在 -> 零状态（revision 0 / balance 0 / entries [] / 出厂激活目标）。
    文件存在但不可解析 / 形状违约 -> ValueError（绝不静默当空账覆盖真账本——数据丢失面）。
    `balance` 恒由分录重算（磁盘上的 balance 只是副本，不是权威）。逐条前后余额按持久值
    返回（写入路径负责重算；读取侧不在读时「修正」陈旧链，以免掩盖写入缺陷）。
    K4 追加两键（**纯 additive**，K0/K1 三键消费方零影响）：`custom_targets` = 自定义
    目标列表（只读副本）、`active_target` = 当前激活目标 id（唯一激活 = 标量单点）。
    """
    full = _load_full(path)
    return {
        "revision": full["revision"],
        "balance": full["balance"],
        "entries": full["entries"],
        "custom_targets": [dict(t) for t in full["custom_targets"]],
        "active_target": full["active_target"],
    }


def _write_state(path: str, full: dict) -> None:
    """落盘：先写同目录临时文件再 os.replace（原子替换；失败上抛、旧状态完整）。"""
    ordered = _sorted_desc(full["entries"])
    payload = {
        "revision": int(full["revision"]),
        "balance": sum(int(entry["delta"]) for entry in ordered),
        "entries": ordered,
    }
    # 可选键只在非出厂默认时落盘（K0 三键形态是子集，旧 state 继续可读）。
    if full["custom_targets"]:
        payload["targets"] = [dict(t) for t in full["custom_targets"]]
    if full["active_target"] != _default_active_id():
        payload["active_target"] = full["active_target"]
    if full["preset_points"]:
        payload["preset_points"] = dict(full["preset_points"])
    if full["receipts"]:
        payload["receipts"] = {key: dict(value) for key, value in full["receipts"].items()}
    if full.get("pet") is not None:
        # 宠物状态（EP-A1 双白名单落盘半）：pet 与账本同文件同一次原子替换——缺席
        # 时不得凭空写 pet（未初始化态保持缺席），在场时任何既有写入必须原样带回。
        payload["pet"] = dict(full["pet"])

    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.tmp-{os.getpid()}-{uuid.uuid4().hex[:8]}"
    try:
        with open(tmp_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:  # pragma: no cover — 清理失败不掩盖主写入结果
            pass


def _recompute_chain(entries) -> list:
    """按**时间序**全量重算逐条 balance_before / balance_after（允许负余额，OQ-1）。

    返回时间倒序的新列表（每条都是新 dict，不就地改写入参）。余额 = 剩余分录之和：
    写入路径（追加 / 删除 / 扣分）恒过本函数，因此删除后可负、其余分录保留不清零。
    """
    running = 0
    out = []
    for entry in sorted(entries, key=_entry_sort_key):
        delta = int(entry["delta"])
        out.append({
            "id": entry["id"],
            "delta": delta,
            "reason": entry["reason"],
            "occurred_at": entry["occurred_at"],
            "balance_before": running,
            "balance_after": running + delta,
        })
        running += delta
    return _sorted_desc(out)


def _find_entry(entries, entry_id):
    for entry in entries:
        if entry["id"] == entry_id:
            return entry
    return None


def _replay_receipt(full: dict, command_id: str):
    """同 command_id 重放 -> 首次结果（优先返账本里该分录的当前派生值）。"""
    stored = full["receipts"].get(command_id)
    if not isinstance(stored, dict):
        return None
    live = _find_entry(full["entries"], stored.get("id"))
    return dict(live if live is not None else stored)


def _find_duplicate(full: dict, delta: int, reason: str, now_dt: datetime):
    """短窗语义去重（arch §6.5-2）：同正负号分值 + 归一化事由相等 + 窗口内。

    匹配对象 = 当前账本**现存**分录（已删除分录不参与——D-03「分录为事实」）。
    窗口以注入 now 判定（禁 wall-clock 依赖验收）。
    """
    if DEDUP_WINDOW_SECONDS <= 0:  # 退化配置 = 关闭去重（变异敏感点）
        return None
    target_norm = _normalize_reason(reason)
    for entry in full["entries"]:
        if int(entry["delta"]) != int(delta):
            continue
        if _normalize_reason(str(entry["reason"])) != target_norm:
            continue
        occurred = _occurred_datetime(entry["occurred_at"])
        if occurred is None:
            continue
        if abs((now_dt - occurred).total_seconds()) <= DEDUP_WINDOW_SECONDS:
            return entry
    return None


def _duplicate_receipt(full: dict, hit: dict) -> dict:
    """去重命中回执（契约 A 段：{"duplicate": True, "balance": <当前权威余额>}）。"""
    return {
        "duplicate": True,
        "balance": int(full["balance"]),
        "entry_id": hit["id"],
        "revision": int(full["revision"]),
    }


# --------------------------------------------------------------------------- #
# 执行器 API（FROZEN OFFLINE CONTRACT A 段）                                     #
# --------------------------------------------------------------------------- #


def add_points(path, points, reason, *, now=None, command_id=None) -> dict:
    """追加一条加分分录并持久化，返回新分录（六键冻结形状）。

    拒绝（ValueError，**不写账**）：points 非正整数（bool 不算整数）/ reason 非非空 str。
    command_id（keyword-only, 缺省 None = 无传输幂等语义，K0 兼容）：同 id 重放返首次
    结果——不新增分录、不递增 revision（arch §6.5-1）；传输幂等检查先于短窗语义去重。
    短窗去重命中 -> 不落账，返回 {"duplicate": True, "balance": <当前权威余额>}（+附加键）。
    """
    if not _is_positive_int(points):
        raise ValueError(
            f"add_points points must be a positive integer, got {points!r} (bool excluded)")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("add_points reason must be a non-empty string")
    now_dt = _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_receipt(full, command_id)
            if replayed is not None:
                log.info(
                    "points_replay corr_id=%s command_id=%s entry_id=%s revision=%d",
                    uuid.uuid4().hex, command_id, replayed.get("id"), full["revision"])
                return replayed
        hit = _find_duplicate(full, int(points), reason, now_dt)
        if hit is not None:
            receipt = _duplicate_receipt(full, hit)
            log.info(
                "points_dedup corr_id=%s delta=%+d balance=%d revision=%d hit=%s",
                uuid.uuid4().hex, int(points), receipt["balance"],
                receipt["revision"], hit["id"])
            return receipt
        entry = {
            "id": _new_entry_id(),
            "delta": int(points),
            "reason": reason,
            "occurred_at": now_dt.isoformat(),
            "balance_before": 0,
            "balance_after": int(points),
        }
        full["entries"] = _recompute_chain(full["entries"] + [entry])
        stored = _find_entry(full["entries"], entry["id"])
        full["revision"] = int(full["revision"]) + 1
        if command_id is not None:
            full["receipts"][command_id] = dict(stored)
        _write_state(path, full)
        revision = full["revision"]

    log.info(
        "points_entry corr_id=%s entry_id=%s delta=%+d balance_after=%d revision=%d",
        uuid.uuid4().hex, stored["id"], stored["delta"], stored["balance_after"], revision)
    return dict(stored)


class PointsReject(ValueError):
    """结构化拒绝回执（D-06 / 契约 §1.5 第 7 条）：继承 ValueError 保既有
    `except ValueError` 语义零偏移，同时携带 reason code 与可播报数值。

    front / QQ CLI 只查表装配话术、不另算数值、不返回裸异常字符串（执行器单源）：
      - code = "invalid_points"       -> 分值非正整数（bool 排除），无可播报数值
      - code = "missing_reason"       -> 事由缺失/空白/非 str，无可播报数值
      - code = "insufficient_balance" -> 单笔 > 当前余额；携带 balance / requested /
                                         shortfall（front 据此报真实余额）
    字面枚举与字段名归实现（D-07 spec-silent 留根）。
    """

    def __init__(self, code, message, *, balance=None, requested=None, shortfall=None):
        self.code = code
        self.balance = balance
        self.requested = requested
        self.shortfall = shortfall
        super().__init__(message)


def _deduct_shape_check(points, reason) -> None:
    """扣分入参形状护栏（state-free；preview 与真写共用单源）。"""
    if not _is_positive_int(points):
        raise PointsReject(
            "invalid_points",
            f"deduct_points points must be a positive integer, got {points!r} "
            "(bool excluded)",
            requested=points)
    if not isinstance(reason, str) or not reason.strip():
        raise PointsReject(
            "missing_reason",
            "deduct_points reason must be a non-empty string (事由必填)")


def _deduct_balance_check(full: dict, points) -> None:
    """扣分余额护栏单源：单笔 ≤ 当前余额（等于放行），使扣分路径永不产生负余额。"""
    balance = int(full["balance"])
    requested = int(points)
    if requested > balance:
        raise PointsReject(
            "insufficient_balance",
            f"deduct_points insufficient balance: balance={balance} "
            f"requested={requested} shortfall={requested - balance}",
            balance=balance, requested=requested, shortfall=requested - balance)


def preview_deduct(path, points, reason) -> dict:
    """扣分只读预览（护栏单源、**不写账**）：通过 -> {points, reason, balance, balance_after}。

    确认环 front 半用它算 points_confirm.balance_after（只读预览值，不落账）并据
    PointsReject 装配拒绝话术——数值与拒绝判据都出自执行器单源（D-06）。
    """
    _deduct_shape_check(points, reason)
    full = _load_full(path)
    _deduct_balance_check(full, points)
    balance = int(full["balance"])
    return {
        "points": int(points),
        "reason": reason,
        "balance": balance,
        "balance_after": balance - int(points),
    }


def deduct_points(path, points, reason, *, now=None, command_id=None) -> dict:
    """扣分落一条负向分录（任意金额任意名目），返回新分录（六键冻结形状）。

    护栏（ValueError / PointsReject，**不写账**）：points 非正整数（bool 排除）/
    reason 非非空 str / 单笔 > 当前余额（等于放行）。事由取入参原文——绝不回退
    `f"兑换{active['name']}"`（F-07 残余形态 (b)）；金额与激活目标无关（ADR-021）。
    command_id（keyword-only, 缺省 None = 无传输幂等语义）与短窗去重语义与 add_points
    同型：同一次扣分不重复扣（S-F6.3-AC5）；传输幂等检查先于短窗语义去重，短窗去重
    先于余额门。
    """
    _deduct_shape_check(points, reason)
    now_dt = _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_receipt(full, command_id)
            if replayed is not None:
                log.info(
                    "points_replay corr_id=%s command_id=%s entry_id=%s revision=%d",
                    uuid.uuid4().hex, command_id, replayed.get("id"), full["revision"])
                return replayed
        hit = _find_duplicate(full, -int(points), reason, now_dt)
        if hit is not None:
            receipt = _duplicate_receipt(full, hit)
            log.info(
                "points_dedup corr_id=%s delta=%+d balance=%d revision=%d hit=%s",
                uuid.uuid4().hex, -int(points), receipt["balance"],
                receipt["revision"], hit["id"])
            return receipt
        _deduct_balance_check(full, points)
        entry = {
            "id": _new_entry_id(),
            "delta": -int(points),
            "reason": reason,
            "occurred_at": now_dt.isoformat(),
            "balance_before": 0,
            "balance_after": -int(points),
        }
        full["entries"] = _recompute_chain(full["entries"] + [entry])
        stored = _find_entry(full["entries"], entry["id"])
        full["revision"] = int(full["revision"]) + 1
        if command_id is not None:
            full["receipts"][command_id] = dict(stored)
        _write_state(path, full)
        revision = full["revision"]

    log.info(
        "points_entry corr_id=%s entry_id=%s delta=%+d balance_after=%d revision=%d "
        "kind=deduct",
        uuid.uuid4().hex, stored["id"], stored["delta"], stored["balance_after"], revision)
    return dict(stored)


# 删除回执在 state.receipts 里的键命名空间（add/deduct 用裸 command_id；前缀隔离
# 保证 `_replay_receipt` 永远看不到删除回执——两族互不串味）。
_DELETE_RECEIPT_PREFIX = "delete:"


def _delete_receipt_key(command_id: str) -> str:
    return _DELETE_RECEIPT_PREFIX + command_id


def _replay_delete_receipt(full: dict, command_id):
    """同 command_id 的删除重放 -> 首次结果；无回执 / 形状不符 -> None。

    形状不符（缺 `deleted` 键）= 该裸键是 add/deduct 的分录回执，绝不能当删除结果读
    （command_id 字面量恰好以命名空间前缀开头时的隔离守卫）。
    """
    stored = full["receipts"].get(_delete_receipt_key(command_id))
    if not isinstance(stored, dict) or "deleted" not in stored:
        return None
    return dict(stored)


def _validate_delete_locator(entry_id, index) -> None:
    """定位符的 state-free 校验（互斥 + 形状 + 正整数）。

    挡在 `_critical` 之前：语义拒绝路径零文件副作用（不建目录、不建 `.lock`）。
    越界（需要账本长度）留给 `_delete_entry_locked` 在临界区内判。
    """
    if (entry_id is None) == (index is None):
        raise ValueError(
            "delete needs exactly one locator: --entry-id pt_<hex> 或 --index <序号>")
    if index is not None:
        if not _is_positive_int(index):
            raise ValueError(f"delete index must be a positive integer, got {index!r}")
        return
    if not isinstance(entry_id, str) or not entry_id.strip():
        raise ValueError(
            f"delete_entry entry_id must be a non-empty string, got {entry_id!r}")


def _delete_entry_locked(path, entry_id=None, index=None, command_id=None) -> dict:
    """**只许在 `_critical` 内调用**：序号→id 换算与删除在同一临界区一次做完。

    排序权威 = `_entry_sort_key` / `_sorted_desc`（与设备 ledger 分页、recent 回执
    同一把尺）——若「先读序号、再进锁删」，两次操作之间的新写入会让序号静默漂移、
    删错账（TOCTOU）。index 为 1 起的时间倒序序号（= recent 回执的 index）。

    command_id（keyword-only，缺省 None = 无传输幂等语义）：同 id 重放 -> **直接返回
    首次结果**、不再删除、不递增 revision。重放判定在**序号换算之前**——首删后序号已
    漂移，若先换算就会删到另一条（`--index 2` 重放的真实误删面）。`deleted=false` 的
    幂等 no-op **不记回执**（no-op 恒零写入，冻结契约与文档同钉）。
    """
    _validate_delete_locator(entry_id, index)
    full = _load_full(path)
    if command_id is not None:
        replayed = _replay_delete_receipt(full, command_id)
        if replayed is not None:
            log.info(
                "points_delete_replay corr_id=%s command_id=%s entry_id=%s revision=%d",
                uuid.uuid4().hex, command_id, replayed.get("id"), full["revision"])
            return replayed
    target_id = entry_id
    if index is not None:
        entries = full["entries"]          # `_load_full` 已按 (occurred_at, id) 倒序
        if index > len(entries):
            raise ValueError(
                f"delete index {index} out of range "
                f"(ledger holds {len(entries)} entries)")
        target_id = entries[index - 1]["id"]
    if _find_entry(full["entries"], target_id) is None:
        log.info(
            "points_delete corr_id=%s entry_id=%s deleted=false revision=%d balance=%d",
            uuid.uuid4().hex, target_id, full["revision"], full["balance"])
        return {
            "id": target_id,
            "deleted": False,
            "revision": int(full["revision"]),
            "balance": int(full["balance"]),
        }
    # 购买分录删除拒绝（D-15 / EP-E1，fail-closed）：存在性确认之后查 pet.purchase_ids
    # 登记表（唯一识别依据，不按事由字面猜——旧「给小伴买」扣分与未登记分录不受保护），
    # 命中即 deleted=false + undeletable 标记，零写入、不 bump revision、不写回执。
    pet = full.get("pet") or {}
    if target_id in (pet.get("purchase_ids") or []):
        log.info(
            "points_delete_refused corr_id=%s entry_id=%s reason=pet_purchase "
            "revision=%d balance=%d",
            uuid.uuid4().hex, target_id, full["revision"], full["balance"])
        return {
            "id": target_id,
            "deleted": False,
            "undeletable": "pet_purchase",
            "revision": int(full["revision"]),
            "balance": int(full["balance"]),
        }
    full["entries"] = _recompute_chain(
        [entry for entry in full["entries"] if entry["id"] != target_id])
    full["revision"] = int(full["revision"]) + 1
    receipt = {
        "id": target_id,
        "deleted": True,
        "revision": int(full["revision"]),
        "balance": sum(int(entry["delta"]) for entry in full["entries"]),
    }
    if command_id is not None:
        key = _delete_receipt_key(command_id)
        existing = full["receipts"].get(key)
        if isinstance(existing, dict) and "deleted" not in existing:
            # 病态撞键（调用方的 command_id 字面量恰好以命名空间前缀开头，且该裸键已
            # 被 add/deduct 的分录回执占用）：绝不覆盖它——add/deduct 的传输幂等优先，
            # 本条删除回执降级为不持久（下次重放即普通删除，退回无重放守卫生效前的行为）。
            log.warning(
                "points_delete_receipt_degraded corr_id=%s command_id=%s "
                "reason=namespace_collision",
                uuid.uuid4().hex, command_id)
        else:
            full["receipts"][key] = dict(receipt)
    _write_state(path, full)
    revision = receipt["revision"]
    balance = receipt["balance"]

    log.info(
        "points_delete corr_id=%s entry_id=%s deleted=true revision=%d balance=%d",
        uuid.uuid4().hex, target_id, revision, balance)
    return receipt


def delete_entry(path, entry_id=None, *, index=None, command_id=None, now=None) -> dict:
    """删除一条误记分录并按时间序重算全部前后余额（契约 §四 kidpal_points_delete）。

    - 形状合法且存在 -> 移除该分录、全量重算、revision +1，返回回执
      {"id", "deleted": True, "revision", "balance"}（允许负余额 —— OQ-1）；
    - 形状合法但不存在 -> 幂等 no-op：**不写账**、revision 不变、回执 "deleted": False
      （front 据此仍重推对账帧）；
    - 目标是 pet.purchase_ids 登记的购买分录 -> 幂等 no-op：不写账、revision 不变、
      回执 "deleted": False + "undeletable": "pet_purchase"（D-15 / EP-E1 fail-closed）；
    - 非法 id（非 str / 空串 / 纯空白）/ 定位符缺失或重复 / index 非正整数或越界
      -> ValueError（拒绝并审计，**零写入**）。

    定位符二选一：`entry_id`（稳定 id，QQ 通道首选）或 keyword-only `index`（1 起
    时间倒序序号，= recent 回执的 index）。command_id（keyword-only，缺省 None）作
    传输幂等：同 id 重放返首次结果、不二次删除（`delete:<command_id>` 命名空间回执，
    与 add/deduct 的裸 command_id 回执同表隔离）。换算与删除同在一个 `_critical`
    临界区内（`_delete_entry_locked`），防 TOCTOU 删错账。`now`（keyword-only，缺省
    None；261214-pet-k1a-cloud 起收）为调用形状兼容参数——删除不产分录时间戳，本缝
    仅做时钟归一校验、不影响删除语义。
    """
    _validate_delete_locator(entry_id, index)   # 拒绝路径零文件副作用（锁外挡）
    _coerce_now(now)   # 调用形状兼容：注入时钟在场须为 datetime（与写入入口同纪律）
    with _critical(path):
        return _delete_entry_locked(
            path, entry_id=entry_id, index=index, command_id=command_id)


# --------------------------------------------------------------------------- #
# 目标配置存储（S-F6.5 AC1/AC2/AC4 存储半；OQ-2/OQ-3）                           #
# --------------------------------------------------------------------------- #

# 目标命令回执在 state.receipts 里的键命名空间（K4；与 add/deduct 的裸 command_id、
# delete 的 "delete:" 前缀三族互不串味——前缀隔离保证另一族重放查询永远看不到本族回执）。
_TARGET_RECEIPT_PREFIX = "target:"


def _target_receipt_key(command_id: str) -> str:
    return _TARGET_RECEIPT_PREFIX + command_id


def _replay_target_receipt(full: dict, command_id, kind=None):
    """同 command_id 的目标命令重放 -> 首次结果；无回执 / 形状不符 / kind 不符 -> None。

    形状守卫：值必须带 `kind` 键（裸 command_id 被 add/deduct 分录回执占用时绝不
    当目标回执读）；kind 不符（同一 command_id 先 target-add 后 target-delete）= 不是
    同一命令的重试，退回普通执行而不是抛一个错位的「首次结果」。
    """
    if command_id is None:
        return None
    stored = full["receipts"].get(_target_receipt_key(command_id))
    if not isinstance(stored, dict) or "kind" not in stored:
        return None
    if kind is not None and stored.get("kind") != kind:
        return None
    if not isinstance(stored.get("target"), dict):
        return None
    return dict(stored)


def _store_target_receipt(full: dict, command_id, receipt: dict) -> None:
    """记录目标命令回执（**只许在 `_critical` 内调用**）。

    病态撞键守卫：若该前缀键已被非目标回执占用（调用方 command_id 字面量恰好以
    "target:" 开头且该裸键已落 add/deduct 分录回执），绝不覆盖——分录回执的传输
    幂等优先，本条目标回执降级为不持久（下次重放即普通执行，与 delete 同款处理）。
    """
    if command_id is None:
        return
    key = _target_receipt_key(command_id)
    existing = full["receipts"].get(key)
    if isinstance(existing, dict) and "kind" not in existing:
        log.warning(
            "points_target_receipt_key_collision corr_id=%s command_id=%s",
            uuid.uuid4().hex, command_id)
        return
    full["receipts"][key] = dict(receipt)


def _target_command_receipt(path, command_id, kind=None):
    """只读查询：该 command_id 已记录的目标命令回执（无 -> None）。

    写路径未改 K1 三函数的返回形状（既有 unit 逐字断言），CLI 层据本查询取回
    权威 revision：首写 = 本次 bump 后的版本；重放 = 首次写入的版本（同一回执单源）。
    """
    if command_id is None:
        return None
    return _replay_target_receipt(_load_full(path), command_id, kind)


def get_active_target(path) -> dict:
    """当前激活目标（id/name/points/asset 四键）；出厂态（无 state 文件）= 游乐场 100
    （代码内出厂种子，被 state 稀疏覆盖逐项替换后的生效值）。"""
    full = _load_full(path)
    return _resolve_active(full)


def list_targets(path) -> list:
    """预置四项恒在 + 自定义目标（元素为含 id/name/points/asset 的 dict）。"""
    full = _load_full(path)
    return _all_targets(full)


def add_custom_target(path, name, points, *, now=None, command_id=None) -> dict:
    """新增自定义奖励目标（OQ-3：name 非空 str；points 为 5–200 正整数）。

    id 由执行器生成（模型不产）、asset 恒 "sc-flag"（通用标记图）、revision +1。
    越界 / 畸形 raise ValueError 且**不写账**。
    command_id（keyword-only，缺省 None = 无传输幂等语义）：同 id 重放 -> 返回首次
    创建的同一目标（不新增、不重复 bump revision）——QQ 重试不会攒出重复目标。
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("add_custom_target name must be a non-empty string")
    if not _is_int(points):
        raise ValueError(
            f"add_custom_target points must be an integer, got {points!r} (bool excluded)")
    if points < CUSTOM_TARGET_MIN_POINTS or points > CUSTOM_TARGET_MAX_POINTS:
        raise ValueError(
            f"add_custom_target points must be within "
            f"{CUSTOM_TARGET_MIN_POINTS}-{CUSTOM_TARGET_MAX_POINTS}, got {points}")
    _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_target_receipt(full, command_id, "target-add")
            if replayed is not None:
                log.info(
                    "points_target_add_replay corr_id=%s command_id=%s target_id=%s "
                    "revision=%d", uuid.uuid4().hex, command_id,
                    replayed["target"].get("id"), int(full["revision"]))
                return dict(replayed["target"])
        target = {
            "id": _new_target_id(),
            "name": name.strip(),
            "points": int(points),
            "asset": CUSTOM_TARGET_ASSET,
        }
        full["custom_targets"] = list(full["custom_targets"]) + [target]
        full["revision"] = int(full["revision"]) + 1
        _store_target_receipt(full, command_id, {
            "id": target["id"],
            "kind": "target-add",
            "target": dict(target),
            "revision": int(full["revision"]),
        })
        _write_state(path, full)
        revision = int(full["revision"])

    log.info(
        "points_target_added corr_id=%s target_id=%s points=%d revision=%d",
        uuid.uuid4().hex, target["id"], target["points"], revision)
    return dict(target)


def set_active_target(path, target_id, *, now=None, command_id=None) -> dict:
    """切换激活目标：revision +1、不产生任何分录（切目标不自动扣分）；未知 id 拒绝。

    历史兑换分录的 reason 快照是既有事实，切换不改写（arch 场景⑥E / K1L-E4）。
    command_id（keyword-only，缺省 None = 无传输幂等语义）：同 id 重放 -> 返回首次
    切换结果、不重复 bump revision（QQ 重试不会把版本号刷两遍）。
    """
    if not isinstance(target_id, str) or not target_id.strip():
        raise ValueError(
            f"set_active_target target_id must be a non-empty string, got {target_id!r}")
    _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_target_receipt(full, command_id, "target-switch")
            if replayed is not None:
                log.info(
                    "points_target_switch_replay corr_id=%s command_id=%s target_id=%s "
                    "revision=%d", uuid.uuid4().hex, command_id,
                    replayed["target"].get("id"), int(full["revision"]))
                return dict(replayed["target"])
        known_ids = {t["id"] for t in _all_targets(full)}
        if target_id not in known_ids:
            raise ValueError(f"set_active_target unknown target id {target_id!r}")
        full["active_target"] = target_id
        full["revision"] = int(full["revision"]) + 1
        active = _resolve_active(full)
        _store_target_receipt(full, command_id, {
            "id": active["id"],
            "kind": "target-switch",
            "target": dict(active),
            "active_target_id": active["id"],
            "balance": sum(int(e["delta"]) for e in full["entries"]),
            "revision": int(full["revision"]),
        })
        _write_state(path, full)
        revision = int(full["revision"])

    log.info(
        "points_target_active corr_id=%s target_id=%s revision=%d",
        uuid.uuid4().hex, target_id, revision)
    return active


def delete_target(path, target_id, *, now=None, command_id=None) -> dict:
    """删除自定义目标（非激活）：revision +1；预置 / 激活中 / 未知 id 一律拒绝（OQ-2）。

    command_id（keyword-only，缺省 None = 无传输幂等语义）：同 id 重放 -> 返回首次
    删除结果（deleted=true 与首次 revision 原样）、不再删除、不重复 bump revision。
    """
    if not isinstance(target_id, str) or not target_id.strip():
        raise ValueError(
            f"delete_target target_id must be a non-empty string, got {target_id!r}")
    _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_target_receipt(full, command_id, "target-delete")
            if replayed is not None:
                log.info(
                    "points_target_delete_replay corr_id=%s command_id=%s target_id=%s",
                    uuid.uuid4().hex, command_id, replayed["target"].get("id"))
                return {"id": replayed["target"].get("id"), "deleted": True,
                        "revision": int(replayed.get("revision", full["revision"]))}
        if target_id in {t["id"] for t in PRESET_TARGETS}:
            raise ValueError(
                f"delete_target refuses preset target {target_id!r} (presets are constants)")
        if target_id == full["active_target"]:
            raise ValueError(
                f"delete_target refuses active target {target_id!r} "
                "(switch to another target first / 先切换到其他目标再删)")
        remaining = [t for t in full["custom_targets"] if t["id"] != target_id]
        if len(remaining) == len(full["custom_targets"]):
            raise ValueError(f"delete_target unknown target id {target_id!r}")
        removed = next(t for t in full["custom_targets"] if t["id"] == target_id)
        full["custom_targets"] = remaining
        full["revision"] = int(full["revision"]) + 1
        _store_target_receipt(full, command_id, {
            "id": target_id,
            "kind": "target-delete",
            "target": dict(removed),
            "revision": int(full["revision"]),
        })
        _write_state(path, full)
        revision = int(full["revision"])

    log.info(
        "points_target_deleted corr_id=%s target_id=%s revision=%d",
        uuid.uuid4().hex, target_id, revision)
    return {"id": target_id, "deleted": True, "revision": revision}


def set_preset_target_points(path, target_id, points, *, now=None, command_id=None) -> dict:
    """设置某一预置目标的分值（S-F6.5 AC5 / S-F6.4 AC6；**只改分值**）。

    只接受预置 id（自定义 id 与未知 id 一律语义拒绝，OQ-1 预置-only；执行器只认 id、不做
    模糊匹配、不按名称猜目标——奖励名到 id 的解析由 QQ skill 先读只读 ``targets`` 列举取得）。
    分值区间与自定义目标**同一把尺**（CUSTOM_TARGET_MIN/MAX_POINTS，5–200 正整数，bool/float/
    字符串一律拒）。**零分录、不改余额、只 bump revision**——改值只写 ``full["preset_points"]``
    稀疏映射。command_id（keyword-only）：同 id 重放 -> 返回首次结果、不重复 bump（复用
    ``target:`` 命名空间回执，kind = ``target-set-points``）。新分值 == 该 id 的**合并生效值**
    （从 ``_all_targets`` 取，不是种子）-> 诚实 no-op：不写盘、不 bump、不存回执、回执标
    ``unchanged=True``（与 deleted=false / duplicate=true 同族，绝不伪造一次写入）。

    返回该预置项的四键目标（no-op 时附 ``unchanged: True``）。
    """
    if not isinstance(target_id, str) or not target_id.strip():
        raise ValueError(
            f"set_preset_target_points target_id must be a non-empty string, got {target_id!r}")
    if not _is_int(points):
        raise ValueError(
            f"set_preset_target_points points must be an integer, got {points!r} (bool excluded)")
    if points < CUSTOM_TARGET_MIN_POINTS or points > CUSTOM_TARGET_MAX_POINTS:
        raise ValueError(
            f"set_preset_target_points points must be within "
            f"{CUSTOM_TARGET_MIN_POINTS}-{CUSTOM_TARGET_MAX_POINTS}, got {points}")
    _coerce_now(now)
    command_id = _coerce_command_id(command_id)

    with _critical(path):
        full = _load_full(path)
        if command_id is not None:
            replayed = _replay_target_receipt(full, command_id, "target-set-points")
            if replayed is not None:
                log.info(
                    "points_target_set_points_replay corr_id=%s command_id=%s "
                    "target_id=%s revision=%d",
                    uuid.uuid4().hex, command_id,
                    replayed["target"].get("id"), int(full["revision"]))
                return dict(replayed["target"])
        preset_ids = {t["id"] for t in PRESET_TARGETS}
        if target_id not in preset_ids:
            raise ValueError(
                f"set_preset_target_points only accepts preset target ids, got {target_id!r} "
                "(custom/unknown ids are not configurable here)")
        current = next(t for t in _all_targets(full) if t["id"] == target_id)
        current_points = int(current["points"])
        if int(points) == current_points:
            log.info(
                "points_target_set_points corr_id=%s target_id=%s points=%d unchanged=true",
                uuid.uuid4().hex, target_id, current_points)
            return {
                "id": target_id,
                "name": current["name"],
                "points": current_points,
                "asset": current["asset"],
                "unchanged": True,
            }
        full["preset_points"][target_id] = int(points)
        full["revision"] = int(full["revision"]) + 1
        updated = next(t for t in _all_targets(full) if t["id"] == target_id)
        _store_target_receipt(full, command_id, {
            "id": target_id,
            "kind": "target-set-points",
            "target": dict(updated),
            "revision": int(full["revision"]),
        })
        _write_state(path, full)
        revision = int(full["revision"])

    log.info(
        "points_target_set_points corr_id=%s target_id=%s points=%d revision=%d",
        uuid.uuid4().hex, target_id, updated["points"], revision)
    return dict(updated)


# --------------------------------------------------------------------------- #
# 权威载荷生产（完整载荷只由本模块产生；restore 由 front 按通道追加）              #
# --------------------------------------------------------------------------- #


def build_points_home(path) -> dict:
    """契约 §1.3⑦ 完整 points_home 载荷（**不含 restore 键**——restore 归 front 按通道加）。

    target = 当前激活目标（动态；出厂态 == DEFAULT_TARGET 四键，K0 语义零偏移）。
    """
    full = _load_full(path)
    return {
        "view": "points_home",
        "data": {
            "revision": int(full["revision"]),
            "balance": int(full["balance"]),
            "target": _resolve_active(full),
            "recent": [dict(entry) for entry in full["entries"][:HOME_RECENT_MAX]],
        },
    }


def _encode_cursor(entry: dict) -> str:
    """不透明 keyset 游标 = base64url({occurred_at, id})（设备原样回传，不解释内容）。"""
    raw = json.dumps(
        {"occurred_at": entry.get("occurred_at"), "id": entry.get("id")},
        ensure_ascii=False, separators=(",", ":"))
    return base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii")


def _decode_cursor(cursor) -> "dict | None":
    """解码游标；非字符串 / 非 base64 / 非 {occurred_at,id} 形状 -> None（= 非法游标）。"""
    if not isinstance(cursor, str) or not cursor:
        return None
    try:
        raw = base64.urlsafe_b64decode(cursor.encode("ascii"))
        decoded = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, OSError):
        return None
    if not isinstance(decoded, dict):
        return None
    if not isinstance(decoded.get("occurred_at"), str):
        return None
    if not isinstance(decoded.get("id"), str):
        return None
    return decoded


def _validate_limit(limit) -> int:
    if not _is_int(limit):
        raise ValueError(f"points page limit must be an integer, got {limit!r}")
    if limit < PAGE_LIMIT_MIN or limit > PAGE_LIMIT_MAX:
        raise ValueError(
            f"points page limit must be within {PAGE_LIMIT_MIN}-{PAGE_LIMIT_MAX}, got {limit}")
    return limit


def build_points_ledger_page(path, cursor=None, known_revision=None, limit=None) -> dict:
    """契约 §1.3⑧ 完整 points_ledger 载荷（无 restore 键；分页 wire 规则见契约 §四）。

    - cursor 缺省/None = 最新首页（page.reset=True）；
    - 续页按 (occurred_at, id) 时间倒序 keyset 定位，正常续页 page.reset=False；
    - 游标非法/过期，或 known_revision 与当前 revision 不一致 -> 回最新首页且 reset=True
      （插入 / 删除致 revision 变化时设备不得跨版本拼接缓存）；
    - page.total = 全量分录数（不用 items.length 代替）；limit 允许 1–50，越界 ValueError；
    - 空账 -> items=[], page.total=0, balance=0（权威空账，不伪造分录）。
    - 载荷**无 target 字段**（K0 ruling：仅 points_home 强制 target 四键）。
    """
    if limit is None:
        limit = PAGE_LIMIT_DEFAULT
    limit = _validate_limit(limit)

    state = read_state(path)
    revision = int(state["revision"])
    balance = int(state["balance"])
    entries = state["entries"]
    total = len(entries)

    reset = True
    start = 0
    if cursor is not None:
        decoded = _decode_cursor(cursor)
        if decoded is not None:
            boundary = (
                _occurred_seconds(decoded.get("occurred_at")), str(decoded.get("id")))
            version_ok = (known_revision is None
                          or (_is_int(known_revision) and int(known_revision) == revision))
            if version_ok:
                reset = False
                # keyset 续页：严格小于游标键（时间倒序）的第一条即起点。
                start = total
                for idx, entry in enumerate(entries):
                    if _entry_sort_key(entry) < boundary:
                        start = idx
                        break

    window = entries[start:start + limit]
    if reset:
        # 重置页恒从最新一条开始（非法游标 / 版本不符都在此收敛）。
        window = entries[:limit]

    has_more = (start + len(window)) < total
    # next_cursor=None 且 has_more=False = 已到最早一页（契约 §四）；仍有更早一页时
    # 游标 = 本页最后一条的 (occurred_at, id) keyset 键（不用 offset）。
    next_cursor = _encode_cursor(window[-1]) if (window and has_more) else None

    return {
        "view": "points_ledger",
        "data": {
            "revision": revision,
            "balance": balance,
            "items": [dict(entry) for entry in window],
            "page": {
                "total": total,
                "next_cursor": next_cursor,
                "has_more": bool(has_more),
                "reset": bool(reset),
            },
        },
    }


# --------------------------------------------------------------------------- #
# QQ 家长通道 CLI（261104-k3；`python -m gateway.points`，先 cd /opt/kidpal/front）  #
# 六子命令：add | deduct | delete | show | recent | targets                       #
# 回执恒单行 key=value（skill 解析口径与冻结验收同一形态）；拒绝不伪造成功           #
# --------------------------------------------------------------------------- #


class _UsageError(Exception):
    """用法/形状错误（无子命令 / 未知子命令 / 参数缺失或多余 / 非法选项）-> exit 2。

    与语义拒绝（ValueError -> exit 1）分开：exit 2 = 「命令本身没说对，重说一遍」，
    exit 1 = 「命令说清楚了但账本拒绝」（S-F6.4-AC4 一次性可判）。
    """


def _parse_cli_int(raw: str) -> int:
    text = raw.strip() if isinstance(raw, str) else ""
    if not _CLI_INT_RE.match(text):
        raise ValueError(f"points value must be a positive decimal integer, got {raw!r}")
    value = int(text)
    if value <= 0:
        raise ValueError(f"points value must be a positive integer, got {raw!r}")
    return value


def _cli_value(value) -> str:
    """回执值编码：只把空白字符转 `%XX`（中文与标点原样保留）。

    回执是单行 key=value、以空白分词解析（skill 与冻结验收同一口径）；事由含空格时
    只能编码空白位，否则一条回执会被拆成多个 token。值内容不改写、不截断。
    """
    return "".join(f"%{ord(ch):02X}" if ch.isspace() else ch for ch in str(value))


def _emit(stream, text: str) -> None:
    """CLI 行输出——终端编码（如 Windows cp1252）不支持中文时退化为 ASCII 转义，
    绝不让编码异常冒充执行失败。"""
    line = text + "\n"
    try:
        stream.write(line)
    except UnicodeEncodeError:
        stream.write(line.encode("ascii", "backslashreplace").decode("ascii"))


def _cli_usage(stream) -> None:
    _emit(
        stream,
        "usage:\n"
        "  python -m gateway.points add --points N --reason TEXT --command-id ID\n"
        "  python -m gateway.points add <points> <reason>          (legacy positional)\n"
        "  python -m gateway.points deduct --points N --reason TEXT --command-id ID\n"
        "  python -m gateway.points delete --entry-id pt_<hex> --command-id ID\n"
        "  python -m gateway.points delete --index N --command-id ID\n"
        "  python -m gateway.points show\n"
        "  python -m gateway.points recent [--limit N]             (default 5, 1-50)\n"
        "  python -m gateway.points targets\n"
        "  python -m gateway.points target-add --name TEXT --points N --command-id ID\n"
        "  python -m gateway.points target-switch --target-id ID --command-id ID\n"
        "  python -m gateway.points target-delete --target-id ID --command-id ID\n"
        "  python -m gateway.points target-set-points --target-id ID --points N --command-id ID\n"
        f"env: {POINTS_STATE_ENV} = points state file path (required)")


def _parse_flags(args, allowed) -> dict:
    """手写旗标解析（不用 argparse：`--points -3` 必须进语义拒绝而非被当未知选项）。

    未登记 token / 重复旗标 / 旗标缺值 -> _UsageError（exit 2）。
    """
    opts = {}
    position = 0
    while position < len(args):
        token = args[position]
        if token not in allowed:
            raise _UsageError(f"unexpected argument {token!r}")
        if token in opts:
            raise _UsageError(f"duplicate option {token}")
        if position + 1 >= len(args):
            raise _UsageError(f"{token} requires a value")
        opts[token] = args[position + 1]
        position += 2
    return opts


def _require(opts: dict, names) -> None:
    missing = [name for name in names if name not in opts]
    if missing:
        raise _UsageError("missing required option(s): " + ", ".join(missing))


def _entry_receipt_line(command: str, entry: dict, *, revision=None,
                        command_id=None) -> str:
    """成功回执行（单行 key=value；skill 按此解析，不另算权威值）。

    字段：entry_id / delta / 权威余额 / 事由 / **revision** / **command_id**
    （revision 与 command_id 是 K3 补的——skill 要把 command_id 念给家长，让重复
    成为可被发现的事实而非被静默吞掉）。短窗去重回执标 `duplicate=true`。
    """
    suffix = f" command_id={_cli_value(command_id)}" if command_id else ""
    if entry.get("duplicate") is True:
        revision = entry.get("revision") if revision is None else revision
        return (f"points {command} duplicate=true balance={entry.get('balance')} "
                f"revision={revision} reason=already_recorded{suffix}")
    return (f"points {command} ok entry_id={entry['id']} delta={int(entry['delta']):+d} "
            f"balance={int(entry['balance_after'])} "
            f"reason={_cli_value(entry['reason'])} revision={revision}{suffix}")


def _emit_entry_receipt(command: str, state_path: str, entry: dict,
                        command_id) -> int:
    """写成功后回执：revision 取写入后权威状态（同一把锁内的版本已落盘）。"""
    if entry.get("duplicate") is True:
        _emit(sys.stdout, _entry_receipt_line(command, entry, command_id=command_id))
        return 0
    revision = int(read_state(state_path)["revision"])
    _emit(sys.stdout, _entry_receipt_line(
        command, entry, revision=revision, command_id=command_id))
    return 0


def _cmd_add(state_path: str, argv) -> int:
    """`add`：旗标形（--points/--reason/--command-id）或既有位置形 `add <points> <reason>`。"""
    if argv and not argv[0].startswith("--"):
        # K0/K1 既有调用形态零放宽（test_points_e2e_spike / 既有 unit 直接这样调）。
        if len(argv) != 2:
            raise _UsageError("positional form is: add <points> <reason>")
        entry = add_points(state_path, _parse_cli_int(argv[0]), argv[1])
        return _emit_entry_receipt("add", state_path, entry, None)
    opts = _parse_flags(argv, ("--points", "--reason", "--command-id"))
    _require(opts, ("--points", "--reason", "--command-id"))
    entry = add_points(
        state_path, _parse_cli_int(opts["--points"]), opts["--reason"],
        command_id=opts["--command-id"])
    return _emit_entry_receipt("add", state_path, entry, opts["--command-id"])


def _cmd_deduct(state_path: str, argv) -> int:
    """`deduct`：只保留旗标形 `deduct --points N --reason TEXT --command-id ID`。

    砍掉 legacy 位置形（位置形可绕过「事由必填」护栏）。事由由调用方原文承载
    （模型/家长提供的名目），执行器绝不派生「兑换<激活目标名>」；扣分金额与激活目标无关
    （ADR-021）。`--command-id` **必填**（与 add / delete 一致；缺省 = usage error exit 2，
    PDC-A5）——扣分是负向写入，必须可被 command_id 传输幂等重放审计。
    """
    opts = _parse_flags(argv, ("--points", "--reason", "--command-id"))
    _require(opts, ("--points", "--reason", "--command-id"))
    command_id = opts["--command-id"]
    entry = deduct_points(
        state_path, _parse_cli_int(opts["--points"]), opts["--reason"],
        command_id=command_id)
    return _emit_entry_receipt("deduct", state_path, entry, command_id)


def _cmd_delete(state_path: str, argv) -> int:
    """`delete`：`--entry-id` 与 `--index` 互斥且恰给一个；序号由执行器锁内换算。"""
    opts = _parse_flags(argv, ("--entry-id", "--index", "--command-id"))
    _require(opts, ("--command-id",))
    raw_id = opts.get("--entry-id")
    raw_index = opts.get("--index")
    command_id = opts["--command-id"]
    entry_id = None
    index = None
    if (raw_id is None) == (raw_index is None):
        raise ValueError(
            "delete needs exactly one locator: --entry-id pt_<hex> 或 --index <序号>"
            "（序号见 recent 回执）")
    if raw_index is not None:
        text = raw_index.strip()
        if not _CLI_INT_RE.match(text) or int(text) <= 0:
            raise ValueError(f"--index must be a positive integer, got {raw_index!r}")
        index = int(text)
    else:
        entry_id = raw_id.strip() if isinstance(raw_id, str) else raw_id
        if not isinstance(entry_id, str) or not _POINT_ENTRY_ID_RE.match(entry_id):
            raise ValueError(
                f"--entry-id must look like pt_<hex>, got {raw_id!r} "
                "（可用 recent 回执里的 entry_id）")
    receipt = delete_entry(state_path, entry_id, index=index, command_id=command_id)
    # 购买分录删除拒绝（EP-E1 CLI 面）：undeletable=pet_purchase 的幂等 no-op 族，
    # exit 0（非语义拒绝）；回执在该分支追加 undeletable= 键——QQ skill 据它区分
    # 「已不在」（通用 deleted=false）与「不能删」（D-15）。
    undeletable = receipt.get("undeletable")
    suffix = f" undeletable={_cli_value(undeletable)}" if undeletable else ""
    _emit(sys.stdout,
          f"points delete ok deleted={str(bool(receipt['deleted'])).lower()} "
          f"entry_id={_cli_value(receipt['id'])} revision={int(receipt['revision'])} "
          f"balance={int(receipt['balance'])} "
          f"command_id={_cli_value(command_id)}{suffix}")
    return 0


def _cmd_show(state_path: str, argv) -> int:
    """`show`：只读单行（余额 / 版本 / 分录数 / 激活目标三键）。不创建 state 文件。"""
    if argv:
        raise _UsageError("show takes no arguments")
    state = read_state(state_path)
    target = get_active_target(state_path)
    _emit(sys.stdout,
          f"points show balance={int(state['balance'])} "
          f"revision={int(state['revision'])} "
          f"entries_total={len(state['entries'])} "
          f"active_target_id={_cli_value(target['id'])} "
          f"active_target_name={_cli_value(target['name'])} "
          f"active_target_points={int(target['points'])}")
    return 0


def _cmd_recent(state_path: str, argv) -> int:
    """`recent [--limit N]`：每条一行，**index 与 entry_id 同行**（index 1 = 最新）。

    序号→id 的换算权收在执行器手里：模型只许把 recent 打出来的 entry_id 回喂
    `delete --entry-id`，不得自己推断或编造 id。
    """
    opts = _parse_flags(argv, ("--limit",))
    limit = RECENT_LIMIT_DEFAULT
    if "--limit" in opts:
        text = opts["--limit"].strip()
        if not _CLI_INT_RE.match(text):
            raise ValueError(f"--limit must be an integer, got {opts['--limit']!r}")
        limit = int(text)
        if limit < PAGE_LIMIT_MIN or limit > PAGE_LIMIT_MAX:
            raise ValueError(
                f"--limit must be within {PAGE_LIMIT_MIN}-{PAGE_LIMIT_MAX}, got {limit}")
    state = read_state(state_path)
    for position, entry in enumerate(state["entries"][:limit], 1):
        _emit(sys.stdout,
              f"recent index={position} entry_id={_cli_value(entry['id'])} "
              f"delta={int(entry['delta']):+d} "
              f"balance_before={int(entry['balance_before'])} "
              f"balance_after={int(entry['balance_after'])} "
              f"reason={_cli_value(entry['reason'])} "
              f"occurred_at={_cli_value(entry['occurred_at'])}")
    return 0


def _cmd_targets(state_path: str, argv) -> int:
    """`targets`：只读列举预置四目标 + 自定义目标（id/name/points/asset）。"""
    if argv:
        raise _UsageError("targets takes no arguments")
    for target in list_targets(state_path):
        _emit(sys.stdout,
              f"target id={_cli_value(target['id'])} "
              f"name={_cli_value(target['name'])} "
              f"points={int(target['points'])} "
              f"asset={_cli_value(target['asset'])}")
    return 0


# --------------------------------------------------------------------------- #
# 目标配置子命令（K4；扁平动词——模型说得出、家长念得出）                          #
# 回执恒单行 key=value，且**禁带 delta= / entry_id=**（防模型误读为记账）：       #
# target-add     target_id= name= points= revision= command_id=              #
# target-switch  target_id= active_target_id= balance= revision= command_id= #
# target-delete  target_id= deleted=true revision= command_id=               #
# target-set-points  target_id= name= points= balance= revision= command_id= #
# --------------------------------------------------------------------------- #


def _receipt_revision(state_path: str, command_id, receipt: dict) -> int:
    """权威版本号：优先取本 command_id 的回执（首次写入时点），否则取当前状态。"""
    revision = receipt.get("revision") if isinstance(receipt, dict) else None
    if revision is None:
        revision = read_state(state_path)["revision"]
    return int(revision)


def _cmd_target_add(state_path: str, argv) -> int:
    """`target-add --name TEXT --points N --command-id ID`：预置场景外的自定义奖励。

    5–200 正整数的范围校验**不在此重复**——单源 = add_custom_target（越界 ValueError
    -> exit 1、锁外零写入）；本函数只做旗标解析与回执装配。
    """
    opts = _parse_flags(argv, ("--name", "--points", "--command-id"))
    _require(opts, ("--name", "--points", "--command-id"))
    command_id = opts["--command-id"]
    target = add_custom_target(
        state_path, opts["--name"], _parse_cli_int(opts["--points"]),
        command_id=command_id)
    receipt = _target_command_receipt(state_path, command_id, "target-add") or {}
    _emit(sys.stdout,
          f"points target-add ok target_id={_cli_value(target['id'])} "
          f"name={_cli_value(target['name'])} points={int(target['points'])} "
          f"revision={_receipt_revision(state_path, command_id, receipt)} "
          f"command_id={_cli_value(command_id)}")
    return 0


def _cmd_target_switch(state_path: str, argv) -> int:
    """`target-switch --target-id ID --command-id ID`：切换唯一激活目标（零分录）。

    回执回显 **balance**——切换不扣分是家长可对账的事实，模型不得自行推断余额。
    """
    opts = _parse_flags(argv, ("--target-id", "--command-id"))
    _require(opts, ("--target-id", "--command-id"))
    command_id = opts["--command-id"]
    active = set_active_target(state_path, opts["--target-id"], command_id=command_id)
    receipt = _target_command_receipt(state_path, command_id, "target-switch") or {}
    balance = receipt.get("balance")
    if balance is None:
        balance = read_state(state_path)["balance"]
    _emit(sys.stdout,
          f"points target-switch ok target_id={_cli_value(active['id'])} "
          f"active_target_id={_cli_value(active['id'])} balance={int(balance)} "
          f"revision={_receipt_revision(state_path, command_id, receipt)} "
          f"command_id={_cli_value(command_id)}")
    return 0


def _cmd_target_delete(state_path: str, argv) -> int:
    """`target-delete --target-id ID --command-id ID`：删除自定义目标（非激活）。"""
    opts = _parse_flags(argv, ("--target-id", "--command-id"))
    _require(opts, ("--target-id", "--command-id"))
    command_id = opts["--command-id"]
    result = delete_target(state_path, opts["--target-id"], command_id=command_id)
    receipt = _target_command_receipt(state_path, command_id, "target-delete") or {}
    _emit(sys.stdout,
          f"points target-delete ok target_id={_cli_value(result['id'])} deleted=true "
          f"revision={_receipt_revision(state_path, command_id, receipt)} "
          f"command_id={_cli_value(command_id)}")
    return 0


def _cmd_target_set_points(state_path: str, argv) -> int:
    """`target-set-points --target-id ID --points N --command-id ID`：设置预置目标分值。

    只改分值、零分录、不改余额、只 bump revision（S-F6.5-AC5）。5–200 区间校验**不在此
    重复**——单源 = set_preset_target_points（越界 ValueError -> exit 1、锁外零写入）；本函数
    只做旗标解析与回执装配。``--points`` 必须是十进制整数（非整数 = 用法错误 exit 2，不进入
    执行器语义层）；同值 no-op 回执追加 ``unchanged=true``。
    """
    opts = _parse_flags(argv, ("--target-id", "--points", "--command-id"))
    _require(opts, ("--target-id", "--points", "--command-id"))
    command_id = opts["--command-id"]
    text = opts["--points"].strip()
    if not _CLI_INT_RE.match(text):
        raise _UsageError(
            f"--points must be a positive decimal integer, got {opts['--points']!r}")
    target = set_preset_target_points(
        state_path, opts["--target-id"], int(text), command_id=command_id)
    receipt = _target_command_receipt(state_path, command_id, "target-set-points") or {}
    balance = read_state(state_path)["balance"]
    suffix = " unchanged=true" if target.get("unchanged") is True else ""
    _emit(sys.stdout,
          f"points target-set-points ok target_id={_cli_value(target['id'])} "
          f"name={_cli_value(target['name'])} points={int(target['points'])} "
          f"balance={int(balance)} "
          f"revision={_receipt_revision(state_path, command_id, receipt)} "
          f"command_id={_cli_value(command_id)}{suffix}")
    return 0


_CLI_COMMANDS = {
    "add": _cmd_add,
    "deduct": _cmd_deduct,
    "delete": _cmd_delete,
    "show": _cmd_show,
    "recent": _cmd_recent,
    "targets": _cmd_targets,
    "target-add": _cmd_target_add,
    "target-switch": _cmd_target_switch,
    "target-delete": _cmd_target_delete,
    "target-set-points": _cmd_target_set_points,
}


def main(argv=None) -> int:
    """`python -m gateway.points <子命令>` 入口（先 `cd /opt/kidpal/front`）。

    退出码三分：0 = 成功（含短窗去重 / 删除幂等 no-op 回执）；1 = 语义拒绝（非法值、
    歧义定位、越界、扣分护栏不过——**零写入**、说明走 stderr、stdout 无成功回执）；
    2 = 用法/环境错误（无/未知子命令、参数缺失或多余、`KIDPAL_POINTS_STATE` 未设）。

    state 路径单源 = os.environ[POINTS_STATE_ENV]（与 front 同一 env 名，无第二账本）；
    本模块是唯一 writer——CLI 从不替调用方判断两次命令「像重复就不调」（传输幂等与
    短窗语义去重都由执行器在锁内裁决）。
    """
    args = list(sys.argv[1:] if argv is None else argv)
    state_path = os.environ.get(POINTS_STATE_ENV)
    if not state_path:
        _emit(
            sys.stderr,
            f"points: {POINTS_STATE_ENV} is not set — refusing to write "
            "(no state file configured, no second ledger)")
        return 2
    if not args:
        _cli_usage(sys.stderr)
        return 2
    command = args[0]
    handler = _CLI_COMMANDS.get(command)
    if handler is None:
        _emit(sys.stderr, f"points: unknown subcommand {command!r}")
        _cli_usage(sys.stderr)
        return 2
    try:
        return handler(state_path, args[1:])
    except _UsageError as exc:
        _emit(sys.stderr, f"points {command}: {exc}")
        _cli_usage(sys.stderr)
        return 2
    except ValueError as exc:
        # 语义拒绝：不写账、不伪造成功回执（S-F6.4-AC4 一次性可判）。
        _emit(sys.stderr, f"points {command} rejected: {exc}")
        return 1
    except OSError as exc:
        # 持久化层硬失败（磁盘/权限）：同样不伪造成功，说明写 stderr。
        _emit(sys.stderr, f"points {command} failed: {exc}")
        return 1


if __name__ == "__main__":  # pragma: no cover — module CLI entry
    raise SystemExit(main())
