"""KidPal direction-B wss TLS gateway FRONT (assembles server/gateway/*).

Composes the frozen adaptation modules into a runnable TLS-terminating gateway front
that the live acceptance (test_gateway_directionB.acceptance.py, LIVE face) probes:

  * LISTEN 0.0.0.0:8000 with TLS (self-signed >=10y cert, GWA-A9).
  * WS handshake: forced device auth AT THE HTTP UPGRADE layer — no token / wrong
    token => reject before accept() => Starlette answers an HTTP 403 (4xx) the live
    probe reads. token 未设 = refuse-service (auth.authorize never true for empty),
    constant-time compare (gateway.auth). No validation-mode backdoor.
  * POST /command: Bearer auth (+ 401), empty text => 400 (never silent 200).
  * Normalised stream/wss path: accepted authenticated WS -> forwarded to the engine
    (plain ws://127.0.0.1:8010/xiaozhi/v1/, the official container's ws leg) so the
    front is the device-facing wss entry and the engine stays plain ws inside.
  * Adaptation assembly demonstrated on the text/command + dryrun paths:
    display_schema mechanical check, mcp_relay tools/call envelope, fallback
    (4s soothing / error fallback text view / V32 truncate), provider stream shape.

Run (uvicorn, TLS on 0.0.0.0:8000):
  cd server/gateway/front && \
  /opt/kidpal/venv/bin/uvicorn front_app:app \
    --host 0.0.0.0 --port 8000 \
    --ssl-certfile /opt/kidpal/xiaozhi-esp32-server/cert/server.pem \
    --ssl-keyfile  /opt/kidpal/xiaozhi-esp32-server/cert/server.key
env: XIAOZHI_DEVICE_TOKEN (>=22 chars; unset => refuse-service), KIDPAL_ENGINE_WS.
"""

from __future__ import annotations

import asyncio
import collections
import json
import logging
import os
import re
import threading
import time
import uuid
import weakref
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse

# --- compose the frozen gateway building blocks (absolute package import) -----
from gateway import auth as gw_auth
from gateway import display_schema as gw_display
from gateway import mcp_relay as gw_mcp
from gateway import fallback as gw_fallback
from gateway import provider as gw_provider
from gateway import reminders as gw_reminders
from gateway import schedule as gw_schedule
from gateway import schedule_push as gw_schedule_push
from gateway import story as gw_story
from gateway import points as gw_points


app = FastAPI(title="KidPal direction-B streaming gateway front")

log = logging.getLogger("kidpal-front")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

DEVICE_TOKEN = os.environ.get("XIAOZHI_DEVICE_TOKEN", "")
ENGINE_WS = os.environ.get("KIDPAL_ENGINE_WS", "ws://127.0.0.1:8010/xiaozhi/v1/")
# Engine side-channel message type (pod-events engine-patch-approval): the patched engine
# emits the stripped display blocks on this type; front is the validation/relay AUTHORITY
# (drives them through display_schema + kidpal/display tools/call) and never forwards the
# engine-internal raw frame to the device.
SIDE_CHANNEL_TYPE = "kidpal_display_blocks"

# Q7 relay 收紧（契约 §1.5 step 3 / 2026-09-24 契约门裁定）：story_list/story_text 的
# 数据是 front 机械推送单源（story.py producer），引擎侧（relay 路径）来源的这两个 view
# 块一律降级为友好 text——绝不把 story 载荷透传给设备。front 自推（_push_story_list /
# 归档下发）不经 relay、天然豁免。非 story view 零变化。
_STORY_SINGLE_SOURCE_VIEWS = frozenset({"story_list", "story_text"})

# --- 积分面（TaskPackage 261104-k0-points-e2e-spike；契约 §1.3⑦⑧ / §1.4 / §四）--------
# state 文件路径单源（env 名与 `python -m gateway.points` 同一名字，无第二账本）。
# 部署缺省对齐 arch §5.3.2 权威布局 = /opt/kidpal/points/{state.json,.lock}（K1）；
# env KIDPAL_POINTS_STATE 仍是单源覆盖口（live 旧路径 /opt/kidpal/points.json 由部署面
# 迁移注记承载，本模块不为旧路径留第二分支）。
POINTS_STATE_PATH = os.environ.get(
    "KIDPAL_POINTS_STATE", "/opt/kidpal/points/state.json")
# 积分来源门禁（契约 §1.5）：完整 points 帧只能由 front 依据 points.py 当前状态自推；
# 引擎侧完整帧在 relay 沿降级为友好 text（story 单源先例同型）。空 data 导航薄载荷
# 由 _expand_points_nav_intent 展开为完整帧——展开结果不再降级（front 机械产物）。
_POINTS_SINGLE_SOURCE_VIEWS = frozenset({"points_home", "points_ledger"})
# 注（261128-pfd-cloud-deduct）：points_confirm **绝不进本集**——本集是「空 data 导航
# 薄载荷 → front 展开为完整帧」的展开门；points_confirm 恒是 front 自推的完整演出帧
# 且来源门禁在 display_schema.POINTS_SOURCE_GATED_VIEWS（两常量同名近义、语义不同）。
# 积分薄意图动作（契约 §1.4 网关决定类；控制帧绝不发往任何一端）。
# redeem_points 已退役（ADR-021），本包保留「一个版本显式拒绝 + 语音说明」（PDC-B7）。
# buy_pet_item（261214-pet-k1a-cloud；契约 §1.4 五类网关决定类）：宠物购买薄意图，
# front 截获后走 preview→确认环→buy 专用入口（模型不产价格与事由）。
_POINTS_CONTROL_ACTIONS = frozenset(
    {"add_points", "deduct_points", "redeem_points", "buy_pet_item"})
# kidpal_points_page 的分页窗口 = 设备请求里的 limit（契约 §四：缺省 6、允许 1–50，
# 越界拒绝、不回帧）。K0 spike 期的固定步进 _POINTS_PAGE_STEP = 1 已退役——正式详细
# 账本一屏 6 行（= 设备单帧容量 KPTS_LEDGER_ITEMS_MAX），front 按设备自报窗口取页，
# 不再由网关侧压成单条。见 261104-k2-points-device-ui K2PTS-P4/K2PTS-A5 重钉。

# --- P3 故事 manual 聆听累积态 + 整段转写归档（契约 §1.4 start_recording / P3-A4）------
# front 见 relay 的 control/start_recording -> 把该连接会话切累积态（不按句送对话）；
# 停录整段转写经 gateway.story.archive_story 落盘。真实采音殿后 9b (P3-E2)，此处承载
# 云侧累积/归档的接线点。StoryAccumulator 构造不触碰文件系统（import 期零磁盘副作用）。
STORIES_DIR = os.environ.get("KIDPAL_STORIES_DIR", "/opt/kidpal/stories")
_story_acc = None

# --- P3 记录语境对话式引导（261019-p3-record-dialogue-guide）---------------------------
# ADR-013 Package B 等价信号（服务端内部链路、形状不入契约；协调单源 = 冻结验收
# test_record_dialogue_guide.acceptance.py 文件头）：type=="kidpal_record_context" +
# 布尔 active，经**引擎腿**下发（上行泵 upstream / sweep 的 _alert_legs 引擎腿），
# ADR-003 kidpal_speak 同型内部消息。engine-patch 认领置/清记录语境标志 → chat()
# depth==0 第三守卫抑制 LLM 派发（孩子讲着时 AI 默认闭嘴，切句只回显）。
RECORD_CTX_SIGNAL_TYPE = "kidpal_record_context"
# 积分语境有界摘要注入帧 type（TaskPackage 261104-k2-points-device-ui, K2D-A2；契约
# §四 kidpal_session_ctx points 两值半）。沿 RECORD_CTX_SIGNAL_TYPE 同族引擎腿通道
# _send_engine_leg_frames 注入；payload = {"type": ..., "summary": <str>}。
POINTS_CTX_SIGNAL_TYPE = "kidpal_points_context"
# 宠物摘要注入帧 type（261214-pet-k1a-cloud；ADR-023 ⑧ 独立第三占位管道——不借课表
# 或积分摘要承载）。沿同族引擎腿通道 _send_engine_leg_frames 注入；payload =
# {"type": ..., "summary": <str>}。摘要由 points.py 权威状态经 derive_pet_state 派生。
PET_SUMMARY_SIGNAL_TYPE = "kidpal_pet_summary"
# 宠物摘要注入覆盖的全部合法来源页（契约 §四 kidpal_session_ctx 闭集——问状态在任何
# 页面都该答得上，EP-D1）。
_PET_SUMMARY_SOURCE_PAGES = frozenset(
    {"home", "schedule", "story", "story_cover", "points_home", "points_ledger"})
# 宠物购买确认环沿扣分确认环同族（pending 超时/取消沿话术 + act 映射；S-F7.2-AC4/AC5）。
PET_BUY_CANCEL_SPEECH = "那这次先不买啦。"
PET_BUY_TIMEOUT_SPEECH = "没等到你确认，这次先不买啦。"
# 商品 → face act 映射（契约 §1.3⑥ act 闭集；单源 = points.py PET_ACT_BY_ID 同表，
# front 只读引用，不另立第二份）。
PET_ACT_BY_ITEM = gw_points.PET_ACT_BY_ITEM
# 短窗去重命中语音反馈话术（F9 修复轮 / 261104-k2-points-device-ui 真机轮；2026-11-06
# 09:49:30/09:49:47 实证 dedup 命中只推 home 帧、孩子听不到任何反馈）。话术单源 =
# 本常量；帧形状由 gw_reminders.build_speech_injection 单源构造（ADR-003 kidpal_speak
# 既有音频链，引擎补丁已认领该类型），front 不另造注入格式。
POINTS_DEDUP_SPEECH = "这条刚记过啦"
# 扣分确认环（261128-pfd-cloud-deduct；D-03/D-05/D-08；契约 §1.3⑨）：
# pending 超时窗口（arch §6.5 第 4 条；真机调优定数由 W2 真机轮回填，本包只提供可观测
# 记数）。pending 按连接持有、不落盘、跨连接不恢复（D-12）。
POINTS_CONFIRM_TIMEOUT_SEC = 10
# 拒绝/超时沿话术（front 只装配、数值取自执行器 PointsReject 单源；D-06 / 缺陷1 收口）。
POINTS_CONFIRM_CANCEL_SPEECH = "那这次不扣啦。"
POINTS_CONFIRM_TIMEOUT_SPEECH = "没等到你确认，这次先不扣啦。"
POINTS_REDEEM_RETIRED_SPEECH = "现在不用兑换啦，直接说想扣几分、换什么就行。"
POINTS_OFFLINE_SPEECH = "现在联系不上账本，等会儿再试。"
# 收尾统一下行信号（q2 = ⓒ 裁定；契约 §1.4 start_organizing 表行——front 机械下发
# 单源经自推通路 self_push=True 放行，relay 路径恒拒）。
START_ORGANIZING_PAYLOAD = {"view": "control", "data": {"action": "start_organizing"}}
# 云端结束意图薄意图的机械自推帧（契约 §1.4 截获转发类 end_session；261117-session-
# end-intent-longretry）：front 从引擎 display 流截获模型薄意图后以 self_push=True
# 自推恰一帧下发设备（relay 恒拒，防伪造/注入）。
END_SESSION_PAYLOAD = {"view": "control", "data": {"action": "end_session"}}
# 固定安抚句（R1-N4 丢稿口径：整理失败 = 当轮素材不归档 + 固定安抚句，不发明新语义；
# PROPOSAL §6.3）。
ORGANIZING_FAIL_SOOTHING = "刚才的话我没能记下来，我们再讲一次好吗？"

# 整理回合进程内单飞锁（261020 D4-1 线程化配套）：_organize_and_archive 移出事件
# 循环（asyncio.to_thread）后，两个并发收尾（多腿/多连接）可能在两线程同时跑
# archive_story——seq 持久账本（.seq.json read-modify-write）的「front 单写者」纪律
# 靠事件循环天然串行的旧形态承载，线程化后须显式串行化还原同语义。
_ORGANIZE_ARCHIVE_LOCK = threading.Lock()

# 归档前内容守卫（261020 D4-2 ①，fixer 裁定；brief 三选组合取 ①，不做 ③）：
# 现场实害 = 空内容 + 幻听「Thank you.」被整理归档成 `2026-10-20-no-reply` 垃圾篇
# （seq=9 占用、SD 落卡 bytes=8）。守卫落点 = _story_finish_session 归档边界
# （strip_trailing_finish_words 之后、organize LLM 回合之前）——**不在**装配层
# （RDG-A3 冻结：build_organizing_input 不代行滤除；本守卫整串判定，混排内容
# 「真话+幻听串」照常放行进整理，只有**纯**幻听/近无内容拒归档）。
# 表与 engine-patch connection.py 幻听过滤同族模式（归一化后整串相等、绝不子串——
# 「谢谢你，这个字怎么写」类真实用户话不得误杀）；不 import engine-patch（部署面
# 隔离：connection.py 属引擎容器部署件，front 侧自有同族实现）。种子集 = 引擎侧
# 幻听表全量（CRQ TECH-261014 真机逐字命中 + ECS 24h 日志证据）+ 中文语气词重复族
# （同 ASR 家族低能量段已知模式）。最小有意义内容阈值 = 归一化去空白标点后 <2 字
# （单语气词/纯标点不归档——孩子单字残余无整理价值，旧形态会归档成垃圾篇）。
_FRONT_ARCHIVE_HALLUCINATIONS = frozenset({
    "thank you",
    "thanks for watching",
    "thank you for watching",
    "谢谢观看",
    "请不吝点赞",
    "嗯嗯",
    "哦哦",
    "呵呵",
    "哈哈",
    "哈哈哈",
    "嘿嘿",
    "嘻嘻",
})
_FRONT_GUARD_STRIP_RE = re.compile(r"[^\w\s]")


def _archive_material_reject_reason(material: str) -> "str | None":
    """归档边界内容守卫：返回拒绝原因串（留痕用）或 None（放行归档）。

    判序：幻听整串命中优先（归一化保空格、整串相等——engine-patch 同族语义，种子
    内含词间空格）→ 命中即 pure_hallucination_material；归一化去空白后 <2 字 =
    insignificant_material（纯标点/单语气词）。绝不子串：只对**整段** material 判定，
    混排内容（真话+幻听串）照常放行。"""
    spaced = _FRONT_GUARD_STRIP_RE.sub("", material or "").strip().lower()
    if spaced in _FRONT_ARCHIVE_HALLUCINATIONS:
        return "pure_hallucination_material"
    compact = re.sub(r"\s+", "", spaced)
    if len(compact) < 2:
        return "insignificant_material"
    return None


# 段级静音 ASR 幻觉集合（261116 真机轮 C 修复轮，SCRF-C1/C4）。与上方素材守卫表
# **独立成表、不 union**：素材表收单字语气词（「嗯」「哈哈」等，归一化后 <2 由
# insignificant_material 拒）；段级表按「归一化后 >= 2 字」不变式收（把单字并进来会
# 让 ingest 先吞掉「嗯。」，SCRF-B10 case 2「尾音幻听仍进收尾单源」翻红）。判定 =
# 整段归一化后**整串相等**（绝不子串；混排真话「嗯，然后我们去公园」照常入素材）。
# 元素均为 `_guard_compact` 归一化后的形态（去标点 / 去空白 / 小写）——表与判定
# 同源，临时换表判定随动（SCRF-C4 断言）。
# 证据分档：
#   档 A 本仓真机实证（round-c engine-asr 21:22:06 `Okay.`；同族短应答 `ok`）；
#   档 B 引擎侧幻听表同族（_FRONT_ARCHIVE_HALLUCINATIONS 同名多字条目，TECH-261014
#         真机逐字命中 + ECS 24h 日志证据）；
#   档 C 日语静音族（human 点名 `うん.`；**家族模式推断、非本仓实录**）。
# 明确不收：中文应答词「好的 / 知道了 / 行吧 / 可以 / 对的」（孩子真会说的话、无本仓
# 幻觉实证——先靠审计 token 积累证据再扩表）；单字「嗯 / 哦 / 啊」（见集合不变式）。
_FRONT_SILENT_ASR_HALLUCINATIONS = frozenset({
    # 档 A（本仓真机实证）
    "okay",
    "ok",
    # 档 B（compact 形态：去标点、去空白、小写）
    "thankyou",
    "thanksforwatching",
    "thankyouforwatching",
    "谢谢观看",
    "请不吝点赞",
    "嗯嗯",
    "哦哦",
    "呵呵",
    "哈哈",
    "哈哈哈",
    "嘿嘿",
    "嘻嘻",
    # 档 C（家族模式推断、非本仓实录）
    "うん",
    "そう",
    "はい",
    "いいえ",
})
# 整理产物占位整串集合（SCRF-C2；R3）。整串相等、绝不子串；元素同样是
# `_guard_compact` 形态（`n/a` -> "na"、`no content` -> "nocontent"、
# `nothing to organize` -> "nothingtoorganize"）。只收整理 LLM 明确的「无内容」
# 声明：真实短故事（FP-A5 body compact=5）与引号族引用原话不在表内。
_FRONT_ORGANIZE_PLACEHOLDERS = frozenset({
    # 档 A 本轮真机实证（round-c ecs-story-2026-11-18-s33477cee.md 逐字）
    "没有可整理的内容",
    "无可整理内容",
    "没有可整理的正文",
    # 档 B 同族占位（措辞变体）
    "无内容",
    "没有内容",
    "内容为空",
    "暂无内容",
    "无有效内容",
    "没有有效内容",
    "none",
    "na",
    "empty",
    "nocontent",
    "nothingtoorganize",
})
# 整理产物正文最小有效字数（compact 后）与括号族占位判据的剥壳后上限（SCRF-C2）：
# 阈值 2 与素材守卫同族（FP-A5 body compact=5 为上界证据）；16 字覆盖括号包裹的
# 「无内容」类措辞，长于 16 字按真实正文放行（结构判据不做语义重叠检查，见 planner
# 裁定 7 follow-up 候选）。
_ORGANIZE_BODY_MIN_CHARS = 2
_ORGANIZE_BRACKETED_MAX_CHARS = 16
# 静默释放类 reason（SCRF-C2 收尾分档）：模型明确声明无内容 -> 不安抚、只发页面
# 退出帧；其余 reason（llm_unavailable / empty_reply / archive_valueerror / 缺省）
# = 丢稿类，逐字保留「安抚 + 退出帧」既有行为（R1-N4 / SAO-A1）。
_ORGANIZE_SILENT_RELEASE_REASONS = frozenset({
    "empty_body",
    "insignificant_body",
    "placeholder_body",
})


def _guard_compact(text: str) -> str:
    """整理 / 段级守卫共用的归一化度量（去标点 -> strip -> 小写 -> 去空白）。

    与 `_archive_material_reject_reason` 的 compact 形态同构，但**不复用**素材守卫
    函数本体：既有判定核与 test_archive_guard_units 的 AST 抽取命名空间逐字不动
    （SCRF-B10 / 归档守卫单元测零牵连）。"""
    spaced = _FRONT_GUARD_STRIP_RE.sub("", text or "").strip().lower()
    return re.sub(r"\s+", "", spaced)


def _is_silent_asr_hallucination(text: str) -> bool:
    """段级静音 ASR 幻觉判定（SCRF-C1/C4）：整段归一化后与集合整串相等。

    空串 / 空白不命中（`_guard_compact("") == ""`，集合无空元素）。绝不子串：混排
    真话（「嗯，然后我们去公园」「让我们一起说thank you吧」）照常入素材。"""
    return _guard_compact(text) in _FRONT_SILENT_ASR_HALLUCINATIONS


def _organize_body_reject_reason(body: str) -> "str | None":
    """整理产物正文机械拒绝判据（SCRF-C2 承重；整串判定、零子串）。

    判序：R1 归一化空 -> empty_body；R4 整串成对括号 / 方尖括号族包裹（至多剥 2
    层）且剥壳后 compact 非空、<= _ORGANIZE_BRACKETED_MAX_CHARS -> placeholder_body；
    R2 compact < _ORGANIZE_BODY_MIN_CHARS -> insignificant_body；R3 compact 整串命中
    占位集合 -> placeholder_body。否则 None（放行归档）。

    R4 先于 R2 的语义：括号壳内的短内容（如「【无】」剥壳后 compact=1）是**结构
    占位**而非无意义残句，归 placeholder_body 更准确（冻结验收 SCRF-C2 按此断言）；
    非括号包裹的单字残句（「嗯」）仍走 R2 insignificant_body。R4 明确排除引号族
    "" '' 「」 『』 《》（引用孩子原话是合法正文，收进来会误伤）。"""
    compact = _guard_compact(body)
    if not compact:
        return "empty_body"
    # R4：整串括号族剥壳（至多 2 层；引号族不在表内）。
    stripped = (body or "").strip()
    candidate = stripped
    for _ in range(2):
        for opener, closer in (("（", "）"), ("(", ")"), ("【", "】"), ("[", "]"),
                               ("〔", "〕"), ("{", "}"), ("｛", "｝")):
            if (len(candidate) >= 2 and candidate.startswith(opener)
                    and candidate.endswith(closer)):
                candidate = candidate[1:-1].strip()
                break
        else:
            break
    if candidate != stripped:
        inner = _guard_compact(candidate)
        if 0 < len(inner) <= _ORGANIZE_BRACKETED_MAX_CHARS:
            return "placeholder_body"
    if len(compact) < _ORGANIZE_BODY_MIN_CHARS:
        return "insignificant_body"
    if compact in _FRONT_ORGANIZE_PLACEHOLDERS:
        return "placeholder_body"
    return None


# 两枚 front 侧版本化 prompt 制品（home = server/gateway/front/prompts/，目录名冻结；
# 不走 OpenClaw 主 agent 共享 system prompt——request 级 system 消息承载，种子 7）。
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"
_GUIDE_PROMPT_FILE = "guide-round.v1.md"
_ORGANIZE_PROMPT_FILE = "faithful-organize.v1.md"
# 整理回合 LLM 超时（261021 真机轮 R7 修复）：OpenClaw embedded run 的 prep 阶段实测
# 7.05s（journalctl 09:06:06 trace:embedded-run totalMs=7052，其中 bootstrap-context
# ~6.5s），整理回合长输入 + 长输出还需数秒——原缺省 10s 在模型刚吐 ~1.5s 时即被掐断
# （ClientDisconnectError @ elapsed 1497ms，真机每次必现：10s 对整理回合结构性不够）。
# 60s = prep ~7s + 整理生成长尾留足余量。**引导回合调用点维持缺省 10s 不动**（短 prompt
# 实测可通过，本次不扩大改动面）。
_ORGANIZE_LLM_TIMEOUT_S = 60.0

# 一次性回合（忠实整理 / 卡壳引导）的机器指令显式标记（261212-oneshot-wrapper-
# machine-marker · TECH-261026 方案 A）：两条回合都把机器写的指令与孩子原话拼成一条
# user 消息、以 owner 身份进 Honcho，deriver 会把指令抽成「孩子要求整理成文」这类孩子
# 从未说过的过程性结论。标记插在「素材之后、指令句之前」、与指令句同行（plan §2「只加
# 不挪」），使机器段与孩子段机械可区分。字面约束：不含 `User: ` / `Assistant: ` 子串，
# 也不与回灌脚本 `_WRAPPER_MARKERS` 的两个协议标签相同（否则 backfill 内嵌回合切错）。
# 单源：两处拼装与写侧剥离都只消费本常量（不在任何调用点内联字面量）。
_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"


def _strip_oneshot_machine_marker(text: str) -> str:
    """剥除一次性回合 LLM 回复里被抄回的机器指令标记（写侧防护单源核）。

    模型偶发把 user 消息里的标记字面照抄进回复。标记是给 deriver 的机器信号，不得进入
    面向孩子的输出（引导播报 / 归档故事标题与正文），故写侧在「播报」与「切标题/正文」
    之前把字面**去掉、保留内容**（human 2026-12-12 ②「去掉」——不是整篇拒绝 / 整条
    静默）。与 `gw_story.strip_fenced_blocks` 同款写侧剥离位置（整理回合先剥再切分、
    `:612-615`），非 str 入参原样返回（不抛）。无标记时 `str.replace` 原样返回，零改写。
    """
    if not isinstance(text, str):
        return text
    return text.replace(_ONESHOT_MACHINE_MARKER, "")


# --- 记录会话引导节奏三参数（261022-p3-record-front-polish-fix；debt 缺陷③④）-----------
# 名字冻结（FROZEN OFFLINE CONTRACT A 节）、**数值不冻结**：三者都是手感参数，初值取
# 现网实测的合理中位，终判归 human 真机轮（FP-A7），数值不进 spec 文本（FP-X2）。
# 三个都是**模块级单源**：所有消费点每次现读模块全局（不在任何调用点内联字面量），
# 故验收可 monkeypatch 该常量做确定性快进 / 夹紧（内联硬编码 = 单源被破 = 验收红）。
#
# 应答窗（缺陷③：KPLOG005 全天四笔「说完了」笔笔迟到 5~14s 成孤儿帧——末段引导结束与
# control start_organizing 同毫秒下发，会话在 ASR 收尾词链路到达前就被收走）。语义 =
# 末段引导轮发出后，自动收尾不得早于「旧触发点（+STUCK_GUIDE_SECONDS）+ 本窗」，窗内
# 留给收尾词到达并经 is_finish_phrase 走正常收尾（轮数语义 AC5 零触碰，只延后计时起点）。
# 初值 8.0s：与 story.STUCK_GUIDE_SECONDS(8s) 叠加共 16s，覆盖实测 14s 上界。
GUIDE_RESPONSE_WINDOW_SECONDS = 8.0
# 单段引导播报篇幅上限（字符数；缺陷③：39s 会话里引导独播 ~28s，孩子只说了 4 句）。
# 引导制品自身已要求「不超过 20 个字」（prompt 面第一道防线）；本上限是硬护栏——超限
# 按上限截断（截断产物恒为原文前缀，不另编内容）。初值 30 字（≈ 语音 6~8s），留出
# prompt 指令的容差余量而不让回合跑成独白。
GUIDE_SPEECH_MAX_CHARS = 30
# 引导播报窗口 STT 素材过滤时长（秒；缺陷④：KPLOG005 13:02:34「Okay」幻听——human
# 实证非本人声音——直进故事素材缓冲）。锚 = 该会话最近一次引导**播报注入**时刻（被
# 抑制轮无播报、不开窗）；窗口内 stt 只丢素材面，收尾词判定面不在窗内（FP-A1 本体）。
# 初值 8.0s：≈ GUIDE_SPEECH_MAX_CHARS(30 字) 的语音时长上界；窗口过期后孩子接话照常
# 进素材（反向 case 由 FP-A3 兜底，防过滤窗过宽误吞孩子接话）。
GUIDE_STT_GUARD_SECONDS = 8.0
# 故事卡壳 sweep 独立节拍（秒；261022-p3-record-front-polish-fix 真机轮追补）。原 sweep
# 搭 reminder_poll_loop 整分钟节拍：卡壳阈值 STUCK_GUIDE_SECONDS(8s) 却最坏 60s+ 才生效
# （KPLOG006 实测末次 STT 22:28:02 -> 引导 22:29:06，迟到 66s），且整分钟齐射会在孩子
# 正在说话时插话（引导播报 barge-in -> 引擎 abort 竞态 -> 设备键帽卡打断）。固定短间隔
# 独立轮询：4s = 阈值 8s 的一半，引导/收尾判定最坏迟到 4s。**提醒/课表节拍零改动**。
_STORY_SWEEP_INTERVAL_SECONDS = 4.0

# 敷衍标题启发式单源词表（缺陷⑤b；FROZEN OFFLINE CONTRACT E 节）。整理 LLM 偶尔给
# 「万能名」标题——KPLOG005 实证「我的故事」——列表里零可识别性（human：「标题叫啥，
# 我咋找不到呢」）。命中 -> _organize_and_archive 兜底为正文派生标题（story.py
# _fallback_title 单源）；未命中 -> 原样保留。is_generic_story_title 只消费本常量
# （临时换表判定随动 = 实现期可调，RDG-A1 STUCK_PHRASES 先例同款）。
GENERIC_STORY_TITLES = frozenset({
    "我的故事",
    "我的故事呀",
    "我的小故事",
    "我讲的故事",
    "一个故事",
    "小故事",
    "故事",
    "好听的故事",
    "今天的故事",
})
# 标题归一化的首尾剥离字符（标点/空白）：判「我的故事。」与「我的故事」同族。
_GENERIC_TITLE_STRIP_CHARS = "。．.！!？?，,、；;：:～~…· \t\r\n　"


