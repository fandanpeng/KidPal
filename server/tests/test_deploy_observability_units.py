"""KidPal 261211-deploy-observability-batch — engine_patch_check.py / tts_probe.py 行为单测。

沿 `server/tests/test_cron_triggers_units.py` 的「假 CLI 真跑」先例：临时目录造假 `docker`
可执行文件，让脚本子进程真跑，断言真实退出码与状态件。零网络、零真 docker、零外部资产。

覆盖 plan §3.1 清单：
  挂载：全对 / 缺一条 / 容器内摘要不符 / 版本回落到 7.2.6；
  标记行：有则绿 / 无标记且无建连 = 不判 / 无标记且有超宽限期建连 = 红 /
          无标记且建连仍在宽限期 = 不红 / 出现 INACTIVE 行 = 红；
  探针：green / 403 / 超时 / 连续 3 次 unknown 升级 / 零音频 / 容器未运行 / docker 缺失退出 2；
  隔离性：探针不碰 deploy-drift.json；探针不并入 verify-deploy.sh（源隔离）。

Windows 注（同 test_cron_triggers_units.py）：CreateProcess 解析裸命令名只认 PE，故假
`docker` 用 `sys.executable` 副本命名为 `docker.exe`，脚本体落同名目录的 `inspect` / `exec`
/ `logs` 文件里（python 把首个非选项参数当脚本名，故须以该目录为 cwd）。

  python -m pytest -q server/tests/test_deploy_observability_units.py
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1]
DEPLOY = SERVER / "deploy"
ENGINE_CHECK = DEPLOY / "engine_patch_check.py"
TTS_PROBE = DEPLOY / "tts_probe.py"
VERIFY = DEPLOY / "verify-deploy.sh"
COMPOSE = DEPLOY / "docker-compose.yml"

_SUBS = ("inspect", "exec", "logs", "ps", "version", "container", "info")


def _canon(p) -> str:
    """路径归一供前缀比较：反斜杠→正斜杠，剥字面 './' 前缀，剥 Windows 盘符。"""
    s = str(p or "").strip().replace("\\", "/")
    if s.startswith("./"):
        s = s[2:]
    if len(s) >= 2 and s[1] == ":" and s[0].isalpha():
        s = s[2:]
    return s


def _load_engine_module():
    """导入 engine_patch_check 读默认基目录常量（模块导入无副作用）。"""
    spec = importlib.util.spec_from_file_location(
        "engine_patch_check_units", str(ENGINE_CHECK))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# 假 docker：按 FAKE_MODE（engine|tts）与场景 env 回灌。恒从仓内 compose 现推挂载/版本，
# 不写死，故引擎检查的「不硬编码」纪律在假 docker 侧同样成立。
_DOCKER_SHIM = r'''import hashlib, json, os, re, sys, time

DEPLOY = os.environ.get('FAKE_DOCKER_DEPLOY_DIR', '')
COMPOSE = os.path.join(DEPLOY, 'docker-compose.yml')
MODE = os.environ.get('FAKE_MODE', 'engine')
STARTED_AT = '2020-01-01T00:00:00.000000000Z'


def compose_text():
    try:
        with open(COMPOSE, 'r', encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return ''


def engine_mounts():
    out = []
    for m in re.finditer(r'(?m)^\s*-\s+(\S+):(\S+)\s*$', compose_text()):
        host, dest = m.group(1), m.group(2)
        if host.startswith('./engine-patch/'):
            src = os.path.normpath(os.path.join(DEPLOY, host[2:]))
            out.append({'Type': 'bind', 'Source': src, 'Destination': dest})
    if os.environ.get('FAKE_ENGINE_DROP_MOUNT') == '1' and out:
        out = out[:-1]
    return out


def edge_version():
    m = re.search(r'edge_tts-([0-9][0-9A-Za-z.\-]*)\.dist-info', compose_text())
    base = m.group(1) if m else '7.3.1'
    return os.environ.get('FAKE_ENGINE_VERSION_OVERRIDE') or base


def edge_dir():
    for v in engine_mounts():
        if v['Destination'].rstrip('/').endswith('/edge_tts'):
            return v['Destination'].rstrip('/')
    return '/usr/local/lib/python3.10/site-packages/edge_tts'


def dest_to_host(dest):
    for v in engine_mounts():
        if v['Destination'] == dest:
            return v['Source']
    for v in engine_mounts():
        base = v['Destination'].rstrip('/')
        if dest.startswith(base + '/'):
            return os.path.join(v['Source'], dest[len(base) + 1:])
    return None


def logs_text():
    sc = os.environ.get('FAKE_ENGINE_LOGS_SCENARIO', 'present')
    head = STARTED_AT + ' startup\n'
    if sc == 'present':
        return head + '2020-01-01T00:10:00.000000000Z kidpal display-strip patch active\n'
    if sc == 'pending':
        return head + '2020-01-01T00:00:05.000000000Z loaded config, awaiting devices\n'
    if sc == 'beyond':
        return head + '2020-01-01T00:10:00.000000000Z WsConn - conn - Headers: {"d":"x"}\n'
    if sc == 'within':
        return head + '2020-01-01T00:00:30.000000000Z WsConn - conn - Headers: {"d":"x"}\n'
    if sc == 'inactive':
        return (head + '2020-01-01T00:10:00.000000000Z kidpal display-strip patch active\n'
                '2020-01-01T00:10:00.500000000Z kidpal persistent-session patch INACTIVE openai.py missing\n')
    return head


def do_exec(args):
    cmd = ' '.join(args)
    low = cmd.lower()
    if MODE == 'tts':
        if '__version__' in cmd and 'Communicate' not in cmd:
            print(edge_version())
            return 0
        sc = os.environ.get('FAKE_TTS_SCENARIO', 'green')
        if sc == 'timeout':
            time.sleep(30)
            print(json.dumps({'result': 'ok', 'audio_bytes': 1}))
            return 0
        if sc == 'exec_fail':
            sys.stderr.write('synthesis exploded\n')
            return 3
        if sc == 'handshake_403':
            print(json.dumps({'result': 'handshake_403', 'detail': '403 forbidden'}))
            return 0
        if sc == 'zero_audio':
            print(json.dumps({'result': 'zero_audio', 'audio_bytes': 0}))
            return 0
        print(json.dumps({'result': 'ok', 'audio_bytes': 4096}))
        return 0
    # engine mode
    if 'edge_tts' in cmd or 'edge-tts' in cmd:
        want_ver = '__version__' in cmd or 'version' in low
        want_file = '__file__' in cmd or '.py' in cmd
        ver = edge_version()
        fpath = edge_dir() + '/__init__.py'
        if want_ver and not want_file:
            print(ver)
        elif want_file and not want_ver:
            print(fpath)
        else:
            print(ver)
            print(fpath)
        return 0
    if os.environ.get('FAKE_ENGINE_BAD_DIGEST') == '1':
        print('00000000000000000000000000000000')
        return 0
    tokens = re.findall(r'(/[^\s\'"]+)', cmd)
    dest = None
    for t in tokens:
        if dest_to_host(t) is not None:
            dest = t
            break
    host = dest_to_host(dest) if dest else None
    if host and os.path.isfile(host):
        with open(host, 'rb') as fh:
            h = hashlib.md5(fh.read()).hexdigest()
    else:
        h = hashlib.md5(b'').hexdigest()
    print(h)
    return 0


def do_inspect(args):
    fmt = None
    i = 0
    while i < len(args):
        if args[i] in ('--format', '-f') and i + 1 < len(args):
            fmt = args[i + 1]
            i += 2
        else:
            i += 1
    mounts = engine_mounts()
    if fmt is None:
        print(json.dumps([{'Mounts': mounts,
                           'State': {'StartedAt': STARTED_AT, 'Running': True}}]))
        return 0
    if 'Mounts' in fmt:
        print(json.dumps(mounts))
        return 0
    if 'StartedAt' in fmt:
        print(STARTED_AT)
        return 0
    if 'Running' in fmt:
        running = os.environ.get('FAKE_TTS_RUNNING', '1') != '0'
        print('true' if running else 'false')
        return 0
    print('{}')
    return 0


def main():
    a0 = os.path.basename(sys.argv[0])
    raw = sys.argv[1:]
    known = set(('inspect', 'exec', 'logs', 'ps', 'version', 'container', 'info'))
    if a0 in known:
        sub = a0
        args = raw
    else:
        if raw and raw[0] == 'docker':
            raw = raw[1:]
        sub = raw[0] if raw else ''
        args = raw[1:] if raw else []
    if sub == 'inspect':
        return do_inspect(args)
    if sub == 'exec':
        return do_exec(args)
    if sub == 'logs':
        sys.stdout.write(logs_text())
        return 0
    if sub == 'version':
        print('Docker version 24.0.0, build fake')
        return 0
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


class DeployObservabilityUnits(unittest.TestCase):

    maxDiff = None

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-dob-units-"))
        self.bindir = self.tmp / "bin"
        self.bindir.mkdir()
        self.empty = self.tmp / "empty"
        self.empty.mkdir()
        _install_fake_docker(self.bindir)

    def tearDown(self):
        _rmtree_retry(self.tmp)

    # ── 驱动 engine_patch_check（假 docker 真跑）──────────────────────────── #
    def _run_engine(self, *, drop_mount=False, bad_digest=False, logs="present",
                    version_override=None, alerts=None):
        alerts = alerts or (self.tmp / "alerts-engine")
        alerts.mkdir(exist_ok=True)
        env = dict(os.environ)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env.update({
            "FAKE_DOCKER_DEPLOY_DIR": str(DEPLOY),
            "FAKE_MODE": "engine",
            "FAKE_ENGINE_DROP_MOUNT": "1" if drop_mount else "0",
            "FAKE_ENGINE_BAD_DIGEST": "1" if bad_digest else "0",
            "FAKE_ENGINE_LOGS_SCENARIO": logs,
            "KIDPAL_COMPOSE_FILE": str(COMPOSE),
            "KIDPAL_DEPLOY_DIR": str(DEPLOY),
            "KIDPAL_ALERTS_DIR": str(alerts),
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        if version_override:
            env["FAKE_ENGINE_VERSION_OVERRIDE"] = version_override
        return subprocess.run(
            [sys.executable, str(ENGINE_CHECK), "--no-alerts"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(self.bindir), env=env, timeout=180,
        )

    # ── 驱动 engine_patch_check（默认基目录三态；状态件读回）───────────────── #
    def _run_engine_state(self, env_updates):
        """剥净 compose 系三 env 后按需覆写，alerts 开（落 engine-patch.json），读状态件。"""
        alerts = self.tmp / ("alerts-state-%s" % time.time_ns())
        alerts.mkdir()
        env = dict(os.environ)
        for var in ("KIDPAL_COMPOSE_FILE", "KIDPAL_COMPOSE", "KIDPAL_DEPLOY_DIR"):
            env.pop(var, None)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env.update({
            "FAKE_DOCKER_DEPLOY_DIR": str(DEPLOY),
            "FAKE_MODE": "engine",
            "FAKE_ENGINE_LOGS_SCENARIO": "present",
            "KIDPAL_ALERTS_DIR": str(alerts),
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        env.update(env_updates)
        proc = subprocess.run(
            [sys.executable, str(ENGINE_CHECK)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(self.bindir), env=env, timeout=180,
        )
        state_path = alerts / "engine-patch.json"
        state = (json.loads(state_path.read_text(encoding="utf-8"))
                 if state_path.is_file() else None)
        return proc, state

    def _assert_sources_under(self, state, base_dir, tag):
        self.assertIsNotNone(state, f"{tag}: 状态件 engine-patch.json 未落盘")
        mounts = state.get("expected_mounts") or []
        self.assertTrue(mounts, f"{tag}: expected_mounts 为空（未从 compose 现推）")
        prefix = _canon(base_dir).rstrip("/") + "/"
        for m in mounts:
            self.assertTrue(
                _canon(m.get("source")).startswith(prefix),
                f"{tag}: expected_mounts.source={m.get('source')!r} 未落在 {base_dir!r} 下")

    # ── 驱动 tts_probe（假 docker 真跑）────────────────────────────────── #
    def _run_probe(self, *, scenario="green", running=True, timeout=5,
                   alerts=None, bindir_on_path=True):
        alerts = alerts or (self.tmp / "alerts-tts")
        alerts.mkdir(exist_ok=True)
        env = dict(os.environ)
        if bindir_on_path:
            env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        else:
            env["PATH"] = str(self.empty)  # 无 docker.exe → docker 不可用 → 探针 exit 2
        env.update({
            "FAKE_DOCKER_DEPLOY_DIR": str(DEPLOY),
            "FAKE_MODE": "tts",
            "FAKE_TTS_SCENARIO": scenario,
            "FAKE_TTS_RUNNING": "1" if running else "0",
            "KIDPAL_ALERTS_DIR": str(alerts),
            "KIDPAL_TTS_PROBE_TIMEOUT": str(timeout),
            "KIDPAL_TTS_PROBE_TEXT": "探针",
            "KIDPAL_TTS_PROBE_VOICE": "zh-CN-XiaoxiaoNeural",
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        cwd = self.bindir if bindir_on_path else self.empty
        return subprocess.run(
            [sys.executable, str(TTS_PROBE)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(cwd), env=env, timeout=120,
        )

    @staticmethod
    def _state(alerts: Path) -> dict:
        return json.loads((alerts / "tts-probe.json").read_text(encoding="utf-8"))

    # ================================================================== #
    # 挂载 / 摘要 / 版本（engine_patch_check）
    # ================================================================== #
    def test_engine_all_mounts_ok_green(self):
        p = self._run_engine(logs="present")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_engine_missing_mount_red(self):
        p = self._run_engine(drop_mount=True, logs="present")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("mount", (p.stdout + p.stderr).lower())

    def test_engine_digest_mismatch_red(self):
        p = self._run_engine(bad_digest=True, logs="present")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("digest", (p.stdout + p.stderr).lower())

    def test_engine_version_fallback_red(self):
        p = self._run_engine(logs="present", version_override="7.2.6")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        combined = p.stdout + p.stderr
        self.assertIn("edge-tts", combined.lower())
        self.assertIn("7.2.6", combined)

    # ================================================================== #
    # 默认基目录（261212：相对挂载源展开基目录 = 引擎 live 部署目录）
    # ================================================================== #
    def test_engine_default_mount_base_is_engine_deploy_dir(self):
        """剥净 KIDPAL_COMPOSE_FILE / KIDPAL_COMPOSE / KIDPAL_DEPLOY_DIR → 默认基目录 =
        DEFAULT_ENGINE_DEPLOY_DIR，expected_mounts[*].source 全部落在其下（不写死路径）。"""
        mod = _load_engine_module()
        deploy_dir = mod.DEFAULT_ENGINE_DEPLOY_DIR
        proc, state = self._run_engine_state({})
        self._assert_sources_under(state, deploy_dir, "默认基目录")
        self.assertEqual(
            _canon(state.get("mount_base_dir")).rstrip("/"),
            _canon(deploy_dir).rstrip("/"),
            "状态件 mount_base_dir 未记录默认引擎部署目录")

    def test_engine_deploy_dir_env_is_base_dir(self):
        """KIDPAL_DEPLOY_DIR → 基目录 = 该目录（compose 内容也取自该目录）。"""
        base = self.tmp / "deploy-dir-env"
        base.mkdir()
        shutil.copyfile(str(COMPOSE), str(base / "docker-compose.yml"))
        proc, state = self._run_engine_state({"KIDPAL_DEPLOY_DIR": str(base)})
        self._assert_sources_under(state, base, "KIDPAL_DEPLOY_DIR")

    def test_engine_explicit_compose_file_wins_over_deploy_dir(self):
        """KIDPAL_COMPOSE_FILE 与 KIDPAL_DEPLOY_DIR 同时存在 → 以显式文件所在目录为准。"""
        explicit = self.tmp / "explicit-compose"
        explicit.mkdir()
        shutil.copyfile(str(COMPOSE), str(explicit / "docker-compose.yml"))
        fallback = self.tmp / "deploy-dir-fallback"
        fallback.mkdir()
        shutil.copyfile(str(COMPOSE), str(fallback / "docker-compose.yml"))
        proc, state = self._run_engine_state({
            "KIDPAL_COMPOSE_FILE": str(explicit / "docker-compose.yml"),
            "KIDPAL_DEPLOY_DIR": str(fallback),
        })
        self._assert_sources_under(state, explicit, "显式 compose 文件优先")

    # ================================================================== #
    # 标记行三态（engine_patch_check）
    # ================================================================== #
    def test_marker_present_green(self):
        p = self._run_engine(logs="present")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_marker_pending_not_judged(self):
        p = self._run_engine(logs="pending")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("INACTIVE", p.stdout + p.stderr)

    def test_marker_beyond_grace_red(self):
        p = self._run_engine(logs="beyond")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        combined = p.stdout + p.stderr
        self.assertTrue(any(t in combined for t in ("conn", "connect", "建连", "连接")),
                        f"判红但输出未指向建连行：{combined!r}")

    def test_marker_within_grace_not_red(self):
        p = self._run_engine(logs="within")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_marker_inactive_red(self):
        p = self._run_engine(logs="inactive")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("INACTIVE", p.stdout + p.stderr)

    # ================================================================== #
    # TTS 探针（tts_probe）
    # ================================================================== #
    def test_probe_green(self):
        alerts = self.tmp / "a-green"
        p = self._run_probe(scenario="green", alerts=alerts)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        st = self._state(alerts)
        self.assertEqual(st["state"], "green")
        self.assertGreater(st["audio_bytes"], 0)

    def test_probe_handshake_403_red(self):
        alerts = self.tmp / "a-403"
        p = self._run_probe(scenario="handshake_403", alerts=alerts)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self._state(alerts)["state"], "red")

    def test_probe_zero_audio_red(self):
        alerts = self.tmp / "a-zero"
        p = self._run_probe(scenario="zero_audio", alerts=alerts)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self._state(alerts)["state"], "red")

    def test_probe_timeout_unknown(self):
        alerts = self.tmp / "a-timeout"
        p = self._run_probe(scenario="timeout", timeout=1, alerts=alerts)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)  # 单次 unknown 不升级
        self.assertEqual(self._state(alerts)["state"], "unknown")

    def test_probe_consecutive_unknown_escalates_red(self):
        alerts = self.tmp / "a-esc"
        r1 = self._run_probe(scenario="exec_fail", alerts=alerts)
        r2 = self._run_probe(scenario="exec_fail", alerts=alerts)
        r3 = self._run_probe(scenario="exec_fail", alerts=alerts)
        self.assertEqual([r1.returncode, r2.returncode], [0, 0],
                         r1.stdout + r1.stderr + r2.stdout + r2.stderr)
        self.assertEqual(r3.returncode, 1, r3.stdout + r3.stderr)
        st = self._state(alerts)
        self.assertEqual(st["state"], "red")
        self.assertGreaterEqual(st["consecutive_unknown"], 3)

    def test_probe_container_not_running_red(self):
        alerts = self.tmp / "a-down"
        p = self._run_probe(scenario="green", running=False, alerts=alerts)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual(self._state(alerts)["state"], "red")

    def test_probe_docker_missing_exit_2(self):
        alerts = self.tmp / "a-nodocker"
        p = self._run_probe(scenario="green", alerts=alerts, bindir_on_path=False)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)

    # ================================================================== #
    # 隔离性
    # ================================================================== #
    def test_probe_does_not_touch_deploy_drift(self):
        alerts = self.tmp / "a-iso"
        p = self._run_probe(scenario="green", alerts=alerts)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse((alerts / "deploy-drift.json").exists(),
                         "探针只应写自己的 tts-probe.json，不得落 deploy-drift.json")

    def test_verify_does_not_embed_probe(self):
        """探针与漂移核验隔离：verify-deploy.sh 零 tts_probe/Communicate/edge_tts 合成调用
        （外部网络抖动不得误拦部署）。"""
        src = VERIFY.read_text(encoding="utf-8", errors="replace")
        for token in ("tts_probe", "Communicate", "import edge_tts",
                      "edge_tts.Communicate", "synthesize", "stream()"):
            self.assertNotIn(token, src,
                             f"verify-deploy.sh 出现网络合成调用标记 {token!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)