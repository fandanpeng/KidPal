"""KidPal 261212-deploy-dry-run-readonly-stamp-baseline — 部署脚本新逻辑单测。

覆盖本包新增的纯逻辑（真 bash + 真 git，临时仓库夹具，零网络、零真实 /opt/kidpal 写）：
  · verify-deploy.sh 基准解析四态：显式 --base 有效 / 显式 --base 不可解析 /
    戳有效 / 戳读不出或提交不存在 / 戳不存在回落 HEAD；
  · 报告 repo_commit 与 base_source 字段；
  · deploy.sh 空跑只读（HEAD 不变）与 --ref 不可解析的非零退出；
  · deploy.sh 戳缺失时报错且不进取码。

夹具沿用 `server/tests/test_deploy_observability_units.py` 的 PATH 垫片先例：python3、
docker（compose ps 五容器 running）、curl 恒空操作，令 verify 尾部 Honcho/backfill 段判绿，
使「verify 退出码 0 ⇔ 清单比对段零漂移」。真实 deploy.sh / verify-deploy.sh 逐字节入夹具仓库。

  python -m pytest -q --import-mode=importlib server/tests/test_deploy_dry_run_units.py
"""

from __future__ import annotations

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

SERVER = Path(__file__).resolve().parents[1]
DEPLOY = SERVER / "deploy"
DEPLOY_SH = DEPLOY / "deploy.sh"
VERIFY_SH = DEPLOY / "verify-deploy.sh"

REAL_GIT = shutil.which("git")
REAL_BASH = shutil.which("bash")
PY_EXE = str(sys.executable).replace("\\", "/")

DOCKER_SHIM_PY = '''import sys
a = sys.argv[1:]
if a[:1] == ["compose"] and "ps" in a:
    for i in range(5):
        print("svc%d running" % i)
    sys.exit(0)
sys.exit(0)
'''


def setUpModule():  # noqa: N802 (unittest 钩子)
    if os.path.isdir("/opt/kidpal") or Path("/opt/kidpal").exists():
        raise unittest.SkipTest(
            "/opt/kidpal 真实存在——本离线单测只在 host 跑，不在 ECS / 正式部署环境运行")


def _rmtree_retry(path: Path) -> None:
    def _onerr(func, p, exc_info):
        try:
            os.chmod(p, 0o700)
            func(p)
        except OSError:
            pass
    for _ in range(10):
        try:
            shutil.rmtree(str(path), onerror=_onerr)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            time.sleep(0.2)
    shutil.rmtree(str(path), ignore_errors=True)


def _run(cmd, cwd=None, env=None, timeout=180):
    return subprocess.run(
        cmd, cwd=str(cwd) if cwd else None, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout)


def _git(*args, cwd=None):
    assert REAL_GIT, "git 不可用，夹具无法构建（infra）"
    return _run([REAL_GIT, *args], cwd=cwd)


