"""Frozen acceptance tests — TaskPackage 261205-story-organize-fence-strip（server 面）。

承载 debt TECH-261205-story-body-display-fence（MAJOR）：OpenClaw kidpal agent 的全局回复
格式 = 「口语正文 + 末尾一个 ```display fenced JSON」，整理回合虽是一次性 LLM 调用仍由同一
agent 产出、照全局格式追加 display 块。`_organize_and_archive()` 只做「首行标题 / 其余行
正文」、从不剥 fenced 块，整段交 `archive_story` 落盘；读侧 `read_story_file()` 原样下发，
于是设备阅读页第 2 屏把 `{"view":"text","data":…}` 原文显示给孩子（真机 2026-12-05
story 2026-12-05-s82f52925 实证）。冻结 plan = delivery/taskpackages/
261205-story-organize-fence-strip/plan.md（验收断言 SDF-A1..A7；rigor=lite，
riskTier=medium，sourceType=regression）。

Scope of record（本文件承载 SDF-A1..SDF-A7 全部七条）：
  SDF-A1 写侧真实形状：桩返回 2026-12-05 真机 reply 逐字形状（标题行 + 正文 + ```display
        JSON）-> `_organize_and_archive` -> 归档 MD 原文不含三反引号、record["text"] ==
        纯正文、record["title"] == 首行。
  SDF-A2 判据不限 info string：```json、裸 ``` 尾块同样被剥。
  SDF-A3 剥空后的 reason token（承重接缝 1）：reply 只有一个 display 块 -> 返回 None、
        reason_sink == ["empty_body"]（**不是** empty_reply）、目录零新篇、.seq.json 不涨。
  SDF-A4 只有开栏无闭栏 -> 从开栏剥到结尾（裁量钉死）。
  SDF-A5 读侧：按 2026-12-05-s82f52925.md 逐字形状造 fixture -> read_story_file(...)["text"]
        与 story_text(rec)["data"]["text"] 均不含三反引号、正文逐字保留。
  SDF-A6 负锚（承重接缝 2）：无 fence 多段正文（含空行、中文标点、孩子原话引号）经
        archive_story -> read_story_file -> story_text 往返逐字节不变；且 strip_fenced_blocks
        对无 fence 的 CRLF 正文**原样返回同一对象**（不 splitlines/join 重建，否则
        CRLF->LF 原字节被抹）。
  SDF-A7 制品：faithful-organize.v1.md 含「不要输出 display 块 / 任何代码块」类字面。

===========================================================================
FROZEN OFFLINE CONTRACT（builder MUST implement）—

  A) server/gateway/story.py 新增**单一纯函数** `strip_fenced_blocks(text)`：
       判据 = 任意行首锚定 fence（`line.strip().startswith("```")`，不限 info string）。
       成对 fence 剥整块；只有开栏无闭栏 -> 剥到结尾（尾部是机器产物，孩子正文恒在前）。
       **无 fence 命中时必须 `return text`（同一对象、不 splitlines/join 重建）**——
       否则无 fence 正文的换行原字节（CRLF/CR）被抹，SDF-A6 负锚红。
       非 str 入参 -> 原样返回（不抛）。

  B) server/gateway/front/front_app.py `_organize_and_archive()` 写侧：
       在「首行标题 / 其余行正文」切分**之前**对整条 reply 调
       `gw_story.strip_fenced_blocks(reply)`（与 strip_trailing_finish_words 同款跨模块
       单源先例），再进占位守卫与 archive_story。
       剥空后的 reason token 必须显式区分（承重接缝 1）：
         - reply 本为空白 -> 维持 `empty_reply`（丢稿类，既有语义零偏移）；
         - reply 非空但剥后为空 -> append `empty_body`（静默释放类，_ORGANIZE_SILENT_
           RELEASE_REASONS 含之）并 return None，**不得**落成 empty_reply。

  C) server/gateway/story.py `read_story_file()` 读侧：
       body 经 `strip_fenced_blocks` 后返回（read_story_file 是全仓唯一故事正文读取
       choke point：list_stories / delete_story / fetch_story / story_text 全部下穿它）。
       确有剥除时可在 strip() 收尾空行（干净篇 no-op，不破逐字节恒等）。
       唯一受影响字段 = text；record 形状零偏移。

  D) server/gateway/front/prompts/faithful-organize.v1.md 输出格式节补一句：
       「不要输出 display 块 / 任何代码块，只输出标题行 + 正文」（软措施，不作唯一防线）。

Shape authority = docs/debt/tech/TECH-261205-story-body-display-fence.md（机制事实与真机
证据）+ delivery/taskpackages/261205-story-organize-fence-strip/plan.md（验收断言 + 修法
裁决 + 否决「改 OpenClaw 全局回复格式」）+ 既有冻结件
server/acceptance/test_record_front_polish.acceptance.py（_openclaw_chat_once 桩缝 /
STORIES_DIR 隔离夹具 / _patch_const 先例同款）。

契约条目 ↔ 验收断言强度申报（acceptance-evidence「契约条目 ↔ 齿」节）：

| 来源条目 | 承载断言 | 性质档 |
|---|---|---|
| SDF-A1 写侧真实形状（归档 MD / record.text / record.title） | test_sdf_a1_*（_organize_and_archive 真跑 + 归档真落盘） | 行为级 |
| SDF-A2 info string 不限 | test_sdf_a2_*（同路径，```json / 裸 ``` 两相） | 行为级 |
| SDF-A3 剥空 reason token（承重接缝 1） | test_sdf_a3_*（reason_sink + 目录/账本副作用） | 行为级 |
| SDF-A4 无闭栏剥到结尾 | test_sdf_a4_*（_organize_and_archive 真跑 + 归档取证） | 行为级 |
| SDF-A5 读侧 sanitize（2026-12-05 真机形状） | test_sdf_a5_*（read_story_file / story_text 真跑） | 行为级 |
| SDF-A6 无 fence 恒等（承重接缝 2） | test_sdf_a6_*（archive→read→story_text 真往返 + 纯函数同一对象） | 行为级 |
| SDF-A7 制品源锚 | test_sdf_a7_*（faithful-organize.v1.md 字面扫描） | 源锚代理 |

弱于契约处（显式缺口，不得当已兑现）:
  GAP-1 strip 判据的「行首锚定 vs 全文 substring」内部形态：验收以「非 fence 正文含孤立
        反引号不被误剥」之外的行为承载（SDF-A6 逐字节恒等即反证）；不钉实现分支写法。
  GAP-2 「只有开栏无闭栏」与「成对闭栏」的混合序（例如先成对块、后无闭栏块）：plan 未裁，
        验收不钉；SDF-A4 只钉单块无闭栏的裁量。

行为等价假设（显式；不写即默认不成立）:
  EQ-1 「_openclaw_chat_once 模块全局查找 = 桩可注入缝」（RDG _organize_stub 既有先例）；
       整理回合 timeout_s = _ORGANIZE_LLM_TIMEOUT_S = 60s（≥30 分派），桩按超时分派。
  EQ-2 「front.STORIES_DIR 模块全局 = _organize_and_archive 落盘目录」（RDG 隔离夹具先例
       同款；直调路径消费模块全局，非实例字段）——tempdir 隔离真实 /opt/kidpal/stories。
  EQ-3 「story.py 纯模块 = read_story_file / strip_fenced_blocks / story_text 可离线直跑」
       （producer 纯模块先例，import 期零 network/fs 副作用）。
  EQ-4 「archive_story 真落盘 + read_story_file 真读回 = 生产 stories 目录读回语义」；
       fixture 缺失资产不由本文件冒充——全部走真 tempdir 往返。

Coverage map (acceptanceRef -> test):
  SDF-A1 -> test_sdf_a1_write_side_strips_real_shape_and_archives_clean_body
  SDF-A2 -> test_sdf_a2_json_and_bare_fence_tail_blocks_stripped
  SDF-A3 -> test_sdf_a3_display_only_reply_yields_empty_body_silent_release
  SDF-A4 -> test_sdf_a4_open_fence_without_close_strips_to_end
  SDF-A5 -> test_sdf_a5_read_side_sanitizes_dirty_fixture_and_preserves_body
  SDF-A6 -> test_sdf_a6_no_fence_body_roundtrip_byte_identical_and_fn_identity
  SDF-A7 -> test_sdf_a7_prompt_artifact_forbids_display_block

Run protocol（offline；-m "not live" 可跑；文件名两点须 importlib 模式）:
  python -m pytest -q --import-mode=importlib -m "not live" \\
      server/acceptance/test_story_organize_fence.acceptance.py

本件对 builder/fixer 只读冻结；修订走 tighten-only 窗口（DEV-GOVERNANCE 验收纪律 §6）。
冻结态 = 设计态红（实现未落地时 SDF-A1..A7 应为红）；FROZEN OFFLINE CONTRACT A–D 落地后
本件 7 条全绿 + must-stay-green 套件零新增红（SDF-X1 判据）。

REVISION LOG
  2026-12-05 初版冻结（acceptance-author；SDF-A1..A7 七条；两条承重接缝显式落断言——
             SDF-A3 钉 reason_sink==["empty_body"] + 零新篇/账本不涨；SDF-A6 钉无 fence
             往返逐字节恒等 + 纯函数同一对象返回 CRLF 不丢）。
"""

