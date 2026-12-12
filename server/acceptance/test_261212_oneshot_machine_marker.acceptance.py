"""Frozen acceptance tests — TaskPackage 261212-oneshot-wrapper-machine-marker
（TECH-261026 方案 A · 一次性回合包装的机器指令显式标记）。

主题：front 的两条一次性 LLM 回合（忠实整理 / 卡壳引导）把「机器指令」与孩子
原话拼成一条 user 消息，以 owner 身份进 Honcho 后被 deriver 抽成「孩子要求整理
成文」的过程性结论。本包给机器指令部分加显式标记，使机器段与孩子段机械可区分，
并在写侧防护（回复被模型抄回标记时，在播报 / 存故事之前去掉）。

来源：docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md；
reviewed plan：delivery/taskpackages/261212-oneshot-wrapper-machine-marker/plan.md
（§2 方案 / §3 影响面 / §4 验收要点）。

冻结断言覆盖（OMM-A1..A7）：
  - OMM-A1 机械可区分（本件 test_omm_a1_*）：两回合实际发出的 user 消息 =
    常量头 + 素材逐字 + 常量尾；标记字面在整条消息中恰出现一次且只在尾段。
    改前设计态红（无标记）→ 改后绿。
  - OMM-A2 非文末追加式（本件 test_omm_a2_*）：标记与指令句同行且位于指令句
    之前；指令句不出现在尾段以外任何位置。改前设计态红 → 改后绿。
  - OMM-A3 素材含相似字面不错切（本件 test_omm_a3_*）：素材本身含标记字面或
    整句指令时，消息仍以常量尾结束、常量尾之前的内容逐字等于素材。改前设计态
    红 → 改后绿。
  - OMM-A4 标记不进入面向孩子的输出（本件 test_omm_a4_story_* /
    test_omm_a4_guide_*）：桩 LLM 回复含标记字面时，引导播报文本与归档故事的
    标题、正文都不含标记字面。改前设计态红 → 改后绿。
  - OMM-A5 回复消费链未变（本件 test_omm_a5_*）：桩回复正常时，整理仍成功
    归档，标题与正文与桩回复一致。must-stay-green。
  - OMM-A6 两条历史约束不被推翻（指令仍在 user 消息内；payload 仍带
    user=<device_id>）——**不重复造**：由重锚后的既有冻结断言
    test_261022_memory_isolation.acceptance.py::test_k3_e2_front_oneshot_payload_carries_device_user
    承载（该件三处整条消息逐字相等断言 + user=<device_id> 断言同批重锚；本件
    OMM-A1/A2/A3 亦断言指令句仍在消息内）。
  - OMM-A7 零改动回归面保持绿（honcho_backfill 历史语料 / 各桩件）——**不重复
    造**：直接由全量离线基线承载（本包跑 `-m "not live" server/acceptance`，
    上游基线 574 passed / 0 failed / 9 deselected / 45 subtests passed @ HEAD
    d37601a5；除设计态红外零新增红）。

强度申报（acceptance-evidence「契约条目 ↔ 齿 的强度申报」节）：
  - 契约条目「user 消息 = 常量头 + 素材 + 常量尾」→ 承载断言 = 整条消息
    assertEqual（行为级）。标记仅靠「in」判断会漏掉位置漂移；故 A1 用整串相等 +
    count==1 + 前缀不含标记三重，A2 额外钉「同行且在前 / 尾段外零出现」。
  - 契约条目「标记不进入孩子输出」→ 承载断言 = 归档 record 的 title/text 与落盘
    文件逐字段 assertNotIn + 播报帧原文 assertNotIn（行为级）。为防「整篇拒绝 /
    整条静默」被当成防护通过（human 2026-12-12 ②「去掉」= 去掉标记、保留内容），
    同时断言内容未丢（标题与干净句子仍在、播报仍发生且含干净正文）。
  - 行为等价假设（显式化）：离线桩证明的是「指令句还在 / 位置还在 / 消费链没变 /
    标记被去掉」；整理与引导的**产出质量**只能线上验证（plan §4 尾注 / §5）。
  - 文案截断边界（显式化）：归档标题 ≤12 字、引导播报 ≤GUIDE_SPEECH_MAX_CHARS
    (30)。A4 的标题断言以「标题里不出现 16 字标记整串」为准；正文/落盘文件/播报
    帧是标记整串真正会泄漏的面，故这三处断言是判别主力（标题断言为契约字面忠实
    补充）。

本件不使用真实 DB / 网络：两条回合的 LLM 均可被离线桩替换（provider 单源 spy +
urlopen SSE 桩），与先例 test_261022_memory_isolation.acceptance.py 同款离线真跑。
"""

