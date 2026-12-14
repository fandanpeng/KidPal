"""Frozen acceptance tests — TaskPackage 261213-qqbot-ask-user-answer-bypass-patch
（rigor=lite / riskTier=medium / sourceType=regression）

本文件由包 **261213-qqbot-ask-user-answer-bypass-patch**（第二版契约）接手改写，
前序包 = **261213-qqbot-ask-user-question-patch**（第一版契约，已合并并上线）。文件名
保持不变；冻结信息见下。

冻结信息
  changeId : 261213-qqbot-ask-user-answer-bypass-patch
  前序包   : 261213-qqbot-ask-user-question-patch（第一处补丁，线上已应用）
  冻结日期 : 2026-12-13（acceptance-author 第二版）
  覆盖 AC  : QQB-A1 .. QQB-A10（plan §3 验收要点；live 段归主线程部署轮，不在本件）
  方案 SSOT: delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/plan.md
             （§2.1 三落点逐字形态 / §2.2 过期与清除 / §2.3 apply 三态与核验判定）
  写域     : 本件 = 本包唯一冻结验收写点；builder / fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

背景（plan §1.1 · 债务条目 TECH-261030）：第一处补丁只让提问文字送达家长；家长的
回答仍被 QQ 插件 2.0.3 的并发保护中间件（`concurrencyGuard`，`strategy: "merge"`）扣在
插件缓冲区约 120 秒，到不了网关，`claimPendingAgentQuestionAnswer` 因此不认领。第二处
补丁三落点：① 模块级映射 `kidPalAskUserPending`（scope:targetId → 过期时刻）；② 提问
放行投递时登记该会话键（过期 = 当前 + 180 秒）；③ 并发保护「忙」分支里对未过期登记的
非空文字消息立即放行（`await next(); return;`），不清空已有缓冲、不改并发保护状态。

===========================================================================
保真度申报（Fixture fidelity · 必读）
  本件的合成插件文件是**对线上插件代码摘录的转写**，**线上 dist/index.cjs 才是权威**。
  转写来源 = 本包目录 `delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/
  live-excerpts/` 下四件只读摘录（a 并发保护中间件全文 / b parseTarget / c 投递上下文
  构造 / d 投递回调尾部=第一版补丁后现状）。运行时逐字读取并拼接，缺件时**判失败（不
  静默跳过）**；文件名/路径见 `_EXCERPTS_DIR`。
  转写包装（不改变被引用的线上字节，只补最小外壳使其能被 node --check 解析）：
    · a 摘录在 `function drainQueue(){ ... if (!state)` 处被截断——追加最小收尾
      （`return;` / 一句 push / 闭 drainQueue / `return guard;` / 闭 concurrencyGuard）；
    · c 摘录是对象字面量中段——前置 `const route = resolveRoute({`，包进函数壳；
    · d 摘录当前是第一版补丁后形态——本件**不逐字嵌入 d**（否则基础夹具就成了「第一版
      在位」态），改用从 d 反推的原始四行块 / 第一版六行块两个常量（与第一版契约逐字
      一致），并对 d 做一次「含第一版六行块」的旁证断言。
  三个第二版插入块与三个锚点的逐字形态取自 plan §2.1，作为期望值常量（INSERT_A/B/C）。

===========================================================================
FROZEN INTERFACE CONTRACT（builder MUST implement；acceptance-author 定义）

落位目录 = server/deploy/261213-qqbot-ask-user-question-patch/，四件原地演进：
  · qqbot-ask-user-patch-declaration.json   声明工件（新增 patch_level）
  · apply_qqbot_ask_user_patch.py           三态识别 + 三落点插入 + 备份 + 语法检查 + 标记
  · rollback_qqbot_ask_user_patch.py        回滚（逻辑不变，仅改说明文字）
  · qqbot_patch_check.py                    两版覆盖的漂移核验

三个脚本只用 Python 标准库；脚本本体须 Python 3.6-safe（ECS 系统 python = 3.6.8）。
本测试文件本身在本机 Python 3.14 下运行。

---------------------------------------------------------------------------
声明工件 schema（必需顶层键；A1 断言）
  case / package / declared_version / original_sha256 / locate / marker / backup /
  applied_marker / rollback / _note 沿用第一版；新增：
  patch_level     整数，须 == 2
  package 须 == "@tencent-connect/openclaw-qqbot"；declared_version 须 == "2.0.3"；
  original_sha256 须 == 线上文件整文件哈希
    "a100027f6ad120f3b2e27cb14a73875684946c177b60a1eec88a6d20a4b047d3"（第一版口径
    维持不变，仍登记「原始文件」哈希；第一版整文件哈希不登记）。
  locate.glob 须含 "tencent-connect-openclaw-qqbot-*"；backup.pattern 沿用
    "index.cjs.bak-kidpal-qqbot-ask-user-*"；marker 沿用第一版标记串。
  不得含任何密钥字样（token / secret / password / passwd / api_key / apikey /
  access_key / private key / BEGIN RSA|OPENSSH|PRIVATE KEY）。

---------------------------------------------------------------------------
apply_qqbot_ask_user_patch.py 命令行（参数沿用第一版）
  --plugin-root DIR    插件定位根（默认 = 声明 locate.root）；必须恰好命中一个 index.cjs。
  --decl FILE          声明工件路径（默认 = 脚本同目录）。
  --applied-marker FILE已应用标记文件路径（默认 = 声明 applied_marker）。
  --expected-sha256 HEX 覆盖「期望的原始文件 sha256」（供离线副本比对）。
  --node-bin PATH      语法检查所调 node；以 .py 结尾者经当前解释器调起（注入桩）。
  --skip-syntax-check  显式跳过语法检查。
  --dry-run            只预检（定位 + 版本 + 状态识别 + 哈希 + 锚点），零写零备份零标记、
                       不写标记、不执行语法检查。
  执行顺序（plan §2.3；任一步失败即停，不留半成品）：
    ① 定位恰好一个（零/多 → 3）。
    ② 版本闸：package.json version == declared_version，否则 3、零写。
    ③ 状态识别（按文件内容，三种合法输入态）：
       · 第二版已在位（三个插入块各恰一次、第一版日志行恰一次）→ 打印 SKIP、0、零写零备份。
       · 第一版在位（第一版标记在场、第一版六行替换块恰一次、三个第二版插入块零次）→
         升级：先把六行块反向替换回四行块，整文件 sha256 必须等于 --expected-sha256
         （或声明 original_sha256），否则 3；通过后与全新应用合流。
       · 原始文件（无任何标记串、整文件 sha256 == 期望原始哈希）→ 全新应用：先做第一版
         块替换，再与升级路径合流。
       · 其余 → 3、零写零备份（打印识别到的事实）。
    ④ 锚点闸：在（已完成第一版替换的）内容里三个第二版锚点各恰一次，否则 3。
    ⑤ 备份：同目录 index.cjs.bak-kidpal-qqbot-ask-user-<UTC>，内容 = 执行前当前文件。
    ⑥ 三落点各逐字节精确替换一次；临时文件 + 原子替换；保留原权限。
    ⑦ 语法检查 `<node-bin> --check <file>`；失败 → 用备份还原 → 1（升级场景回到第一版）。
    ⑧ 写已应用标记：含 patch_level: 2、补丁后 sha256、UTC 时间、插件版本、备份路径。
  退出码：0 = 已应用 / 已达标 SKIP / dry-run 预检通过；1 = 语法检查失败并已还原；
          3 = 拒绝（定位不是恰好一个、版本不符、哈希或形态不符、锚点不是各恰一次）；
          2 = 脚本自身错误。

---------------------------------------------------------------------------
qqbot_patch_check.py 命令行
  覆盖定位根 = **--plugin-root**；覆盖已应用标记路径 = **--applied-marker**
  （另沿用 --decl / --expected-sha256）；--state-file FILE 状态件输出路径；
  --no-alerts 不写状态件。
  判定（plan §2.3）：第二版完整 → normal（0，状态件含 patch_level: 2）；
    原始文件且无已应用标记 → not_applied（0）；只含第一版 → drift（1）；
    标记全无但已应用标记存在 → drift（1，补丁丢失）；版本变化 / 文件缺失 / 定位多个
    → drift（1）；自身错误 → 2。状态件字段沿用第一版（checked_at / case / verdict /
    drift / reason …）。

---------------------------------------------------------------------------
rollback_qqbot_ask_user_patch.py 命令行
  --plugin-root / --decl / --applied-marker 同上；--backup FILE 指定备份；
  --dry-run 只打印意图、零写。非 dry-run：把备份还原到插件文件原位、删除已应用标记。

===========================================================================
三个第二版插入块（逐字；本件冻结期望值，禁改。行首缩进照 plan §2.1 核对）
  INSERT_A（顶格两行，插在 `function concurrencyGuard(options = {}) {` 之前）：
  INSERT_B（22/24/26 空格，追加在第一版日志行之后）：
  INSERT_C（8/10/12 空格，插在 `        if (urgentPredicate?.(ctx)) {` 之前）：
  —— 全文见下方 INSERT_A / INSERT_B / INSERT_C 常量，逐字节作为期望值。

行为测试法：从 apply 产物里按标记取出「打过补丁的并发保护函数」与「登记分支源码」，
放进最小替身环境用本机 node 真跑（替身提供 drainMergeBuffer 所需的最少依赖、记录
next 调用、可控制当前处理何时结束）。不另写一份逻辑。本机无 node → 判失败（不跳过）。

===========================================================================
强度申报（acceptance 条目 → 承载断言 → 性质档）：
  · QQB-A1 声明 schema / patch_level=2 / 线上哈希 / 零密钥      → test_qqb_a1_declaration_present_and_schema_v2 → 机制级
  · QQB-A2 全新应用逐字节 / dry-run 零写                        → test_qqb_a2_fresh_apply_byte_exact → 行为级（Python 真跑 + node --check）
  · QQB-A3 从第一版升级逐字节等价 / 备份=第一版 / 反向哈希拒绝  → test_qqb_a3_upgrade_from_v1 → 行为级（真跑）
  · QQB-A4 放行分支六种情形                                     → test_qqb_a4_bypass_branch_behavior → 行为级（node 真跑 apply 产物切片）
  · QQB-A5 登记分支（会话键 / 180 秒 / 容错）                    → test_qqb_a5_registration_branch_behavior → 行为级（node 真跑 apply 产物切片）
  · QQB-A6 第二版在位二次幂等                                    → test_qqb_a6_second_apply_idempotent → 行为级（真跑）
  · QQB-A7 拒绝路径（版本 / 哈希 / 锚点形态）                    → test_qqb_a7_refusal_paths → 行为级（真跑）
  · QQB-A8 语法失败自动还原（全新→原始 / 升级→第一版）           → test_qqb_a8_syntax_fail_restores → 行为级（真跑）
  · QQB-A9 回滚（dry-run 零写 / 正式还原+删标记 / --backup）     → test_qqb_a9_rollback → 行为级（真跑）
  · QQB-A10 核验六态 + 接线（manifest/verify-deploy/无网络合成） → test_qqb_a10_check_verdicts_and_wiring → 行为级（真跑）+ 源锚
缺口（承载强度 < 契约处逐条）：
  1. offline 只证脚本对临时副本的行为与制品静态形状；ECS 真实文件上的 apply / 网关重启
     后照常加载 = 线上观测项（human 部署轮，本 Pod 不自行上 ECS）。
  2. QQB-A4/A5 的行为测试跑的是「apply 产物切片 + 替身依赖」，非完整插件进程；`parseTarget`
     在投递回调处的可见性、群聊键与并发保护键同形（无日志旁证）属仅按代码阅读成立的
     行为等价假设——已在 plan §1/§6 显式登记，本件不把该假设当既有事实，只钉替身内的行为。
  3. 报错文案措辞 plan 未逐字钉；本件只钉退出码 + 文件/状态副作用 + 关键语义词（如「第一版」）。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \\
      acceptance/test_261213_qqbot_ask_user_question_patch.acceptance.py
  （standalone: python 本文件）

RED 基线（冻结时点 2026-12-13，builder 未动工）：声明无 patch_level、apply / 核验仍为
第一版、无三落点插入 → QQB-A1..A10 设计态红（断言失败，非收集错误）。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import yaml  # noqa: F401
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"
WORKBENCH = DEPLOY / "261213-qqbot-ask-user-question-patch"
DECL_PATH = WORKBENCH / "qqbot-ask-user-patch-declaration.json"
APPLY_SCRIPT = WORKBENCH / "apply_qqbot_ask_user_patch.py"
ROLLBACK_SCRIPT = WORKBENCH / "rollback_qqbot_ask_user_patch.py"
CHECK_SCRIPT = WORKBENCH / "qqbot_patch_check.py"
MANIFEST_YAML = DEPLOY / "manifest.yaml"
VERIFY_SH = DEPLOY / "verify-deploy.sh"
_EXCERPTS_DIR = (REPO_ROOT / "delivery" / "taskpackages"
                 / "261213-qqbot-ask-user-answer-bypass-patch" / "live-excerpts")

WORKBENCH_TOKEN = "261213-qqbot-ask-user-question-patch"
LIVE_DST_PREFIX = "/opt/kidpal/openclaw-patch/" + WORKBENCH_TOKEN + "/"
PLUGIN_PACKAGE = "@tencent-connect/openclaw-qqbot"
PLUGIN_DIRNAME = "tencent-connect-openclaw-qqbot-a7ec020d86"
DECLARED_VERSION = "2.0.3"
DECLARED_PATCH_LEVEL = 2
# 线上原始 dist/index.cjs 整文件哈希（第一版口径，声明须维持此值）。
ONLINE_SHA256 = "a100027f6ad120f3b2e27cb14a73875684946c177b60a1eec88a6d20a4b047d3"

V1_MARKER = "[KidPal] ask-user question passthrough"
V2_MARKER = "[KidPal] answer bypass"
BACKUP_GLOB_DEFAULT = "index.cjs.bak-kidpal-qqbot-ask-user-*"

# 第一版代码块（线上第 13439–13442 / 第一版补丁后形态；20/22 空格缩进，禁改）。
ORIGINAL_BLOCK = (
    '                    if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
PATCHED_BLOCK = (
    '                    if (kind === "tool" && payload?.channelData?.askUser) {\n'
    '                      dlog?.info("[KidPal] ask-user question passthrough textLen=" + text.length);\n'
    '                    } else if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
# 第一版日志行（落点 B 锚点；22 空格缩进）。
LOG_LINE = ('                      dlog?.info('
            '"[KidPal] ask-user question passthrough textLen=" + text.length);')

# ---- 第二版三落点逐字期望值（plan §2.1，禁改） ----
INSERT_A = (
    '/* [KidPal] answer bypass (TECH-261030): scope:targetId → 过期时刻；'
    '提问发出时登记，并发保护据此放行'
    '家长的回答 */\n'
    'const kidPalAskUserPending = new Map();\n'
)
INSERT_B = (
    '                      try {\n'
    '                        const kidPalAnswerTarget = parseTarget(deliverCtx.qualifiedTarget);\n'
    '                        if (kidPalAnswerTarget) {\n'
    '                          kidPalAskUserPending.set(kidPalAnswerTarget.scope + ":" + '
    'kidPalAnswerTarget.targetId, Date.now() + 180000);\n'
    '                          dlog?.info("[KidPal] answer bypass armed: " + '
    'kidPalAnswerTarget.scope + ":" + kidPalAnswerTarget.targetId);\n'
    '                        }\n'
    '                      } catch (kidPalAnswerError) {\n'
    '                        dlog?.warn?.("[KidPal] answer bypass arm failed: " + '
    'String(kidPalAnswerError));\n'
    '                      }\n'
)
INSERT_C = (
    '        if ((ctx.message.content ?? "").trim() !== "" && '
    'kidPalAskUserPending.has(key)) {\n'
    '          const kidPalAnswerExpireAt = kidPalAskUserPending.get(key);\n'
    '          kidPalAskUserPending.delete(key);\n'
    '          if (kidPalAnswerExpireAt > Date.now()) {\n'
    '            ctx.log.info?.("[KidPal] answer bypass for " + key);\n'
    '            await next();\n'
    '            return;\n'
    '          }\n'
    '        }\n'
)
# 三个第二版锚点（逐字；含落点 A 的前导换行，钉「顶格 / 模块作用域」）。
ANCHOR_A = "\nfunction concurrencyGuard(options = {}) {"
ANCHOR_B = LOG_LINE                       # 第一版日志行（22 空格）
ANCHOR_C = "        if (urgentPredicate?.(ctx)) {"

# fixture 区域标记（提取 apply 产物切片用；在补丁区内侧，须逐字节不被改动）。
_KG_BEGIN = "// __KG_BEGIN__"
_KG_END = "// __KG_END__"
_PT_BEGIN = "// __PT_BEGIN__"
_PT_END = "// __PT_END__"
_REG_BEGIN = "// __REG_BEGIN__"
_REG_END = "// __REG_END__"

SECRET_TOKENS = (
    "token", "secret", "password", "passwd", "api_key", "apikey",
    "access_key", "private key", "BEGIN RSA", "BEGIN OPENSSH", "BEGIN PRIVATE KEY",
)
NETWORK_SYNTH_TOKENS = (
    "tts_probe", "Communicate", "import edge_tts", "edge_tts.Communicate",
    "synthesize", "stream()",
)

NODE_EXE = shutil.which("node")


# --------------------------------------------------------------------------- #
# helpers · 通用
# --------------------------------------------------------------------------- #

def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _load_json(path: Path):
    txt = _read_text(path)
    if not txt:
        return None, f"{path} 缺失或为空"
    try:
        return json.loads(txt), None
    except ValueError as e:  # noqa: BLE001
        return None, f"{path} 非法 JSON: {e!r}"


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _run_py(script: Path, args, timeout: int = 180):
    """用当前解释器真跑 python 脚本；脚本缺失 → rc 127（= 设计态红，不 crash）。"""
    if not script.is_file():
        return 127, "", f"{script} 不在位（冻结契约工件缺失）"
    proc = subprocess.run(
        [sys.executable, str(script), *[str(a) for a in args]],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout,
    )
    return proc.returncode, proc.stdout, proc.stderr


def _run_node(args, timeout: int = 120):
    proc = subprocess.run([NODE_EXE, *[str(a) for a in args]],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def _require_decl() -> dict:
    if not DECL_PATH.is_file():
        raise AssertionError(f"QQB RED: 声明工件不在位 —— 冻结契约要求 {DECL_PATH}。")
    decl, err = _load_json(DECL_PATH)
    if decl is None:
        raise AssertionError(f"QQB RED: 声明工件不可解析 —— {err}。")
    if not isinstance(decl, dict):
        raise AssertionError("QQB RED: 声明工件顶层必须是 JSON object。")
    return decl


def _backup_pattern(decl: dict) -> str:
    backup = decl.get("backup")
    pattern = backup.get("pattern") if isinstance(backup, dict) else None
    return pattern if isinstance(pattern, str) and pattern.strip() else BACKUP_GLOB_DEFAULT


def _write_stub(path: Path, body: str) -> Path:
    path.write_text(body, encoding="utf-8")
    try:
        os.chmod(path, 0o755)
    except OSError:
        pass
    return path


def _ok_node_stub(root: Path) -> Path:
    return _write_stub(root / "node_ok.py",
                       "#!/usr/bin/env python3\nimport sys\nsys.exit(0)\n")


def _fail_node_stub(root: Path) -> Path:
    return _write_stub(
        root / "node_fail.py",
        "#!/usr/bin/env python3\nimport sys\n"
        "sys.stderr.write('stub node --check forced failure\\n')\nsys.exit(1)\n")


def _write_plugin(projects: Path, dirname: str, version: str, index_text: str) -> Path:
    pkg = Path(projects) / dirname / "node_modules" / "@tencent-connect" / "openclaw-qqbot"
    (pkg / "dist").mkdir(parents=True, exist_ok=True)
    (pkg / "package.json").write_bytes(
        json.dumps({"name": PLUGIN_PACKAGE, "version": version},
                   ensure_ascii=False).encode("utf-8"))
    index = pkg / "dist" / "index.cjs"
    index.write_bytes(index_text.encode("utf-8"))
    return index


def _dist_dir(index: Path) -> Path:
    return Path(index).parent


def _backups(index: Path, pattern: str):
    return sorted(_dist_dir(index).glob(pattern))


def _apply_args(projects, decl, marker_path, node, expected, dry_run=False):
    args = [
        "--plugin-root", str(projects),
        "--decl", str(decl),
        "--applied-marker", str(marker_path),
        "--expected-sha256", expected,
    ]
    if node is not None:
        args += ["--node-bin", str(node)]
    if dry_run:
        args += ["--dry-run"]
    return args


def _check_args(projects, decl, marker_path, state_file, expected, no_alerts=False):
    args = [
        "--plugin-root", str(projects),
        "--decl", str(decl),
        "--applied-marker", str(marker_path),
        "--expected-sha256", expected,
        "--state-file", str(state_file),
    ]
    if no_alerts:
        args += ["--no-alerts"]
    return args


def _load_state(state_file: Path):
    if not state_file.is_file():
        return None
    try:
        return json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# --------------------------------------------------------------------------- #
# fixture · 读取线上摘录并转写为可编译的合成插件文件
# --------------------------------------------------------------------------- #

def _load_excerpt(name: str) -> str:
    p = _EXCERPTS_DIR / name
    if not p.is_file():
        raise AssertionError(
            f"QQB fixture: 线上代码摘录缺失 —— {p}。本件的合成插件文件由该目录四段摘录"
            "转写而来（见文件头「保真度申报」），缺件不能静默跳过。")
    # 统一为 LF（避免 Windows 检出 CRLF 影响逐字节断言）。
    return p.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


_A_COMPLETION = (
    '      return;\n'
    '    state.queue.push({ run: () => {} });\n'
    '  }\n'
    '  return guard;\n'
    '}\n'
)
_REGEXES = (
    'const OPENID_HEX_RE = /^[0-9a-f]{32}$/i;\n'
    'const OPENID_UUID_RE = '
    '/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;\n'
)
_HEADER = ('"use strict";\n'
           '// Synthetic acceptance fixture slice — transcription of live excerpts; '
           'NOT the online plugin file.\n')


def _deliver_shell(block: str) -> str:
    return (
        'async function __syntheticDeliver(kind, payload, text, deliverCtx, '
        'deliveredMediaUrls, dlog, forwardMediaUrls, deliverReply, '
        'filterDeliveredMedia, deliveredTexts, hasMedia) {\n'
        '  try {\n'
        '    if (kind === "final" && !hasMedia && text && deliveredTexts.has(text)) {\n'
        '      return;\n'
        '    }\n'
        '    ' + _REG_BEGIN + '\n'
        + block + '\n'
        '    ' + _REG_END + '\n'
        '    const filteredPayload = filterDeliveredMedia(payload, deliveredMediaUrls);\n'
        '    await deliverReply(filteredPayload, deliverCtx);\n'
        '    if (text) deliveredTexts.add(text);\n'
        '  } catch (err) {\n'
        '    dlog?.error("deliver error: " + '
        '(err instanceof Error ? err.message : String(err)));\n'
        '  }\n'
        '}\n'
    )


def _build_fixture_original() -> str:
    """合成插件文件（原始态）：四段摘录转写 + 最小外壳，含 ORIGINAL_BLOCK 恰一次、
    三个第二版锚点各恰一次、无任何 [KidPal] 标记串。"""
    exc_a = _load_excerpt("a-concurrency-guard.js.txt")
    exc_b = _load_excerpt("b-parse-target.js.txt")
    exc_c = _load_excerpt("c-deliver-ctx.js.txt")
    ctx_shell = (
        'function __syntheticDeliverCtx(account, envelope, resolveRoute, buildCtxPayload, '
        'assembled, msg, ctx, adapters, runtime2, cfg, log4, DeliverDebouncer, sendText, '
        'sendMedia2) {\n'
        '  const route = resolveRoute({\n'
        + exc_c +
        '  return deliverCtx;\n'
        '}\n'
    )
    return (
        _HEADER
        + _KG_BEGIN + '\n'
        + exc_a
        + _A_COMPLETION
        + _KG_END + '\n'
        + _REGEXES
        + _PT_BEGIN + '\n'
        + exc_b
        + _PT_END + '\n'
        + ctx_shell
        + _deliver_shell(ORIGINAL_BLOCK)
    )


def _build_fixture_v1() -> str:
    """第一版在位态：原始态把 ORIGINAL_BLOCK 换成 PATCHED_BLOCK（六行块），其余不变。"""
    raw = _build_fixture_original()
    if raw.count(ORIGINAL_BLOCK) != 1:
        raise AssertionError(
            "QQB fixture 自检失败：原始四行块在合成件里不是恰一次（构造 v1 态前置不成立）。")
    return raw.replace(ORIGINAL_BLOCK, PATCHED_BLOCK, 1)


def _build_final(original: str) -> str:
    """计算「原始态 → 第二版」的逐字节期望：第一版块替换 + 三落点插入。"""
    t = original
    assert t.count(ORIGINAL_BLOCK) == 1, "expected builder: original block != 1"
    t = t.replace(ORIGINAL_BLOCK, PATCHED_BLOCK, 1)
    assert t.count(ANCHOR_A) == 1, "expected builder: anchor A != 1"
    t = t.replace("function concurrencyGuard(options = {}) {\n",
                  INSERT_A + "function concurrencyGuard(options = {}) {\n", 1)
    assert t.count(LOG_LINE + "\n") == 1, "expected builder: log line != 1"
    t = t.replace(LOG_LINE + "\n", LOG_LINE + "\n" + INSERT_B, 1)
    assert t.count(ANCHOR_C + "\n") == 1, "expected builder: anchor C != 1"
    t = t.replace(ANCHOR_C + "\n", INSERT_C + ANCHOR_C + "\n", 1)
    return t


def _extract_region(text: str, begin_tok: str, end_tok: str) -> str:
    if begin_tok not in text or end_tok not in text:
        raise AssertionError(
            f"QQB 行为测试: apply 产物缺少区域标记 {begin_tok!r}/{end_tok!r} —— "
            "无法取出补丁后切片（apply 未产出第二版即为此）。")
    i = text.index(begin_tok) + len(begin_tok)
    j = text.index(end_tok, i)
    return text[i:j]


class QqbotAskUserAnswerBypassAcceptance(unittest.TestCase):
    """QQ 插件第二处补丁（offline；QQB-A1..A10）。"""

    maxDiff = None

    def _decl(self) -> dict:
        return _require_decl()

    def _apply_and_read_product(self, td: Path, fixture_text: str, expected: str,
                                node) -> str:
        """在 td 下写插件件、执行 apply、返回补丁后文件文本。"""
        projects = td / "projects"
        projects.mkdir()
        index = _write_plugin(projects, PLUGIN_DIRNAME, DECLARED_VERSION, fixture_text)
        marker = td / "applied.json"
        rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
            projects, DECL_PATH, marker, node, expected))
        self.assertEqual(
            rc, 0, f"QQB: 前置 apply rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
        return index.read_bytes().decode("utf-8")

    # ------------------------------------------------------------------ #
    # QQB-A1 · 声明工件在位 / schema / patch_level=2 / 线上哈希 / 零密钥
    # ------------------------------------------------------------------ #
    def test_qqb_a1_declaration_present_and_schema_v2(self):
        """coverage: QQB-A1 — 声明在位 + JSON 可解析 + 必需键齐（含新增 patch_level）+
        patch_level == 2 + package/version/哈希钉线上值 + rollback.script 在位 +
        不含任何密钥字样。"""
        tag = "QQB-A1"
        decl = self._decl()
        required = ("case", "package", "declared_version", "original_sha256", "locate",
                    "marker", "backup", "applied_marker", "rollback", "_note", "patch_level")
        for key in required:
            self.assertIn(
                key, decl,
                f"{tag} RED: 声明工件缺必需顶层键 {key!r} —— 第二版 schema = {required}。")
        for key in ("case", "package", "declared_version", "marker", "applied_marker", "_note"):
            self.assertTrue(
                isinstance(decl.get(key), str) and decl.get(key, "").strip(),
                f"{tag} RED: 声明 {key!r} 必须是非空字符串。")
        self.assertEqual(
            decl.get("package"), PLUGIN_PACKAGE,
            f"{tag} RED: package = {decl.get('package')!r}，须 == {PLUGIN_PACKAGE!r}。")
        self.assertEqual(
            decl.get("declared_version"), DECLARED_VERSION,
            f"{tag} RED: declared_version = {decl.get('declared_version')!r}，"
            f"须 == {DECLARED_VERSION!r}。")
        level = decl.get("patch_level")
        self.assertIsInstance(
            level, int,
            f"{tag} RED: patch_level 必须是整数 2，实得 {level!r}（第二版须登记 patch_level）。")
        self.assertEqual(
            level, DECLARED_PATCH_LEVEL,
            f"{tag} RED: patch_level = {level!r}，须 == {DECLARED_PATCH_LEVEL}。")
        sha = decl.get("original_sha256")
        self.assertRegex(
            sha or "", r"^[0-9a-f]{64}$",
            f"{tag} RED: original_sha256 须为 64 位小写十六进制，实得 {sha!r}。")
        self.assertEqual(
            sha, ONLINE_SHA256,
            f"{tag} RED: original_sha256 = {sha!r}，须 == 线上原始文件整文件哈希 "
            f"{ONLINE_SHA256!r}（第一版口径维持，否则版本闸比错文件）。")
        self.assertEqual(
            decl.get("marker"), V1_MARKER,
            f"{tag} RED: marker = {decl.get('marker')!r}，须沿用第一版标记串 {V1_MARKER!r}。")

        locate = decl.get("locate")
        self.assertIsInstance(locate, dict, f"{tag} RED: locate 必须是 object。")
        self.assertTrue(
            isinstance(locate.get("root"), str) and locate.get("root", "").strip(),
            f"{tag} RED: locate.root 必须是非空字符串。")
        self.assertIn(
            "tencent-connect-openclaw-qqbot-*", locate.get("glob", ""),
            f"{tag} RED: locate.glob 未按 'tencent-connect-openclaw-qqbot-*' 定位。")

        backup = decl.get("backup")
        self.assertIsInstance(backup, dict, f"{tag} RED: backup 必须是 object。")
        self.assertTrue(
            isinstance(backup.get("pattern"), str) and "bak" in backup.get("pattern", ""),
            f"{tag} RED: backup.pattern 必须是含 'bak' 的字符串。")

        rollback = decl.get("rollback")
        self.assertIsInstance(rollback, dict, f"{tag} RED: rollback 必须是 object。")
        script = rollback.get("script")
        self.assertTrue(
            isinstance(script, str) and script.strip() and (WORKBENCH / script).is_file(),
            f"{tag} RED: rollback.script = {script!r} 不在落位目录 {WORKBENCH}。")

        decl_text = _read_text(DECL_PATH).lower()
        leaked = [t for t in SECRET_TOKENS if t.lower() in decl_text]
        self.assertEqual(
            leaked, [], f"{tag} RED: 声明工件出现密钥字样 {leaked}。")

    # ------------------------------------------------------------------ #
    # QQB-A2 · 全新应用逐字节 / dry-run 零写
    # ------------------------------------------------------------------ #
    def test_qqb_a2_fresh_apply_byte_exact(self):
        """coverage: QQB-A2 — 对原始态副本执行 apply 后产物 == 原始态依次「第一版块替换
        + 三落点插入」的逐字节结果；原始四行块零次、三个第二版插入块各恰一次、第一版
        日志行恰一次；把第二版登记块从产物中摘除后第一版六行替换块恰一次（证明第一版替换
        仍在位、只是被登记块从中间劈开）；三落点之外逐字节不变（由整文件等值承载）。
        另：--dry-run 预检通过且零写零备份零标记。"""
        tag = "QQB-A2"
        self._decl()
        original = _build_fixture_original()
        expected = _build_final(original)
        # 保真旁证：第一版六行块确实来自线上 d 摘录。
        self.assertEqual(
            _load_excerpt("d-deliver-branch-live-v1.js.txt").count(PATCHED_BLOCK), 1,
            f"{tag}(fixture): 线上 d 摘录未含第一版六行块恰一次 —— 转写依据失真。")
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a2-stub-")))
        expected_hash = _sha256_bytes(original.encode("utf-8"))

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            marker = td / "applied.json"
            pattern = BACKUP_GLOB_DEFAULT

            # dry-run 预检：通过、零写、零备份、零标记
            rc0, out0, err0 = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, marker, ok_node, expected_hash, dry_run=True))
            self.assertEqual(
                rc0, 0, f"{tag} RED: --dry-run rc={rc0}（应 0）。stdout={out0!r} stderr={err0!r}")
            self.assertEqual(index.read_bytes(), original.encode("utf-8"),
                             f"{tag} RED: --dry-run 改写了文件（预检须零写）。")
            self.assertEqual(_backups(index, pattern), [],
                             f"{tag} RED: --dry-run 建了备份（预检须零备份）。")
            self.assertFalse(marker.exists(), f"{tag} RED: --dry-run 写了已应用标记。")

            # 正式 apply
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, marker, ok_node, expected_hash))
            self.assertEqual(
                rc, 0, f"{tag} RED: apply rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
            got_bytes = index.read_bytes()
            self.assertEqual(
                got_bytes, expected.encode("utf-8"),
                f"{tag} RED: apply 产物 != 原始态依次「第一版块替换 + 三落点插入」的逐字节"
                "结果 —— 三落点之外须逐字节不变。")
            got = got_bytes.decode("utf-8")
            self.assertEqual(got.count(ORIGINAL_BLOCK), 0,
                             f"{tag} RED: 补丁后原始四行块仍出现 {got.count(ORIGINAL_BLOCK)} 次（须 0）。")
            self.assertEqual(got.count(INSERT_A), 1,
                             f"{tag} RED: 落点 A 插入块出现 {got.count(INSERT_A)} 次（须恰 1）。")
            self.assertEqual(got.count(INSERT_B), 1,
                             f"{tag} RED: 落点 B 插入块出现 {got.count(INSERT_B)} 次（须恰 1）。")
            self.assertEqual(got.count(INSERT_C), 1,
                             f"{tag} RED: 落点 C 插入块出现 {got.count(INSERT_C)} 次（须恰 1）。")
            self.assertEqual(got.count(LOG_LINE), 1,
                             f"{tag} RED: 第一版日志行出现 {got.count(LOG_LINE)} 次（须恰 1）。")
            self.assertEqual(
                got.replace(INSERT_B, "").count(PATCHED_BLOCK), 1,
                f"{tag} RED: 摘除落点 B 登记块后第一版六行替换块不是恰一次（须 1）—— 第一版"
                "替换必须仍在位、只是被登记块从中间劈开。")
            self.assertTrue(_backups(index, pattern),
                            f"{tag} RED: apply 未建匹配 backup.pattern 的备份。")
            self.assertTrue(marker.is_file(), f"{tag} RED: apply 未写已应用标记。")

            # 产物对 node 合法（真 node --check）
            if NODE_EXE:
                nrc, nout, nerr = _run_node(["--check", str(index)])
                self.assertEqual(
                    nrc, 0, f"{tag} RED: 补丁后文件未通过 node --check。stderr={nerr!r}")

    # ------------------------------------------------------------------ #
    # QQB-A3 · 从第一版升级
    # ------------------------------------------------------------------ #
    def test_qqb_a3_upgrade_from_v1(self):
        """coverage: QQB-A3 — (1) 原始态全新应用产物 == (2) 第一版态升级应用产物，
        且都 == 逐字节期望；(2) 的备份内容 == 执行前的第一版文件；(3) 第一版形态但
        反向替换（六行块→四行块）后整文件哈希 != 期望原始哈希 → 拒绝 exit 3、零写零备份。"""
        tag = "QQB-A3"
        self._decl()
        original = _build_fixture_original()
        v1 = _build_fixture_v1()
        expected = _build_final(original)
        expected_hash = _sha256_bytes(original.encode("utf-8"))
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a3-stub-")))

        # (1) 全新应用
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            fresh = self._apply_and_read_product(td, original, expected_hash, ok_node)
        self.assertEqual(fresh, expected,
                         f"{tag} RED: 全新应用产物 != 逐字节期望。")

        # (2) 从第一版升级
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, v1)
            marker = td / "applied.json"
            self.assertNotEqual(_sha256_bytes(index.read_bytes()), expected_hash,
                                f"{tag}(fixture): 第一版态哈希不应等于原始哈希。")
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, ok_node, expected_hash))
            self.assertEqual(
                rc, 0, f"{tag}(升级) RED: rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
            up = index.read_bytes().decode("utf-8")
            self.assertEqual(
                up, expected, f"{tag}(升级) RED: 升级产物 != 全新应用逐字节期望。")
            backups = _backups(index, BACKUP_GLOB_DEFAULT)
            self.assertTrue(backups, f"{tag}(升级) RED: 升级未建备份。")
            self.assertEqual(
                backups[-1].read_bytes(), v1.encode("utf-8"),
                f"{tag}(升级) RED: 升级备份内容 != 执行前的第一版文件。")
            self.assertTrue(marker.is_file(), f"{tag}(升级) RED: 升级未写已应用标记。")

        # (3) 第一版形态但反向替换哈希不符 → 拒绝
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            drifted = v1 + "\n// drift\n"
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, drifted)
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, ok_node, expected_hash))
            self.assertEqual(
                rc, 3,
                f"{tag}(反向哈希不符) RED: rc={rc}（应 3 = 拒绝）。stdout={out!r} stderr={err!r}")
            self.assertEqual(index.read_bytes(), drifted.encode("utf-8"),
                             f"{tag}(反向哈希不符) RED: 被拒后改写了文件。")
            self.assertEqual(_backups(index, BACKUP_GLOB_DEFAULT), [],
                             f"{tag}(反向哈希不符) RED: 被拒后仍建了备份。")
            self.assertFalse(marker.exists(),
                             f"{tag}(反向哈希不符) RED: 被拒后仍写了已应用标记。")

    # ------------------------------------------------------------------ #
    # QQB-A4 · 放行分支的行为（node 真跑 apply 产物切片）
    # ------------------------------------------------------------------ #
    def test_qqb_a4_bypass_branch_behavior(self):
        """coverage: QQB-A4 — 从 apply 产物取出补丁后的并发保护函数，替身环境中 node 真跑：
        A) 未过期登记 + 文字消息 → next 立即被调用、不清空已有缓冲且已缓冲消息随后仍被放出；
        B) 无登记 → 照常缓冲；C) 有登记 + 空内容（非文字）→ 照常缓冲、登记不被消费；
        D) 登记已过期 → 照常缓冲、过期记录被清除；E) 登记消费后 → 下一条文字消息恢复缓冲；
        F) 会话不忙 → 走非忙路径、登记不被触碰。"""
        tag = "QQB-A4"
        if not NODE_EXE:
            self.fail(f"{tag} RED(infra): 本机无 node —— 放行分支行为执行需要 node，不得静默跳过。")
        self._decl()
        original = _build_fixture_original()
        expected_hash = _sha256_bytes(original.encode("utf-8"))
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a4-stub-")))
        with tempfile.TemporaryDirectory() as td:
            product = self._apply_and_read_product(Path(td), original, expected_hash, ok_node)
        # 前置：第二版三落点必须在产物里（否则是 apply 未升级 → 直接红）。
        self.assertIn(INSERT_A, product,
                      f"{tag} RED: apply 产物缺落点 A 声明块（第二版插入未做）。")
        self.assertEqual(product.count(INSERT_C), 1,
                         f"{tag} RED: apply 产物落点 C 放行块不是恰一次。")
        kg = _extract_region(product, _KG_BEGIN, _KG_END)
        self.assertIn("const kidPalAskUserPending = new Map();", kg,
                      f"{tag} RED: 补丁后并发保护切片缺模块级映射声明。")

        harness = (
            '"use strict";\n'
            'const defaultMerge = (buffered) => buffered[buffered.length - 1];\n'
            + kg +
            'function defer(){ let resolve; const promise = new Promise(r => { resolve = r; });'
            ' return { promise: promise, resolve: resolve }; }\n'
            'function makeCtx(content, mid, key){ const p = key.split(":");'
            ' return { message: { replyTarget: { scope: p[0], targetId: p.slice(1).join(":") },'
            ' content: content, messageId: mid }, log: { debug(){}, warn(){}, info(){} },'
            ' stop(){}, abort(){}, signal: {} }; }\n'
            'function newGuard(){ const ev = { dispatched: [], merged: [] };'
            ' const guard = concurrencyGuard({ strategy: "merge", maxQueue: 50,'
            ' onMerge: (buf) => { ev.merged.push(buf.map(c => c.message.messageId));'
            ' return buf[buf.length - 1]; },'
            ' onDispatch: async (survivor) => { ev.dispatched.push(survivor.message.messageId); },'
            ' urgentPredicate: () => false }); return { guard: guard, ev: ev }; }\n'
            'async function main(){\n'
            '  const out = {};\n'
            # A: 未过期登记 + 文字 → 立即放行，不清空缓冲，随后放出
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer();'
            ' const n2 = [], n3 = [];\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => d1.promise);\n'
            '    const p2 = g.guard(makeCtx("buffered", "m2", "c2c:U"), async () => { n2.push("m2"); });\n'
            '    kidPalAskUserPending.set("c2c:U", Date.now() + 180000);\n'
            '    const p3 = g.guard(makeCtx("the answer", "m3", "c2c:U"), async () => { n3.push("m3"); });'
            ' await p3;\n'
            '    const bypassImmediate = n3.slice(); const dispatchedBefore = g.ev.dispatched.slice();\n'
            '    d1.resolve(); await p1; await p2;\n'
            '    out.A = { bypassImmediate: bypassImmediate, dispatchedBefore: dispatchedBefore,'
            ' dispatchedAfter: g.ev.dispatched.slice(), n2: n2,'
            ' mapHas: kidPalAskUserPending.has("c2c:U") }; }\n'
            # B: 无登记 → 照常缓冲
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer(); const n2 = [];\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => d1.promise);\n'
            '    const p2 = g.guard(makeCtx("plain", "m2", "c2c:U"), async () => { n2.push("m2"); });\n'
            '    const before = n2.slice(); const beforeDisp = g.ev.dispatched.slice();\n'
            '    d1.resolve(); await p1; await p2;\n'
            '    out.B = { before: before, beforeDisp: beforeDisp, dispatched: g.ev.dispatched.slice() }; }\n'
            # C: 有登记 + 空内容 → 缓冲，登记不被消费
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer(); const n3 = [];\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => d1.promise);\n'
            '    kidPalAskUserPending.set("c2c:U", Date.now() + 180000);\n'
            '    const p3 = g.guard(makeCtx("", "m3", "c2c:U"), async () => { n3.push("m3"); });\n'
            '    const keyStill = kidPalAskUserPending.has("c2c:U"); const n3Before = n3.slice();\n'
            '    d1.resolve(); await p1; await p3;\n'
            '    out.C = { keyStill: keyStill, n3Before: n3Before, dispatched: g.ev.dispatched.slice() }; }\n'
            # D: 登记已过期 → 缓冲，记录被清除
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer(); const n3 = [];\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => d1.promise);\n'
            '    kidPalAskUserPending.set("c2c:U", Date.now() - 5000);\n'
            '    const p3 = g.guard(makeCtx("late", "m3", "c2c:U"), async () => { n3.push("m3"); });\n'
            '    const keyAfter = kidPalAskUserPending.has("c2c:U"); const n3Before = n3.slice();\n'
            '    d1.resolve(); await p1; await p3;\n'
            '    out.D = { keyAfter: keyAfter, n3Before: n3Before, dispatched: g.ev.dispatched.slice() }; }\n'
            # E: 消费后 → 下一条文字恢复缓冲
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer();'
            ' const n3 = [], n4 = [];\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => d1.promise);\n'
            '    kidPalAskUserPending.set("c2c:U", Date.now() + 180000);\n'
            '    const p3 = g.guard(makeCtx("answer", "m3", "c2c:U"), async () => { n3.push("m3"); });'
            ' await p3;\n'
            '    const consumed = !kidPalAskUserPending.has("c2c:U");\n'
            '    const p4 = g.guard(makeCtx("follow", "m4", "c2c:U"), async () => { n4.push("m4"); });\n'
            '    const n4Before = n4.slice();\n'
            '    d1.resolve(); await p1; await p4;\n'
            '    out.E = { consumed: consumed, n3: n3, n4Before: n4Before,'
            ' dispatched: g.ev.dispatched.slice() }; }\n'
            # F: 会话不忙 → 登记不被触碰
            '  { kidPalAskUserPending.clear(); const g = newGuard(); const d1 = defer(); const n1 = [];\n'
            '    kidPalAskUserPending.set("c2c:U", Date.now() + 180000);\n'
            '    const p1 = g.guard(makeCtx("first", "m1", "c2c:U"), async () => { n1.push("m1");'
            ' return d1.promise; });\n'
            '    const keyStill = kidPalAskUserPending.has("c2c:U"); const nextCalled = n1.slice();\n'
            '    d1.resolve(); await p1;\n'
            '    out.F = { keyStill: keyStill, nextCalled: nextCalled }; }\n'
            '  process.stdout.write(JSON.stringify(out));\n'
            '}\n'
            'main().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });\n'
        )
        with tempfile.TemporaryDirectory() as td:
            mod = Path(td) / "guard_probe.js"
            mod.write_bytes(harness.encode("utf-8"))
            rc, out, err = _run_node([str(mod)])
            self.assertEqual(
                rc, 0, f"{tag} RED: 补丁后并发保护切片执行失败 rc={rc}。"
                       f"stdout={out!r} stderr={err!r}")
            data = json.loads(out)

        a = data["A"]
        self.assertEqual(a["bypassImmediate"], ["m3"],
                         f"{tag}(A) RED: 未过期登记 + 文字消息未立即调用 next。{a!r}")
        self.assertEqual(a["dispatchedBefore"], [],
                         f"{tag}(A) RED: 放行前已缓冲消息被提前放出（不应）。{a!r}")
        self.assertEqual(a["dispatchedAfter"], ["m2"],
                         f"{tag}(A) RED: 放行时清空了已有缓冲 / 已缓冲消息未被随后放出 —— "
                         f"期望 m2 在放行后经 drain 放出。{a!r}")
        self.assertFalse(a["mapHas"],
                         f"{tag}(A) RED: 放行后登记未被消费删除。{a!r}")

        b = data["B"]
        self.assertEqual(b["before"], [],
                         f"{tag}(B) RED: 无登记录文字消息被立即放行（应照常缓冲）。{b!r}")
        self.assertEqual(b["dispatched"], ["m2"],
                         f"{tag}(B) RED: 无登记的缓冲消息未被放出。{b!r}")

        c = data["C"]
        self.assertTrue(c["keyStill"],
                        f"{tag}(C) RED: 非空内容判定失败——空内容消息消费了登记。{c!r}")
        self.assertEqual(c["n3Before"], [],
                         f"{tag}(C) RED: 空内容消息被放行（应照常缓冲）。{c!r}")
        self.assertEqual(c["dispatched"], ["m3"],
                         f"{tag}(C) RED: 空内容消息未被正常缓冲放出。{c!r}")

        d = data["D"]
        self.assertFalse(d["keyAfter"],
                         f"{tag}(D) RED: 过期登记未被清除。{d!r}")
        self.assertEqual(d["n3Before"], [],
                         f"{tag}(D) RED: 过期登记仍放行了消息（应照常缓冲）。{d!r}")
        self.assertEqual(d["dispatched"], ["m3"],
                         f"{tag}(D) RED: 过期登记的消息未被正常缓冲放出。{d!r}")

        e = data["E"]
        self.assertTrue(e["consumed"], f"{tag}(E) RED: 登记未被消费。{e!r}")
        self.assertEqual(e["n3"], ["m3"], f"{tag}(E) RED: 有效登记未放行首条文字消息。{e!r}")
        self.assertEqual(e["n4Before"], [],
                         f"{tag}(E) RED: 登记消费后同会话文字消息未恢复缓冲。{e!r}")
        self.assertEqual(e["dispatched"], ["m4"],
                         f"{tag}(E) RED: 消费后的缓冲消息未被放出。{e!r}")

        f = data["F"]
        self.assertTrue(f["keyStill"],
                        f"{tag}(F) RED: 会话不忙时登记被触碰（应原样保留）。{f!r}")
        self.assertEqual(f["nextCalled"], ["m1"],
                         f"{tag}(F) RED: 非忙路径未调用 next。{f!r}")

    # ------------------------------------------------------------------ #
    # QQB-A5 · 登记分支的行为（node 真跑 apply 产物切片）
    # ------------------------------------------------------------------ #
    def test_qqb_a5_registration_branch_behavior(self):
        """coverage: QQB-A5 — 从 apply 产物取出补丁后的登记分支，node 真跑：带提问标记的
        工具消息投递后映射里出现对应会话键、过期时刻约为当前 + 180 秒；私聊
        （qqbot:c2c:<id>）算出 c2c:<id>、群聊（qqbot:group:<id>）算出 group:<id>，与并发
        保护的键 ${scope}:${targetId} 同形；parseTarget 抛错时投递不中断（降级为不登记）。"""
        tag = "QQB-A5"
        if not NODE_EXE:
            self.fail(f"{tag} RED(infra): 本机无 node —— 登记分支行为执行需要 node，不得静默跳过。")
        self._decl()
        original = _build_fixture_original()
        expected_hash = _sha256_bytes(original.encode("utf-8"))
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a5-stub-")))
        with tempfile.TemporaryDirectory() as td:
            product = self._apply_and_read_product(Path(td), original, expected_hash, ok_node)
        self.assertIn(INSERT_B, product,
                      f"{tag} RED: apply 产物缺落点 B 登记块（第二版插入未做）。")
        kg = _extract_region(product, _KG_BEGIN, _KG_END)
        pt = _extract_region(product, _PT_BEGIN, _PT_END)
        reg = _extract_region(product, _REG_BEGIN, _REG_END)

        harness = (
            '"use strict";\n'
            'const OPENID_HEX_RE = /^[0-9a-f]{32}$/i;\n'
            'const OPENID_UUID_RE = '
            '/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;\n'
            + kg + pt +
            'const deliveredMediaUrls = new Set();\n'
            'async function forwardMediaUrls(){ }\n'
            'async function armRegistration(kind, payload, text, deliverCtx, dlog){\n'
            + reg +
            '}\n'
            'function recorder(){ const logs = { info: [], warn: [], debug: [] };'
            ' return { logs: logs, info: function(m){ logs.info.push(String(m)); },'
            ' warn: function(m){ logs.warn.push(String(m)); },'
            ' debug: function(m){ logs.debug.push(String(m)); } }; }\n'
            'async function main(){\n'
            '  const out = {};\n'
            '  { kidPalAskUserPending.clear(); const dlog = recorder();'
            ' const t0 = Date.now();\n'
            '    await armRegistration("tool", { channelData: { askUser: true }, text: "Q?" },'
            ' "Q?", { qualifiedTarget: "qqbot:c2c:USER123" }, dlog);\n'
            '    const exp = kidPalAskUserPending.get("c2c:USER123");\n'
            '    out.isPrivate = { keys: Array.from(kidPalAskUserPending.keys()),'
            ' delta: (exp === undefined ? null : exp - Date.now()),'
            ' guardKey: ("c2c" + ":" + "USER123"),'
            ' info: dlog.logs.info.slice() }; }\n'
            '  { kidPalAskUserPending.clear(); const dlog = recorder();\n'
            '    await armRegistration("tool", { channelData: { askUser: true }, text: "G?" },'
            ' "G?", { qualifiedTarget: "qqbot:group:GID9" }, dlog);\n'
            '    const exp = kidPalAskUserPending.get("group:GID9");\n'
            '    out.isGroup = { keys: Array.from(kidPalAskUserPending.keys()),'
            ' delta: (exp === undefined ? null : exp - Date.now()),'
            ' guardKey: ("group" + ":" + "GID9") }; }\n'
            '  { kidPalAskUserPending.clear(); const dlog = recorder(); let threw = false;\n'
            '    try { await armRegistration("tool", { channelData: { askUser: true },'
            ' text: "X" }, "X", { qualifiedTarget: null }, dlog); }'
            ' catch (e) { threw = true; }\n'
            '    out.throws = { threw: threw, mapSize: kidPalAskUserPending.size,'
            ' warned: dlog.logs.warn.length > 0 }; }\n'
            '  process.stdout.write(JSON.stringify(out));\n'
            '}\n'
            'main().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });\n'
        )
        with tempfile.TemporaryDirectory() as td:
            mod = Path(td) / "reg_probe.js"
            mod.write_bytes(harness.encode("utf-8"))
            rc, out, err = _run_node([str(mod)])
            self.assertEqual(
                rc, 0, f"{tag} RED: 补丁后登记分支切片执行失败 rc={rc}。"
                       f"stdout={out!r} stderr={err!r}")
            data = json.loads(out)

        priv = data["isPrivate"]
        self.assertEqual(priv["keys"], ["c2c:USER123"],
                        f"{tag}(私聊) RED: 私聊目标投递后未登记 c2c:USER123。{priv!r}")
        self.assertEqual(priv["keys"], [priv["guardKey"]],
                        f"{tag}(私聊) RED: 登记会话键与并发保护的 ${'{scope}:{targetId}'} 不同形。"
                        f"{priv!r}")
        self.assertIsNotNone(priv["delta"], f"{tag}(私聊) RED: 未取到过期时刻。{priv!r}")
        self.assertTrue(
            175000 <= priv["delta"] <= 185000,
            f"{tag}(私聊) RED: 过期时刻不是约当前 + 180 秒（实得 +{priv['delta']}ms）。")
        self.assertTrue(
            any("passthrough" in s for s in priv["info"]),
            f"{tag}(私聊) RED: 提问放行投递未打 passthrough 日志。{priv!r}")

        grp = data["isGroup"]
        self.assertEqual(grp["keys"], ["group:GID9"],
                         f"{tag}(群聊) RED: 群聊目标投递后未登记 group:GID9。{grp!r}")
        self.assertEqual(grp["keys"], [grp["guardKey"]],
                         f"{tag}(群聊) RED: 群聊会话键与并发保护的 ${'{scope}:{targetId}'} 不同形。"
                         f"{grp!r}")
        self.assertIsNotNone(grp["delta"], f"{tag}(群聊) RED: 未取到过期时刻。{grp!r}")
        self.assertTrue(
            175000 <= grp["delta"] <= 185000,
            f"{tag}(群聊) RED: 过期时刻不是约当前 + 180 秒（实得 +{grp['delta']}ms）。")

        thr = data["throws"]
        self.assertFalse(thr["threw"],
                         f"{tag}(容错) RED: parseTarget 抛错中断了提问投递（应被 try/catch 兜住）。")
        self.assertEqual(thr["mapSize"], 0,
                         f"{tag}(容错) RED: parseTarget 抛错后仍写入了登记（应降级为不登记）。")
        self.assertTrue(thr["warned"],
                        f"{tag}(容错) RED: 登记失败未打 warn 日志。{thr!r}")

    # ------------------------------------------------------------------ #
    # QQB-A6 · 第二版在位二次幂等
    # ------------------------------------------------------------------ #
    def test_qqb_a6_second_apply_idempotent(self):
        """coverage: QQB-A6 — 首次 apply 成功（第二版在位、标记 patch_level=2）后第二次
        执行：退出码 0、文件逐字节不变、不新增备份、已应用标记含 patch_level=2 仍保留。"""
        tag = "QQB-A6"
        self._decl()
        original = _build_fixture_original()
        expected_hash = _sha256_bytes(original.encode("utf-8"))
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a6-stub-")))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            marker = td / "applied.json"
            args = _apply_args(projects, DECL_PATH, marker, ok_node, expected_hash)

            rc1, out1, err1 = _run_py(APPLY_SCRIPT, args)
            self.assertEqual(
                rc1, 0, f"{tag} RED: 首次 apply rc={rc1}（应 0）。stdout={out1!r} stderr={err1!r}")
            after_first = index.read_bytes()
            self.assertIn(INSERT_A, after_first.decode("utf-8"),
                          f"{tag} RED: 首次 apply 产物不含第二版落点 A。")
            backups_first = _backups(index, BACKUP_GLOB_DEFAULT)
            self.assertTrue(backups_first, f"{tag} RED: 首次 apply 未建备份。")
            applied, _ = _load_json(marker)
            self.assertIsInstance(applied, dict, f"{tag} RED: 首次 apply 未写可解析的已应用标记。")
            self.assertEqual(applied.get("patch_level"), DECLARED_PATCH_LEVEL,
                             f"{tag} RED: 已应用标记 patch_level={applied.get('patch_level')!r}"
                             f"（须 {DECLARED_PATCH_LEVEL}）。")

            rc2, out2, err2 = _run_py(APPLY_SCRIPT, args)
            self.assertEqual(
                rc2, 0, f"{tag} RED: 二次 apply rc={rc2}（幂等应 0）。stdout={out2!r} stderr={err2!r}")
            self.assertEqual(index.read_bytes(), after_first,
                             f"{tag} RED: 二次 apply 改动了已达标文件（非幂等）。")
            self.assertEqual(len(_backups(index, BACKUP_GLOB_DEFAULT)), len(backups_first),
                             f"{tag} RED: 二次 apply 又新建了备份（幂等应零新备份）。")
            applied2, _ = _load_json(marker)
            self.assertEqual(applied2.get("patch_level"), DECLARED_PATCH_LEVEL,
                             f"{tag} RED: 二次 apply 后标记 patch_level 丢失。")

    # ------------------------------------------------------------------ #
    # QQB-A7 · 拒绝路径
    # ------------------------------------------------------------------ #
    def test_qqb_a7_refusal_paths(self):
        """coverage: QQB-A7 — 四种拒绝，均 exit 3、文件不变、零备份、零标记：
        (a) 版本 != 2.0.3；(b) 原始文件哈希 != 期望；(c) 锚点零次（把 concurrencyGuard
        定义缩进使前导换行锚点不匹配）；(d) 锚点两次（末尾块注释里再放一份 urgent 锚点）。"""
        tag = "QQB-A7"
        self._decl()
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a7-stub-")))
        original = _build_fixture_original()

        def expect_refuse(fixture_text, version, expected_sha, label):
            with tempfile.TemporaryDirectory() as td:
                td = Path(td)
                proj = td / "projects"
                proj.mkdir()
                index = _write_plugin(proj, PLUGIN_DIRNAME, version, fixture_text)
                pristine = index.read_bytes()
                marker = td / "applied.json"
                rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                    proj, DECL_PATH, marker, ok_node, expected_sha))
                self.assertEqual(
                    rc, 3, f"{tag}({label}) RED: rc={rc}（应 3 = 拒绝）。"
                           f"stdout={out!r} stderr={err!r}")
                self.assertEqual(index.read_bytes(), pristine,
                                 f"{tag}({label}) RED: 被拒后仍改写了文件。")
                self.assertEqual(_backups(index, BACKUP_GLOB_DEFAULT), [],
                                 f"{tag}({label}) RED: 被拒后仍建了备份。")
                self.assertFalse(marker.exists(),
                                 f"{tag}({label}) RED: 被拒后仍写了已应用标记。")

        h_ok = _sha256_bytes(original.encode("utf-8"))
        # (a) 版本不符
        expect_refuse(original, "2.0.4", h_ok, "版本不符")
        # (b) 哈希不符
        expect_refuse(original, DECLARED_VERSION, "0" * 64, "哈希不符")
        # (c) 锚点零次：把 function concurrencyGuard 顶格定义缩进，使前导换行锚点不匹配
        anchor_missing = original.replace(
            "\nfunction concurrencyGuard(options = {}) {",
            "\n  function concurrencyGuard(options = {}) {", 1)
        self.assertEqual(anchor_missing.count(ANCHOR_A), 0,
                         f"{tag}(fixture): 锚点零次构造失败（前导换行锚点仍命中）。")
        expect_refuse(anchor_missing, DECLARED_VERSION,
                      _sha256_bytes(anchor_missing.encode("utf-8")), "锚点零次")
        # (d) 锚点两次：在末尾块注释里再放一份 urgent 锚点行
        anchor_twice = original + "/*\n" + ANCHOR_C + "\n*/\n"
        self.assertEqual(anchor_twice.count(ANCHOR_C), 2,
                         f"{tag}(fixture): 锚点两次构造失败。")
        expect_refuse(anchor_twice, DECLARED_VERSION,
                      _sha256_bytes(anchor_twice.encode("utf-8")), "锚点两次")

    # ------------------------------------------------------------------ #
    # QQB-A8 · 语法检查失败自动还原
    # ------------------------------------------------------------------ #
    def test_qqb_a8_syntax_fail_restores(self):
        """coverage: QQB-A8 — 注入总是失败的语法检查桩：(1) 全新应用场景退出码 1、文件回到
        原始内容、不写标记；(2) 升级场景退出码 1、文件回到执行前的第一版内容、不写标记。"""
        tag = "QQB-A8"
        self._decl()
        fail_node = _fail_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a8-stub-")))

        # (1) 全新应用 → 还原到原始
        original = _build_fixture_original()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            pristine = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, fail_node,
                _sha256_bytes(original.encode("utf-8"))))
            self.assertEqual(
                rc, 1, f"{tag}(全新) RED: 语法失败并还原时 rc={rc}（契约 = 1）。"
                       f"stdout={out!r} stderr={err!r}")
            self.assertEqual(index.read_bytes(), pristine,
                             f"{tag}(全新) RED: 语法失败后文件未还原为原始内容。")
            self.assertFalse(marker.exists(),
                             f"{tag}(全新) RED: 语法失败后仍写了已应用标记。")

        # (2) 升级 → 还原回到第一版
        v1 = _build_fixture_v1()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, v1)
            v1_bytes = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, fail_node,
                _sha256_bytes(original.encode("utf-8"))))
            self.assertEqual(
                rc, 1, f"{tag}(升级) RED: 语法失败并还原时 rc={rc}（契约 = 1）。"
                       f"stdout={out!r} stderr={err!r}")
            self.assertEqual(index.read_bytes(), v1_bytes,
                             f"{tag}(升级) RED: 语法失败后文件未回到执行前的第一版内容"
                             "（升级场景应还原到第一版）。")
            self.assertFalse(marker.exists(),
                             f"{tag}(升级) RED: 语法失败后仍写了已应用标记。")

    # ------------------------------------------------------------------ #
    # QQB-A9 · 回滚
    # ------------------------------------------------------------------ #
    def test_qqb_a9_rollback(self):
        """coverage: QQB-A9 — (A) 全新应用后：--dry-run 零写（文件仍第二版、标记仍在）；
        正式模式用 --backup 指定备份还原到原始文件并删除已应用标记。(B) 升级应用后：
        正式模式（缺省取最新备份）还原到第一版内容并删除标记。"""
        tag = "QQB-A9"
        self._decl()
        original = _build_fixture_original()
        expected_hash = _sha256_bytes(original.encode("utf-8"))
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a9-stub-")))

        # (A) 全新应用 + dry-run + --backup 正式回滚
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            original_bytes = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, ok_node, expected_hash))
            self.assertEqual(rc, 0, f"{tag}(A) RED: 前置 apply rc={rc}。stdout={out!r} stderr={err!r}")
            patched = index.read_bytes()
            self.assertNotEqual(patched, original_bytes, f"{tag}(A) RED: apply 未改变文件。")
            backups = _backups(index, BACKUP_GLOB_DEFAULT)
            self.assertTrue(backups, f"{tag}(A) RED: apply 未建备份（回滚无从测起）。")

            base = ["--plugin-root", str(proj), "--decl", str(DECL_PATH),
                    "--applied-marker", str(marker)]
            rc_d, out_d, err_d = _run_py(ROLLBACK_SCRIPT, base + ["--dry-run"])
            self.assertEqual(rc_d, 0, f"{tag}(A) RED: rollback --dry-run rc={rc_d}（应 0）。"
                                      f"stdout={out_d!r} stderr={err_d!r}")
            self.assertEqual(index.read_bytes(), patched,
                             f"{tag}(A) RED: rollback --dry-run 改写了文件（应零写）。")
            self.assertTrue(marker.is_file(),
                            f"{tag}(A) RED: rollback --dry-run 删了已应用标记。")

            rc_r, out_r, err_r = _run_py(ROLLBACK_SCRIPT,
                                         base + ["--backup", str(backups[-1])])
            self.assertEqual(rc_r, 0, f"{tag}(A) RED: rollback rc={rc_r}（应 0）。"
                                      f"stdout={out_r!r} stderr={err_r!r}")
            self.assertEqual(index.read_bytes(), original_bytes,
                             f"{tag}(A) RED: rollback 未把指定备份还原到原位。")
            self.assertFalse(marker.exists(),
                             f"{tag}(A) RED: rollback 后已应用标记仍在（应删除）。")

        # (B) 升级应用 + 缺省最新备份回滚到第一版
        v1 = _build_fixture_v1()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, v1)
            v1_bytes = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, ok_node, expected_hash))
            self.assertEqual(rc, 0, f"{tag}(B) RED: 前置升级 apply rc={rc}。"
                                    f"stdout={out!r} stderr={err!r}")
            self.assertTrue(marker.is_file(), f"{tag}(B) RED: 升级 apply 未写标记。")
            base = ["--plugin-root", str(proj), "--decl", str(DECL_PATH),
                    "--applied-marker", str(marker)]
            rc_r, out_r, err_r = _run_py(ROLLBACK_SCRIPT, base)
            self.assertEqual(rc_r, 0, f"{tag}(B) RED: rollback rc={rc_r}（应 0）。"
                                      f"stdout={out_r!r} stderr={err_r!r}")
            self.assertEqual(index.read_bytes(), v1_bytes,
                             f"{tag}(B) RED: 从第二版回滚未还原到第一版（缺省最新备份）。")
            self.assertFalse(marker.exists(),
                             f"{tag}(B) RED: rollback 后已应用标记仍在。")

    # ------------------------------------------------------------------ #
    # QQB-A10 · 核验六态 + 接线
    # ------------------------------------------------------------------ #
    def test_qqb_a10_check_verdicts_and_wiring(self):
        """coverage: QQB-A10 — 核验脚本判定 + 部署接线。
        判定：第二版完整 → normal（0，状态件 patch_level=2）；原始文件且无已应用标记 →
        not_applied（0）；只含第一版 → drift（1，理由含「第一版」）；标记全无但已应用标记
        存在 → drift（1）；版本变化 → drift（1）；定位零个 / 两个 → drift（1）；状态件字段
        齐全。接线：manifest 四条登记（src/dst/owner=deploy.sh/verify=md5/restart=none）+
        verify-deploy.sh 核验调用段（VERIFY_RC=1 / --no-alerts / 位于最终 exit 前）+ 保留
        「无网络合成调用」约束。"""
        tag = "QQB-A10"
        self._decl()
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqb-a10-stub-")))
        original = _build_fixture_original()
        v1 = _build_fixture_v1()
        h_ok = _sha256_bytes(original.encode("utf-8"))

        def run_check(proj, marker, state_file, expected):
            return _run_py(CHECK_SCRIPT, _check_args(
                proj, DECL_PATH, marker, state_file, expected))

        def expect(state, verdict, drift):
            self.assertIsNotNone(state, f"{tag} RED: 状态件未落盘。")
            self.assertEqual(state.get("verdict"), verdict,
                             f"{tag} RED: verdict={state.get('verdict')!r}（应 {verdict!r}）。state={state!r}")
            self.assertEqual(state.get("drift"), drift,
                             f"{tag} RED: drift={state.get('drift')!r}（应 {drift!r}）。state={state!r}")
            for k in ("checked_at", "case", "verdict", "drift", "reason"):
                self.assertIn(k, state, f"{tag} RED: 状态件缺字段 {k!r}。state={state!r}")

        # 1) normal：第二版完整
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            index = _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            marker = td / "applied.json"
            rc_a, _, err_a = _run_py(APPLY_SCRIPT, _apply_args(
                proj, DECL_PATH, marker, ok_node, h_ok))
            self.assertEqual(rc_a, 0, f"{tag}(normal) 前置 apply rc={rc_a}。stderr={err_a!r}")
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 0, f"{tag}(normal) RED: rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
            st = _load_state(state_file)
            expect(st, "normal", False)
            self.assertEqual(st.get("patch_level"), DECLARED_PATCH_LEVEL,
                             f"{tag}(normal) RED: 状态件 patch_level={st.get('patch_level')!r}"
                             f"（须 {DECLARED_PATCH_LEVEL}）。")

        # 2) not_applied：原始文件 + 无已应用标记
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 0, f"{tag}(not_applied) RED: rc={rc}（应 0）。"
                                    f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "not_applied", False)

        # 3) 只含第一版 → drift
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, v1)
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 1, f"{tag}(v1_only) RED: rc={rc}（应 1 = 漂移）。"
                                    f"stdout={out!r} stderr={err!r}")
            st = _load_state(state_file)
            expect(st, "drift", True)
            self.assertIn("第一版", str(st.get("reason", "")),
                          f"{tag}(v1_only) RED: 漂移理由未写明「只检测到第一版」。state={st!r}")

        # 4) 补丁丢失：标记全无 + 已应用标记存在 → drift
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            _write_plugin(proj, PLUGIN_DIRNAME, DECLARED_VERSION, original)
            marker = td / "applied.json"
            marker.write_text('{"patch_level": 2, "applied_at": "2026-12-13T00:00:00Z"}',
                              encoding="utf-8")
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 1, f"{tag}(lost) RED: rc={rc}（应 1 = 漂移）。"
                                    f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

        # 5) 版本变化 → drift
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            _write_plugin(proj, PLUGIN_DIRNAME, "2.0.4", original)
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 1, f"{tag}(version) RED: rc={rc}（应 1 = 漂移）。"
                                    f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

        # 6) 定位零个 / 两个 → drift
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 1, f"{tag}(locate0) RED: rc={rc}（应 1 = 漂移）。"
                                    f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            proj = td / "projects"
            proj.mkdir()
            _write_plugin(proj, "tencent-connect-openclaw-qqbot-aaaa1111",
                          DECLARED_VERSION, original)
            _write_plugin(proj, "tencent-connect-openclaw-qqbot-bbbb2222",
                          DECLARED_VERSION, original)
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = run_check(proj, marker, state_file, h_ok)
            self.assertEqual(rc, 1, f"{tag}(locate2) RED: rc={rc}（应 1 = 漂移）。"
                                    f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

        # ---- 接线 ----
        self.assertTrue(_HAS_YAML, f"{tag} RED(infra): PyYAML 不在位 —— manifest 解析前置缺失。")
        self.assertTrue(MANIFEST_YAML.is_file(), f"{tag} RED: manifest.yaml 不在场。")
        try:
            doc = yaml.safe_load(MANIFEST_YAML.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            self.fail(f"{tag} RED: manifest.yaml 解析失败: {e!r}")
        entries = [e for e in (doc or {}).get("entries", []) or [] if isinstance(e, dict)]

        def refs(e, name):
            return name in (str(e.get("src") or "") + str(e.get("dst") or ""))

        wb = [e for e in entries
              if WORKBENCH_TOKEN in (str(e.get("src") or "") + str(e.get("dst") or ""))]
        self.assertGreaterEqual(
            len(wb), 4,
            f"{tag} RED: manifest 对本包工作台登记条目 {len(wb)} < 4（声明 / apply / rollback / 核验四件）。")
        for fname in ("qqbot-ask-user-patch-declaration.json",
                      "apply_qqbot_ask_user_patch.py",
                      "rollback_qqbot_ask_user_patch.py",
                      "qqbot_patch_check.py"):
            match = [e for e in wb if refs(e, fname)]
            self.assertTrue(match, f"{tag} RED: manifest 未登记 {fname}。")
            e = match[0]
            self.assertEqual(str(e.get("owner")), "deploy.sh", f"{tag} RED: {fname} owner 应 deploy.sh。")
            self.assertEqual(str(e.get("verify")), "md5", f"{tag} RED: {fname} verify 应 md5。")
            self.assertEqual(str(e.get("restart")), "none", f"{tag} RED: {fname} restart 应 none。")
            src = str(e.get("src") or "")
            self.assertTrue(src and (REPO_ROOT / src).is_file(),
                            f"{tag} RED: {fname} 仓内源 {src!r} 不存在。")
            dst = str(e.get("dst") or "")
            self.assertTrue(dst.startswith(LIVE_DST_PREFIX),
                            f"{tag} RED: {fname} dst={dst!r} 越出 {LIVE_DST_PREFIX}。")

        manifest_text = MANIFEST_YAML.read_text(encoding="utf-8")
        self.assertIn("qqbot_patch_check", manifest_text,
                      f"{tag} RED: manifest 注释未写明被补丁插件文件「由核验脚本负责」。")

        src = _read_text(VERIFY_SH)
        self.assertTrue(src.strip(), f"{tag} RED: {VERIFY_SH} 不在场或为空。")
        idx = src.find("qqbot_patch_check")
        self.assertNotEqual(idx, -1,
                            f"{tag} RED: verify-deploy.sh 未调用 qqbot_patch_check。")
        tail = src[idx:]
        self.assertIsNotNone(re.search(r"VERIFY_RC\s*=\s*1", tail),
                             f"{tag} RED: 核验段未把非零退出转成 VERIFY_RC=1。")
        self.assertTrue(("--no-alerts" in tail) or ("NO_ALERTS" in tail),
                        f"{tag} RED: 核验调用未透传 --no-alerts / NO_ALERTS。")
        final_exit = src.rfind('exit "$VERIFY_RC"')
        self.assertNotEqual(final_exit, -1, f"{tag} RED: verify-deploy.sh 缺最终 exit \"$VERIFY_RC\"。")
        self.assertLess(idx, final_exit, f"{tag} RED: 核验段出现在最终 exit 之后。")
        for token in NETWORK_SYNTH_TOKENS:
            self.assertNotIn(
                token, src,
                f"{tag} RED: verify-deploy.sh 出现网络合成调用标记 {token!r}（保持既有约束）。")


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)