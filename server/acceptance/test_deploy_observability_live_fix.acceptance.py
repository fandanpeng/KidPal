"""Frozen acceptance tests — TaskPackage 261212-deploy-observability-live-fix
（rigor=lite / riskTier=medium / sourceType=regression；plan =
delivery/taskpackages/261212-deploy-observability-live-fix/plan.md）

subsystem = `server/deploy` live 首铺收口（三处默认路径 / 静默失败缺陷 + 备份音色定选 +
overlay 注释密钥插值）。触发证据 = 261211 两包 live 首铺自检与探针实测（ECS 2026-12-12
03:42–03:47 CST，deploy-clone @ e69919ca）。

覆盖 AC：DOL-A1 .. DOL-A6（plan §3.2 验收表）。live 段 DOL-L1..L4 归主线程运维轮，不在本件、
不 auto-run。音色变更（`longanhuan_v3.1` → `longwan_v3.1`）由修订后的 DTB-A1 与 DTB-A5 承载
（见 test_dashscope_tts_backup.acceptance.py），不在 DOL 内重复设条目。

冻结信息
  changeId : 261212-deploy-observability-live-fix
  冻结日期 : 2026-12-12（acceptance-author）
  写域     : 本件 = 本包唯一新增冻结验收写点；builder/fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

===========================================================================
条目 × 覆盖（机器可识别；方法名带 DOL 编号）：
  · DOL-A1  test_dol_a1_default_base_dir_is_engine_deploy_dir
        env 剥净三变量，假 docker 真跑 engine_patch_check.py（alerts 开）→ 读
        engine-patch.json，expected_mounts[*].source 全部以「manifest.yaml 中
        server/deploy/docker-compose.yml 条目 dst 的父目录」开头（期望目录测试内从
        manifest 现推、不写死）。设计态红。
  · DOL-A2  test_dol_a2_explicit_compose_file_still_wins
        KIDPAL_COMPOSE_FILE 指向 tempfile 目录中的 compose 副本时 sources 全部落在该
        临时目录（显式覆盖仍优先，must-stay-green 回归护栏）。现态绿。
  · DOL-A3  test_dol_a3_default_base_missing_source_fails_loud
        默认基目录下挂载源在 host 不存在 → 退出码 1、输出含「宿主挂载源缺失」与引擎部署
        目录路径；不得 exit 2、不得静默回退脚本同目录。设计态红。
  · DOL-A4  test_dol_a4_tts_probe_default_secrets_path
        函数级：tts_probe.py 默认 secrets 路径 = manifest 现推的引擎部署目录 +
        /secrets.env（常量值 + 私有解析函数行为）；优先级 env DASHSCOPE_API_KEY >
        KIDPAL_SECRETS 文件。只涉路径与桩值，不读取/打印真实密钥。设计态红。
  · DOL-A5  test_dol_a5_deploy_sh_timer_enable_failure_visible
        deploy.sh 两个 timer 的 systemctl enable --now 不再匹配 2>/dev/null 加 || true
        的抑制形态；失败分支输出含 WARN 与 timer 名；成功路径不变（daemon-reload 与两个
        timer 启用语句在场，DOB-A5 五源锚保持命中）。设计态红。
  · DOL-A6  test_dol_a6_overlay_comment_not_interpolated
        离线真跑 apply-xiaozhi-overlay.sh（桩 secrets.env）→ 渲染产物中桩密钥值恰好出现
        2 次（AliBL 的 api_key: 行 + Qwen3ASRFlash 行），注释行为字面
        $DASHSCOPE_API_KEY。设计态红（现为 3 次）。

===========================================================================
强度申报（契约条目 → 承载断言 → 性质档）：
  · DOL-A1  默认 compose 相对路径基 = 引擎部署目录
        → test_dol_a1_* → 行为级（假 docker 可执行子进程真跑真脚本，读真实状态件；
          期望目录从 manifest 现推，断言只核 source 前缀、不要求宿主文件存在）
  · DOL-A2  env 覆盖仍优先（must-stay-green）
        → test_dol_a2_* → 行为级（同上；显式文件基目录 = 该文件所在目录）
  · DOL-A3  降级 fail-loud（不静默回退）
        → test_dol_a3_* → 行为级（真实退出码 + 真实输出文本；缺源判红）
  · DOL-A4  备份探针默认密钥路径
        → test_dol_a4_* → 机制级+行为级（导入模块核 DEFAULT_ENGINE_DEPLOY_DIR 常量值 +
          私有解析函数在重定向基目录下的真实读出；优先级为行为级桩值对账）
  · DOL-A5  timer enable 失败可见
        → test_dol_a5_* → 源锚代理（离线无 systemd，读 deploy.sh 源文本；不执行 bash）
  · DOL-A6  渲染产物注释不插值密钥
        → test_dol_a6_* → 行为级（真跑 bash overlay + 桩 secrets.env，真实渲染产物文本）

缺口（承载断言强度低于 plan 期望处，逐条；不猜、不静默）：
  1. DOL-A5 是源锚代理：离线无 systemd/ECS，不执行 deploy.sh、不真跑 systemctl；「失败
     时 WARN 可见」以「enable 调用去抑制 + WARN 语句与 timer 名同现」承载。真实首铺 timer
     启用失败路径归 live 段 DOL-L3。
  2. DOL-A1/A3 依赖「host 上不存在 manifest 现推的引擎部署目录」；本件不在 ECS 上跑
     （plan §5/§8 明示）。A3 在 host 上该目录存在时 skipTest 诚实跳过，不伪造红/绿。
  3. DOL-A4 默认 secrets 路径以「模块常量 DEFAULT_ENGINE_DEPLOY_DIR 的值为 manifest 目录」+
     「重定向基目录后私有解析函数读到该目录下 secrets.env」承载（桩值，零真密钥）；plan 明示
     常量名 = DEFAULT_ENGINE_DEPLOY_DIR，本件以其为源锚锚点。真实 live secrets 路径生效归
     DOL-L2。
  4. 假 docker 的 inspect/exec/logs 恒返回健康/空态（mounts=[]）；DOL-A1/A2 只断言状态件的
     expected_mounts[*].source 前缀，不依赖 docker 侧挂载对账是否绿；DOL-A3 只锚「缺源判红 +
     引擎部署目录路径出现」，不锚 docker 挂载 finding 的具体条数。若 builder 的
     engine_patch_check.py 子命令调用形状（inspect --format / exec 命令串）与本件假 docker
     假定不符，属**本件 fixture 缺陷**（§6 允许修 fixture），应在不改断言语义前提下对齐。

fixture 自含性声明：全部断言直读仓内制品（仓根由 __file__ 显式推导，不依赖调用点 cwd）；
行为级测试自建 tempfile 目录并内嵌生成假 docker 可执行 / 桩 secrets.env；engine_patch_check
经 sys.executable 子进程真跑（假 docker 落 PATH + cwd 指向假 docker 目录，Windows 手法同
test_deploy_observability_batch.acceptance.py），overlay 经 bash 子进程真跑。零网络、零真
docker/systemd、零第三方服务、零真实凭据。路径比较一律先做 `_canon`（分隔符归一并剥盘符）
——Windows 宿主上脚本的 os.path.abspath 会带盘符，语义仍是引擎部署目录，故不据盘符判红。
行为 seam 驱动方对账：engine_patch_check ← verify-deploy.sh / systemd timer（live）；假
docker ← engine_patch_check 的 subprocess（本件驱动）；tts_probe ← systemd timer（live）；
deploy.sh ← 运维 / deploy.sh --first-run（live）；overlay ← deploy.sh（live）。本件真跑
check / probe 解析函数 / overlay，其余接线语义归源锚代理，真实 live 生效归运维轮。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \
      acceptance/test_deploy_observability_live_fix.acceptance.py
  （standalone: python 本文件）

红基线（冻结时点 2026-12-12，builder 未动工；实测）：
  · 本件单跑（cd server && python -m pytest -q --import-mode=importlib -m "not live" \
      acceptance/test_deploy_observability_live_fix.acceptance.py）：
    **5 failed / 1 passed**。
      - 1 passed = DOL-A2（must-stay-green：显式 KIDPAL_COMPOSE_FILE 基目录 = 该文件所在目录，
        现态即成立）。
      - 5 failed = DOL-A1/A3/A4/A5/A6 设计态红：A1 默认基目录仍取脚本同目录（source 落
        server/deploy，非引擎部署目录）；A3 静默回退脚本同目录 → 源在场 → 无「宿主挂载源缺失」；
        A4 tts_probe.py 无 DEFAULT_ENGINE_DEPLOY_DIR 常量；A5 deploy.sh 两个 timer enable 仍带
        2>/dev/null || true；A6 渲染产物桩密钥出现 3 次（注释行被插值）。逐条均为断言失败，无
        collection error、无环境/测试自身错误。
  · 两件联跑（本件 + test_dashscope_tts_backup.acceptance.py，命令同 taskpackage
    redBaselineCommand）：**7 failed / 7 passed** —— 7 红 = DOL-A1/A3/A4/A5/A6 + DTB-A1/A5
    （DTB 音色重钉；见该件修订记录）。
  · 全量 server/acceptance 离线（仓根起 `python -m pytest -q --import-mode=importlib
    -m "not live" server/acceptance`）：**7 failed / 562 passed / 9 deselected / 1 warning /
    45 subtests passed**（65.14s）——对照上游基线 @bedd296a（563 passed / 0 failed /
    9 deselected / 1 warning / 45 subtests passed）：562 = 563 − 2（DTB-A1/A5 重钉转红）+
    1（DOL-A2 绿）；7 红**全部**落在本包两件、且全是断言失败而非 error，零其它 suite 回退。
"""