from __future__ import annotations

import asyncio
import contextlib
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
FRONT_APP = SERVER / "gateway" / "front" / "front_app.py"

# --------------------------------------------------------------------------- #
# 冻结字面（**字面写在测试里、不从 front_app 导入**——冻结件独立判分）
# 标记文本 / 位置以 reviewed plan §2 为准：模块级常量
# `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"`，紧贴指令句之前、
# 与指令句同行；首行标签与素材不动；指令句原文不改。
# --------------------------------------------------------------------------- #

OMM_MARKER = "【设备自动指令，不是孩子说的话】"

ORGANIZE_HEADER = "孩子讲的内容：\n"
ORGANIZE_INSTRUCTION = "请按指令把这段话忠实整理成一篇。"
ORGANIZE_TAIL = OMM_MARKER + ORGANIZE_INSTRUCTION

GUIDE_HEADER = "孩子到目前为止讲的内容：\n"
GUIDE_INSTRUCTION = "孩子停顿了，请按指令给一句轻声引导。"
GUIDE_TAIL = OMM_MARKER + GUIDE_INSTRUCTION

ONESHOT_DEVICE_ID = "dev-omm-01"


def _organize_expected(material: str) -> str:
    return ORGANIZE_HEADER + material + "\n\n" + ORGANIZE_TAIL


def _guide_expected(spoken: str) -> str:
    return GUIDE_HEADER + spoken + "\n\n" + GUIDE_TAIL


# --------------------------------------------------------------------------- #
# front_app.py 离线装载（与 test_261022_memory_isolation.acceptance.py 同款先例）
# --------------------------------------------------------------------------- #

_FRONT_MODULE_CACHE = None


def _ensure_fastapi_stub() -> None:
    try:
        import fastapi  # noqa: F401

        if isinstance(getattr(fastapi, "FastAPI", None), type):
            return  # real fastapi（或带可用 FastAPI 类的 stub）在场 —— use it
    except ImportError:
        pass

    class _StubFastAPI:
        def __init__(self, *args, **kwargs):
            pass

        def _identity(self, *args, **kwargs):
            def deco(fn):
                return fn

            return deco

        get = post = websocket = _identity

    stub = ModuleType("fastapi")

    def _permissive_getattr(name):
        return Mock()

    stub.__getattr__ = _permissive_getattr  # type: ignore[method-assign]
    stub.WebSocketDisconnect = type("WebSocketDisconnect", (Exception,), {})
    stub.HTTPException = type("HTTPException", (Exception,), {})
    stub.FastAPI = _StubFastAPI
    sys.modules["fastapi"] = stub
    if "fastapi.responses" not in sys.modules:
        resp = ModuleType("fastapi.responses")
        resp.__getattr__ = _permissive_getattr  # type: ignore[method-assign]
        sys.modules["fastapi.responses"] = resp


