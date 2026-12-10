"""Frozen acceptance tests — TaskPackage 261206-front-teardown-first-leg（server 面）。

承载 story = TECH-261011-front-half-open-proxy（SHOULD，debt 晋升）：front 代理收尾反向
（engine-leg-first + 设备空闲）冻结验收补齐 + 收尾归因日志 `ws_session_teardown`。
S-F2.2 断连取消兜底语义（RCL-A3 / SCRF-B5 已冻）零偏移，本包属实现细化，需求/契约文本
零改动（NO_CONTRACT_CHANGE；日志为进程 journal 非 wire 帧）。

上游冻结 = reviewed plan
delivery/taskpackages/261206-front-teardown-first-leg/plan.md（/triage-change 2026-12-06：
②单包 Lite / riskTier medium，human 触点①同日确认；范围 A = human 裁决、选项 B 显式排除）。
范围 A 口径：补 engine-leg-first 方向冻结验收 + 收尾归因日志 + 闭账；**不做**显式
`websocket.close`/1011（选项 B 排除，正常路径设备腿关闭维持 handler 返回后 ASGI 隐式关闭）。

Scope of record（taskpackage acceptance FTL-A1..A4）:
  FTL-A1 engine-leg-first 几何（引擎腿零帧即尽 + 设备腿空闲 receive 永久阻塞）→
         ws_gateway 6s 限时内完整收尾：handler 返回、cancel spy 记 (sid, "ws_disconnect")、
         sid not in acc.active_sessions()、_alert_legs 不含本连接腿、_session_legs(sid) == []、
         idle socket receive_cancelled=True。**不断言 closed_with**（正常路径无显式 close，
         ASGI 隐式关闭归 live 面申报）。must-stay-green 回归齿（261021 F1 行为已在世，
         设计态绿；设计态红 = 事实与 triage 复核不符，planner 停并回报）。
  FTL-A2 engine 方向收尾归因日志：A1 同驱动 + logging.Handler 挂 logger `kidpal-front`
         → 恰一行含冻结 token `ws_session_teardown` + `corr_id=<sid>` + `first_leg=engine`。
         设计态红（token 不在世）。
  FTL-A3 device-leg-first（设备腿 receive 即断 + 引擎腿永静默，SCRF-B5 同形）→ 限时收尾 +
         恰一行 `first_leg=device` + corr_id。腿摘除 / cancel 断言不重复钉（RCL-A3 / SCRF-B5
         已冻）。设计态红（日志半）。
  FTL-A4 冻结 token `ws_session_teardown` 在 front_app.py 源文本恰 1 处（单发射点守卫，
         story_record_ctx_enter 先例同型；注释不得复述该字面）。设计态红（count 0）。

===========================================================================
防假绿三条（plan §4）:
  ① 行为断言为主（FTL-A1 承载行为重量）、日志为观测锚（FTL-A2/A3）、结构守卫（FTL-A4）——
     三层不互替。
  ② 全部经真实 ws_gateway + 真双泵驱动，fake 只替代两端 socket（EQ-1 / EQ-5 口径）。
  ③ 限时 = wait_for 预算上限（6s，既有冻结件 RCL-A3 / SCRF-B5 同款），无 sleep、无墙钟
     fixture 依赖。

验收断言 ↔ 契约 / 决策条目 的强度申报（acceptance-evidence「契约条目 ↔ 验收断言」节）:

| 契约 / 决策条目 | 承载断言 | 性质档 |
|---|---|---|
| TECH-261011 engine-leg-first 收尾不悬挂（D1 = decisionCoverage landsIn acceptance:FTL-A1） | test_ftl_a1_*（真跑 ws_gateway + 真双泵 + 真 StoryAccumulator 取消/弹会话 + 真腿摘除） | 行为级 |
| 收尾归因日志 ws_session_teardown first_leg in engine/device/both 单发射点（D2 = acceptance:FTL-A2） | test_ftl_a2_* / test_ftl_a3_*（进程内 logging.Handler 捕获真实 emit）+ test_ftl_a4_*（源文本单点计数） | 行为级（A2/A3 真跑）；源锚代理（A4 结构守卫，辅助信号） |
| S-F2.2-AC4 断连取消兜底（RCL-A3 / SCRF-B5 已冻）零偏移 | test_ftl_a1_*（cancel(ws_disconnect) 落点/弹会话/腿摘除复验） | 行为级 |

弱于契约处（显式缺口，不得当已兑现）:
  GAP-1 设备腿的**真关闭**（normal 路径无显式 close，依赖 handler 返回后 ASGI 层隐式关闭）
         = live 面（RCL GAP-2 / SCRF EQ-2 同款申报）；本件不断言 idle socket.closed_with
        （fake 不建模 ASGI 隐式关闭，恒 None），也不造显式 close 假齿（选项 B 排除面）。
  GAP-2 收尾日志的**落盘面**（ECS journal 保留 / kplog 轮转）不钉——只钉进程 logger
        `kidpal-front` 的一行冻结 token（RCL GAP-3 同口径）。
  GAP-3 ws_gateway 自身被外部取消（进程关停）时 CancelledError 从 wait 抛出、走 finally 但
        本归因行不落——plan §3 已申报的已知边界，本件不扩。
  GAP-4 live journal 可见 `ws_session_teardown`（FTL-X5）= 部署后主线程顺带观察（非 blocking）。

行为等价假设（显式；不写即默认不成立）:
  EQ-1 「ws_gateway 真双泵路径 = 现场帧消费/收尾路径」（RCL EQ-1 同款，已复证）。
  EQ-5 「fake websockets 连接 ≈ 真连接上下文」：ws_gateway 内
        `from websockets.asyncio.client import connect` 的 import 形态在世为前提；
        若 front 改用其它 ws 客户端库或改 import 形态 = 锚漂移，本齿 infra 红报出交
        acceptance-author 重钉，不由 builder/fixer 改齿。
  EQ-6 「cancel 的 reason 观察 = spy 包装」：对真实 StoryAccumulator 实例的 cancel 方法
        做记录-委派包装（真实取消语义真跑，非 mock acc）——reason 断言不替代行为断言
        （会话 pop / 腿摘除另行独立断言）。
  EQ-7 「uuid 注入 = 会话键生成」：以 front.uuid 模块属性注入固定 hex 承载可预测会话键
        ——uuid4 每连接一次的既有形态在世为前提（漂移 = infra 红报出重钉）。
  EQ-8 「idle socket.receive() 被取消 = front 弃收设备腿」：engine-leg-first 下对侧设备腿
        空闲 receive 被 asyncio.wait FIRST_COMPLETED 后 cancel；receive_cancelled 标记即
        「front 弃收设备腿」的机判 proxy。真 ASGI 连接关闭归 live（GAP-1）。

fixture 自含性（显式声明）: 每组用独立 tempfile STORIES_DIR（_front_with_stories 隔离）+
  fake ws 双桩（自含，零网络）+ 注入时钟 datetime（零墙钟依赖）+ uuid 注入（EQ-7）；唯一
  环境前提 = ws_gateway 内 websockets import 形态（EQ-5）。无 sleep、无墙钟 fixture 依赖、
  无外部资产。行为 seam 驱动方/消费方闭环：收尾（engine 腿零帧即尽 / device 腿 receive 即断
  → ws_gateway FIRST_COMPLETED → finally 链）——无缺驱动方盲区；日志消费方 = 进程内
  logging.Handler（本件自捕获）。

新态 chrome 三件自查 / device-outcome: 本批 uiux block 不在场（input-brief ①c = none），
  无 UI 设计面；FTL 实现落点全部 = server/gateway/front/front_app.py（host 可跑），
  host-uncompilable-path 不适用（无固件落点，无 device-outcome marker）。

Coverage map (acceptanceRef -> test):
  FTL-A1 -> test_ftl_a1_engine_leg_first_teardown_completes_and_releases
  FTL-A2 -> test_ftl_a2_engine_leg_first_emits_teardown_log
  FTL-A3 -> test_ftl_a3_device_leg_first_emits_teardown_log
  FTL-A4 -> test_ftl_a4_teardown_token_single_emit_point

Run protocol（offline；-m "not live" 可跑；文件名两点须 importlib 模式）:
  python -m pytest -q --import-mode=importlib -m "not live" \\
      server/acceptance/test_front_teardown_first_leg.acceptance.py

REVISION LOG
  2026-12-08 初版冻结（acceptance-author；FTL-A1..A4；plan §4 种子细化 + §5 红基线策略消费。
             fixture 自含、双桩照 RCL-A3 / SCRF-B5 既有形态重建，零改任何既有冻结件。
             A1 must-stay-green（261021 F1 行为已在世）；A2/A3/A4 设计态红 = token 不在世。
             强度申报 / GAP / EQ 见上。）
"""