from __future__ import annotations

import base64
import contextlib
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
GATEWAY_DIR = SERVER / "gateway"
FRONT_APP = GATEWAY_DIR / "front" / "front_app.py"
PROMPT_ARTIFACT = GATEWAY_DIR / "front" / "prompts" / "faithful-organize.v1.md"

BODY_START_SENTINEL = "<!-- kidpal-body-start -->"
STORY_SENTINEL = "<!-- kidpal-story:1 -->"
STRIP_FN = "strip_fenced_blocks"


# --------------------------------------------------------------------------- #
# Module loading（RDG 冻结件同款；缺失/不可装载 = RED）                         #
# --------------------------------------------------------------------------- #

_story_module_cache = None
_front_module_cache = None


def _story_module():
    """server/gateway/story.py 纯模块。"""
    global _story_module_cache
    if _story_module_cache is not None:
        return _story_module_cache
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.story as st  # noqa: PLC0415 — offline import, cached
    _story_module_cache = st
    return st


def _ensure_fastapi_stub() -> None:
    """front_app.py 离线装载的 fastapi stub（M4K1 / SC / RDG 冻结件同款先例）。"""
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
        spec = importlib.util.spec_from_file_location("kidpal_front_app_sdf", FRONT_APP)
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
        raise AssertionError("SDF RED: " + err)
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


