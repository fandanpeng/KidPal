"""Frozen acceptance tests — TaskPackage 261128-pfd-cloud-deduct（server 面 · 确认环云端半）。

承载 story = S-F6.3（设备语音记账与扣分）AC1 / AC3 / AC4 / AC5 / AC6 的**云端半** +
S-F6.4（QQ 家长记账）AC1 的确认环旁路半（QQ 不走确认环，但共用同一 deduct_points 执行器）。
本件是 W1「确认环云端半」与「四条拒绝沿可见」的冻结承载件（changeManifest 第 20 项；
命名沿 261103 批 K1/K2 各自新建 acceptance 件的先例）。

上游冻结 = delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md（FROZEN，D-01..D-16）
+ 本包 reviewed plan delivery/taskpackages/261128-pfd-cloud-deduct/plan.md（铁律约束 +
验收方向 PDC-A1 / PDC-B1..B8）+ 契约 docs/contracts/interface-contract.md §1.3⑨ points_confirm
/ §1.4 deduct_points 行 + 表后段 / §1.5 第 3、7 条 / §四 kidpal_points_confirm（均 2026-11-28
frozen landed）+ ADR-022（扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」的
写确认环）。

Scope of record（acceptanceRef PDC-A1 / PDC-B1..B8；PDC-A4 live-shape 冒烟归 builder 落
server/tests/test_points_ledger_units.py，见交付报告归属说明）:
  PDC-A1 deduct_points 三护栏（≤ 当前余额 / 事由必填 / 永不扣成负）在执行器单源真跑。
  PDC-B1 完整确认往返：投 control/deduct_points 薄意图 -> front 建 pending（state.json 字节
        不变）+ 下发恰一帧 points_confirm（五键齐、无 restore、balance_after=当前余额−points、
        command_id front 生成）+ 回投 kidpal_points_confirm{decision:ok} -> 落账恰一条
        delta=−points + 恰一帧 points_home 带权威新余额。
  PDC-B2 pending 易失：state.json 无新键、字节不变；换连接后原 pending 不恢复、迟到回执零落账。
  PDC-B3 超时沿：注入时钟越过 timeout_sec -> pending 丢弃、零落账、零 points_home、恰一次语音；
        取消决策 -> 零落账、恰一次轻回应；超时/取消后迟到 ok 回执零落账（不得把超时当确认）。
  PDC-B4 四条拒绝沿（缺事由 / 超余额 / 畸形意图 / 确认超时）各一条独立断言，每条同时满足
        「一次语音注入 + 零 points_home 帧 + 零分录 + state.json 零写入」。
  PDC-B5 注入降级不阻断（无引擎腿 / 注入抛异常）：拦截消费与拒绝语义不变，绝不因说不了话而
        放行落账。
  PDC-B6 points_confirm 来源门禁与决定类恒拒：VALID_VIEWS 扩到 10、POINTS_SOURCE_GATED_VIEWS
        含 points_confirm、引擎 display 流完整帧拒转 / self_push 放行、四个网关决定类 relay 恒拒、
        self_push 对 deduct_points 恒拒、SELF_PUSH_EXEMPT 零改动；含**单元级直断**
        validate_display(points_confirm, self_push=True)==True 与 self_push=False 必拒
        （D-1 _points_floor 死路的机械兜底——只 mock 调用计数接不住）。
  PDC-B7 redeem_points 一个版本显式拒绝：front 收到 control/redeem_points -> 不静默、不当
        deduct 执行、拒绝 + 一次语音说明。
  PDC-B8 结构化拒绝回执由执行器单源产生（结构化 + 含可播报数值），front 只装配话术、
        不返回裸异常字符串——只钉三性质，不钉 reason code 字面（D-07 spec-silent 留根）。

===========================================================================
FROZEN OFFLINE CONTRACT（builder MUST implement；纯 python / 离线可跑 / 导入期零网络 I/O）

  A) server/gateway/points.py · deduct_points(path, points, reason, *, now=None, command_id=None)
     - 以既有 redeem_points（:656-717，261124 后的现号）为模板，逐项保留：正整数门
       （bool 排除）-> _coerce_now / _coerce_command_id -> with _critical(path) -> command_id
       重放 -> 短窗去重（_find_duplicate(full, -int(points), reason, now_dt)）-> _recompute_chain
       -> revision +1 -> 回执落表 -> _write_state（tmp + os.replace 原子写）。
     - 三处换向：① 删 _resolve_active + 目标锁（金额任意、名目任意，不存在「等于激活目标
       分值」判据）；② reason 改入参并做非空校验（绝不回退 f"兑换{active['name']}"，函数体内
       不得出现 _resolve_active / _all_targets / _default_active_id / PRESET_TARGETS /
       DEFAULT_TARGET 任一字面——F-07 残余形态 (b) 兜底）；③ 余额护栏改
       `if int(points) > int(full["balance"]): raise`（恰好等于余额放行），使扣分路径永不产生
       负余额（S-F6.3-AC3 + 契约 §1.3⑦ 生产纪律）。
     - 拒绝以**结构化回执**返回（reason code + 可播报数值：当前余额 / 还差多少），由执行器单源
       产生（建议 PointsReject(ValueError) 子类，保既有 except ValueError 语义零偏移）；front
       只查表装配话术、不另算数值、不返回裸异常字符串（D-06 / 契约 §1.5 第 7 条）。
     - kind 日志 = deduct。

  B) server/gateway/front/front_app.py · 确认环云端半
     - _POINTS_CONTROL_ACTIONS 增 deduct_points（并保留 redeem_points 供一个版本显式拒绝）。
     - _consume_points_intent 对 deduct_points：
         校验（points 正整数非 bool 且 reason 非空 str 且 points ≤ 当前余额）——
         合法：建立 command_id、按**本连接**持有 pending（command_id -> {points, reason}，
         不落盘、不进 state.json、跨连接不恢复；形具沿 _POINTS_OBSERVED 的 weakref.WeakKeyDictionary
         / 属性回退），依 points.py 只读状态算 balance_after = 当前余额 − points，经
         _push_display_payload(self_push=True) 下发恰一帧 points_confirm（五键齐、**无 restore 键**），
         同刻经 _send_engine_leg_frames 注入一句确认提示语（kidpal_speak；D-05）；**零落账**。
         拒绝（缺事由 / 超余额 / points 非正整数）：不落账、不推 points_home、不建 pending、
         不推 points_confirm，注入恰一次如实说明（可播报，含真实余额等数值）。
         redeem_points：不静默、不当 deduct 执行——拒绝 + 一句语音说明（PDC-B7）。
     - 上行 kidpal_points_confirm 挂 _consume_kidpal_control（:1480 同函数段）：
         按**本连接**权威校验 pending 存在且未超时（不信载荷 session_id / 数值）；decision=ok
         且 pending 有效 -> 交 points.py deduct_points 执行（金额与事由以 pending 为准，设备
         不回传数值）-> 推恰一帧 points_home（**不带 restore**，主动跳积分本页）+ 播报真实结果；
         decision=cancel 或超时 -> 不落账、不跳页、注入一句轻回应；不在 pending 集合内 /
         跨连接 / 超时后迟到的回执一律拒绝零落账（防伪造确认的唯一机制）。
     - 超时巡检：独立常量 POINTS_CONFIRM_TIMEOUT_SEC（缺省 10；权威 = arch §6.5 第 4 条），
         挂既有 tick 循环；注入时钟（now=datetime）越过窗口 -> pending 丢弃、零落账、零
         points_home、恰一次轻回应。离线 seam = `_points_confirm_sweep(now=None)`（镜像
         _story_timeout_sweep(now=None)）或折入既有 `_story_timeout_sweep(now=None)`；本件
         按 getattr 优先取专门 seam、退既有 sweep（二者皆缺 = 设计态红）。
     - 语音注入复用 front_app.py:1091-1100 同款链（build_speech_injection 返 None 静默跳过 /
        无引擎腿或 _send_engine_leg_frames 抛异常 = 降级留痕、绝不外抛炸连接、绝不因说不了话
        而放行落账）。

  C) server/gateway/display_schema.py · 来源门禁与白名单（D-04）
     - VALID_VIEWS 增 points_confirm（9->10，既有 9 零偏移）。
     - POINTS_SOURCE_GATED_VIEWS 增 points_confirm；_points_floor 增 elif view=="points_confirm"
       分支校验五键（command_id 非空 str / points 正整数非 bool / reason 非空 str /
       balance_after 整数非 bool / timeout_sec 正数非 bool），末尾 fail-closed 默认分支（不得
       放行未知 view）；else 兜底收窄为 elif view=="points_ledger"（**这是 D-1 死路**：只把
       points_confirm 加进集合而不加分支，会让每帧落进 else # points_ledger 兜底、因缺 page 键
       被拒、front 静默零帧）。
     - GATEWAY_DECISION_CONTROL_ACTIONS 成员换代：redeem_points -> deduct_points（保留既有
       end_session / start_organizing / add_points）；SELF_PUSH_EXEMPT_CONTROL_ACTIONS
       **零改动**（仍 {start_organizing, end_session}）。

Shape authority = docs/contracts/interface-contract.md §1.3⑨（points_confirm 五键、无 restore、
生产纪律）+ §1.4（deduct_points 行 + 表后段截获执行类恒拒）+ §1.5 第 3 条白名单 9->10 与第 7 条
（拒绝结构化单源）+ §四 kidpal_points_confirm（command_id 闭集、设备不回传数值、隐式 ack）+
docs/requirements.md v1.73 S-F6.3 / S-F6.4 / NFR-OFF-1 + docs/architecture.md §5.2 场景⑥A 拒绝沿 /
§5.4 :300 pending 掉电即失 / §6.5 第 4 条超时 + ADR-021 / ADR-022。

契约条目 ↔ 验收断言 的强度申报（acceptance-evidence「契约条目 ↔ 齿 的强度申报」节）：

| 契约 / 决策条目 | 承载断言 | 性质档 |
|---|---|---|
| 契约 §1.3⑨ points_confirm 五键 / 无 restore / balance_after=余额−points / command_id front 生成 | test_pdc_b1（帧逐键真跑）+ test_pdc_b6（白名单/floor 真门） | 行为级 + 机制级（floor 死路机械兜底） |
| 契约 §四 kidpal_points_confirm 隐式 ack（decision=ok -> 落账 + points_home） | test_pdc_b1（完整往返落账真跑） | 行为级 |
| D-12 pending 易失（不落盘 / 跨连接不恢复） | test_pdc_b2（state 字节 + 换连接真跑） | 行为级（掉电即失归真机轮，GAP 半） |
| D-08 / arch §6.5-4 超时丢弃不落账 | test_pdc_b3（注入时钟 sweep + 迟到回执） | 行为级 |
| 缺陷1（front 拒绝静默）/ D-06 / S-F6.3-AC3 拒绝可见 | test_pdc_b4（四沿各一语音 + 零帧 + 零写） | 行为级 |
| D-05 / ADR-003 注入降级不阻断 | test_pdc_b5（无腿 / 抛异常） | 行为级 |
| D-04 / 契约 §1.5-3 白名单 9->10 + 来源门禁 + 决定类恒拒 | test_pdc_b6（真门真跑 + 单元直断） | 机制级 + 行为级 |
| ADR-021 决策② / 契约 §1.4 表后段 redeem_points 一个版本显式拒绝 | test_pdc_b7（不静默、不当 deduct 执行） | 行为级 |
| D-06 / D-07 结构化拒绝单源（含可播报数值，不钉字面形状） | test_pdc_b8（执行器单源 + 数值传递） | 行为级 |
| S-F6.3-AC3 单笔 ≤ 余额 / 事由必填 / 永不扣成负 | test_pdc_a1（三护栏真跑 + 边界） | 行为级 |

弱于契约处（显式缺口，不得当已兑现）:
  GAP-PDC-1 确认环真机往返（弹窗出现 → 按键 → 上行回执 → 落账 → 屏上余额变化）= W2 真机收口轮
        第一取证项；本件只钉云端半（假设备 WS，EQ-1 直调），**不得声称任何孩子可见结果**（F-08）。
  GAP-PDC-2 掉电 / 进程重启后 pending 真消失 = 真机轮目击；本件以「换连接（新建 websocket）不
        恢复 + state 无新键」承载易失语义的离线近似。
  GAP-PDC-3 语音话术措辞 = 实现自由（D-07 spec-silent）；本件只钉「恰一次注入 + 含可播报数值」，
        不钉逐字文案。
  GAP-PDC-4 超时巡检接线的真实 tick 生命周期（谁调、以何周期调）= 部署/泵接线面；本件只钉
        sweep 单拍行为（镜像 _story_timeout_sweep 先例）。
  GAP-PDC-5 设备不回传数值的防伪造全链（真设备真回执）= W2 真机轮；本件以「pending 以 front
        持有为准、跨连接/迟到/伪造 cid 零落账」承载离线近似。

行为等价假设（显式；不写即默认不成立）:
  EQ-1 「_consume_points_intent / _consume_kidpal_control 直调 = 泵上行/下行真实消费路径」
        （K2D EQ-1 / M4K1 同款驱动形态；PDC-B1 另走 pump_upstream_to_client +
        pump_client_to_upstream 两拍真泵验证 relay 路径，其余沿直调）。
  EQ-2 「_push_display_payload 下发帧 = 设备实际收帧形状」（K0 EQ-1：kidpal/display mcp 信封 +
        view/data 双 String wire）。
  EQ-3 「注入引擎腿 = 模型可听通道」（_send_engine_leg_frames 单源；人耳到听归真机轮）。
  EQ-4 「sweep 注入时钟 now=datetime = 真 tick 的墙钟推进」（镜像 _story_timeout_sweep(now=None)
        先例；若实现用单调时钟，需在此 seam 上同时支持 datetime，见 GAP-PDC-4）。
  EQ-5 「tmp 目录 state.json = /opt/kidpal/points/state.json 同一文件语义」。

Coverage map (acceptanceRef -> test):
  PDC-A1 -> test_pdc_a1_deduct_points_three_guardrails
  PDC-B1 -> test_pdc_b1_full_confirm_roundtrip
  PDC-B2 -> test_pdc_b2_pending_ephemeral_no_persist_cross_connection
  PDC-B3 -> test_pdc_b3_timeout_discard_not_confirm
  PDC-B4 -> test_pdc_b4_reject_paths_visible_zero_write
  PDC-B5 -> test_pdc_b5_injection_degrade_not_blocking
  PDC-B6 -> test_pdc_b6_points_confirm_source_gate_and_decision_reject
  PDC-B7 -> test_pdc_b7_redeem_points_explicit_reject
  PDC-B8 -> test_pdc_b8_structured_reject_executor_single_source

Run protocol（offline；-m "not live" 可跑；文件名两点须 importlib 模式）:
  python -m pytest -q --import-mode=importlib -m "not live" \\
      server/acceptance/test_points_deduct_confirm.acceptance.py

REVISION LOG
  2026-12-02 初版冻结（acceptance-author；PDC-A1 + PDC-B1..B8 server 离线层；跨端真机往返
             半归 W2 收口轮、不落本文件）。授权载体三处并存：契约 §1.3⑨ / §四 kidpal_points_confirm
             （答为什么） + PROPOSAL D-01..D-16（答授权哪个包） + 本包 plan.md「验收方向」
             PDC-A1/PDC-B1..B8（答本包怎么钉）。设计态红 = points.py 无 deduct_points /
             display_schema 白名单未扩 points_confirm / front 无确认环 pending 与四条拒绝沿
             语音注入。四个敏感变异点预指名：单笔 ≤ 余额护栏、事由必填护栏、pending 超时不落账、
             拒绝沿零 points_home 帧。
"""