from __future__ import annotations

import asyncio
import contextlib
import importlib.util
import logging
import json
import sys
import tempfile
import types
import unittest
from datetime import datetime, timezone as dt_timezone
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
GATEWAY_DIR = SERVER / "gateway"
FRONT_APP = GATEWAY_DIR / "front" / "front_app.py"

# 冻结 reason 值（既有 ws_gateway finally 值；RCL / SCRF 两冻结件同字面）。
WS_DISCONNECT_REASON = "ws_disconnect"
# 本包冻结 token：收尾归因日志（journal 观测锚；单发射点 = FTL-A4）。
TEARDOWN_TOKEN = "ws_session_teardown"
TEARDOWN_LOGGER = "kidpal-front"

_TEST_TOKEN = "tok-ftl-acceptance-0123456789ab"
_UUID_HEX = "f7f7f7f7f7f7f7f7f7f7f7f7f7f7f7f7"


def _t0():
    return datetime(2026, 12, 8, 12, 0, 0, tzinfo=dt_timezone.utc)


# --------------------------------------------------------------------------- #
# Module loading（missing/unimportable = RED for missing behaviour）           #
# --------------------------------------------------------------------------- #

_front_module_cache = None


def _ensure_fastapi_stub() -> None:
    """front_app.py 离线装载的 fastapi stub（RCL / SCRF / 261019 冻结件同款先例）。"""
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
    """Import server/gateway/front/front_app.py by path, offline. (mod|None, err)."""
    global _front_module_cache
    if _front_module_cache is not None:
        return _front_module_cache
    if not FRONT_APP.is_file():
        return None, "server/gateway/front/front_app.py missing — 网关接线面不在世。"
    _ensure_fastapi_stub()
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    try:
        spec = importlib.util.spec_from_file_location("kidpal_front_app_ftl", FRONT_APP)
        if spec is None or spec.loader is None:
            return None, "front_app.py not loadable"
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _front_module_cache = (mod, None)
        return mod, None
    except Exception as e:  # noqa: BLE001 — import error here is a RED, not a crash
        return None, (f"front_app.py failed to import: {e!r}. 冻结口径：该模块必须离线"
                      "可装载（import 期零网络 I/O；fastapi 缺席走本地 stub）。")