class _Repo:
    """临时仓库夹具：committed A（已部署）/ B（远端较新），depth-1 部署克隆 + 垫片。"""

    def __init__(self):
        assert REAL_GIT, "git 不可用（infra）"
        assert REAL_BASH, "bash 不可用（infra）"
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-dry-units-"))
        self.bindir = self.tmp / "bin"
        self.bindir.mkdir()
        self.live = self.tmp / "live"
        self.live.mkdir()
        self.alerts = self.tmp / "alerts"
        self.alerts.mkdir()
        self.honcho = self.tmp / "honcho"
        (self.honcho / "backfill").mkdir(parents=True)
        self._install_shims()
        self._build_repo()

    def _write(self, path: Path, text: str, mode: int = 0o755) -> None:
        path.write_text(text, encoding="utf-8", newline="\n")
        try:
            os.chmod(path, mode)
        except OSError:
            pass

    def _install_shims(self) -> None:
        b = self.bindir
        # bash 经 PATH 解析裸 python3（acceptance / observability 先例）。
        self._write(b / "python3", '#!/bin/sh\nexec "%s" "$@"\n' % PY_EXE)
        self._write(b / "curl", "#!/bin/sh\nexit 0\n")
        self._write(b / "docker_shim.py", DOCKER_SHIM_PY, 0o644)
        self._write(
            b / "docker",
            '#!/bin/sh\nexec "%s" "%s" "$@"\n'
            % (PY_EXE, str(b / "docker_shim.py").replace("\\", "/")))

    def _build_repo(self) -> None:
        t = self.tmp
        seed = t / "seed"
        seed.mkdir()
        for args in (("init", "-b", "main"),
                     ("config", "user.email", "units@example.invalid"),
                     ("config", "user.name", "units")):
            r = _git(*args, cwd=seed)
            assert r.returncode == 0, r.stderr
        dep = seed / "server" / "deploy"
        dep.mkdir(parents=True)
        # 真实脚本逐字节进夹具（builder 改动即被测）。
        (dep / "deploy.sh").write_bytes(DEPLOY_SH.read_bytes())
        (dep / "verify-deploy.sh").write_bytes(VERIFY_SH.read_bytes())
        (seed / "payload").mkdir()
        (seed / "payload" / "one.txt").write_text("vA\n", encoding="utf-8", newline="\n")
        liveposix = str(self.live).replace("\\", "/")
        manifest = (
            "version: 1\n"
            "entries:\n"
            "  - src: payload/one.txt\n"
            "    dst: %s/one.txt\n"
            "    owner: deploy.sh\n"
            "    verify: md5\n"
            "    restart: front\n" % liveposix)
        (dep / "manifest.yaml").write_text(manifest, encoding="utf-8", newline="\n")
        _git("add", "-A", cwd=seed)
        _git("commit", "-m", "A", cwd=seed)
        self.commit_a = _git("rev-parse", "HEAD", cwd=seed).stdout.strip()
        self.remote = t / "remote.git"
        _git("clone", "--bare", str(seed), str(self.remote))
        self.clone = t / "clone"
        _git("clone", "--depth", "1",
             "file:///" + str(self.remote).replace("\\", "/"), str(self.clone))
        # B = 远端较新提交（one.txt 变了）；live 仍 = 已部署提交 A 的内容。
        (seed / "payload" / "one.txt").write_text("vB\n", encoding="utf-8", newline="\n")
        _git("commit", "-am", "B", cwd=seed)
        self.commit_b = _git("rev-parse", "HEAD", cwd=seed).stdout.strip()
        assert self.commit_a != self.commit_b
        _git("push", str(self.remote), "main", cwd=seed)
        (self.live / "one.txt").write_text("vA\n", encoding="utf-8", newline="\n")
        self.stamp = t / "stamp"
        self.write_stamp()

    def write_stamp(self, content: str | None = None) -> None:
        if content is None:
            content = "commit=%s\ndeployed_at=2026-12-12T00:00:00+00:00\n" % self.commit_a
        self.stamp.write_text(content, encoding="utf-8", newline="\n")

    def env(self) -> dict:
        env = dict(os.environ)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env["KIDPAL_ALERTS_DIR"] = str(self.alerts)
        env["KIDPAL_DEPLOYED_COMMIT"] = str(self.stamp)
        env["KIDPAL_HONCHO_DIR"] = str(self.honcho)
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return env

    def _bash(self, command: str):
        script = "cd '%s' && %s" % (str(self.clone).replace("\\", "/"), command)
        return _run([REAL_BASH, "-c", script], env=self.env())

    def verify(self, *args):
        extra = (" " + " ".join(args)) if args else ""
        return self._bash("bash server/deploy/verify-deploy.sh" + extra)

    def deploy(self, *args):
        extra = (" " + " ".join(args)) if args else ""
        return self._bash("bash server/deploy/deploy.sh" + extra)

    def head(self) -> str:
        return _git("-C", str(self.clone), "rev-parse", "HEAD").stdout.strip()

    def checkout_remote_main(self) -> None:
        _git("-C", str(self.clone), "fetch", "origin", "main")
        _git("-C", str(self.clone), "checkout", "origin/main")

    def report(self) -> dict | None:
        p = self.alerts / "deploy-drift.json"
        if not p.is_file():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None


def _combined(p) -> str:
    return (p.stdout or "") + "\n" + (p.stderr or "")


def _drift_count(stdout: str):
    m = re.search(r'"drift_count"\s*:\s*(\d+)', stdout or "")
    return int(m.group(1)) if m else None