from __future__ import annotations

import importlib.util
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

try:
    import yaml  # manifest 现推引擎部署目录的前置；缺席 = infra 红
    _HAS_YAML = True
except ImportError:  # pragma: no cover
    _HAS_YAML = False

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"

ENGINE_CHECK = DEPLOY / "engine_patch_check.py"
TTS_PROBE = DEPLOY / "tts_probe.py"
DEPLOY_SH = DEPLOY / "deploy.sh"
MANIFEST = DEPLOY / "manifest.yaml"
COMPOSE = DEPLOY / "docker-compose.yml"
OVERLAY = DEPLOY / "apply-xiaozhi-overlay.sh"

CHANGE_ID = "261212-deploy-observability-live-fix"

# 桩 secrets.env 固定值（零真凭据；device token ≥22 字符满足 overlay 决策22 守卫）。
STUB_DEVICE_TOKEN = "DOL-OFFLINE-RENDER-TOKEN-0123456789ABCDEF"
STUB_DASHSCOPE_KEY = "sk-dol-a6-stub-backup-key-0001"

_SUBS = ("inspect", "exec", "logs", "ps", "version", "compose", "container", "info")

# 假 docker（engine_patch_check 驱动）：inspect Mounts 恒空（[]）、Running=true、
# StartedAt 固定；exec：edge_tts 版本/文件查询给健康态，md5sum 给占位（仅在宿主源存在时
# 才会被调用，A1/A2 的期望宿主源在 host 不存在，故 md5sum 分支基本不触发）；logs 给
# display-strip 标记行（marker=present）。除被断言项外恒健康，令差异只来自本包改动。
_DOCKER_SHIM = r'''import json, os, sys

CONTAINER = os.environ.get('FAKE_DOCKER_CONTAINER', 'xiaozhi-esp32-server')
EDGE_VER = os.environ.get('FAKE_DOCKER_EDGE_VERSION', '7.3.1')
EDGE_DIR = '/usr/local/lib/python3.10/site-packages/edge_tts'
STARTED_AT = '2020-01-01T00:00:00Z'


def _fmt(args):
    i = 0
    while i < len(args):
        if args[i] in ('--format', '-f') and i + 1 < len(args):
            return args[i + 1]
        i += 1
    return None


def _inspect(args):
    fmt = _fmt(args) or ''
    if 'Mounts' in fmt:
        print('[]')
    elif 'StartedAt' in fmt:
        print(STARTED_AT)
    elif 'Running' in fmt:
        print('true')
    else:
        print('{}')
    return 0


def _exec(args):
    cmd = ' '.join(args)
    if 'edge_tts' in cmd or 'edge-tts' in cmd:
        if '__file__' in cmd:
            print(EDGE_DIR + '/__init__.py')
        else:
            print(EDGE_VER)
        return 0
    if 'md5sum' in cmd:
        print('00000000000000000000000000000000  /x')
        return 0
    print('')
    return 0


def _logs(args):
    sys.stdout.write(STARTED_AT[:-1] + '.000000000Z kidpal display-strip patch active\n')
    return 0


def main():
    a0 = os.path.basename(sys.argv[0])
    raw = sys.argv[1:]
    known = set(('inspect', 'exec', 'logs', 'ps', 'version', 'compose', 'container', 'info'))
    if a0 in known:
        sub, args = a0, raw
    else:
        if raw and raw[0] == 'docker':
            raw = raw[1:]
        sub = raw[0] if raw else ''
        args = raw[1:] if raw else []
    if sub == 'container' and args and args[0] in ('inspect', 'exec', 'logs'):
        sub, args = args[0], args[1:]
    if sub == 'inspect':
        return _inspect(args)
    if sub == 'exec':
        return _exec(args)
    if sub == 'logs':
        return _logs(args)
    if sub == 'version':
        print('Docker version 24.0.0, build fake')
        return 0
    print('')
    return 0


if __name__ == '__main__':
    sys.exit(main())
'''