def _front():
    mod, err = _load_front_app()
    if mod is None:
        raise AssertionError("FTL RED: " + err)
    return mod


@contextlib.contextmanager
def _front_with_stories(stories_dir):
    """把 front 的 STORIES_DIR 指向 tempdir（隔离真实 /opt/kidpal/stories 路径）。"""
    front = _front()
    old_dir, old_acc = front.STORIES_DIR, front._story_acc
    front.STORIES_DIR = str(stories_dir)
    front._story_acc = None
    try:
        yield front
    finally:
        front.STORIES_DIR = old_dir
        front._story_acc = old_acc


# --------------------------------------------------------------------------- #
# I/O doubles（RCL / SCRF 既有形态重建：只替代 WebSocket 两端）                     #
# --------------------------------------------------------------------------- #


class _FakeUpstream:
    """Engine ws leg double（engine-leg-first）：async-iterable of preloaded frames，
    记录 .send()。frames=[] → 迭代即尽（StopAsyncIteration）→ pump_up 正常收场。"""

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


class _SilentUpstream:
    """永静默引擎腿（device-leg-first，FTL-A3 / SCRF-B5 同形）：pump_up 阻塞在读帧上，
    永不返回。"""

    def __init__(self):
        self.sent = []

    def __aiter__(self):
        return self

    async def __anext__(self):
        await asyncio.Event().wait()  # never set: engine leg silent forever

    async def send(self, message):
        self.sent.append(message)


