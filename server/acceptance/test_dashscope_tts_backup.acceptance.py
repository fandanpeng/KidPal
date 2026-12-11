"""Frozen acceptance tests — TaskPackage 261211-dashscope-tts-backup
（rigor=lite / riskTier=medium / sourceType=planning-workstream；plan =
delivery/taskpackages/261211-dashscope-tts-backup/plan.md；上游 spine =
delivery/intake/261211-deploy-observability-batch.md，需求面 requirements v1.74 NFR-SEC-2 ⑥ frozen）

subsystem = `server/deploy` 阿里 DashScope TTS 备份预接线：provider 声明块 + overlay 渲染开关
（KIDPAL_TTS_SELECTED，默认 EdgeTTS / 允许集 {EdgeTTS, AliBL} / 非法值拒绝渲染 / 选中备份但
缺 DASHSCOPE_API_KEY 拒绝渲染）+ manifest 的 .config.yaml 备份锚 + tts_probe.py 备份目标
（容器内 alibl_stream.py 在位前置检查 + 密钥经 docker exec -e，不进命令行参数）+ README 切换手册。

备份语义 = **人工切换 + 机械发现**（不做引擎内自动故障转移）：edge-tts 失效时改
KIDPAL_TTS_SELECTED=AliBL → 重跑 overlay → 重启引擎即可，不需临时写代码。live 容器已内置
`core/providers/tts/alibl_stream.py`（type=alibl_stream，默认 format=pcm），故只改 overlay 与配置、
不新增 provider 文件、不改 compose、不为备份重建容器。

冻结信息
  changeId : 261211-dashscope-tts-backup
  冻结日期 : 2026-12-11（acceptance-author）
  覆盖 AC  : DTB-A1 .. DTB-A8（taskpackage.acceptance / plan §3 验收表）
  写域     : 本件 = 本包唯一冻结验收写点；builder/fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

被测对象（builder 尚未创建 → 冻结时点全红 = 设计态红，逐条指向「本包实现未落地」）：
  · server/deploy/provider.config.yaml       （既有，增备份 TTS 声明块）
  · server/deploy/apply-xiaozhi-overlay.sh   （既有，增开关 / 备份块 / 拒渲染守卫）
  · server/deploy/manifest.yaml              （既有，.config.yaml 锚集加备份锚）
  · server/deploy/tts_probe.py               （包一文件，加备份目标；不改 edge 三态判定）
  · server/deploy/README.md                  （既有，增切换手册）

===========================================================================
强度申报（验收条目 → 承载断言 → 性质档）：

  · DTB-A1  provider.config.yaml 备份声明块（type alibl_stream + model/voice/format + key env）
        → test_dtb_a1_* → 机制级（YAML 结构化解析，递归定位含 type/provider=alibl_stream 且
          model=qwen-audio-3.1-tts-flash 的映射块；键名容 provider/type 两写法）
  · DTB-A2  overlay 开关机制在场 + 默认 EdgeTTS + 备份块与 EdgeTTS 并存
        → test_dtb_a2_* → 混合（源码在场代理「开关机制」+ 行为级离线渲染「默认/并存」；
          「从 secrets.env 读取」由 A5 的「env 剥净、仅 secrets.env 有 AliBL」渲染承载）
  · DTB-A3  非法开关值拒绝渲染（非零退出、不写产物）
        → test_dtb_a3_* → 行为级（真跑 overlay + 桩 secrets.env，断言真实退出码与产物缺席）
  · DTB-A4  选中备份而 DASHSCOPE_API_KEY 为空拒绝渲染
        → test_dtb_a4_* → 行为级（同上）
  · DTB-A5  备份块渲染出 model/voice/format 三键 + selected_module.TTS=AliBL + 密钥注入
        → test_dtb_a5_* → 行为级（真跑 overlay，解析渲染产物 YAML）
  · DTB-A6  manifest .config.yaml 锚集含备份锚 + 锚↔渲染产物一致
        → test_dtb_a6_* → 机制级（YAML 解析）+ 行为级（备份锚须命中默认离线渲染产物）
  · DTB-A7  tts_probe.py 备份目标 + alibl_stream.py 在位前置检查 + 密钥经 docker exec -e
        → test_dtb_a7_* → 源锚代理（离线无 docker/ECS，读源文本；运行期 argv 形状见缺口）
  · DTB-A8  README 切换手册（改开关 + 重跑 overlay + 重启引擎 + 回切 + 显示面复验）
        → test_dtb_a8_* → 源锚代理（读 README 文本）

缺口（承载断言强度低于 plan 期望处，逐条；不猜、不静默）：
  1. DTB-A6 备份锚的具体字面 plan 未钉死（「建议 AliBL 或 qwen-audio-3.1-tts-flash」）。本件接受
     {AliBL / alibl_stream / qwen-audio-3.1-tts-flash / longwan_v3.1} 任一为备份锚，并要求该锚
     命中默认离线渲染产物（锚↔产物一致：marker 对账面必须真实存在，否则 live verify 恒报漂移）。
  2. DTB-A7 的「密钥不进命令行参数」以**源锚**为代理：断言 docker exec 用 -e 注入 + 引用
     DASHSCOPE_API_KEY（env 传参机制在场）。纯离线不能证明运行期 argv 真实不含密钥明文——
     进程参数形状归 live/运维轮实测，offline 侧无驱动方 = 已申报盲区。
  3. DTB-A3/A4 的「不写产物」以「渲染进程退出后临时目录下 .config.yaml 缺席」为判据；若 builder
     先写后删，本件仍应绿（最终态无产物），但 plan 期望 fail-closed 在写之前拦截——本件不额外
     钉「拦截发生在 heredoc 之前」的实现序（避免过度约束）。
  4. DTB-A2 的「从 secrets.env 读取」不单独钉「读取行同现 SECRETS 字样」（易因 source/read 写法脆
     断），改由 A5 的行为级证据承载：子进程 env 剥净 KIDPAL_TTS_SELECTED，仅桩 secrets.env 置
     AliBL，渲染产物 selected_module.TTS 仍为 AliBL 即证明来源是 secrets.env 文件。

fixture 自含性声明：全部断言直读仓内制品（仓根由 __file__ 显式推导，不依赖调用点 cwd）；行为级
测试自建 tempfile 目录 + 内嵌桩 secrets.env（含 XIAOZHI_DEVICE_TOKEN ≥22 字符 / DASHSCOPE_API_KEY /
KIDPAL_TTS_SELECTED），真跑 bash overlay（零网络、零 docker/systemd/openclaw、零真凭据）；子进程
env 显式剥净 XIAOZHI_DEVICE_TOKEN / OPENCLAW_TOKEN / DASHSCOPE_API_KEY / KIDPAL_TTS_SELECTED，令
值只源自桩 secrets.env。行为 seam 驱动方对账：overlay ← deploy.sh（live）；tts_probe ← systemd
timer（live）；manifest marker ← verify-deploy.sh（live）。本件真跑 overlay 并读渲染产物，其余接线
语义归源锚代理，真实 live 生效归运维轮切换演习（DTB-X5）。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \
      acceptance/test_dashscope_tts_backup.acceptance.py
  （standalone: python 本文件）

红基线（冻结时点 2026-12-11，builder 未动工；实测，见文件尾）：
  · 本件单跑：**8 failed / 0 passed / 0 deselected**（无 live 项）。
      - 全部 8 red = 设计态红：provider.config.yaml 无备份块；overlay 无 KIDPAL_TTS_SELECTED
        开关与拒渲染守卫（默认渲染仍出 EdgeTTS，故 A3 非法值 / A4 缺 key 都被静默放过 → rc0 出
        产物）；manifest .config.yaml 锚集无备份锚；tts_probe.py 无备份目标；README 无切换手册。
        逐条均为断言失败，无 collection error、无环境/测试自身错误。
  · 全量 server/acceptance 离线（仓根起 `python -m pytest -q --import-mode=importlib
    -m "not live" server/acceptance`）：**8 failed / 555 passed / 9 deselected /
    45 subtests passed**（exit 1）——对照上游基线 @5a3bbb7b（555 passed / 0 failed /
    9 deselected / 45 subtests passed）：passed 仍 555（既有套件零新增红），8 红**全部**落在
    本件、且全是断言失败而非 error（DTB-X1 证据）。

===========================================================================
修订记录（tighten-only；仅重钉配置值，断言语义与强度不变）
  修订 #1 · 2026-12-12 · changeId 261212-deploy-observability-live-fix
    范围 : 仅重钉配置值 BACKUP_VOICE（longanhuan_v3.1 → longwan_v3.1）与说明文字同步。
           DTB-A1 / DTB-A5 的断言代码不动，随常量生效；断言语义与强度不变（非放宽）。
    依据 : human 2026-12-12 持板听音选定龙婉（longwan_v3.1）「longanhuan 太叼，不适合产品
           定位」，plan §2.4 定选 + 触点①确认。属 spine q4「音色为配置项、切换演习时 human
           听过再定」既定裁定的完成，非新方向；需求面 NFR-SEC-2 ⑥ 只点名模型、不含音色。
    修订后红基线（builder 动工前实测登记）：
      · 本件 DTB 单跑（实测 2 failed / 6 passed）= DTB-A1、DTB-A5 两红（provider.config.yaml
        备份块 / overlay 渲染块仍为旧音色 longanhuan_v3.1 ≠ 新常量 longwan_v3.1）；其余
        DTB-A2/A3/A4/A6/A7/A8 保持绿。
      · 单跑命令：cd server && python -m pytest -q --import-mode=importlib -m "not live" \
          acceptance/test_dashscope_tts_backup.acceptance.py
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

try:
    import yaml  # provider / manifest / 渲染产物结构化解析前置；缺席 = infra 红
    _HAS_YAML = True
except ImportError:  # pragma: no cover
    _HAS_YAML = False

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"

PROVIDER_DECL = DEPLOY / "provider.config.yaml"
OVERLAY = DEPLOY / "apply-xiaozhi-overlay.sh"
MANIFEST = DEPLOY / "manifest.yaml"
TTS_PROBE = DEPLOY / "tts_probe.py"
README = DEPLOY / "README.md"

CHANGE_ID = "261211-dashscope-tts-backup"

# 备份 TTS 形状（plan §2.1 / 2026-12-11 live 实读：容器内置 alibl_stream，默认 format=pcm）。
BACKUP_TYPE = "alibl_stream"
BACKUP_MODEL = "qwen-audio-3.1-tts-flash"
BACKUP_VOICE = "longwan_v3.1"  # 261212 修订：human 2026-12-12 听音定选龙婉（原 longanhuan_v3.1）
BACKUP_FORMAT = "pcm"
BACKUP_KEY_ENV = "DASHSCOPE_API_KEY"
# 备份锚候选（plan 建议 AliBL / qwen-audio-3.1-tts-flash；兼容声明/渲染块可能出现的标识）。
BACKUP_ANCHOR_TOKENS = ("AliBL", "alibl_stream", BACKUP_MODEL, BACKUP_VOICE)

# 桩 secrets.env 固定值（零真凭据；device token ≥22 字符满足 overlay 决策22 守卫）。
STUB_DEVICE_TOKEN = "DTB-FROZEN-OFFLINE-TOKEN-0123456789ABCDEF"
STUB_DASHSCOPE_KEY = "sk-dtb-stub-backup-key-0001"

# 离线渲染场景：name -> (KIDPAL_TTS_SELECTED 或 None, DASHSCOPE_API_KEY 值)
_SCENARIOS = {
    "default": (None, STUB_DASHSCOPE_KEY),       # 未设开关 → 默认 EdgeTTS（键可备）
    "alibl": ("AliBL", STUB_DASHSCOPE_KEY),      # 选中备份 + 键在位
    "illegal": ("BogusTTS", STUB_DASHSCOPE_KEY), # 非法值 → 拒绝渲染
    "alibl_nokey": ("AliBL", ""),                # 选中备份 + 键为空 → 拒绝渲染
}


# --------------------------------------------------------------------------- #
# helpers（仓根由 __file__ 显式推导）
# --------------------------------------------------------------------------- #

def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _load_yaml(text: str, testcase, tag: str):
    if not _HAS_YAML:
        testcase.fail(f"{tag} RED(infra): PyYAML 不在位 —— YAML 解析前置缺失。")
    try:
        return yaml.safe_load(text)
    except Exception as e:  # noqa: BLE001 — 解析错误是 RED，不是 crash
        testcase.fail(f"{tag} RED: YAML 解析失败: {e!r}")


def _find_backup_blocks(node) -> list[dict]:
    """递归定位备份声明块：含 type 或 provider == alibl_stream 且 model == 备份模型。"""
    found: list[dict] = []
    if isinstance(node, dict):
        typev = node.get("type")
        if typev is None:
            typev = node.get("provider")
        if str(typev) == BACKUP_TYPE and str(node.get("model")) == BACKUP_MODEL:
            found.append(node)
        for value in node.values():
            found.extend(_find_backup_blocks(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_find_backup_blocks(value))
    return found


_RENDER_CACHE: dict[str, dict] = {}


def _render(scenario: str) -> dict:
    """离线真跑 apply-xiaozhi-overlay.sh（行为级）：临时 XIAOZHI_ROOT + 桩 secrets.env。

    零网络、零 ECS 依赖、零真凭据；子进程 env 剥净相关变量，令开关/密钥只源自桩 secrets.env。
    返回 {rc, stdout, stderr, exists, text}（text = 渲染产物 .config.yaml 文本，缺席为空）。"""
    if scenario in _RENDER_CACHE:
        return _RENDER_CACHE[scenario]

    selected, dashscope_key = _SCENARIOS[scenario]
    tmp = Path(tempfile.mkdtemp(prefix=f"dtb-render-{scenario}-"))
    secrets = tmp / "secrets.env"
    lines = [
        "# DTB 冻结件离线渲染桩 secrets（零真凭据）",
        f"XIAOZHI_DEVICE_TOKEN={STUB_DEVICE_TOKEN}",
        "OPENCLAW_TOKEN=stub-openclaw-loopback-token",
    ]
    if selected is not None:
        lines.append(f"KIDPAL_TTS_SELECTED={selected}")
    lines.append(f"DASHSCOPE_API_KEY={dashscope_key}")
    secrets.write_text("\n".join(lines) + "\n", encoding="utf-8")

    render_root = tmp / "render-root"
    env = dict(os.environ)
    env["XIAOZHI_ROOT"] = render_root.as_posix()
    env["XIAOZHI_SECRETS"] = secrets.as_posix()
    for var in ("XIAOZHI_DEVICE_TOKEN", "OPENCLAW_TOKEN",
                "DASHSCOPE_API_KEY", "KIDPAL_TTS_SELECTED"):
        env.pop(var, None)

    try:
        proc = subprocess.run(
            ["bash", OVERLAY.as_posix()],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", env=env, timeout=120)
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError as e:
        rc, out, err = None, "", f"bash 不可用（离线渲染环境前提缺失）: {e!r}"

    product = render_root / ".config.yaml"
    exists = product.is_file()
    text = _read_text(product) if exists else ""
    result = {"rc": rc, "stdout": out, "stderr": err, "exists": exists, "text": text}
    _RENDER_CACHE[scenario] = result

    shutil.rmtree(str(tmp), ignore_errors=True)
    return result


# --------------------------------------------------------------------------- #
# 主验收（host，offline）
# --------------------------------------------------------------------------- #

class DashScopeTtsBackupAcceptance(unittest.TestCase):

    maxDiff = None

    # ================================================================== #
    # DTB-A1 · provider.config.yaml 备份声明块
    # coverage: DTB-A1 / sourceRefs: requirements v1.74 NFR-SEC-2 ⑥、
    #           TECH-261023-edge-tts-drm-single-point、plan §2.1
    # ================================================================== #
    def test_dtb_a1_provider_declares_backup_block(self):
        """coverage: DTB-A1 — provider.config.yaml 有备份 TTS 声明块：type（或 provider）
        为 alibl_stream，model=qwen-audio-3.1-tts-flash、voice=longwan_v3.1、
        format=pcm，且声明 DASHSCOPE_API_KEY 注入口。设计态红（现无备份块）。"""
        tag = "DTB-A1"
        self.assertTrue(PROVIDER_DECL.is_file(),
                        f"{tag} RED: {PROVIDER_DECL} 不在场。")
        doc = _load_yaml(_read_text(PROVIDER_DECL), self, tag)
        blocks = _find_backup_blocks(doc)
        self.assertTrue(
            blocks,
            f"{tag} RED: provider.config.yaml 无备份 TTS 声明块（type/provider = "
            f"{BACKUP_TYPE} 且 model = {BACKUP_MODEL}）——备份 provider 无机器可读声明面，"
            "overlay 渲染与探针读取都失去唯一真源。")
        block = blocks[0]
        self.assertEqual(
            str(block.get("model")), BACKUP_MODEL,
            f"{tag} RED: 备份块 model ≠ {BACKUP_MODEL}（实得 {block.get('model')!r}）。")
        self.assertEqual(
            str(block.get("voice")), BACKUP_VOICE,
            f"{tag} RED: 备份块 voice ≠ {BACKUP_VOICE}（实得 {block.get('voice')!r}）。")
        self.assertEqual(
            str(block.get("format")), BACKUP_FORMAT,
            f"{tag} RED: 备份块 format ≠ {BACKUP_FORMAT}（DashScope 标准 PCM 流；"
            f"实得 {block.get('format')!r}）。")
        self.assertTrue(
            any(BACKUP_KEY_ENV in str(v) for v in block.values()),
            f"{tag} RED: 备份块未声明密钥注入口 {BACKUP_KEY_ENV}——渲染面无法注入 DashScope "
            f"凭据（plan §2.1 api_key_env）。块内容：{block!r}")

    # ================================================================== #
    # DTB-A2 · overlay 开关机制在场 + 默认 EdgeTTS + 备份块并存
    # coverage: DTB-A2 / sourceRefs: plan §2.1（开关默认 EdgeTTS、从 secrets.env 读取）
    # ================================================================== #
    def test_dtb_a2_overlay_switch_defaults_to_edgetts(self):
        """coverage: DTB-A2 — overlay 有 KIDPAL_TTS_SELECTED 开关机制；未设开关时默认
        selected_module.TTS=EdgeTTS，且备份块与 EdgeTTS 块并存（休眠）。「从 secrets.env
        读取」由 DTB-A5 的行为级证据承载（env 剥净、仅 secrets.env 置 AliBL 仍渲染 AliBL）。
        设计态红（现 overlay 无 KIDPAL_TTS_SELECTED）。"""
        tag = "DTB-A2"
        src = _read_text(OVERLAY)
        self.assertTrue(src.strip(), f"{tag} RED: {OVERLAY} 不在场或为空。")
        self.assertIn(
            "KIDPAL_TTS_SELECTED", src,
            f"{tag} RED: apply-xiaozhi-overlay.sh 无 KIDPAL_TTS_SELECTED 开关——selected_module.TTS "
            "仍硬编码 EdgeTTS，无法在不改仓库文件的前提下切到备份。")

        render = _render("default")
        self.assertIsNotNone(
            render["rc"],
            f"{tag} RED(infra): bash 不可用，离线渲染无法执行：{render['stderr']!r}")
        self.assertEqual(
            render["rc"], 0,
            f"{tag} RED: 默认场景离线渲染失败 rc={render['rc']}——渲染面不可用。"
            f"stdout={render['stdout']!r} stderr={render['stderr']!r}")
        doc = _load_yaml(render["text"], self, tag)
        selected = (doc.get("selected_module") or {}).get("TTS") \
            if isinstance(doc, dict) else None
        self.assertEqual(
            str(selected), "EdgeTTS",
            f"{tag} RED: 未设 KIDPAL_TTS_SELECTED 时 selected_module.TTS ≠ EdgeTTS"
            f"（实得 {selected!r}）——默认必须保持 edge-tts 主路径。")
        tts_blocks = doc.get("TTS") or {}
        self.assertIn(
            "AliBL", tts_blocks,
            f"{tag} RED: 默认（EdgeTTS）渲染产物无 TTS.AliBL 块——备份块须与 EdgeTTS 块并存"
            "（休眠），否则切到备份时块缺失且 manifest 备份锚在默认部署恒漂移。")

    # ================================================================== #
    # DTB-A3 · 非法开关值拒绝渲染（非零退出、不写产物）
    # coverage: DTB-A3 / sourceRefs: plan §2.1（非法 provider 名 = 语音全哑，必须渲染时拦截）
    # ================================================================== #
    def test_dtb_a3_illegal_switch_value_refuses_render(self):
        """coverage: DTB-A3 — KIDPAL_TTS_SELECTED 为非法值（不在 {EdgeTTS, AliBL}）时
        拒绝渲染：非零退出、不写 .config.yaml。设计态红（现开关被忽略 → 正常出产物）。"""
        tag = "DTB-A3"
        render = _render("illegal")
        self.assertIsNotNone(
            render["rc"],
            f"{tag} RED(infra): bash 不可用，离线渲染无法执行：{render['stderr']!r}")
        self.assertNotEqual(
            render["rc"], 0,
            f"{tag} RED: 非法开关值（BogusTTS）未拒绝渲染 rc={render['rc']}——非法 provider "
            "名会让每次建连的 TTS 初始化抛异常（语音全哑），必须在渲染时非零退出拦截。")
        self.assertFalse(
            render["exists"],
            f"{tag} RED: 非法开关值仍写出渲染产物 {OVERLAY.with_name('.config.yaml').name}"
            "——拒绝渲染必须 fail-closed 不落产物。")
        self.assertTrue(
            render["stderr"].strip(),
            f"{tag} RED: 拒渲染无 stderr 说明——运维切换出错时无从辨识原因。")

    # ================================================================== #
    # DTB-A4 · 选中备份而 DASHSCOPE_API_KEY 为空拒绝渲染
    # coverage: DTB-A4 / sourceRefs: plan §2.1（内置 provider 在 key 为空时初始化失败）
    # ================================================================== #
    def test_dtb_a4_backup_without_key_refuses_render(self):
        """coverage: DTB-A4 — KIDPAL_TTS_SELECTED=AliBL 而 DASHSCOPE_API_KEY 为空时拒绝
        渲染：非零退出、不写 .config.yaml。设计态红（现开关被忽略 → 正常出产物）。"""
        tag = "DTB-A4"
        render = _render("alibl_nokey")
        self.assertIsNotNone(
            render["rc"],
            f"{tag} RED(infra): bash 不可用，离线渲染无法执行：{render['stderr']!r}")
        self.assertNotEqual(
            render["rc"], 0,
            f"{tag} RED: 选中备份（AliBL）但 DASHSCOPE_API_KEY 为空时未拒绝渲染 "
            f"rc={render['rc']}——内置 alibl_stream provider 在 key 为空时每次建连初始化失败，"
            "必须在渲染时非零退出拦截。")
        self.assertFalse(
            render["exists"],
            f"{tag} RED: 选中备份但缺 key 仍写出渲染产物——拒绝渲染必须 fail-closed 不落产物。")
        self.assertTrue(
            render["stderr"].strip(),
            f"{tag} RED: 缺 key 拒渲染无 stderr 说明——运维切换出错时无从辨识原因。")

    # ================================================================== #
    # DTB-A5 · 备份块渲染三键 + selected_module.TTS=AliBL + 密钥注入
    # coverage: DTB-A5 / sourceRefs: requirements v1.74 NFR-SEC-2 ⑥、plan §2.1/§2.2
    # ================================================================== #
    def test_dtb_a5_backup_block_rendered_on_switch(self):
        """coverage: DTB-A5 — 选中 AliBL 且 key 在位：渲染产物 selected_module.TTS=AliBL，
        TTS.AliBL 块出 type=alibl_stream + model/voice/format 三键，api_key 注入为桩密钥值，
        且 EdgeTTS 块仍在（并存，不回退主路径）。设计态红（现渲染 EdgeTTS、无 AliBL 块）。"""
        tag = "DTB-A5"
        render = _render("alibl")
        self.assertIsNotNone(
            render["rc"],
            f"{tag} RED(infra): bash 不可用，离线渲染无法执行：{render['stderr']!r}")
        self.assertEqual(
            render["rc"], 0,
            f"{tag} RED: AliBL 场景离线渲染失败 rc={render['rc']}——合法备份切换应成功渲染。"
            f"stdout={render['stdout']!r} stderr={render['stderr']!r}")
        doc = _load_yaml(render["text"], self, tag)
        selected = (doc.get("selected_module") or {}).get("TTS") \
            if isinstance(doc, dict) else None
        self.assertEqual(
            str(selected), "AliBL",
            f"{tag} RED: KIDPAL_TTS_SELECTED=AliBL 时 selected_module.TTS ≠ AliBL"
            f"（实得 {selected!r}）——开关未驱动 provider 选择。")
        tts_blocks = doc.get("TTS") or {}
        self.assertIn(
            "AliBL", tts_blocks,
            f"{tag} RED: 渲染产物无 TTS.AliBL 块——备份 provider 配置未渲染。")
        block = tts_blocks.get("AliBL") or {}
        typev = block.get("type") if block.get("type") is not None else block.get("provider")
        self.assertEqual(
            str(typev), BACKUP_TYPE,
            f"{tag} RED: TTS.AliBL.type ≠ {BACKUP_TYPE}（实得 {typev!r}）——引擎 "
            "initialize_tts 按 type 装载 provider，type 错 = 不支持的 TTS 类型。")
        self.assertEqual(
            str(block.get("model")), BACKUP_MODEL,
            f"{tag} RED: 渲染块 model ≠ {BACKUP_MODEL}（实得 {block.get('model')!r}）。")
        self.assertEqual(
            str(block.get("voice")), BACKUP_VOICE,
            f"{tag} RED: 渲染块 voice ≠ {BACKUP_VOICE}（实得 {block.get('voice')!r}）。")
        self.assertEqual(
            str(block.get("format")), BACKUP_FORMAT,
            f"{tag} RED: 渲染块 format ≠ {BACKUP_FORMAT}（实得 {block.get('format')!r}）。")
        self.assertEqual(
            str(block.get("api_key")), STUB_DASHSCOPE_KEY,
            f"{tag} RED: 渲染块 api_key ≠ 桩密钥值（实得 {block.get('api_key')!r}）——"
            "$DASHSCOPE_API_KEY 未从 secrets.env 注入渲染块（密钥为空/未展开 = 备份建连失败）。")
        self.assertIn(
            "EdgeTTS", tts_blocks,
            f"{tag} RED: 选中备份后 EdgeTTS 块消失——备份须 additive 与主路径块并存（回切安全）。")

    # ================================================================== #
    # DTB-A6 · manifest .config.yaml 备份锚 + 锚↔渲染产物一致
    # coverage: DTB-A6 / sourceRefs: plan §2.1、manifest 单一事实源（261013 纪律）
    # ================================================================== #
    def test_dtb_a6_manifest_config_yaml_backup_anchor(self):
        """coverage: DTB-A6 — manifest 的 .config.yaml（verify=marker）锚集含备份锚，
        且该锚命中默认离线渲染产物（锚↔产物一致：marker 对账面真实存在）。设计态红
        （现锚集无备份锚）。"""
        tag = "DTB-A6"
        self.assertTrue(MANIFEST.is_file(), f"{tag} RED: {MANIFEST} 不在场。")
        doc = _load_yaml(_read_text(MANIFEST), self, tag)
        anchors: list[str] = []
        for entry in (doc.get("entries") or []) if isinstance(doc, dict) else []:
            if not isinstance(entry, dict):
                continue
            if str(entry.get("dst") or "").endswith(".config.yaml") \
                    and entry.get("verify") == "marker":
                anchors.extend(str(a) for a in (entry.get("anchors") or []))
        self.assertTrue(
            anchors,
            f"{tag} RED: manifest 无 .config.yaml marker 条目/锚集——渲染件无核验面。")
        backup_anchors = [
            a for a in anchors if any(tok in a for tok in BACKUP_ANCHOR_TOKENS)]
        self.assertTrue(
            backup_anchors,
            f"{tag} RED: manifest .config.yaml 锚集不含备份锚（候选 "
            f"{list(BACKUP_ANCHOR_TOKENS)}；现锚集 {anchors}）——备份块漂移时 verify-deploy.sh "
            "无该块核验锚（D21-A1 同型病史：渲染产物无对账面）。")
        # 锚↔渲染产物一致：备份锚须命中默认（EdgeTTS）渲染产物。
        render = _render("default")
        self.assertEqual(
            render["rc"], 0,
            f"{tag} RED: 默认场景离线渲染失败 rc={render['rc']}（前置），无法核验锚↔产物。")
        for anchor in backup_anchors:
            self.assertIn(
                anchor, render["text"],
                f"{tag} RED: 备份锚 {anchor!r} 未命中默认离线渲染产物——锚集与渲染面脱钩"
                "（备份休眠态 live verify-deploy.sh 必报漂移；备份块须在默认态也渲染）。")

    # ================================================================== #
    # DTB-A7 · tts_probe.py 备份目标 + alibl_stream.py 前置 + 密钥经 -e
    # coverage: DTB-A7 / sourceRefs: plan §2.2、TECH-261023-edge-tts-drm-single-point
    # ================================================================== #
    def test_dtb_a7_probe_backup_target(self):
        """coverage: DTB-A7 — tts_probe.py 含备份目标（AliBL，从 live 渲染产物 .config.yaml
        读取）+ 容器内 alibl_stream.py 在位前置检查 + 密钥经 docker exec -e 注入（env 传参，
        不进命令行参数）。源锚代理（离线无 docker/ECS）。设计态红（现仅 edge 目标）。"""
        tag = "DTB-A7"
        self.assertTrue(TTS_PROBE.is_file(),
                        f"{tag} RED: {TTS_PROBE} 不在位（包一文件缺失）。")
        src = _read_text(TTS_PROBE)
        self.assertTrue(src.strip(), f"{tag} RED: {TTS_PROBE} 为空。")
        # ① 备份目标：AliBL 块 + 从 live 渲染产物读取。
        self.assertIn(
            "AliBL", src,
            f"{tag} RED: tts_probe.py 无备份目标（TTS.AliBL）——备份可用性从不演练会悄悄失效。")
        self.assertIn(
            ".config.yaml", src,
            f"{tag} RED: tts_probe.py 未从 live 渲染产物 .config.yaml 读取备份配置——备份目标须"
            "按部署实渲染值探测（模型/音色/格式从产物读，不另抄）。")
        # ② 前置检查：容器内 alibl_stream.py 在位（镜像升级改没 provider = 备份降级）。
        self.assertIn(
            "alibl_stream.py", src,
            f"{tag} RED: tts_probe.py 缺容器内 alibl_stream.py 在位前置检查——镜像升级删掉 provider "
            "时按协议直连探针抓不到（备份降级），必须在探测前先验文件在场。")
        self.assertTrue(
            re.search(r"(test\s+-[ef]\b|isfile|os\.path\.exists|\.exists\(\)|exists\s*\()", src),
            f"{tag} RED: tts_probe.py 无文件在位判断语句（test -f / isfile / os.path.exists 等）"
            "——alibl_stream.py 前置检查未真正实现。")
        # ③ 密钥经 docker exec -e（或 --env）注入（env 传参机制在场；不进命令行参数）。
        self.assertTrue(
            ("-e" in src) or ("--env" in src),
            f"{tag} RED: tts_probe.py 未用 docker exec -e/--env 注入备份密钥——密钥若走命令行参数会"
            "进进程列表/ps，必须经 -e 环境变量传入。")
        self.assertIn(
            BACKUP_KEY_ENV, src,
            f"{tag} RED: tts_probe.py 未引用 {BACKUP_KEY_ENV}——备份密钥注入口缺失。")
        # ④ must-stay-green 半：既有 edge 三态判定不被拆。
        self.assertIn(
            "edge", src.lower(),
            f"{tag} RED: tts_probe.py 丢失 edge 目标——备份目标为 additive，不得拆既有主路径判定。")

    # ================================================================== #
    # DTB-A8 · README 切换手册
    # coverage: DTB-A8 / sourceRefs: plan §2.3（切换 = 改开关 + 重跑 overlay + 重启引擎 + 回切）
    # ================================================================== #
    def test_dtb_a8_readme_switch_manual(self):
        """coverage: DTB-A8 — README 有 TTS 备份切换手册：改 secrets.env 的
        KIDPAL_TTS_SELECTED → 重跑 apply-xiaozhi-overlay.sh → docker restart 引擎；含回切
        步骤与切后显示面复验提示。源锚代理。设计态红（现无切换手册）。"""
        tag = "DTB-A8"
        body = _read_text(README)
        self.assertTrue(body.strip(), f"{tag} RED: {README} 不在场或为空。")
        self.assertIn(
            "KIDPAL_TTS_SELECTED", body,
            f"{tag} RED: README 切换手册未点名开关 KIDPAL_TTS_SELECTED——人工切换无操作入口。")
        self.assertIn(
            "apply-xiaozhi-overlay", body,
            f"{tag} RED: README 切换手册未含「重跑 apply-xiaozhi-overlay.sh」步——改开关后不重渲染"
            "不生效。")
        self.assertTrue(
            re.search(r"docker\s+restart", body),
            f"{tag} RED: README 切换手册未含「docker restart」引擎重启步——overlay 生效需重启引擎"
            "（切换期间设备全断、几秒后自动重连）。")
        self.assertTrue(
            ("EdgeTTS" in body)
            and any(w in body for w in ("切回", "回切", "回退", "回滚")),
            f"{tag} RED: README 切换手册缺回切步骤（切回 EdgeTTS）——只写切换不写回切，"
            "备份演习失败时无退路。")
        self.assertTrue(
            ("display" in body.lower()) or ("画面" in body),
            f"{tag} RED: README 切换手册缺显示面复验提示——双流 provider 与 display 剥离的配合"
            "从未验证，切换演习必须触发一轮出画面的对话确认下发正常。")

    # ---- standalone infeasible seam 诚实申报（非断言）------------------- #
    # TTS 真实出声 / 双流 provider 与 display 剥离配合 / 探针运行期 argv 形状 / live marker
    # 真实核验 —— 均为 host 不可判行为，归运维轮切换演习（DTB-X5），本件不落假断言。


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)