def is_generic_story_title(title) -> bool:
    """敷衍标题判定纯函数（缺陷⑤b；单源 = GENERIC_STORY_TITLES）。

    非 str / 空白 -> False（安全拒判）；剔除首尾空白与尾随标点后**整串**命中词表 ->
    True（绝不子串——「风里的故事」这类具体题名不误杀）。判定只读模块常量，
    临时换表即随动。"""
    if not isinstance(title, str):
        return False
    candidate = title.strip().strip(_GENERIC_TITLE_STRIP_CHARS).strip()
    if not candidate:
        return False
    return candidate in GENERIC_STORY_TITLES


def _load_prompt_artifact(filename: str) -> str:
    """读 prompt 制品全文；缺失/不可读返回 ""（回合退化为无 system 指令，不炸 sweep）。

    R2 注记（修正案 R2 · live 证伪回退 · 2026-10-24 human-correction f13a53a8）：
    制品缺席时 user 消息仍携恒定「指令 + 素材」包装，故本缺口对回合行为无差、
    只留 warning 供部署轮发现制品未铺。"""
    try:
        return (PROMPTS_DIR / filename).read_text(encoding="utf-8")
    except OSError:
        log.warning("story_prompt_artifact_missing corr_id=story file=%s", filename)
        return ""


def _openclaw_chat_once(system_text: str, user_text: str, timeout_s: float = 10.0,
                        user=None):
    """引导/整理回合的 OpenClaw OpenAI 兼容端点一次性调用（R1-F4 provider 出口 (a)：
    loopback 18789，出网沿契约 §1.2 路径②零新增）。

    request 级 system 消息承载制品指令（不走主 agent 共享 prompt；R2 注记：live
    证伪该路径不被 OpenClaw openai-http 跟随后，指令的可靠载体 = user 消息恒定
    包装，system 装载保留并存）；payload 经
    openclaw_stream_request 单源构造（禁 max_tokens 硬约束继承）。`user`（261024
    换代）透传设备身份：真值才进 payload 的 "user" 键（OpenClaw 据此派生设备
    session 键族 agent:kidpal:openai-user:<device_id>）。返回助手文本
    （strip 后非空 str）或 None（空返回/异常——EQ-4 离线快失败：连接拒绝级异常直接
    归 None，sweep 不挂起）。urllib 惰性 import（离线装载纪律）。"""
    import urllib.error  # noqa: PLC0415 — lazy import (offline load discipline)
    import urllib.request  # noqa: PLC0415

    messages = []
    if system_text.strip():
        messages.append({"role": "system", "content": system_text})
    messages.append({"role": "user", "content": user_text})
    payload = gw_provider.openclaw_stream_request(messages, user=user)
    req = urllib.request.Request(
        gw_provider.OPENCLAW_BASE_URL.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + os.environ.get("OPENCLAW_TOKEN", "")},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            body = resp.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError, ValueError) as e:
        log.info("story_llm_round_unreachable corr_id=story err=%s", type(e).__name__)
        return None
    # stream:True（单源 payload）-> SSE data: 行；兼容非流 JSON 双形态。
    text_parts = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        chunk = line[len("data:"):].strip()
        if chunk in ("", "[DONE]"):
            continue
        try:
            obj = json.loads(chunk)
        except (TypeError, ValueError):
            continue
        for choice in (obj.get("choices") or []):
            delta = (choice.get("delta") or {}).get("content")
            if isinstance(delta, str):
                text_parts.append(delta)
            msg = (choice.get("message") or {}).get("content")
            if isinstance(msg, str):
                text_parts.append(msg)
    if not text_parts:
        # 非流式 JSON 兜底（端点可能忽略 stream）。
        try:
            obj = json.loads(body)
            for choice in (obj.get("choices") or []):
                msg = (choice.get("message") or {}).get("content")
                if isinstance(msg, str):
                    text_parts.append(msg)
        except (TypeError, ValueError):
            return None
    text = "".join(text_parts).strip()
    return text or None


def _leg_device_id(device_ws) -> "str | None":
    """会话腿 -> device-id 头原值（261024 换代：一次性回合统一携 user 的身份源）。

    防御式双保险：腿无 headers 属性 / headers 无 .get / 取值非 str 或空白 -> None
    （Mock 类 truthy 非字符串值会被 json.dumps 炸掉）。starlette Headers 大小写
    不敏感（.get("device-id") 与生产同源）。**透传原值、不 strip、不归一**——与
    engine 端 connection.py 原字符串直传同源，避免分叉出第二个 session 键族。"""
    headers = getattr(device_ws, "headers", None)
    getter = getattr(headers, "get", None)
    if not callable(getter):
        return None
    try:
        value = getter("device-id")
    except Exception:  # noqa: BLE001 — 头读取防御式，不炸回合
        return None
    if isinstance(value, str) and value.strip():
        return value
    return None


def _legs_device_id(legs) -> "str | None":
    """会话腿集 -> 设备身份（第一条携 device-id 头的腿原值）。

    多腿兜底归属申报残余：映射缺席退 _alert_legs 时取第一条腿——单设备 MVP 成立
    （决策 22）；多设备将来会错归属，不在本包解。"""
    for pair in list(legs or []):
        device_ws = pair[0] if pair else None
        device_id = _leg_device_id(device_ws)
        if device_id:
            return device_id
    return None


async def _send_engine_leg_frames(upstream, frames) -> int:
    """引擎腿逐帧注入（kidpal_speak / kidpal_record_context 等内部指令同型通道）。

    单腿失败不外抛（引导注入不得拖垮泵/sweep），返回成功帧数供 K6 记账。"""
    sent = 0
    for frame in frames:
        try:
            await upstream.send(json.dumps(frame, ensure_ascii=False, default=str))
            sent += 1
        except Exception as e:  # noqa: BLE001 — 注入失败降级留痕，不连坐
            log.warning("story_engine_leg_inject_err err=%s", type(e).__name__)
    return sent


async def _speak_to_engine_legs(text: str, legs=None) -> int:
    """ADR-003 kidpal_speak 通道播报注入（reminders.build_speech_injection 先例复用；
    S-F1.4-AC6：注入不以提醒帧形态下发、不产生 alert 载荷——引导/整理播报与提醒
    弹窗链路分离）。空文本零注入。

    legs（additive，261021 F3⑤）：显式腿集（sweep 引导注入 = 会话归属连接腿）；
    缺省 None = 全局 _alert_legs（261019 现状零偏移）。"""
    return await _speak_to_legs(text, list(_alert_legs) if legs is None else legs)


async def _speak_to_legs(text: str, legs) -> int:
    """kidpal_speak 注入到指定腿集（_speak_to_engine_legs / 收尾安抚句共用单源）。

    引导回合走 _alert_legs（全局登记腿）；收尾安抚句走调用方腿快照（泵路径 = 本连接
    双腿、sweep 路径 = _alert_legs），两条通道同型、不产生提醒帧。空文本零注入。

    D2/B9（261116 真机轮 A 修复轮）：本缝是 front 自注出音的令牌登记点之一（另一处 =
    `_deliver_alert_now` 的提醒 speech）——登记「本连接预期出一轮音」，会话关闭门内整轮
    放行（否则引导/安抚语音被当迟到回合丢弃）。"""
    if not isinstance(text, str) or not text.strip():
        return 0
    injection = gw_reminders.build_speech_injection({"speech": text.strip()})
    if injection is None:
        return 0
    sent = 0
    for _device_ws, engine_ws in list(legs):
        _speech_token_register(_device_ws)
        sent += await _send_engine_leg_frames(engine_ws, [injection])
    return sent


def _organize_and_archive(raw, corr_id=None, device_id=None, *,
                          reason_sink=None) -> "dict | None":
    """忠实整理回合 + 归档单源（三式收尾共用；S-F2.2-AC4 v1.65 / R1-N4）。

    孩子原话素材 -> 去掉**尾随**收尾词（story.py 既有 strip_trailing_finish_words，
    防收尾词进整理输入）-> 整理制品 + 一次性 LLM 回合 -> 标题 = 输出首行 strip 后
    ≤12 字、正文 = 其余行 -> archive_story（既有零改）。标题命中敷衍启发式
    （is_generic_story_title）-> 兜底为正文派生标题（缺陷⑤b）。

    user 消息 = **恒定**「指令 + 素材」包装（修正案 R2 · live 证伪回退 · 2026-10-24
    human-correction f13a53a8）：live 真机实证 OpenClaw openai-http 路径不跟 request
    级 system 指令（整理产出聊天腔），故恢复验证过的包装形态。request 级 system 制品
    装载**保留并存**（两处不冲突，host 无感）；制品缺失（`_load_prompt_artifact` 返
    ""）-> 仅 warning 留痕、行为与制品在场**无差**（旧「material 纯文 + 空制品回填」
    分支随 R2 语义吸收坍缩；旧痕见 plan.md ③ 与修正案 R2）。
    `device_id`（261024）条件传参：真值才向 `_openclaw_chat_once` 传 user=，缺席 =
    诚实降级（payload 缺 user 键）——既有桩签名零改。

    任一失败（空素材 / LLM 不可达或空返回 / 空正文）返回 None = **当轮素材不归档**
    （R1-N4；调用方补固定安抚句），不退回原始转写、不写空故事。
    `reason_sink`（261116 轮 C；keyword-only 可变出参，先例 edge_probe）：每个
    `return None` 前 append 拒绝原因，供收尾单源按「静默释放类 / 丢稿类」分档处置
    —— 不用 sentinel dict / 异常 / 模块全局，避免破既有直调签名（memory_isolation
    K3-E2④ 按位置传 corr_id）或引入跨线程竞态。
    `_openclaw_chat_once` 经模块全局查找调用（冻结桩 monkeypatch front._openclaw_chat_once）。"""
    material = gw_story.strip_trailing_finish_words(raw or "").strip()
    if not material:
        # 收尾单源在调用前已短路空素材；本分支只护直调形态（归静默释放类）。
        if reason_sink is not None:
            reason_sink.append("empty_body")
        return None
    prompt = _load_prompt_artifact(_ORGANIZE_PROMPT_FILE)
    if not prompt.strip():
        # 修正案 R2（live 证伪回退 · 2026-10-24 human-correction f13a53a8）：制品缺失
        # = 仅 warning 留痕，user 消息形态与在场路径**无差**（恒定包装承载指令；
        # 旧「空制品回填兜底」分支随恒定包装语义坍缩，不是无指令）。
        log.warning("story_organize_prompt_fallback corr_id=%s file=%s "
                    "reason=artifact_missing", corr_id, _ORGANIZE_PROMPT_FILE)
    # 恒定「指令 + 素材」包装（R2）：与制品在场与否无关——live 证伪 request 级 system
    # 不被跟随后，指令唯一可靠载体回落 user 消息（验证过的形态）。
    # 机器指令显式标记（261212-oneshot-wrapper-machine-marker）：紧贴指令句之前、与
    # 指令句同行，首行标签与素材不动（只加不挪；reviewed plan §2）。
    user_text = (f"孩子讲的内容：\n{material}\n\n"
                 + _ONESHOT_MACHINE_MARKER
                 + "请按指令把这段话忠实整理成一篇。")
    chat_kwargs = {"user": device_id} if device_id else {}
    reply = _openclaw_chat_once(
        prompt, user_text, timeout_s=_ORGANIZE_LLM_TIMEOUT_S, **chat_kwargs)
    if not reply:
        log.info("story_organize_round corr_id=%s ok=false reason=llm_unavailable",
                 corr_id)
        if reason_sink is not None:
            reason_sink.append("llm_unavailable")
        return None
    # 写侧 fence 剥离（TECH-261205-story-body-display-fence；与 strip_trailing_finish_words
    # 同款跨模块单源先例）：必须在「首行标题 / 其余行正文」切分**之前**对整条 reply 剥，
    # 否则模型只吐 display 块时会以 ```display 当标题落盘垃圾篇。
    # 机器指令标记剥离（261212-oneshot-wrapper-machine-marker 写侧防护）：模型若把标记
    # 字面抄进回复，同样在切分与落盘**之前**整条剥掉——去掉标记、保留内容（不是整篇
    # 拒绝）；归档文件的标题 / 正文 / 落盘文本都不含标记。
    stripped_reply = gw_story.strip_fenced_blocks(
        _strip_oneshot_machine_marker(reply))
    # 承重接缝 1（SDF-A3）：显式区分剥空语义——reply 本为空白 -> 维持 empty_reply（丢稿
    # 类，既有语义零偏移）；reply 非空但剥后为空 -> empty_body（静默释放类，
    # _ORGANIZE_SILENT_RELEASE_REASONS 含之，不给孩子播固定安抚句）。
    if reply.strip() and not stripped_reply.strip():
        log.info("story_organize_round corr_id=%s ok=false reason=empty_body "
                 "source=fence_only", corr_id)
        if reason_sink is not None:
            reason_sink.append("empty_body")
        return None
    lines = [ln for ln in stripped_reply.splitlines() if ln.strip()]
    if not lines:
        if reason_sink is not None:
            reason_sink.append("empty_reply")
        return None
    # 261116 轮 C（SCRF-C2）：单行 / 多行分流。多行 = 首行标题 + 其余行正文（删掉旧
    # `or reply.strip()`——多行时 lines[1:] 恒非空，rescue 从不触发，爆炸半径为零）；
    # 单行先过 R1–R4，未命中则逐字保留今日形状（title=cand[:12]、body=cand）。
    # **否决**「title == body -> 判占位」：会一次红 SAO 三条冻结桩。
    if len(lines) >= 2:
        title = lines[0].strip()[:12]
        body = "\n".join(lines[1:]).strip()
    else:
        cand = lines[0].strip()
        reject = _organize_body_reject_reason(cand)
        if reject:
            log.info("story_organize_round corr_id=%s ok=false reason=%s body=%r",
                     corr_id, reject, cand[:32])
            if reason_sink is not None:
                reason_sink.append(reject)
            return None
        title, body = cand[:12], cand
    # 产物侧占位守卫（主缺口）：整理 LLM 的占位 / 拒绝式回复是合法非空行，旧形态
    # 直接进 archive_story 成垃圾篇（round-c 2026-11-18-s33477cee）。守卫必须在
    # archive_story **之前**——archive_story 先 _assign_seq 后写 MD，删档也会留
    # seq 缺口（零盖章不变式）。
    reject = _organize_body_reject_reason(body)
    if reject:
        log.info("story_organize_round corr_id=%s ok=false reason=%s body=%r",
                 corr_id, reject, body[:32])
        if reason_sink is not None:
            reason_sink.append(reject)
        return None
    if is_generic_story_title(title):
        # 缺陷⑤b 兜底（CONTRACT E 节）：整理 LLM 起的「万能名」不成题名（KPLOG005 实证
        # 「我的故事」，列表里零可识别性 = human 找不到刚录篇目）。交给 archive_story 的
        # 内容派生标题单源（story._fallback_title：正文首个标点前片段 ≤12 字）——替换形态
        # 不另编内容；未命中即原样保留（≤12 字既有截断零偏移，faithful-organize 制品
        # 语义零触碰）。
        log.info("story_organize_round corr_id=%s generic_title=%r fallback=content", corr_id,
                 title)
        title = None
    try:
        record = gw_story.archive_story(STORIES_DIR, body, title=title)
    except ValueError:
        if reason_sink is not None:
            reason_sink.append("archive_valueerror")
        return None  # 空正文不归档（不写空故事）
    log.info("story_organize_round corr_id=%s ok=true id=%s", corr_id, record["id"])
    return record


def _organize_and_archive_offloop(raw, corr_id=None, device_id=None, *,
                                  reason_sink=None) -> "dict | None":
    """整理回合同步体的线程化执行壳（261020 D4-1）。

    病灶（真机 R3/R4 四轮收尾逐拍实证）：_openclaw_chat_once 是同步 urllib LLM 回合
    （~2-4s），在事件循环上内联执行把整个 front 冻结到回合完成——收尾沿先行下发的
    start_organizing 帧、期间到达的 stt 转发全部压到解冻后才冲刷，与 story_text 同拍
    到设备，整理过渡页（S-F2.2 AC4「演出盖住延迟」）实际从未可见（设备日志：每轮
    收尾 start_organizing 与 story_saved_stamp 同拍 10-20ms 到达）。移出事件循环后
    收尾沿下发即冲刷、循环在 LLM 回合期间保持响应。单飞锁还原 seq 账本「front
    单写者」串行语义（同步时代由事件循环天然承载）。"""
    with _ORGANIZE_ARCHIVE_LOCK:
        return _organize_and_archive(raw, corr_id, device_id=device_id,
                                     reason_sink=reason_sink)


def _get_story_acc():
    # 用 globals().get 读取模块态：离线线束/测试替身可能把模块级 `_story_acc` 属性
    # 整个摘除（而非置 None），直接全局名查找会 NameError；两种形态都按「未初始化」
    # 惰性重建（STORIES_DIR 仍是构造单源，语义不变）。
    global _story_acc
    acc = globals().get("_story_acc")
    if acc is None:
        acc = gw_story.StoryAccumulator(STORIES_DIR)
        _story_acc = acc
    return acc


def _story_route_display_payload(session_id, payload) -> bool:
    """旁路消费（不改 wire 输出）：control/start_recording -> 该会话切累积态。

    停录 -> 整段归档由上层（停录事件 / 真 ASR 上行殿后 9b）驱动
    _get_story_acc().stop(session_id, ...) -> archive_story 落盘 stories/<id>.md。

    返回 True = 本次命中 control/start_recording 消费（consumed；261116 真机轮 A 修复轮
    D1：返回语义由「进语境边缘」改为「已消费」——两收敛入口同口径**无条件**注入
    kidpal_record_context active=true，幂等由引擎认领缝承载；调用方若需区分边缘与重复，
    在消费前自查 routing（_relay_display_blocks_to_device 的 edge_probe 即此用途）。"""
    if not session_id or not isinstance(payload, dict):
        return False
    data = payload.get("data")
    if (payload.get("view") == "control" and isinstance(data, dict)
            and data.get("action") == "start_recording"):
        acc = _get_story_acc()
        acc.start(session_id)
        return True
    return False


def _story_guide_window_active(acc, session_id, now=None) -> bool:
    """引导播报窗口判定（缺陷④；FROZEN OFFLINE CONTRACT A/B 节）。

    窗口锚 = 该会话最近一次引导**播报注入**时刻（StoryAccumulator.guide_broadcast_anchor，
    被抑制轮无播报 = 不开窗）；`now`（= 调用方注入时刻）落在 [锚, 锚 +
    GUIDE_STT_GUARD_SECONDS) 内 -> True。时钟注入纪律：锚与 now 都不落墙钟（缺省 None
    = 墙钟，仅生产泵路径如此），否则离线快进不可测。从未播报引导的会话 -> False
    （不得全局误伤——FP-A3 反向 case②）。"""
    anchor = acc.guide_broadcast_anchor(session_id)
    if anchor is None:
        return False
    now_dt = now if now is not None else datetime.now(timezone.utc)
    try:
        elapsed = (now_dt - anchor).total_seconds()
    except TypeError:
        return False  # 不可比时刻（注入时钟类型失真）-> 不误判过滤
    if elapsed < 0:  # 时钟回拨/注入时刻早于锚：不当作窗口内（宁可放行素材）
        return False
    return elapsed < float(GUIDE_STT_GUARD_SECONDS)


def _story_feed_from_stt(session_id, obj, *, now=None) -> bool:
    """云侧累积接线 (包 9b HWV-A10 / story-p3 §9 F7 / 261001-m4-k3-story-archive-order)：
    引擎回带的 ASR 上行 stt 帧 (= 孩子逐句被识别的叙述) 在累积态喂进 StoryAccumulator.feed，
    供停录时整段归档。仅旁路消费（wire 转发不变，决策23）；非累积态 (普通闲聊) 不入库。

    真机序挂起态接通（261001）：routing == "pending_stop"（listen/state=stop 先到、accum 空）
    时，本条 stt（~1.7s 后到）即转写到达 -> feed 并返回 True，上层走忠实整理收尾单源
    `_story_finish_session`（S-F2.2-AC4 v1.65：归档正文 == 整理输出，不再原始转写直归档）；
    routing == "accumulate" -> 只 feed、返回 False；聊态 -> 无行为返回 False。

    引导播报窗口过滤（261022-p3-record-front-polish-fix 缺陷④；FROZEN CONTRACT B 节）：
    窗口内（`_story_guide_window_active`）到达的 stt 不喂素材缓冲、返回 False、不改累积
    缓冲——KPLOG005「Okay」幻听（human 实证非本人声音）直进素材即此缺口。**只滤素材面**：
    收尾词判定面（`_story_finish_on_phrase` -> story.is_finish_phrase）不经本函数，窗内
    孩子真说「说完了」收尾沿照常可达（FP-A1 本体）。now（additive keyword-only；缺省 None
    = 墙钟）供注入时钟快进（RDG-A5 self_push keyword-only 先例同缝），窗口过期判定与
    feed 的 last_activity 都消费注入 now，不落墙钟。"""
    if not session_id or not isinstance(obj, dict):
        return False
    if obj.get("type") != "stt":
        return False
    text = obj.get("text")
    if not isinstance(text, str) or not text.strip():
        return False
    acc = _get_story_acc()
    if _story_guide_window_active(acc, session_id, now):
        log.info("story_feed_guard corr_id=%s dropped=guide_broadcast_window", session_id)
        return False
    # 261116 真机轮 C 段级静音 ASR 幻觉过滤（SCRF-C1/C4；排在引导播报窗判定之后、
    # routing 之前 = 既有 FROZEN CONTRACT B 节语义第一优先不动）。只作用于旁路素材
    # 消费：stt 转发在下游 text_field 路径原样进行（不得挪到转发之前、不得 continue）。
    # pending_stop 下被过滤**不即时释放**——保持挂起态交既有 10s sweep，防吞 1.7s
    # 后才到的真实转写。
    if _is_silent_asr_hallucination(text):
        log.info("story_feed_guard corr_id=%s dropped=silent_asr_hallucination text=%r",
                 session_id, text)
        return False
    now_dt = now if now is not None else datetime.now(timezone.utc)
    routing = acc.routing(session_id)
    if routing == "pending_stop":
        acc.feed(session_id, text, now=now_dt)
        return True
    if routing == "accumulate":
        acc.feed(session_id, text, now=now_dt)
    return False


def _story_stop_on_listen_stop(session_id, obj) -> bool:
    """云侧停录归档接线 (包 9b HWV-A10/A12 / 261001-m4-k3-story-archive-order)：
    设备「聆听停止」上行帧 (listen/state=stop) 命中累积态时按下法处置：

    - 累积**非空** -> 返回 True，上层走忠实整理收尾单源 `_story_finish_session`
      (兼容 B2/B3 auto 模式：录音期间 stt 已喂入 accum；2026-10-20 三式收尾统一后
      **不再**原始转写直归档——S-F2.2-AC4 v1.65)；
    - 累积**空** -> 真机序（manual 模式 ASR 由 listen stop 触发，转写 ~1.7s 后才经下行到达）
      -> 挂起 pending-stop（acc.mark_pending，routing="pending_stop" != "chat"），返回 False；
      下一条 stt 到达时由 _story_feed_from_stt 接通收尾（SAO-A1/A2）。
    非累积态 / 已挂起 / 累积为空且已 pending -> False（不编造归档、不写空故事）。"""
    if not session_id or not isinstance(obj, dict):
        return False
    if not (obj.get("type") == "listen" and obj.get("state") == "stop"):
        return False
    acc = _get_story_acc()
    if acc.routing(session_id) != "accumulate":
        return False
    if not acc.has_accum(session_id):
        # 累积空 -> 真机序：转写尚未到达，挂起 pending-stop 等它（旧实现此处立即 stop()
        # 返 None 并把会话打回 chat -> 转写被丢弃 = 本缺陷，SAO-A2 冻结 oracle）。
        acc.mark_pending(session_id)
        log.info("story_stop corr_id=%s archived=false reason=pending_stop", session_id)
        return False
    return True


async def _push_display_payload(websocket, payload: dict) -> None:
    """front 机械自推单帧（不经 relay；Q7 天然豁免——自推不属引擎侧来源面）。

    把 payload 以设备 wire 形状的 kidpal/display mcp 帧下发恰一帧；过 display_schema
    机械门（自推通路 self_push=True——结构性风险 1 分叉：截获转发类 start_organizing 与
    end_session 机械下发单源放行；截获执行类 add_points/deduct_points 仍拒；畸形不推记
    日志、零帧、不裸送）。"""
    ok, reason = gw_display.validate_display(payload, self_push=True)
    if not ok:
        log.warning("story_display_push skipped view=%s reason=%s",
                    (payload or {}).get("view"), reason)
        return
    envelope = gw_mcp.display_tool_call(_display_wire_arguments(payload))
    await websocket.send_text(
        json.dumps({"type": "mcp", "payload": envelope}, ensure_ascii=False, default=str))


# ECS 故事列表恢复性推送开关（ADR-010 / architecture-gate-evidence C1：部署面默认关、
# 固件烧板验证（SL-A5）后 human 人工开闸）。schedule grid_restore_enabled 先例形态
# （env 名 + strip().lower() 识别集）；差异仅在缺省极性 = 代码默认**开**（SL-A1 建连
# 恢复推送齿无 env 驱动形态、须默认可驱动）——部署面默认关由 ECS 配置层显式置
# KIDPAL_STORY_RESTORE_PUSH=0/false/off/no 承载（「不得为过齿改部署默认开」= 不动
# ECS 部署配置）。开闸留痕/部署文档按本 env 名单源。
STORY_RESTORE_ENV = "KIDPAL_STORY_RESTORE_PUSH"
# story restore 开关识别集（strip().lower() ∈ 本集 -> 关；其余一律开——代码默认开偏置）。
_STORY_RESTORE_FALSE_SET = {"0", "false", "off", "no"}


def story_restore_enabled(raw: "str | None" = None) -> bool:
    """故事列表建连恢复推送开关决策面（纯函数；default None = 读 os.environ）。

    代码默认开：env unset -> True（SL-A1 建连恢复推送齿可驱动，无 env 驱动形态）；
    strip().lower() ∈ {"0","false","off","no"} -> False（部署侧 ECS 显式关，C1
    closeout：开关默认关交付、烧板验证后人工开闸）。与 schedule grid_restore_enabled
    同形（env 名常量 + 纯函数 + strip().lower() 识别集），差异仅在缺省极性。
    """
    if raw is None:
        raw = os.environ.get(STORY_RESTORE_ENV)
    if not isinstance(raw, str):
        return True
    return raw.strip().lower() not in _STORY_RESTORE_FALSE_SET


# --- 通道心跳保活（TaskPackage 261116-channel-resident-core P1；契约 §四 kidpal_keepalive）---
# 会话/通道解耦后（ADR-019），会话间隙本就零下行，设备「120s 无下行 = 死链」判据必然
# 到期（TECH-261012 首按键失同步第一段根因）。front 每连接周期下行一条
# {"type":"kidpal_keepalive"} 心跳，把设备侧语义从「有下行」升级为「有心跳」。
# 极性（PROPOSAL §2A）: **代码默认开**、`0/false/off/no` 为**回滚开关**——与
# KIDPAL_STORY_RESTORE_PUSH 先例极性相反（旧固件收到 keepalive 的唯一副作用是一条
# WARN；默认关会让新固件退化成每 ~120s 判死 + 立即重连的 churn）。front 与固件必须
# 同批上线，回滚剧本 = 两半一起回滚。
CHANNEL_HEARTBEAT_ENV = "KIDPAL_CHANNEL_HEARTBEAT"
CHANNEL_HEARTBEAT_INTERVAL_ENV = "KIDPAL_CHANNEL_HEARTBEAT_INTERVAL_S"
# 回滚开关识别集（strip().lower() ∈ 本集 -> 关；其余一律开——代码默认开偏置）。
_CHANNEL_HEARTBEAT_FALSE_SET = {"0", "false", "off", "no"}
# 心跳周期（秒）缺省 30。模块级单源（import 期读一次 env；离线验收以短周期注入近似
# 假时钟，GAP-1）。非正数/不可解析 -> 回退缺省 30（防 env 写坏把心跳打成忙循环）。
_DEFAULT_CHANNEL_HEARTBEAT_INTERVAL_S = 30.0


def _read_channel_heartbeat_interval_s(raw: "str | None" = None) -> float:
    if raw is None:
        raw = os.environ.get(CHANNEL_HEARTBEAT_INTERVAL_ENV)
    try:
        value = float(raw) if raw is not None else _DEFAULT_CHANNEL_HEARTBEAT_INTERVAL_S
    except (TypeError, ValueError):
        return _DEFAULT_CHANNEL_HEARTBEAT_INTERVAL_S
    return value if value > 0 else _DEFAULT_CHANNEL_HEARTBEAT_INTERVAL_S