@contextlib.contextmanager
def _llm_round_stub(front, organize_reply=None):
    """整理回合桩（_openclaw_chat_once 模块全局查找缝，EQ-1）。

    分派判据 = 调用超时：整理回合 timeout_s = 60.0（_ORGANIZE_LLM_TIMEOUT_S 既有常量）。
    桩不依赖 prompt 文案措辞（措辞归制品面）。"""
    calls = []

    def _fake(system_text, user_text, timeout_s=10.0):  # noqa: ANN001, ANN202
        calls.append({"system": system_text, "user": user_text, "timeout_s": timeout_s})
        return organize_reply

    old = getattr(front, "_openclaw_chat_once", None)
    front._openclaw_chat_once = _fake
    try:
        yield calls
    finally:
        if old is None:
            front.__dict__.pop("_openclaw_chat_once", None)
        else:
            front._openclaw_chat_once = old


def _md_files(dirpath):
    return sorted(p.name for p in Path(dirpath).glob("*.md"))


def _ledger_next_seq(dirpath):
    """读 .seq.json 的 next_seq（账本不存在 -> None）。"""
    p = Path(dirpath) / ".seq.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("next_seq")
    except (ValueError, TypeError):
        return None


# --------------------------------------------------------------------------- #
# 真机形状 fixture（2026-12-05 story 2026-12-05-s82f52925）                     #
# --------------------------------------------------------------------------- #