class _IdleDeviceSocket:
    """ws_gateway 面设备腿（engine-leg-first，FTL-A1/A2）：accept/close/headers +
    receive() 永久阻塞（设备空闲形态）。被取消时记录 receive_cancelled=True——front
    弃收设备腿的机判 proxy（EQ-8）。不建模 ASGI 隐式关闭（closed_with 恒 None）。"""

    def __init__(self, auth_header=""):
        self.headers = {"authorization": auth_header}
        self.sent_text = []
        self.sent_bytes = []
        self.accepted = False
        self.closed_with = None
        self.receive_cancelled = False

    async def accept(self):
        self.accepted = True

    async def close(self, code=1000):
        self.closed_with = code

    async def receive(self):
        try:
            await asyncio.Event().wait()  # device leg idle: blocks forever
        except asyncio.CancelledError:
            self.receive_cancelled = True
            raise

    async def send_text(self, text):
        self.sent_text.append(text)

    async def send_bytes(self, data):
        self.sent_bytes.append(bytes(data))


class _GatewayDeviceSocket:
    """ws_gateway 面设备腿（device-leg-first，FTL-A3 / RCL-A3 / SCRF-B5 同形）：
    receive() 立即断连（设备腿先断）。"""

    def __init__(self, auth_header=""):
        self.headers = {"authorization": auth_header}
        self.sent_text = []
        self.sent_bytes = []
        self.accepted = False
        self.closed_with = None

    async def accept(self):
        self.accepted = True

    async def close(self, code=1000):
        self.closed_with = code

    async def receive(self):
        raise RuntimeError("device leg disconnected before any frame")

    async def send_text(self, text):
        self.sent_text.append(text)

    async def send_bytes(self, data):
        self.sent_bytes.append(bytes(data))


# --------------------------------------------------------------------------- #
# Spies / stubs / env（EQ-5 / EQ-6 / EQ-7 / _gateway_env 同形）                  #
# --------------------------------------------------------------------------- #


def _spy_cancel(acc):
    """对真实 StoryAccumulator 实例的 cancel 做记录-委派包装（EQ-6：真实取消语义真跑，
    reason 可观察）。返回记录列表 [(session_id, reason)]。"""
    calls = []
    orig = acc.cancel

    def _spy(session_id, now=None, *, reason=""):
        calls.append((session_id, reason))
        return orig(session_id, now=now, reason=reason)

    acc.cancel = _spy
    return calls


@contextlib.contextmanager
def _fake_engine_connect(upstream):
    """fake websockets 客户端模块链（EQ-5）：ws_gateway 内
    `from websockets.asyncio.client import connect` 的 import 形态在世为前提；
    connect(...) 返回让入 upstream 的 async 上下文。"""
    names = ("websockets", "websockets.asyncio", "websockets.asyncio.client")
    saved = {k: sys.modules.get(k) for k in names}
    mod_ws = types.ModuleType("websockets")
    mod_asyncio = types.ModuleType("websockets.asyncio")
    mod_client = types.ModuleType("websockets.asyncio.client")

    class _ConnectCM:
        def __init__(self, *_a, **_k):
            pass

        async def __aenter__(self):
            return upstream

        async def __aexit__(self, *_exc):
            return False

    mod_client.connect = lambda *_a, **_k: _ConnectCM()
    mod_asyncio.client = mod_client
    mod_ws.asyncio = mod_asyncio
    sys.modules["websockets"] = mod_ws
    sys.modules["websockets.asyncio"] = mod_asyncio
    sys.modules["websockets.asyncio.client"] = mod_client
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


@contextlib.contextmanager
def _gateway_env(front, token, tmp, *, fake_uuid_hex=None, quiet_loop=True):
    """ws_gateway 离线跑的前置收窄（_gateway_env 同形）：DEVICE_TOKEN / SCHEDULE_MD /
    _ensure_alert_loop / uuid（EQ-7）。"""
    old_token = front.DEVICE_TOKEN
    old_schedule = getattr(front, "SCHEDULE_MD", None)
    old_loop = getattr(front, "_ensure_alert_loop", None)
    old_uuid = getattr(front, "uuid", None)
    front.DEVICE_TOKEN = token
    if old_schedule is not None:
        front.SCHEDULE_MD = str(Path(tmp) / "no-schedule.md")
    if quiet_loop and old_loop is not None:
        front._ensure_alert_loop = lambda: None
    if fake_uuid_hex is not None:
        fake_uuid = types.SimpleNamespace()
        fake_uuid.uuid4 = lambda: types.SimpleNamespace(hex=fake_uuid_hex)
        front.uuid = fake_uuid
    try:
        yield
    finally:
        front.DEVICE_TOKEN = old_token
        if old_schedule is not None:
            front.SCHEDULE_MD = old_schedule
        if old_loop is not None:
            front._ensure_alert_loop = old_loop
        if fake_uuid_hex is not None:
            front.uuid = old_uuid


