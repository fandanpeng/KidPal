"""Frozen acceptance tests — TaskPackage 261213-qqbot-ask-user-question-patch
（rigor=lite / riskTier=medium / sourceType=regression；plan =
delivery/taskpackages/261213-qqbot-ask-user-question-patch/plan.md）

subsystem = `server/deploy`（QQ 插件 ask_user 提问补丁工作台 + 部署接线）+
`server/acceptance`（本件）。

背景（plan §1 · 债务条目 TECH-261030-qqbot-ask-user-block）：家长在 QQ 私聊触发
ask_user 后，OpenClaw 网关把提问文本作为 kind=tool 的消息交给 QQ 插件
`@tencent-connect/openclaw-qqbot` 2.0.3 的 `dist/index.cjs`；该文件在 deliver 回调里
对 kind=tool 只转发图片附件后直接返回，文字不发 → 提问被整条丢弃。补丁在此分支前加
一个窄条件：kind=tool 且载荷带 `channelData.askUser` 时不走「只转发附件后返回」，而
落到紧随其后的通用投递路径（复用插件原有的文字去抖发送与已发送文字登记）。

本件跑的是「补丁工作台」三件脚本（apply / rollback / 核验）+ 声明工件在临时目录里的
真实行为，以及部署接线（manifest / verify-deploy.sh）。QQ 上的真实效果（家长收到提问、
回复即答案）归主线程部署轮（plan §4），本件不落 host 断言。

===========================================================================
FROZEN INTERFACE CONTRACT（builder MUST implement；acceptance-author 定义）

落位目录 = server/deploy/261213-qqbot-ask-user-question-patch/，四件：
  · qqbot-ask-user-patch-declaration.json   声明工件（JSON）
  · apply_qqbot_ask_user_patch.py           定位 / 校验 / 备份 / 打补丁 / 语法检查 / 写标记
  · rollback_qqbot_ask_user_patch.py        从备份一步还原 + 删已应用标记
  · qqbot_patch_check.py                    漂移核验（供 verify-deploy.sh 调用）

三个脚本只用 Python 标准库；脚本本体须 Python 3.6-safe（ECS 系统 python = 3.6.8；
不得用 3.7+ 语法）。本测试文件本身在本机 Python 3.14 下运行（可用新语法）。

---------------------------------------------------------------------------
声明工件 schema（必需顶层键；A1 断言）
  case            非空字符串
  package         非空字符串，须 == "@tencent-connect/openclaw-qqbot"
  declared_version非空字符串，须 == "2.0.3"
  original_sha256 64 位小写十六进制，须 == 线上文件
                  "a100027f6ad120f3b2e27cb14a73875684946c177b60a1eec88a6d20a4b047d3"
  locate          object：{root: 非空字符串（默认 /root/.openclaw/npm/projects）,
                          glob: 非空字符串}；glob 须含 "tencent-connect-openclaw-qqbot-*"
                  定位规则 = 在 root 下按 glob 查找，必须**恰好命中一个**；零个或多个
                  均拒绝执行。
  marker          非空字符串 = 标记串 "[KidPal] ask-user question passthrough"
  backup          object：{pattern: 非空字符串}，pattern = 插件文件同目录下备份 glob
                  "index.cjs.bak-kidpal-qqbot-ask-user-*"（含 'bak'、不含路径分隔符）
  applied_marker  非空字符串（已应用标记文件路径）
  rollback        object：{script: 非空字符串}，须 == "rollback_qqbot_ask_user_patch.py"
                  且该文件在落位目录内存在
  _note           非空字符串（人读说明）
  不得含任何密钥字样（A1 扫描：token / secret / password / passwd / api_key /
  apikey / access_key / private key / BEGIN RSA|OPENSSH|PRIVATE KEY）。

---------------------------------------------------------------------------
apply_qqbot_ask_user_patch.py 命令行
  --plugin-root DIR    插件定位根目录。默认 = 声明 locate.root。
                       在 DIR 下按 locate.glob 查找 index.cjs，必须恰好命中一个。
  --decl FILE          声明工件路径。默认 = 脚本同目录 qqbot-ask-user-patch-declaration.json。
  --applied-marker FILE已应用标记文件路径。默认 = 声明 applied_marker。
  --expected-sha256 HEX 覆盖「期望的原始文件 sha256」。默认 = 声明 original_sha256。
                       供离线测试把 64 位哈希改指到临时副本（副本整文件哈希与线上
                       不可能相同）；ECS 缺省形态仍用声明里的线上哈希。
  --node-bin PATH      语法检查所调外部 node 可执行文件。默认 = PATH 上的 "node"。
                       以 .py 结尾者经当前解释器（sys.executable）调起（沿用
                       apply_honcho_plugin.py 的注入桩先例），否则直接执行。
  --skip-syntax-check  显式跳过语法检查（未传且找不到 node → 按失败处理）。
  --dry-run            只预检（定位 + 版本 + 哈希 + 锚点），零写、零备份、零标记。

  apply 执行顺序（任一步失败即停，失败时不留下半成品；A2/A4/A5/A6/A7 断言）：
    ① 定位文件；恰好一个才继续（零/多 → 拒绝 exit 3）。
    ② 已打过补丁（marker 在场）：核对 patched_block 恰一次、original_block 零次 →
      打印 SKIP、exit 0，不写文件、不再备份（幂等保证）。
    ③ 版本闸：读插件 package.json 的 version，!= declared_version，或文件 sha256
      != 期望哈希 → 拒绝 exit 3，零写入零备份。
    ④ 锚点闸：original_block 在文件里必须恰好出现一次，否则 exit 3。
    ⑤ 备份：同目录写 index.cjs.bak-kidpal-qqbot-ask-user-<UTC 时间戳>，内容 = 原始文件。
    ⑥ 替换：用 patched_block **逐字节精确**替换 original_block（唯一一次）；先写同目录
      临时文件再原子替换；保留原文件权限；不得改动文件其它字节（含行尾）。
    ⑦ 语法检查：对补丁后文件执行 `<node-bin> --check <file>`；失败 → 自动用备份还原 →
      exit 1。
    ⑧ 写已应用标记（记录补丁后 sha256 + UTC 时间 + 插件版本）。
  退出码：0 = 已应用 / 已达标 SKIP / dry-run 预检通过；1 = 语法检查失败并已还原；
          3 = 定位歧义 / 版本不符 / 哈希不符 / 锚点不符（拒绝，零写入）；2 = 脚本自身错误。

---------------------------------------------------------------------------
rollback_qqbot_ask_user_patch.py 命令行
  --plugin-root DIR / --decl FILE / --applied-marker FILE 同上（默认取声明）。
  --backup FILE        指定备份文件；缺省 = 插件文件同目录下按 backup.pattern 取最新。
  --dry-run            只打印意图，零写，exit 0。
  非 dry-run：把备份内容还原到插件文件原位，删除已应用标记，exit 0。

---------------------------------------------------------------------------
qqbot_patch_check.py 命令行
  --plugin-root DIR / --decl FILE / --applied-marker FILE / --expected-sha256 HEX 同上
  --state-file FILE    核验状态件输出路径。默认 /opt/kidpal/alerts/qqbot-plugin-patch.json。
  --no-alerts          不写状态件（verify-deploy.sh 部署前调用透传）。
  状态件 JSON schema（A9 断言；verdict ∈ {"normal","not_applied","drift"}）：
    {"verdict": "normal"|"not_applied"|"drift", "drift": true|false, "reason": "...", ...}
  判定（plan §2.1「如何发现补丁丢失」）：
    · 文件缺失或定位到多个                      → drift
    · 插件版本 != declared_version              → drift
    · marker 在场且 patched_block 恰一次、original_block 零次 → normal
    · marker 不在场且已应用标记存在             → drift（补丁丢失）
    · marker 不在场、已应用标记不存在、文件哈希 == 期望原始哈希 → not_applied（不算漂移）
    · 其余                                       → drift（文件被别的改动改过）
  退出码：0 = normal 或 not_applied；1 = drift；2 = 脚本自身错误。

===========================================================================
补丁前后代码块（逐字；本件冻结接口 —— apply MUST 以 ORIGINAL_BLOCK → PATCHED_BLOCK
逐字节精确替换，check MUST 按这两个块 + MARKER 判定。ORIGINAL_BLOCK 逐字摘自线上
dist/index.cjs 第 13439–13442 行，含 20/22 空格缩进，禁改）：

  original_block（4 行，插件原始分支）：
      if (kind === "tool") {
        await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);
        return;
      }
  patched_block（6 行，替换后的分支；多出的 if 分支只放行带 channelData.askUser 的
  tool 消息，其余 tool 消息仍走原「只转发附件后返回」）：
      if (kind === "tool" && payload?.channelData?.askUser) {
        dlog?.info("[KidPal] ask-user question passthrough textLen=" + text.length);
      } else if (kind === "tool") {
        await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);
        return;
      }
  标记串 marker = "[KidPal] ask-user question passthrough"

===========================================================================
A3 行为测试法：本件把 PATCHED_BLOCK（= A2 钉死的 apply 产物）包进一个自含 JS 模块，
用替身依赖 `node` 真跑两种输入（带/不带 channelData.askUser 的 tool 消息），断言
「补丁后的那段代码」本身的分支行为——不是测试里另写一份逻辑（模块体 = PATCHED_BLOCK
逐字 + 紧随其后的通用投递尾段）。

===========================================================================
夹具自含性声明：仓根由 __file__ 显式推导（不依赖调用点 cwd）。全部插件副本、package.json、
备份、已应用标记、状态件都在 tempfile 临时目录内自建；零网络、零 /root/.openclaw / 零
/opt/kidpal 真实写入。声明工件 / 三脚本 / manifest / verify-deploy.sh 直读仓库。A3 需要
本机 node（缺则 SkipTest），其余测试用注入桩，宿主 node 无关。
行为 seam 驱动方对账：apply/rollback/check ← 人（部署轮）/ 本件真跑；verify-deploy.sh
调用 check ← live 部署与每日 timer / 本件源锚断言；插件加载后行为 ← 网关 / live 观测项。

===========================================================================
强度申报（acceptance 条目 → 承载断言 → 性质档）：
  · QQP-A1 声明 schema / 线上哈希 / 零密钥           → test_qqp_a1_declaration_present_and_schema → 机制级
  · QQP-A2 逐字节替换 / 其余不变 / SKIP dry-run 零写  → test_qqp_a2_apply_transforms_only_target_region → 行为级（真跑）
  · QQP-A3 补丁后分支：提问→文字投递+登记 / 非提问→仅转发 → test_qqp_a3_patched_branch_behavior → 行为级（node 真跑）
  · QQP-A4 二次幂等（rc 0 / 逐字节不变 / 零新备份）    → test_qqp_a4_second_apply_idempotent → 行为级（真跑）
  · QQP-A5 版本/哈希不符 → exit 3 零写零备份          → test_qqp_a5_version_or_hash_mismatch_exit3 → 行为级（真跑）
  · QQP-A6 定位歧义（0 个 / 2 个）→ 拒绝零写          → test_qqp_a6_locate_ambiguity_refused → 行为级（真跑）
  · QQP-A7 语法检查失败 → 自动还原、exit 非零、零标记  → test_qqp_a7_syntax_fail_restores_original → 行为级（真跑）
  · QQP-A8 回滚 dry-run 零写 / 正式还原 + 删标记       → test_qqp_a8_rollback_dry_run_then_restore → 行为级（真跑）
  · QQP-A9 核验五态（normal/not_applied/三种 drift）  → test_qqp_a9_check_five_verdicts → 行为级（真跑）
  · QQP-A10 manifest 四条 + verify-deploy 接线 + 无网络合成 → test_qqp_a10_wiring → 机制级（源锚）
缺口（承载强度 < 契约处逐条）：
  1. offline 只证脚本对临时副本的行为与制品静态形状；ECS 真实插件文件上的 apply / 网关
     重启后照常加载 = 线上观测项（human 部署轮，本 Pod 不自行上 ECS）。git 不证 live 生效。
  2. A3 假定「PATCHED_BLOCK 逐字即补丁后分支」——由 A2 的逐字节等值断言兜住：apply 产物
     == fixture.replace(ORIGINAL_BLOCK, PATCHED_BLOCK)，故 A3 跑的即 apply 实际写出的代码。
  3. 报错文案措辞 plan 未逐字钉；本件只钉退出码 + 文件/状态副作用，不钉具体句式。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \\
      acceptance/test_261213_qqbot_ask_user_question_patch.acceptance.py
  （standalone: python 本文件）

RED 基线（冻结时点 2026-12-13，builder 未动工）：三脚本与声明工件均不在位，全部
QQP-A1..A10 设计态红（断言失败，非收集错误）；manifest 无本包条目、verify-deploy.sh
无本包核验段 → A10 亦红。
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

WORKBENCH_TOKEN = "261213-qqbot-ask-user-question-patch"
LIVE_DST_PREFIX = "/opt/kidpal/openclaw-patch/" + WORKBENCH_TOKEN + "/"
PLUGIN_PACKAGE = "@tencent-connect/openclaw-qqbot"
PLUGIN_DIRNAME = "tencent-connect-openclaw-qqbot-a7ec020d86"
PLUGIN_PKG_REL = Path(PLUGIN_DIRNAME) / "node_modules" / "@tencent-connect" / "openclaw-qqbot"
DECLARED_VERSION = "2.0.3"
# 线上 dist/index.cjs 整文件 sha256（plan §1.1 记录值；声明工件须登记此值）。
ONLINE_SHA256 = "a100027f6ad120f3b2e27cb14a73875684946c177b60a1eec88a6d20a4b047d3"

MARKER = "[KidPal] ask-user question passthrough"
BACKUP_GLOB_DEFAULT = "index.cjs.bak-kidpal-qqbot-ask-user-*"

# 逐字原文（线上 dist/index.cjs 第 13439–13442 行；20/22 空格缩进，禁改）。
ORIGINAL_BLOCK = (
    '                    if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
# 补丁后替换块（本件冻结接口；apply 须逐字节产出、check 据此判定）。
PATCHED_BLOCK = (
    '                    if (kind === "tool" && payload?.channelData?.askUser) {\n'
    '                      dlog?.info("[KidPal] ask-user question passthrough textLen=" + text.length);\n'
    '                    } else if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)

# 自含 fixture：一个语法合法、含 ORIGINAL_BLOCK（恰好一次）的 CJS 切片。
FIXTURE_HEADER = (
    '"use strict";\n'
    '// Synthetic acceptance fixture slice — NOT the online plugin file.\n'
    'async function deliverDispatchPayload(payload, deliverCtx, deliveredMediaUrls, dlog, '
    'text, kind, hasMedia, deliveredTexts) {\n'
    '  try {\n'
    '    if (kind === "final" && !hasMedia && text && deliveredTexts.has(text)) {\n'
    '      return;\n'
    '    }\n'
)
FIXTURE_TAIL = (
    '\n    const filteredPayload = filterDeliveredMedia(payload, deliveredMediaUrls);\n'
    '    await deliverReply(filteredPayload, deliverCtx);\n'
    '    if (text) deliveredTexts.add(text);\n'
    '  } catch (err) {\n'
    '    dlog?.error(`deliver error: ${err instanceof Error ? err.message : String(err)}`);\n'
    '  }\n'
    '}\n'
)
FIXTURE_INDEX = FIXTURE_HEADER + ORIGINAL_BLOCK + FIXTURE_TAIL

SECRET_TOKENS = (
    "token", "secret", "password", "passwd", "api_key", "apikey",
    "access_key", "private key", "BEGIN RSA", "BEGIN OPENSSH", "BEGIN PRIVATE KEY",
)

# verify-deploy.sh 的既有「无网络合成调用」约束（与 test_deploy_observability_batch
# 的 DOB-A2 同口径；本件 A10 断言新增段不破坏它）。
NETWORK_SYNTH_TOKENS = (
    "tts_probe", "Communicate", "import edge_tts", "edge_tts.Communicate",
    "synthesize", "stream()",
)

NODE_EXE = shutil.which("node")


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #

def _read_bytes(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError:
        return b""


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


def _require_decl(tag: str = "QQP") -> dict:
    if not DECL_PATH.is_file():
        raise AssertionError(
            f"{tag} RED: 声明工件不在位 —— 冻结契约要求 {DECL_PATH}。")
    decl, err = _load_json(DECL_PATH)
    if decl is None:
        raise AssertionError(f"{tag} RED: 声明工件不可解析 —— {err}。")
    if not isinstance(decl, dict):
        raise AssertionError(f"{tag} RED: 声明工件顶层必须是 JSON object。")
    return decl


def _backup_pattern(decl: dict) -> str:
    backup = decl.get("backup")
    pattern = backup.get("pattern") if isinstance(backup, dict) else None
    return pattern if isinstance(pattern, str) and pattern.strip() else BACKUP_GLOB_DEFAULT


def _write_plugin(projects: Path, dirname: str = PLUGIN_DIRNAME,
                  version: str = DECLARED_VERSION, index_text: str = FIXTURE_INDEX) -> Path:
    """在 projects/<dirname>/node_modules/@tencent-connect/openclaw-qqbot/ 写插件副本。"""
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


def _apply_args(projects, decl, index, marker_path, node, expected, dry_run=False, extra=None):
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
    if extra:
        args += [str(a) for a in extra]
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


class QqbotAskUserPatchAcceptance(unittest.TestCase):
    """QQ 插件 ask_user 提问补丁工作台（offline；QQP-A1..A10）。"""

    maxDiff = None

    def _decl(self) -> dict:
        return _require_decl("QQP")

    # ------------------------------------------------------------------ #
    # QQP-A1 · 声明工件在位 / schema / 线上哈希 / 零密钥
    # ------------------------------------------------------------------ #
    def test_qqp_a1_declaration_present_and_schema(self):
        """coverage: QQP-A1 — 声明工件在位 + JSON 可解析 + 必需顶层键齐
        （case / package / declared_version / original_sha256 / locate / marker /
        backup / applied_marker / rollback / _note）+ package/version/哈希钉线上值 +
        rollback.script 在落位目录存在 + 不含任何密钥字样。"""
        tag = "QQP-A1"
        decl = self._decl()
        required = ("case", "package", "declared_version", "original_sha256",
                    "locate", "marker", "backup", "applied_marker", "rollback", "_note")
        for key in required:
            self.assertIn(
                key, decl,
                f"{tag} RED: 声明工件缺必需顶层键 {key!r} —— 冻结 schema = {required}。")
        for key in ("case", "package", "declared_version", "marker", "applied_marker", "_note"):
            self.assertTrue(
                isinstance(decl.get(key), str) and decl.get(key, "").strip(),
                f"{tag} RED: 声明 {key!r} 必须是非空字符串。")
        self.assertEqual(
            decl.get("package"), PLUGIN_PACKAGE,
            f"{tag} RED: 声明 package = {decl.get('package')!r}，须 == {PLUGIN_PACKAGE!r}。")
        self.assertEqual(
            decl.get("declared_version"), DECLARED_VERSION,
            f"{tag} RED: 声明 declared_version = {decl.get('declared_version')!r}，"
            f"须 == {DECLARED_VERSION!r}。")
        sha = decl.get("original_sha256")
        self.assertIsInstance(sha, str, f"{tag} RED: original_sha256 必须是字符串。")
        self.assertRegex(
            sha or "", r"^[0-9a-f]{64}$",
            f"{tag} RED: original_sha256 须为 64 位小写十六进制，实得 {sha!r}。")
        self.assertEqual(
            sha, ONLINE_SHA256,
            f"{tag} RED: 声明 original_sha256 = {sha!r}，须 == 线上 dist/index.cjs 整文件哈希 "
            f"{ONLINE_SHA256!r}（否则版本闸比错文件）。")

        locate = decl.get("locate")
        self.assertIsInstance(locate, dict, f"{tag} RED: locate 必须是 object。")
        self.assertTrue(
            isinstance(locate.get("root"), str) and locate.get("root", "").strip(),
            f"{tag} RED: locate.root 必须是非空字符串（默认 /root/.openclaw/npm/projects）。")
        self.assertTrue(
            isinstance(locate.get("glob"), str) and locate.get("glob", "").strip(),
            f"{tag} RED: locate.glob 必须是非空字符串（插件文件定位规则）。")
        self.assertIn(
            "tencent-connect-openclaw-qqbot-*", locate.get("glob", ""),
            f"{tag} RED: locate.glob 未按 'tencent-connect-openclaw-qqbot-*' 定位 —— "
            "不写死带哈希目录名。")

        self.assertEqual(
            decl.get("marker"), MARKER,
            f"{tag} RED: 声明 marker = {decl.get('marker')!r}，须 == 冻结标记串 {MARKER!r}。")

        backup = decl.get("backup")
        self.assertIsInstance(backup, dict, f"{tag} RED: backup 必须是 object。")
        pattern = backup.get("pattern")
        self.assertTrue(
            isinstance(pattern, str) and "bak" in pattern,
            f"{tag} RED: backup.pattern 必须是含 'bak' 的字符串（备份命名 glob）。")

        rollback = decl.get("rollback")
        self.assertIsInstance(rollback, dict, f"{tag} RED: rollback 必须是 object。")
        script = rollback.get("script")
        self.assertTrue(
            isinstance(script, str) and script.strip(),
            f"{tag} RED: rollback.script 必须是非空字符串。")
        self.assertTrue(
            (WORKBENCH / script).is_file(),
            f"{tag} RED: 声明 rollback.script = {script!r} 在落位目录 {WORKBENCH} 不存在。")

        decl_text = _read_text(DECL_PATH).lower()
        leaked = [t for t in SECRET_TOKENS if t.lower() in decl_text]
        self.assertEqual(
            leaked, [],
            f"{tag} RED: 声明工件出现密钥字样 {leaked} —— 声明面不得承载任何密钥。")

    # ------------------------------------------------------------------ #
    # QQP-A2 · 逐字节替换 / 其余不变 / SKIP dry-run 零写
    # ------------------------------------------------------------------ #
    def test_qqp_a2_apply_transforms_only_target_region(self):
        """coverage: QQP-A2 — 对含原始代码块的插件文件副本执行 apply 后：patched_block
        恰一次、original_block 零次、marker 在场、其余部分逐字节不变（产物 == 原件。
        replace(ORIGINAL_BLOCK, PATCHED_BLOCK)）；另：--dry-run 预检通过且零写零备份。"""
        tag = "QQP-A2"
        decl = self._decl()
        pattern = _backup_pattern(decl)
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a2-stub-")))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            pristine = index.read_bytes()
            expected_hash = _sha256_bytes(pristine)
            marker = td / "applied.json"

            # dry-run 预检：通过、零写、零备份、零标记
            rc0, out0, err0 = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, expected_hash, dry_run=True))
            self.assertEqual(
                rc0, 0,
                f"{tag} RED: --dry-run 预检 rc={rc0}（应 0）。stdout={out0!r} stderr={err0!r}")
            self.assertEqual(
                index.read_bytes(), pristine,
                f"{tag} RED: --dry-run 改写了文件（预检须零写）。")
            self.assertEqual(
                _backups(index, pattern), [],
                f"{tag} RED: --dry-run 建了备份（预检须零备份）。")
            self.assertFalse(marker.exists(), f"{tag} RED: --dry-run 写了已应用标记。")

            # 正式 apply → 逐字节替换
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, expected_hash))
            self.assertEqual(
                rc, 0,
                f"{tag} RED: apply rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
            want_bytes = FIXTURE_INDEX.replace(ORIGINAL_BLOCK, PATCHED_BLOCK).encode("utf-8")
            got_bytes = index.read_bytes()
            self.assertEqual(
                got_bytes, want_bytes,
                f"{tag} RED: apply 产物 != 原件.replace(original_block, patched_block) —— "
                "替换必须逐字节精确、其余字节（含行尾）不变。")
            got = got_bytes.decode("utf-8")
            self.assertEqual(
                got.count(ORIGINAL_BLOCK), 0,
                f"{tag} RED: 补丁后原始代码块仍出现 {got.count(ORIGINAL_BLOCK)} 次（须 0）。")
            self.assertEqual(
                got.count(PATCHED_BLOCK), 1,
                f"{tag} RED: 补丁后替换代码块出现 {got.count(PATCHED_BLOCK)} 次（须恰 1）。")
            self.assertIn(
                MARKER, got,
                f"{tag} RED: 补丁后标记串 {MARKER!r} 不在场。")
            self.assertTrue(
                _backups(index, pattern),
                f"{tag} RED: apply 未建匹配 backup.pattern 的备份。")
            self.assertTrue(marker.is_file(), f"{tag} RED: apply 未写已应用标记。")

    # ------------------------------------------------------------------ #
    # QQP-A3 · 补丁后分支的行为（node 真跑）
    # ------------------------------------------------------------------ #
    def test_qqp_a3_patched_branch_behavior(self):
        """coverage: QQP-A3 — 把补丁后的分支（= A2 钉死的 apply 产物 PATCHED_BLOCK）包进
        自含 JS 模块，node 真跑两种输入：带 channelData.askUser 的 tool 消息 → 调文字投递
        deliverReply + 登记已发送文字、不转发附件；不带的 tool 消息 → 只转发附件、不调
        deliverReply、不登记文字。另对 apply 产物执行 node --check 断言语法合法。"""
        tag = "QQP-A3"
        if not NODE_EXE:
            self.skipTest(f"{tag}: 本机无 node —— A3 行为执行需要 node。")
        decl = self._decl()
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            expected_hash = _sha256_bytes(index.read_bytes())
            marker = td / "applied.json"

            # 用真实 node 跑 apply 的语法检查，证明产物对 node 合法。
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, None, expected_hash))
            self.assertEqual(
                rc, 0,
                f"{tag} RED: 真 node 语法检查下 apply rc={rc}（应 0）。"
                f"stdout={out!r} stderr={err!r}")
            self.assertEqual(
                index.read_text(encoding="utf-8").count(PATCHED_BLOCK), 1,
                f"{tag} RED: apply 产物不含恰一次 PATCHED_BLOCK —— A3 无从运行补丁后分支。")

            # node --check 产物
            chk = subprocess.run([NODE_EXE, "--check", str(index)],
                                 capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=120)
            self.assertEqual(
                chk.returncode, 0,
                f"{tag} RED: 补丁后文件未通过 node --check。stderr={chk.stderr!r}")

            # 自含模块：模块体 = PATCHED_BLOCK 逐字 + 通用投递尾段
            module_src = (
                '"use strict";\n'
                'const calls = { forwardMedia: 0, deliverReply: [], logs: [] };\n'
                'const deliveredMediaUrls = new Set();\n'
                'const deliveredTexts = new Set();\n'
                'const deliverCtx = { chatId: "fixture-chat" };\n'
                'const dlog = { info: function(m){ calls.logs.push(String(m)); },'
                ' error: function(){}, warn: function(){} };\n'
                'async function forwardMediaUrls(payload, ctx, media, dl){ calls.forwardMedia += 1; }\n'
                'async function deliverReply(payload, ctx){ calls.deliverReply.push(payload && payload.text); }\n'
                'function filterDeliveredMedia(payload, media){ return payload; }\n'
                'async function deliver(kind, payload, text) {\n'
                + PATCHED_BLOCK + '\n'
                '  const filteredPayload = filterDeliveredMedia(payload, deliveredMediaUrls);\n'
                '  await deliverReply(filteredPayload, deliverCtx);\n'
                '  if (text) deliveredTexts.add(text);\n'
                '}\n'
                '(async function(){\n'
                '  await deliver("tool", { channelData: { askUser: true }, text: "question?" }, "question?");\n'
                '  const afterAsk = { forwardMedia: calls.forwardMedia,'
                ' deliverReply: calls.deliverReply.slice(),'
                ' deliveredTexts: Array.from(deliveredTexts), logs: calls.logs.slice() };\n'
                '  calls.forwardMedia = 0; calls.deliverReply.length = 0;'
                ' calls.logs.length = 0; deliveredTexts.clear();\n'
                '  await deliver("tool", { channelData: {}, text: "progress" }, "progress");\n'
                '  const afterPlain = { forwardMedia: calls.forwardMedia,'
                ' deliverReply: calls.deliverReply.slice(),'
                ' deliveredTexts: Array.from(deliveredTexts), logs: calls.logs.slice() };\n'
                '  process.stdout.write(JSON.stringify({ afterAsk: afterAsk, afterPlain: afterPlain }));\n'
                '})().catch(function(e){ process.stderr.write(String(e)); process.exit(1); });\n'
            )
            mod = td / "branch_probe.js"
            mod.write_bytes(module_src.encode("utf-8"))
            run = subprocess.run([NODE_EXE, str(mod)],
                                 capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=120)
            self.assertEqual(
                run.returncode, 0,
                f"{tag} RED: 补丁后分支模块执行失败 rc={run.returncode}。"
                f"stdout={run.stdout!r} stderr={run.stderr!r}")
            data = json.loads(run.stdout)
            ask, plain = data["afterAsk"], data["afterPlain"]

            # 带提问标记：走通用投递路径 → deliverReply 被调、文字被登记、不转发附件
            self.assertEqual(
                ask["deliverReply"], ["question?"],
                f"{tag} RED: 带 askUser 的 tool 消息未走文字投递（deliverReply={ask['deliverReply']!r}）。")
            self.assertEqual(
                ask["deliveredTexts"], ["question?"],
                f"{tag} RED: 带 askUser 的 tool 消息未登记已发送文字"
                f"（deliveredTexts={ask['deliveredTexts']!r}）。")
            self.assertEqual(
                ask["forwardMedia"], 0,
                f"{tag} RED: 带 askUser 的 tool 消息走了「只转发附件」分支（forwardMedia="
                f"{ask['forwardMedia']}）—— 应落到通用投递路径。")
            self.assertTrue(
                any("ask-user" in s for s in ask["logs"]),
                f"{tag} RED: 带 askUser 的 tool 消息未打 passthrough 日志（logs={ask['logs']!r}）。")

            # 不带标记：只转发附件、返回 → 不调 deliverReply、不登记文字
            self.assertEqual(
                plain["forwardMedia"], 1,
                f"{tag} RED: 不带 askUser 的 tool 消息未转发附件（forwardMedia="
                f"{plain['forwardMedia']}）。")
            self.assertEqual(
                plain["deliverReply"], [],
                f"{tag} RED: 不带 askUser 的 tool 消息误调了文字投递（deliverReply={plain['deliverReply']!r}）"
                "—— 只应转发附件后返回。")
            self.assertEqual(
                plain["deliveredTexts"], [],
                f"{tag} RED: 不带 askUser 的 tool 消息误登记了已发送文字"
                f"（deliveredTexts={plain['deliveredTexts']!r}）。")

    # ------------------------------------------------------------------ #
    # QQP-A4 · 二次幂等
    # ------------------------------------------------------------------ #
    def test_qqp_a4_second_apply_idempotent(self):
        """coverage: QQP-A4 — 首次 apply 成功后第二次执行：退出码 0、文件逐字节不变、
        不新增备份，且已应用标记仍在（幂等 precheck 命中 SKIP）。"""
        tag = "QQP-A4"
        decl = self._decl()
        pattern = _backup_pattern(decl)
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a4-stub-")))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            expected_hash = _sha256_bytes(index.read_bytes())
            marker = td / "applied.json"

            args = _apply_args(projects, DECL_PATH, index, marker, ok_node, expected_hash)
            rc1, out1, err1 = _run_py(APPLY_SCRIPT, args)
            self.assertEqual(
                rc1, 0, f"{tag} RED: 首次 apply rc={rc1}（应 0）。stdout={out1!r} stderr={err1!r}")
            after_first = index.read_bytes()
            backups_after_first = _backups(index, pattern)
            self.assertTrue(backups_after_first, f"{tag} RED: 首次 apply 未建备份（幂等对比前置）。")
            self.assertTrue(marker.is_file(), f"{tag} RED: 首次 apply 未写已应用标记。")

            rc2, out2, err2 = _run_py(APPLY_SCRIPT, args)
            self.assertEqual(
                rc2, 0,
                f"{tag} RED: 二次 apply rc={rc2}（幂等应 0）。stdout={out2!r} stderr={err2!r}")
            self.assertEqual(
                index.read_bytes(), after_first,
                f"{tag} RED: 二次 apply 改动了已达标文件（非幂等）。")
            self.assertEqual(
                len(_backups(index, pattern)), len(backups_after_first),
                f"{tag} RED: 二次 apply 又新建了备份（幂等应零新备份）。")
            self.assertTrue(
                marker.is_file(), f"{tag} RED: 二次 apply 删除了已应用标记（应保留）。")

    # ------------------------------------------------------------------ #
    # QQP-A5 · 版本 / 哈希不符 → exit 3 零写零备份
    # ------------------------------------------------------------------ #
    def test_qqp_a5_version_or_hash_mismatch_exit3(self):
        """coverage: QQP-A5 — 两个子场景均 exit 3、文件不变、零备份、零标记：
        (a) 版本号 != 声明（2.0.4，哈希仍匹配）；(b) 版本匹配但文件哈希 != 期望。"""
        tag = "QQP-A5"
        decl = self._decl()
        pattern = _backup_pattern(decl)
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a5-stub-")))

        # (a) 版本不符
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects, version="2.0.4")
            pristine = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, _sha256_bytes(pristine)))
            self.assertEqual(
                rc, 3,
                f"{tag}(版本不符) RED: rc={rc}（应 3）。stdout={out!r} stderr={err!r}")
            self.assertEqual(index.read_bytes(), pristine,
                             f"{tag}(版本不符) RED: 被拒后仍改写了文件。")
            self.assertEqual(_backups(index, pattern), [],
                             f"{tag}(版本不符) RED: 被拒后仍建了备份。")
            self.assertFalse(marker.exists(),
                             f"{tag}(版本不符) RED: 被拒后仍写了已应用标记。")

        # (b) 哈希不符（版本匹配，期望哈希错指）
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects, version=DECLARED_VERSION)
            pristine = index.read_bytes()
            marker = td / "applied.json"
            wrong = "0" * 64
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, wrong))
            self.assertEqual(
                rc, 3,
                f"{tag}(哈希不符) RED: rc={rc}（应 3）。stdout={out!r} stderr={err!r}")
            self.assertEqual(index.read_bytes(), pristine,
                             f"{tag}(哈希不符) RED: 被拒后仍改写了文件。")
            self.assertEqual(_backups(index, pattern), [],
                             f"{tag}(哈希不符) RED: 被拒后仍建了备份。")
            self.assertFalse(marker.exists(),
                             f"{tag}(哈希不符) RED: 被拒后仍写了已应用标记。")

    # ------------------------------------------------------------------ #
    # QQP-A6 · 定位歧义（0 个 / 2 个）→ 拒绝零写
    # ------------------------------------------------------------------ #
    def test_qqp_a6_locate_ambiguity_refused(self):
        """coverage: QQP-A6 — 匹配到零个或两个插件文件时拒绝执行、零写入（exit 3，
        无备份、无标记；两个文件的场景两个文件都不变）。"""
        tag = "QQP-A6"
        self._decl()
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a6-stub-")))

        # 零个
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()  # 空 root
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, None, marker, ok_node, ONLINE_SHA256))
            self.assertEqual(
                rc, 3,
                f"{tag}(零个) RED: rc={rc}（应 3 = 拒绝）。stdout={out!r} stderr={err!r}")
            self.assertFalse(marker.exists(), f"{tag}(零个) RED: 零命中仍写了已应用标记。")

        # 两个
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index1 = _write_plugin(projects, dirname="tencent-connect-openclaw-qqbot-aaaa1111")
            index2 = _write_plugin(projects, dirname="tencent-connect-openclaw-qqbot-bbbb2222")
            b1, b2 = index1.read_bytes(), index2.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index1, marker, ok_node, _sha256_bytes(b1)))
            self.assertEqual(
                rc, 3,
                f"{tag}(两个) RED: rc={rc}（应 3 = 拒绝歧义）。stdout={out!r} stderr={err!r}")
            self.assertEqual(index1.read_bytes(), b1, f"{tag}(两个) RED: 歧义时第一个文件被改写。")
            self.assertEqual(index2.read_bytes(), b2, f"{tag}(两个) RED: 歧义时第二个文件被改写。")
            self.assertFalse(marker.exists(), f"{tag}(两个) RED: 歧义时仍写了已应用标记。")

    # ------------------------------------------------------------------ #
    # QQP-A7 · 语法检查失败 → 自动还原、exit 非零、零标记
    # ------------------------------------------------------------------ #
    def test_qqp_a7_syntax_fail_restores_original(self):
        """coverage: QQP-A7 — 注入总是失败的语法检查桩：apply 退出码非零（1），文件回到
        原始内容（逐字节），已应用标记不写。"""
        tag = "QQP-A7"
        self._decl()
        fail_node = _fail_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a7-stub-")))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            pristine = index.read_bytes()
            marker = td / "applied.json"
            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, fail_node, _sha256_bytes(pristine)))
            self.assertNotEqual(
                rc, 0,
                f"{tag} RED: 语法检查失败时 rc=0（应非零）。stdout={out!r} stderr={err!r}")
            self.assertEqual(
                rc, 1,
                f"{tag} RED: 语法检查失败并还原时 rc={rc}（契约 = 1）。"
                f"stdout={out!r} stderr={err!r}")
            self.assertEqual(
                index.read_bytes(), pristine,
                f"{tag} RED: 语法检查失败后文件未还原为原始内容 —— 半成品残留。")
            self.assertFalse(
                marker.exists(),
                f"{tag} RED: 语法检查失败后仍写了已应用标记（半成品谎报已应用）。")

    # ------------------------------------------------------------------ #
    # QQP-A8 · 回滚（dry-run 零写 / 正式还原 + 删标记）
    # ------------------------------------------------------------------ #
    def test_qqp_a8_rollback_dry_run_then_restore(self):
        """coverage: QQP-A8 — 先 apply 造出备份与补丁态；rollback --dry-run 零写（文件
        仍为补丁态、标记仍在）；rollback 正式模式把备份内容还原、删除已应用标记。"""
        tag = "QQP-A8"
        decl = self._decl()
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a8-stub-")))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            pristine = index.read_bytes()
            marker = td / "applied.json"

            rc, out, err = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, _sha256_bytes(pristine)))
            self.assertEqual(
                rc, 0, f"{tag} RED: 前置 apply rc={rc}。stdout={out!r} stderr={err!r}")
            patched = index.read_bytes()
            self.assertNotEqual(patched, pristine, f"{tag} RED: 前置 apply 未改变文件（无法测回滚）。")
            self.assertTrue(marker.is_file(), f"{tag} RED: 前置 apply 未写已应用标记。")

            base = ["--plugin-root", str(projects), "--decl", str(DECL_PATH),
                    "--applied-marker", str(marker)]
            # dry-run：零写
            rc_d, out_d, err_d = _run_py(ROLLBACK_SCRIPT, base + ["--dry-run"])
            self.assertEqual(rc_d, 0, f"{tag} RED: rollback --dry-run rc={rc_d}（应 0）。"
                                      f"stdout={out_d!r} stderr={err_d!r}")
            self.assertEqual(index.read_bytes(), patched,
                             f"{tag} RED: rollback --dry-run 改写了文件（应零写）。")
            self.assertTrue(marker.is_file(), f"{tag} RED: rollback --dry-run 删了已应用标记。")

            # 正式回滚：还原 + 删标记
            rc_r, out_r, err_r = _run_py(ROLLBACK_SCRIPT, base)
            self.assertEqual(rc_r, 0, f"{tag} RED: rollback rc={rc_r}（应 0）。"
                                      f"stdout={out_r!r} stderr={err_r!r}")
            self.assertEqual(
                index.read_bytes(), pristine,
                f"{tag} RED: rollback 未把备份内容还原回原位 —— 文件 != 原始内容。")
            self.assertFalse(
                marker.exists(),
                f"{tag} RED: rollback 后已应用标记仍在（应删除）。")

    # ------------------------------------------------------------------ #
    # QQP-A9 · 核验五种判定
    # ------------------------------------------------------------------ #
    def test_qqp_a9_check_five_verdicts(self):
        """coverage: QQP-A9 — 核验脚本五种判定各自对应退出码与状态件内容：
        normal（补丁在位 → 0）、not_applied（原件 + 无标记 → 0，不算漂移）、
        patch_lost（无标记 + 已应用标记存在 → 1 漂移）、version_changed（版本变 → 1 漂移）、
        locate_ambiguity（0 个 / 2 个 → 1 漂移）。"""
        tag = "QQP-A9"
        self._decl()
        ok_node = _ok_node_stub(Path(tempfile.mkdtemp(prefix="kpt-qqp-a9-stub-")))

        def expect(state, verdict, drift):
            self.assertIsNotNone(state, f"{tag} RED: 状态件未落盘。")
            self.assertEqual(
                state.get("verdict"), verdict,
                f"{tag} RED: verdict={state.get('verdict')!r}（应 {verdict!r}）。state={state!r}")
            self.assertEqual(
                state.get("drift"), drift,
                f"{tag} RED: drift={state.get('drift')!r}（应 {drift!r}）。state={state!r}")

        # 1) normal：先 apply 造出补丁态
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            marker = td / "applied.json"
            rc_a, _, err_a = _run_py(APPLY_SCRIPT, _apply_args(
                projects, DECL_PATH, index, marker, ok_node, _sha256_bytes(index.read_bytes())))
            self.assertEqual(rc_a, 0, f"{tag}(normal) 前置 apply rc={rc_a}。stderr={err_a!r}")
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, _sha256_bytes(FIXTURE_INDEX.encode())))
            self.assertEqual(rc, 0, f"{tag}(normal) RED: rc={rc}（应 0）。stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "normal", False)

        # 2) not_applied：原件 + 无已应用标记 → 0，不算漂移
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, _sha256_bytes(index.read_bytes())))
            self.assertEqual(
                rc, 0,
                f"{tag}(not_applied) RED: rc={rc}（应 0 = 尚未应用，不算漂移）。"
                f"stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "not_applied", False)

        # 3) patch_lost：原件 + 已应用标记存在 → 1 漂移
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects)
            marker = td / "applied.json"
            marker.write_text('{"applied_at": "2026-12-13T00:00:00Z"}', encoding="utf-8")
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, _sha256_bytes(index.read_bytes())))
            self.assertEqual(
                rc, 1,
                f"{tag}(patch_lost) RED: rc={rc}（应 1 = 漂移）。stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

        # 4) version_changed：版本变 → 1 漂移
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            index = _write_plugin(projects, version="2.0.4")
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, _sha256_bytes(index.read_bytes())))
            self.assertEqual(
                rc, 1,
                f"{tag}(version_changed) RED: rc={rc}（应 1 = 漂移）。stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

        # 5) locate_ambiguity：0 个 / 2 个 → 1 漂移
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, ONLINE_SHA256))
            self.assertEqual(
                rc, 1,
                f"{tag}(locate 0) RED: rc={rc}（应 1 = 漂移）。stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            projects = td / "projects"
            projects.mkdir()
            idx = _write_plugin(projects, dirname="tencent-connect-openclaw-qqbot-aaaa1111")
            _write_plugin(projects, dirname="tencent-connect-openclaw-qqbot-bbbb2222")
            marker = td / "applied.json"
            state_file = td / "state.json"
            rc, out, err = _run_py(CHECK_SCRIPT, _check_args(
                projects, DECL_PATH, marker, state_file, _sha256_bytes(idx.read_bytes())))
            self.assertEqual(
                rc, 1,
                f"{tag}(locate 2) RED: rc={rc}（应 1 = 漂移）。stdout={out!r} stderr={err!r}")
            expect(_load_state(state_file), "drift", True)

    # ------------------------------------------------------------------ #
    # QQP-A10 · 接线（manifest 四条 + verify-deploy 调用 + 无网络合成）
    # ------------------------------------------------------------------ #
    def test_qqp_a10_wiring(self):
        """coverage: QQP-A10 — manifest.yaml 有本包四件登记（声明/apply/rollback/核验），
        仓内源文件存在、dst 落 openclaw-patch 消费位、owner=deploy.sh / verify=md5 /
        restart=none；verify-deploy.sh 含对核验脚本的调用（非零置 VERIFY_RC=1、透传
        --no-alerts、位于最终 exit 前），且保留「无网络合成调用」的既有约束。"""
        tag = "QQP-A10"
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
            f"{tag} RED: manifest 对本包工作台的登记条目 {len(wb)} < 4 —— 声明 / apply / "
            "rollback / 核验脚本四件须各入部署单一事实源（261013 纪律）。")

        for fname in ("qqbot-ask-user-patch-declaration.json",
                      "apply_qqbot_ask_user_patch.py",
                      "rollback_qqbot_ask_user_patch.py",
                      "qqbot_patch_check.py"):
            match = [e for e in wb if refs(e, fname)]
            self.assertTrue(
                match,
                f"{tag} RED: manifest 未登记 {fname} —— 本包四件须各一条。")
            e = match[0]
            self.assertEqual(str(e.get("owner")), "deploy.sh",
                             f"{tag} RED: {fname} owner 应 deploy.sh。")
            self.assertEqual(str(e.get("verify")), "md5",
                             f"{tag} RED: {fname} verify 应 md5。")
            self.assertEqual(str(e.get("restart")), "none",
                             f"{tag} RED: {fname} restart 应 none（网关重启不是部署脚本面）。")
            src = str(e.get("src") or "")
            self.assertTrue(
                src and (REPO_ROOT / src).is_file(),
                f"{tag} RED: {fname} 的仓内源 {src!r} 不存在。")
            dst = str(e.get("dst") or "")
            self.assertTrue(
                dst.startswith(LIVE_DST_PREFIX),
                f"{tag} RED: {fname} dst={dst!r} 越出 {LIVE_DST_PREFIX}。")

        # 被补丁的插件文件本身不登记为清单条目 —— 清单里注明它由核验脚本负责。
        manifest_text = MANIFEST_YAML.read_text(encoding="utf-8")
        self.assertIn(
            "qqbot_patch_check", manifest_text,
            f"{tag} RED: manifest 注释未写明被补丁插件文件「由核验脚本负责」"
            "（应提及 qqbot_patch_check）。")

        # verify-deploy.sh 接线
        src = _read_text(VERIFY_SH)
        self.assertTrue(src.strip(), f"{tag} RED: {VERIFY_SH} 不在场或为空。")
        idx = src.find("qqbot_patch_check")
        self.assertNotEqual(
            idx, -1,
            f"{tag} RED: verify-deploy.sh 未调用 qqbot_patch_check —— 漂移核验未接入部署核验。")
        tail = src[idx:]
        self.assertIsNotNone(
            re.search(r"VERIFY_RC\s*=\s*1", tail),
            f"{tag} RED: 本包核验段未把非零退出转成 VERIFY_RC=1 —— 判红不会让 verify 退出 1。")
        self.assertTrue(
            ("--no-alerts" in tail) or ("NO_ALERTS" in tail),
            f"{tag} RED: 本包核验调用未透传 --no-alerts / NO_ALERTS —— 部署前调用不写状态件。")
        final_exit = src.rfind('exit "$VERIFY_RC"')
        self.assertNotEqual(final_exit, -1,
                            f"{tag} RED: verify-deploy.sh 缺最终 exit \"$VERIFY_RC\"。")
        self.assertLess(idx, final_exit,
                        f"{tag} RED: 本包核验段出现在最终 exit 之后 —— 应在 exit 之前接入。")

        # 保留「无网络合成调用」的既有约束
        for token in NETWORK_SYNTH_TOKENS:
            self.assertNotIn(
                token, src,
                f"{tag} RED: verify-deploy.sh 出现网络合成调用标记 {token!r} —— 新增段不得把"
                "TTS 探针并回漂移核验（保持既有约束）。")


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)