REAL_SHAPE_TITLE = "图书馆四小时"
REAL_SHAPE_BODY = (
    "今天上完英语课，我们去了少儿图书馆。我在图书馆里边看了四个小时书，真是开心。"
    "爸爸都困得不行，坐在一楼的椅子上睡了一大觉。"
)
# 标题行 + 正文 + 末尾一个 ```display fenced JSON（debt 证据原文形状；JSON 内 \n 为字面
# 反斜杠 n，与归档文件一致）。
REAL_SHAPE_REPLY = (
    REAL_SHAPE_TITLE + "\n"
    + REAL_SHAPE_BODY + "\n"
    + "```display\n"
    + '{"view":"text","data":{"text":"图书馆四小时\\n\\n今天上完英语课，…睡了一大觉。"}}\n'
    + "```"
)


# =========================================================================== #
# SDF-A1 — 写侧真实形状                                                         #
# =========================================================================== #


class SdfWriteSideRealShapeAcceptance(unittest.TestCase):
    """SDF-A1: 真机 reply 形状（标题 + 正文 + ```display）-> 归档 MD 干净、正文/标题正确。"""

    maxDiff = None

    # coverage: SDF-A1
    def test_sdf_a1_write_side_strips_real_shape_and_archives_clean_body(self):
        front = _front()
        with tempfile.TemporaryDirectory(prefix="sdf_a1_") as tmp:
            with _front_with_stories(tmp) as front:
                with _llm_round_stub(front, organize_reply=REAL_SHAPE_REPLY):
                    rec = front._organize_and_archive(
                        "孩子讲了去图书馆的事。", reason_sink=[])
                self.assertIsNotNone(
                    rec,
                    "SDF-A1 RED: 真实形状 reply 未归档 —— 整理归档链路回退（既有面被破）。")
                # 归档 MD 原文不含三反引号（写侧 strip 本体）。
                archive_text = Path(rec["path"]).read_text(encoding="utf-8")
                self.assertNotIn(
                    "```", archive_text,
                    "SDF-A1 RED: 归档 MD 原文仍含三反引号 —— fenced 块未在写侧剥离"
                    "（设备阅读页第 2 屏显示 {\"view\":\"text\",…} 本体）。")
                # record["text"] == 纯正文（无 fence、无尾随机器块）。
                self.assertEqual(
                    rec["text"], REAL_SHAPE_BODY,
                    "SDF-A1 RED: record.text 非纯正文（=「首行标题 + 其余行正文」剥 fence "
                    "后的正文，逐字保留孩子叙述）。")
                self.assertNotIn("```", rec["text"],
                                 "SDF-A1 RED: record.text 仍含三反引号。")
                # record["title"] == 首行。
                self.assertEqual(
                    rec["title"], REAL_SHAPE_TITLE,
                    "SDF-A1 RED: record.title 非首行 —— 标题/正文切分被 fence 块污染。")


# =========================================================================== #
# SDF-A2 — 判据不限 info string                                                 #
# =========================================================================== #


class SdfInfoStringAgnosticAcceptance(unittest.TestCase):
    """SDF-A2: ```json 与裸 ``` 尾块同样被剥（判据不限 info string）。"""

    maxDiff = None

    # coverage: SDF-A2
    def test_sdf_a2_json_and_bare_fence_tail_blocks_stripped(self):
        front = _front()
        body = "小孩吃了糖葫芦。"
        cases = {
            "json": (
                "糖葫芦\n" + body + "\n"
                "```json\n" '{"kind":"display","payload":1}\n' "```"
            ),
            "bare": (
                "糖葫芦\n" + body + "\n"
                "```\n" '{"kind":"code","payload":1}\n' "```"
            ),
        }
        for label, reply in cases.items():
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory(prefix=f"sdf_a2_{label}_") as tmp:
                    with _front_with_stories(tmp) as front:
                        with _llm_round_stub(front, organize_reply=reply):
                            rec = front._organize_and_archive("孩子吃了糖葫芦。",
                                                              reason_sink=[])
                    self.assertIsNotNone(
                        rec, f"SDF-A2 RED[{label}]: {label} 尾块 reply 未归档。")
                    archive_text = Path(rec["path"]).read_text(encoding="utf-8")
                    self.assertNotIn(
                        "```", archive_text,
                        f"SDF-A2 RED[{label}]: 归档 MD 仍含三反引号 —— 判据被 info "
                        "string 限制（只认 ```display，```json / 裸 ``` 漏剥）。")
                    self.assertEqual(
                        rec["text"], body,
                        f"SDF-A2 RED[{label}]: record.text 非纯正文（{label} 尾块未被剥）。")