@contextlib.contextmanager
def _log_capture(name=TEARDOWN_LOGGER):
    """采集 logger 的 INFO+ 消息（进程内真实 logging 事件，非读文件 / 非 stdout grep）。
    不要求「至少一条」——设计态红须落在断言本体，不能靠零记录异常误报。"""
    records = []
    logger = logging.getLogger(name)

    class _Capture(logging.Handler):
        def emit(self, record):  # noqa: D105
            records.append(record.getMessage())

    handler = _Capture(level=logging.INFO)
    old_level = logger.level
    if logger.getEffectiveLevel() > logging.INFO:
        logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    try:
        yield records
    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)


def _teardown_lines(records, sid, first_leg):
    """捕获行中同时含冻结 token + corr_id=<sid> + first_leg=<first_leg> 者。"""
    needle_corr = f"corr_id={sid}"
    needle_leg = f"first_leg={first_leg}"
    return [m for m in records
            if TEARDOWN_TOKEN in m and needle_corr in m and needle_leg in m]


# --------------------------------------------------------------------------- #
# Drives（真跑 ws_gateway 真双泵；fake 只替代两端 socket）                          #
# --------------------------------------------------------------------------- #


def _seed_acc(front, sid):
    """预先开累积态会话并喂一句（cancel 断言有意义 + 可验会话 pop）。"""
    acc = front._get_story_acc()
    acc.start(sid, now=_t0())
    acc.feed(sid, "从前有一只小猫", now=_t0())
    return acc


def _drive_engine_first(front, tmp, token=_TEST_TOKEN):
    """engine-leg-first 驱动：引擎腿零帧即尽 + 设备腿空闲 receive 永久阻塞 →
    ws_gateway 6s 限时收尾。返回 dict（断言在用例内做，便于归因）。"""
    hexval = _UUID_HEX
    sid = "sess-" + hexval
    timed_out = False
    with _gateway_env(front, token, tmp, fake_uuid_hex=hexval):
        acc = _seed_acc(front, sid)
        cancel_calls = _spy_cancel(acc)
        dev = _IdleDeviceSocket(auth_header="Bearer " + token)
        up = _FakeUpstream(frames=[])  # 引擎腿零帧即尽 → pump_up 正常收场
        with _fake_engine_connect(up):
            try:
                asyncio.run(asyncio.wait_for(front.ws_gateway(dev), timeout=6.0))
            except (asyncio.TimeoutError, TimeoutError):
                timed_out = True
    return {"sid": sid, "acc": acc, "dev": dev, "up": up,
            "cancel_calls": cancel_calls, "timed_out": timed_out}


def _drive_device_first(front, tmp, token=_TEST_TOKEN):
    """device-leg-first 驱动（SCRF-B5 同形）：设备腿 receive 即断 + 引擎腿永静默 →
    ws_gateway 6s 限时收尾。"""
    hexval = _UUID_HEX
    sid = "sess-" + hexval
    timed_out = False
    with _gateway_env(front, token, tmp, fake_uuid_hex=hexval):
        acc = _seed_acc(front, sid)
        cancel_calls = _spy_cancel(acc)
        dev = _GatewayDeviceSocket(auth_header="Bearer " + token)
        up = _SilentUpstream()  # 引擎腿永静默 → pump_up 阻塞，被 FIRST_COMPLETED 取消
        with _fake_engine_connect(up):
            try:
                asyncio.run(asyncio.wait_for(front.ws_gateway(dev), timeout=6.0))
            except (asyncio.TimeoutError, TimeoutError):
                timed_out = True
    return {"sid": sid, "acc": acc, "dev": dev, "up": up,
            "cancel_calls": cancel_calls, "timed_out": timed_out}