# --------------------------------------------------------------------------- #
# helpers（仓根由 __file__ 显式推导）
# --------------------------------------------------------------------------- #

def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _canon(p) -> str:
    """路径归一供前缀比较：反斜杠→正斜杠，剥字面 './' 前缀，剥 Windows 盘符
    （`C:` / `c:`）。剥盘符是必要的——Windows 宿主上脚本的 os.path.abspath 会给
    /opt/... 目录加上盘符，语义仍是引擎部署目录，不据盘符判红。"""
    s = str(p or "").strip().replace("\\", "/")
    if s.startswith("./"):
        s = s[2:]
    m = re.match(r"^[A-Za-z]:", s)
    if m:
        s = s[2:]
    return s


def _install_fake_docker(bindir: Path) -> None:
    if sys.platform == "win32":
        assert sys.executable, "sys.executable 为空，无法造假 docker"
        shutil.copyfile(sys.executable, str(bindir / "docker.exe"))
        for sub in _SUBS:
            (bindir / sub).write_text(_DOCKER_SHIM, encoding="utf-8", newline="\n")
    else:
        shim = bindir / "shim.py"
        shim.write_text(_DOCKER_SHIM, encoding="utf-8", newline="\n")
        wrapper = bindir / "docker"
        wrapper.write_text(
            '#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, shim),
            encoding="utf-8", newline="\n")
        wrapper.chmod(0o755)