# =========================================================================== #
# SDF-A3 — 剥空后的 reason token（承重接缝 1）                                   #
# =========================================================================== #


class SdfEmptyAfterStripAcceptance(unittest.TestCase):
    """SDF-A3: 只吐一个 display 块 -> None + reason_sink==["empty_body"] + 零副作用。"""

    maxDiff = None

    # coverage: SDF-A3
    def test_sdf_a3_display_only_reply_yields_empty_body_silent_release(self):
        st = _story_module()
        front = _front()
        with tempfile.TemporaryDirectory(prefix="sdf_a3_") as tmp:
            # 预置一篇，使 .seq.json 在世（next_seq=2），「不涨」可测。
            st.archive_story(tmp, "先有一篇正文。", title="先篇", slug="first",
                             date="2026-12-05")
            md_before = _md_files(tmp)
            seq_before = _ledger_next_seq(tmp)
            self.assertEqual(
                seq_before, 2,
                "SDF-A3 RED(前置): 预置篇后账本 next_seq 非 2 —— 账本面回退。")
            display_only = (
                "```display\n"
                '{"view":"text","data":{"text":"某篇"}}\n'
                "```"
            )
            with _front_with_stories(tmp) as front:
                reason_sink = []
                with _llm_round_stub(front, organize_reply=display_only):
                    rec = front._organize_and_archive(
                        "孩子讲了一段。", reason_sink=reason_sink)
            # 剥后为空 -> 不归档、返回 None。
            self.assertIsNone(
                rec,
                "SDF-A3 RED: 只含 display 块的 reply 被归档成篇 —— 写侧未对整条 reply "
                "剥 fence（会以 ```display 当标题落盘垃圾篇）。")
            # 承重接缝 1：reason token 必须是 empty_body（静默释放类），不是 empty_reply。
            self.assertEqual(
                reason_sink, ["empty_body"],
                "SDF-A3 RED: reason_sink 非 [\"empty_body\"] —— 剥空被朴素接线误记为 "
                "empty_reply（丢稿类，_ORGANIZE_SILENT_RELEASE_REASONS 不含，会对孩子播"
                "固定安抚句）。必须显式区分「reply 非空但剥后空 = empty_body」。")
            # 目录零新篇。
            self.assertEqual(
                _md_files(tmp), md_before,
                "SDF-A3 RED: 目录新增故事文件 —— 剥空后不得写空/垃圾故事。")
            # .seq.json 不涨（archive_story 先 _assign_seq 后写 MD 的零盖章不变式）。
            self.assertEqual(
                _ledger_next_seq(tmp), seq_before,
                "SDF-A3 RED: .seq.json next_seq 增长 —— 剥空路径提前于 archive_story "
                "返回，不得留下 seq 缺口。")


# =========================================================================== #
# SDF-A4 — 只有开栏无闭栏剥到结尾                                               #
# =========================================================================== #