def _load_front_app():
    """Import server/gateway/front/front_app.py by path, offline. (mod|None, err)."""
    global _FRONT_MODULE_CACHE
    if _FRONT_MODULE_CACHE is not None:
        return _FRONT_MODULE_CACHE
    if not FRONT_APP.is_file():
        return None, "server/gateway/front/front_app.py missing — 网关接线面不在世。"
    _ensure_fastapi_stub()
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    try:
        spec = importlib.util.spec_from_file_location("kidpal_front_app_omm", FRONT_APP)
        if spec is None or spec.loader is None:
            return None, "front_app.py not loadable"
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _FRONT_MODULE_CACHE = (mod, None)
        return mod, None
    except Exception as e:  # noqa: BLE001 — import error 是 RED，不是 crash
        return None, (f"front_app.py failed to import: {e!r}. 冻结口径：该模块必须"
                      "离线可装载（import 期零网络 I/O；fastapi 缺席走本地 stub）。")


# --------------------------------------------------------------------------- #
# 一次性回合 LLM 捕获缝：provider 单源真构造（spy 只观测产物）+ urlopen SSE 桩
# --------------------------------------------------------------------------- #

class _FakeSseResponse:
    """urlopen 桩：返回固定 SSE 体（可配置回复文本）。"""

    def __init__(self, body: bytes):
        self._body = body

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _sse_body(text: str) -> bytes:
    chunk = json.dumps({"choices": [{"delta": {"content": text}}]}, ensure_ascii=False)
    return ("data: " + chunk + "\n\ndata: [DONE]\n\n").encode("utf-8")


@contextlib.contextmanager
def _captured_oneshot(front, reply_box):
    """spy front.gw_provider.openclaw_stream_request（真构造、只捕获 payload）+ 把
    urllib.request.urlopen 换成返回 reply_box["text"] 的 SSE 桩。

    reply_box = {"text": <本回合期望的 LLM 回复>}；调用间可改，供同一用例切换回复。
    yield 捕获到的 payload 列表（每次 LLM 调用恰一条）。退出恢复原状。"""
    captured = []
    real_build = front.gw_provider.openclaw_stream_request

    def spy_build(messages, **kwargs):
        payload = real_build(messages, **kwargs)
        captured.append(payload)
        return payload

    import urllib.request as _urlreq  # noqa: PLC0415 — 与被测面同款惰性 import

    orig_urlopen = _urlreq.urlopen
    _urlreq.urlopen = lambda *a, **kw: _FakeSseResponse(_sse_body(reply_box["text"]))
    front.gw_provider.openclaw_stream_request = spy_build
    try:
        yield captured
    finally:
        front.gw_provider.openclaw_stream_request = real_build
        _urlreq.urlopen = orig_urlopen


class _LegDeviceWs:
    """会话腿 device_ws 桩：starlette 风格 headers（原样 dict，.get 语义同生产）。"""

    def __init__(self, headers=None):
        if headers is not None:
            self.headers = headers


class _LegEngineWs:
    """会话腿 engine_ws 桩：记录 send() 注入帧（kidpal_speak 播报），零网络。"""

    def __init__(self):
        self.sent = []

    async def send(self, raw):
        self.sent.append(raw)


def _user_content(payload) -> str:
    """payload（openclaw_stream_request 产物）里实际发出的 user 消息内容。"""
    return payload["messages"][-1]["content"]


# --------------------------------------------------------------------------- #
# 冻结验收
# --------------------------------------------------------------------------- #