def _rmtree_retry(path: Path) -> None:
    for _ in range(10):
        try:
            shutil.rmtree(str(path))
            return
        except FileNotFoundError:
            return
        except PermissionError:
            time.sleep(0.2)
    shutil.rmtree(str(path), ignore_errors=True)


# --------------------------------------------------------------------------- #
# 主验收（host，offline）
# --------------------------------------------------------------------------- #

class DeployObservabilityLiveFixAcceptance(unittest.TestCase):

    maxDiff = None

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-dol-"))
        self.bindir = self.tmp / "bin"
        self.bindir.mkdir()
        _install_fake_docker(self.bindir)

    def tearDown(self):
        _rmtree_retry(self.tmp)

    # -- manifest 现推引擎部署目录（不写死 /opt/kidpal/...） ----------------- #
    def _engine_deploy_dir(self) -> str:
        if not _HAS_YAML:
            self.fail("DOL RED(infra): PyYAML 不在位 —— 无法从 manifest 现推引擎部署目录。")
        self.assertTrue(MANIFEST.is_file(), f"DOL RED: {MANIFEST} 不在场。")
        try:
            doc = yaml.safe_load(MANIFEST.read_text(encoding="utf-8")) or {}
        except Exception as e:  # noqa: BLE001
            self.fail(f"DOL RED: manifest.yaml 解析失败: {e!r}")
        for e in (doc.get("entries") or []) if isinstance(doc, dict) else []:
            if not isinstance(e, dict):
                continue
            if _canon(e.get("src")).endswith("server/deploy/docker-compose.yml"):
                dst = _canon(e.get("dst"))
                self.assertTrue(dst.endswith("docker-compose.yml"),
                                f"DOL RED: docker-compose.yml 条目 dst 异常：{e.get('dst')!r}")
                return posixpath.dirname(dst)
        self.fail("DOL RED: manifest 未登记 server/deploy/docker-compose.yml —— 无法现推引擎"
                  "部署目录（本件期望基目录的来源缺失）。")

    # -- 驱动 engine_patch_check（假 docker 真跑） -------------------------- #
    def _base_env(self) -> dict:
        env = dict(os.environ)
        for var in ("KIDPAL_COMPOSE_FILE", "KIDPAL_COMPOSE", "KIDPAL_DEPLOY_DIR"):
            env.pop(var, None)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return env

    def _run_engine(self, alerts: Path, env: dict):
        alerts.mkdir(parents=True, exist_ok=True)
        env = dict(env)
        env["KIDPAL_ALERTS_DIR"] = str(alerts)
        # cwd = 假 docker 目录（Windows CreateProcess 手法：python 把首个非选项参数当脚本名，
        # 须以该目录为 cwd 才找得到 inspect/exec/logs 同名文件）。
        return subprocess.run(
            [sys.executable, str(ENGINE_CHECK)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(self.bindir), env=env, timeout=180,
        )

    def _read_state(self, alerts: Path, tag: str) -> dict:
        state_path = alerts / "engine-patch.json"
        self.assertTrue(state_path.is_file(),
                        f"{tag} RED: 状态件 {state_path} 未落盘（脚本未跑完 / 提前 exit 2？）。")
        try:
            return json.loads(state_path.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            self.fail(f"{tag} RED: 状态件 JSON 解析失败: {e!r}")

    # ================================================================== #
    # DOL-A1 · 默认 compose 相对路径基 = 引擎部署目录
    # coverage: DOL-A1 / sourceRefs: 261211 live 首铺实测（plan §1 缺陷 1）
    # ================================================================== #
    def test_dol_a1_default_base_dir_is_engine_deploy_dir(self):
        """coverage: DOL-A1 — env 剥净三变量、假 docker 真跑 engine_patch_check.py（alerts 开）；
        状态件 engine-patch.json 的 expected_mounts[*].source 全部以「manifest 中
        server/deploy/docker-compose.yml 条目 dst 的父目录」开头（从 manifest 现推，不写死）。
        设计态红（现默认基目录 = 脚本同目录 = server/deploy）。"""
        tag = "DOL-A1"
        deploy_dir = self._engine_deploy_dir()
        alerts = self.tmp / "alerts-a1"
        env = self._base_env()  # 剥净 KIDPAL_COMPOSE_FILE / KIDPAL_COMPOSE / KIDPAL_DEPLOY_DIR
        proc = self._run_engine(alerts, env)
        state = self._read_state(alerts, tag)

        mounts = state.get("expected_mounts") or []
        self.assertTrue(
            mounts,
            f"{tag} RED: 状态件 expected_mounts 为空 —— 期望挂载集未从 compose 现推。"
            f"rc={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
        prefix = _canon(deploy_dir).rstrip("/") + "/"
        for m in mounts:
            src = m.get("source") if isinstance(m, dict) else None
            self.assertIsNotNone(src, f"{tag} RED: expected_mounts 条目缺 source：{m!r}")
            self.assertTrue(
                _canon(src).startswith(prefix),
                f"{tag} RED: expected_mounts.source={src!r} 未落在引擎部署目录 {deploy_dir} 下"
                f"（基准前缀 {prefix!r}）——默认基目录仍取脚本同目录而非 live 引擎部署目录，"
                "next 次自检会对 5 条 mount 假红。")

    # ================================================================== #
    # DOL-A2 · env 覆盖仍优先（must-stay-green）
    # coverage: DOL-A2 / sourceRefs: 261211 live 实测（KIDPAL_COMPOSE_FILE 指向 live 全绿）
    # ================================================================== #
    def test_dol_a2_explicit_compose_file_still_wins(self):
        """coverage: DOL-A2 — KIDPAL_COMPOSE_FILE 指向 tempfile 目录中的 compose 副本时，
        expected_mounts[*].source 全部落在该临时目录（显式覆盖=全权，基目录=该文件所在目录）。
        现态绿回归护栏。"""
        tag = "DOL-A2"
        copy_dir = self.tmp / "compose-copy"
        copy_dir.mkdir()
        tmp_compose = copy_dir / "docker-compose.yml"
        shutil.copyfile(str(COMPOSE), str(tmp_compose))

        alerts = self.tmp / "alerts-a2"
        env = self._base_env()
        env["KIDPAL_COMPOSE_FILE"] = str(tmp_compose)
        proc = self._run_engine(alerts, env)
        state = self._read_state(alerts, tag)

        mounts = state.get("expected_mounts") or []
        self.assertTrue(
            mounts,
            f"{tag} RED: 状态件 expected_mounts 为空（显式 compose 副本未被解析）。"
            f"rc={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
        base = _canon(copy_dir).rstrip("/") + "/"
        for m in mounts:
            src = m.get("source") if isinstance(m, dict) else None
            self.assertIsNotNone(src, f"{tag} RED: expected_mounts 条目缺 source：{m!r}")
            self.assertTrue(
                _canon(src).startswith(base),
                f"{tag} RED: 显式 KIDPAL_COMPOSE_FILE 场景下 source={src!r} 未落在临时目录"
                f"{copy_dir} 下（基准前缀 {base!r}）——显式覆盖不再优先，破坏了既有"
                "「live 手工指定 compose 全绿」的用法。")

    # ================================================================== #
    # DOL-A3 · 默认基目录下挂载源缺失 → fail-loud（不静默回退）
    # coverage: DOL-A3 / sourceRefs: 261211 live 首铺实测（plan §1 缺陷 1、§2.1）
    # ================================================================== #
    def test_dol_a3_default_base_missing_source_fails_loud(self):
        """coverage: DOL-A3 — 默认基目录（引擎部署目录）下挂载源在 host 不存在时，退出码 1、
        输出含「宿主挂载源缺失」与引擎部署目录路径；不得 exit 2、不得静默回退脚本同目录。
        设计态红（现静默回退脚本同目录 → 源在场 → 无「宿主挂载源缺失」）。"""
        tag = "DOL-A3"
        deploy_dir = self._engine_deploy_dir()
        # 本件属离线验收，不在 ECS 上跑（plan §5/§8）：host 上该目录存在则诚实跳过。
        if Path(deploy_dir).exists():
            self.skipTest(
                f"DOL-A3 需要 host 上不存在 {deploy_dir}（本机存在则跳过；该离线验收不在 ECS 上跑）")

        alerts = self.tmp / "alerts-a3"
        env = self._base_env()  # 剥净三变量 → 默认基目录
        proc = self._run_engine(alerts, env)
        combined = (proc.stdout or "") + "\n" + (proc.stderr or "")

        self.assertEqual(
            proc.returncode, 1,
            f"{tag} RED: 默认基目录下挂载源缺失场景退出码={proc.returncode}（期望 1、不得 2、"
            f"不得静默成功）。stdout={proc.stdout!r} stderr={proc.stderr!r}")
        self.assertIn(
            "宿主挂载源缺失", combined,
            f"{tag} RED: 输出未含「宿主挂载源缺失」——缺源未 fail-loud 判红。输出：{combined!r}")
        self.assertIn(
            _canon(deploy_dir).rstrip("/"), _canon(combined),
            f"{tag} RED: 输出未含引擎部署目录路径 {deploy_dir} —— 未按默认基目录展开挂载源"
            f"（疑似静默回退脚本同目录）。输出：{combined!r}")

    # ================================================================== #
    # DOL-A4 · tts_probe.py 默认 secrets 路径 + 密钥优先级
    # coverage: DOL-A4 / sourceRefs: 261211 live 首铺实测（plan §1 缺陷 3、§2.2）
    # ================================================================== #
    def _load_tts_probe(self):
        spec = importlib.util.spec_from_file_location(
            "tts_probe_live_fix_under_test", str(TTS_PROBE))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_dol_a4_tts_probe_default_secrets_path(self):
        """coverage: DOL-A4 — 函数级：tts_probe.py 默认 secrets 路径 = manifest 现推的引擎
        部署目录 + /secrets.env（常量值 + 私有解析函数行为）；优先级 env DASHSCOPE_API_KEY >
        KIDPAL_SECRETS 文件。只涉路径与桩值，零真密钥。设计态红（现默认回落脚本同目录）。"""
        tag = "DOL-A4"
        self.assertTrue(TTS_PROBE.is_file(), f"{tag} RED: {TTS_PROBE} 不在位。")
        deploy_dir = self._engine_deploy_dir()
        mod = self._load_tts_probe()

        # ① 常量 DEFAULT_ENGINE_DEPLOY_DIR 在场且值 = manifest 现推的引擎部署目录。
        self.assertTrue(
            hasattr(mod, "DEFAULT_ENGINE_DEPLOY_DIR"),
            f"{tag} RED: tts_probe.py 无常量 DEFAULT_ENGINE_DEPLOY_DIR —— plan §2.2 要求以它"
            "单源派生默认 secrets/config 路径。")
        self.assertEqual(
            _canon(getattr(mod, "DEFAULT_ENGINE_DEPLOY_DIR")).rstrip("/"),
            _canon(deploy_dir).rstrip("/"),
            f"{tag} RED: DEFAULT_ENGINE_DEPLOY_DIR={getattr(mod, 'DEFAULT_ENGINE_DEPLOY_DIR')!r}"
            f" ≠ manifest 现推引擎部署目录 {deploy_dir!r}。")

        # ② 私有解析函数行为：把默认基目录重定向到临时目录，默认 secrets.env 放桩密钥，
        #    env 与 KIDPAL_SECRETS 剥净 → 解析出的密钥即证明默认文件路径 = <基目录>/secrets.env。
        stub = "sk-dol-a4-default-secret-0001"
        default_dir = self.tmp / "engine-deploy-dir"
        default_dir.mkdir()
        (default_dir / "secrets.env").write_text(
            "DASHSCOPE_API_KEY=%s\n" % stub, encoding="utf-8")
        expected_default_secrets = _canon(posixpath.join(deploy_dir, "secrets.env"))
        patches = {"DEFAULT_ENGINE_DEPLOY_DIR": str(default_dir)}
        # 兼容「派生常量预计算」实现：把值等于默认 secrets 路径的模块常量一并重定向到同一文件。
        for name in dir(mod):
            try:
                val = getattr(mod, name)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(val, str) and _canon(val) == expected_default_secrets:
                patches[name] = str(default_dir / "secrets.env")

        cleared_env = {k: v for k, v in os.environ.items()
                       if k not in ("DASHSCOPE_API_KEY", "KIDPAL_SECRETS")}
        with mock.patch.dict(os.environ, cleared_env, clear=True):
            with mock.patch.multiple(mod, **patches):
                got = mod._resolve_dashscope_key()
        self.assertEqual(
            got, stub,
            f"{tag} RED: 默认密钥解析未读到「<引擎部署目录>/secrets.env」（桩值 {stub!r}，实得"
            f" {got!r}）—— _resolve_dashscope_key 默认文件未指向引擎部署目录 + /secrets.env。")

        # ③ 优先级：env DASHSCOPE_API_KEY > KIDPAL_SECRETS 文件（不同桩值区分）。
        file_secret = "sk-dol-a4-from-secrets-file-0002"
        env_secret = "sk-dol-a4-from-env-0003"
        secrets_file = self.tmp / "priority-secrets.env"
        secrets_file.write_text("DASHSCOPE_API_KEY=%s\n" % file_secret, encoding="utf-8")

        base_clear = {k: v for k, v in os.environ.items()
                      if k not in ("DASHSCOPE_API_KEY", "KIDPAL_SECRETS")}
        with mock.patch.dict(os.environ, dict(base_clear, KIDPAL_SECRETS=str(secrets_file)),
                             clear=True):
            got_file = mod._resolve_dashscope_key()
        self.assertEqual(
            got_file, file_secret,
            f"{tag} RED: KIDPAL_SECRETS 文件密钥未生效（期望 {file_secret!r}，实得 {got_file!r}）。")

        with mock.patch.dict(os.environ, dict(base_clear, KIDPAL_SECRETS=str(secrets_file),
                                              DASHSCOPE_API_KEY=env_secret), clear=True):
            got_env = mod._resolve_dashscope_key()
        self.assertEqual(
            got_env, env_secret,
            f"{tag} RED: env DASHSCOPE_API_KEY 未优先于 KIDPAL_SECRETS 文件（期望 {env_secret!r}，"
            f"实得 {got_env!r}）。")

    # ================================================================== #
    # DOL-A5 · deploy.sh 两个 timer 的 enable 失败可见
    # coverage: DOL-A5 / sourceRefs: 261211 live 首铺实测（plan §1 缺陷 2、§2.3）
    # ================================================================== #
    def test_dol_a5_deploy_sh_timer_enable_failure_visible(self):
        """coverage: DOL-A5 — deploy.sh 两个 timer 的 systemctl enable --now 不再匹配
        2>/dev/null 加 || true 的抑制形态；失败分支输出含 WARN 与 timer 名；成功路径不变
        （daemon-reload 与两个 timer 启用语句在场，DOB-A5 五源锚保持命中）。设计态红。"""
        tag = "DOL-A5"
        src = _read_text(DEPLOY_SH)
        self.assertTrue(src.strip(), f"{tag} RED: {DEPLOY_SH} 不在场或为空。")

        # 成功路径不变 / DOB-A5 五源锚保持命中。
        for anchor in ("kidpal-deploy-drift", "kidpal-tts-probe",
                       "/etc/systemd/system", "daemon-reload", "kidpal-tts-probe.timer"):
            self.assertIn(
                anchor, src,
                f"{tag} RED: deploy.sh 丢失既有源锚 {anchor!r}（DOB-A5 五个源锚须保持命中）。")

        # 抑制形态去除：任何 systemctl enable --now 调用行不得再带 2>/dev/null 或 || true。
        enable_lines = [ln for ln in src.splitlines() if "systemctl enable" in ln and "--now" in ln]
        self.assertTrue(
            enable_lines,
            f"{tag} RED: deploy.sh 无可识别的 systemctl enable --now 语句（成功路径被拆）。")
        for ln in enable_lines:
            self.assertNotIn(
                "2>/dev/null", ln,
                f"{tag} RED: timer enable 仍抑制 stderr（2>/dev/null）—— 失败原因被吞，"
                f"首铺后 timer 静默 disabled：{ln!r}")
            self.assertNotIn(
                "|| true", ln,
                f"{tag} RED: timer enable 仍以 `|| true` 吞掉失败 —— 静默失败无可见性：{ln!r}")

        # 失败分支可见：WARN 语句在场且与 timer 名同现。
        self.assertIn(
            "WARN", src,
            f"{tag} RED: deploy.sh 无 WARN 失败分支 —— timer 启用失败仍无任何输出。")
        self.assertIsNotNone(
            re.search(r"(?i)warn[^\n]*(timer|kidpal-tts-probe|kidpal-deploy-drift|\$t|enable)", src),
            f"{tag} RED: WARN 语句未与 timer 名/启用动作关联 —— 失败可见性无法定位到具体 timer。")

    # ================================================================== #
    # DOL-A6 · overlay 渲染产物注释不插值密钥
    # coverage: DOL-A6 / sourceRefs: 261211-dashscope-tts-backup pod-retro NIT 5
    # ================================================================== #
    def test_dol_a6_overlay_comment_not_interpolated(self):
        """coverage: DOL-A6 — 离线真跑 apply-xiaozhi-overlay.sh（桩 secrets.env）→ 渲染产物中
        桩密钥值恰好出现 2 次（AliBL 的 api_key: 行与 Qwen3ASRFlash 行），注释行为字面
        $DASHSCOPE_API_KEY。设计态红（现注释被插值 → 3 次）。"""
        tag = "DOL-A6"
        self.assertTrue(OVERLAY.is_file(), f"{tag} RED: {OVERLAY} 不在场。")

        secrets = self.tmp / "a6-secrets.env"
        secrets.write_text(
            "\n".join([
                "XIAOZHI_DEVICE_TOKEN=" + STUB_DEVICE_TOKEN,
                "OPENCLAW_TOKEN=stub-openclaw-loopback-token",
                "DASHSCOPE_API_KEY=" + STUB_DASHSCOPE_KEY,
            ]) + "\n", encoding="utf-8")

        root = self.tmp / "a6-render-root"
        env = dict(os.environ)
        env["XIAOZHI_ROOT"] = root.as_posix()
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
            self.fail(f"{tag} RED(infra): bash 不可用，离线渲染无法执行：{e!r}")

        self.assertEqual(
            rc, 0,
            f"{tag} RED: overlay 渲染失败 rc={rc}（默认 EdgeTTS + 键在位应成功渲染）。"
            f"stdout={out!r} stderr={err!r}")
        product = root / ".config.yaml"
        self.assertTrue(product.is_file(),
                        f"{tag} RED: 渲染产物 {product} 缺席。stderr={err!r}")
        text = _read_text(product)

        count = text.count(STUB_DASHSCOPE_KEY)
        self.assertEqual(
            count, 2,
            f"{tag} RED: 桩密钥在渲染产物出现 {count} 次（期望恰 2 次 = AliBL 的 api_key: 行 + "
            "Qwen3ASRFlash 行）—— 注释行的 $DASHSCOPE_API_KEY 被插值成明文，泄漏进注释。")

        comment_literal = [
            ln for ln in text.splitlines()
            if ln.strip().startswith("#") and "$DASHSCOPE_API_KEY" in ln]
        self.assertTrue(
            comment_literal,
            f"{tag} RED: 渲染产物无「注释行为字面 $DASHSCOPE_API_KEY」—— 第 108 行注释的密钥"
            "占位符未转义（\\$），未加引号的 heredoc 把它插值成了明文。")

    # ---- standalone infeasible seam 诚实申报（非断言）------------------- #
    # timer 真实启用 / systemd 失败输出 / live secrets 路径真实读取 / 引擎挂载对账真实绿 ——
    # 均为 host 不可判行为，归运维轮 DOL-L1..L4，本件不落假断言。


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)