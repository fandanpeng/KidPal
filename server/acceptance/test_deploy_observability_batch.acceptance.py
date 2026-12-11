"""Frozen acceptance tests — TaskPackage 261211-deploy-observability-batch
（rigor=lite / riskTier=medium / sourceType=planning-workstream；plan =
delivery/taskpackages/261211-deploy-observability-batch/plan.md）

subsystem = `server/deploy` 部署可观测性：engine-patch 机械断言（新引擎检查脚本 +
verify-deploy.sh 尾部接入）、edge-tts 合成探针（独立 timer + tts-probe.json）、告警通知闸
（ops_alert_gate + trigger 薄壳 + manifest 作业）、以及 deploy.sh / manifest / README /
ecs-bootstrap 的接线改动。

冻结信息
  changeId : 261211-deploy-observability-batch
  冻结日期 : 2026-12-11（acceptance-author）
  覆盖 AC  : DOB-A1 .. DOB-A12（plan §3.2 验收表；live 段 DOB-L1..L4 归主线程运维轮，
             不在本件、不 auto-run）
  写域     : 本件 = 本包唯一冻结验收写点；builder/fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

被测对象（builder 尚未创建 → 冻结时点全红 = 设计态红，逐条指向「本包实现未落地」）：
  · server/deploy/engine_patch_check.py                          （新，engine-patch 机械断言）
  · server/deploy/tts_probe.py                                   （新，容器内 TTS 合成探针）
  · server/deploy/kidpal-tts-probe.service / .timer              （新，探针 systemd unit）
  · server/deploy/openclaw-patch/ops_alert_gate.py               （新，告警闸）
  · server/deploy/openclaw-patch/triggers/ops-alert.trigger.js   （新，告警 trigger 薄壳）
  · server/deploy/verify-deploy.sh                               （既有，尾部接 engine-patch 段）
  · server/deploy/deploy.sh                                       （既有，timer 重载段泛化）
  · server/deploy/manifest.yaml                                   （既有，增 tts-probe 两条 unit + ops-alert 作业）
  · server/deploy/README.md / ecs-bootstrap.md                    （既有，核验方式改述 / 安装步）

===========================================================================
强度申报（契约条目 → 承载断言 → 性质档）：
  · DOB-A1  verify-deploy.sh 尾部接入 + 非零置 VERIFY_RC=1 + --no-alerts 透传
        → test_dob_a1_* → 源锚代理（读源文本；离线无 ECS，不执行 bash）
  · DOB-A2  verify-deploy.sh 无网络合成调用（must-stay-green）
        → test_dob_a2_* → 源锚代理（缺 tts_probe / Communicate / import edge_tts）
  · DOB-A3  manifest 登记 tts-probe 两条 unit（md5/deploy.sh/none）
        → test_dob_a3_* → 源锚代理（yaml 解析）
  · DOB-A4  timer 错开整点 + Persistent=true；service 执行路径指 deploy-clone
        → test_dob_a4_* → 源锚代理（读 unit 文件）
  · DOB-A5  deploy.sh 对两个 timer 重载/启用，判据 = /etc/systemd/system/ 在位
        → test_dob_a5_* → 源锚代理
  · DOB-A6  检查脚本不硬编码挂载清单，期望集只从 compose 推导
        → test_dob_a6_* → 源锚代理（缺三条 host 相对硬编码路径）
  · DOB-A7  README 核验方式改述为机械核验 + 保留上游 core/ diff 提示
        → test_dob_a7_* → 源锚代理
  · DOB-A8  ecs-bootstrap 含新 timer 安装步
        → test_dob_a8_* → 源锚代理
  · DOB-A9  告警闸去重：同一告警确认前不重复推送
        → test_dob_a9_* → 行为级（假 alerts 目录 + 状态回灌，真跑 ops_alert_gate.py）
  · DOB-A10 ops-alert.trigger.js 在位 + manifest 登记 md5 与 cron_jobs 作业
        → test_dob_a10_* → 源锚代理（文件 + manifest）
  · DOB-A11 探针写独立 tts-probe.json，不写 deploy-drift.json
        → test_dob_a11_* → 源锚代理（读 tts_probe.py）
  · DOB-A12 标记行三态判定（无标记且超宽限期建连=红 / 无标记且无建连=不判 /
             INACTIVE=红；另含「有标记=绿」健全性对照）
        → test_dob_a12_* → 行为级（假 docker 可执行子进程真跑 engine_patch_check.py；
             仅切换 docker logs 输出，其余 inspect/exec 恒健康，故三条差异只来自标记行逻辑）

缺口（承载断言强度低于 plan 期望处，逐条；不猜、不静默）：
  1. DOB-A9 的告警闸输入通道（alerts 目录 / 显式文件 env / 状态回灌 env）plan 未钉名。
     本件为 host 可测性钉定一组 env 别名（KIDPAL_ALERTS_DIR /
     KIDPAL_DEPLOY_DRIFT_JSON / KIDPAL_TTS_PROBE_JSON / KIDPAL_OPS_ALERT_STATE_JSON 等）
     + 「run1 输出的 state 回灌到 run2」的状态往返语义——这是验收侧补的可测缝，非新增产品
     语义；沿用同族 schedule_health_gate 的 state 往返先例。builder 若用别的命名须与本件
     对齐后回 planner 说明（同 261031 CRG-A3 缺口 #3 先例）。
  2. DOB-A9 的去重键（指纹/内容哈希/路径）plan 未钉；本件以「run1 报警 → run2 同输入且
     回灌 run1.state → 不再报警」为契约观测点，指纹方案自由，只钉「同告警确认前不重复」这一
     语义。若 gate 以文件 mtime 而非内容判同，属实现偏离，本件按红处理。
  3. DOB-A12 用假 docker 驱动真脚本：假 docker 的 inspect/exec 恒返回「挂载全在位 / 容器内
     md5 与宿主源一致 / edge_tts 7.3.1 且 __file__ 落在被挂载 site-packages」的健康态（从仓内
     compose 现推，不写死），只有 docker logs 按场景切换。若 builder 的 engine_patch_check.py
     子命令调用形状（inspect --format 模板 / exec 命令串 / md5 输出格式）与假 docker 假定不符，
     属**本件 fixture 缺陷**（§6 允许「修自己 fixture 缺陷」），应在不改断言语义前提下对齐假
     docker；不得放宽「三态判定」语义。
  4. DOB-A12 的「超宽限期建连」用固定 2020 起始时刻 + 起始后 10 分钟的建连行驱动：无论脚本按
     「StartedAt+grace」还是「now-grace」判超期，两条判据都落在「超期=红」侧，不引入解释分歧。
     plan §3.1 的「建连仍在宽限期=不红」属 builder 单测面，本件不重复钉（规避 now-相对解读的
     假红）。
  5. DOB-A6「不硬编码」以三条 host 相对路径字面（engine-patch/connection.py 等）缺席为代理；
     若 builder 在 docstring/注释里复述这三个路径会假红——plan「不在脚本里另抄挂载清单」是本
     断言依据，复述清单字样视为违反该纪律。
  6. 全部 shell / unit / manifest / README / bootstrap 断言是**源文本锚**，不执行 bash、
     不跑 systemd、不跑 openclaw CLI（离线无 ECS）；真实 timer 生效、openclaw 作业运行、
     engine-patch 段在 live 的判红行为归 live 段 DOB-L2/L3。

fixture 自含性声明：全部断言直读仓内制品（仓根由 __file__ 显式推导，不依赖调用点 cwd）；
行为级测试自建 tempfile 目录并内嵌生成 alert 文件 / 假 docker 可执行脚本；engine_patch_check
经 sys.executable 子进程真跑（强制 PYTHONUTF8=1）；假 docker 从仓内 compose 现推挂载/版本，
零网络、零 docker 真调用、零第三方服务、零凭据。行为 seam 驱动方对账：engine_patch_check
← verify-deploy.sh 尾部（live）；假 docker ← engine_patch_check 的 subprocess（本件驱动）；
ops_alert_gate ← ops-alert.trigger.js（live）；本件真跑 gate 与 check，接线语义归源锚代理。

Run protocol（文件名两点须 importlib 模式）:
  python -m pytest -q --import-mode=importlib -m "not live" \
      "server/acceptance/test_deploy_observability_batch.acceptance.py"
  （standalone: python 本文件）

红基线（冻结时点 2026-12-11，builder 未动工；实测）：
  · 本件单跑：**11 failed / 1 passed / 0 deselected**（无 live 项）。
      - 1 passed = DOB-A2（must-stay-green：verify-deploy.sh 现无网络合成调用，实测绿）。
      - 11 failed = A1/A3/A4/A5/A6/A7/A8/A9/A10/A11/A12 设计态红：engine_patch_check.py /
        tts_probe.py / 两个 unit / ops_alert_gate.py / ops-alert.trigger.js 均不在位；
        verify-deploy.sh 无 engine-patch 段；manifest 无 tts-probe 两条 unit 与 ops-alert 作业；
        deploy.sh 未泛化 timer；README/bootstrap 未改述。逐条均为断言失败，无 collection error、
        无环境/测试自身错误。
  · 全量 server/acceptance 离线（仓根起 `python -m pytest -q --import-mode=importlib
    -m "not live" server/acceptance`）：**11 failed / 544 passed / 9 deselected /
    45 subtests passed** —— 对照上游基线 @395d2c69（543 passed / 0 failed / 9 deselected /
    45 subtests passed）：544 = 543 + 本件 DOB-A2 一绿，11 红**全部**落在本件，零新增回退
    （DOB-X1 证据）。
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
import time
import unittest
from pathlib import Path

try:
    import yaml  # manifest 断言前置；缺席 = infra 红
    _HAS_YAML = True
except ImportError:  # pragma: no cover
    _HAS_YAML = False

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"
PATCH_DIR = DEPLOY / "openclaw-patch"
TRIGGERS_DIR = PATCH_DIR / "triggers"

ENGINE_CHECK = DEPLOY / "engine_patch_check.py"
TTS_PROBE = DEPLOY / "tts_probe.py"
TTS_SERVICE = DEPLOY / "kidpal-tts-probe.service"
TTS_TIMER = DEPLOY / "kidpal-tts-probe.timer"
OPS_GATE = PATCH_DIR / "ops_alert_gate.py"
OPS_TRIGGER = TRIGGERS_DIR / "ops-alert.trigger.js"

VERIFY = DEPLOY / "verify-deploy.sh"
DEPLOY_SH = DEPLOY / "deploy.sh"
MANIFEST = DEPLOY / "manifest.yaml"
COMPOSE = DEPLOY / "docker-compose.yml"
README = DEPLOY / "README.md"
BOOTSTRAP = DEPLOY / "ecs-bootstrap.md"

CHANGE_ID = "261211-deploy-observability-batch"


# --------------------------------------------------------------------------- #
# helpers（仓根由 __file__ 显式推导）
# --------------------------------------------------------------------------- #

def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _norm(p) -> str:
    """只剥字面前缀 './'，保留前导 '/'（与 261031 先例同口径）。"""
    s = str(p or "").replace("\\", "/")
    return s[2:] if s.startswith("./") else s


# ---- 假 docker 可执行 stub ------------------------------------------------- #
#
# 参考 server/tests/test_cron_triggers_units.py 的 Windows 造假手法：把 sys.executable
# 复制成 `docker.exe`，再把 shim 每个子命令名（inspect / exec / logs / ps / ...）各写成同名
# 文件——python 把「首个非选项参数」当脚本名，于是 `docker inspect ...` 解析成运行 `inspect`。
# POSIX 则用一个 shell wrapper exec `python shim.py "$@"`。shim 行为由 env 切换：
#   FAKE_DOCKER_SCENARIO     healthy_marker | pending | red_connect | inactive
#   FAKE_DOCKER_DEPLOY_DIR   仓内 server/deploy 绝对路径（据此现推 compose 挂载与版本）
#   FAKE_DOCKER_STARTED_AT   容器 StartedAt（默认 2020，令建连行既超 StartedAt+grace 又远早于 now）
# 除 docker logs 外，恒返回「健康态」，故三场景差异只来自标记行逻辑。

_SUBS = ("inspect", "exec", "logs", "ps", "version", "compose", "container", "info")

_DOCKER_SHIM = r'''import hashlib, json, os, re, sys

DEPLOY = os.environ.get('FAKE_DOCKER_DEPLOY_DIR', '')
COMPOSE = os.path.join(DEPLOY, 'docker-compose.yml')
CONTAINER = os.environ.get('FAKE_DOCKER_CONTAINER', 'xiaozhi-esp32-server')
SCENARIO = os.environ.get('FAKE_DOCKER_SCENARIO', 'healthy_marker')
STARTED_AT = os.environ.get('FAKE_DOCKER_STARTED_AT', '2020-01-01T00:00:00.000000000Z')


def _compose_text():
    try:
        with open(COMPOSE, 'r', encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return ''


def _mounts():
    out = []
    for m in re.finditer(r'(?m)^\s*-\s+(\S+):(\S+)\s*$', _compose_text()):
        host, dest = m.group(1), m.group(2)
        if host.startswith('./'):
            src = os.path.normpath(os.path.join(DEPLOY, host[2:]))
        elif host.startswith('/'):
            src = host
        else:
            continue
        out.append({'Type': 'bind', 'Source': src, 'Destination': dest})
    return out


MOUNTS = _mounts()


def _edge_version():
    m = re.search(r'edge_tts-([0-9][0-9A-Za-z.\-]*)\.dist-info', _compose_text())
    if m:
        return m.group(1)
    return os.environ.get('FAKE_DOCKER_EDGE_VERSION', '7.3.1')


def _edge_dir():
    for v in MOUNTS:
        d = v['Destination']
        if d.endswith('/edge_tts') or d.endswith('/edge_tts/'):
            return d.rstrip('/')
    return '/usr/local/lib/python3.10/site-packages/edge_tts'


def _dest_to_host(dest):
    for v in MOUNTS:
        if v['Destination'] == dest:
            return v['Source']
    for v in MOUNTS:
        base = v['Destination'].rstrip('/')
        if dest.startswith(base + '/'):
            return os.path.join(v['Source'], dest[len(base) + 1:])
    return None


def _logs():
    if SCENARIO == 'healthy_marker':
        return STARTED_AT + ' startup\n2020-01-01T00:10:00.000000000Z kidpal display-strip patch active\n'
    if SCENARIO == 'pending':
        return STARTED_AT + ' startup\n2020-01-01T00:00:05.000000000Z loaded config, awaiting devices\n'
    if SCENARIO == 'red_connect':
        return STARTED_AT + ' startup\n2020-01-01T00:10:00.000000000Z WsConn - conn - Headers: {"device":"aa:bb"}\n'
    if SCENARIO == 'inactive':
        return (STARTED_AT + ' startup\n'
                '2020-01-01T00:10:00.000000000Z kidpal display-strip patch active\n'
                '2020-01-01T00:10:00.500000000Z kidpal persistent-session patch INACTIVE openai.py overlay missing\n')
    return STARTED_AT + ' startup\n'


def _algo(cmd):
    if 'sha256' in cmd:
        return 'sha256'
    if 'sha1' in cmd:
        return 'sha1'
    return 'md5'


def _do_exec(args):
    cmd = ' '.join(args)
    if 'edge_tts' in cmd or 'edge-tts' in cmd:
        ver = _edge_version()
        fpath = _edge_dir() + '/__init__.py'
        low = cmd.lower()
        want_ver = '__version__' in cmd or 'version' in low
        want_file = '__file__' in cmd or '.py' in cmd or 'file' in low
        if want_ver and not want_file:
            print(ver)
        elif want_file and not want_ver:
            print(fpath)
        else:
            print(ver)
            print(fpath)
        return
    tokens = re.findall(r'(/[^\s\'"]+)', cmd)
    dest = None
    for t in tokens:
        if _dest_to_host(t) is not None:
            dest = t
            break
    host = _dest_to_host(dest) if dest else None
    algo = _algo(cmd)
    if host and os.path.isfile(host):
        with open(host, 'rb') as fh:
            h = getattr(hashlib, algo)(fh.read()).hexdigest()
    else:
        h = getattr(hashlib, algo)(b'').hexdigest()
    if 'md5sum' in cmd or 'sha256sum' in cmd or 'sha1sum' in cmd:
        print('%s  %s' % (h, dest or ''))
    else:
        print(h)


def _fmt(args):
    fmt = None
    i = 0
    while i < len(args):
        if args[i] in ('--format', '-f') and i + 1 < len(args):
            fmt = args[i + 1]
            i += 2
        else:
            i += 1
    return fmt


def _do_inspect(args):
    fmt = _fmt(args)
    mounts = MOUNTS
    state = {'Status': 'running', 'Running': True, 'StartedAt': STARTED_AT, 'Pid': 1234}
    full = {'Name': '/' + CONTAINER, 'State': state, 'Mounts': mounts, 'Config': {'Image': 'x'}}
    if fmt is None:
        print(json.dumps([full]))
        return
    f = fmt
    if 'Mounts' in f and 'range' in f:
        rows = []
        for v in mounts:
            if 'json' in f:
                rows.append(json.dumps(v))
            else:
                rows.append('%s|%s' % (v['Source'], v['Destination']))
        print('\n'.join(rows))
        return
    if 'Mounts' in f:
        print(json.dumps(mounts))
        return
    if 'StartedAt' in f:
        print(STARTED_AT)
        return
    if 'Running' in f:
        print('true')
        return
    if 'Status' in f:
        print('running')
        return
    print(json.dumps(full))


def _do_ps(args):
    fmt = _fmt(args)
    if fmt and 'json' in fmt:
        print(json.dumps([{'Names': CONTAINER, 'State': 'running', 'Status': 'Up 1 hour'}]))
    else:
        print(CONTAINER)


def main():
    a0 = os.path.basename(sys.argv[0])
    raw = sys.argv[1:]
    known = set(('inspect', 'exec', 'logs', 'ps', 'version', 'compose', 'container', 'info'))
    if a0 in known:
        sub = a0
        args = raw
    else:
        if raw and raw[0] == 'docker':
            raw = raw[1:]
        sub = raw[0] if raw else ''
        args = raw[1:] if raw else []
    if sub == 'container' and args and args[0] in ('inspect', 'exec', 'logs'):
        sub = args[0]
        args = args[1:]
    if sub == 'compose':
        print(CONTAINER)
        return 0
    if sub == 'inspect':
        _do_inspect(args)
    elif sub == 'exec':
        _do_exec(args)
    elif sub == 'logs':
        sys.stdout.write(_logs())
    elif sub == 'ps':
        _do_ps(args)
    elif sub == 'version':
        print('Docker version 24.0.0, build fake')
    else:
        sys.stdout.write('')
    return 0


if __name__ == '__main__':
    sys.exit(main())
'''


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


# --------------------------------------------------------------------------- #
# 主验收（host，offline）
# --------------------------------------------------------------------------- #

class DeployObservabilityAcceptance(unittest.TestCase):

    maxDiff = None

    # -- manifest helper -------------------------------------------------- #
    def _manifest(self, tag: str) -> dict:
        if not _HAS_YAML:
            self.fail(f"{tag} RED(infra): PyYAML 不在位 —— manifest 解析前置缺失。")
        self.assertTrue(MANIFEST.is_file(), f"{tag} RED: {MANIFEST} 不在场。")
        try:
            return yaml.safe_load(MANIFEST.read_text(encoding="utf-8")) or {}
        except Exception as e:  # noqa: BLE001
            self.fail(f"{tag} RED: manifest.yaml 解析失败: {e!r}")

    # ================================================================== #
    # DOB-A1 · verify-deploy.sh 尾部接 engine-patch 段
    # coverage: DOB-A1 / sourceRefs: ARQ-260907-engine-deploy-patch-drift
    # ================================================================== #
    def test_dob_a1_verify_tail_wires_engine_patch(self):
        """coverage: DOB-A1 — verify-deploy.sh 尾部接 engine_patch_check；非零置
        VERIFY_RC=1；--no-alerts 透传。设计态红（现无 engine-patch 段）。"""
        tag = "DOB-A1"
        src = _read_text(VERIFY)
        self.assertTrue(src.strip(), f"{tag} RED: {VERIFY} 不在场或为空。")
        idx = src.find("engine_patch_check")
        self.assertNotEqual(
            idx, -1,
            f"{tag} RED: verify-deploy.sh 未接入 engine_patch_check —— 冻结契约要求尾部调"
            " engine-patch 机械断言（与 Honcho 段同款：非零则 VERIFY_RC=1）。")
        tail = src[idx:]
        # 失败 → VERIFY_RC=1（判红三时机都让 verify 退出 1）
        self.assertIsNotNone(
            re.search(r"VERIFY_RC\s*=\s*1", tail),
            f"{tag} RED: engine-patch 段未把非零退出转成 VERIFY_RC=1 —— 判红不会让 verify "
            "退出 1（三时机失效）。")
        # --no-alerts 透传（部署前调用带 --no-alerts，探针状态件不被写）
        self.assertTrue(
            ("--no-alerts" in tail) or ("NO_ALERTS" in tail),
            f"{tag} RED: engine-patch 调用未透传 --no-alerts / NO_ALERTS —— 冻结契约要求"
            " verify 部署前调用带 --no-alerts 时不写状态件。")
        # 调用位置在最终 exit 之前（尾部接入，而非打断既有 Honcho 段）
        final_exit = src.rfind('exit "$VERIFY_RC"')
        self.assertNotEqual(final_exit, -1,
                            f"{tag} RED: verify-deploy.sh 缺最终 exit \"$VERIFY_RC\"。")
        self.assertLess(idx, final_exit,
                        f"{tag} RED: engine-patch 段出现在最终 exit 之后 —— 应在 exit 之前接入。")

    # ================================================================== #
    # DOB-A2 · verify-deploy.sh 无网络合成调用（must-stay-green）
    # coverage: DOB-A2
    # ================================================================== #
    def test_dob_a2_verify_has_no_network_synthesis(self):
        """coverage: DOB-A2 — verify-deploy.sh 不含任何网络合成调用（防日后把 TTS 探针
        并回漂移核验）。must-stay-green。"""
        tag = "DOB-A2"
        src = _read_text(VERIFY)
        self.assertTrue(src.strip(), f"{tag} RED: {VERIFY} 不在场或为空。")
        for token in ("tts_probe", "Communicate", "import edge_tts", "edge_tts.Communicate",
                      "synthesize", "stream()"):
            self.assertNotIn(
                token, src,
                f"{tag} RED: verify-deploy.sh 出现网络合成调用标记 {token!r} —— 探针语义"
                "（外部依赖现在是否可用）必须独立于漂移核验（live 与仓库是否一致），"
                "不得并回 verify-deploy.sh。")

    # ================================================================== #
    # DOB-A3 · manifest 登记 tts-probe 两条 unit
    # coverage: DOB-A3 / sourceRefs: TECH-261023-edge-tts-drm-single-point
    # ================================================================== #
    def test_dob_a3_manifest_registers_tts_probe_units(self):
        """coverage: DOB-A3 — manifest 登记 kidpal-tts-probe.service 与 .timer 两条
        （owner=deploy.sh、verify=md5、restart=none）。设计态红。"""
        tag = "DOB-A3"
        doc = self._manifest(tag)
        entries = [e for e in (doc.get("entries") or []) if isinstance(e, dict)]
        for fname in ("kidpal-tts-probe.service", "kidpal-tts-probe.timer"):
            match = [
                e for e in entries
                if self._entry_refs(e, fname)
            ]
            self.assertTrue(
                match,
                f"{tag} RED: manifest entries 未登记 {fname} —— 新增部署资产必须接入"
                " verify-deploy（261013 单源纪律；本包 tts-probe 两条 unit）。")
            e = match[0]
            self.assertEqual(str(e.get("verify")), "md5",
                             f"{tag} RED: {fname} verify 应 md5。")
            self.assertEqual(str(e.get("owner")), "deploy.sh",
                             f"{tag} RED: {fname} owner 应 deploy.sh。")
            self.assertEqual(str(e.get("restart")), "none",
                             f"{tag} RED: {fname} restart 应 none（unit 文件无服务重启面）。")
            src = e.get("src")
            if src:
                self.assertTrue((REPO_ROOT / _norm(src)).is_file(),
                                f"{tag} RED: 登记的仓内源缺失：{src}。")

    @staticmethod
    def _entry_refs(entry: dict, fname: str) -> bool:
        for key in ("src", "dst"):
            if fname in _norm(entry.get(key)):
                return True
        return False

    # ================================================================== #
    # DOB-A4 · timer 错开整点 + Persistent=true；service 指 deploy-clone
    # coverage: DOB-A4
    # ================================================================== #
    def test_dob_a4_tts_probe_timer_and_service(self):
        """coverage: DOB-A4 — timer 错开整点（每 6 小时 :41）且 Persistent=true；
        service 执行路径指向 deploy-clone。设计态红。"""
        tag = "DOB-A4"
        self.assertTrue(TTS_TIMER.is_file(), f"{tag} RED: {TTS_TIMER} 不在位（设计态红）。")
        self.assertTrue(TTS_SERVICE.is_file(), f"{tag} RED: {TTS_SERVICE} 不在位（设计态红）。")
        timer = _read_text(TTS_TIMER)
        self.assertIn("OnCalendar", timer,
                      f"{tag} RED: timer 缺 OnCalendar。")
        # 每 6 小时且错开整点（:41）；兼容 plan 字面 00/6:41:00 与常见等义写法
        self.assertTrue(
            re.search(r"OnCalendar\s*=\s*\*-\*-\*\s+00/6:41:00", timer)
            or ("6:41" in timer and "0/6" in timer.replace("00/6", "0/6")),
            f"{tag} RED: timer 未错开整点（期望每 6 小时 :41，plan = "
            "OnCalendar=*-*-* 00/6:41:00）；当前 OnCalendar 行："
            f"{[ln for ln in timer.splitlines() if 'OnCalendar' in ln]!r}")
        self.assertIn("Persistent=true", timer,
                      f"{tag} RED: timer 缺 Persistent=true（错过时段补跑）。")
        svc = _read_text(TTS_SERVICE)
        self.assertIn("ExecStart", svc, f"{tag} RED: service 缺 ExecStart。")
        self.assertIn("deploy-clone", svc,
                      f"{tag} RED: service 执行路径未指向 deploy-clone（探针从 deploy clone 运行）。")
        self.assertIn("tts_probe.py", svc,
                      f"{tag} RED: service ExecStart 未指向 tts_probe.py。")

    # ================================================================== #
    # DOB-A5 · deploy.sh 泛化 timer 重载与启用
    # coverage: DOB-A5
    # ================================================================== #
    def test_dob_a5_deploy_sh_handles_both_timers(self):
        """coverage: DOB-A5 — deploy.sh 对 drift 与 tts-probe 两个 timer 都做重载与启用，
        判据为单元文件在 /etc/systemd/system/ 在位。设计态红。"""
        tag = "DOB-A5"
        src = _read_text(DEPLOY_SH)
        self.assertTrue(src.strip(), f"{tag} RED: {DEPLOY_SH} 不在场或为空。")
        self.assertIn("kidpal-deploy-drift", src,
                      f"{tag} RED: deploy.sh 未涉 kidpal-deploy-drift（既有 timer 面被改丢）。")
        self.assertIn("kidpal-tts-probe", src,
                      f"{tag} RED: deploy.sh 未涉 kidpal-tts-probe —— 冻结契约要求 timer "
                      "重载段泛化到两个 timer。")
        self.assertIn("/etc/systemd/system", src,
                      f"{tag} RED: deploy.sh 判据未改为「单元文件在 /etc/systemd/system/ 在位」"
                      "—— 原判据要等 bootstrap 手工安装 + reload，新 timer 首铺不会被启用。")
        self.assertIn("daemon-reload", src,
                      f"{tag} RED: deploy.sh 缺 daemon-reload。")
        self.assertIn("kidpal-tts-probe.timer", src,
                      f"{tag} RED: deploy.sh 未启用 kidpal-tts-probe.timer。")

    # ================================================================== #
    # DOB-A6 · 检查脚本不硬编码挂载清单
    # coverage: DOB-A6 / sourceRefs: ARQ-260907-engine-deploy-patch-drift
    # ================================================================== #
    def test_dob_a6_engine_check_derives_mounts_from_compose(self):
        """coverage: DOB-A6 — engine_patch_check.py 不硬编码挂载清单，期望集只从
        docker-compose.yml 推导（读 volumes）。设计态红。"""
        tag = "DOB-A6"
        self.assertTrue(ENGINE_CHECK.is_file(),
                        f"{tag} RED: {ENGINE_CHECK} 不在位（设计态红）。")
        src = _read_text(ENGINE_CHECK)
        self.assertTrue(src.strip(), f"{tag} RED: {ENGINE_CHECK} 为空。")
        low = src.lower()
        self.assertIn("compose", low,
                      f"{tag} RED: engine_patch_check.py 未解析 docker-compose —— 期望挂载集"
                      "须从 compose volumes 现推，不得另抄清单。")
        self.assertIn("volumes", low,
                      f"{tag} RED: engine_patch_check.py 未见 volumes 解析面。")
        self.assertIn("engine-patch", src,
                      f"{tag} RED: engine_patch_check.py 未按 ./engine-patch/ 前缀筛挂载。")
        for hard in ("engine-patch/connection.py", "engine-patch/openai.py",
                     "engine-patch/kidpal_display_strip.py"):
            self.assertNotIn(
                hard, src,
                f"{tag} RED: engine_patch_check.py 硬编码了挂载清单 {hard!r} —— plan 明示"
                "「不在脚本里另抄挂载清单」，备份 provider 等后续新增挂载须自动被覆盖。")

    # ================================================================== #
    # DOB-A7 · README 核验方式改述 + 保留上游 diff 提示
    # coverage: DOB-A7
    # ================================================================== #
    def test_dob_a7_readme_mechanical_verification(self):
        """coverage: DOB-A7 — README 核验方式节改述为机械核验（含探针 timer），并保留
        镜像升级前对上游 core/ diff 的提示。设计态红。"""
        tag = "DOB-A7"
        body = _read_text(README)
        self.assertTrue(body.strip(), f"{tag} RED: {README} 不在场或为空。")
        # 新机械探针（discriminator：现无 tts-probe / 合成探针字样）
        self.assertIsNotNone(
            re.search(r"(tts[-_ ]?probe|TTS\s*合成探针|合成探针|kidpal-tts-probe)", body, re.I),
            f"{tag} RED: README 核验方式节未提及 TTS 合成探针 timer —— 契约要求从人工改述为"
            "机械核验（三个时机 + 探针 timer + 告警闸）。")
        # 机械核验口径
        self.assertTrue("机械核验" in body or "机械" in body,
                        f"{tag} RED: README 未落机械核验口径。")
        # 保留：镜像升级前对上游 core/ diff 的提示（机械断言抓不到语义漂移）
        self.assertIn("上游", body,
                      f"{tag} RED: README 丢失「升级镜像前核对上游 diff」提示的『上游』字样。")
        self.assertIn("diff", body,
                      f"{tag} RED: README 丢失「核对上游 diff」提示。")
        self.assertIn("core", body,
                      f"{tag} RED: README 丢失上游 core/ 语义漂移提示。")
        # 脱困口可读：--first-run
        self.assertIn("--first-run", body,
                      f"{tag} RED: README 未写明 engine-patch 判红脱困口 --first-run。")

    # ================================================================== #
    # DOB-A8 · ecs-bootstrap 新 timer 安装步
    # coverage: DOB-A8
    # ================================================================== #
    def test_dob_a8_bootstrap_installs_tts_probe_timer(self):
        """coverage: DOB-A8 — ecs-bootstrap.md 含新 timer 安装步。设计态红。"""
        tag = "DOB-A8"
        body = _read_text(BOOTSTRAP)
        self.assertTrue(body.strip(), f"{tag} RED: {BOOTSTRAP} 不在场或为空。")
        self.assertIn("kidpal-tts-probe", body,
                      f"{tag} RED: ecs-bootstrap 未含 kidpal-tts-probe 安装步。")
        self.assertIn("kidpal-tts-probe.timer", body,
                      f"{tag} RED: ecs-bootstrap 未点名 kidpal-tts-probe.timer。")
        self.assertIn("daemon-reload", body,
                      f"{tag} RED: ecs-bootstrap 新 timer 安装步缺 daemon-reload。")
        self.assertIn("--now", body,
                      f"{tag} RED: ecs-bootstrap 新 timer 安装步缺 systemctl enable --now。")

    # ================================================================== #
    # DOB-A9 · 告警闸去重（行为级，真跑 ops_alert_gate.py）
    # coverage: DOB-A9 / sourceRefs: TECH-261023-edge-tts-drm-single-point、
    #           ARQ-260907-engine-deploy-patch-drift
    # ================================================================== #
    def _write_alert(self, alerts: Path, drift_count: int, detail: str) -> None:
        drift = {
            "checked_at": "2026-12-11T00:00:00+00:00",
            "repo_commit": "deadbeef",
            "drift_count": drift_count,
            "findings": ([{"kind": "md5", "id": "/opt/kidpal/front/front_app.py",
                          "detail": detail}] if drift_count else []),
        }
        (alerts / "deploy-drift.json").write_text(
            json.dumps(drift, ensure_ascii=False), encoding="utf-8")
        tts = {
            "checked_at": "2026-12-11T00:00:00+00:00",
            "target": "edge",
            "state": "green",
            "reason": "",
            "audio_bytes": 4096,
            "consecutive_unknown": 0,
        }
        (alerts / "tts-probe.json").write_text(
            json.dumps(tts, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def _extract_alert_bool(obj: dict) -> bool:
        for key in ("fire", "alert", "should_alert", "shouldAlert", "notify", "shouldNotify"):
            if key in obj:
                return obj[key] is True
        raise AssertionError(
            "告警闸输出无布尔判决键（fire/alert/should_alert/notify 任一）：%r" % (obj,))

    def _run_ops_gate(self, alerts: Path, state: dict | None):
        env = dict(os.environ)
        env.update({
            "KIDPAL_ALERTS_DIR": str(alerts),
            "KIDPAL_DEPLOY_DRIFT_JSON": str(alerts / "deploy-drift.json"),
            "KIDPAL_DEPLOY_DRIFT_FILE": str(alerts / "deploy-drift.json"),
            "KIDPAL_TTS_PROBE_JSON": str(alerts / "tts-probe.json"),
            "KIDPAL_TTS_PROBE_FILE": str(alerts / "tts-probe.json"),
            "KIDPAL_OPS_ALERT_STATE": str(alerts / "ops-alert-state.json"),
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        if state is not None:
            env["KIDPAL_OPS_ALERT_STATE_JSON"] = json.dumps(state, ensure_ascii=False)
        return subprocess.run(
            [sys.executable, str(OPS_GATE)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(DEPLOY), env=env, timeout=120,
        )

    def test_dob_a9_ops_gate_dedups_until_ack(self):
        """coverage: DOB-A9 — 同一告警在确认前不重复推送：run1 新告警报警，run2 同输入且
        回灌 run1 状态仍报警=false，run3 换一条新告警报警=true，run4 无告警报警=false。设计态红。"""
        tag = "DOB-A9"
        self.assertTrue(OPS_GATE.is_file(), f"{tag} RED: {OPS_GATE} 不在位（设计态红）。")
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)

            # run1：新漂移告警（无既有状态）→ 报警
            self._write_alert(alerts, 1, "front_app.py md5 漂移")
            p1 = self._run_ops_gate(alerts, None)
            self.assertEqual(p1.returncode, 0,
                             f"{tag} RED run1: gate rc={p1.returncode} stdout={p1.stdout!r} "
                             f"stderr={p1.stderr!r}")
            o1 = json.loads([ln for ln in p1.stdout.splitlines() if ln.strip()][0])
            self.assertTrue(self._extract_alert_bool(o1),
                            f"{tag} RED run1: 新告警未触发（应报警）：{o1!r}")
            state1 = o1.get("state")

            # run2：同告警 + 回灌 run1 状态（确认前）→ 不重复推送
            p2 = self._run_ops_gate(alerts, state1)
            self.assertEqual(p2.returncode, 0,
                             f"{tag} RED run2: gate rc={p2.returncode} stderr={p2.stderr!r}")
            o2 = json.loads([ln for ln in p2.stdout.splitlines() if ln.strip()][0])
            self.assertFalse(self._extract_alert_bool(o2),
                             f"{tag} RED run2: 同一告警在确认前被重复推送 —— 去重失效：{o2!r}")

            # run3：换一条新告警 + 回灌 run1 状态 → 新告警必须再报
            self._write_alert(alerts, 1, "points.py 新增漂移（不同指纹）")
            p3 = self._run_ops_gate(alerts, state1)
            self.assertEqual(p3.returncode, 0,
                             f"{tag} RED run3: gate rc={p3.returncode} stderr={p3.stderr!r}")
            o3 = json.loads([ln for ln in p3.stdout.splitlines() if ln.strip()][0])
            self.assertTrue(self._extract_alert_bool(o3),
                            f"{tag} RED run3: 新告警被旧状态误抑制 —— 去重键过粗（把不同告警"
                            f"当成同一告警）：{o3!r}")

            # run4：无告警（drift_count=0，tts green）→ 不报警
            self._write_alert(alerts, 0, "")
            p4 = self._run_ops_gate(alerts, None)
            self.assertEqual(p4.returncode, 0,
                             f"{tag} RED run4: gate rc={p4.returncode} stderr={p4.stderr!r}")
            o4 = json.loads([ln for ln in p4.stdout.splitlines() if ln.strip()][0])
            self.assertFalse(self._extract_alert_bool(o4),
                             f"{tag} RED run4: 无告警却触发推送：{o4!r}")

    # ================================================================== #
    # DOB-A10 · ops-alert trigger 薄壳 + manifest 作业
    # coverage: DOB-A10 / sourceRefs: 261031 trigger+gate 先例
    # ================================================================== #
    def test_dob_a10_ops_alert_trigger_and_manifest_job(self):
        """coverage: DOB-A10 — ops-alert.trigger.js 在位（exec 调 ops_alert_gate.py）；
        manifest 登记该 trigger 的 md5 源 + cron_jobs 作业（expect_trigger_file 指向它）。设计态红。"""
        tag = "DOB-A10"
        self.assertTrue(OPS_TRIGGER.is_file(),
                        f"{tag} RED: {OPS_TRIGGER} 不在位（设计态红）。")
        src = _read_text(OPS_TRIGGER)
        self.assertTrue(src.strip(), f"{tag} RED: {OPS_TRIGGER} 为空。")
        self.assertIn("ops_alert_gate.py", src,
                      f"{tag} RED: ops-alert.trigger.js 未引用判定器 ops_alert_gate.py。")
        self.assertIn("exec", src, f"{tag} RED: ops-alert.trigger.js 未用 exec 调判定器。")
        self.assertIn("json(", src, f"{tag} RED: ops-alert.trigger.js 未返回 json({...})。")

        doc = self._manifest(tag)
        entries = [e for e in (doc.get("entries") or []) if isinstance(e, dict)]
        trig_entry = [e for e in entries if self._entry_refs(e, "ops-alert.trigger.js")]
        self.assertTrue(
            trig_entry,
            f"{tag} RED: manifest entries 未登记 ops-alert.trigger.js（新增 trigger 源须 md5 铺放）。")
        e = trig_entry[0]
        self.assertEqual(str(e.get("verify")), "md5",
                         f"{tag} RED: ops-alert.trigger.js verify 应 md5。")
        self.assertEqual(str(e.get("owner")), "deploy.sh",
                         f"{tag} RED: ops-alert.trigger.js owner 应 deploy.sh。")

        jobs = [j for j in (doc.get("cron_jobs") or []) if isinstance(j, dict)]
        job = [j for j in jobs
               if "ops-alert.trigger.js" in _norm(j.get("expect_trigger_file"))]
        self.assertTrue(
            job,
            f"{tag} RED: manifest cron_jobs 未登记 ops-alert 作业（缺 expect_trigger_file 指向"
            " ops-alert.trigger.js）—— 告警闸无定时唤起入口。")

    # ================================================================== #
    # DOB-A11 · 探针独立状态件
    # coverage: DOB-A11 / sourceRefs: TECH-261023-edge-tts-drm-single-point
    # ================================================================== #
    def test_dob_a11_tts_probe_independent_state_file(self):
        """coverage: DOB-A11 — tts_probe.py 写独立 tts-probe.json，不写 deploy-drift.json。
        设计态红。"""
        tag = "DOB-A11"
        self.assertTrue(TTS_PROBE.is_file(), f"{tag} RED: {TTS_PROBE} 不在位（设计态红）。")
        src = _read_text(TTS_PROBE)
        self.assertTrue(src.strip(), f"{tag} RED: {TTS_PROBE} 为空。")
        self.assertIn("tts-probe.json", src,
                      f"{tag} RED: tts_probe.py 未写独立 tts-probe.json 状态件。")
        self.assertIn("docker", src,
                      f"{tag} RED: tts_probe.py 未经 docker exec 在引擎容器内合成（宿主 venv "
                      "会测到宿主自己的 edge-tts，假绿）。")
        self.assertNotIn(
            "deploy-drift", src,
            f"{tag} RED: tts_probe.py 触及 deploy-drift.json —— 探针须独立状态件：漂移=live 与"
            "仓库是否一致（部署前 REFUSE 依赖它），探针=外部依赖现在是否可用，外部网络抖动"
            "不得误拦部署。")

    # ================================================================== #
    # DOB-A12 · 标记行三态判定（行为级，假 docker 真跑 engine_patch_check.py）
    # coverage: DOB-A12 / sourceRefs: ARQ-260907-engine-deploy-patch-drift、
    #           TECH-261012-edgetts-403-hotpatch
    # ================================================================== #
    def _run_engine_check(self, bindir: Path, scenario: str):
        alerts = bindir / "alerts"
        alerts.mkdir(exist_ok=True)
        env = dict(os.environ)
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env.update({
            "FAKE_DOCKER_DEPLOY_DIR": str(DEPLOY),
            "FAKE_DOCKER_SCENARIO": scenario,
            "KIDPAL_ALERTS_DIR": str(alerts),
            "KIDPAL_COMPOSE_FILE": str(COMPOSE),
            "KIDPAL_COMPOSE": str(COMPOSE),
            "KIDPAL_DEPLOY_DIR": str(DEPLOY),
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        return subprocess.run(
            [sys.executable, str(ENGINE_CHECK), "--no-alerts"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(bindir), env=env, timeout=180,
        )

    def test_dob_a12_marker_line_three_state(self):
        """coverage: DOB-A12 — 标记行三态：无标记且有超宽限期建连=红；无标记且无建连=不判；
        出现 persistent-session patch INACTIVE=红；另含「有标记=绿」健全性对照。
        假 docker 仅切换 logs，inspect/exec 恒健康 → 差异只来自标记行逻辑。设计态红。"""
        tag = "DOB-A12"
        self.assertTrue(ENGINE_CHECK.is_file(),
                        f"{tag} RED: {ENGINE_CHECK} 不在位（设计态红）。")
        bindir = Path(tempfile.mkdtemp(prefix="kpt-fake-docker-"))
        try:
            _install_fake_docker(bindir)

            def _combined(p):
                return (p.stdout or "") + "\n" + (p.stderr or "")

            # ① 有标记 → 绿（健全性对照：证 inspect/exec 假态健康，非标记检查不背锅）
            p_mark = self._run_engine_check(bindir, "healthy_marker")
            self.assertEqual(
                p_mark.returncode, 0,
                f"{tag} RED[有标记]: rc={p_mark.returncode} —— 有 display-strip patch active "
                f"标记时应绿（exit 0）。输出：{_combined(p_mark)!r}")

            # ② 无标记 + 无建连 → 不判（pending，不是漂移）
            p_pending = self._run_engine_check(bindir, "pending")
            self.assertEqual(
                p_pending.returncode, 0,
                f"{tag} RED[无标记无建连]: rc={p_pending.returncode} —— 无标记且无建连应「不判」"
                f"（exit 0），不得算漂移。输出：{_combined(p_pending)!r}")
            self.assertNotIn("INACTIVE", _combined(p_pending),
                             f"{tag} RED[无标记无建连]: pending 场景误报 INACTIVE 漂移。")

            # ③ 无标记 + 超宽限期建连 → 红
            p_conn = self._run_engine_check(bindir, "red_connect")
            self.assertEqual(
                p_conn.returncode, 1,
                f"{tag} RED[超宽限期建连]: rc={p_conn.returncode} —— 无标记但存在超宽限期建连行"
                f"应判红（exit 1）。输出：{_combined(p_conn)!r}")
            self.assertTrue(
                any(tok in _combined(p_conn) for tok in ("conn", "connect", "建连", "连接")),
                f"{tag} RED[超宽限期建连]: 判红但输出未指向建连行（conn - Headers）—— "
                f"红因不可辨。输出：{_combined(p_conn)!r}")

            # ④ 出现 persistent-session patch INACTIVE → 红（即便 display 标记在场也盖过）
            p_inactive = self._run_engine_check(bindir, "inactive")
            self.assertEqual(
                p_inactive.returncode, 1,
                f"{tag} RED[INACTIVE]: rc={p_inactive.returncode} —— 出现 "
                f"persistent-session patch INACTIVE 应确定性判红（exit 1）。输出：{_combined(p_inactive)!r}")
            self.assertIn(
                "INACTIVE", _combined(p_inactive),
                f"{tag} RED[INACTIVE]: 判红但输出未点名 INACTIVE 标记行 —— 红因不可辨。"
                f"输出：{_combined(p_inactive)!r}")
        finally:
            for _ in range(10):
                try:
                    shutil.rmtree(str(bindir))
                    break
                except FileNotFoundError:
                    break
                except PermissionError:
                    time.sleep(0.2)
            else:
                shutil.rmtree(str(bindir), ignore_errors=True)


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)