from __future__ import annotations

import asyncio
import contextlib
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone as dt_timezone
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
GATEWAY_DIR = SERVER / "gateway"
FRONT_APP = GATEWAY_DIR / "front" / "front_app.py"
POINTS_PY = GATEWAY_DIR / "points.py"

SIDE_CHANNEL_TYPE = "kidpal_display_blocks"
SPEECH_TYPE = "kidpal_speak"
POINTS_STATE_ENV = "KIDPAL_POINTS_STATE"


# --------------------------------------------------------------------------- #
# Module loading (missing/unimportable = RED for missing behaviour)           #
# --------------------------------------------------------------------------- #

_points_module_cache = None
_front_module_cache = None


def _points_module():
    """server/gateway/points.py 纯模块。deduct_points 缺席 = 设计态红。"""
    global _points_module_cache
    if _points_module_cache is not None:
        return _points_module_cache
    if not POINTS_PY.is_file():
        raise AssertionError(
            "PDC RED: server/gateway/points.py 不在世 —— 扣分执行器（D-01）未实现。")
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.points as pts  # noqa: PLC0415 — offline import, cached
    _points_module_cache = pts
    return pts


def _ensure_fastapi_stub() -> None:
    try:
        import fastapi  # noqa: F401

        if isinstance(getattr(fastapi, "FastAPI", None), type):
            return
    except ImportError:
        pass

    class _PermissiveModule(ModuleType):
        def __getattr__(self, name):  # noqa: D105
            return Mock()

    class _StubFastAPI:
        def __init__(self, *args, **kwargs):  # noqa: D107
            pass

        def _identity(self, *args, **kwargs):
            def deco(fn):
                return fn

            return deco

        get = post = websocket = _identity

    stub = _PermissiveModule("fastapi")
    stub.WebSocketDisconnect = type("WebSocketDisconnect", (Exception,), {})
    stub.HTTPException = type("HTTPException", (Exception,), {})
    stub.FastAPI = _StubFastAPI
    sys.modules["fastapi"] = stub
    if "fastapi.responses" not in sys.modules:
        sys.modules["fastapi.responses"] = _PermissiveModule("fastapi.responses")