class SdfUnclosedFenceAcceptance(unittest.TestCase):
    """SDF-A4: 只有开栏无闭栏 -> 从开栏剥到结尾（尾部是机器产物）。"""

    maxDiff = None

    # coverage: SDF-A4
    def test_sdf_a4_open_fence_without_close_strips_to_end(self):
        front = _front()
        body = "小孩吃了糖葫芦。"
        reply = (
            "糖葫芦\n" + body + "\n"
            "```display\n"
            '{"view":"text","data":{"text":"糖葫芦\\n\\n' + body + '"}}\n'
            # 故意不给闭栏
        )
        with tempfile.TemporaryDirectory(prefix="sdf_a4_") as tmp:
            with _front_with_stories(tmp) as front:
                with _llm_round_stub(front, organize_reply=reply):
                    rec = front._organize_and_archive("孩子吃了糖葫芦。", reason_sink=[])
            self.assertIsNotNone(rec, "SDF-A4 RED: 无闭栏 reply 未归档。")
            archive_text = Path(rec["path"]).read_text(encoding="utf-8")
            self.assertNotIn(
                "```", archive_text,
                "SDF-A4 RED: 无闭栏 fence 未被剥 —— 开栏后到结尾须整段剥（尾部是机器"
                "产物，孩子正文恒在前）。")
            self.assertEqual(
                rec["text"], body,
                "SDF-A4 RED: 无闭栏剥除后正文非纯孩子正文（剥除范围/边界错）。")


# =========================================================================== #
# SDF-A5 — 读侧 sanitize（2026-12-05 真机形状）                                 #
# =========================================================================== #


class SdfReadSideSanitizeAcceptance(unittest.TestCase):
    """SDF-A5: 存量脏篇读回 text / story_text 均不含三反引号，正文逐字保留。"""

    maxDiff = None

    def _write_dirty_fixture(self, dirpath):
        """按 2026-12-05-s82f52925.md 逐字形状造 fixture（头 + 正文 + ```display 块）。"""
        title_b64 = base64.b64encode(REAL_SHAPE_TITLE.encode("utf-8")).decode("ascii")
        content = (
            f"{STORY_SENTINEL}\n"
            "<!-- kidpal-id:2026-12-05-s82f52925 -->\n"
            "<!-- kidpal-date:2026-12-05 -->\n"
            f"<!-- kidpal-title:{title_b64} -->\n"
            "\n"
            f"# {REAL_SHAPE_TITLE}\n"
            "\n"
            f"{BODY_START_SENTINEL}\n"
            f"{REAL_SHAPE_BODY}\n"
            "```display\n"
            '{"view":"text","data":{"text":"图书馆四小时\\n\\n今天上完英语课，…睡了一大觉。"}}\n'
            "```\n"
        )
        path = Path(dirpath) / "2026-12-05-s82f52925.md"
        path.write_text(content, encoding="utf-8")
        return path

    # coverage: SDF-A5
    def test_sdf_a5_read_side_sanitizes_dirty_fixture_and_preserves_body(self):
        st = _story_module()
        with tempfile.TemporaryDirectory(prefix="sdf_a5_") as tmp:
            path = self._write_dirty_fixture(tmp)
            rec = st.read_story_file(str(path))
            self.assertIsNotNone(
                rec, "SDF-A5 RED(前置): 脏篇 fixture 未被识别为故事记录（哨兵头失配）。")
            self.assertNotIn(
                "```", rec["text"],
                "SDF-A5 RED: read_story_file 读回 text 仍含三反引号 —— 读侧无 sanitize"
                "（存量脏篇 2026-12-05-s82f52925 仍在设备阅读页显示 JSON）。")
            self.assertEqual(
                rec["text"], REAL_SHAPE_BODY,
                "SDF-A5 RED: read_story_file 剥 fence 时误伤/改动了孩子正文（正文须逐字"
                "保留）。")
            # story_text 下发块（设备阅读态消费面）同断言。
            payload = st.story_text(rec)
            self.assertEqual(
                payload.get("view"), "story_text",
                "SDF-A5 RED(前置): story_text view 形状偏移。")
            text_out = payload["data"]["text"]
            self.assertNotIn(
                "```", text_out,
                "SDF-A5 RED: story_text 下发块 text 仍含三反引号 —— 设备阅读页第 2 屏"
                "仍显示 display/view/text/data 本体。")
            self.assertEqual(
                text_out, REAL_SHAPE_BODY,
                "SDF-A5 RED: story_text 下发正文非逐字孩子正文。")


# =========================================================================== #
# SDF-A6 — 无 fence 恒等（承重接缝 2）                                          #
# =========================================================================== #