# =========================================================================== #
# FTL-A1 — engine-leg-first 收尾（行为；must-stay-green 回归齿）                  #
# =========================================================================== #


class FtlEngineLegFirstAcceptance(unittest.TestCase):
    """FTL-A1: engine-leg-first → ws_gateway 限时内完整收尾 + cancel + 腿摘除 + 弃收。"""

    maxDiff = None

    # coverage: FTL-A1 -- 引擎腿零帧即尽 + 设备腿空闲 receive 永久阻塞 → ws_gateway 6s
    #           限时内返回；cancel(ws_disconnect) 落 + 会话 pop + _alert_legs 摘除 +
    #           _session_legs(sid)==[] + idle socket receive_cancelled=True；
    #           不断言 closed_with（ASGI 隐式关闭归 live 面 GAP-1）
    def test_ftl_a1_engine_leg_first_teardown_completes_and_releases(self):
        with tempfile.TemporaryDirectory(prefix="ftl_a1_") as tmp:
            with _front_with_stories(tmp) as front:
                res = _drive_engine_first(front, tmp)
                sid = res["sid"]
                self.assertFalse(
                    res["timed_out"],
                    "FTL-A1 RED: 引擎腿零帧即尽、设备腿空闲 receive 阻塞时, ws_gateway "
                    "收尾未在 6s 限时内完成 —— FIRST_COMPLETED 收尾语义回退（对侧泵未"
                    "被取消, finally 的 cancel/腿摘除/弃收永不执行）。A1 为 must-stay-green"
                    "：设计态红 = 事实与 triage 复核不符, planner 停并回报（不派 fixer"
                    "「修」在世行为）。")
                # 建连面真实性（前置性质收尾：设备腿真被 accept 过——排除鉴权门假绿）。
                self.assertTrue(res["dev"].accepted,
                                "FTL-A1 RED(infra): ws_gateway 未 accept 设备腿 —— 鉴权门"
                                "把连接拒之门外, 本 case 驱动路径失真。")
                # ① cancel(reason=ws_disconnect) 落（OQ2 / RCL-A3 / SCRF-B5 同语义）。
                self.assertIn(
                    (sid, WS_DISCONNECT_REASON),
                    [(s, r) for s, r in res["cancel_calls"]],
                    f"FTL-A1 RED: 引擎腿先尽收尾 acc.cancel 未落或 reason != "
                    f"{WS_DISCONNECT_REASON!r}（实记 {res['cancel_calls']}）—— 收尾释放链"
                    "未随收尾完成而执行。")
                # ② 会话 pop（累积缓冲不泄漏）。
                self.assertNotIn(
                    sid, res["acc"].active_sessions(),
                    "FTL-A1 RED: 引擎腿先尽收尾后会话未 pop —— 累积缓冲泄漏（StoryAccumulator"
                    ".cancel pop 纪律）。")
                # ③ 全局提醒腿摘除（zombie 腿不跨重连泄漏）。
                self.assertFalse(
                    any(pair[0] is res["dev"] for pair in list(front._alert_legs)),
                    "FTL-A1 RED: 收尾后 _alert_legs 仍含本连接腿 —— zombie 腿跨重连泄漏。")
                # ④ 会话腿映射摘除（[SC-D]；查询返回空表）。
                self.assertEqual(
                    front._session_legs(sid), [],
                    "FTL-A1 RED: 收尾后会话腿映射未摘除 —— zombie 归口残留在册。")
                # ⑤ 设备腿被弃收（FIRST_COMPLETED 后 cancel 对侧泵；EQ-8 机判 proxy）。
                self.assertTrue(
                    res["dev"].receive_cancelled,
                    "FTL-A1 RED: engine-leg-first 下设备腿空闲 receive 未被取消 —— 对侧泵"
                    "未摘除（front 未弃收设备腿）, FIRST_COMPLETED 收尾语义回退。")


# =========================================================================== #
# FTL-A2 — 收尾归因日志（engine 方向；设计态红）                                  #
# =========================================================================== #