def _load_front_app():
    global _front_module_cache
    if _front_module_cache is not None:
        return _front_module_cache
    if not FRONT_APP.is_file():
        return None, "server/gateway/front/front_app.py missing —— 网关接线面不在世。"
    _ensure_fastapi_stub()
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    try:
        spec = importlib.util.spec_from_file_location("kidpal_front_app_pdc", FRONT_APP)
        if spec is None or spec.loader is None:
            return None, "front_app.py not loadable"
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _front_module_cache = (mod, None)
        return mod, None
    except Exception as e:  # noqa: BLE001 — import error = RED, not a crash
        return None, (f"front_app.py failed to import: {e!r}. 冻结口径：离线可装载"
                      "（import 期零网络 I/O；fastapi 缺席走本地 stub）。")


def _front():
    mod, err = _load_front_app()
    if mod is None:
        raise AssertionError("PDC RED: " + err)
    return mod


def _display_schema():
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.display_schema as ds  # noqa: PLC0415
    return ds


@contextlib.contextmanager
def _front_with_points(points_dir):
    front = _front()
    old_path = getattr(front, "POINTS_STATE_PATH", None)
    front.POINTS_STATE_PATH = str(Path(points_dir) / "state.json")
    try:
        yield front
    finally:
        if old_path is None:
            front.__dict__.pop("POINTS_STATE_PATH", None)
        else:
            front.POINTS_STATE_PATH = old_path


# --------------------------------------------------------------------------- #
# I/O doubles（K0/K2D / M4K1 冻结 seam 同款形态）                                #
# --------------------------------------------------------------------------- #


class _FakeUpstream:
    """Engine ws leg double: async-iterable of preloaded frames, records .send()."""

    def __init__(self, frames=()):
        self._frames = list(frames)
        self._pos = 0
        self.sent = []

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self._pos >= len(self._frames):
            raise StopAsyncIteration
        frame = self._frames[self._pos]
        self._pos += 1
        return frame

    async def send(self, message):
        self.sent.append(message)


class _FakeEngineLeg:
    """Engine ws leg double with optional failing send（注入降级 PDC-B5 用）。"""

    def __init__(self, fail_send=False):
        self.sent = []
        self.fail_send = fail_send

    async def send(self, message):
        if self.fail_send:
            raise RuntimeError("simulated engine leg failure")
        self.sent.append(message)


class _FakeDeviceSocket:
    """Device ws leg double: starlette-style receive dicts + send_text/send_bytes."""

    def __init__(self, incoming=(), disconnect_exc=None):
        self._incoming = list(incoming)
        self._pos = 0
        self._disconnect_exc = disconnect_exc or RuntimeError
        self.sent_text = []
        self.sent_bytes = []

    async def receive(self):
        if self._pos >= len(self._incoming):
            raise self._disconnect_exc()
        msg = self._incoming[self._pos]
        self._pos += 1
        return msg

    async def send_text(self, text):
        self.sent_text.append(text)

    async def send_bytes(self, data):
        self.sent_bytes.append(data)


# --------------------------------------------------------------------------- #
# Parsers（设备 wire = {"type":"mcp","payload":<envelope>}；view/data 双 String）#
# --------------------------------------------------------------------------- #


def _mcp_envelopes(sent_text):
    out = []
    for text in sent_text:
        try:
            frame = json.loads(text)
        except (TypeError, ValueError):
            continue
        if isinstance(frame, dict) and frame.get("type") == "mcp":
            out.append(frame.get("payload") or {})
    return out


def _display_payloads(sent_text):
    out = []
    for env in _mcp_envelopes(sent_text):
        args = (env.get("params") or {}).get("arguments") or {}
        data = args.get("data")
        try:
            decoded = json.loads(data) if isinstance(data, str) else None
        except (TypeError, ValueError):
            decoded = None
        out.append({"view": args.get("view"), "data": decoded})
    return out


def _view_frames(sent_text, view):
    return [p for p in _display_payloads(sent_text) if p.get("view") == view]


def _points_home_frames(sent_text):
    return _view_frames(sent_text, "points_home")


def _points_confirm_frames(sent_text):
    return _view_frames(sent_text, "points_confirm")


def _engine_frames(leg):
    out = []
    for text in leg.sent:
        try:
            frame = json.loads(text)
        except (TypeError, ValueError):
            continue
        if isinstance(frame, dict):
            out.append(frame)
    return out


def _speech_frames(leg):
    return [f for f in _engine_frames(leg) if f.get("type") == SPEECH_TYPE]


def _entry_keys_ok(entry) -> bool:
    return (isinstance(entry, dict)
            and set(entry.keys()) == {"id", "delta", "reason", "occurred_at",
                                      "balance_before", "balance_after"}
            and isinstance(entry["id"], str) and entry["id"]
            and isinstance(entry["delta"], int) and not isinstance(entry["delta"], bool)
            and isinstance(entry["reason"], str)
            and isinstance(entry["occurred_at"], str) and entry["occurred_at"]
            and isinstance(entry["balance_before"], int)
            and not isinstance(entry["balance_before"], bool)
            and isinstance(entry["balance_after"], int)
            and not isinstance(entry["balance_after"], bool))