class SdfNoFenceIdentityAcceptance(unittest.TestCase):
    """SDF-A6: 无 fence 多段正文往返逐字节不变；纯函数对 CRLF 原样返回同一对象。"""

    maxDiff = None

    # 无 fence 多段正文：含空行、中文标点、孩子原话引号。
    CLEAN_BODY = (
        "小明说：「我今天去公园了。」\n"
        "\n"
        "然后我们看到了很多花：红的、黄的、紫的！\n"
        "\n"
        "回家路上，我一直在想「明天还来」。"
    )

    # coverage: SDF-A6
    def test_sdf_a6_no_fence_body_roundtrip_byte_identical_and_fn_identity(self):
        st = _story_module()
        # 相①：archive_story -> read_story_file -> story_text 往返逐字节不变。
        with tempfile.TemporaryDirectory(prefix="sdf_a6_") as tmp:
            rec = st.archive_story(tmp, self.CLEAN_BODY, title="公园散步", slug="garden",
                                   date="2026-12-05")
            readback = st.read_story_file(rec["path"])
            self.assertIsNotNone(readback, "SDF-A6 RED(前置): 干净篇读回失配。")
            self.assertEqual(
                readback["text"], self.CLEAN_BODY,
                "SDF-A6 RED: 无 fence 多段正文经 archive→read 往返被改动 —— 读侧/写侧 "
                "sanitize 误删或重排了孩子正文（空行/标点/引号须逐字节保留）。")
            payload = st.story_text(readback)
            self.assertEqual(
                payload["data"]["text"], self.CLEAN_BODY,
                "SDF-A6 RED: 无 fence 正文经 story_text 下发被改动（逐字节恒等负锚被破）。")

        # 相②：纯函数对无 fence 的 CRLF 正文须原样返回**同一对象**（不 splitlines/join
        # 重建——否则 CRLF->LF，原字节被抹；承重接缝 2 本体）。
        fn = getattr(st, STRIP_FN, None)
        if not callable(fn):
            self.fail(
                f"SDF-A6 RED: story.py 无 {STRIP_FN} 纯函数 —— 单源剥离函数未实现"
                "（FROZEN OFFLINE CONTRACT A 节）。")
        crlf_body = "第一段，孩子说：「你好」。\r\n\r\n第二段！\r\n"
        result = fn(crlf_body)
        self.assertIs(
            result, crlf_body,
            f"SDF-A6 RED: {STRIP_FN} 对无 fence 正文未原样返回同一对象 —— 发生了 "
            "splitlines/join 重建，换行原字节（CRLF/CR）被抹（CRLF→LF），孩子正文被改写。"
            "无 fence 命中时必须 `return text`。")
        self.assertIn(
            "\r\n", result,
            "SDF-A6 RED: CRLF 正文经 strip_fenced_blocks 后换行被归一（\\r\\n→\\n）。")


# =========================================================================== #
# SDF-A7 — 制品源锚                                                             #
# =========================================================================== #


class SdfPromptArtifactAcceptance(unittest.TestCase):
    """SDF-A7: faithful-organize.v1.md 含「不要输出 display 块 / 任何代码块」类字面。"""

    maxDiff = None

    # coverage: SDF-A7
    def test_sdf_a7_prompt_artifact_forbids_display_block(self):
        self.assertTrue(
            PROMPT_ARTIFACT.is_file(),
            "SDF-A7 RED(前置): faithful-organize.v1.md 制品缺席。")
        prompt = PROMPT_ARTIFACT.read_text(encoding="utf-8")
        # 「不要输出 display 块 / 任何代码块」类字面：不要输出 后紧接 display 或 代码块。
        m = re.search(r"不要输出.{0,40}(?:display|代码块)", prompt, re.S)
        self.assertIsNotNone(
            m,
            "SDF-A7 RED: 制品输出格式节缺「不要输出 display 块 / 任何代码块」类字面 —— "
            "软措施未落（制品种子：只输出标题行 + 正文）。")


if __name__ == "__main__":  # pragma: no cover — standalone unittest runner
    unittest.main()