class FtlEngineLegFirstLogAcceptance(unittest.TestCase):
    """FTL-A2: engine-leg-first → 恰一行 ws_session_teardown + corr_id + first_leg=engine。"""

    maxDiff = None

    # coverage: FTL-A2 -- A1 同驱动 + logging.Handler 挂 logger kidpal-front → 恰一行含
    #           token ws_session_teardown + corr_id=<sid> + first_leg=engine
    def test_ftl_a2_engine_leg_first_emits_teardown_log(self):
        with tempfile.TemporaryDirectory(prefix="ftl_a2_") as tmp:
            with _front_with_stories(tmp) as front:
                with _log_capture() as records:
                    res = _drive_engine_first(front, tmp)
                sid = res["sid"]
                self.assertFalse(
                    res["timed_out"],
                    "FTL-A2 RED(infra): engine-leg-first 收尾未在限时内完成 —— 驱动路径"
                    "失真, 日志断言不可判（行为面归 FTL-A1）。")
                lines = _teardown_lines(records, sid, "engine")
                self.assertEqual(
                    len(lines), 1,
                    f"FTL-A2 RED: engine 方向收尾归因行数 = {len(lines)}（冻结恰 1）—— "
                    f"缺 ws_session_teardown corr_id={sid} first_leg=engine（引擎死时 front "
                    "journal 零事件缺陷未闭环）。实捕获含 token 的行："
                    f"{[m for m in records if TEARDOWN_TOKEN in m]!r}")


# =========================================================================== #
# FTL-A3 — 收尾归因日志（device 方向；设计态红）                                  #
# =========================================================================== #


class FtlDeviceLegFirstLogAcceptance(unittest.TestCase):
    """FTL-A3: device-leg-first → 限时收尾 + 恰一行 first_leg=device + corr_id。"""

    maxDiff = None

    # coverage: FTL-A3 -- device-leg-first（设备腿 receive 即断 + 引擎腿永静默，SCRF-B5
    #           同形）→ 限时收尾 + 恰一行 ws_session_teardown + corr_id=<sid> +
    #           first_leg=device；腿摘除/cancel 断言不重复钉（RCL-A3/SCRF-B5 已冻）
    def test_ftl_a3_device_leg_first_emits_teardown_log(self):
        with tempfile.TemporaryDirectory(prefix="ftl_a3_") as tmp:
            with _front_with_stories(tmp) as front:
                with _log_capture() as records:
                    res = _drive_device_first(front, tmp)
                sid = res["sid"]
                self.assertFalse(
                    res["timed_out"],
                    "FTL-A3 RED(infra): device-leg-first 收尾未在限时内完成 —— 驱动路径"
                    "失真, 日志断言不可判。")
                lines = _teardown_lines(records, sid, "device")
                self.assertEqual(
                    len(lines), 1,
                    f"FTL-A3 RED: device 方向收尾归因行数 = {len(lines)}（冻结恰 1）—— "
                    f"缺 ws_session_teardown corr_id={sid} first_leg=device（两方向收尾归因"
                    "须同 token 单发射点覆盖）。实捕获含 token 的行："
                    f"{[m for m in records if TEARDOWN_TOKEN in m]!r}")


# =========================================================================== #
# FTL-A4 — 单发射点源文本守卫（结构；设计态红）                                  #
# =========================================================================== #


class FtlTeardownTokenSourceGuardAcceptance(unittest.TestCase):
    """FTL-A4: 冻结 token ws_session_teardown 在 front_app.py 源文本恰 1 处。"""

    maxDiff = None

    # coverage: FTL-A4 -- token ws_session_teardown 在 front_app.py 源文本恰 1 处（单发射点
    #           守卫, story_record_ctx_enter 先例同型；注释不得复述该字面）
    def test_ftl_a4_teardown_token_single_emit_point(self):
        src = FRONT_APP.read_text(encoding="utf-8")
        n = src.count(TEARDOWN_TOKEN)
        self.assertEqual(
            n, 1,
            f"FTL-A4 RED: front_app.py 内 {TEARDOWN_TOKEN!r} 出现 {n} 次（冻结恰 1）—— "
            "单发射点守卫破：0 = 收尾归因日志未落（缺陷未闭环）；>1 = 多 emit 点或注释"
            "复述该字面（区分力被稀释）。单点 emit 语义 = 引擎/设备两方向共用一行。")


if __name__ == "__main__":  # pragma: no cover — standalone unittest runner
    unittest.main()