def _deduct_block(points, reason):
    return json.dumps({"view": "control",
                       "data": {"action": "deduct_points", "points": points,
                                "reason": reason}}, ensure_ascii=False)


def _seed(front, points, reason="攒分"):
    """向 front 的 state 预置余额（同一 POINTS_STATE_PATH 单源）。"""
    _points_module().add_points(front.POINTS_STATE_PATH, points, reason)


def _intercept(front, dev, payload, upstream):
    """直调截获缝（EQ-1）：返回 consumed bool。"""
    return asyncio.run(front._consume_points_intent(dev, payload, upstream=upstream))


def _confirm(front, dev, sid, command_id, decision, upstream):
    """直调上行消费缝（EQ-1）：投 kidpal_points_confirm。"""
    obj = {"session_id": sid, "type": "kidpal_points_confirm",
           "command_id": command_id, "decision": decision}
    return asyncio.run(front._consume_kidpal_control(sid, obj, dev, upstream=upstream))


def _require_seam(name):
    front = _front()
    fn = getattr(front, name, None)
    if fn is None:
        raise AssertionError(
            f"PDC RED: front_app.py 无 {name} —— 扣分确认环云端半的该缝未落地（设计态红）。")
    return fn


def _drive_timeout(front, timeout_extra_s=None):
    """驱动超时巡检一拍：优先专门 seam，退既有 _story_timeout_sweep（皆缺 = 红）。"""
    sweep = getattr(front, "_points_confirm_sweep", None)
    if sweep is None:
        sweep = getattr(front, "_story_timeout_sweep", None)
    if sweep is None:
        raise AssertionError(
            "PDC RED: front_app.py 既无 _points_confirm_sweep 也无 _story_timeout_sweep —— "
            "扣分 pending 超时巡检缝缺席（D-08 无法机械验证）。")
    timeout = timeout_extra_s
    if timeout is None:
        timeout = int(getattr(front, "POINTS_CONFIRM_TIMEOUT_SEC", 10) or 10) + 5
    now_dt = datetime.now(dt_timezone.utc) + timedelta(seconds=int(timeout))
    return asyncio.run(sweep(now=now_dt))


def _two_phase_confirm_roundtrip(front, sid, block, decision):
    """两拍真泵：下行 relay（建 pending + 下发 points_confirm）-> 上行消费（回执 -> 落账）。

    同一 device socket 贯穿两拍（pending 按 websocket 持有）；返回 (upstream, dev, command_id,
    第一拍后 state 字节快照由调用方自行抓取)。保留为确认环驱动工具（PDC-B1 内联两拍以在
    两拍间抓 state 字节快照；本 helper 供后续需要紧凑驱动的场景）。"""
    up = _FakeUpstream(frames=[json.dumps({"type": SIDE_CHANNEL_TYPE, "blocks": [block]},
                                          ensure_ascii=False)])
    dev = _FakeDeviceSocket()
    asyncio.run(front.pump_upstream_to_client(up, dev, sid))  # 第一拍（下行 relay）
    confirms = _points_confirm_frames(dev.sent_text)
    command_id = None
    if confirms:
        command_id = (confirms[0].get("data") or {}).get("command_id")
    if command_id is not None and decision is not None:
        obj = {"session_id": sid, "type": "kidpal_points_confirm",
               "command_id": command_id, "decision": decision}
        dev._incoming = [{"type": "websocket.receive",
                          "text": json.dumps(obj, ensure_ascii=False)}]
        dev._pos = 0
        asyncio.run(front.pump_client_to_upstream(dev, up, sid))  # 第二拍（上行消费）
    return up, dev, command_id


# =========================================================================== #
# PDC-A1 — deduct_points 三护栏（执行器单源真跑）                                #
# =========================================================================== #