CHANNEL_HEARTBEAT_INTERVAL_S = _read_channel_heartbeat_interval_s()


def channel_heartbeat_enabled(raw: "str | None" = None) -> bool:
    """通道心跳开关决策面（纯函数；default None = 读 os.environ）。

    代码默认开: env unset / 非 str -> True（新固件必须收到心跳，否则每 ~120s 判死）；
    strip().lower() ∈ {"0","false","off","no"} -> False（回滚开关，两半一起回滚）。
    与 story_restore_enabled 同形（env 名常量 + 纯函数 + strip().lower() 识别集），
    差异仅在缺省极性。定义位次必须在 ws_gateway 之前（test_m4k3 A7 落点位次齿）。
    """
    if raw is None:
        raw = os.environ.get(CHANNEL_HEARTBEAT_ENV)
    if not isinstance(raw, str):
        return True
    return raw.strip().lower() not in _CHANNEL_HEARTBEAT_FALSE_SET


async def _channel_heartbeat_loop(websocket) -> None:
    """每连接心跳 producer（契约 §四 kidpal_keepalive）。

    **sleep-first**（先睡一个周期再发）——建连即发会往假设备腿/真设备腿注入额外帧，
    破坏 test_m4k1 / test_m4k3 / test_record_cancel_lifecycle 三件「真跑 ws_gateway」
    的零偏移前提。发送形态 = **裸 send_text**（心跳不是 display 帧: 不过 display_schema、
    不走 kidpal/display mcp 封套）。发送/连接异常 -> 静默退出（`except Exception`;
    CancelledError 是 BaseException，不被吞 = 收尾时能正常取消）。
    """
    payload = json.dumps({"type": "kidpal_keepalive"}, ensure_ascii=False)
    try:
        while True:
            await asyncio.sleep(CHANNEL_HEARTBEAT_INTERVAL_S)
            await websocket.send_text(payload)
    except Exception as e:  # noqa: BLE001 — 心跳失败静默退出，不得拖垮连接收尾
        log.warning("channel_heartbeat_err err=%s", type(e).__name__)
        return


async def _push_story_list(websocket, restore: bool = False) -> None:
    """front 机械推送 story_list 的下行缝（三时点：WS 建连恢复 / 归档成功后 / 删除执行后）。

    把 list_stories(<STORIES_DIR>) 以 kidpal/display mcp 帧下发**恰一帧**（设备 wire
    形状 {"view":<str>,"data":<json 串>}）。计数/窗口语义由 story.py producer 单源承载
    （total=现存篇数 + items 最新 ≤16 窗口），本缝只做接线、不重算。front 自推不经 relay
    （Q7 天然豁免——直调 _push_display_payload，与引擎侧 build_display_tool_calls 无关）。

    restore（契约 §1.3③ D1 生产纪律；K5 261104-k5-story-cover-nav 收口）：后台数据更新
    三时点（WS 建连恢复 / 归档成功后 / 删除执行后）恒传 restore=True——下行 data 带
    `restore: true`（板端 restore 分流载体：只填 RAM 列表缓存、不接管前台、P3 在屏仅重绘
    本页；活动子态零重置）。**离页导航帧例外**（归档失败补的故事列表页面退出帧，见
    _story_finish_session:1728 一带）保持 restore=False——该帧是「把设备从困死的整理态
    带回列表」的导航帧, 不是后台数据更新, 翻 true 设备只填缓存不接管前台 -> 困死复现
    （human 2026-11-15 裁定「离页导航帧例外」）。"""
    payload = gw_story.list_stories(STORIES_DIR)
    if restore:
        payload["data"]["restore"] = True
    await _push_display_payload(websocket, payload)


def _build_points_ctx_summary(source_page, selected_id=None) -> str:
    """有界积分语境摘要（K2D-A2；契约 §四 kidpal_session_ctx points 两值半）。

    单源 = points.py 当前权威状态（不另算余额、不读第二账本）：当前余额 + 激活目标
    （名称与分值）+ 最近至多 HOME_RECENT_MAX(=3) 条分录；points_ledger 语境且
    selected_id 命中现存分录时另附该分录摘要（原因 / delta / 变动前后余额）。
    selected_id 未命中或畸形 -> 只给常规摘要，**不伪造分录**。
    摘要为**有界注入**（超出 recent 窗口的旧分录不得进入摘要；模型不直接读状态文件）。
    刻意不 hard-code 任何权威值：全部取 points.py 当前状态。
    """
    state = gw_points.read_state(POINTS_STATE_PATH)
    target = gw_points.get_active_target(POINTS_STATE_PATH)
    parts = [
        f"当前积分 {int(state['balance'])} 分",
        f"目标「{target['name']}」{int(target['points'])} 分",
    ]
    recent = state["entries"][:gw_points.HOME_RECENT_MAX]
    if recent:
        parts.append("最近记录：" + "；".join(
            f"{entry['reason']} {int(entry['delta']):+d}" for entry in recent))
    if isinstance(selected_id, str) and selected_id:
        for entry in state["entries"]:
            if entry.get("id") == selected_id:
                parts.append(
                    "被问分录："
                    f"{entry['reason']} 变动 {int(entry['delta']):+d}，"
                    f"{int(entry['balance_before'])}→{int(entry['balance_after'])}")
                break
    return "；".join(parts)


def _build_pet_summary() -> str:
    """有界宠物摘要（ADR-023 ⑧；S-F7.4-AC1 数据源半；EP-D1）。

    单源 = points.py 权威状态经 derive_pet_state 现算（读取时现算，无后台调度器）；
    含吃饱/开心/干净三项状态与冬眠事实（不只含最高优先级气泡——「脏兮兮但开心已满」
    类并陈事实才答得了「你开心吗」），**不含价格**（商品价格只在购买确认窗出现）。
    """
    pet = gw_points.read_pet_state(POINTS_STATE_PATH)
    view = gw_points.derive_pet_state(pet)
    fed_text = {"饱": "吃得饱饱的", "有点饿": "有点饿",
                "好饿": "好饿想吃东西"}.get(view["fed"], view["fed"])
    mood_text = {"满": "很开心", "有点无聊": "有点无聊想陪玩",
                 "好无聊": "很无聊想陪玩"}.get(view["mood"], view["mood"])
    clean_text = ("脏兮兮想洗澡" if view["clean"] == "脏兮兮" else "干干净净")
    hib_text = "正在冬眠睡觉中；" if view["hibernating"] else ""
    return (f"小伴状态：{hib_text}吃饱程度：{fed_text}；心情：{mood_text}；"
            f"清洁：{clean_text}。")


async def _send_pet_summary(upstream, corr_id) -> None:
    """pet 摘要引擎腿注入单源（ctx 会话 / 成交重注共用；注入失败降级留痕不阻断）。"""
    summary = _build_pet_summary()
    if upstream is None or not summary:
        return
    try:
        await _send_engine_leg_frames(
            upstream, [{"type": PET_SUMMARY_SIGNAL_TYPE, "summary": summary}])
    except Exception as e:  # noqa: BLE001 — 注入是增强，不阻断 ctx/成交消费
        log.warning("pet_summary_inject_err corr_id=%s err=%s",
                    corr_id, type(e).__name__)


def _expand_points_nav_intent(payload) -> "dict | None":
    """「打开积分本 / 打开详细账本」导航薄载荷 -> front 截获展开为完整帧。

    契约 §1.3⑦⑧ 生产纪律：OpenClaw 只在显式打开时发
    `{"view":"points_home","data":{}}` / `{"view":"points_ledger","data":{}}`；完整载荷
    由 front 依据 points.py 当前状态产生。展开帧**不带 restore**（显式打开 = 主动展示）。
    其它形状返回 None，原样走既有 relay 链交 display_schema 机械门裁决。
    展开结果 = front 机械产物，不经引擎侧单源降级（K0PTS-A3）。
    """
    if not isinstance(payload, dict):
        return None
    view = payload.get("view")
    if view not in _POINTS_SINGLE_SOURCE_VIEWS:
        return None
    if payload.get("data") != {}:
        return None
    try:
        if view == "points_home":
            return gw_points.build_points_home(POINTS_STATE_PATH)
        return gw_points.build_points_ledger_page(POINTS_STATE_PATH)  # 首页完整帧
    except Exception as e:  # noqa: BLE001 — state 读失败不炸中继（原样交机械门降级）
        log.warning("points_nav_expand_err corr_id=%s view=%s err=%s",
                    gw_mcp.corr_id(), view, type(e).__name__)
        return None


def _expand_story_nav_intent(payload) -> "dict | None":
    """「打开故事」导航薄载荷 -> front 截获展开为完整 story_list 帧（进封皮）。

    契约 §1.3③/§1.5 生产纪律（2026-11-15 增认 `data:{}` 导航薄载荷；TaskPackage
    261104-k5-story-cover-nav / D-08）：显式「打开故事」只发
    `{"view":"story_list","data":{}}`；完整载荷由 front 依据 story.py 现算产生。
    展开帧**不带 restore**（显式打开 = 主动展示，进场帧 -> 设备进封皮 S-F2.6-AC4；
    restore 帧只填缓存不导航）。其它形状返回 None，原样走既有 relay 链交 display_schema
    机械门裁决。展开结果 = front 机械产物（build_display_tool_calls 置 front_expanded），
    不经引擎侧单源降级（Q7 判据 `and not front_expanded`）。
    """
    if not isinstance(payload, dict):
        return None
    if payload.get("view") != "story_list":
        return None
    if payload.get("data") != {}:
        return None
    try:
        return gw_story.list_stories(STORIES_DIR)  # 完整帧（total + items 最新 ≤16 窗口）
    except Exception as e:  # noqa: BLE001 — 读列表失败不炸中继（原样交机械门降级）
        log.warning("story_nav_expand_err corr_id=%s err=%s",
                    gw_mcp.corr_id(), type(e).__name__)
        return None


async def _consume_end_session_intent(websocket, payload) -> bool:
    """薄意图截获-自推缝（契约 §1.4 截获转发类 end_session；261117-session-end-intent-
    longretry）。

    payload 为 control/end_session 薄意图 -> 经 `_push_display_payload` 自推**恰一帧**
    control/end_session（self_push=True 过 display_schema）。截获成功后返回 True（已消费，
    走 continue，不再走 build_display_tool_calls / 降级 / 透传）。契约语义 = 每个被截获薄
    意图恰一帧，不加每回合去重、不加会话态门控；回环在结构上不可能（自推走设备腿、relay
    读引擎腿）。非 end_session 控制帧 -> 返回 False（既有路由零偏移）。

    K6：correlationId 贯穿截获 / 推送两段日志；审计 token 独立（不复用既有记录语境
    审计 token，避免三源对账字段漂移）。
    """
    if not isinstance(payload, dict) or payload.get("view") != "control":
        return False
    data = payload.get("data")
    if not isinstance(data, dict) or data.get("action") != "end_session":
        return False

    corr_id = gw_mcp.corr_id()
    log.info("end_session_intent intercepted corr_id=%s", corr_id)
    try:
        await _push_display_payload(websocket, dict(END_SESSION_PAYLOAD))
    except Exception as exc:  # noqa: BLE001 — 推送失败不改变「已消费」语义（控制帧不透传）
        log.warning("end_session_intent push_err corr_id=%s err=%s",
                    corr_id, type(exc).__name__)
    return True


# --------------------------------------------------------------------------- #
# 扣分确认环云端半（261128-pfd-cloud-deduct；D-03/D-04/D-05/D-12）               #
# --------------------------------------------------------------------------- #
# pending 存具沿 _POINTS_OBSERVED 形具（weakref.WeakKeyDictionary 按 device websocket
# 建 + 属性回退，连接对象被回收即自动摘除）：值 = {command_id: {points, reason,
# balance_after, deadline, upstream}}。**不落盘、不进 points/state.json、跨连接不恢复**
# （D-12）——这是「设备回执必须命中本连接 pending 闭集」的防伪造唯一机制。
_POINTS_CONFIRM_PENDING = weakref.WeakKeyDictionary()


def _points_pending_get(websocket):
    try:
        return _POINTS_CONFIRM_PENDING.get(websocket)
    except TypeError:  # 不可弱引用对象 -> 属性面回退（_points_observed 同款）
        return getattr(websocket, "_kidpal_points_confirm_pending", None)


def _points_pending_set(websocket, mapping) -> None:
    try:
        _POINTS_CONFIRM_PENDING[websocket] = mapping
        return
    except TypeError:
        pass
    try:
        setattr(websocket, "_kidpal_points_confirm_pending", mapping)
    except Exception:  # noqa: BLE001 — 存具登记失败不炸连接
        pass


# 购买 pending 的引擎腿平行登记（261214-pet-k1a-cloud）：购买条目本体保持**纯 JSON
# 形状**（kind/item/deadline ISO 串——EP-C1a 会把条目整体 dumps 校验形状），引擎腿
# 存本平行 WeakKeyDictionary（websocket -> {cid: upstream}），随 pending 生命周期
# 同步登记/摘除。普通扣分条目维持既有 inline upstream 形状零偏移。
_PENDING_UPSTREAM = weakref.WeakKeyDictionary()


def _pending_upstream_set(websocket, cid, upstream) -> None:
    try:
        mapping = _PENDING_UPSTREAM.get(websocket)
        if mapping is None:
            mapping = {}
            _PENDING_UPSTREAM[websocket] = mapping
        mapping[cid] = upstream
        return
    except TypeError:
        pass
    except Exception:  # noqa: BLE001 — 平行登记失败不炸连接
        return
    try:
        mapping = getattr(websocket, "_kidpal_pending_upstream", None)
        if mapping is None:
            mapping = {}
            setattr(websocket, "_kidpal_pending_upstream", mapping)
        mapping[cid] = upstream
    except Exception:  # noqa: BLE001 — 平行登记失败不阻断主流程
        pass


def _pending_upstream_pop(websocket, cid):
    """取并摘除该 cid 的平行引擎腿登记；无 -> None（调用方退回直连 upstream 形参）。"""
    try:
        mapping = _PENDING_UPSTREAM.get(websocket)
        if mapping is not None:
            return mapping.pop(cid, None)
    except TypeError:
        pass
    except Exception:  # noqa: BLE001 — 摘除失败不影响消费
        pass
    try:
        mapping = getattr(websocket, "_kidpal_pending_upstream", None)
        if mapping is not None:
            return mapping.pop(cid, None)
    except Exception:  # noqa: BLE001 — 摘除失败不影响消费
        pass
    return None


def _pending_upstream_peek(websocket, cid):
    """只读查询该 cid 的平行引擎腿登记（sweep 超时沿用；不摘除）。"""
    try:
        mapping = _PENDING_UPSTREAM.get(websocket)
        if mapping is not None:
            return mapping.get(cid)
    except TypeError:
        pass
    except Exception:  # noqa: BLE001 — 查询失败不影响主流程
        pass
    try:
        mapping = getattr(websocket, "_kidpal_pending_upstream", None)
        if mapping is not None:
            return mapping.get(cid)
    except Exception:  # noqa: BLE001 — 查询失败不影响主流程
        pass
    return None


def _pending_deadline(entry):
    """pending 条目的 deadline 归一（购买条目存 ISO 串、扣分条目存 datetime——两形兼容）。"""
    deadline = entry.get("deadline") if isinstance(entry, dict) else None
    if isinstance(deadline, str):
        try:
            deadline = datetime.fromisoformat(deadline)
        except ValueError:
            return None
    if deadline is not None and deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    return deadline


async def _inject_points_speech(upstream, corr_id, text, *,
                                degraded_event="points_speech_degraded",
                                err_event="points_speech_err") -> None:
    """引擎腿 kidpal_speak 注入单源（dedup 分支与四条拒绝/超时沿共用；D-05/ADR-003）。

    帧形状单源 = gw_reminders.build_speech_injection（返 None 静默跳过）；无引擎腿 /
    注入失败 = 降级留痕、绝不外抛、绝不因说不了话而放行落账。
    """
    if upstream is None:
        return
    injection = gw_reminders.build_speech_injection({"speech": text})
    if injection is None:
        return
    try:
        sent = await _send_engine_leg_frames(upstream, [injection])
        if not sent:
            log.warning("%s corr_id=%s", degraded_event, corr_id)
    except Exception as e:  # noqa: BLE001 — 语音是增强，不阻断拦截消费
        log.warning("%s corr_id=%s err=%s", err_event, corr_id, type(e).__name__)


def _points_reject_speech(exc) -> str:
    """PointsReject 结构化回执 -> 可播报话术（front 只装配、不另算数值；D-06）。

    数值全部取自执行器上报的 exc 字段，绝不回显裸异常串（契约 §1.5 第 7 条）。
    """
    code = getattr(exc, "code", None)
    if code == "insufficient_balance":
        return (f"现在只有{getattr(exc, 'balance', '?')}分，"
                f"扣不了{getattr(exc, 'requested', '?')}分哦。")
    if code == "missing_reason":
        return "要扣什么呀？说一下换什么，我再帮你扣。"
    if code == "invalid_points":
        return "要扣几分呀？说个分数我才能扣。"
    return "这次扣分没成功，换个说法再试试。"


def _points_confirm_prompt(preview: dict) -> str:
    return (f"要扣{preview['points']}分换「{preview['reason']}」吗？"
            f"扣完还剩{preview['balance_after']}分，按一下确认就扣。")