class DeployDryRunUnits(unittest.TestCase):

    maxDiff = None

    def setUp(self):
        self.fx = _Repo()

    def tearDown(self):
        _rmtree_retry(self.fx.tmp)

    # ================================================================== #
    # 基准解析：显式 --base
    # ================================================================== #
    def test_explicit_base_valid_uses_deployed_commit(self):
        """--base A：HEAD 在 B、live=A 内容时零漂移；报告 repo_commit=A、base_source=explicit。"""
        self.fx.checkout_remote_main()
        self.assertEqual(self.fx.head(), self.fx.commit_b)
        p = self.fx.verify("--base", self.fx.commit_a)
        combined = _combined(p)
        self.assertEqual(p.returncode, 0, combined)
        self.assertEqual(_drift_count(p.stdout), 0, combined)
        self.assertNotIn("DRIFT [", combined, combined)
        report = self.fx.report()
        self.assertIsNotNone(report, "deploy-drift.json 未落盘")
        self.assertEqual(str(report.get("repo_commit")), self.fx.commit_a, report)
        self.assertEqual(str(report.get("base_source")), "explicit", report)

    def test_explicit_base_invalid_exits_2_no_fallback(self):
        """--base 不可解析：退出码 2、报错指向基准、不出现「未知参数」、不输出漂移清单。"""
        bad = "no-such-base-ref-zzz"
        p = self.fx.verify("--base", bad)
        combined = _combined(p)
        self.assertEqual(p.returncode, 2, combined)
        self.assertNotIn("未知参数", combined)
        self.assertTrue(
            bad in combined or any(t in combined for t in ("解析", "resolve", "基准")),
            f"报错未指向基准解析：{combined!r}")
        self.assertNotIn("drift_count", p.stdout or "")

    # ================================================================== #
    # 基准解析：缺省戳
    # ================================================================== #
    def test_stamp_default_uses_stamp_commit(self):
        """缺省模式：戳=A、HEAD=B、live=A → 零漂移；报告 repo_commit=A、base_source=stamp。"""
        self.fx.checkout_remote_main()
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(p.returncode, 0, combined)
        self.assertEqual(_drift_count(p.stdout), 0, combined)
        self.assertNotIn("DRIFT [", combined, combined)
        report = self.fx.report()
        self.assertIsNotNone(report, "deploy-drift.json 未落盘")
        self.assertEqual(str(report.get("repo_commit")), self.fx.commit_a, report)
        self.assertEqual(str(report.get("base_source")), "stamp", report)
        self.assertTrue(
            any(t in combined for t in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"缺省模式未显示基准来自戳：{combined!r}")

    def test_stamp_unreadable_exits_2(self):
        """戳存在但读不出 commit：退出码 2、报错指向戳与解析、不输出漂移清单。"""
        self.fx.write_stamp("garbage-without-commit-line\n")
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(p.returncode, 2, combined)
        self.assertTrue(
            any(t in combined for t in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"报错未指向戳：{combined!r}")
        self.assertTrue(
            any(t in combined for t in ("解析", "读取", "不存在", "无法")),
            f"报错未说明不可解析：{combined!r}")
        self.assertNotIn("drift_count", p.stdout or "")

    def test_stamp_unknown_commit_exits_2(self):
        """戳里的提交在克隆里不存在：退出码 2、报错含戳与不存在/无法、不回落 HEAD。"""
        self.fx.write_stamp("commit=%s\n" % ("0" * 40))
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(p.returncode, 2, combined)
        self.assertTrue(
            any(t in combined for t in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"报错未指向戳：{combined!r}")
        self.assertTrue(
            any(t in combined for t in ("不存在", "无法", "解析", "unknown", "resolve")),
            f"报错未说明提交不存在：{combined!r}")
        self.assertNotIn("drift_count", p.stdout or "")

    def test_no_stamp_falls_back_to_head_with_notice(self):
        """戳不存在：以 HEAD 为基准、报告 repo_commit==HEAD、base_source=head、输出含 HEAD。"""
        self.fx.stamp.unlink()
        head = self.fx.head()
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(p.returncode, 0, combined)
        self.assertEqual(_drift_count(p.stdout), 0, combined)
        report = self.fx.report()
        self.assertIsNotNone(report, "deploy-drift.json 未落盘")
        self.assertEqual(str(report.get("repo_commit")), head, report)
        self.assertEqual(str(report.get("base_source")), "head", report)
        self.assertIn("HEAD", combined, f"无戳回落 HEAD 时缺少提示：{combined!r}")

    # ================================================================== #
    # 空跑只读 / 目标提交解析
    # ================================================================== #
    def test_dry_run_keeps_head(self):
        """空跑：不 checkout，HEAD 前后一致（只读预览）。"""
        head_before = self.fx.head()
        p = self.fx.deploy("--dry-run")
        combined = _combined(p)
        self.assertEqual(p.returncode, 0, combined)
        self.assertEqual(self.fx.head(), head_before,
                         f"空跑改动了 HEAD：{head_before} → {self.fx.head()}")

    def test_dry_run_unresolvable_ref_fails_head_unchanged(self):
        """空跑 --ref 不可解析：非零退出、明确报错、HEAD 不变。"""
        head_before = self.fx.head()
        bad = "does-not-exist-zzz"
        p = self.fx.deploy("--dry-run", "--ref", bad)
        combined = _combined(p)
        self.assertNotEqual(p.returncode, 0, combined)
        self.assertEqual(self.fx.head(), head_before, "不可解析 --ref 改动了 HEAD")
        self.assertTrue(
            bad in combined or any(t in combined for t in ("解析", "无法", "resolve")),
            f"未给出明确报错：{combined!r}")

    # ================================================================== #
    # 戳缺失：报错且不进取码
    # ================================================================== #
    def test_deploy_missing_stamp_errors_before_fetch(self):
        """deploy.sh 戳缺失：非零退出、报错含戳与两种处置、HEAD 不变（不进取码）。"""
        self.fx.stamp.unlink()
        head_before = self.fx.head()
        p = self.fx.deploy()
        combined = _combined(p)
        self.assertNotEqual(p.returncode, 0, combined)
        self.assertTrue(
            any(t in combined for t in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"报错未指向戳：{combined!r}")
        self.assertTrue(
            any(t in combined for t in ("--first-run", "首次", "恢复")),
            f"报错未说明两种处置：{combined!r}")
        self.assertEqual(self.fx.head(), head_before, "戳缺失时仍改动了 HEAD")


if __name__ == "__main__":
    unittest.main(verbosity=2)