class PdcA1DeductGuardrailsAcceptance(unittest.TestCase):
    """PDC-A1: 单笔 ≤ 当前余额（恰好相等放行）/ 事由必填（绝不回退兑换<目标>）/ 永不扣成负。"""

    maxDiff = None

    # coverage: PDC-A1 / S-F6.3-AC3 + D-01 + D-02 + F-07 残余形态 (b)
    def test_pdc_a1_deduct_points_three_guardrails(self):
        pts = _points_module()
        deduct = getattr(pts, "deduct_points", None)
        self.assertTrue(
            callable(deduct),
            "PDC-A1 RED: points.py 无 deduct_points —— 扣分执行器未落地（D-01；"
            "redeem_points 退役、负向写入新入口缺席）。")
        # ---- 护栏一：单笔 ≤ 当前余额（余额 3 说扣 5 -> ValueError 且零落账）------
        with tempfile.TemporaryDirectory(prefix="pdc_a1_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 3, "攒分")
            before = pts.read_state(state)
            with self.assertRaises(ValueError,
                                   msg="PDC-A1 RED: 余额 3 说扣 5 未拒绝 —— 单笔 ≤ 当前余额"
                                       "护栏（S-F6.3-AC3）被破，扣分会把余额扣成负。"):
                deduct(state, 5, "兑换铅笔")
            after = pts.read_state(state)
            self.assertEqual(len(after["entries"]), len(before["entries"]),
                             "PDC-A1 RED: 超余额拒绝仍落账 —— 拒绝必须零分录。")
            self.assertEqual(after["balance"], before["balance"],
                             "PDC-A1 RED: 超余额拒绝动了余额。")
            self.assertEqual(after["revision"], before["revision"],
                             "PDC-A1 RED: 超余额拒绝递增了 revision —— 拒绝零计数。")
        # ---- 护栏一·边界：恰好等于余额放行（余额 5 扣 5 -> 余额 0、非负）---------
        with tempfile.TemporaryDirectory(prefix="pdc_a1eq_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 5, "攒分")
            entry = deduct(state, 5, "兑换铅笔")
            self.assertTrue(_entry_keys_ok(entry),
                            f"PDC-A1 RED: 扣分分录非六键冻结形状: {entry!r}。")
            self.assertEqual(entry["delta"], -5, "PDC-A1 RED: 扣分 delta 非 −points。")
            self.assertEqual(entry["balance_before"], 5, "PDC-A1 RED: 扣前余额非 5。")
            self.assertEqual(entry["balance_after"], 0, "PDC-A1 RED: 扣后余额非 0。")
            self.assertEqual(entry["reason"], "兑换铅笔",
                             "PDC-A1 RED: 分录事由非入参原文 —— 事由必须由入参承载、"
                             "不得被改写。")
            self.assertGreaterEqual(entry["balance_after"], 0,
                                    "PDC-A1 RED: 扣分路径产生了负余额 —— 护栏保证 ≥ 0。")
        # ---- 护栏二：事由必填（空 / 空白 / None / 非 str -> ValueError 零分录）---
        with tempfile.TemporaryDirectory(prefix="pdc_a1r_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 50, "攒分")
            before = pts.read_state(state)
            for bad_reason in ("", "   ", None, 123):
                with self.assertRaises(
                        ValueError,
                        msg=f"PDC-A1 RED: 事由={bad_reason!r} 未拒绝 —— 事由必填护栏"
                            "（S-F6.3-AC3）被破；且必须拒绝、绝不回退成 f\"兑换{激活名}\""
                            "写下一笔孩子没要求的分录（F-07 残余形态 (b)）。"):
                    deduct(state, 5, bad_reason)
            self.assertEqual(pts.read_state(state), before,
                             "PDC-A1 RED: 缺事由拒绝路径动了账本 —— 零分录零计数。")
        # ---- 护栏二·绝不回退兑换<目标>：合法扣分事由即入参，非激活目标名派生 ----
        with tempfile.TemporaryDirectory(prefix="pdc_a1n_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 50, "攒分")
            entry = deduct(state, 5, "弄坏玩具")
            self.assertEqual(entry["reason"], "弄坏玩具",
                             "PDC-A1 RED: 扣分事由非入参原文 —— 疑似回退了"
                             " f\"兑换{激活名}\"（F-07 残余形态 (b) 语义陷阱）。")
        # ---- 护栏三 + 入参门：points 非正整数 / bool -> ValueError 零分录 ---------
        with tempfile.TemporaryDirectory(prefix="pdc_a1p_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 50, "攒分")
            before = pts.read_state(state)
            for bad_points in (0, -5, True, 1.5, "5"):
                with self.assertRaises(
                        ValueError,
                        msg=f"PDC-A1 RED: points={bad_points!r} 未拒绝（正整数门 / "
                            "bool 排除）。"):
                    deduct(state, bad_points, "兑换铅笔")
            self.assertEqual(pts.read_state(state), before,
                             "PDC-A1 RED: 非法分值拒绝路径动了账本。")


# =========================================================================== #
# PDC-B1 — 完整确认往返（两拍真泵）                                              #
# =========================================================================== #


class PdcB1ConfirmRoundtripAcceptance(unittest.TestCase):
    """PDC-B1: deduct 薄意图 -> pending（字节不变）+ points_confirm -> 回执 -> 落账 -> points_home。"""

    maxDiff = None

    # coverage: PDC-B1 / D-03 + D-04 + 契约 §1.3⑨ + §四 kidpal_points_confirm
    def test_pdc_b1_full_confirm_roundtrip(self):
        with tempfile.TemporaryDirectory(prefix="pdc_b1_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")               # 余额 70 -> 扣 5 -> 预期 65
                before = state.read_bytes()
                sid = "sess-pdc-b1"
                # ---- 第一拍：下行 relay 建 pending + 下发 points_confirm --------
                up = _FakeUpstream(frames=[json.dumps(
                    {"type": SIDE_CHANNEL_TYPE, "blocks": [_deduct_block(5, "兑换铅笔")]},
                    ensure_ascii=False)])
                dev = _FakeDeviceSocket()
                asyncio.run(front.pump_upstream_to_client(up, dev, sid))
                # 第一拍后零落账：state.json 字节与 seed 后一致（pending 不落盘）
                self.assertEqual(
                    state.read_bytes(), before,
                    "PDC-B1 RED: 建 pending 阶段改写了 state.json —— 确认前不得落账、"
                    "pending 不得落盘（D-03 / D-12）。")
                confirms = _points_confirm_frames(dev.sent_text)
                speech_phase1 = len(_speech_frames(up))   # 第一拍注入的确认提示语数
                cid = (confirms[0].get("data") or {}).get("command_id") if confirms else None
                if cid is not None:
                    # ---- 第二拍：回投 kidpal_points_confirm{decision:ok} ----------
                    obj = {"session_id": sid, "type": "kidpal_points_confirm",
                           "command_id": cid, "decision": "ok"}
                    dev._incoming = [{"type": "websocket.receive",
                                      "text": json.dumps(obj, ensure_ascii=False)}]
                    dev._pos = 0
                    asyncio.run(front.pump_client_to_upstream(dev, up, sid))
                self.assertEqual(
                    len(confirms), 1,
                    f"PDC-B1 RED: 设备腿收 points_confirm {len(confirms)} 帧（应恰一帧）"
                    " —— front 未对合法 deduct 薄意图下发确认帧。")
                cd = confirms[0].get("data") or {}
                for key in ("command_id", "points", "reason", "balance_after", "timeout_sec"):
                    self.assertIn(key, cd,
                                  f"PDC-B1 RED: points_confirm 缺五键之一 {key!r}"
                                  f"（契约 §1.3⑨）。实得 {cd!r}。")
                self.assertNotIn("restore", cd,
                                 "PDC-B1 RED: points_confirm 带 restore 键 —— 覆盖层演出帧"
                                 "无 restore（契约 §1.3⑨；arch §5.1.1）。")
                self.assertEqual(cd.get("points"), 5, "PDC-B1 RED: points 非扣分绝对值。")
                self.assertEqual(cd.get("reason"), "兑换铅笔", "PDC-B1 RED: reason 非入参原文。")
                self.assertEqual(cd.get("balance_after"), 65,
                                 f"PDC-B1 RED: balance_after {cd.get('balance_after')!r} != "
                                 "当前余额 70 − points 5 = 65（契约 §1.3⑨ front 只读预览值）。")
                self.assertIsInstance(cid, str, "PDC-B1 RED: command_id 非字符串。")
                self.assertTrue(cid, "PDC-B1 RED: command_id 为空 —— 设备回传闭集键缺席。")
                self.assertIsInstance(cd.get("timeout_sec"), (int, float),
                                      "PDC-B1 RED: timeout_sec 非数值。")
                # 确认提示语同刻注入（D-05：确认提示语由 front 注入、与确认帧同刻；非模型文本）
                self.assertEqual(
                    speech_phase1, 1,
                    f"PDC-B1 RED: 下发确认帧同刻注入 {speech_phase1} 句语音"
                    "（应恰一句确认提示语；D-05 / ADR-003）。")
                # ---- 第二拍后：恰一条 delta=−5 + 恰一帧 points_home 带新余额 ----
                st = _points_module().read_state(str(state))
                self.assertEqual(len(st["entries"]), 2,
                                 f"PDC-B1 RED: 确认后分录数 {len(st['entries'])}（应 2："
                                 "seed + 扣分）—— 回执未触发落账。")
                negs = [e for e in st["entries"] if e["delta"] < 0]
                self.assertEqual(len(negs), 1, "PDC-B1 RED: 负向分录非恰一条。")
                self.assertEqual(negs[0]["delta"], -5, "PDC-B1 RED: 扣分分录 delta 非 −5。")
                self.assertEqual(negs[0]["reason"], "兑换铅笔",
                                 "PDC-B1 RED: 落账事由非 pending 持有的原文。")
                self.assertEqual(st["balance"], 65, "PDC-B1 RED: 确认后权威余额非 65。")
                homes = _points_home_frames(dev.sent_text)
                self.assertEqual(len(homes), 1,
                                 f"PDC-B1 RED: 确认后 points_home 下发 {len(homes)} 帧"
                                 "（应恰一帧）—— 设备看不到权威新余额。")
                hdata = homes[0].get("data") or {}
                self.assertEqual(hdata.get("balance"), 65,
                                 "PDC-B1 RED: points_home 余额非权威新余额 65。")
                self.assertNotIn("restore", hdata,
                                 "PDC-B1 RED: 确认成功 points_home 带 restore —— 应主动跳"
                                 "积分本页展示新余额（契约 §四；不带 restore）。")


# =========================================================================== #
# PDC-B2 — pending 易失（不落盘 / 跨连接不恢复 / 迟到回执零落账）                 #
# =========================================================================== #


class PdcB2PendingEphemeralAcceptance(unittest.TestCase):
    """PDC-B2: state.json 无新键、字节不变；换连接后 pending 不恢复、原 cid 迟到回执零落账。"""

    maxDiff = None

    # coverage: PDC-B2 / D-12 + arch §5.4 :300（pending 掉电即失、跨连接不恢复）
    def test_pdc_b2_pending_ephemeral_no_persist_cross_connection(self):
        with tempfile.TemporaryDirectory(prefix="pdc_b2_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                before = state.read_bytes()
                sid = "sess-pdc-b2"
                dev1 = _FakeDeviceSocket()
                up = _FakeUpstream()
                consumed = _intercept(front, dev1,
                                      {"view": "control",
                                       "data": {"action": "deduct_points", "points": 5,
                                                "reason": "兑换铅笔"}}, up)
                self.assertTrue(consumed, "PDC-B2 RED: 合法 deduct 薄意图未被消费拦截。")
                confirms = _points_confirm_frames(dev1.sent_text)
                self.assertEqual(len(confirms), 1, "PDC-B2 RED: 未下发确认帧。")
                cid = (confirms[0].get("data") or {}).get("command_id")
                # ---- pending 不落盘：state 字节与 seed 后一致，且 cid 不出现 -------
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B2 RED: 建 pending 改写了 state.json —— pending 必须"
                                 "不落盘（D-12）。")
                self.assertNotIn(
                    cid.encode("utf-8"), state.read_bytes(),
                    "PDC-B2 RED: pending 的 command_id 出现在 state.json —— pending 不得进"
                    "持久结构（D-12）。")
                # ---- 换连接（新 websocket）后原 pending 不恢复：迟到 ok 回执零落账 ---
                dev2 = _FakeDeviceSocket()
                _confirm(front, dev2, sid, cid, "ok", up)
                st = _points_module().read_state(str(state))
                self.assertEqual(len(st["entries"]), 1,
                                 "PDC-B2 RED: 换连接后迟到回执产生了落账 —— pending 跨连接"
                                 "被恢复 = 幽灵确认（D-12 违约）。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B2 RED: 跨连接伪造确认改写了 state.json。")
                self.assertEqual(_points_home_frames(dev2.sent_text), [],
                                 "PDC-B2 RED: 跨连接迟到回执推了 points_home —— 不得伪造"
                                 "成功回执。")


# =========================================================================== #
# PDC-B3 — 超时 / 取消沿（丢弃不落账、不得把超时当确认）                          #
# =========================================================================== #


class PdcB3TimeoutAcceptance(unittest.TestCase):
    """PDC-B3: 注入时钟越过 timeout_sec -> pending 丢弃、零落账、零 home、恰一次语音；取消同型。"""

    maxDiff = None

    # coverage: PDC-B3 / D-08 + arch §6.5-4 + 契约 §1.3⑨ timeout_sec + PROPOSAL §5 第 1 项目 4
    def test_pdc_b3_timeout_discard_not_confirm(self):
        with tempfile.TemporaryDirectory(prefix="pdc_b3_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                before = state.read_bytes()
                sid = "sess-pdc-b3"
                dev = _FakeDeviceSocket()
                up = _FakeUpstream()
                # 建 pending（同一连接）
                _intercept(front, dev,
                           {"view": "control",
                            "data": {"action": "deduct_points", "points": 5,
                                     "reason": "兑换铅笔"}}, up)
                confirms = _points_confirm_frames(dev.sent_text)
                self.assertEqual(len(confirms), 1, "PDC-B3 RED: 未下发确认帧。")
                cid = (confirms[0].get("data") or {}).get("command_id")
                speech_before = len(_speech_frames(up))
                # 允许 sweep 找到本连接引擎腿（若实现按 _alert_legs 归腿）
                register = getattr(front, "_register_alert_legs", None)
                if callable(register):
                    register(dev, up)
                # ---- 驱动超时巡检（注入时钟越过 timeout_sec）---------------------
                _drive_timeout(front)
                speech_after_sweep = len(_speech_frames(up))   # sweep 单拍注入数快照
                # 超时丢弃 -> 迟到 ok 回执零落账（不得把超时当确认）
                _confirm(front, dev, sid, cid, "ok", up)
                st = _points_module().read_state(str(state))
                self.assertEqual(len(st["entries"]), 1,
                                 "PDC-B3 RED: 超时后迟到 ok 回执仍落账 —— 把超时当确认"
                                 "= fail-safe 翻成 fail-dangerous（D-08 违约）。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B3 RED: 超时路径改写了 state.json。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B3 RED: 超时路径推了 points_home —— 超时不得伪造成功回执。")
                # 超时给恰一次轻回应（以 sweep 单拍为界；不含迟到回执可能注入）
                self.assertEqual(
                    speech_after_sweep - speech_before, 1,
                    f"PDC-B3 RED: 超时轻回应注入 {speech_after_sweep - speech_before} 次"
                    "（应恰一次；S-F6.3-AC4 取消/超时给一句轻回应）。")
        # ---- 取消决策（decision=cancel）：零落账、恰一次轻回应 ------------------
        with tempfile.TemporaryDirectory(prefix="pdc_b3c_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                before = state.read_bytes()
                sid = "sess-pdc-b3c"
                dev = _FakeDeviceSocket()
                up = _FakeUpstream()
                _intercept(front, dev,
                           {"view": "control",
                            "data": {"action": "deduct_points", "points": 5,
                                     "reason": "兑换铅笔"}}, up)
                conf = _points_confirm_frames(dev.sent_text)
                cid = (conf[0].get("data") or {}).get("command_id") if conf else None
                speech_before = len(_speech_frames(up))
                _confirm(front, dev, sid, cid, "cancel", up)
                st = _points_module().read_state(str(state))
                self.assertEqual(len(st["entries"]), 1,
                                 "PDC-B3 RED: cancel 决策仍落账。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B3 RED: cancel 决策改写了 state.json。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B3 RED: cancel 决策推了 points_home。")
                self.assertEqual(
                    len(_speech_frames(up)) - speech_before, 1,
                    "PDC-B3 RED: cancel 决策的轻回应非恰一次（S-F6.3-AC4）。")


# =========================================================================== #
# PDC-B4 — 四条拒绝 / 超时沿（每条：一次语音 + 零 home + 零分录 + state 零写）      #
# =========================================================================== #


class PdcB4RejectPathsAcceptance(unittest.TestCase):
    """PDC-B4: 缺事由 / 超余额 / 畸形意图 / 确认超时 四沿各一独立断言（可见且零落账）。"""

    maxDiff = None

    def _assert_reject(self, front, state, reason_label, payload, upstream, dev):
        """三拦截拒绝通用断言：一次语音、零 points_confirm / points_home 帧、零分录、state 零写。"""
        before = state.read_bytes() if state.exists() else None
        consumed = _intercept(front, dev, payload, upstream)
        self.assertTrue(consumed,
                        f"PDC-B4 RED: [{reason_label}] 拒绝未被消费拦截（控制帧会透传设备）。")
        self.assertEqual(_points_confirm_frames(dev.sent_text), [],
                         f"PDC-B4 RED: [{reason_label}] 拒绝仍下发 points_confirm —— 非法"
                         "扣分不得进入确认环。")
        self.assertEqual(_points_home_frames(dev.sent_text), [],
                         f"PDC-B4 RED: [{reason_label}] 拒绝仍推 points_home —— 孩子会看到"
                         "一次没有发生的记账（成功回执伪造面；守卫 (iv) 同判据）。")
        speech = _speech_frames(upstream)
        self.assertEqual(len(speech), 1,
                         f"PDC-B4 RED: [{reason_label}] 拒绝语音注入 {len(speech)} 次"
                         "（应恰一次）—— 拒绝必须对孩子可见、不静默（缺陷1 收口；S-F6.3-AC3）。")
        after = state.read_bytes() if state.exists() else None
        self.assertEqual(after, before,
                         f"PDC-B4 RED: [{reason_label}] 拒绝路径改写了 state.json —— 零写入。")

    # coverage: PDC-B4 / 缺陷1（front_app.py:1069-1073 静默拒绝收口）+ D-06 + S-F6.3-AC3
    def test_pdc_b4_reject_paths_visible_zero_write(self):
        # ---- 缺事由 -----------------------------------------------------------
        with tempfile.TemporaryDirectory(prefix="pdc_b4r_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                self._assert_reject(
                    front, state, "缺事由",
                    {"view": "control",
                     "data": {"action": "deduct_points", "points": 5}},
                    _FakeUpstream(), _FakeDeviceSocket())
        # ---- 超余额（余额 3 说扣 5）------------------------------------------
        with tempfile.TemporaryDirectory(prefix="pdc_b4o_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 3, "攒分")
                self._assert_reject(
                    front, state, "超余额",
                    {"view": "control",
                     "data": {"action": "deduct_points", "points": 5, "reason": "兑换铅笔"}},
                    _FakeUpstream(), _FakeDeviceSocket())
        # ---- 畸形意图（points 非正整数）--------------------------------------
        with tempfile.TemporaryDirectory(prefix="pdc_b4m_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                self._assert_reject(
                    front, state, "畸形意图",
                    {"view": "control",
                     "data": {"action": "deduct_points", "points": 0, "reason": "兑换铅笔"}},
                    _FakeUpstream(), _FakeDeviceSocket())
        # ---- 确认超时 ---------------------------------------------------------
        with tempfile.TemporaryDirectory(prefix="pdc_b4t_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                before = state.read_bytes()
                sid = "sess-pdc-b4t"
                dev = _FakeDeviceSocket()
                up = _FakeUpstream()
                _intercept(front, dev,
                           {"view": "control",
                            "data": {"action": "deduct_points", "points": 5,
                                     "reason": "兑换铅笔"}}, up)
                conf = _points_confirm_frames(dev.sent_text)
                cid = (conf[0].get("data") or {}).get("command_id") if conf else None
                register = getattr(front, "_register_alert_legs", None)
                if callable(register):
                    register(dev, up)
                speech_before = len(_speech_frames(up))
                _drive_timeout(front)
                speech_after_sweep = len(_speech_frames(up))
                _confirm(front, dev, sid, cid, "ok", up)   # 迟到回执不得当确认
                self.assertEqual(speech_after_sweep - speech_before, 1,
                                 "PDC-B4 RED: [确认超时] 轻回应非恰一次（sweep 单拍）。")
                st = _points_module().read_state(str(state))
                self.assertEqual(len(st["entries"]), 1,
                                 "PDC-B4 RED: [确认超时] 超时后仍未零落账。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B4 RED: [确认超时] state.json 被改写。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B4 RED: [确认超时] 超时路径推了 points_home。")


# =========================================================================== #
# PDC-B5 — 注入降级不阻断（无引擎腿 / 注入抛异常）                                #
# =========================================================================== #


class PdcB5InjectionDegradeAcceptance(unittest.TestCase):
    """PDC-B5: 无引擎腿或注入抛异常 -> 降级留痕、拦截消费与拒绝语义不变、绝不放行落账。"""

    maxDiff = None

    # coverage: PDC-B5 / D-05 + ADR-003 + NFR-OFF-1
    def test_pdc_b5_injection_degrade_not_blocking(self):
        # ---- 无引擎腿（upstream=None）：拒绝仍消费、零落账、零帧，不外抛 ---------
        with tempfile.TemporaryDirectory(prefix="pdc_b5n_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 3, "攒分")
                before = state.read_bytes()
                dev = _FakeDeviceSocket()
                consumed = asyncio.run(
                    front._consume_points_intent(
                        dev,
                        {"view": "control",
                         "data": {"action": "deduct_points", "points": 5, "reason": "兑换铅笔"}},
                        upstream=None))
                self.assertTrue(consumed,
                                "PDC-B5 RED: 无引擎腿时拒绝未被消费拦截（应不阻断拦截消费）。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B5 RED: 无引擎腿拒绝仍推 points_home。")
                self.assertEqual(_points_confirm_frames(dev.sent_text), [],
                                 "PDC-B5 RED: 无引擎腿超余额拒绝仍下发确认帧。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B5 RED: 无引擎腿时拒绝仍落账 —— 说不了话不得放行落账。")
        # ---- 注入抛异常：拒绝仍消费、零落账、零帧，不外抛炸连接 -----------------
        with tempfile.TemporaryDirectory(prefix="pdc_b5f_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 3, "攒分")
                before = state.read_bytes()
                dev = _FakeDeviceSocket()
                failing = _FakeEngineLeg(fail_send=True)
                consumed = _intercept(
                    front, dev,
                    {"view": "control",
                     "data": {"action": "deduct_points", "points": 5, "reason": "兑换铅笔"}},
                    failing)
                self.assertTrue(consumed,
                                "PDC-B5 RED: 注入抛异常时拒绝未被消费拦截（异常外抛炸连接）。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B5 RED: 注入失败时拒绝仍推 points_home。")
                self.assertEqual(state.read_bytes(), before,
                                 "PDC-B5 RED: 注入失败时拒绝仍落账 —— 绝不因说不了话而放行。")


# =========================================================================== #
# PDC-B6 — points_confirm 来源门禁与决定类恒拒（含单元级直断）                    #
# =========================================================================== #


class PdcB6SourceGateAcceptance(unittest.TestCase):
    """PDC-B6: 白名单 9->10、来源门禁、决定类 relay 恒拒 / self_push 对 deduct 恒拒。"""

    maxDiff = None

    VALID_CONFIRM = {"view": "points_confirm",
                     "data": {"command_id": "ptc_x", "points": 5, "reason": "兑换铅笔",
                              "balance_after": 65, "timeout_sec": 10}}

    # coverage: PDC-B6 / D-04 + 契约 §1.5 第 3 条（:272）+ F-06
    def test_pdc_b6_points_confirm_source_gate_and_decision_reject(self):
        ds = _display_schema()
        views = getattr(ds, "VALID_VIEWS", None)
        self.assertIsInstance(views, (set, frozenset),
                              "PDC-B6 RED(infra): VALID_VIEWS 缺失。")
        self.assertIn("points_confirm", views,
                      "PDC-B6 RED: 白名单未增 points_confirm —— 白名单 9->10 未落（契约"
                      " §1.5 第 3 条）。")
        self.assertEqual(len(set(views)), 10,
                         f"PDC-B6 RED: 白名单基数 {len(set(views))} != 10。")
        gated = getattr(ds, "POINTS_SOURCE_GATED_VIEWS", None)
        self.assertIsInstance(gated, (set, frozenset), "PDC-B6 RED: POINTS_SOURCE_GATED_VIEWS 缺失。")
        self.assertIn("points_confirm", gated,
                      "PDC-B6 RED: points_confirm 未进 POINTS_SOURCE_GATED_VIEWS —— 来源门禁"
                      "缺席（引擎侧完整帧可透传设备 = 来源伪造面）。")

        # ---- 单元级直断（D-1 _points_floor 死路的机械兜底）----------------------
        ok_self, reason_self = ds.validate_display(dict(self.VALID_CONFIRM), self_push=True)
        self.assertTrue(
            ok_self,
            f"PDC-B6 RED: 合法五键 points_confirm 在 self_push=True 下被拒 ({reason_self}) —— "
            "_points_floor 未加 points_confirm 分支（每帧落进 else#points_ledger 兜底、缺 page "
            "键被拒、front 静默零帧 = 确认环死路；D-1）。")
        ok_relay, _ = ds.validate_display(dict(self.VALID_CONFIRM))
        self.assertFalse(
            ok_relay,
            "PDC-B6 RED: 引擎 display 流来源的完整 points_confirm 通过 relay 门 —— 来源门禁"
            "缺失（完整帧仅 front 自推可下发，契约 §1.5 第 3 条）。")
        # 失败闭合：缺键的 points_confirm 即便 self_push 也拒
        ok_bad, _ = ds.validate_display(
            {"view": "points_confirm",
             "data": {"points": 5, "reason": "兑换铅笔"}}, self_push=True)
        self.assertFalse(ok_bad,
                         "PDC-B6 RED: 缺 command_id 的畸形 points_confirm 在 self_push 下被放行"
                         " —— floor 未 fail-closed（畸形帧入板盲渲染）。")

        # ---- 四个网关决定类 relay 恒拒 + self_push 对 deduct_points 恒拒 ----------
        decision = getattr(ds, "GATEWAY_DECISION_CONTROL_ACTIONS", None)
        self.assertIsInstance(decision, (set, frozenset),
                              "PDC-B6 RED: GATEWAY_DECISION_CONTROL_ACTIONS 缺失。")
        for action in ("add_points", "deduct_points", "end_session", "start_organizing"):
            self.assertIn(action, decision,
                          f"PDC-B6 RED: 网关决定类集合不含 {action!r}。")
            self.assertFalse(
                ds.validate_display({"view": "control", "data": {"action": action}})[0],
                f"PDC-B6 RED: relay 路径放行 control/{action} —— 伪造/注入破口（契约 §1.4）。")
        self.assertNotIn("redeem_points", decision,
                         "PDC-B6 RED: 已退役的 redeem_points 仍在网关决定类 —— 契约 §1.5 第 3 条"
                         "已明写其退役。")
        self.assertFalse(
            ds.validate_display({"view": "control", "data": {"action": "deduct_points"}},
                                self_push=True)[0],
            "PDC-B6 RED: control/deduct_points 借 self_push 放行 —— 截获执行类控制帧不发任何"
            "一端（契约 §1.4；设备只消费执行后权威积分视图）。")
        # ---- SELF_PUSH_EXEMPT 零改动：仍只 start_organizing / end_session --------
        exempt = getattr(ds, "SELF_PUSH_EXEMPT_CONTROL_ACTIONS", None)
        self.assertEqual(set(exempt or ()), {"start_organizing", "end_session"},
                         f"PDC-B6 RED: SELF_PUSH_EXEMPT_CONTROL_ACTIONS 被改动（实得 "
                         f"{exempt!r}）—— 截获执行类仍恒拒、豁免口不得扩。")


# =========================================================================== #
# PDC-B7 — redeem_points 一个版本显式拒绝（不静默、不当 deduct 执行）              #
# =========================================================================== #


class PdcB7RedeemRejectAcceptance(unittest.TestCase):
    """PDC-B7: front 收到 control/redeem_points -> 不静默、不当 deduct 执行、拒绝 + 一次语音。"""

    maxDiff = None

    # coverage: PDC-B7 / ADR-021 决策② + 契约 §1.4 表后段（:262）
    def test_pdc_b7_redeem_points_explicit_reject(self):
        with tempfile.TemporaryDirectory(prefix="pdc_b7_") as tmp:
            with _front_with_points(tmp) as front:
                state = Path(front.POINTS_STATE_PATH)
                _seed(front, 70, "攒分")
                before = state.read_bytes()
                dev = _FakeDeviceSocket()
                up = _FakeUpstream()
                consumed = _intercept(
                    front, dev,
                    {"view": "control",
                     "data": {"action": "redeem_points", "points": 5}}, up)
                self.assertTrue(
                    consumed,
                    "PDC-B7 RED: control/redeem_points 未被消费拦截 —— 会透传设备（控制帧"
                    "不得下发任何一端）。")
                self.assertEqual(
                    state.read_bytes(), before,
                    "PDC-B7 RED: redeem_points 被当 deduct 执行、落了账 —— 契约 §1.4 表后段"
                    "要求显式拒绝、不当 deduct_points 执行（ADR-021）。")
                self.assertEqual(_points_confirm_frames(dev.sent_text), [],
                                 "PDC-B7 RED: redeem_points 进入了确认环（被当 deduct 处理）。")
                self.assertEqual(_points_home_frames(dev.sent_text), [],
                                 "PDC-B7 RED: redeem_points 拒绝仍推 points_home。")
                self.assertEqual(
                    len(_speech_frames(up)), 1,
                    f"PDC-B7 RED: redeem_points 拒绝语音注入 {len(_speech_frames(up))} 次"
                    "（应恰一次）—— 一个版本内不得静默（ADR-021 决策②）。")


# =========================================================================== #
# PDC-B8 — 结构化拒绝回执由执行器单源产生（含可播报数值）                         #
# =========================================================================== #


class PdcB8StructuredRejectAcceptance(unittest.TestCase):
    """PDC-B8: 拒绝回执结构化 + 含可播报数值 + 执行器单源；front 只装配话术不返回裸异常串。"""

    maxDiff = None

    # coverage: PDC-B8 / D-06 + D-07 + arch §5.1.2（:207）+ 契约 §1.5 第 7 条（:276）
    def test_pdc_b8_structured_reject_executor_single_source(self):
        pts = _points_module()
        deduct = getattr(pts, "deduct_points", None)
        self.assertTrue(callable(deduct), "PDC-B8 RED: points.py 无 deduct_points。")
        with tempfile.TemporaryDirectory(prefix="pdc_b8_") as tmp:
            state = str(Path(tmp) / "state.json")
            pts.add_points(state, 3, "攒分")
            # ---- 性质一：结构化 —— 超余额拒绝抛 ValueError（保既有 except 语义）----
            exc = None
            try:
                deduct(state, 5, "兑换铅笔")
            except ValueError as e:  # noqa: PERF203 — 结构化异常契约面
                exc = e
            self.assertIsNotNone(
                exc, "PDC-B8 RED: 超余额未抛 ValueError —— 执行器拒绝非结构化。")
            # ---- 性质二：含可播报数值 —— 异常携带真实余额（front 可据此播报）------
            exc_text = str(exc)
            self.assertIn(
                "3", exc_text,
                f"PDC-B8 RED: 拒绝异常未携带当前余额可播报数值（实得 {exc_text!r}）—— "
                "front 无权威数值可播报（D-06「含可播报数值」被破）。")
            # ---- 性质三：执行器单源 —— front 拒绝语音含经执行器上报的同一真实余额 --
            with tempfile.TemporaryDirectory(prefix="pdc_b8w_") as tmpw:
                with _front_with_points(tmpw) as front:
                    fstate = Path(front.POINTS_STATE_PATH)
                    _seed(front, 3, "攒分")
                    dev = _FakeDeviceSocket()
                    up = _FakeUpstream()
                    _intercept(
                        front, dev,
                        {"view": "control",
                         "data": {"action": "deduct_points", "points": 5,
                                  "reason": "兑换铅笔"}}, up)
                    speech = _speech_frames(up)
                    self.assertEqual(len(speech), 1, "PDC-B8 RED: 拒绝语音非恰一次。")
                    text = str(speech[0].get("text", ""))
                    self.assertTrue(text.strip(), "PDC-B8 RED: 拒绝语音为空。")
                    self.assertIn(
                        "3", text,
                        f"PDC-B8 RED: 拒绝语音未含权威真实余额 3（实得 {text!r}）—— front "
                        "未用执行器单源上报数值、或另算了错误的数（D-06 执行器单源被破）。")
                    self.assertNotEqual(
                        text, exc_text,
                        "PDC-B8 RED: 拒绝语音 == 裸异常字符串 —— front 只装配话术、不得返回"
                        "裸异常字符串（契约 §1.5 第 7 条）。")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()