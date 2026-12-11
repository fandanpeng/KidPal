"""KidPal 261211-dashscope-tts-backup — overlay 渲染开关 + 探针备份目标行为单测。

沿本仓离线渲染先例（acceptance 的 `_render`）/ 假 docker 真跑先例（包一
`test_deploy_observability_units.py`）：临时目录 + 桩 secrets.env 真跑 bash overlay，
断言真实退出码与渲染产物；探针备份目标用假 docker 可执行子进程真跑。零网络、零真
docker、零真凭据、零 ECS。

覆盖清单（taskpackage 实现清单 §6）：
  overlay：默认 Edge / AliBL 切换 / 非法值拒渲染 / 备份缺 key 拒渲染 / 备份块并存 /
           密钥展开 / env 优先于 secrets（分支）；
  tts_probe：TTS.AliBL 配置解析（PyYAML 路径 + 无 PyYAML 最小解析器 + 文件缺失）/
           备份目标 green / provider 缺失降级 red / 零音频 red / 状态件按 target 分槽。

  python -m pytest -q server/tests/test_tts_backup_switch_units.py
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
from unittest import mock

try:
    import yaml  # noqa: F401 — 有则覆盖 PyYAML 解析分支；无则最小解析器分支仍被覆盖
    _HAS_YAML = True
except ImportError:  # pragma: no cover
    _HAS_YAML = False

SERVER = Path(__file__).resolve().parents[1]
DEPLOY = SERVER / "deploy"
OVERLAY = DEPLOY / "apply-xiaozhi-overlay.sh"
TTS_PROBE = DEPLOY / "tts_probe.py"

STUB_DEVICE_TOKEN = "DTB-OFFLINE-RENDER-TOKEN-0123456789ABCDEF"
STUB_DASHSCOPE_KEY = "sk-dtb-unit-backup-key-0001"

BACKUP_MODEL = "qwen-audio-3.1-tts-flash"
BACKUP_VOICE = "longwan_v3.1"  # 261212 修订：human 2026-12-12 听音定选龙婉（原 longanhuan_v3.1）
BACKUP_FORMAT = "pcm"

_SUBS = ("inspect", "exec")

# 假 docker（探针备份目标驱动）：inspect → running true；exec 按 snippet 内容分派：
#   'run-task'   → 合成结果（FAKE_ALIBL_SCENARIO）；'os.path.exists' → 前置检查
#   （FAKE_ALIBL_NO_PROVIDER=1 → rc 1 = provider 缺失）。
_ALIBL_DOCKER_SHIM = r'''import json, os, sys


def do_inspect(args):
    print('true')
    return 0


def do_exec(args):
    cmd = ' '.join(args)
    if 'edge_tts' in cmd:
        if '__version__' in cmd:
            print('7.3.1')
        else:
            print(json.dumps({'result': 'ok', 'audio_bytes': 4096}))
        return 0
    if 'run-task' in cmd:
        sc = os.environ.get('FAKE_ALIBL_SCENARIO', 'green')
        if sc == 'green':
            print(json.dumps({'result': 'ok', 'audio_bytes': 8192}))
            return 0
        if sc == 'zero_audio':
            print(json.dumps({'result': 'zero_audio', 'audio_bytes': 0}))
            return 0
        if sc == 'auth_error':
            print(json.dumps({'result': 'auth_error', 'detail': '401 unauthorized'}))
            return 0
        if sc == 'exec_fail':
            sys.stderr.write('synthesis exploded\n')
            return 3
        print(json.dumps({'result': 'ok', 'audio_bytes': 4096}))
        return 0
    if 'os.path.exists' in cmd:
        if os.environ.get('FAKE_ALIBL_NO_PROVIDER') == '1':
            sys.stderr.write('no such file: alibl_stream.py\n')
            return 1
        return 0
    print('7.3.1')
    return 0


def main():
    a0 = os.path.basename(sys.argv[0])
    raw = sys.argv[1:]
    known = set(('inspect', 'exec'))
    if a0 in known:
        sub, args = a0, raw
    else:
        if raw and raw[0] == 'docker':
            raw = raw[1:]
        sub = raw[0] if raw else ''
        args = raw[1:] if raw else []
    if sub == 'inspect':
        return do_inspect(args)
    if sub == 'exec':
        return do_exec(args)
    return 0


if __name__ == '__main__':
    sys.exit(main())
'''


def _install_fake_docker(bindir: Path) -> None:
    if sys.platform == "win32":
        assert sys.executable, "sys.executable 为空，无法造假 docker"
        shutil.copyfile(sys.executable, str(bindir / "docker.exe"))
        for sub in _SUBS:
            (bindir / sub).write_text(_ALIBL_DOCKER_SHIM, encoding="utf-8", newline="\n")
    else:
        shim = bindir / "shim.py"
        shim.write_text(_ALIBL_DOCKER_SHIM, encoding="utf-8", newline="\n")
        wrapper = bindir / "docker"
        wrapper.write_text('#!/bin/sh\nexec "%s" "%s" "$@"\n'
                           % (sys.executable, shim), encoding="utf-8", newline="\n")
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


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


class TtsBackupOverlayUnits(unittest.TestCase):
    """overlay 离线渲染行为（真跑 bash，临时目录 + 桩 secrets.env）。"""

    maxDiff = None

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-ttsb-"))

    def tearDown(self):
        _rmtree_retry(self.tmp)

    def _render(self, *, env_selected=None, secrets_selected=None,
                key=STUB_DASHSCOPE_KEY):
        secrets = self.tmp / ("secrets-%s.env" % time.time_ns())
        lines = [
            "XIAOZHI_DEVICE_TOKEN=" + STUB_DEVICE_TOKEN,
            "OPENCLAW_TOKEN=stub-openclaw-token",
        ]
        if secrets_selected is not None:
            lines.append("KIDPAL_TTS_SELECTED=" + secrets_selected)
        lines.append("DASHSCOPE_API_KEY=" + key)
        secrets.write_text("\n".join(lines) + "\n", encoding="utf-8")

        root = self.tmp / ("rr-%s" % time.time_ns())
        env = dict(os.environ)
        env["XIAOZHI_ROOT"] = root.as_posix()
        env["XIAOZHI_SECRETS"] = secrets.as_posix()
        for var in ("XIAOZHI_DEVICE_TOKEN", "OPENCLAW_TOKEN",
                    "DASHSCOPE_API_KEY", "KIDPAL_TTS_SELECTED"):
            env.pop(var, None)
        if env_selected is not None:
            env["KIDPAL_TTS_SELECTED"] = env_selected

        proc = subprocess.run(
            ["bash", OVERLAY.as_posix()], capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=env, timeout=120)

        product = root / ".config.yaml"
        text = _read(product) if product.is_file() else ""
        return {"rc": proc.returncode, "stdout": proc.stdout,
                "stderr": proc.stderr, "exists": product.is_file(), "text": text}

    @staticmethod
    def _doc(render):
        return yaml.safe_load(render["text"]) if render["text"] else {}

    def test_default_render_is_edge_with_dormant_backup(self):
        r = self._render()
        self.assertEqual(r["rc"], 0, r["stderr"])
        doc = self._doc(r)
        self.assertEqual(doc["selected_module"]["TTS"], "EdgeTTS")
        tts = doc["TTS"]
        self.assertIn("EdgeTTS", tts)
        self.assertIn("AliBL", tts)
        self.assertEqual(tts["AliBL"]["type"], "alibl_stream")
        self.assertEqual(str(tts["AliBL"]["model"]), BACKUP_MODEL)
        self.assertEqual(str(tts["AliBL"]["voice"]), BACKUP_VOICE)
        self.assertEqual(str(tts["AliBL"]["format"]), BACKUP_FORMAT)

    def test_alibl_switch_selects_backup(self):
        r = self._render(secrets_selected="AliBL")
        self.assertEqual(r["rc"], 0, r["stderr"])
        doc = self._doc(r)
        self.assertEqual(doc["selected_module"]["TTS"], "AliBL")
        self.assertEqual(doc["TTS"]["AliBL"]["type"], "alibl_stream")
        # 备份 additive：主路径块仍在（回切安全）。
        self.assertIn("EdgeTTS", doc["TTS"])

    def test_illegal_switch_refuses_render(self):
        r = self._render(secrets_selected="BogusTTS")
        self.assertNotEqual(r["rc"], 0,
                            "非法开关值必须非零退出（语音全哑拦截）")
        self.assertFalse(r["exists"], "非法开关值必须 fail-closed 不写产物")
        self.assertTrue(r["stderr"].strip(), "拒渲染须有 stderr 说明")

    def test_backup_without_key_refuses_render(self):
        r = self._render(secrets_selected="AliBL", key="")
        self.assertNotEqual(r["rc"], 0, "选中备份但缺 key 必须非零退出")
        self.assertFalse(r["exists"], "缺 key 必须 fail-closed 不写产物")
        self.assertTrue(r["stderr"].strip(), "缺 key 拒渲染须有 stderr 说明")

    def test_backup_block_coexists_in_all_renders(self):
        for label, kw in (("default", {}),
                          ("alibl", {"secrets_selected": "AliBL"})):
            with self.subTest(scenario=label):
                r = self._render(**kw)
                self.assertEqual(r["rc"], 0, r["stderr"])
                tts = self._doc(r)["TTS"]
                self.assertIn("EdgeTTS", tts)
                self.assertIn("AliBL", tts)

    def test_key_expansion_injects_secret(self):
        r = self._render(secrets_selected="AliBL")
        self.assertEqual(r["rc"], 0, r["stderr"])
        self.assertEqual(
            str(self._doc(r)["TTS"]["AliBL"]["api_key"]), STUB_DASHSCOPE_KEY,
            "$DASHSCOPE_API_KEY 未从 secrets.env 展开进渲染块")

    def test_env_switch_precedence_over_secrets(self):
        r = self._render(env_selected="AliBL", secrets_selected="EdgeTTS")
        self.assertEqual(r["rc"], 0, r["stderr"])
        self.assertEqual(
            self._doc(r)["selected_module"]["TTS"], "AliBL",
            "env KIDPAL_TTS_SELECTED 应优先于 secrets.env（与其它凭据同法）")


class TtsProbeBackupUnits(unittest.TestCase):
    """tts_probe 备份目标（配置解析 + 假 docker 真跑）。"""

    maxDiff = None

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-ttsp-"))
        self.bindir = self.tmp / "bin"
        self.bindir.mkdir()
        _install_fake_docker(self.bindir)
        spec = importlib.util.spec_from_file_location("tts_probe_under_test", str(TTS_PROBE))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def tearDown(self):
        _rmtree_retry(self.tmp)

    # ── 配置解析（分支）─────────────────────────────────────────────────── #
    SAMPLE = (
        "selected_module:\n"
        "  TTS: AliBL\n"
        "TTS:\n"
        "  EdgeTTS:\n"
        "    type: edge\n"
        "    voice: zh-CN-XiaoxiaoNeural\n"
        "  AliBL:\n"
        "    type: alibl_stream\n"
        '    api_key: "sk-x"\n'
        "    model: qwen-audio-3.1-tts-flash\n"
        "    voice: longwan_v3.1\n"
        "    format: pcm\n"
    )

    def test_min_parser_reads_alibl_block(self):
        params = self.mod._min_parse_alibl(self.SAMPLE)
        self.assertEqual(params["model"], BACKUP_MODEL)
        self.assertEqual(params["voice"], BACKUP_VOICE)
        self.assertEqual(params["format"], BACKUP_FORMAT)

    def test_full_parse_reads_alibl_block(self):
        params = self.mod._parse_alibl_from_text(self.SAMPLE)
        self.assertEqual(params["model"], BACKUP_MODEL)
        self.assertEqual(params["voice"], BACKUP_VOICE)
        self.assertEqual(params["format"], BACKUP_FORMAT)

    def test_read_params_missing_file_returns_none(self):
        self.assertIsNone(
            self.mod._read_alibl_params(str(self.tmp / "nope.yaml")),
            "config 缺失 = 备份降级（None）")

    def test_parse_missing_block_returns_empty(self):
        text = "TTS:\n  EdgeTTS:\n    type: edge\n"
        self.assertEqual(self.mod._parse_alibl_from_text(text), {})
        self.assertEqual(self.mod._min_parse_alibl(text), {})

    # ── 默认 secrets 路径与优先级（261212：基目录 = 引擎 live 部署目录）────── #
    def test_default_secrets_path_is_engine_deploy_dir(self):
        """默认 secrets 文件 = <DEFAULT_ENGINE_DEPLOY_DIR>/secrets.env（单源派生）；
        把基目录重定向到临时目录并用桩值验证解析行为，不读任何真实文件。"""
        deploy_dir = self.mod.DEFAULT_ENGINE_DEPLOY_DIR
        self.assertEqual(
            self.mod.DEFAULT_SECRETS_FILE, deploy_dir + "/secrets.env",
            "默认 secrets 路径未派生自 DEFAULT_ENGINE_DEPLOY_DIR（须单源）")
        self.assertTrue(
            self.mod.DEFAULT_TTS_CONFIG.startswith(deploy_dir + "/"),
            "DEFAULT_TTS_CONFIG 未派生自 DEFAULT_ENGINE_DEPLOY_DIR（须单源）")

        stub = "sk-unit-default-engine-secrets-0001"
        tmp_dir = self.tmp / "engine-deploy-dir"
        tmp_dir.mkdir()
        (tmp_dir / "secrets.env").write_text(
            "DASHSCOPE_API_KEY=%s\n" % stub, encoding="utf-8")
        cleared = {k: v for k, v in os.environ.items()
                   if k not in ("DASHSCOPE_API_KEY", "KIDPAL_SECRETS")}
        with mock.patch.dict(os.environ, cleared, clear=True):
            with mock.patch.multiple(
                    self.mod,
                    DEFAULT_ENGINE_DEPLOY_DIR=str(tmp_dir),
                    DEFAULT_SECRETS_FILE=str(tmp_dir / "secrets.env")):
                got = self.mod._resolve_dashscope_key()
        self.assertEqual(
            got, stub,
            "默认密钥解析未读到 <引擎部署目录>/secrets.env（桩值对账失败）")

    def test_env_key_precedes_secrets_file(self):
        """优先级：env DASHSCOPE_API_KEY > KIDPAL_SECRETS 文件（两个不同桩值区分）。"""
        file_secret = "sk-unit-from-secrets-file-0002"
        env_secret = "sk-unit-from-env-0003"
        secrets = self.tmp / "priority-secrets.env"
        secrets.write_text("DASHSCOPE_API_KEY=%s\n" % file_secret, encoding="utf-8")
        base_clear = {k: v for k, v in os.environ.items()
                      if k not in ("DASHSCOPE_API_KEY", "KIDPAL_SECRETS")}

        with mock.patch.dict(os.environ, dict(base_clear, KIDPAL_SECRETS=str(secrets)),
                             clear=True):
            self.assertEqual(self.mod._resolve_dashscope_key(), file_secret)

        with mock.patch.dict(os.environ, dict(base_clear, KIDPAL_SECRETS=str(secrets),
                                              DASHSCOPE_API_KEY=env_secret), clear=True):
            self.assertEqual(self.mod._resolve_dashscope_key(), env_secret,
                             "env DASHSCOPE_API_KEY 应优先于 KIDPAL_SECRETS 文件")

    # ── 假 docker 真跑备份目标 ─────────────────────────────────────────── #
    def _write_config(self):
        cfg = self.tmp / ".config.yaml"
        cfg.write_text(self.SAMPLE, encoding="utf-8")
        return cfg

    def _write_secrets(self, key=STUB_DASHSCOPE_KEY):
        secrets = self.tmp / "secrets.env"
        secrets.write_text("DASHSCOPE_API_KEY=%s\n" % key, encoding="utf-8")
        return secrets

    def _run_alibl(self, *, scenario="green", no_provider=False,
                   key=STUB_DASHSCOPE_KEY, target="alibl"):
        alerts = self.tmp / ("alerts-%s" % time.time_ns())
        alerts.mkdir()
        cfg = self._write_config()
        secrets = self._write_secrets(key)
        env = dict(os.environ)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env.update({
            "FAKE_ALIBL_SCENARIO": scenario,
            "FAKE_ALIBL_NO_PROVIDER": "1" if no_provider else "0",
            "KIDPAL_TTS_CONFIG": str(cfg),
            "KIDPAL_ALIBL_PROVIDER_PATH": "/opt/xiaozhi-esp32-server/core/providers/tts/alibl_stream.py",
            "KIDPAL_SECRETS": str(secrets),
            "KIDPAL_ALERTS_DIR": str(alerts),
            "KIDPAL_TTS_PROBE_TIMEOUT": "5",
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        })
        env.pop("DASHSCOPE_API_KEY", None)
        argv = [sys.executable, str(TTS_PROBE)]
        if target is not None:
            argv += ["--target", target]
        proc = subprocess.run(
            argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(self.bindir), env=env, timeout=120)
        state = json.loads((alerts / "tts-probe-alibl.json").read_text(encoding="utf-8")) \
            if (alerts / "tts-probe-alibl.json").is_file() else None
        return proc, alerts, state

    def test_probe_alibl_green(self):
        proc, alerts, state = self._run_alibl(scenario="green")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIsNotNone(state)
        self.assertEqual(state["state"], "green")
        self.assertGreater(state["audio_bytes"], 0)
        self.assertEqual(state["target"], "alibl")
        # 状态件按 target 分槽：不写 edge 主槽。
        self.assertFalse((alerts / "tts-probe.json").exists(),
                         "备份目标不应写 edge 主槽 tts-probe.json")

    def test_probe_alibl_provider_missing_is_warning_red(self):
        proc, alerts, state = self._run_alibl(no_provider=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(state["state"], "red")
        self.assertEqual(state["severity"], "warning",
                         "备份红 = 警告（severity warning）")
        self.assertIn("alibl_stream.py", state["reason"])

    def test_probe_alibl_zero_audio_red(self):
        proc, alerts, state = self._run_alibl(scenario="zero_audio")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(state["state"], "red")

    def test_probe_alibl_auth_error_red(self):
        proc, alerts, state = self._run_alibl(scenario="auth_error")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(state["state"], "red")

    def test_default_run_probes_both_targets(self):
        """主备都要探：默认（无 --target）且 live config 在位 → 同轮探 edge + 备份，
        两槽状态件都绿。"""
        proc, alerts, alibl_state = self._run_alibl(scenario="green", target=None)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        edge_state = json.loads((alerts / "tts-probe.json").read_text(encoding="utf-8")) \
            if (alerts / "tts-probe.json").is_file() else None
        self.assertIsNotNone(edge_state, "默认运行须写 edge 主槽 tts-probe.json")
        self.assertEqual(edge_state["state"], "green")
        self.assertIsNotNone(alibl_state, "config 在位时默认运行须同轮探备份（tts-probe-alibl.json）")
        self.assertEqual(alibl_state["state"], "green")

    def test_probe_alibl_secret_via_docker_exec_env_not_ps(self):
        """密钥经 docker exec -e 注入：容器内 snippet 读 os.environ，不进 -c 参数串。"""
        src = _read(TTS_PROBE)
        self.assertIn("-e", src)
        self.assertIn("DASHSCOPE_API_KEY", src)
        # snippet 从 env 读 key（非字面量拼进 -c）。
        self.assertIn('os.environ.get("DASHSCOPE_API_KEY"', src)


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)