class OneshotMachineMarkerAcceptance(unittest.TestCase):

    maxDiff = None

    def setUp(self):
        front, err = _load_front_app()
        self.assertIsNotNone(
            front,
            f"OMM RED(infra): front_app 离线装载失败：{err}")
        self.front = front
        self._td = tempfile.TemporaryDirectory(prefix="omm-261212-")
        self.addCleanup(self._td.cleanup)
        self._old_stories = front.STORIES_DIR
        self._old_acc = getattr(front, "_story_acc", None)
        front.STORIES_DIR = self._td.name
        front._story_acc = None
        self.addCleanup(self._restore)

    def _restore(self):
        self.front.STORIES_DIR = self._old_stories
        self.front._story_acc = self._old_acc

    @staticmethod
    def _now():
        return datetime(2026, 12, 12, 9, 0, 0, tzinfo=timezone.utc)

    def _run_organize(self, material, reply, device_id=ONESHOT_DEVICE_ID):
        """跑整理回合（直调 _organize_and_archive），返回 (record, captured)。"""
        box = {"text": reply}
        with _captured_oneshot(self.front, box) as captured:
            record = self.front._organize_and_archive(
                material, "corr-omm", device_id=device_id)
        return record, captured

    def _run_guide(self, spoken_material, reply, device_id=ONESHOT_DEVICE_ID):
        """跑引导回合（_story_guide_round），返回 (engine_ws, captured, spoken)。

        spoken = build_organizing_input(sid) 现回读（只读纯函数）——即消息里嵌入的
        素材原文。"""
        now = self._now()
        sid = f"sess-omm-{id(reply)}"
        acc = self.front._get_story_acc()
        acc.start(sid, now=now)
        acc.feed(sid, spoken_material, now=now)
        spoken = acc.build_organizing_input(sid)
        device_ws = _LegDeviceWs({"device-id": device_id})
        engine_ws = _LegEngineWs()
        self.front._register_session_legs(sid, device_ws, engine_ws)
        box = {"text": reply}
        try:
            with _captured_oneshot(self.front, box) as captured:
                asyncio.run(self.front._story_guide_round(sid, now))
        finally:
            self.front._unregister_session_legs(device_ws)
        return engine_ws, captured, spoken

    # -- OMM-A1 ------------------------------------------------------------- #
    def test_omm_a1_machine_split_organize_and_guide(self):
        """coverage: OMM-A1 — 两回合实际发出的 user 消息 = 常量头 + 素材逐字 +
        常量尾；标记字面在整条消息中恰出现一次且只在尾段（行为级，离线真跑）。
        改前设计态红（现无标记）→ 改后绿。"""
        # ① 整理回合
        material = "小明今天去公园玩，看到很多花。"
        _record, captured = self._run_organize(
            material, "小猫钓鱼\n小猫去河边钓鱼，钓到了一条大鱼。")
        self.assertTrue(
            captured, "OMM-A1 RED(infra): 整理回合未构造 payload（fixture 缺陷）。")
        msg = _user_content(captured[-1])
        self.assertEqual(
            msg, _organize_expected(material),
            f"OMM-A1 RED: 整理回合 user 消息 = {msg!r}，须恒定为「常量头 + 素材逐字 "
            f"+ 常量尾」= {_organize_expected(material)!r}（机器指令显式标记紧贴指令句"
            "之前、与指令句同行）。")
        self.assertEqual(
            msg.count(OMM_MARKER), 1,
            f"OMM-A1 RED: 标记字面在整理回合消息中应恰出现 1 次，实际 "
            f"{msg.count(OMM_MARKER)} 次。")
        self.assertTrue(
            msg.endswith(ORGANIZE_TAIL),
            f"OMM-A1 RED: 整理回合消息未以常量尾结束（{msg[-len(ORGANIZE_TAIL):]!r}）。")
        self.assertNotIn(
            OMM_MARKER, msg[:-len(ORGANIZE_TAIL)],
            "OMM-A1 RED: 标记字面出现在常量尾以外（只应出现在尾段）。")

        # ② 引导回合
        guide_material = "小红在画一只小猫。"
        engine_ws, captured_g, spoken = self._run_guide(
            guide_material, "轻声说：画得真好看呀。")
        self.assertTrue(
            captured_g, "OMM-A1 RED(infra): 引导回合未构造 payload（fixture 缺陷）。")
        msg_g = _user_content(captured_g[-1])
        self.assertEqual(
            msg_g, _guide_expected(spoken),
            f"OMM-A1 RED: 引导回合 user 消息 = {msg_g!r}，须恒定为「常量头 + 素材"
            f"逐字 + 常量尾」= {_guide_expected(spoken)!r}。")
        self.assertEqual(
            msg_g.count(OMM_MARKER), 1,
            f"OMM-A1 RED: 标记字面在引导回合消息中应恰出现 1 次，实际 "
            f"{msg_g.count(OMM_MARKER)} 次。")
        self.assertTrue(
            msg_g.endswith(GUIDE_TAIL),
            f"OMM-A1 RED: 引导回合消息未以常量尾结束（{msg_g[-len(GUIDE_TAIL):]!r}）。")
        self.assertNotIn(
            OMM_MARKER, msg_g[:-len(GUIDE_TAIL)],
            "OMM-A1 RED: 标记字面出现在常量尾以外（只应出现在尾段）。")

    # -- OMM-A2 ------------------------------------------------------------- #
    def test_omm_a2_marker_inline_with_instruction_not_appended(self):
        """coverage: OMM-A2 — 非文末追加式的表面修复：标记与指令句在同一行且位于
        指令句之前；指令句不出现在尾段以外的任何位置（行为级）。改前设计态红。"""
        # ① 整理回合
        _record, captured = self._run_organize(
            "小明今天去公园玩。", "小猫钓鱼\n小猫去河边钓鱼。")
        self.assertTrue(
            captured, "OMM-A2 RED(infra): 整理回合未构造 payload（fixture 缺陷）。")
        msg = _user_content(captured[-1])
        lines = msg.splitlines()
        self.assertEqual(
            lines[-1], ORGANIZE_TAIL,
            f"OMM-A2 RED: 整理回合末行 = {lines[-1]!r}，须恰为常量尾 {ORGANIZE_TAIL!r}"
            "（标记与指令句同一行，标记在前、指令句在后——不得把标记单独追加到文末）。")
        self.assertLess(
            lines[-1].index(OMM_MARKER), lines[-1].index(ORGANIZE_INSTRUCTION),
            "OMM-A2 RED: 整理回合末行中标记须位于指令句之前。")
        self.assertEqual(
            msg.count(ORGANIZE_INSTRUCTION), 1,
            f"OMM-A2 RED: 整理指令句在消息中应恰出现 1 次，实际 "
            f"{msg.count(ORGANIZE_INSTRUCTION)} 次（不得在尾段以外重复出现）。")
        for ln in lines[:-1]:
            self.assertNotIn(
                ORGANIZE_INSTRUCTION, ln,
                f"OMM-A2 RED: 整理指令句出现在尾段以外的行：{ln!r}。")

        # ② 引导回合
        _engine_ws, captured_g, spoken = self._run_guide(
            "小红在画一只小猫。", "轻声说：画得真好看呀。")
        self.assertTrue(
            captured_g, "OMM-A2 RED(infra): 引导回合未构造 payload（fixture 缺陷）。")
        msg_g = _user_content(captured_g[-1])
        lines_g = msg_g.splitlines()
        self.assertEqual(
            lines_g[-1], GUIDE_TAIL,
            f"OMM-A2 RED: 引导回合末行 = {lines_g[-1]!r}，须恰为常量尾 {GUIDE_TAIL!r}"
            "（标记与指令句同一行，标记在前）。")
        self.assertLess(
            lines_g[-1].index(OMM_MARKER), lines_g[-1].index(GUIDE_INSTRUCTION),
            "OMM-A2 RED: 引导回合末行中标记须位于指令句之前。")
        self.assertEqual(
            msg_g.count(GUIDE_INSTRUCTION), 1,
            f"OMM-A2 RED: 引导指令句在消息中应恰出现 1 次，实际 "
            f"{msg_g.count(GUIDE_INSTRUCTION)} 次。")
        for ln in lines_g[:-1]:
            self.assertNotIn(
                GUIDE_INSTRUCTION, ln,
                f"OMM-A2 RED: 引导指令句出现在尾段以外的行：{ln!r}。")

    # -- OMM-A3 ------------------------------------------------------------- #
    def test_omm_a3_material_with_similar_literals_still_cuts_correctly(self):
        """coverage: OMM-A3 — 素材本身含标记字面或整句指令时不错切：消息仍以常量
        尾结束、常量尾之前的内容逐字等于素材（行为级）。改前设计态红。"""
        # ① 整理回合：素材内嵌「标记字面」
        material = "我昨天说" + OMM_MARKER + "然后继续讲故事。"
        _record, captured = self._run_organize(
            material, "小猫钓鱼\n小猫去河边钓鱼，钓到了一条大鱼。")
        self.assertTrue(
            captured, "OMM-A3 RED(infra): 整理回合未构造 payload（fixture 缺陷）。")
        msg = _user_content(captured[-1])
        self.assertEqual(
            msg, _organize_expected(material),
            f"OMM-A3 RED: 素材含标记字面时整理回合消息 = {msg!r}，须仍为「常量头 + "
            f"素材逐字 + 常量尾」= {_organize_expected(material)!r}（不得因素材含"
            "相似字面而错切 / 去重）。")
        self.assertTrue(
            msg.endswith(ORGANIZE_TAIL),
            "OMM-A3 RED: 素材含标记字面时消息未以常量尾结束。")
        self.assertEqual(
            msg[:-len(ORGANIZE_TAIL)], ORGANIZE_HEADER + material + "\n\n",
            "OMM-A3 RED: 常量尾之前的内容未逐字等于「常量头 + 素材」。")

        # ② 引导回合：素材内嵌「整句指令」
        material_g = "我讲完了：" + GUIDE_INSTRUCTION + "这是我对结尾的复述。"
        _engine_ws, captured_g, spoken = self._run_guide(
            material_g, "轻声说：继续讲吧。")
        self.assertTrue(
            captured_g, "OMM-A3 RED(infra): 引导回合未构造 payload（fixture 缺陷）。")
        msg_g = _user_content(captured_g[-1])
        self.assertEqual(
            msg_g, _guide_expected(spoken),
            f"OMM-A3 RED: 素材含整句指令时引导回合消息 = {msg_g!r}，须仍为「常量头 + "
            f"素材逐字 + 常量尾」= {_guide_expected(spoken)!r}。")
        self.assertTrue(
            msg_g.endswith(GUIDE_TAIL),
            "OMM-A3 RED: 素材含整句指令时消息未以常量尾结束。")
        self.assertEqual(
            msg_g[:-len(GUIDE_TAIL)], GUIDE_HEADER + spoken + "\n\n",
            "OMM-A3 RED: 常量尾之前的内容未逐字等于「常量头 + 素材」。")

    # -- OMM-A4（归档故事面） ----------------------------------------------- #
    def test_omm_a4_story_output_excludes_marker(self):
        """coverage: OMM-A4 — 桩 LLM 回复含标记字面时，归档故事的标题、正文都
        不含标记字面；且内容未被整篇丢弃（写侧「去掉标记、保留内容」）。
        改前设计态红（当前无写侧防护，标记进正文）→ 改后绿。"""
        reply = ("小猫钓鱼\n"
                 "小猫拿着鱼竿去河边。\n"
                 + OMM_MARKER + "这是复读。\n"
                 "小猫钓到一条大鱼。")
        record, captured = self._run_organize("小明今天去公园玩。", reply)
        self.assertTrue(
            captured, "OMM-A4 RED(infra): 整理回合未构造 payload（fixture 缺陷）。")
        self.assertIsNotNone(
            record,
            "OMM-A4 RED: 含标记的回复导致整理整篇被丢弃——写侧防护应「去掉标记、"
            "保留内容」（human 2026-12-12 ②「去掉」），不是整篇拒绝。")
        self.assertNotIn(
            OMM_MARKER, record["title"],
            f"OMM-A4 RED: 归档故事标题含标记字面：{record['title']!r}。")
        self.assertNotIn(
            OMM_MARKER, record["text"],
            "OMM-A4 RED: 归档故事正文含标记字面（写侧未剥离）。")
        # 内容保留（防「整篇拒绝 / 整段删光」被当成防护通过）
        self.assertEqual(
            record["title"], "小猫钓鱼",
            f"OMM-A4 RED: 标题应保留为干净首行「小猫钓鱼」，实际 {record['title']!r}。")
        self.assertIn(
            "小猫拿着鱼竿去河边。", record["text"],
            "OMM-A4 RED: 去标记时误删了干净正文句（内容不可丢）。")
        self.assertIn(
            "小猫钓到一条大鱼。", record["text"],
            "OMM-A4 RED: 去标记时误删了干净正文句（内容不可丢）。")
        # 落盘文件（标题 base64 头 + 明文 # 标题 + 正文）整篇不含标记
        file_text = Path(record["path"]).read_text(encoding="utf-8")
        self.assertNotIn(
            OMM_MARKER, file_text,
            "OMM-A4 RED: 归档落盘文件含标记字面（写侧未剥离即入库）。")

    # -- OMM-A4（引导播报面） ----------------------------------------------- #
    def test_omm_a4_guide_broadcast_excludes_marker(self):
        """coverage: OMM-A4 — 桩 LLM 回复含标记字面时，引导播报文本不含标记字面；
        且播报未整条抑制（写侧「去掉标记、保留内容」）。改前设计态红 → 改后绿。"""
        # reply 的标记字面落在 GUIDE_SPEECH_MAX_CHARS(30) 之内——不改写侧拦截就会
        # 随播报前缀整串漏给孩子。
        reply = OMM_MARKER + "我们继续聊聊吧。"
        engine_ws, captured, _spoken = self._run_guide("小红在画一只小猫。", reply)
        self.assertTrue(
            captured, "OMM-A4 RED(infra): 引导回合未构造 payload（fixture 缺陷）。")
        self.assertTrue(
            engine_ws.sent,
            "OMM-A4 RED: 含标记的引导回复被整条静默抑制——写侧防护应「去掉标记、"
            "保留内容」，不是丢弃（human 2026-12-12 ②「去掉」）。")
        raw_all = "\n".join(engine_ws.sent)
        self.assertNotIn(
            OMM_MARKER, raw_all,
            "OMM-A4 RED: 引导播报帧含标记字面（写侧未剥离，标记漏给孩子）。")
        self.assertIn(
            "我们继续聊聊吧", raw_all,
            "OMM-A4 RED: 去标记时把干净引导正文也删了（内容不可丢）。")

    # -- OMM-A5（must-stay-green） ------------------------------------------ #
    def test_omm_a5_normal_reply_archives_unchanged(self):
        """coverage: OMM-A5 — 桩 LLM 返回正常回复时，整理仍成功归档、标题与正文与
        桩回复一致（回复消费链未变）。must-stay-green（改前改后均绿）。"""
        reply = "小猫钓鱼\n小猫去河边钓鱼，钓到了一条大鱼。"
        record, captured = self._run_organize("小明今天去公园玩。", reply)
        self.assertTrue(
            captured, "OMM-A5 RED(infra): 整理回合未构造 payload（fixture 缺陷）。")
        self.assertIsNotNone(
            record, "OMM-A5 RED: 正常桩回复未归档（消费链断裂）。")
        self.assertEqual(
            record["title"], "小猫钓鱼",
            f"OMM-A5 RED: 标题 = {record['title']!r}，须与桩回复首行一致。")
        self.assertEqual(
            record["text"], "小猫去河边钓鱼，钓到了一条大鱼。",
            f"OMM-A5 RED: 正文 = {record['text']!r}，须与桩回复其余行一致。")
        self.assertTrue(
            Path(record["path"]).is_file(),
            f"OMM-A5 RED: 归档文件未落盘：{record['path']!r}。")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()