async def _consume_deduct_intent(websocket, points, data, corr_id, upstream) -> bool:
    """deduct 薄意图 -> 校验（执行器 preview 单源）-> 建 pending + 下发 points_confirm
    + 同刻注入确认提示语；**零落账**。拒绝（缺事由/超余额/畸形）不建 pending、不推
    points_confirm、不推 points_home，注入恰一次如实说明（可播报、含真实余额）。
    """
    reason = data.get("reason")
    try:
        preview = gw_points.preview_deduct(POINTS_STATE_PATH, points, reason)
    except gw_points.PointsReject as exc:
        log.warning("points_intent rejected corr_id=%s action=deduct_points code=%s",
                    corr_id, getattr(exc, "code", "?"))
        await _inject_points_speech(
            upstream, corr_id, _points_reject_speech(exc),
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True
    except ValueError as exc:  # 防御：preview 之外的形状错误
        log.warning("points_intent rejected corr_id=%s action=deduct_points detail=%s",
                    corr_id, exc)
        await _inject_points_speech(
            upstream, corr_id, "这次扣分没成功，换个说法再试试。",
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True
    except Exception as exc:  # noqa: BLE001 — 持久化层硬失败：失败安抚、不落账
        log.warning("points_intent failed corr_id=%s action=deduct_points err=%s",
                    corr_id, type(exc).__name__)
        await _inject_points_speech(
            upstream, corr_id, POINTS_OFFLINE_SPEECH,
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True

    command_id = "ptc_" + uuid.uuid4().hex
    deadline = datetime.now(timezone.utc) + timedelta(seconds=POINTS_CONFIRM_TIMEOUT_SEC)
    pending = _points_pending_get(websocket)
    if pending is None:
        pending = {}
    pending[command_id] = {
        "points": int(preview["points"]),
        "reason": preview["reason"],
        "balance_after": int(preview["balance_after"]),
        "deadline": deadline,
        "upstream": upstream,
    }
    _points_pending_set(websocket, pending)
    confirm = {
        "view": "points_confirm",
        "data": {
            "command_id": command_id,
            "points": int(preview["points"]),
            "reason": preview["reason"],
            "balance_after": int(preview["balance_after"]),
            "timeout_sec": POINTS_CONFIRM_TIMEOUT_SEC,
        },
    }
    try:
        await _push_display_payload(websocket, confirm)
    except Exception as e:  # noqa: BLE001 — 推送失败：丢弃 pending，防幽灵确认
        log.warning("points_confirm_push_err corr_id=%s err=%s",
                    corr_id, type(e).__name__)
        pending.pop(command_id, None)
        _points_pending_set(websocket, pending)
        return True
    await _inject_points_speech(
        upstream, corr_id, _points_confirm_prompt(preview),
        degraded_event="points_confirm_speech_degraded",
        err_event="points_confirm_speech_err")
    log.info(
        "points_confirm_pending corr_id=%s command_id=%s points=%d balance_after=%d",
        corr_id, command_id, preview["points"], preview["balance_after"])
    return True


def _pet_buy_confirm_prompt(preview: dict) -> str:
    return (f"要给小伴买「{preview['item_name']}」吗？"
            f"花{preview['price']}分，买完还剩{preview['balance_after']}分，"
            "按一下就买。")


async def _consume_buy_pet_intent(websocket, data, corr_id, upstream) -> bool:
    """buy_pet_item 薄意图截获缝（261214-pet-k1a-cloud；契约 §1.4 决定类 / EP-C1）。

    `item` 不在五件闭集 -> 不产生购买动作（返回 True 已消费，零帧零写）；在闭集 ->
    preview_pet_purchase 只读预览（判据单源：可改善 → 冬眠限制 → 余额），拒绝沿注入
    恰一次结构化语音（不建 pending、不推帧、不写账），通过 -> 建本连接 pending（条目
    携带 kind=pet_buy 与商品 id，供回执按种类分派）、**载荷里的 points/reason 数值一律
    忽略**（价格取目录、事由 front 生成——模型不产价格事由，EP-C1）、经
    _push_display_payload(self_push=True) 下发恰一帧 points_confirm（五键 + item_name，
    无 restore）+ 同刻注入确认提示语；**零落账**（state 字节不变，ADR-022 ⑨）。
    执行器硬失败（断网近似）= 失败安抚、零写、不本地暂存补记（NFR-OFF-1 / EP-C1c）。
    """
    item = data.get("item")
    if item not in gw_points.PET_ITEM_BY_ID:
        # 闭集外商品：不产生购买动作（已消费，零帧零写——不静默当扣分执行）。
        log.warning(
            "points_intent rejected corr_id=%s action=buy_pet_item "
            "reason=item_not_in_catalog item=%r", corr_id, item)
        return True
    try:
        preview = gw_points.preview_pet_purchase(POINTS_STATE_PATH, item)
    except gw_points.PointsReject as exc:
        # 业务拒绝（已饱/已开心/已干净/冬眠限制/余额不足）：执行器单源话术如实说出
        # （D-8 拒绝必须说出来），不建 pending、不推帧、零写入。
        log.warning("points_intent rejected corr_id=%s action=buy_pet_item code=%s",
                    corr_id, getattr(exc, "code", "?"))
        await _inject_points_speech(
            upstream, corr_id, str(exc) or "现在买不了这件哦。",
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True
    except ValueError as exc:  # 防御：preview 之外的形状错误
        log.warning("points_intent rejected corr_id=%s action=buy_pet_item detail=%s",
                    corr_id, exc)
        await _inject_points_speech(
            upstream, corr_id, "现在买不了这件哦，等会儿再试试。",
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True
    except Exception as exc:  # noqa: BLE001 — 持久化层硬失败：失败安抚、零写、不暂存
        log.warning("points_intent failed corr_id=%s action=buy_pet_item err=%s",
                    corr_id, type(exc).__name__)
        await _inject_points_speech(
            upstream, corr_id, POINTS_OFFLINE_SPEECH,
            degraded_event="points_reject_speech_degraded",
            err_event="points_reject_speech_err")
        return True

    command_id = "ptb_" + uuid.uuid4().hex
    deadline = datetime.now(timezone.utc) + timedelta(seconds=POINTS_CONFIRM_TIMEOUT_SEC)
    pending = _points_pending_get(websocket)
    if pending is None:
        pending = {}
    # 条目本体恒纯 JSON 形状（kind/item/deadline ISO 串）——pending 条目会被整体
    # dumps 校验（EP-C1a）；引擎腿存平行登记（_PENDING_UPSTREAM），不进条目本体。
    pending[command_id] = {
        "kind": "pet_buy",
        "item": item,
        "deadline": deadline.isoformat(),
    }
    _points_pending_set(websocket, pending)
    _pending_upstream_set(websocket, command_id, upstream)
    confirm = {
        "view": "points_confirm",
        "data": {
            "command_id": command_id,
            "points": int(preview["price"]),
            "reason": preview["reason"],
            "balance_after": int(preview["balance_after"]),
            "timeout_sec": POINTS_CONFIRM_TIMEOUT_SEC,
            "item_name": preview["item_name"],
        },
    }
    try:
        await _push_display_payload(websocket, confirm)
    except Exception as e:  # noqa: BLE001 — 推送失败：丢弃 pending，防幽灵确认
        log.warning("points_confirm_push_err corr_id=%s err=%s",
                    corr_id, type(e).__name__)
        pending.pop(command_id, None)
        _points_pending_set(websocket, pending)
        return True
    await _inject_points_speech(
        upstream, corr_id, _pet_buy_confirm_prompt(preview),
        degraded_event="points_confirm_speech_degraded",
        err_event="points_confirm_speech_err")
    log.info(
        "pet_buy_confirm_pending corr_id=%s command_id=%s item=%s price=%d "
        "balance_after=%d",
        corr_id, command_id, preview["item_id"], preview["price"],
        preview["balance_after"])
    return True


async def _handle_pet_buy_confirm(cid, entry, websocket, upstream) -> None:
    """购买 pending ok 回执的消费半（EP-C3/C4；ADR-023 ⑦）。

    交 buy_pet_item 执行（command_id 传输幂等）→ 依次推送**三帧恒序**：
    points_home(data.restore=True) → 空 data home → home(data.pet 带 act)；并在推
    演出帧**之前**把本连接的积分观察基线与宠物 (face,bubble) 基线都更新为成交后状态
    （演出期间巡检零帧，§5.10 F2(c)）。成交后向本连接引擎腿重注宠物摘要（EP-D1）。
    """
    item_id = entry.get("item")
    try:
        receipt = gw_points.buy_pet_item(POINTS_STATE_PATH, item_id, command_id=cid)
    except gw_points.PointsReject as exc:
        log.warning("pet_buy rejected corr_id=%s code=%s", cid, getattr(exc, "code", "?"))
        await _inject_points_speech(
            upstream, cid, str(exc) or "这次购买没成功。",
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    except Exception as e:  # noqa: BLE001 — 执行器硬失败不外抛炸连接
        log.warning("pet_buy failed corr_id=%s err=%s", cid, type(e).__name__)
        await _inject_points_speech(
            upstream, cid, POINTS_OFFLINE_SPEECH,
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    # 基线先更新（EP-C4 / §5.10 F2(c)）：演出帧之前把两族观察基线都置为成交后状态，
    # 巡检缝随后看到的就是同一状态，不会在演出期间再推状态帧/重复 points_home。
    _points_observed_set(websocket, _points_snapshot_or_none())
    _pet_observed_set(websocket, _pet_snapshot_or_none())
    try:
        home = gw_points.build_points_home(POINTS_STATE_PATH)
        home["data"]["restore"] = True   # 帧 1：只填缓存不接管前台（ADR-023 ⑦）
        await _push_display_payload(websocket, home)
        await _push_display_payload(websocket, {"view": "home", "data": {}})  # 帧 2：空 data 回首页
        pet_view = gw_points.derive_pet_state(receipt.get("pet") or {})
        pet_data = {"face": pet_view["face"], "bubble": pet_view["bubble"]}
        act = PET_ACT_BY_ITEM.get(receipt.get("item_id"))
        if act:
            pet_data["act"] = act
        await _push_display_payload(websocket, {"view": "home",
                                                "data": {"pet": pet_data}})  # 帧 3：演出帧
    except Exception as e:  # noqa: BLE001 — 推送失败不改变落账事实
        log.warning("pet_deal_push_err corr_id=%s err=%s", cid, type(e).__name__)
    # 成交后重注宠物摘要（EP-D1：成交后回答不再是饿着的旧状态）。
    await _send_pet_summary(upstream, cid)
    log.info(
        "pet_buy consumed corr_id=%s entry_id=%s item=%s balance_after=%s",
        cid, (receipt.get("entry") or {}).get("id"), receipt.get("item_id"),
        receipt.get("balance_after"))


async def _handle_points_confirm(session_id, obj, websocket, upstream) -> None:
    """消费 kidpal_points_confirm 上行（契约 §四；D-08/D-12）。

    **本连接 pending 闭集校验**：command_id 不在本连接 pending / 已超时 / 跨连接 = 一律
    丢弃零落账（防伪造确认的唯一机制）。decision=ok 且 pending 有效 -> 交 points.py
    deduct_points（金额/事由以 pending 为准，设备不回传数值）-> 推恰一帧 points_home
    （无 restore）。decision=cancel / 超时 -> 不落账、不跳页、一句轻回应。
    """
    cid = obj.get("command_id")
    decision = obj.get("decision")
    pending = _points_pending_get(websocket)
    if not pending or not isinstance(cid, str) or cid not in pending:
        log.warning(
            "points_confirm rejected corr_id=%s command_id=%r reason=not_pending",
            session_id, cid)
        return
    entry = pending.pop(cid)
    _points_pending_set(websocket, pending)
    # pending 按种类分派（EP-C6 / D-9）：购买条目 kind=pet_buy 与普通扣分互不串味。
    is_pet_buy = entry.get("kind") == "pet_buy"
    cancel_speech = PET_BUY_CANCEL_SPEECH if is_pet_buy else POINTS_CONFIRM_CANCEL_SPEECH
    timeout_speech = (PET_BUY_TIMEOUT_SPEECH if is_pet_buy
                      else POINTS_CONFIRM_TIMEOUT_SPEECH)
    deadline = _pending_deadline(entry)
    now_dt = datetime.now(timezone.utc)
    if deadline is not None and now_dt >= deadline:
        log.info("points_confirm expired corr_id=%s dropped=true", cid)
        await _inject_points_speech(
            upstream, cid, timeout_speech,
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    if decision != "ok":
        log.info("points_confirm cancelled corr_id=%s decision=%s", cid, decision)
        await _inject_points_speech(
            upstream, cid, cancel_speech,
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    if is_pet_buy:
        await _handle_pet_buy_confirm(cid, entry, websocket, upstream)
        return
    try:
        written = gw_points.deduct_points(
            POINTS_STATE_PATH, entry["points"], entry["reason"], command_id=cid)
    except gw_points.PointsReject as exc:
        log.warning("points_confirm rejected corr_id=%s code=%s",
                    cid, getattr(exc, "code", "?"))
        await _inject_points_speech(
            upstream, cid, _points_reject_speech(exc),
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    except Exception as e:  # noqa: BLE001 — 执行器硬失败不外抛炸连接
        log.warning("points_confirm failed corr_id=%s err=%s", cid, type(e).__name__)
        await _inject_points_speech(
            upstream, cid, POINTS_OFFLINE_SPEECH,
            degraded_event="points_confirm_speech_degraded",
            err_event="points_confirm_speech_err")
        return
    try:
        home = gw_points.build_points_home(POINTS_STATE_PATH)
        await _push_display_payload(websocket, home)
        _points_observed_set(websocket, _points_snapshot_or_none())
    except Exception as e:  # noqa: BLE001 — 推送失败不改变落账事实
        log.warning("points_home_push_err corr_id=%s err=%s", cid, type(e).__name__)
    log.info("points_confirm consumed corr_id=%s entry_id=%s balance=%s",
             cid, written.get("id"), written.get("balance_after"))


async def _points_confirm_sweep(now=None) -> int:
    """扣分/购买 pending 超时巡检单拍（镜像 _story_timeout_sweep(now=None) 形；D-08）。

    到期 pending 丢弃、零落账、零 points_home、恰一次轻回应；超时即丢弃，绝不转为
    「默认确认」（D-08）。购买条目话术走宠物族（PET_BUY_TIMEOUT_SPEECH）。返回本轮
    丢弃的 pending 数（K6 归因）。
    """
    now_dt = now if now is not None else datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)

    def timeout_speech_for(entry):
        if isinstance(entry, dict) and entry.get("kind") == "pet_buy":
            return PET_BUY_TIMEOUT_SPEECH
        return POINTS_CONFIRM_TIMEOUT_SPEECH

    expired = 0
    for websocket, pending in list(_POINTS_CONFIRM_PENDING.items()):
        if not pending:
            continue
        for cid in list(pending.keys()):
            entry = pending.get(cid)
            deadline = _pending_deadline(entry)
            if deadline is None or now_dt < deadline:
                continue
            pending.pop(cid, None)
            expired += 1
            upstream = entry.get("upstream") if isinstance(entry, dict) else None
            if upstream is None and websocket is not None:
                # 购买条目引擎腿在平行登记（条目本体纯 JSON 形状，EP-C1a）。
                upstream = _pending_upstream_pop(websocket, cid)
            await _inject_points_speech(
                upstream, cid, timeout_speech_for(entry),
                degraded_event="points_confirm_speech_degraded",
                err_event="points_confirm_speech_err")
            log.info("points_confirm timeout corr_id=%s dropped=true", cid)
    for websocket in list(_POINTS_CONFIRM_PENDING.keys()):
        if not _POINTS_CONFIRM_PENDING.get(websocket):
            try:
                del _POINTS_CONFIRM_PENDING[websocket]
            except KeyError:
                pass
    return expired


async def _consume_points_intent(websocket, payload, *, restore: bool = False,
                                 upstream=None) -> bool:
    """薄意图截获执行缝（K0PTS-A1/A2/A4；契约 §1.4 add_points/deduct_points）。

    payload 为 control/{add_points, deduct_points, redeem_points} 薄意图：
      - add_points：校验（points 正整数非 bool 且 reason 非空 str）-> points.add_points
        落账 -> 自推恰一帧权威 points_home（既有路径零偏移）。
      - deduct_points：校验（执行器 preview 单源）-> 建本连接 pending、下发恰一帧
        points_confirm（五键齐、无 restore）、同刻注入确认提示语；**零落账**（确认回执
        到达后由 _handle_points_confirm 真写账）。拒绝沿不建 pending、注入恰一次如实说明。
      - redeem_points：一个版本显式拒绝（ADR-021）——不静默、不当 deduct 执行，注入一句
        语音说明。

    restore（keyword-only，缺省 False；D-07 / S-F6.4-AC5 数据面）：True = QQ/恢复通道
    （帧带 restore: true，只填缓存不抢前台）；False = 语音成功路径（不带 restore）。
    upstream（keyword-only，缺省 None）：引擎腿（泵传入；缺省 None = 直调/离线装载零注入）。
    拒绝/失败 -> **不写账、不推 points_home**、返回 True（已消费，控制帧绝不透传）。
    非 points 控制帧 -> 返回 False（既有路由零偏移）。
    """
    if not isinstance(payload, dict) or payload.get("view") != "control":
        return False
    data = payload.get("data")
    if not isinstance(data, dict):
        return False
    action = data.get("action")
    if action not in _POINTS_CONTROL_ACTIONS:
        return False

    corr_id = gw_mcp.corr_id()   # K6：correlationId 贯穿拒绝/执行/推送三段日志
    points = data.get("points")

    if action == "redeem_points":
        # 一个版本显式拒绝（PDC-B7 / ADR-021 决策② / 契约 §1.4 表后段）：不静默、
        # 不当 deduct 执行、不进确认环、不落账、不推帧；注入恰一句语音说明。
        log.warning("points_intent rejected corr_id=%s action=redeem_points "
                    "reason=retired", corr_id)
        await _inject_points_speech(
            upstream, corr_id, POINTS_REDEEM_RETIRED_SPEECH,
            degraded_event="points_redeem_speech_degraded",
            err_event="points_redeem_speech_err")
        return True

    if action == "deduct_points":
        return await _consume_deduct_intent(websocket, points, data, corr_id, upstream)

    if action == "buy_pet_item":
        # 宠物购买薄意图（261214-pet-k1a-cloud）：preview → 确认环 → 成交走专用入口，
        # 载荷里的 points/reason 数值一律忽略（价格取目录、事由 front 生成）。
        return await _consume_buy_pet_intent(websocket, data, corr_id, upstream)

    # action == "add_points"（既有加分路径零偏移）
    try:
        if not isinstance(points, int) or isinstance(points, bool) or points <= 0:
            raise ValueError(f"points must be a positive integer, got {points!r}")
        reason = data.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("add_points requires a non-empty reason")
        entry = gw_points.add_points(POINTS_STATE_PATH, points, reason)
    except ValueError as exc:
        # 拒绝面：不落账、不推送、不透传（不伪造成功回执）。
        log.warning("points_intent rejected corr_id=%s action=%s detail=%s",
                    corr_id, action, exc)
        return True
    except Exception as exc:  # noqa: BLE001 — 持久化层硬失败同样不得外抛炸连接
        # 失败面（NFR-OFF-1 / D-06 数据面半）：不推成功视图、不本地排队补写——
        # 失败即失败，由用户重试；异常形态不改变「已消费」语义（控制帧不透传）。
        log.warning("points_intent failed corr_id=%s action=%s err=%s",
                    corr_id, action, type(exc).__name__)
        return True

    if entry.get("duplicate") is True:
        # 短窗语义去重回执（S-F6.3-AC5）：不落新账、不递增 revision——仍推恰一帧
        # 当前权威 points_home（回执携带的 balance 与实时状态同源）。
        log.info("points_intent dedup corr_id=%s action=%s balance=%s revision=%s",
                 corr_id, action, entry.get("balance"), entry.get("revision"))
        # F9 修复轮：去重命中补一句语音反馈（帧形状单源 = kidpal_speak 构造器，
        # ADR-003 既有音频链）；无引擎腿 / 注入失败 = 降级留痕，绝不阻断。
        await _inject_points_speech(
            upstream, corr_id, POINTS_DEDUP_SPEECH,
            degraded_event="points_dedup_speech_degraded",
            err_event="points_dedup_speech_err")
    else:
        log.info(
            "points_intent executed corr_id=%s action=%s entry_id=%s delta=%+d balance=%d",
            corr_id, action, entry["id"], entry["delta"], entry["balance_after"])
    try:
        home = gw_points.build_points_home(POINTS_STATE_PATH)
        if restore:
            home["data"]["restore"] = True   # QQ/恢复通道：只填缓存不抢前台（D-07）
        await _push_display_payload(websocket, home)
        # 本连接已看到该 revision：更新观察基线，避免观察缝把同一变更再推一遍。
        _points_observed_set(websocket, _points_snapshot_or_none())
    except Exception as e:  # noqa: BLE001 — 推送失败不改变「已消费」语义（控制帧仍不透传）
        log.warning("points_home_push_err corr_id=%s err=%s", corr_id, type(e).__name__)
    return True


# --------------------------------------------------------------------------- #
# GAP-1 producer 侧：front 观察 points.py revision 变化并推权威 restore 帧         #
# （arch §5.1.2 front 行 / §5.2 场景⑥B；K1L-A9 冻结缝）                          #
# --------------------------------------------------------------------------- #

# 观察态按连接（websocket 对象粒度）跟踪最近一次观察到的 (revision, entry_count)。
# WeakKeyDictionary = 连接对象被回收即自动摘除（常驻网关下不攒僵尸基线）；不可弱引用
# 的替身对象退回属性面（离线桩同款能力）。
_POINTS_OBSERVED = weakref.WeakKeyDictionary()


def _points_snapshot_or_none():
    """当前权威 (revision, 分录数)；state 不可读/损坏 -> None（不抛、不补写）。"""
    try:
        state = gw_points.read_state(POINTS_STATE_PATH)
    except Exception:  # noqa: BLE001 — 损坏账本显式失败可见于返回值，不炸连接
        return None
    return (int(state["revision"]), len(state["entries"]))


def _points_observed_get(websocket):
    try:
        return _POINTS_OBSERVED.get(websocket)
    except TypeError:  # 不可弱引用的对象 -> 属性面回退
        return getattr(websocket, "_kidpal_points_observed", None)


def _points_observed_set(websocket, snapshot) -> None:
    try:
        _POINTS_OBSERVED[websocket] = snapshot
        return
    except TypeError:
        pass
    try:
        setattr(websocket, "_kidpal_points_observed", snapshot)
    except Exception:  # noqa: BLE001 — 基线登记失败不阻断推送面
        pass


# 宠物观察基线（261214-pet-k1a-cloud；EP-C4 / §5.10 F2(c)）：与积分 (revision,
# entry_count) 并列的独立 per-connection (face, bubble) 基线——宠物状态读取时现算、
# 无 revision 可比，比较键 = 现算出的（face, bubble）二元组。形沿 _POINTS_OBSERVED
# 先例（WeakKeyDictionary + 属性回退，连接回收即摘除）。
_PET_OBSERVED = weakref.WeakKeyDictionary()


def _pet_snapshot_or_none():
    """当前权威 (face, bubble) 现算值；state 不可读/损坏 -> None（不抛、不补写）。"""
    try:
        pet = gw_points.read_pet_state(POINTS_STATE_PATH)
        view = gw_points.derive_pet_state(pet)
    except Exception:  # noqa: BLE001 — 损坏账本显式失败可见于返回值，不炸连接
        return None
    return (view["face"], view["bubble"])


def _pet_observed_get(websocket):
    try:
        return _PET_OBSERVED.get(websocket)
    except TypeError:  # 不可弱引用的对象 -> 属性面回退
        return getattr(websocket, "_kidpal_pet_observed", None)


def _pet_observed_set(websocket, snapshot) -> None:
    try:
        _PET_OBSERVED[websocket] = snapshot
        return
    except TypeError:
        pass
    try:
        setattr(websocket, "_kidpal_pet_observed", snapshot)
    except Exception:  # noqa: BLE001 — 基线登记失败不阻断推送面
        pass


async def _observe_pet_state(websocket) -> bool:
    """宠物观察缝（EP-C4；S-F7.1-AC6 不主动催促的机械半）：(face, bubble) 变化 -> 经
    _push_display_payload(self_push=True) 推**恰一帧** home data.pet 状态帧（不带 act
    ——act 只在购买成交的那一帧出现；不携带任何催促语音——状态帧是纯数据面）。无变化
    零帧；未观察过的新连接只建立基线推 0 帧（冷启动初推归连接期恢复推送面）。"""
    current = _pet_snapshot_or_none()
    if current is None:
        log.warning("pet_observe err corr_id=%s reason=state_unreadable",
                    gw_mcp.corr_id())
        return False
    previous = _pet_observed_get(websocket)
    if previous is None:
        _pet_observed_set(websocket, current)
        return False
    if previous == current:
        return False
    _pet_observed_set(websocket, current)
    corr_id = gw_mcp.corr_id()
    try:
        await _push_display_payload(websocket, {
            "view": "home",
            "data": {"pet": {"face": current[0], "bubble": current[1]}},
        })
    except Exception as e:  # noqa: BLE001 — 推送失败不伪造成功；下轮按当前权威重观察
        log.warning("pet_observe_push_err corr_id=%s err=%s", corr_id, type(e).__name__)
        return False
    log.info("pet_observe pushed corr_id=%s face=%s", corr_id, current[0])
    return True


# --------------------------------------------------------------------------- #
# 261116-channel-resident-core P1（T6/T8）: 每连接「记录语境曾置位」标记          #
# --------------------------------------------------------------------------- #
# 语义 = 本连接是否进入过记录语境（ctx(story) 沿 / 引擎侧 start_recording 注入沿）。
# 用途二处:
#   T6 `listen stop` 分层收尾——记录语境从未置位（普通问答）时零动作零注入，防每轮
#     问答打一帧无用 active=false；
#   T8 非 story ctx 边沿兜底分态——只有「曾置位」才需要按 routing 分态释放。
# 形态沿 _POINTS_OBSERVED 先例（WeakKeyDictionary 按 device websocket 建 + 属性回退，
# 连接对象被回收即自动摘除）；值 = 该连接进入过记录语境的会话键集合（会话键 =
# ws_gateway 每连接一个不可复用 uuid4，见 HWV-A11，故集合内通常只 1 个元素）。
# 清位单点 = `_release_record_context`（出语境信号单源）——三条既有调用点与新增的
# sweep / ctx 边沿调用点自动一致。
_RECORD_CTX_SEEN = weakref.WeakKeyDictionary()


def _record_ctx_seen_sids(device_ws, *, create=False):
    try:
        sids = _RECORD_CTX_SEEN.get(device_ws)
        if sids is None and create:
            sids = set()
            _RECORD_CTX_SEEN[device_ws] = sids
        return sids
    except TypeError:  # 不可弱引用对象 -> 属性面回退（_points_observed 同款）
        sids = getattr(device_ws, "_kidpal_record_ctx_seen", None)
        if sids is None and create:
            sids = set()
            try:
                setattr(device_ws, "_kidpal_record_ctx_seen", sids)
            except Exception:  # noqa: BLE001 — 标记登记失败不阻断泵
                return None
        return sids


def _record_ctx_mark(device_ws, session_id) -> None:
    """记录「本连接进入过记录语境」（置位点 = ctx(story) 沿 / *_inject_record_context_enter）。"""
    if not session_id:
        return
    sids = _record_ctx_seen_sids(device_ws, create=True)
    if sids is not None:
        sids.add(session_id)


def _record_ctx_seen_get(device_ws, session_id) -> bool:
    if not session_id:
        return False
    sids = _record_ctx_seen_sids(device_ws)
    return bool(sids) and session_id in sids


def _record_ctx_clear(session_id, legs=()) -> None:
    """清位（单点 = `_release_record_context` 体内；ws_gateway 收尾另有兜底清）。

    按**会话键跨连接**清: 会话键在每个连接唯一（HWV-A11），语义上仍等价于「按连接
    清」。之所以不只按 legs 的 device_ws 清 = 泵直调/离线线束下「收 ctx 的 device ws」
    与「归属腿 device ws」可能不是同一对象，逐腿清会留下残标记 -> 重复 ctx 触发二次
    释放（SCRF-B4 幂等齿）。legs 的属性面回退对象无法枚举，故额外逐个清一遍。
    """
    if not session_id:
        return
    for device_ws in list(_RECORD_CTX_SEEN.keys()):
        sids = _RECORD_CTX_SEEN.get(device_ws)
        if sids:
            sids.discard(session_id)
    for device_ws, _engine_ws in list(legs or ()):
        sids = _record_ctx_seen_sids(device_ws)
        if sids:
            sids.discard(session_id)


# --------------------------------------------------------------------------- #
# 261116-channel-resident-core 真机轮 A 修复轮（D2/B9）: 会话关闭迟到帧门 +        #
# front 自注出音的有界令牌                                                        #
# --------------------------------------------------------------------------- #
# 门语义 = 「会话已关闭（出语境单源 `_release_record_context` 执行过）后，引擎腿迟到的
# 音频 / 播报帧不得再进设备腿」——轮 A 实证：丢弃后尾音 ASR 回合的 TTS 把已回 Idle 的
# 设备拽回 Speaking（device-round-a-evidence §一）。arm 单点 = `_release_record_context`
# （覆盖 discard / 空素材 / 归档拒绝 / 整理完成 / pending sweep / ctx 边沿）；disarm =
# 设备下一次上行 listen start 或 ctx(story)（新会话开始即恢复转发，门只关本轮）。
# 令牌语义 = front 自己触发引擎出音（kidpal_speak：引导 / 整理安抚 / 提醒 speech）时
# 登记「本连接预期出一轮音」——门内整轮放行（含其 tts stop；**先判令牌后清令牌**，
# 否则设备 Speaking 悬挂），deadline 30s 兜底（重复登记取 max），tts stop 清位。
# 状态容器形态沿 `_RECORD_CTX_SEEN` 先例（WeakKeyDictionary 按 device websocket 建 +
# 属性面回退，连接对象被回收即自动摘除），不引入无界增长。
_CLOSED_SESSION_GATE = weakref.WeakKeyDictionary()
_EXPECTED_SPEECH = weakref.WeakKeyDictionary()
_EXPECTED_SPEECH_DEADLINE_S = 30


def _conn_state_get(table, fallback_attr, device_ws, default=None):
    try:
        return table.get(device_ws, default)
    except TypeError:  # 不可弱引用对象 -> 属性面回退（_record_ctx_seen_sids 同款）
        return getattr(device_ws, fallback_attr, default)


def _conn_state_set(table, fallback_attr, device_ws, value) -> None:
    try:
        table[device_ws] = value
        return
    except TypeError:
        pass
    except Exception:  # noqa: BLE001 — 登记失败不阻断泵/投递
        return
    try:
        setattr(device_ws, fallback_attr, value)
    except Exception:  # noqa: BLE001 — 属性面登记失败同样不阻断
        pass


def _conn_state_pop(table, fallback_attr, device_ws) -> None:
    try:
        table.pop(device_ws, None)
        return
    except TypeError:
        pass
    except Exception:  # noqa: BLE001 — 摘除失败不阻断泵
        return
    try:
        if getattr(device_ws, fallback_attr, None) is not None:
            setattr(device_ws, fallback_attr, None)
    except Exception:  # noqa: BLE001
        pass


def _closed_gate_arm(device_ws) -> None:
    if device_ws is not None:
        _conn_state_set(_CLOSED_SESSION_GATE, "_kidpal_closed_session_gate",
                        device_ws, True)


def _closed_gate_disarm(device_ws) -> None:
    if device_ws is not None:
        _conn_state_pop(_CLOSED_SESSION_GATE, "_kidpal_closed_session_gate", device_ws)


def _closed_gate_closed(device_ws) -> bool:
    return bool(_conn_state_get(_CLOSED_SESSION_GATE, "_kidpal_closed_session_gate",
                                device_ws, False))


def _speech_token_register(device_ws) -> None:
    """登记「本连接预期出一轮音」（重复登记取 max deadline，不缩短已有窗口）。"""
    if device_ws is None:
        return
    deadline = time.monotonic() + _EXPECTED_SPEECH_DEADLINE_S
    current = _conn_state_get(_EXPECTED_SPEECH, "_kidpal_expected_speech_deadline",
                              device_ws)
    if isinstance(current, (int, float)) and current > deadline:
        deadline = current
    _conn_state_set(_EXPECTED_SPEECH, "_kidpal_expected_speech_deadline",
                    device_ws, deadline)


def _speech_token_active(device_ws) -> bool:
    deadline = _conn_state_get(_EXPECTED_SPEECH, "_kidpal_expected_speech_deadline",
                               device_ws)
    if not isinstance(deadline, (int, float)):
        return False
    if deadline <= time.monotonic():
        _conn_state_pop(_EXPECTED_SPEECH, "_kidpal_expected_speech_deadline", device_ws)
        return False
    return True


def _speech_token_clear(device_ws) -> None:
    _conn_state_pop(_EXPECTED_SPEECH, "_kidpal_expected_speech_deadline", device_ws)


async def _observe_points_revision(websocket) -> bool:
    """观察缝（GAP-1 producer 侧）：points.py 权威 revision 变化 -> 恰一帧 restore 推送。

    - 未观察过的新连接 -> 只建立基线、推 0 帧、返回 False（冷启动初推归 K2/live）；
    - revision 变化且分录数未减（QQ 加分/兑换/切目标等外部写入）-> 经
      `_push_display_payload` 恰推一帧权威 points_home（data.restore=True，revision/
      balance 取当前权威值），返回 True；
    - revision 变化且分录数减少（删除）-> 在 points_home 之外另推恰一帧权威
      points_ledger 首页（data.restore=True、page.reset=True、无 target 键），返回 True；
    - 无变化 -> 推 0 帧、返回 False；
    - state 不可读/损坏 -> 不抛异常、推 0 帧、返回 False、不改写 state 文件
      （失败可见、不伪造、不本地补写 —— NFR-OFF-1 数据面半）。

    框架/循环侧的真实接线（谁、以什么周期调用本缝）= GAP-K1-1，落 `run_points_observe_once`
    （reminder 每分钟轮询 piggyback，只打已登记在线设备腿）。"""
    current = _points_snapshot_or_none()
    if current is None:
        log.warning("points_observe err corr_id=%s reason=state_unreadable",
                    gw_mcp.corr_id())
        return False
    previous = _points_observed_get(websocket)
    if previous is None:
        _points_observed_set(websocket, current)
        return False
    if previous == current:
        return False
    _points_observed_set(websocket, current)
    deleted = current[1] < previous[1]
    corr_id = gw_mcp.corr_id()
    try:
        home = gw_points.build_points_home(POINTS_STATE_PATH)
        home["data"]["restore"] = True   # 外部写入恒后台更新：不抢前台（S-F6.4-AC5）
        await _push_display_payload(websocket, home)
        if deleted:
            page = gw_points.build_points_ledger_page(POINTS_STATE_PATH)
            page["data"]["restore"] = True
            await _push_display_payload(websocket, page)
    except Exception as e:  # noqa: BLE001 — 推送失败不伪造成功；下轮按当前权威重观察
        log.warning("points_observe_push_err corr_id=%s err=%s", corr_id, type(e).__name__)
        return False
    log.info("points_observe pushed corr_id=%s revision=%s entries=%d deleted=%s",
             corr_id, current[0], current[1], deleted)
    return True


async def run_points_observe_once() -> int:
    """一轮观察缝消费：对全部已登记在线设备腿各查一次（无设备腿 = 空转）。

    积分 (revision, entry_count) 与宠物 (face, bubble) 两族基线并列现算（EP-C4；
    单拍行为，真实接线周期 = 部署面 GAP-EP-4）。返回本轮推送过的连接数（K6 归因）；
    单腿异常不连坐其它腿。"""
    pushed = 0
    for device_ws, _engine_ws in list(_alert_legs):
        try:
            if await _observe_points_revision(device_ws):
                pushed += 1
        except Exception as e:  # noqa: BLE001 — 观察缝不得因单腿异常停摆
            log.warning("points_observe_err corr_id=%s err=%s",
                        gw_mcp.corr_id(), type(e).__name__)
        try:
            if await _observe_pet_state(device_ws):
                pushed += 1
        except Exception as e:  # noqa: BLE001 — 观察缝不得因单腿异常停摆
            log.warning("pet_observe_err corr_id=%s err=%s",
                        gw_mcp.corr_id(), type(e).__name__)
    return pushed


async def _push_points_connect(websocket) -> bool:
    """WS 建连积分恢复推送（F11 修复轮 / 261104-k2-points-device-ui 真机轮）。

    病灶（2026-11-06 真机 10:29:36 / 10:30:04 实证）：设备重启后积分 RAM 缓存掉电即失
    （K1 权威账本只在云端，设备不持久化），WS 建连恢复推送点此前只有 story_list /
    schedule 两族，积分面零请求零推送——设备进积分页停留 K0a「数据未达」占位。landed
    架构积分面行明列「WS 建连」恢复推送。

    本缝在 WS 建连恢复推送点（story_list 建连初推同位）恰推**一帧**权威 points_home，
    data.restore=True（板端 restore 分流：只填 RAM 缓存、不抢前台——D-07 /
    S-F6.4-AC5 同口径），推送成功后同步置观察基线（`_points_observed_set`，取当前
    权威 revision/分录数）——观察缝（`_observe_points_revision`）随后看到的是同一
    revision，不会把这次初推的变更再推一遍（观察缝「未观察过的新连接只建基线推 0 帧」
    的分支被本缝提前消化，建连首帧稳定为恰一帧）。

    幂等语义：基线按**连接对象**登记（WeakKeyDictionary，不可弱引用时退属性面）。建连
    点每连接只调用本缝一次；重连 = 新 websocket 对象 = 新基线，所以重连必推（恢复语义
    要求）。同一连接对象上重复调用（「重复建连事件」）= 基线已在位 = 本连接已收过权威
    初推 -> 直接返回 False、零帧（本缝开头按基线短路）；同一连接内的其余消费路径（ctx /
    删除 / 意图）不经本缝，不存在重推放大。

    护栏（NFR-OFF-1 失败可见、不伪造，且不炸建连）：
      - state 文件**缺席** -> 推 0 帧、WARNING 留痕、返回 False。缺席不当作权威零账本
        呈现（路径错配/账本文件丢失时不得让孩子看到「0 分」假象；设备停留未达占位 =
        诚实失败可见）。注意：points.py `_load_full` 对缺席返回出厂零态，本缝在此
        **刻意比读侧严格**，把「不存在」与「确有零余额」区分开。
      - state 不可读/损坏（形状违约、IO 错）-> build_points_home 抛 ValueError/OSError，
        同一降级：推 0 帧、WARNING 留痕、返回 False。
      - 推送失败（连接已断等）-> 记 WARNING、返回 False（建连推送增强不得拒服务，
        story connect push / schedule connect push 同位 try/except 先例）。
    返回是否已推送（供调用点日志与本地验证记账）。
    """
    corr_id = gw_mcp.corr_id()
    if _points_observed_get(websocket) is not None:
        # 重复建连事件（同连接对象二次调用）：基线已在位 = 本连接已收过权威初推，
        # 幂等不重推（基线语义天然保证；零帧、零日志噪音）。
        return False
    path = POINTS_STATE_PATH
    if not isinstance(path, str) or not path or not os.path.exists(path):
        log.warning("points_connect_push skipped corr_id=%s reason=state_absent path=%s",
                    corr_id, path)
        return False
    try:
        home = gw_points.build_points_home(POINTS_STATE_PATH)
    except Exception as e:  # noqa: BLE001 — 失败可见不伪造、推 0 帧、不炸建连
        log.warning("points_connect_push skipped corr_id=%s reason=state_unreadable err=%s",
                    corr_id, type(e).__name__)
        return False
    home["data"]["restore"] = True   # 建连恢复 = 只填缓存不抢前台（D-07）
    try:
        await _push_display_payload(websocket, home)
    except Exception as e:  # noqa: BLE001 — 建连推送增强，不因它拒服务
        log.warning("points_connect_push_err corr_id=%s err=%s",
                    corr_id, type(e).__name__)
        return False
    # 观察基线置位（防观察缝把同一 revision 再推一遍：这是我们刚替设备看到的状态）。
    _points_observed_set(websocket, _points_snapshot_or_none())
    data = home.get("data") or {}
    log.info("points_connect pushed corr_id=%s balance=%s revision=%s entries=%d",
             corr_id, data.get("balance"), data.get("revision"), len(data.get("recent") or []))
    return True


async def _story_ctx_edge_fallback(session_id, device_ws) -> None:
    """T8（261116-channel-resident-core P1）: 非 story 合法 ctx 边沿兜底**分态**。

    只在「本连接记录语境曾置位」时动作（否则是普通问答语境，零行为——K1 闭集语义 /
    K2D-A3 / C8 保绿的前提）。分态（F-01 承重: 在途转写不得被当刻毁掉）:
      - `pending_stop` -> **不动作**（保护在途转写，≤ PENDING_STOP_SECONDS 上界交
        `_story_timeout_sweep` 释放）；
      - `accumulate` -> `cancel(reason="session_end_stale")` + 释放（常驻时代
        cancel-on-disconnect 同族，沿 human 2026-10-21 裁定口径，不发明「弃录自动归档」）；
      - `chat` 但标记真 -> 只释放（会话已不存在，语境仍活 = 引擎对该连接永久抑制）。
    重复 ctx(非 story)：释放后标记已清 -> 零新增注入（幂等）。
    """
    if not _record_ctx_seen_get(device_ws, session_id):
        return
    acc = _get_story_acc()
    routing = acc.routing(session_id)
    if routing == "pending_stop":
        log.info("session_end_boundary corr_id=%s src=ctx_edge routing=pending_stop "
                 "action=protected", session_id)
        return
    legs = _session_legs(session_id) or list(_alert_legs)
    if routing == "accumulate":
        acc.cancel(session_id, reason="session_end_stale")
        await _release_record_context(session_id, legs)
        log.info("session_end_boundary corr_id=%s src=ctx_edge routing=accumulate "
                 "action=cancel_release", session_id)
        return
    await _release_record_context(session_id, legs)
    log.info("session_end_boundary corr_id=%s src=ctx_edge routing=chat "
             "action=release_only", session_id)


async def _consume_kidpal_control(session_id, obj, websocket, upstream=None) -> bool:
    """拦截设备→引擎的 KidPal 私有控制帧（契约 §四：网关消费并拦截、不下透引擎）。

    - kidpal_session_ctx：整条消费（无论取值）；source_page=="story" 时把该会话切累积态
      （收敛 _get_story_acc().start 同一幂等入口——与 §1.4 control/start_recording 同入口，
      重复触发不重复开会话）；其余取值现版本无行为（闭集预留）。
      三时点①恢复重裁（TaskPackage 260924-m4-k3-record-session-live / plan T5）：
      routing 沿触发条件推送——本帧 ctx 把会话从 chat 切入累积态（acc.start 之前自查
      routing != "accumulate"，story.py 零改动）才推恰一帧 story_list；重复 ctx(story)
      （已 accumulate）零新增帧（契约 §四「重复发送安全」）；推送失败不阻断 ctx 消费
      （ctx 整条拦截语义优先, 推送为增强, K1 建连推送 try/except 同款先例）。
      Package B 等价信号注入（261019-p3-record-dialogue-guide；261116 真机轮 A 修复轮
      D1 去边缘化）：**每会话进入记录语境即无条件注入** kidpal_record_context
      active=true（幂等由引擎认领缝承载）——additive 形参 upstream，缺省 None =
      直调/离线装载零注入；注入失败不阻断拦截消费。story_list 恢复推送仍守边缘。
    - kidpal_story_delete：整条消费；机械执行 delete_story（哨兵头校验 + MD 硬删 + 拒绝
      审计）→ 重推 story_list 对账（隐式 ack：不存在 id 亦重推、total 不变；合法删除
      total −1 可见）。畸形/非法 id 由 delete_story 内部拒绝、不崩、审计留痕。
    - kidpal_story_fetch（TaskPackage 261016-p3-story-body-sd-cache; 契约 §四）：
      整条消费并拦截；逐 id 校验存在于 story 账本（哨兵头 + 文件存在）→ 读 MD → 以
      **既有 story_text 帧形状**逐篇应答（每篇一次、零新字段；顺序 == ids 序）。
      非法 / 不存在 id 由 fetch_story 内部拒绝 + 审计、不回帧（混合请求逐条跳过——
      契约「逐 id 校验 + 逐篇应答」直读）；空 ids / 畸形载荷 = no-op（零帧、零下透）。
      纯只读：不重归档、不动 seq 账本、不推 story_list（契约 §1.3④ fetch 应答不触发
      盖章 / 无归档侧效应）。
    - kidpal_story_discard（TaskPackage 261021-p3-record-cancel-lifecycle F2; 契约 §四
      kidpal_story_discard 2026-10-21 LANDED——本件只消费冻结契约、零契约改动）：
      整条消费并拦截、不下透引擎；**连接权威**——按本连接 session_id 取消
      （acc.cancel(reason="discard")，载荷 obj["session_id"] 仅作审计参考、绝不作会话键,
      防跨会话伪造取消）；累积缓冲销毁、不归档、不推 story_list；幂等 no-op（会话已
      释放/非累积态/未知会话 cancel 返 False 即空转）；审计日志一行（logger kidpal-front
      含冻结 token story_discard + 本连接 session_id）。
    - kidpal_points_page（TaskPackage 261104-k0-points-e2e-spike; 契约 §四 2026-11-04
      LANDED）：整条消费并拦截、不下透引擎；cursor 缺省/null = 最新首页，limit 允许
      1–50（越界拒绝记日志、不回帧）；以 points.py 当前状态 build_points_ledger_page
      → 首页（cursor 空）不带 restore、续页（cursor 非空，含续页触发的重置）带
      restore:true → 经 _push_display_payload 恰一帧应答。
    - kidpal_points_confirm（TaskPackage 261128-pfd-cloud-deduct; 契约 §四）：整条消费
      并拦截、不下透引擎；仅当 command_id 命中本连接 pending 闭集才落账（跨连接/未知/
      超时丢弃零落账；见 _handle_points_confirm）。
    返回 True = 已消费（调用方不得转发引擎）。"""
    if not isinstance(obj, dict):
        return False
    mtype = obj.get("type")
    if mtype == "kidpal_points_confirm":
        # 契约 §四 kidpal_points_confirm（261128-pfd-cloud-deduct；D-03/D-12）：设备按键
        # 决定后的私有上行 -> front 整条消费并拦截、不下透引擎；仅当 command_id 命中
        # **本连接 pending 闭集**才落账（跨连接/未知/超时一律丢弃零落账 = 防伪造确认唯一
        # 机制）。落账/回执/推送细节见 _handle_points_confirm。
        await _handle_points_confirm(session_id, obj, websocket, upstream)
        return True
    if mtype == "kidpal_session_ctx":
        source_page = obj.get("source_page")
        # 宠物摘要注入（261214-pet-k1a-cloud；ADR-023 ⑧ / EP-D1）：全部合法来源页的
        # 会话都注入独立 kidpal_pet_summary 内部帧（第三占位管道，不借课表或积分摘要
        # 承载）；摘要由 points.py 权威状态经 derive_pet_state 派生。注入失败降级留痕、
        # 不阻断 ctx 拦截消费。
        if source_page in _PET_SUMMARY_SOURCE_PAGES:
            await _send_pet_summary(upstream, session_id)
        if session_id and source_page == "story":
            acc = _get_story_acc()
            # routing 沿自查在 acc.start 之前（routing() 查询不改状态, K1 冻结;
            # story.py 零改动）：chat -> accumulate 沿 = 首帧 ctx, 才条件推送①。
            ctx_push_edge = acc.routing(session_id) != "accumulate"
            acc.start(session_id)
            # 261116-channel-resident-core P1（T6/T8）: 本连接「记录语境曾置位」标记
            # ——listen stop 分层收尾与 ctx 边沿兜底分态的判据（置位点之一；
            # 另一处 = _inject_record_context_enter 调用点）。
            _record_ctx_mark(websocket, session_id)
            if upstream is not None:
                # 261116 真机轮 A 修复轮 D1：进语境等价信号**无条件**注入了（幂等由
                # 引擎认领缝承载）——不再依赖 ctx_push_edge：泄漏会话态 / 重复 ctx /
                # 引擎腿重建（routing 已 accumulate）时若不注入，引擎不抑制 ASR 派发
                # （device-round-a-evidence §三真实缺陷面）。story_list 仍守边缘（↓）。
                await _inject_record_context_enter(
                    upstream, session_id=session_id, src="ctx_story",
                    edge=ctx_push_edge)
            if ctx_push_edge:
                try:
                    await _push_story_list(websocket, restore=True)  # ①恢复 = 引导态会话建立同拍（K5: restore:true 只填缓存不导航）
                except Exception:  # noqa: BLE001 — 推送失败不阻断 ctx 拦截消费
                    log.warning("story_ctx_push failed session_id=%s (ctx 拦截语义优先)",
                                session_id)
        elif source_page in ("points_home", "points_ledger"):
            # K2D-A2（契约 §四 points 两值）：普通问答语境——不切累积态、不推
            # story_list、不注 record 信号；只经引擎腿注入有界摘要（points_ledger
            # 语境可带只读 selected_id）。注入失败降级留痕、不阻断 ctx 拦截消费。
            try:
                summary = _build_points_ctx_summary(source_page, obj.get("selected_id"))
                if upstream is not None:
                    await _send_engine_leg_frames(upstream, [
                        {"type": POINTS_CTX_SIGNAL_TYPE, "summary": summary}])
            except Exception as e:  # noqa: BLE001 — 注入失败不阻断 ctx 拦截语义
                log.warning("points_ctx_inject_err corr_id=%s err=%s",
                            session_id, type(e).__name__)
            # 261116-channel-resident-core P1（T8）: 非 story 合法 ctx 的边沿兜底分态
            # ——points 两值的摘要注入照旧（零偏移），记录语境曾置位时才按 routing 动作。
            await _story_ctx_edge_fallback(session_id, websocket)
        elif source_page not in ("home", "schedule", "story_cover"):
            # 契约 §四：未知 source_page 拒绝并记日志，**绝不回退成 story**（静默吞掉
            # 会让新增取值（如 K5 story_cover 之外的新值）的接线缺陷不可见）。
            # 261116 P1（T8 负锚）: 未知值**不释放记录语境**——本 elif 行为逐字保留,
            # 不得把未知值并入兜底释放分支（m4k3 A7 / K2D-A3 双钉）。
            log.warning("session_ctx unknown_source_page=%r corr_id=%s",
                        source_page, session_id)
        else:
            # 261116-channel-resident-core P1（T8）: home / schedule / story_cover 合法
            # 非 story 取值——闭集零行为半保留（未置位时不动作），置位时走分态兜底。
            await _story_ctx_edge_fallback(session_id, websocket)
        return True
    if mtype == "kidpal_story_delete":
        gw_story.delete_story(STORIES_DIR, obj.get("id"), corr_id=session_id)
        await _push_story_list(websocket, restore=True)  # 删除执行后重推对账（三时点③; K5: restore:true 只填缓存不导航）
        return True
    if mtype == "kidpal_points_delete":
        # 契约 §四 kidpal_points_delete（2026-11-04 LANDED；K2D-A1）：设备按键确认后
        # 的私有上行 -> front 整条消费并拦截、不下透引擎；交 points.py 删除并按剩余
        # 分录重算，随后以权威 points_home + points_ledger 首页 restore 重推作隐式
        # ack 对账（重复/已不存在 id = 幂等 no-op 仍重推；非法 id 拒绝且零重推）。
        raw_id = obj.get("id")
        try:
            receipt = gw_points.delete_entry(POINTS_STATE_PATH, raw_id)
        except ValueError as exc:
            # 非法 id（非 str / 空串 / 纯空白）：拒绝并审计，零重推，仍整条消费。
            log.warning("points_delete rejected corr_id=%s id=%r detail=%s",
                        session_id, raw_id, exc)
            return True
        except Exception as e:  # noqa: BLE001 — 执行器硬失败不外抛炸连接（失败可见于日志）
            log.warning("points_delete failed corr_id=%s id=%r err=%s",
                        session_id, raw_id, type(e).__name__)
            return True
        corr_id = gw_mcp.corr_id()
        # 购买分录删除被拒（261214-pet-k1a-cloud；D-15 / EP-E2）：照常重推两帧对账
        # （隐式 ack 语义不变——设备不得困在删除确认态），且**仅该 points_ledger 帧**
        # 附 data.delete_refused = <待删分录 id>（设备按精确匹配退出确认，固件包对端
        # 语义）；其余任何账本帧不带该键。
        refused_id = (receipt.get("undeletable") and receipt.get("id")) or None
        try:
            home = gw_points.build_points_home(POINTS_STATE_PATH)
            home["data"]["restore"] = True   # 删除重推恒后台更新、不抢前台（契约 §四）
            await _push_display_payload(websocket, home)
            # 首页完整帧（cursor 缺省 = 最新首页, page.reset=True）——设备据此丢弃
            # 旧分页缓存再装首页（契约 §四 / §1.3⑧）。
            page = gw_points.build_points_ledger_page(POINTS_STATE_PATH)
            page["data"]["restore"] = True
            if refused_id:
                page["data"]["delete_refused"] = refused_id
            await _push_display_payload(websocket, page)
        except Exception as e:  # noqa: BLE001 — 推送失败不伪造成功；消费语义优先
            log.warning("points_delete_push_err corr_id=%s err=%s",
                        corr_id, type(e).__name__)
            return True
        log.info(
            "points_delete consumed corr_id=%s id=%s deleted=%s revision=%s balance=%s",
            corr_id, receipt.get("id"), receipt.get("deleted"),
            receipt.get("revision"), receipt.get("balance"))
        return True
    if mtype == "kidpal_story_fetch":
        ids = obj.get("ids")
        if not isinstance(ids, list):
            # 畸形载荷（缺 ids / ids 非数组 / null）：no-op + 审计；整条拦截不下透。
            log.warning("story_fetch rejected corr_id=%s id=<none> reason=invalid_ids",
                        session_id)
            return True
        for raw in ids:
            if not isinstance(raw, str):
                # 元素非字符串：逐条跳过（契约「逐 id 校验」；不崩、不回帧）。
                log.warning("story_fetch rejected corr_id=%s id=%r reason=invalid_type",
                            session_id, raw)
                continue
            rec = gw_story.fetch_story(STORIES_DIR, raw, corr_id=session_id)
            if rec is None:
                continue  # 拒绝审计已在 fetch_story 内留痕；不回帧
            await _push_display_payload(websocket, gw_story.story_text(rec))
        return True
    if mtype == "kidpal_story_discard":
        # F2 显式丢弃通知（契约 §四）：会话绑定以**连接权威**——按本连接 session_id
        # 取消，载荷 session_id 只进审计、绝不作取消键（防跨会话伪造取消）。
        payload_sid = obj.get("session_id")  # 审计参考，不信任为会话键
        dropped = False
        try:
            dropped = _get_story_acc().cancel(session_id, reason="discard")
        except Exception as e:  # noqa: BLE001 — 丢弃消费绝不外抛（幂等 no-op 语义）
            log.warning("story_discard corr_id=%s err=%s", session_id, type(e).__name__)
        # 审计一行（冻结 token story_discard + 本连接 session_id；载荷键仅参照）。
        log.info("story_discard corr_id=%s consumed=true cancelled=%s payload_session_id=%s",
                 session_id, dropped, payload_sid)
        # 261116 真机轮 A 修复轮 D2：丢弃 = 终止在途回合——返回前经**泵内本连接**引擎
        # 腿直发记录语境出语境信号（同一协程同一 upstream 顺序 await ⇒ 严格先于随后
        # 被转发的 listen stop；引擎收 stop 时语境已假 -> 尾音 ASR 不成回合，轮 A
        # 22:46:50「嗯。」→ TTS 的本体被掐断）。腿集只用泵内本连接对，不取全局登记腿
        # （多连接时会误打别的引擎腿）。本轮决策**不发 abort 帧**（轮 A 实证 abort 已
        # 收仍产 TTS；引擎冻结纪律禁置 client_abort，防波及 front 合法 speak 注入）。
        _discard_legs = [(websocket, upstream)] if upstream is not None else []
        await _release_record_context(session_id, _discard_legs)
        return True
    if mtype == "kidpal_points_page":
        # 契约 §四 kidpal_points_page（2026-11-04 LANDED；K0PTS-A5 重钉 2026-11-05）：设备
        # 发起详细账本分页请求 -> front 整条消费并拦截、不下透引擎；以 points.py 当前状态
        # 生成 §1.3⑧ points_ledger 应答，每请求至多回一帧。limit 越界 -> 拒绝记日志、不回帧；
        # 界内 -> 按设备请求的窗口取页（缺省 6，与设备单帧容量一致）。
        limit = obj.get("limit")
        if limit is None:
            limit = gw_points.PAGE_LIMIT_DEFAULT
        if (not isinstance(limit, int) or isinstance(limit, bool)
                or limit < gw_points.PAGE_LIMIT_MIN
                or limit > gw_points.PAGE_LIMIT_MAX):
            log.warning("points_page rejected corr_id=%s reason=invalid_limit limit=%r",
                        session_id, limit)
            return True
        cursor = obj.get("cursor")
        known_revision = obj.get("known_revision")
        if not isinstance(known_revision, int) or isinstance(known_revision, bool):
            known_revision = None  # 可选字段：缺省/畸形 = 不做版本重置判定
        try:
            page = gw_points.build_points_ledger_page(
                POINTS_STATE_PATH, cursor=cursor, known_revision=known_revision,
                limit=limit)
        except ValueError as exc:
            log.warning("points_page rejected corr_id=%s reason=%s", session_id, exc)
            return True
        if isinstance(cursor, str) and cursor:
            # 续页（含续页触发的版本重置）是后台取数：带 restore:true 不抢前台（契约 §四）。
            page["data"]["restore"] = True
        await _push_display_payload(websocket, page)
        log.info("points_page corr_id=%s cursor=%s reset=%s total=%s items=%d",
                 session_id, "cont" if cursor else "home",
                 page["data"]["page"]["reset"], page["data"]["page"]["total"],
                 len(page["data"]["items"]))
        return True
    return False


def _story_finish_on_phrase(session_id, obj) -> bool:
    """累积态 stt 命中收尾词 -> 收尾沿（S-F2.2 收尾；M4K1-A5）。

    仅累积态消费（问答会话零影响）；命中 -> 返回 True，上层走忠实整理收尾单源
    `_story_finish_session`（S-F2.2-AC4 v1.65：三式收尾均走整理回合成篇）；
    未命中 / 非累积态 -> False。触发句本身不入素材由整理输入装配前剔尾随收尾词承载
    （逐句 feed 语义不动）。"""
    if not session_id or not isinstance(obj, dict):
        return False
    if obj.get("type") != "stt":
        return False
    text = obj.get("text")
    if not isinstance(text, str) or not text.strip():
        return False
    if not gw_story.is_finish_phrase(text):
        return False
    acc = _get_story_acc()
    return acc.routing(session_id) == "accumulate"


# 重入守卫（进程级 in-flight 标志；261022-p3-record-front-polish-fix）：独立节拍缩短到
# 4s 后，引导/整理回合的 LLM 在途（asyncio.to_thread 6~7s）期间下一拍会重入 -> 同会话
# 双引导轮。不用 asyncio.Lock：冻结齿逐次 asyncio.run 直调本函数（同一 Lock 跨事件循环
# 复用会绑死首个 loop 并抛 RuntimeError），布尔标志等价且跨循环安全。sweep 任务无 stop
# 语义（与 _alert_loop_task 对齐、从不 cancel），不存在「取消后 to_thread 仍在跑」窗口。
_story_sweep_inflight = False


async def _story_timeout_sweep(now=None) -> int:
    """卡壳计时 sweep 单源入口（签名 (now=None) 不变；语义说明见
    `_story_timeout_sweep_body`）。

    重入守卫：上一拍仍在途 -> 本拍跳过（skip，返回 0），锁在 finally 释放。守卫只拦
    并发重入，不触单轮内路径——「空/异常 = 本轮不播报仍计轮」（q6/E3）语义零偏移。"""
    global _story_sweep_inflight
    if _story_sweep_inflight:
        log.debug("story_timeout_sweep skipped=inflight")
        return 0
    _story_sweep_inflight = True
    try:
        return await _story_timeout_sweep_body(now)
    finally:
        _story_sweep_inflight = False


async def _story_timeout_sweep_body(now=None) -> int:
    """卡壳计时 sweep（261019-p3-record-dialogue-guide 重写；签名 (now=None) 不变）+
    pending-stop 10s 挂起窗口保留（SAO 家族齿 must-stay-green）。

    每 tick 先巡检 pending-stop 挂起超时：纯决策 pending_timed_out_sessions 取挂起
    >=10s（PENDING_STOP_SECONDS）的会话，release_pending 释放回闲聊态（不写空故事）。
    再走卡壳引导/自动收尾（120s 纯静默语义已退役——requirements v1.65 S-F2.2-AC5）：

      ② stuck-due（stuck_due_sessions 命中）会话执行引导回合：引导制品 prompt →
         _openclaw_chat_once（R1-F4 provider 出口，loopback 18789）→ 有文本 =
         kidpal_speak 注入播报（ADR-003 通道，不以提醒帧形态下发；播报文本受
         GUIDE_SPEECH_MAX_CHARS 篇幅上限夹紧）；**返回空/异常 = 本轮不播报仍计轮**
         （mark_guide_round，q6/E3 收声不停摆）。引导轮不归档、不下发 start_organizing
         （引导不是收尾）。末段引导轮（GUIDE_ROUND_LIMIT）已发的会话不再发第 3 轮。
      ③ auto-finish（auto_finish_due_sessions 命中，先于引导判定——第 2 轮计时到仍
         无回应即收尾，不再发第 3 轮引导）→ 三式收尾统一下发：control/start_organizing
         恰一帧（重复幂等——收尾后 routing 回 chat，重复 sweep 不再命中）+ 出语境信号
         active=false + 走整理回合。计时阈值 = STUCK_GUIDE_SECONDS +
         GUIDE_RESPONSE_WINDOW_SECONDS（末段引导后的应答窗：窗内留给 ASR 收尾词链路，
         窗耗尽才自动收尾——缺陷③「说完了」孤儿帧竞态）。
      ④ 整理回合：一次性、忠实指令（整理制品）、标题 ≤12 字同回合产出 → archive_story
         （既有零改）→ story_text(seq) + story_list 三时点②；失败 = 当轮素材不归档 +
         固定安抚句 kidpal_speak（R1-N4，不发明新语义）。

    sweep 以注入 now 驱动全部纯决策与轮次记账（stuck_due_sessions /
    auto_finish_due_sessions / mark_guide_round 均传该 now——时钟注入纪律，不落墙钟；
    否则离线快进不可测）。返回自动收尾会话数（K6 归因）。"""
    acc = _get_story_acc()
    now_dt = now if now is not None else datetime.now(timezone.utc)
    # pending-stop 挂起超时（10s 无转写）-> 释放挂起态、不写空故事（SAO-A3②）
    for sid in acc.pending_timed_out_sessions(now_dt):
        if acc.release_pending(sid):
            log.info("story_pending_timeout corr_id=%s released=true", sid)
            # 261116-channel-resident-core P1（T7，承重缺口）: 通道常驻后连接级 teardown
            # 不再兜底释放（会话结束不拆通道），本分支是记录语境释放的最后一扇门——
            # 不补则引擎对该连接永久抑制 = 设备哑火。腿集形态逐字沿 _story_auto_finish
            # （_session_legs(sid) or list(_alert_legs)）；story.py 三缝零改动。
            await _release_record_context(sid, _session_legs(sid) or list(_alert_legs))
    finished = 0
    # ③ 自动收尾先于引导判定：第 2 轮计时到仍无回应即收尾（不再发第 3 轮引导）。
    # 应答窗（261022-p3-record-front-polish-fix 缺陷③；FROZEN CONTRACT A/C 节）：自动
    # 收尾阈值 = 旧触发点（STUCK_GUIDE_SECONDS）**叠加**应答窗——末段引导后先留
    # GUIDE_RESPONSE_WINDOW_SECONDS 给 ASR 收尾词链路（实测 5~14s 恒迟到），窗内「说完了」
    # 经 is_finish_phrase 走正常收尾（不成孤儿帧），窗耗尽后自动收尾照常（恰一帧 + 幂等
    # 既有语义零偏移）。常量现读模块全局（monkeypatch 可调，FP-X2 单源）。
    finish_timeout_s = gw_story.STUCK_GUIDE_SECONDS + GUIDE_RESPONSE_WINDOW_SECONDS
    for sid in acc.auto_finish_due_sessions(now_dt, timeout_s=finish_timeout_s):
        await _story_auto_finish(sid, now_dt)
        finished += 1
    # ② 卡壳引导回合（stuck-due 命中；LLM 失败/空 = 抑制计轮仍走，收声不停摆）。
    # 末段引导轮（GUIDE_ROUND_LIMIT）已发的会话不再发第 3 轮——那段时长正是应答窗，
    # 播放第三段引导会把孩子正说的收尾话盖过去（缺陷③本体）；等 ③ 的自动收尾接位。
    for sid in acc.stuck_due_sessions(now_dt):
        if acc.guide_rounds(sid) >= gw_story.GUIDE_ROUND_LIMIT:
            continue
        await _story_guide_round(sid, now_dt)
    return finished


async def _story_guide_round(sid, now_dt) -> None:
    """卡壳引导回合（S-F2.2-AC2）：引导制品指令 + 已讲内容 -> 引导 LLM -> 有文本 =
    kidpal_speak 播报注入；空/异常 = 本轮不播报仍计轮（q6/E3）。引导轮不归档、
    不下发 start_organizing（引导不是收尾）。mark_guide_round 恒传注入 now（时钟
    注入纪律，不落墙钟）。

    在途双点存续守卫（261021-p3-record-cancel-lifecycle F3①②，[SC-B]）：
      ① 入口守卫：build_organizing_input 返 None（会话已释放 / 累积为空）-> 直接返回，
         零 LLM、零播报、零计轮、零会话壳（mark_guide_round 内部 _ensure 会重建会话壳,
         连 mark 都不得触达）；
      ② 播报前复查：LLM 在途期间 discard / 断连 teardown / 收尾词路径可能已 cancel 该
         会话 -> routing 不再 "accumulate" 则丢弃产出（不播报、不计轮、不留壳）。"""
    acc = _get_story_acc()
    spoken = acc.build_organizing_input(sid)
    if spoken is None:
        log.info("story_guide_round corr_id=%s skipped=no_session", sid)
        return
    prompt = _load_prompt_artifact(_GUIDE_PROMPT_FILE)
    if not prompt.strip():
        # 修正案 R2（live 证伪回退 · 2026-10-24 human-correction f13a53a8）：仅 warning
        # 留痕，user 消息形态零差（恒定包装承载指令）。
        log.warning("story_guide_prompt_fallback corr_id=%s file=%s "
                    "reason=artifact_missing", sid, _GUIDE_PROMPT_FILE)
    # 恒定「指令 + 素材」包装（R2）：恢复验证过的形态——live 证伪 request 级 system
    # 不被跟随后，指令唯一可靠载体回落 user 消息（整理回合同口径）。
    # 机器指令显式标记（261212-oneshot-wrapper-machine-marker）：与整理回合同口径，
    # 紧贴指令句之前、与指令句同行（reviewed plan §2）。
    user_text = (f"孩子到目前为止讲的内容：\n{spoken}\n\n"
                 + _ONESHOT_MACHINE_MARKER
                 + "孩子停顿了，请按指令给一句轻声引导。")
    # 261024（一次性回合统一携 user）：LLM 调用前取一次会话腿快照**仅用于身份**
    # （播报腿集判据零偏移——仍在下行回复后取 _session_legs(sid) or list(_alert_legs)，
    # 不动在途断连的播报目标语义）。缺席 = 诚实降级（条件传参空 -> 缺 user 键）。
    device_id = _legs_device_id(_session_legs(sid) or list(_alert_legs))
    chat_kwargs = {"user": device_id} if device_id else {}
    if not device_id:
        log.info("story_guide_round corr_id=%s oneshot_user=absent "
                 "reason=device_id_missing", sid)
    # 261020 D4-1 同族：引导回合的同步 LLM 调用同样移出事件循环（sweep 路径上一轮
    # 冻结会吃掉下一轮收尾沿的及时性，与整理回合同根因）。
    reply = await asyncio.to_thread(
        _openclaw_chat_once,
        prompt,
        user_text,
        **chat_kwargs)
    if acc.routing(sid) != "accumulate":
        # 在途期间会话已释放（丢弃 / 断连 / 收尾）——产出丢弃是正确行为（F3④）。
        log.info("story_guide_round corr_id=%s dropped=session_released", sid)
        return
    if reply:
        # 腿集会话归口（[SC-D]）：只打该会话归属连接的引擎腿；映射缺席（无登记连接,
        # 离线/既有直调形态）= 退回全局腿，与 261019 现状等价。
        # 机器指令标记剥离（261212-oneshot-wrapper-machine-marker 写侧防护）：必须在
        # 截断与播报**之前**去掉标记字面——否则标记随前缀整串漏给孩子；去掉标记、
        # 保留内容（不是整条静默）。
        cleaned_reply = _strip_oneshot_machine_marker(reply)
        # 单段引导播报篇幅上限（261022-p3-record-front-polish-fix 缺陷③；CONTRACT A 节）：
        # 超限按 GUIDE_SPEECH_MAX_CHARS 截断——截断产物恒为原文前缀（不另编内容），
        # 上限内原样保真；常量现读模块全局（monkeypatch 可调）。
        spoken_text = cleaned_reply[:GUIDE_SPEECH_MAX_CHARS]
        await _speak_to_engine_legs(spoken_text, _session_legs(sid) or list(_alert_legs))
        log.info("story_guide_round corr_id=%s spoken=yes rounds=%d chars=%d%s",
                 sid, acc.guide_rounds(sid) + 1, len(spoken_text),
                 "" if spoken_text == cleaned_reply else " truncated=true")
    else:
        log.info("story_guide_round corr_id=%s spoken=no (suppressed, still counts)",
                 sid)
    acc.mark_guide_round(sid, now=now_dt, suppressed=not reply)


async def _story_auto_finish(sid, now_dt) -> None:
    """自动收尾（S-F2.2-AC5）：委托三式收尾单源 `_story_finish_session`。

    腿集 = **该会话归属连接**的腿（`_session_legs(sid)`，[SC-D] 会话归口；261021 F3⑤
    ——zombie 会话的收尾帧族不得打进新连接）。映射缺席（无登记连接 = 离线/既有直调
    形态）退回 `_alert_legs` 当前在线腿快照，与 261019 现状等价。start_organizing 恰
    一帧 + 出语境信号 -> 素材装配 -> 会话释放 -> 整理回合归档 -> story_text + story_list
    三时点②；失败 = 当轮素材不归档 + 固定安抚句 kidpal_speak（R1-N4）。重复幂等由
    会话状态沿承载（收尾后会话已释放，重复 sweep 不再命中）。now_dt 保留签名兼容
    （sweep 时钟注入纪律；本函数不另取墙钟）。"""
    await _story_finish_session(sid, _get_story_acc(),
                                _session_legs(sid) or list(_alert_legs))


def _bearer(header: Optional[str]) -> str:
    """Pick the raw Authorization value (or ''), ready for constant-time compare."""
    return header or ""


def _require_device(authorization: Optional[str]) -> tuple[bool, int]:
    """Mechanical forced-auth gate (mechanical short-circuit like ARQ-260902 lesson)."""
    return gw_auth.authorize(DEVICE_TOKEN, _bearer(authorization))


def _unauthorized() -> JSONResponse:
    return JSONResponse(status_code=401, content={
        "error": {"category": "auth", "fingerprint": "front.bad-device-token",
                  "failingStep": "require_device", "message": "invalid/missing device bearer token"}})


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "gateway_modules": [
        gw_auth.TOKEN_MIN_CHARS, bool(gw_provider.FEATURE_STREAMING_FORBIDS_MAX_TOKENS),
        sorted(gw_display.VALID_VIEWS), gw_fallback.SOOTHING_TIMEOUT_MS, gw_mcp.TOOL_DISPLAY]}


@app.post("/command")
async def command(request: Request, authorization: Optional[str] = Header(default=None)):
    """Boundary: Bearer auth then empty-text -> 400 (never silently 200). Non-empty -> ok."""
    ok, status = _require_device(authorization)
    if not ok:
        return _unauthorized()
    try:
        body = await request.json()
    except Exception:  # noqa: BLE001
        return JSONResponse(status_code=400, content={"error": {"message": "body must be JSON"}})
    text = (body.get("text") or "").strip() if isinstance(body, dict) else ""
    if not text:
        # same empty-input boundary as the ws/shim path: reject 400.
        return JSONResponse(status_code=400, content={"error": {
            "category": "validation", "fingerprint": "front.empty-text",
            "failingStep": "command.validate", "message": "empty text rejected"}})
    # non-empty: assemble a kidpal/display mcp relay as a minimal adaptation smoke.
    display = {"view": "text", "data": {"text": text}}
    ok_disp, reason = gw_display.validate_display(display)
    envelope = gw_mcp.display_tool_call(display) if ok_disp else {"error": "invalid-display:" + reason,
                                                                  "fallback": gw_fallback.ERROR_FALLBACK}
    return JSONResponse(status_code=202, content={"accepted": True, "mcp": envelope,
                                                  "correlation_id": gw_provider.corr_id()})


@app.post("/adaptation/dryrun")
async def adaptation_dryrun(request: Request, authorization: Optional[str] = Header(default=None)):
    """Probe the gateway adaptation assembly (validate_display + truncate + relay)."""
    ok, status = _require_device(authorization)
    if not ok:
        return _unauthorized()
    try:
        payload = await request.json()
    except Exception:  # noqa: BLE001
        return JSONResponse(status_code=400, content={"error": {"message": "body must be JSON"}})
    view = (payload or {}).get("view", "text") if isinstance(payload, dict) else "text"
    data = (payload or {}).get("data", {"text": ""}) if isinstance(payload, dict) else {"text": ""}
    ok_disp, reason = gw_display.validate_display({"view": view, "data": data})
    truncated = gw_fallback.truncate_for_display((data.get("text") or ""))
    return JSONResponse(content={
        "slide": ok_disp, "reason": reason,
        "v32_truncated": truncated,
        "soothing_timeout_ms": gw_fallback.SOOTHING_TIMEOUT_MS,
        "relay": gw_mcp.display_tool_call({"view": "text", "data": {"text": truncated}}) if ok_disp else None})


# --- ws-proxy text takeover (TaskPackage 260907-g-relay-fix / 契约 §1.5 step 3) -----
# FROZEN OFFLINE CONTRACT — see server/acceptance/test_g_relay_fix.acceptance.py. These
# four callables + the wired pumps in ws_gateway below are the defect body fix: the real
# proxy path now takes over the engine text stream (the /command & /dryrun demo paths were
# never the defect). 决策23: 设备 JSON-RPC 回执 = 送达确认, front 只消费不重发.

# Fence marker as produced by OpenClaw (contract §1.4). The engine's sentence splitter can
# strip the newline after the opener (live session 95ccf407), so the opener is matched in
# BOTH canonical (```display \n <json> \n ```) and inline (```display<json>```) forms.
_DISPLAY_FENCE_RE = re.compile(r"```display(.*?)```", flags=re.DOTALL)


def strip_display_fences(text: str) -> tuple[str, "list[str]"]:
    """Pure syntactic split of engine LLM text (contract §1.5 step 3 is the gateway's job).

    Returns (speech_text, display_blocks). Every ```display fenced block is removed from
    the speech track with ZERO residue (no ``` and no fence-body chars leak into speech),
    and the raw fence bodies are returned verbatim in order as a list of str — NOT parsed,
    so dirty bodies are still handed to the downstream mechanical check (display_schema) to
    reject. Text outside fences is preserved verbatim, in order. No fence -> (text, []).
    """
    blocks = [m.group(1) for m in _DISPLAY_FENCE_RE.finditer(text)]
    speech = _DISPLAY_FENCE_RE.sub("", text)
    return speech, blocks


def _friendly_downgrade_view(_reason: str) -> dict:
    """A non-empty, schema-legal friendly text view to downgrade a dirty/supersized display
    block to — never the raw dirty payload (contract §1.5: 脏 JSON 拒绝并降级友好提示; V27)."""
    return {"view": "text", "data": {"text": "这张小卡片没显示好，先专心听我说话吧。"}}


def _display_wire_arguments(payload: dict) -> dict:
    """The device wire shape for kidpal/display arguments (firmware mcp_server.cc:105 — BOTH
    the view and data Properties are String-typed; the device parses the data string itself,
    an object-typed data is rejected)."""
    return {"view": payload.get("view"), "data": json.dumps(payload.get("data"), ensure_ascii=False)}


def build_display_tool_calls(blocks: list) -> list:
    """One kidpal/display JSON-RPC tools/call envelope per block, in order, NEVER silently
    dropped (len(result) == len(blocks)).

    A block that parses as JSON and passes display_schema.validate_display is relayed with
    arguments at the DEVICE wire shape {"view": <str>, "data": <json.dumps(data) STRING>}
    (data round-trips via json.loads(arguments["data"]) == the validated payload's data).
    Anything else (dirty / schema reject) is DOWNGRADED, not silent: a friendly text view
    that itself passes validate_display with non-empty text, never the raw dirty payload.
    """
    calls = []
    for block in blocks:
        payload = None
        if isinstance(block, str):
            try:
                payload = json.loads(block)
            except (TypeError, ValueError):
                payload = None
        # 「帮我显示课表」意图薄载荷截获展开（M3K3-A2）：LLM 只发 {view:schedule,
        # data:{}}，在 validate_display/下发之前被替换为新鲜周网格（单源复用
        # schedule.expand_schedule_intent_payload -> week_grid_payload）。恰薄载荷
        # 才截获；读不到 schedule.md / 其它形状 -> _expand_schedule_intent 返回
        # None，原样走既有 relay 链交 display_schema 机械门裁决（Q5）。
        front_expanded = False
        if payload is not None:
            expanded = _expand_schedule_intent(payload)
            if expanded is not None:
                payload = expanded
            else:
                # 积分导航薄载荷截获展开（契约 §1.3⑦⑧ 生产纪律；K0PTS-A3）：恰
                # `{"view":points_*, "data":{}}` 由 front 依据 points.py 当前状态展开为
                # 完整帧，**不带 restore**（显式打开 = 主动展示）。
                expanded_points = _expand_points_nav_intent(payload)
                if expanded_points is not None:
                    payload = expanded_points
                    front_expanded = True
                else:
                    # story_list 导航薄载荷截获展开（契约 §1.3③/§1.5；S-F2.6-AC4）：
                    # 恰 `{"view":"story_list","data":{}}` 由 front 依据 story.py 现算展开为
                    # 完整非 restore 帧（显式「打开故事」= 主动展示进封皮）。
                    expanded_story = _expand_story_nav_intent(payload)
                    if expanded_story is not None:
                        payload = expanded_story
                        front_expanded = True
        if payload is not None:
            # front 展开的完整 points 帧即 front 机械产物，走自推通路语义（self_push）
            # ——积分来源门禁不放行引擎侧完整帧，但不得自拒 front 自己的展开结果。
            ok, reason = gw_display.validate_display(payload, self_push=front_expanded)
        else:
            ok, reason = False, "display block is not JSON-object parseable"
        if ok:
            # Q7 收紧（story 单源）：引擎侧来源的 story_list/story_text 块降级为友好 text
            # （与脏块降级同语义），绝不把 story 载荷透传给设备；其它 view 照既有语义中继。
            # 积分来源门禁（契约 §1.5，K0PTS-A3）由 display_schema 承载：引擎侧完整
            # points 帧在 validate_display 被拒，走下方同款友好 text 降级（front 展开的
            # 完整帧带 self_push 语义，不落此分支）。
            if payload.get("view") in _STORY_SINGLE_SOURCE_VIEWS and not front_expanded:
                display = _display_wire_arguments(
                    _friendly_downgrade_view("story_single_source"))
            else:
                display = _display_wire_arguments(payload)
        else:
            display = _display_wire_arguments(_friendly_downgrade_view(reason))
        calls.append(gw_mcp.display_tool_call(display))
    return calls


async def _relay_display_blocks_to_device(blocks: list, websocket, session_id=None,
                                          upstream=None, edge_probe=None) -> bool:
    """Send each display relay envelope toward the device as its OWN
    {"type":"mcp","payload":<envelope>} frame (firmware application.cc:492 routes ONLY
    type=mcp into McpServer::ParseMessage; :532 drops every other type — the deprecated
    display_relay wrapper ended exactly there).  多块多帧, no batching.

    session_id (additive, P3-A4): 若给定，旁路消费 control/start_recording 把该会话切
    累积态（契约 §1.4）；wire 输出不变（决策23: front 只消费不重发）。
    upstream (additive, F9 修复轮): 引擎腿（泵路径传入）——积分短窗去重命中的
    kidpal_speak 语音反馈经它注入（_consume_points_intent 的 upstream 形参透传）；
    缺省 None = 直调/旁路路径零注入（与达标回执 home 帧同一消费语义）。
    edge_probe (additive, 261116 真机轮 A 修复轮 D1): 可变列表出参——本批命中
    control/start_recording 消费时把「消费前 routing 非 accumulate」的 bool 追加进去；
    调用方（泵两处）据此给审计行标 edge；缺省 None = 不采集。
    返回 True = 本批块中有 control/start_recording 被消费（**consumed** 语义——不再
    区分是否边缘；261116 D1 两收敛入口同口径无条件注入 active=true）。"""
    consumed = False
    for block in blocks:
        parsed = None
        if isinstance(block, str):
            try:
                parsed = json.loads(block)
            except (TypeError, ValueError):
                parsed = None
        else:
            parsed = block
        # 积分薄意图截获执行缝（K0PTS-A1/A2/A4；契约 §1.4 网关决定类，2026-11-04）：
        # **两侧 relay 路径收敛于此**（side-channel 与 fence 两路都过本函数）——消费即
        # continue，控制帧绝不透传给设备；拒绝路径同样已消费（不落账、不推送、不透传）。
        if await _consume_points_intent(websocket, parsed, upstream=upstream):
            continue
        # end_session 薄意图截获-自推缝（契约 §1.4 截获转发类；261117-session-end-intent-
        # longretry）：两侧 relay 路径收敛于此——消费即 continue, 控制帧不透传（front
        # 经 _push_display_payload 自推恰一帧，与降级/透传互斥，无回环双发）。
        if await _consume_end_session_intent(websocket, parsed):
            continue
        if session_id is not None:
            # 边缘自查须在 _story_route_display_payload 的 acc.start 之前（消费即转
            # accumulate，事后查不到原态）。
            enter_edge = _get_story_acc().routing(session_id) != "accumulate"
            if _story_route_display_payload(session_id, parsed):
                consumed = True
                if edge_probe is not None:
                    edge_probe.append(enter_edge)
        envelope = build_display_tool_calls([block])[0]
        await websocket.send_text(
            json.dumps({"type": "mcp", "payload": envelope},
                       ensure_ascii=False, default=str)
        )
    return consumed


async def pump_upstream_to_client(upstream, websocket, session_id=None) -> None:
    """Engine->device leg of the ws proxy WITH takeover (this is the defect body).

    upstream is an async-iterable of frames (str|bytes, websockets-client shape); the device
    websocket has send_text()/send_bytes(). Binary (audio) frames forward unchanged. Text
    frames that are JSON objects carrying a string "text" field (the llm/tts 文字同步 stream)
    are fence-stripped via strip_display_fences before forwarding, and each extracted display
    block is relayed toward the device as a kidpal/display tools/call envelope from
    build_display_tool_calls (a small wrapper text frame makes the envelopes discoverable).
    Frames without a text field (hello, state, ...) forward verbatim.

    session_id 由 ws_gateway 生成（每连接一个不可复用的 uuid 键；P3-A4 累积态路由 + 包 9b
    F6 弃用 websocket 对象地址（CPython id）复用），两条腿共享同一键以贯穿 start/feed/stop/cancel。
    默认 None = 无连接会话（旁路故事 feed/stop 接线不触发），保 g-relay-fix 冻结的 2-arg 调用契约不破。

    Package B 等价信号注入（261019-p3-record-dialogue-guide，ADR-013；261116 D1 去边缘化）：
      进语境 = control/start_recording 消费沿（side-channel / fence 两 relay 路径收敛）
      同拍向**引擎腿**无条件注入 kidpal_record_context active=true（幂等由引擎认领缝承载）；
      出语境 = 三式收尾（收尾词归档 / pending 真机序归档同拍）向引擎腿注入 active=false
      + 设备腿统一下发 control/start_organizing 恰一帧（q2 = ⓒ；自推通路 self_push=True）。

    D2/B9 会话关闭门（261116 真机轮 A 修复轮）：arm 单点 = _release_record_context；
    门内丢弃引擎腿→设备腿的迟到二进制音频帧与 tts/llm 文本帧（stt 与 mcp 照常放行）；
    disarm 在泵上行（listen start / ctx(story)）。
    """
    try:
        async for frame in upstream:
            if isinstance(frame, bytes):
                # D2/B9 会话关闭门：门内迟到音频帧丢弃（除非 front 自注出音令牌在场）。
                if _closed_gate_closed(websocket) and not _speech_token_active(websocket):
                    continue
                await websocket.send_bytes(frame)
                continue
            try:
                obj = json.loads(frame)
            except (TypeError, ValueError):
                await websocket.send_text(frame)  # non-JSON text: forward verbatim
                continue
            if not isinstance(obj, dict):
                await websocket.send_text(frame)  # non-object JSON: forward verbatim
                continue
            # D2/B9 会话关闭门：门内 tts / llm 文本帧丢弃；令牌在场 = front 自注出音，
            # 整轮放行**含其 tts stop**——**先判令牌后清令牌**（stop 帧本身已放行，
            # 清理只影响后续帧；反过来会把 stop 吞掉 -> 设备 Speaking 悬挂）。
            if _closed_gate_closed(websocket) and obj.get("type") in ("tts", "llm"):
                if not _speech_token_active(websocket):
                    continue
                if obj.get("type") == "tts" and obj.get("state") == "stop":
                    _speech_token_clear(websocket)
            # 云侧累积接线 (包 9b HWV-A10 / 261001)：ASR 上行 stt 帧命中累积态则喂缓冲
            # （旁路消费，转发不变，决策23）；pending-stop 态（listen/state=stop 先到、转写后到
            # 的真机序 SAO-A1）的转写到达 = 收尾沿 -> 忠实整理收尾单源（S-F2.2-AC4 v1.65）。
            if _story_feed_from_stt(session_id, obj):
                await _story_finish_session(session_id, _get_story_acc(),
                                            [(websocket, upstream)])
            # 累积态收尾词收尾（S-F2.2 收尾）：stt 命中「我说完了/讲完啦/说完了」-> 同一
            # 整理收尾单源成篇（三式收尾统一）；问答会话零影响（检测仅累积态消费）。
            if _story_finish_on_phrase(session_id, obj):
                await _story_finish_session(session_id, _get_story_acc(),
                                            [(websocket, upstream)])
            if obj.get("type") == SIDE_CHANNEL_TYPE:
                # engine-internal display-blocks side channel: INTERCEPT (never forwarded
                # verbatim — the device must not see the engine transport frame), drive the
                # raw blocks through the same relay chain.
                edge_probe: list = []
                if await _relay_display_blocks_to_device(obj.get("blocks") or [], websocket,
                                                         session_id, upstream,
                                                         edge_probe=edge_probe):
                    # 261116-channel-resident-core P1（T6/T8）: 记录语境置位点之二
                    # （引擎侧 start_recording 注入沿）——本连接进入过记录语境。
                    _record_ctx_mark(websocket, session_id)
                    await _inject_record_context_enter(
                        upstream, session_id=session_id, src="start_recording",
                        edge=bool(edge_probe and edge_probe[0]))
                continue
            text_field = obj.get("text") if isinstance(obj, dict) else None
            if isinstance(text_field, str):
                speech, blocks = strip_display_fences(text_field)
                if not blocks:
                    await websocket.send_text(frame)  # no display fence: verbatim
                    continue
                # forward the fence-stripped speech text on the original carrier frame…
                relay = dict(obj)
                relay["text"] = speech
                await websocket.send_text(json.dumps(relay, ensure_ascii=False))
                # …and each display envelope to the device as its own mcp frame.
                edge_probe = []
                if await _relay_display_blocks_to_device(blocks, websocket, session_id,
                                                         upstream, edge_probe=edge_probe):
                    # 记录语境置位点之二（fence 路径同族）。
                    _record_ctx_mark(websocket, session_id)
                    await _inject_record_context_enter(
                        upstream, session_id=session_id, src="start_recording",
                        edge=bool(edge_probe and edge_probe[0]))
            else:
                await websocket.send_text(frame)  # no text field (hello/state): verbatim
    except Exception:  # noqa: BLE001 — proxy teardown ends the pump gracefully.
        pass


async def _inject_record_context_enter(upstream, *, session_id=None, src="",
                                       edge=False) -> None:
    """进语境等价信号注入引擎腿（active=true；失败降级留痕）。

    本函数是审计行的**唯一** emit 点（三处调用点共用：ctx(story) 消费沿 / side-channel
    relay 沿 / fence relay 沿），字段 corr_id=<sid> src=ctx_story|start_recording
    edge=true|false injected=true|false。冻结验收按源文本计数该审计 token（front_app.py
    内恰 1 处）——注释/文档不得复述该字面，否则区分力被稀释。"""
    injected = False
    try:
        injected = bool(await _send_engine_leg_frames(
            upstream, [{"type": RECORD_CTX_SIGNAL_TYPE, "active": True}]))
    except Exception as e:  # noqa: BLE001 — 注入失败不阻断泵转发
        log.warning("story_record_ctx_inject_err err=%s", type(e).__name__)
    log.info("story_record_ctx_enter corr_id=%s src=%s edge=%s injected=%s",
             session_id, src, "true" if edge else "false",
             "true" if injected else "false")


async def _issue_finish_downlink(session_id, upstream, websocket) -> None:
    """三式收尾统一下发（q2 = ⓒ 裁定；261019-p3-record-dialogue-guide RDG-A6）：

    归档成功同拍向本连接设备腿下发 control/start_organizing 恰一帧（front 机械
    自推单源, self_push=True 放行）。腿 = 泵自身双腿（本连接权威对，不经
    _alert_legs——避免与登记腿重复下发双帧）。幂等由会话状态沿承载：归档后 routing
    回 chat, 同一收尾沿的重复消费（feed_rec / finish_rec 双路径互斥）与重复 sweep
    不再命中。单腿失败降级留痕, 不连坐另一腿、不阻断泵。

    261022 真机轮修订：kidpal_record_context active=false 出语境信号**不再在此处
    发**——原形态在整理回合开始前就解除引擎抑制，收尾后迟到的幻听 STT（KPLOG006
    23:59:30 「Thank you」）被引擎当普通对话派发 LLM 并播报「我没听清/再说一遍」，
    盖过整理演出。出语境改由 _story_finish_session 在整理回合**完成后**发
    （_release_record_context 单源）——整理期间孩子的后续话语走闭嘴回显，不进对话。"""
    try:
        await _push_display_payload(websocket, dict(START_ORGANIZING_PAYLOAD))
    except Exception as e:  # noqa: BLE001 — 单腿失败不连坐
        log.warning("story_start_organizing_push_err corr_id=%s err=%s",
                    session_id, type(e).__name__)


async def _release_record_context(session_id, legs) -> None:
    """出语境单源（261022 真机轮修订）：kidpal_record_context active=false 逐引擎腿
    注入（引擎抑制解除）。收尾路径统一在**整理回合完成后**调用——迟到 STT 在整理
    期间走闭嘴回显不进对话（孤儿幻听不再触发 LLM 播报）。空素材/纯幻听拒绝路径
    同样必须调用（会话已释放但引擎语境标志尚活——不解除 = 后续正常对话被抑制）。"""
    for _device_ws, engine_ws in list(legs):
        try:
            await _send_engine_leg_frames(
                engine_ws, [{"type": RECORD_CTX_SIGNAL_TYPE, "active": False}])
        except Exception as e:  # noqa: BLE001 — 单腿失败降级留痕不连坐
            log.warning("story_record_ctx_exit_err corr_id=%s err=%s",
                        session_id, type(e).__name__)
    # 261116-channel-resident-core P1（T6/T8）: 「记录语境曾置位」标记的清位**单点**——
    # 三个既有调用点（空素材 / 归档拒绝 / 整理完成）与新增的 sweep 释放、ctx 边沿释放
    # 自动一致（重复 ctx / 重复 listen stop 的幂等由此单源承载）。
    _record_ctx_clear(session_id, legs)
    # 261116 真机轮 A 修复轮 D2/B9: 会话关闭迟到帧门的 **arm 单点**——本函数被
    # discard / 空素材 / 归档拒绝 / 整理完成 / pending sweep / ctx 边沿六类出语境
    # 触发共用，故门覆盖全部关闭路径；disarm 在设备下一次上行（listen start / ctx(story)）。
    for device_ws, _engine_ws in list(legs):
        _closed_gate_arm(device_ws)


async def _story_finish_session(session_id, acc, legs) -> "dict | None":
    """三式收尾单源（261019-p3-record-dialogue-guide fixer R3；S-F2.2-AC4 v1.65）：

    语音收尾词路径（_story_finish_on_phrase）、KEY listen-stop 立即归档半
    （_story_stop_on_listen_stop）、pending-stop 恢复归档半（_story_feed_from_stt）、
    自动收尾（_story_auto_finish）全部委托本函数——整理回合范式单源。

    序：
      ① 素材装配（build_organizing_input 只读）+ 会话释放（cancel 终态统一，任一分支
         不挂死；先于演出 await 释放，防并发 sweep 重复命中同一收尾沿）；
      ② 演出先行：逐腿 control/start_organizing 恰一帧 + 出语境 kidpal_record_context
         active=false（_issue_finish_downlink 同源）；
      ③ 忠实整理回合 + 归档（_organize_and_archive）；
      ④ 成功 -> story_text 正文 + story_list 三时点②（逐设备腿）；
         失败按 reason 分两档（261116 轮 C SCRF-C2）：静默释放类（模型声明无内容）
         = 不安抚、只发 story_list 页面退出帧；丢稿类 = 当轮素材不归档 + 固定安抚句
         ORGANIZING_FAIL_SOOTHING 经 kidpal_speak 下发（R1-N4；逐引擎腿，与引导回合
         同型通道、不产生提醒帧）+ **补 story_list 页面退出帧**（逐设备腿；设备已进
         ORGANIZING 过渡态，无下行帧即困死整合页，261021 真机轮 R6 修复——列表 total
         不虚增，仅缺 story_text 正文帧）；
      空素材（只有收尾词/无累积）-> 不归档、不演出、不安抚（无可丢内容），仅释放。

    legs = [(device_ws, engine_ws)] 当前在线腿快照（泵路径 = 本连接双腿；sweep 路径 =
    _alert_legs）。单腿失败降级留痕、不连坐其它腿。返回归档记录或 None（K6 归因）。"""
    raw = acc.build_organizing_input(session_id) or ""
    material = gw_story.strip_trailing_finish_words(raw).strip()
    acc.cancel(session_id, reason="finish")
    if not material:
        log.info("story_finish corr_id=%s archived=false reason=empty_material", session_id)
        # 261022 真机轮修订：空素材路径此前零下行帧 = 引擎语境标志永不解除（后续
        # 正常对话被抑制的潜伏缺陷）——同样必须出语境。
        await _release_record_context(session_id, legs)
        return None
    # 261020 D4-2 ①归档边界内容守卫：纯幻听/近无内容（单语气词、纯标点）不归档
    # （不占 seq、不落 SD）、不演出（不下发 start_organizing）、不安抚——与空素材
    # 同款仅释放。R1-N4 口径裁决：安抚句语义是「有稿丢了」，纯幻听 = 孩子本无内容，
    # 安抚反而误导（留注记，归 acceptance-author 后续通道复裁）。
    reject = _archive_material_reject_reason(material)
    if reject:
        log.info("story_finish corr_id=%s archived=false reason=%s material=%r",
                 session_id, reject, material)
        # 261022 真机轮修订：拒绝路径与空素材同款，必须出语境（见 empty 分支注记）。
        await _release_record_context(session_id, legs)
        return None
    for device_ws, engine_ws in list(legs):
        await _issue_finish_downlink(session_id, engine_ws, device_ws)
    # 261020 D4-1: 整理回合移出事件循环（同步 urllib LLM 回合 ~2-4s 曾整冻 front，
    # 把收尾沿先行的 start_organizing 压到与 story_text 同拍——过渡页不可见本体）。
    # 261024（一次性回合统一携 user）：设备身份取自会话腿 device-id 头（原值透传，
    # 不 strip 不归一）；派生放在归档内容守卫之后、to_thread 之前（离消费点最近，
    # test_archive_guard_units 的 AST 结构锚零偏移）。缺席 = 诚实降级：条件传参
    # kwargs 为空 -> payload 缺 user 键 + 调用缝留痕（不冒用身份、不发空串）。
    device_id = _legs_device_id(legs)
    organize_kwargs = {"device_id": device_id} if device_id else {}
    if not device_id:
        log.info("story_finish corr_id=%s oneshot_user=absent reason=device_id_missing",
                 session_id)
    reason_sink = []
    record = await asyncio.to_thread(_organize_and_archive_offloop,
                                     material, session_id,
                                     reason_sink=reason_sink, **organize_kwargs)
    # 261022 真机轮修订：出语境移到整理回合**完成后**（原在 ② 演出先行时提前解除，
    # 整理期间迟到的幻听 STT 被引擎当普通对话派发 LLM 播报「我没听清」——KPLOG006
    # 23:59:30-36 实证）。整理期间孩子话语走闭嘴回显（会话已 cancel，不进素材）。
    await _release_record_context(session_id, legs)
    if record is None:
        # 261116 轮 C（SCRF-C2）：reason 分档处置。
        #   静默释放类（empty_body / insignificant_body / placeholder_body）：模型明确
        #   声明无内容 = 孩子本无稿，**不安抚**（与 R1-N4「纯幻听不安抚」同语义），只发
        #   页面退出帧；审计 token = organize_placeholder + body_reason 细分（与
        #   organize_failed / empty_material 分档，日志可归因）。
        #   丢稿类（llm_unavailable / empty_reply / archive_valueerror / 缺省）：逐字
        #   保留今日行为——固定安抚句 + 页面退出帧（R1-N4 / SAO-A1 四件保绿）。
        body_reason = reason_sink[-1] if reason_sink else "unknown"
        silent_release = body_reason in _ORGANIZE_SILENT_RELEASE_REASONS
        if not silent_release:
            # R1-N4 丢稿口径：当轮素材不归档 + 固定安抚句（不发明新语义）。
            await _speak_to_legs(ORGANIZING_FAIL_SOOTHING, legs)
        # 261021 真机轮 R6 缺陷修复（KPLOG005 实证）：失败分支**必须补页面退出帧**——
        # 设备已在 ② 按 start_organizing 进 ORGANIZING 非交互过渡态（substate=6，
        # KEY/BOOT 全吞 = 261019 有意的过渡态）。成功路径靠 story_text + story_list
        # 出页；失败路径原先零下行帧 -> 安抚句 TTS 播完进 Idle 后，[R2]
        # kidpal_story_session_end 只复位 RECORDING 页（ORGANIZING 命中 no-op）-> 设备
        # 困死整合页、重启是唯一出口。补 story_list 推送 = 「收尾后回 P3 列表、当轮不
        # 归档」：列表里没有这篇 = 准确反映未归档（total 不虚增），与成功路径的唯一差别
        # 是没有 story_text 正文帧。复用既有 _push_story_list 通道与错误处理形态
        # （单腿失败不连坐、不发明新帧）。静默释放类同样需要该帧（页面退出不是列表
        # 新增）——human「不推 story_list」的诉求由**不归档**兑现（total 现算不变）。
        pushed = 0
        for device_ws, _engine_ws in list(legs):
            try:
                await _push_story_list(device_ws)
                pushed += 1
            except Exception as e:  # noqa: BLE001 — 单腿失败不连坐其它腿
                log.warning("story_finish_push_err corr_id=%s err=%s",
                            session_id, type(e).__name__)
        if silent_release:
            log.info("story_finish corr_id=%s archived=false reason=organize_placeholder "
                     "body_reason=%s story_list_pushed=%d",
                     session_id, body_reason, pushed)
            return None
        log.info("story_finish corr_id=%s archived=false reason=organize_failed "
                 "body_reason=%s story_list_pushed=%d",
                 session_id, body_reason, pushed)
        return None
    # 故事专用加分（261214-pet-k1a-cloud；D-1 / ADR-023 ⑥ / EP-B3）：归档成功后、
    # 逐设备推送前调专用入口（saved_id 幂等、豁免短窗去重）。只有实际加分的正文帧
    # 携带 points_award=1；加分失败只记错省略键——故事照常入册不回滚、不伪显加分。
    awarded = False
    try:
        award_receipt = gw_points.award_story_points(POINTS_STATE_PATH, record["id"])
        awarded = award_receipt.get("awarded") is True
    except Exception as e:  # noqa: BLE001 — 加分失败不回滚已入册故事（诚实省略键）
        log.warning("story_award_err corr_id=%s story_id=%s err=%s",
                    session_id, record.get("id"), type(e).__name__)
    for device_ws, _engine_ws in list(legs):
        try:
            text_payload = gw_story.story_text(record)
            if awarded:
                text_payload["data"]["points_award"] = gw_points.STORY_AWARD_POINTS
            await _push_display_payload(device_ws, text_payload)
            await _push_story_list(device_ws, restore=True)  # 三时点② 归档成功（K5: restore:true 只填缓存不导航）
        except Exception as e:  # noqa: BLE001 — 单腿失败不连坐其它腿
            log.warning("story_finish_push_err corr_id=%s err=%s",
                        session_id, type(e).__name__)
    log.info("story_finish corr_id=%s archived=true id=%s awarded=%s",
             session_id, record["id"], awarded)
    return record


async def _story_listen_stop_boundary(session_id, device_ws) -> None:
    """T6（261116-channel-resident-core P1）: `listen stop` 会话收尾**分层**处理。

    门控在外层（type/state == listen/stop）；本函数按 `acc.routing` 分态（F-01 承重）:
      ① `chat` + 标记假 -> **零动作零注入**（普通问答；防每轮问答打一帧无用
         active=false）；
      ② `accumulate` + accum 非空 -> 已被 `_story_finish_session` 归档路径消费，
         收尾三件不得再动（路由此时已回 chat + 标记已清，实际落到 ①/③）；
      ③ `accumulate`（未消费，防御性）-> 不 cancel、不留残语境（交既有卡壳/自动
         收尾 sweep）；
      ④ `pending_stop`（accum 空挂起 / 重复 stop）-> **禁止 cancel、禁止释放**
         （protected state，交 T7 的 10s sweep 释放）；
      ⑤ `chat` + 标记真（discard 等旁路已 pop 会话、语境仍活）-> 只释放。

    审计一行含冻结 token `session_end_boundary`（记 routing 分支 + 是否触发释放）。
    """
    if not session_id:
        return
    if not _record_ctx_seen_get(device_ws, session_id):
        return
    acc = _get_story_acc()
    routing = acc.routing(session_id)
    if routing == "pending_stop":
        log.info("session_end_boundary corr_id=%s src=listen_stop routing=pending_stop "
                 "action=protected", session_id)
        return
    if routing == "accumulate":
        log.info("session_end_boundary corr_id=%s src=listen_stop routing=accumulate "
                 "action=noop", session_id)
        return
    legs = _session_legs(session_id) or list(_alert_legs)
    await _release_record_context(session_id, legs)
    log.info("session_end_boundary corr_id=%s src=listen_stop routing=chat "
             "action=release_only", session_id)


async def pump_client_to_upstream(websocket, upstream, session_id=None) -> list:
    """Device->engine leg: reads starlette-style dict messages via await websocket.receive()
    ({"type": "websocket.receive", "text"/"bytes": ...}), forwards every frame to
    upstream.send() UNCHANGED (决策23: 代理语义, front 只消费回执、不重发), consumes device
    JSON-RPC render receipts via on_device_receipt, and returns the list of receipt ids
    consumed as delivery acks. Client disconnect (WebSocketDisconnect / RuntimeError) ends.

    ⚠ 语义钉行（260829-schedule-reminder 收口，review-packet Findings「acked_ids 含受理帧」）：
    本列表由 gateway.mcp_relay.relay_ack 的**宽容**判据产生（result 非空即算 acked，该函数语义
    是 display/通用回执的冻结面、本包一字未动），因此 `kidpal/alert` 工具回调的**同步受理帧**
    （设备回 "ack": false，只代表「已收到/已入队」）也会被计进 acked_ids —— **acked_ids 不等于
    送达确认**。提醒档位的送达确认只有一条路：reminders.alert_receipt_id（严格判据 result.ack
    is True，设备面唯一来源是渲染完成后的 McpServer::EmitRenderReceipt）→ _queue_alert_receipt
    → run_alert_poll_once 里 consume_receipts 出队。日后若要消费「已送达」语义，MUST 走
    drain_alert_receipts()/alert_dispatcher()，不得改读本列表（当前本列表无消费方）。
    """
    acked_ids = []
    try:
        while True:
            msg = await websocket.receive()
            if msg.get("type") == "websocket.disconnect":
                break
            if msg.get("type") != "websocket.receive":
                continue
            if isinstance(msg.get("bytes"), bytes):
                await upstream.send(msg["bytes"])
            else:
                text = msg.get("text", "")
                try:
                    up_obj = json.loads(text)
                except (TypeError, ValueError):
                    up_obj = None
                # 契约 §四：KidPal 私有控制帧（kidpal_session_ctx / kidpal_story_delete）
                # 由网关整条消费并拦截、不下透引擎（无论取值）；ctx 进入记录语境沿同拍
                # 向引擎腿注入 Package B 等价信号（261019, upstream additive 形参）。
                # 261116 D2/B9: 会话关闭门 disarm——新会话开始（listen start 或
                # ctx(story)）即恢复引擎→设备转发（门只关上一轮迟到帧）。
                if isinstance(up_obj, dict) and (
                        (up_obj.get("type") == "listen"
                         and up_obj.get("state") == "start")
                        or (up_obj.get("type") == "kidpal_session_ctx"
                            and up_obj.get("source_page") == "story")):
                    _closed_gate_disarm(websocket)
                if await _consume_kidpal_control(session_id, up_obj, websocket,
                                                 upstream=upstream):
                    continue
                await upstream.send(text)
                # 云侧停录归档接线 (包 9b HWV-A10/A12)：旁路消费设备 listen/stop 上行帧
                # （转发不变，决策23）——命中累积态则走忠实整理收尾单源（KEY 收尾式；
                # S-F2.2-AC4 v1.65：整理输出成篇，不再原始转写直归档）。front 自推
                # 不经 relay（Q7 天然豁免）；演出先行序与另两式同构
                # （downlink -> story_text -> story_list）。单帧单发、不拆帧。
                if _story_stop_on_listen_stop(session_id, up_obj):
                    await _story_finish_session(session_id, _get_story_acc(),
                                                [(websocket, upstream)])
                # 261116-channel-resident-core P1（T6）: 会话收尾分层（契约 §四 listen /
                # F-01）——消费点之后按 routing 分态；pending_stop 当刻绝不 cancel/释放。
                # 门控先于任何动作（只投 kidpal_story_fetch 等帧的既有件不得被无谓触达）。
                if (isinstance(up_obj, dict) and up_obj.get("type") == "listen"
                        and up_obj.get("state") == "stop"):
                    await _story_listen_stop_boundary(session_id, websocket)
                acked, rid = on_device_receipt(text)
                if acked:
                    acked_ids.append(rid)
                # additive (包 260829-schedule-reminder): 提醒档位只认**渲染回执**
                # (result.ack === true)，设备对 kidpal/alert 的同步 accepted 受理帧不算
                # 送达确认 —— 渲染即确认、即出队（契约 §三 / RMD-A6）。队列有界。
                alert_receipt = gw_reminders.alert_receipt_id(text)
                if alert_receipt is not None:
                    _queue_alert_receipt(alert_receipt)
    except (WebSocketDisconnect, RuntimeError):  # device leg closed — normal teardown.
        pass
    return acked_ids


def on_device_receipt(message) -> tuple[bool, object]:
    """Delegate the device JSON-RPC receipt to gateway.mcp_relay.relay_ack (决策23: 渲染即
    确认、即出队语义由设备侧承载 — front 不得自造分叉实现).  The device's receipt rides the
    wire frame {"type":"mcp","payload":<JSON-RPC>} (firmware mcp_server.cc:473 + 回执形态
    pinned in the acceptance) — the front unwraps payload before relay_ack (relay_ack 本体
    语义不动). Accepts a dict or a JSON string. Returns (acked: bool, id)."""
    if isinstance(message, str):
        try:
            message = json.loads(message)
        except (TypeError, ValueError):
            pass  # non-JSON — relay_ack rejects the non-dict below
    if (isinstance(message, dict) and message.get("type") == "mcp"
            and isinstance(message.get("payload"), dict)):
        message = message["payload"]  # unwrap the device wire frame before relay_ack
    return gw_mcp.relay_ack(message)


# --- 提醒投递面接线 (TaskPackage 260829-schedule-reminder / RMD-A4 A6 A7) ----------
# 网关 push helper：每分钟读 alerts/pending.json -> 机械校验 + 到点判定 -> 经 mcp
# kidpal/alert 推给当前在线设备腿；60 秒未收渲染回执重推、单档上限 3 次、不做重连即重推、
# 超出重试窗口静默作废不补发（状态机在 gateway/reminders.AlertDispatcher，本文件只接线）。
# 设备渲染回执经 consume_receipts 接回出队方 —— 这条线补的就是 g-relay-fix 留下的
# 「acked_ids 目前无人消费、未接出队方」缺口。语音按裁定二向引擎腿注入 kidpal_speak，
# front 不自建合成、不做 mp3→opus 编码、不注入二进制音频帧（设备腿 send_bytes 恒空）。
# 有界性（ECS available 941MB / Swap used 535MB 同机还有引擎与模型）：交接路径 env 可配、
# 回执缓冲与投递记账都被 MAX_* 卡住、无在线设备时不排队攒历史。

ALERT_LEG_CAP = 8                       # 同时登记的（设备腿, 引擎腿）对数上界
_alert_dispatcher = None
_alert_receipts = collections.deque(maxlen=gw_reminders.MAX_TRACKED)
_alert_legs: list = []
_alert_loop_task = None
# 故事卡壳 sweep 独立任务句柄（261022-p3-record-front-polish-fix）：与 _alert_loop_task
# 同位起停、同生命周期语义（进程内一份；连接全断后不停转——不做额外 stop 语义）。
_story_sweep_task = None
_alert_delivery_tasks: set = set()


# --- 课表三触发 producer 接线 (M3-K1 / 决策 26) -----------------------------------
# 契约 §1.3⑥ home 可选 data.upcoming 承载：建连 / 每日零点 / 录入即时三时点把「接下来」
# 推向设备。触发① 直接（ws 建连后即推）；触发② 每日零点 + 触发③ 录入即时 marker 走
# reminder 轮询循环 piggyback（复用 alerts 交接目录模式）。决策面（daily_push_due /
# refresh_requested / consume_refresh_marker / connect_push_payload 单源）在
# gateway.schedule_push；本处只做脏活接线。副通道（家长直改 schedule.md 不落 marker）
# 无即时推、靠①+②兜底（S-F1.5 AC2）。
# 时区固定 UTC+8（house 先例：B1 frontmatter timezone 唯一在役 Asia/Shanghai；
# host 无 tzdata，禁用 zoneinfo 直算偏移）。
_T8 = timezone(timedelta(hours=8))
SCHEDULE_MD = os.environ.get("KIDPAL_SCHEDULE_MD", "/opt/kidpal/schedule.md")
ALERTS_DIR = os.environ.get("KIDPAL_ALERTS_DIR", "/opt/kidpal/alerts")
# 学校课程表首节时刻（合并「上学」项的显式入参 school_start，决策 26）——repo 侧载体
# = openclaw-schedule.config.yaml，env 可配（同三档提醒 KIDPAL_* 口径，禁止硬编绝对路径）。
_DEPLOY_DIR = Path(__file__).resolve().parents[2] / "deploy"
SCHEDULE_CFG = os.environ.get(
    "KIDPAL_SCHEDULE_CONFIG", str(_DEPLOY_DIR / "openclaw-schedule.config.yaml"))
_daily_push_local_date: "str | None" = None   # 触发②记账：已推本地日（每 local 日恰一次）


def _write_schedule_parse_alert(err_type: str, detail: str) -> None:
    """把 schedule.md 解析失败落 alerts/schedule-parse-error.json（QSW-A3 / TECH-261012 建议④）。

    与 deploy-drift.json 同族机器可读告警件（checked_at / error / detail 三字段；checked_at
    口径对齐 verify-deploy.sh 的 UTC ISO8601）。front 每分钟轮询命中解析失败即覆写一次 ->
    checked_at 持续刷新；解析恢复后不再写 -> checked_at 冻结（kidpal-schedule-health skill
    据此判「已恢复」，front 无需在成功路径删件）。**自身全吞写失败**（至多 debug 日志）——
    _load_schedule_model 契约是「返回 None、不炸轮询循环」，写告警件失败不得反向上抛。
    不加 ack 字段：本件每轮被覆写，ack 归 health skill 自有状态件（plan §4.2）。"""
    try:
        os.makedirs(ALERTS_DIR, exist_ok=True)
        target = os.path.join(ALERTS_DIR, "schedule-parse-error.json")
        tmp = f"{target}.tmp"
        payload = {
            "checked_at": datetime.now(tz=timezone.utc).isoformat(timespec="seconds"),
            "error": err_type,
            "detail": detail,
        }
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False)
        os.replace(tmp, target)
    except Exception:  # noqa: BLE001 — 写告警件失败静默吞，不炸轮询循环
        log.debug("schedule_parse_alert_write_err", exc_info=True)


def _load_schedule_model() -> "dict | None":
    """读 schedule.md -> B1 模型；读/解析失败返回 None（产出可归因，不炸轮询循环）。"""
    try:
        text = Path(SCHEDULE_MD).read_text(encoding="utf-8")
    except OSError:
        return None
    try:
        return gw_schedule.parse_schedule_md(text)
    except ValueError as e:  # noqa: BLE001 — 脏 B1 大声拒绝传日志，轮询照走
        detail = str(e)[:120]
        log.warning("schedule_md_err err=%s detail=%s", type(e).__name__, detail)
        _write_schedule_parse_alert(type(e).__name__, detail)
        return None


def _local_now_hhmm() -> str:
    return datetime.now(tz=_T8).strftime("%H:%M")


def _today_tomorrow_iso() -> tuple[str, str]:
    today = datetime.now(tz=_T8).date()
    return today.isoformat(), (today + timedelta(days=1)).isoformat()


def _schedule_school_start() -> "str | None":
    """读 openclaw-schedule.config.yaml 的 school_start（决策 26 合并「上学」项首节时刻）。

    读/解析失败 -> None（可归因、不炸中继，与 _load_schedule_model 同口径）。"""
    try:
        text = Path(SCHEDULE_CFG).read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^school_start:\s*[\"']?([0-2]\d:[0-5]\d)", text, re.MULTILINE)
    return m.group(1) if m else None


# --- 课表机械注入：单源派生 + 会话建立时内部通道注入（261022-m5-n2a K5-E1/E2/E3）------
# 背景（TECH-261018 第 3 层修复面）：课表回合「该读未读、凭印象编造」是模型服从度
# 长尾——纯 prompt 纪律把「是否读文件」留给模型裁量，是不可靠层。本包把课表摘要机械
# 注入每轮动态 context：front 用 gateway/schedule.py 唯一解析器派生 -> 会话建立时经
# 内部通道送入引擎腿 -> 引擎填充 kidpal-agent-prompt.txt 的 {{schedule_summary}} 占位。
# 契约 §1.5 单源红线：本侧只调 schedule.py 符号，不复制 MD 解析逻辑；引擎零解析。
# 帧 token 与 kidpal_speak / kidpal_record_context 同型先例命名。
SCHEDULE_SUMMARY_FRAME_TYPE = "kidpal_schedule_summary"
# 有界定稿（本包冻结值）：窗口 = 今日 + 后续 2 日；输出 ≤2KB（UTF-8 encoded 长度）。
SCHEDULE_SUMMARY_WINDOW_DAYS = 3
SCHEDULE_SUMMARY_MAX_BYTES = 2048
# 摘要日期头用星期名（B1 解析器产出的 weekday 是 1..7，周一=1）。
_WEEKDAY_CN = ("", "周一", "周二", "周三", "周四", "周五", "周六", "周日")
# 窗口偏移 -> 相对日标签（孩子问「今天 / 明天 / 后天」的事实锚；摘要内已含绝对日期，
# 相对标签使零工具调用回答不依赖模型自行算星期/推算日期）。
_DAY_LABELS = ("今天", "明天", "后天")


def _fit_summary_to_budget(day_blocks, max_bytes: int) -> str:
    """把逐日课表摘要块收进字节预算（K5-E2 有界；整日粒度截断）。

    超限时余下日期整块不进块（按窗口边界天然截断，绝不掐半条事实）；仅当首日块
    自身就超预算时才按整行裁到预算内并追加省略标记（仍不切半行/半字符）。"""
    kept: list = []
    used = 0
    for block in day_blocks:
        size = len(block.encode("utf-8")) + (1 if kept else 0)  # 换行符也计预算
        if used + size <= max_bytes:
            kept.append(block)
            used += size
            continue
        if not kept:
            kept.append(_clip_block_lines(block, max_bytes))
        break
    return "\n".join(kept)


def _clip_block_lines(block: str, max_bytes: int) -> str:
    """单日块按整行裁进预算（保留行恒为原文前缀；裁断处显式省略标记，不静默丢）。"""
    all_lines = block.splitlines()
    kept: list = []
    used = 0
    for line in all_lines:
        size = len(line.encode("utf-8")) + (1 if kept else 0)
        if used + size > max_bytes:
            break
        kept.append(line)
        used += size
    if len(kept) < len(all_lines):
        kept.append("…")
    return "\n".join(kept)


def build_schedule_summary(model: dict, today_iso: str) -> str:
    """派生注入用课表摘要（K5-E1/E2/E3；模块级纯函数，单源 = gateway/schedule.py）。

    - model = gateway.schedule.parse_schedule_md 的 B1 模型（入参即单源产物；本函数
      不自行解析 MD——零区块名常量、零表格切分）；
    - 窗口 = today_iso .. today_iso+2（恰 3 个日历日，本包定稿）；
    - 逐日内容 = 该日全部事项（时刻 / 名称 / 地点逐字，取自 items_for_date）+ 源行
      备注列逐字（按同星期或同日期 + 同时刻 + 同名从模型行回查，与冻结验收预期侧同
      口径）+ 该日在校课节次名（在校课的唯一事实来源）；
    - 有界：UTF-8 字节 ≤ SCHEDULE_SUMMARY_MAX_BYTES（超限整日粒度截断）；
    - 窗口外 / 过期临时事项天然不进块（items_for_date 只取精确日期；T5 窗口外诚实：
      超窗日期仍由模型走读文件或诚实说查不到，注入块不作编造来源）；
    - 签名零意图参数（T5 注入语义①：逐轮在场，不按意图门控）。
    """
    if not isinstance(model, dict):
        return ""
    try:
        today = datetime.strptime(today_iso, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return ""
    # 备注回查表（items_for_date 输出不携备注——契约 item 形状三键；备注仍属单源模型行）
    notes_by_weekday: dict = {}
    for row in model.get("weekly") or []:
        notes_by_weekday[(row.get("weekday"), row.get("start"), row.get("name"))] = (
            row.get("note") or "")
    notes_by_date: dict = {}
    for row in model.get("onetime") or []:
        notes_by_date[(row.get("date"), row.get("start"), row.get("name"))] = (
            row.get("note") or "")
    # 在校课节次（按 weekday 归并；空白节跳过）
    periods_by_weekday: dict = {}
    for row in model.get("school") or []:
        periods = [p.strip() for p in (row.get("periods") or []) if p and p.strip()]
        if periods:
            periods_by_weekday.setdefault(row.get("weekday"), []).extend(periods)

    day_blocks: list = []
    for offset in range(SCHEDULE_SUMMARY_WINDOW_DAYS):
        day = today + timedelta(days=offset)
        day_iso = day.isoformat()
        wd = day.weekday() + 1
        lines = [f"{day_iso}（{_WEEKDAY_CN[wd]}，{_DAY_LABELS[offset]}）"]
        for item in gw_schedule.items_for_date(model, day_iso):
            note = notes_by_weekday.get((wd, item["time"], item["name"]))
            if note is None:
                note = notes_by_date.get((day_iso, item["time"], item["name"]), "")
            line = f"- {item['time']} {item['name']}"
            if item["location"]:
                line += f"（{item['location']}）"
            if note:
                line += f"；备注：{note}"
            lines.append(line)
        periods = periods_by_weekday.get(wd) or []
        if periods:
            lines.append("- 在校课程（按节次）：" + "、".join(periods))
        if len(lines) == 1:
            lines.append("- （当日无安排）")
        day_blocks.append("\n".join(lines))
    return _fit_summary_to_budget(day_blocks, SCHEDULE_SUMMARY_MAX_BYTES)


def _expand_schedule_intent(payload) -> "dict | None":
    """「帮我显示课表」意图薄载荷 -> front 截获展开为新鲜周网格（M3K3-A2 接线。

    relay 链上的参数装配（实现细节，frozen contract §3 自陈）：读 schedule.md 取 B1
    模型、week_date_iso = 本地今天、now_hhmm = 当前时刻、school_start 取配置文件首节
    时刻；模型读/解析失败 -> 不截获（None，薄载荷原样走 relay 链交 display_schema
    机械门裁决，不炸中继）。截获判据 = schedule.expand_schedule_intent_payload（恰
    薄载荷才展开、其余 None）；脏 B1 的 ValueError 沿 producer 大声拒绝（记日志，
    不静默产空网格——P2-A2）。"""
    if not isinstance(payload, dict) or payload.get("view") != "schedule":
        return None
    model = _load_schedule_model()
    if model is None:
        return None
    week_date_iso, _tomorrow = _today_tomorrow_iso()
    try:
        return gw_schedule.expand_schedule_intent_payload(
            payload, model, week_date_iso, _local_now_hhmm(), _schedule_school_start())
    except ValueError as e:  # noqa: BLE001 — 脏 B1 大声拒绝传日志，中继照走
        log.warning("schedule_intent_expand_err err=%s detail=%s",
                    type(e).__name__, str(e)[:120])
        return None


async def _relay_schedule_payload(payload: dict, websocket) -> None:
    """把 home upcoming payload 以设备 wire 单帧下发（复用既有 display 中继链，
    home 形状必过 display_schema 机械门；down 即降级不裸送）。

    中继链的冻结入口 build_display_tool_calls 只对 str 块做 json.loads 再校验，
    dict 块会被判 "not JSON-object parseable" 一律降级成 text 兜底（2026-09-21
    线上实测：建连推送全部变成「这张小卡片没显示好」）——本函数必须 dumps 成 str
    再入中继。"""
    await _relay_display_blocks_to_device(
        [json.dumps(payload, ensure_ascii=False)], websocket)


async def _push_schedule_connect(websocket) -> None:
    """建连推送缝（ws_gateway 建连点调用的 async helper；把 home 推送收编 + 追加
    grid restore relay）。

    契约 §1.3② / ADR-005（server schedule_grid_restore.acceptance.py A1/A3 齿）：
      1) _load_schedule_model() None（缺失/坏 schedule.md）-> 静默 return——零帧、
         零异常（建连不被课表推送阻断，try/except 语义保持）；
      2) 推 1 = home upcoming（home_upcoming_payload 同参，与既有建连推送零偏移；
         K6 锚① home upcoming 零回归面）；
      3) 推 2 = grid_restore_enabled() 为真时追加 grid restore（grid_restore_payload
         model/today/now/school_start——单源委托 week_grid_payload，开关门控）。
      两推各自独立 try/except：单推失败记日志不连坐另一推、不外抛（建连不被推送阻断）。

    grid_restore_payload 的 now_hhmm / school_start 传 None/None——恢复性载荷 = 静态
    周网格（不含当前时刻星标与合并「上学」实时态，ADR-005「只填缓存」恢复语义），且与
    frozen A1 齿的参照 face week_grid_payload(model, today)（双 None）逐字段同算。
    """
    model = _load_schedule_model()
    if model is None:
        return
    today_iso, tomorrow_iso = _today_tomorrow_iso()
    # 推 1 = home upcoming（与既有建连推送完全同参，退化环境与现状零偏移）
    try:
        await _relay_schedule_payload(
            gw_schedule.home_upcoming_payload(model, today_iso, _local_now_hhmm(),
                                              tomorrow_iso, _schedule_school_start()),
            websocket)
    except Exception as e:  # noqa: BLE001 — 单推失败记日志、不连坐 grid 推/不阻断建连
        log.warning("schedule_connect_home_push_err err=%s", type(e).__name__)
    # 推 2 = grid restore（ECS 开关默认关门控；开闸前不发出——C1 挂账）
    if gw_schedule_push.grid_restore_enabled():
        try:
            await _relay_schedule_payload(
                gw_schedule_push.grid_restore_payload(model, today_iso),
                websocket)
        except Exception as e:  # noqa: BLE001 — grid 单推失败不连坐建连
            log.warning("schedule_connect_grid_push_err err=%s", type(e).__name__)


async def _inject_schedule_summary(upstream) -> int:
    """会话建立时课表摘要注入（K5-E2 接线；261022-m5-n2a-schedule-mechanical-injection）。

    front 读 schedule.md -> gateway/schedule.py 单源派生（build_schedule_summary）-> 经
    引擎腿送入内部帧 {"type": "kidpal_schedule_summary", "text": <摘要>}（kidpal_speak /
    kidpal_record_context 同型；引擎侧 connection.py 认领并填充动态 context 的
    {{schedule_summary}} 占位）。逐轮在场由「会话建立时注入 + 引擎会话态」承载——本处
    不按意图门控（T5 注入语义①）。

    无课表文件 / 坏 B1 -> 空摘要照发（引擎填缺席文本；课表问答走读文件或诚实说查不到，
    不炸建连——_load_schedule_model 已归因并落解析告警件）。返回成功投递帧数（0/1）供
    K6 记账；单腿失败降级留痕不外抛（调用点 try/except，_push_schedule_connect 同口径）。"""
    model = _load_schedule_model()
    today_iso, _tomorrow_iso = _today_tomorrow_iso()
    text = build_schedule_summary(model, today_iso) if model is not None else ""
    frame = {"type": SCHEDULE_SUMMARY_FRAME_TYPE, "text": text}
    return await _send_engine_leg_frames(upstream, [frame])


async def _push_schedule_refresh_to_legs(model: dict) -> int:
    """触发①③共用：把 home upcoming 推给当前在线设备腿，返回投递腿数。

    grid restore piggyback：开关开（grid_restore_enabled）时每腿在 home 之后追加
    grid restore 帧（home 先 grid 后——本函数单源承载、不新增第二套进程内日账，
    F3 纪律；grid 走 grid_restore_payload 单源 producer，now/school 双 None = 静态
    周网格恢复性载荷）。"""
    today_iso, tomorrow_iso = _today_tomorrow_iso()
    home_payload = gw_schedule.home_upcoming_payload(model, today_iso,
                                                     _local_now_hhmm(), tomorrow_iso,
                                                     _schedule_school_start())
    grid_payload = None
    if gw_schedule_push.grid_restore_enabled():
        grid_payload = gw_schedule_push.grid_restore_payload(model, today_iso)
    sent = 0
    for device_ws, _engine_ws in list(_alert_legs):
        try:
            await _relay_schedule_payload(home_payload, device_ws)
            sent += 1
        except Exception as e:  # noqa: BLE001 — 单腿失败不连坐其它腿
            log.warning("schedule_push_leg_err err=%s", type(e).__name__)
        if grid_payload is not None:
            try:
                await _relay_schedule_payload(grid_payload, device_ws)
                sent += 1
            except Exception as e:  # noqa: BLE001 — grid 单腿失败不连坐 home/其它腿
                log.warning("schedule_grid_leg_err err=%s", type(e).__name__)
    return sent


async def run_schedule_poll_once(now_utc=None) -> dict:
    """piggyback：触发② 每日零点 + 触发③ 录入即时 marker，任一到点即推一批。

    单批语义：本轮内触发器（每日跨天 / 录入 marker）任一命中，就把 home upcoming +
    (开关开时) grid restore 以**同一 model 快照**合成一批下发给在线设备腿——不因每日
    与 marker 同一轮同时到点而重复推多批（frozen K7-A7 marker 齿：重置日账 + 置 marker
    的同一轮只期望 [home, schedule] 一批）。既有日账恰一次语义承载 grid 与 home
    同批（不新增第二套进程内日账，F3 纪律——日账冻结基线恒 4 处）；marker 消费恰一次。

    返回可观测计数（K6 correlationId = 触发类别 记账）供日志归因。"""
    global _daily_push_local_date
    model = _load_schedule_model()
    if model is None:
        return {"trigger2": False, "immediate": 0, "sent": 0, "reason": "no_model"}
    now_utc_dt = datetime.now(tz=timezone.utc) if now_utc is None else now_utc
    corr = gw_provider.corr_id()
    sent = 0
    tz_name = model.get("timezone") or ""
    trigger = "none"
    local_date = None
    # 触发② 每日零点：本地日历日跨天 -> 只推恰一次（记账进位）
    if gw_schedule_push.daily_push_due(tz_name, _daily_push_local_date, now_utc_dt):
        local_date = now_utc_dt.astimezone(_T8).date().isoformat()
        _daily_push_local_date = local_date
        trigger = "midnight"
        log.info("schedule_push trigger=midnight corr=%s local=%s", corr, local_date)
    # 触发③ 录入即时：轮询 piggyback 消费 refresh marker（副通道无 marker -> 不触发）
    immediate = 0
    while gw_schedule_push.consume_refresh_marker(ALERTS_DIR):
        immediate += 1
        if trigger == "none":
            trigger = "immediate"
    # 任一到点：单批下发（home 先 + grid 附随后；grid 开关门控）。标记 trigger 类别记账。
    if trigger != "none":
        sent += await _push_schedule_refresh_to_legs(model)
        if trigger == "midnight":
            log.info("schedule_push sent corr=%s trigger=midnight local=%s sent=%d",
                     corr, local_date, sent)
        else:
            log.info("schedule_push sent corr=%s trigger=immediate markers=%d sent=%d",
                     corr, immediate, sent)
    return {"trigger2": True, "immediate": immediate, "sent": sent, "corr": corr}


def _entry_from_envelope(envelope, business_id) -> dict:
    """从 kidpal/alert 信封还原 §三 条目（wire 上 view 是 JSON 字符串 -> 解回对象）。

    只依赖信封本身，不在模块里另建条目缓存（少一处会漂移的状态）；view 解不动时退回
    title 的 text 视图，仍过 display_schema 白名单。"""
    args = ((envelope or {}).get("params") or {}).get("arguments") or {}
    view = args.get("view")
    if isinstance(view, str):
        try:
            view = json.loads(view)
        except (TypeError, ValueError):
            view = None
    if not isinstance(view, dict):
        view = {"view": "text", "data": {"text": str(args.get("title") or "")}}
    return {
        "id": args.get("id") or business_id,
        "fire_at": args.get("fire_at"),
        "title": args.get("title"),
        "speech": args.get("speech") or "",
        "view": view,
    }


def _deliver_alert_now(business_id, envelope) -> None:
    """AlertDispatcher 的 sink：把一档提醒真投到当前在线的两腿（设备腿 mcp 帧 + 引擎腿注入）。

    无在线设备腿 = 本轮不投递（不在 front 里排队攒历史）：dispatcher 按 60s×3 重试窗口
    继续尝试，窗口耗尽即静默作废（决策 24 断网无提醒；不追催）。

    D2/B9（261116 真机轮 A 修复轮）：speech 非空时给每腿登记「预期出一轮音」令牌——
    reminders.py 的引擎腿注入不经 `_speak_to_legs`，故本缝是提醒语音的第二登记点
    （否则会话关闭门会把提醒 TTS 当迟到回合丢弃；弹窗 mcp 帧不受门影响、必达语义不破）。"""
    legs = list(_alert_legs)
    if not legs:
        log.warning("alert_skip corr_id=%s reason=no_online_device pushed=false", business_id)
        return
    entry = _entry_from_envelope(envelope, business_id)
    speech = entry.get("speech") if isinstance(entry, dict) else None
    for device_ws, engine_ws in legs:
        try:
            if isinstance(speech, str) and speech.strip():
                _speech_token_register(device_ws)
            task = asyncio.create_task(
                gw_reminders.deliver_alert(entry, device_ws, engine_ws))
        except RuntimeError:  # 无运行中的事件循环（离线装载场合）—— 记账仍在，投递跳过
            log.warning("alert_defer corr_id=%s reason=no_running_loop", business_id)
            return
        _alert_delivery_tasks.add(task)
        task.add_done_callback(_alert_delivery_tasks.discard)


def alert_dispatcher():
    """提醒投递状态机单例（进程内一份，记账有界）。"""
    global _alert_dispatcher
    if _alert_dispatcher is None:
        _alert_dispatcher = gw_reminders.AlertDispatcher(sink=_deliver_alert_now)
    return _alert_dispatcher


def _queue_alert_receipt(rid) -> None:
    """设备渲染回执入队（deque(maxlen=MAX_TRACKED)：满则丢最旧，绝不无界增长）。"""
    _alert_receipts.append(rid)


def drain_alert_receipts() -> list:
    out = list(_alert_receipts)
    _alert_receipts.clear()
    return out


def _register_alert_legs(device_ws, engine_ws) -> None:
    while len(_alert_legs) >= ALERT_LEG_CAP:
        _alert_legs.pop(0)      # 超出上界丢最旧一条腿（同机单设备实态；有界性优先）
        log.warning("alert_leg_overflow cap=%d dropped=oldest_leg", ALERT_LEG_CAP)
    _alert_legs.append((device_ws, engine_ws))


def _unregister_alert_legs(device_ws) -> None:
    for pair in list(_alert_legs):
        if pair[0] is device_ws:
            _alert_legs.remove(pair)


# --- [SC-D] 腿集会话归口映射（TaskPackage 261021-p3-record-cancel-lifecycle F3⑤）----
# 会话 -> 归属连接双腿 [(device_ws, engine_ws)] 的连接级映射：ws_gateway 双腿在拍
# 登记（与 _register_alert_legs 同位）、断连 finally 摘除（同生命周期）。sweep 引导
# 注入（_story_guide_round）与自动收尾（_story_auto_finish）只打该会话归属连接的腿
# ——zombie 会话跨重连把引导注入/收尾帧族打进新连接 = 症状②⑤的根因；**提醒
# （_deliver_alert_now）与课表（_push_schedule_refresh_to_legs）两消费点维持全局
# _alert_legs 不动**（F3⑤ must-stay-green 行为锚）。
_session_legs_map: dict = {}


def _register_session_legs(session_id, device_ws, engine_ws) -> None:
    """登记会话 -> 归属连接腿对（ws_gateway 双腿在拍调用；与 _register_alert_legs 同位）。

    session_id 为每连接 uuid4 键（HWV-A11：SF6 弃用对象地址），故一次登记即该会话的
    唯一归属；重复登记（幂等重入）覆盖为最新腿对。"""
    if not session_id:
        return
    _session_legs_map[session_id] = [(device_ws, engine_ws)]


def _unregister_session_legs(device_ws) -> None:
    """按 device_ws **对象身份**摘除该连接的全部会话登记（_unregister_alert_legs
    同款身份判据）；摘空的会话键一并移除（查询面随之返 []）。"""
    for sid in list(_session_legs_map.keys()):
        kept = [pair for pair in _session_legs_map.get(sid, []) if pair[0] is not device_ws]
        if kept:
            _session_legs_map[sid] = kept
        else:
            _session_legs_map.pop(sid, None)


def _session_legs(session_id) -> list:
    """该会话归属连接的腿 [(device_ws, engine_ws)]；未知/已摘除 -> []。

    纯查询：返回副本、不改状态（[SC-D] 冻结语义）。"""
    return list(_session_legs_map.get(session_id, ()))


async def run_alert_poll_once(now_epoch=None) -> dict:
    """一轮投递闭环：读 pending（按分钟）-> 先接出队回执 -> 到点判定并推送。

    先消费回执再 tick：上一分钟内渲染完成的档位不再被本轮重推（重复弹窗根除）。
    返回可观测计数供探针/日志归因（K6 correlationId = 业务 id / batch）。"""
    stamp = datetime.fromtimestamp(
        time.time() if now_epoch is None else float(now_epoch)).astimezone()
    now_iso = stamp.isoformat(timespec="seconds")
    entries, rejected = gw_reminders.read_pending(gw_reminders.pending_path(), now_iso)
    dispatcher = alert_dispatcher()
    acked = gw_reminders.consume_receipts(dispatcher, drain_alert_receipts())
    pushed = dispatcher.tick(entries, now_iso)
    if rejected:
        log.warning("alert_pending_rejected corr_id=batch count=%d first=%s",
                    len(rejected), rejected[0])
    log.info("alert_poll corr_id=batch pending=%d rejected=%d pushed=%d acked=%d tracked=%d",
             len(entries), len(rejected), len(pushed), len(acked), dispatcher.tracked_count())
    return {"pending": len(entries), "rejected": len(rejected), "pushed": pushed,
            "acked": acked, "tracked": dispatcher.tracked_count()}


async def reminder_poll_loop() -> None:
    """每分钟轮询到点推送 + 课表 piggyback（触发②每日零点/③录入即时 marker）+ 积分观察缝。

    节拍对齐整分钟；单轮异常绝不杀死循环。提醒投递与课表推送同节拍，两路各自容错。
    故事卡壳 sweep 已摘出到独立短节拍（_story_sweep_loop；261022-p3-record-front-polish-fix
    ——原同节拍使 8s 阈值最坏 60s+ 迟到，且 sweep 的 LLM 在途会阻塞提醒投递）。

    积分观察缝（261104-k1-points-ledger-core / GAP-1 活性接线）：QQ 侧写入走 CLI 直写同一
    points.py state，不经 front——本节拍对已登记在线设备腿查 revision 变化并推 restore 帧
    （`run_points_observe_once`）。单腿/单轮异常不连坐提醒与课表两路。"""
    try:
        await run_alert_poll_once()          # 起轮先跑一次：避免刚连上就错过整分钟点
    except Exception as e:  # noqa: BLE001
        log.warning("alert_poll_error err=%s", type(e).__name__)
    try:
        await run_schedule_poll_once()       # 课表 piggyback：同一循环，容错不连坐
    except Exception as e:  # noqa: BLE001
        log.warning("schedule_poll_error err=%s", type(e).__name__)
    try:
        await run_points_observe_once()      # 积分观察缝：QQ 写入 -> restore 推送（GAP-1）
    except Exception as e:  # noqa: BLE001
        log.warning("points_observe_poll_error err=%s", type(e).__name__)
    while True:
        try:
            await asyncio.sleep(gw_reminders.next_poll_delay(time.time()))
            await run_alert_poll_once()
            await run_schedule_poll_once()
            await run_points_observe_once()
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001 — 提醒投递不得因单轮异常停摆
            log.warning("alert_poll_error err=%s", type(e).__name__)


async def _story_sweep_loop() -> None:
    """故事卡壳 sweep 独立短节拍轮询（261022-p3-record-front-polish-fix 真机轮追补）。

    原 sweep 挂 reminder_poll_loop 整分钟齐射：卡壳阈值 8s 却最坏 60s+ 才生效
    （KPLOG006 实测 66s 迟到），且齐射会在孩子说话中插话（引导播报 barge-in -> 引擎
    abort 竞态）。固定 _STORY_SWEEP_INTERVAL_SECONDS 间隔独立轮询；单轮异常不连坐循环。
    最小实现：固定间隔、无抖动/无自适应（minimal: 回退或调频只动该常量；若日后确需
    抖动防多进程齐射，在此循环内加 jitter，升级路径不改调用面）。"""
    while True:
        try:
            await _story_timeout_sweep()
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001 — 卡壳 sweep 不得因单轮异常停摆
            log.warning("story_timeout_sweep_err err=%s", type(e).__name__)
        # 扣分 pending 超时巡检（261128-pfd-cloud-deduct；D-08）：独立 try、互不连坐。
        try:
            await _points_confirm_sweep()
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001 — pending 巡检不得因单轮异常停摆
            log.warning("points_confirm_sweep_err err=%s", type(e).__name__)
        await asyncio.sleep(_STORY_SWEEP_INTERVAL_SECONDS)


def _ensure_alert_loop() -> None:
    """首个已鉴权设备连接建立时起轮询任务（进程内只跑一份；无设备时不空转）。
    故事卡壳 sweep 同位起独立节拍任务（261022-p3-record-front-polish-fix：生命周期与
    提醒轮询对齐，各自一份、互不连坐）。"""
    global _alert_loop_task, _story_sweep_task
    try:
        if _alert_loop_task is None or _alert_loop_task.done():
            _alert_loop_task = asyncio.create_task(reminder_poll_loop())
        if _story_sweep_task is None or _story_sweep_task.done():
            _story_sweep_task = asyncio.create_task(_story_sweep_loop())
    except RuntimeError:  # 无运行中事件循环（离线装载）
        pass


@app.websocket("/{path:path}")
async def ws_gateway(websocket: WebSocket):
    """Device leg: forced Bearer auth at HTTP upgrade; reject (403) before accept().

    A forwarded authenticated stream goes to the plain-ws engine (loopback). The live
    probes hit the auth-reject path; the engine forward is best-effort auxiliary.
    """
    # mechanical auth gate — no accept() on failure => Starlette answers 403 on the upgrade.
    provided = (websocket.headers.get("authorization") or "")
    ok, _status = gw_auth.authorize(DEVICE_TOKEN, provided)
    if not ok:
        log.warning("ws handshake rejected (auth) — no accept")
        return
    await websocket.accept()
    # 包 9b HWV-A11 (F6): 每连接一个**不可复用**会话键（uuid4）——弃用 websocket 对象地址作键
    # （CPython id, 连接关闭后地址可复用 -> StoryAccumulator 会话跨连接串味）。
    # 两条腿共享此键，贯穿 start/feed/stop/cancel 的整条故事累积链路。
    session_id = f"sess-{uuid.uuid4().hex}"
    # best-effort forward to the engine's plain ws (loopback). If the engine is not up,
    # we close the client gracefully rather than error-spam.
    try:
        # pass the device's whitelist headers to the engine: it requires device-id
        # (websocket_server.py:83) and honours authorization / protocol-version / client-id.
        # case-insensitive match, preserve original value, token erased from logs.
        _ALLOWED_HEADERS = ("authorization", "device-id", "client-id", "protocol-version")
        hdrs = {h: v for h, v in websocket.headers.items() if h.lower() in _ALLOWED_HEADERS}
        try:
            from websockets.asyncio.client import connect as ws_connect  # websockets >= 13
            headers_kwarg = "additional_headers"
        except ImportError:  # legacy websockets (< 13)
            from websockets import client as _ws_legacy_client
            ws_connect = _ws_legacy_client.connect
            headers_kwarg = "extra_headers"
        async with ws_connect(ENGINE_WS, open_timeout=10, **{headers_kwarg: hdrs}) as upstream:
            # 宠物连接期初始化（261214-pet-k1a-cloud；EP-A1 / 契约 B 段）：恢复推送前经
            # points.py bootstrap 补齐 pet（升级/新设备三项全满；幂等——pet 在位不重写）。
            # 失败不阻断建连（story / schedule 建连推送同位 try/except 先例）。
            try:
                gw_points.ensure_pet_bootstrap(POINTS_STATE_PATH)
            except Exception as e:  # noqa: BLE001 — 初始化增强，不因它拒服务
                log.warning("pet_bootstrap_err err=%s", type(e).__name__)
            # 故事三时点 ①：WS 建连恢复推送（requirements v1.63 S-F2.1 补充规则 / arch
            # §5.2 场景④ 三时点①——2026-10-12 赎回 260928-story-connect-push-defer 挂起
            # 的时点①重裁）。data.restore 标记 = 板端 restore 分流载体（只填 RAM 列表缓存、
            # 不接管前台、P3 在屏仅重绘本页），消解 260928 摘除理由（旧固件无条件渲染 P3
            # 盖聆听态）。②归档后 / ③删除后的主动推送缺省零偏移。开关
            # story_restore_enabled()（ECS 配置层默认关由部署侧显式置 0 承载，C1）。
            # 失败不阻断建连（SL-A6，schedule connect push 同位 try/except 先例）。
            if story_restore_enabled():
                try:
                    await _push_story_list(websocket, restore=True)
                except Exception as e:  # noqa: BLE001 — 建连推送增强，不因它拒服务
                    log.warning("story_connect_push_err err=%s", type(e).__name__)
            # 积分建连恢复推送（F11 修复轮 / 261104-k2-points-device-ui 真机轮）：设备
            # 重启后积分 RAM 缓存掉电即失，建连即推恰一帧权威 points_home
            # （data.restore=True 只填缓存不抢前台）+ 置观察基线（防观察缝重复推）。
            # 与 story_list 建连初推同位、同为恢复语义；state 缺席/不可读 -> 静默跳过
            # 只留 WARNING（NFR-OFF-1 失败可见、不伪造 0），失败不阻断建连
            # （story / schedule 建连推送同位 try/except 先例）。
            try:
                await _push_points_connect(websocket)
            except Exception as e:  # noqa: BLE001 — 建连推送增强，不因它拒服务
                log.warning("points_connect_dispatch_err err=%s", type(e).__name__)
            # both proxy legs now run through the takeover pumps (text-face interception):
            # engine->device strips ```display fences + relays kidpal/display tools/call;
            # device->engine forwards receipts unchanged and consumes them as delivery acks.
            pump_up = asyncio.create_task(pump_upstream_to_client(upstream, websocket, session_id))
            pump_dn = asyncio.create_task(pump_client_to_upstream(websocket, upstream, session_id))
            # 提醒投递面（包 260829-schedule-reminder）：两条腿都在的这段时间登记为投递目标并
            # 起每分钟轮询（到点经 kidpal/alert 推送 + 渲染回执接出队方）；断开即摘除、不攒历史。
            _register_alert_legs(websocket, upstream)
            # [SC-D] 会话归口：同一双腿按会话键登记（sweep 引导/收尾只打归属连接腿,
            # 261021 F3⑤）；与 _register_alert_legs 同生命周期（finally 双摘除）。
            _register_session_legs(session_id, websocket, upstream)
            _ensure_alert_loop()
            # 课表机械注入（261022-m5-n2a K5-E2）：会话建立时把 schedule.py 单源派生
            # 的课表摘要经引擎腿送入（kidpal_speak / kidpal_record_context 同型内部
            # 通道），引擎填充动态 context 的 {{schedule_summary}} 占位——「是否读课表」
            # 从模型裁量变成装配决定。失败不阻断建连（_push_schedule_connect 同位
            # try/except 先例）。
            try:
                await _inject_schedule_summary(upstream)
            except Exception as e:  # noqa: BLE001 — 注入增强，不因它拒服务
                log.warning("schedule_summary_inject_err err=%s", type(e).__name__)
            # 课表三触发 ①：WS 建连即推（home upcoming 先 + grid restore 附随后；
            # 触发②每日零点/③录入即时 marker 走轮询 piggyback）。失败不阻断建连
            # （读不见 schedule.md 等 -> 静默跳过，_push_schedule_connect 内两推各自
            # try/except）。
            try:
                await _push_schedule_connect(websocket)
            except Exception as e:  # noqa: BLE001 — 建连推送增强，不因它拒服务
                log.warning("schedule_connect_push_err err=%s", type(e).__name__)
            # 261116-channel-resident-core P1（T5）: 每连接下行心跳保活（契约 §四
            # kidpal_keepalive）。落位 = 建连恢复推送之后、双泵收尾等待之前。
            # 承重三条: ① 绝不进下面 asyncio.wait(FIRST_COMPLETED) 集合（无限任务会
            # 永久拖住收尾 —— test_record_cancel_lifecycle RCL-A3 6s 限时齿即该错误的
            # 唯一离线警报）；② 循环 sleep-first（见 _channel_heartbeat_loop）；③ 收尾
            # finally 首行 cancel + 限时回收（与 _unregister_alert_legs 同块）。
            heartbeat_task = None
            if channel_heartbeat_enabled():
                heartbeat_task = asyncio.create_task(_channel_heartbeat_loop(websocket))
            # 故事三时点 ①「建连即推」沿革（260928-story-connect-push-defer 摘除 ->
            # 261010-p3-storylist-cold-start-restore v1.63 赎回）：旧摘除理由 = 设备每会话
            # 重开 WS、建连即推无条件给设备打 story_list 帧，旧固件无条件渲染 P3 页盖掉
            # 聆听态（story_page 零 CJK -> 半截页）。赎回 = data.restore 标记（板端 restore
            # 分流：只填 RAM 列表缓存不接管前台、P3 在屏仅重绘本页）消解该复现路径——见上方
            # ws_connect 块内的建连恢复推送调用（story_restore_enabled 门控）。ctx(story)
            # 同拍条件推送（_consume_kidpal_control 内）保留 = M4K3-A7 冻结齿硬约束。
            # ②（停录归档后）/③（删除执行后）调用点缺省 restore=False 零偏移。
            try:
                # [SC-C] teardown 收尾不悬挂（261021-p3-record-cancel-lifecycle F1）：
                # 原 `await asyncio.gather(pump_up, pump_dn)` 等**双泵**——记录语境下引擎腿
                # 被抑制、无流量，pump_up 阻塞在引擎腿读帧上永不返回；设备丢弃关通道后
                # pump_dn 已结束也不收尾 -> finally 的 cancel / 腿摘除永不执行（zombie
                # 会话 + zombie 腿跨重连泄漏，未停录断开的累积缓冲不释放 = HWV-A11 意图
                # 失效）。改为任一泵先结束即收尾：另一泵取消后限时回收（先完成者即收尾沿）。
                _done, _pending = await asyncio.wait(
                    {pump_up, pump_dn}, return_when=asyncio.FIRST_COMPLETED)
                for _task in _pending:
                    _task.cancel()
                if _pending:
                    await asyncio.gather(*_pending, return_exceptions=True)
                for _task in _done:
                    if _task.cancelled():
                        continue
                    _exc = _task.exception()
                    if _exc is not None:
                        log.warning("ws_pump_ended corr_id=%s err=%s",
                                    session_id, type(_exc).__name__)
                # 收尾归因（正常收尾沿事件；与上方 ws_pump_ended 分工 = 异常逃逸）：
                # FIRST_COMPLETED 保证 _done 非空；按先收场的腿判定，双泵同拍齐 = both。
                _first_leg = ("both"
                              if pump_up in _done and pump_dn in _done
                              else "engine" if pump_up in _done
                              else "device")
                log.info("ws_session_teardown corr_id=%s first_leg=%s",
                         session_id, _first_leg)
            finally:
                # 261116-channel-resident-core P1（T5）: 心跳 task 回收先于其它收尾动作
                # （首行 cancel + 限时 gather；心跳卡在 send_text 亦不拖住断开收尾）。
                if heartbeat_task is not None:
                    heartbeat_task.cancel()
                    await asyncio.gather(heartbeat_task, return_exceptions=True)
                _unregister_alert_legs(websocket)
                # [SC-D] 会话腿映射摘除（与 _unregister_alert_legs 同生命周期；按
                # device_ws 身份摘除本连接全部会话登记）。
                _unregister_session_legs(websocket)
                # 包 9b HWV-A11 (F6): 断开钩子释放该连接的累积会话（StoryAccumulator.cancel
                # pop 会话态）——常驻网关下「未停录即断开」的会话不得泄漏累积缓冲。cancel 对
                # 不存在 / 已停录会话幂等返回 False，无副作用。
                try:
                    _get_story_acc().cancel(session_id, reason="ws_disconnect")
                except Exception as e:  # noqa: BLE001 — 清理钩子绝不影响断开收尾
                    log.warning("story_session_teardown corr_id=%s err=%s",
                                session_id, type(e).__name__)
                # 261116-channel-resident-core P1（T6）: 「记录语境曾置位」标记的连接级
                # 兜底清（会话键不可复用 = 本连接唯一；WeakKeyDictionary 也会随对象回收
                # 自动摘除，此行只为显式收尾与内存有界）。
                _record_ctx_clear(session_id)
    except Exception as e:  # noqa: BLE001
        log.info("ws forward not available (engine down?): %s", type(e).__name__)
        await websocket.close(code=1011)