"""Frozen acceptance tests — TaskPackage 261212-deploy-dry-run-readonly-stamp-baseline
（rigor=lite / riskTier=medium / sourceType=regression；plan =
delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/plan.md）

subsystem = `server/deploy` 部署入口的两个缺陷：① `deploy.sh --dry-run` 会 `git checkout`
移动部署克隆 HEAD（空跑不读只写）；② 部署前漂移核验 / 每晚巡检隐含依赖「克隆 HEAD =
上一次已部署提交」，HEAD 停在未部署的新提交上时把「尚未部署的变更」误判成「线上漂移」。
修复后：空跑只读（不 checkout），漂移核验以 `.deployed-commit` 戳记录的已部署提交为基准
（`verify-deploy.sh --base`），戳缺失/不可解析时部署直接报错、不回落到 HEAD。

冻结信息
  changeId : 261212-deploy-dry-run-readonly-stamp-baseline
  冻结日期 : 2026-12-12（acceptance-author）
  覆盖 AC  : DRY-A1 .. DRY-A14（plan §5.1 验收表；live 段 DRY-L1..L5 归主线程运维轮，
             不在本件、不 auto-run）
  写域     : 本件 = 本包唯一冻结验收写点；builder / fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

===========================================================================
条目 × 覆盖（机器可识别；方法名带 DRY 编号；括号后缀一律不用）：
  · DRY-A1  test_dry_a1_dry_run_keeps_head_and_worktree
        空跑前后 `git rev-parse HEAD` 相同、`git status --porcelain` 输出相同。设计态红
        （真跑 deploy.sh --dry-run；旧实现 fetch 后 checkout origin/main 把 HEAD 推到新提交）。
  · DRY-A2  test_dry_a2_preview_reads_target_commit
        空跑预览来自目标提交：相对 live 有变化的条目列出、无变化的不列出。现态绿
        （新旧实现都从目标提交 B 取内容；夹具 one.txt 在 B 变了、two.txt 未变）。
  · DRY-A3  test_dry_a3_deploy_precheck_refusal_keeps_head
        不带参数正式部署：部署前核验失败 → 退出码 1、输出含 REFUSE、HEAD 不变、
        未进入取码（无 `== git fetch + checkout` 头）。现态绿（真跑 verify-deploy.sh）。
  · DRY-A4  test_dry_a4_first_run_skips_precheck_enters_fetch
        `--first-run` 跳过部署前核验并进入取码步。现态绿（git 包装在 checkout 步钉停）。
  · DRY-A5  test_dry_a5_unresolvable_ref_fails_without_checkout
        `--ref` 不可解析：空跑非零退出、明确报错、HEAD 不变，且全程不调用 checkout。
        设计态红（旧实现把 --ref 直接交给 git checkout，失败前已调用 checkout）。
  · DRY-A6  test_dry_a6_base_option_uses_deployed_commit
        HEAD 指向较新提交 B、live 等于已部署提交 A 的版本：`verify-deploy.sh --base A`
        清单条目零漂移（退出码 0、drift_count 0、报告 repo_commit == A）。设计态红
        （旧实现不认识 --base，退出码 2「未知参数」）。
  · DRY-A7  test_dry_a7_default_base_reads_stamp
        缺省模式：戳指向 A、HEAD 指向 B、live 等于 A 的版本，不带参数运行 → 零漂移、
        退出码 0、报告 repo_commit == A、输出显示基准来自戳记录。设计态红（旧实现读
        HEAD/工作树 B → md5 漂移 → exit 1）。
  · DRY-A8  test_dry_a8_bad_base_fails_loud_no_fallback
        `--base` 给了但不可解析：退出码 2、明确报错（非「未知参数」）、不输出漂移清单。
        设计态红（旧实现把 --base 当未知参数，报错不指向基准解析）。
  · DRY-A9  test_dry_a9_stamp_unreadable_or_unknown_commit_exits_2
        戳文件存在但读不出提交 / 提交在克隆里不存在：不带参数运行 → 退出码 2、明确报错、
        不回落到 HEAD（无 drift_count 输出）。设计态红（旧实现完全忽略戳 → 以 HEAD 为
        基准照常跑，rc 0）。
  · DRY-A10 test_dry_a10_no_stamp_falls_back_to_head_with_notice
        戳文件不存在：不带参数运行 → 以 HEAD 为基准（报告 repo_commit == HEAD）、输出有
        明确提示、报告里记下基准来源。设计态红（旧实现无提示、报告无基准来源字段）。
  · DRY-A11 test_dry_a11_deploy_precheck_passes_no_alerts_and_base
        正式部署第 0 步接线（核验桩记录 argv）：调用 verify-deploy.sh 带 `--no-alerts`，
        且 `--base` 的值等于戳记录的提交。设计态红（旧实现只传 --no-alerts）。
  · DRY-A12 test_dry_a12_missing_stamp_errors_before_verify_and_fetch
        deploy.sh 遇戳文件缺失：非零退出、明确报错（含两种处置），既不调用核验也不取码。
        设计态红（旧实现照常调用核验并进入取码）。
  · DRY-A13 test_dry_a13_head_stamp_mismatch_hint_uses_stamp_base
        克隆 HEAD（B）与戳记录（A）不一致时跑正式部署：输出提示（含 HEAD 与戳）、不被
        拦截、核验以戳为基准（核验桩收到 --base A）并进入取码步。设计态红（旧实现无提示、
        只传 --no-alerts）。
  · DRY-A14 test_dry_a14_dry_run_then_deploy_no_false_drift
        空跑之后紧接不带参数的正式部署（真 verify）：部署前核验不报漂移、脚本进入取码步。
        设计态红（旧实现空跑把 HEAD 推到 B，正式部署被误拦 REFUSE）。端到端复现。

===========================================================================
依赖的被测脚本输出关键词（builder 对齐用；本件断言只认这些「方案必现」的信号，
措辞可自由调整，但下列信号须能命中——逐条对应测试）：
  · DRY-A1/A2/A5/A14：`== git fetch + checkout`（取码步头）、`REFUSE`（拦截）、
    `DRY-A5` 额外要求「空跑全程无 checkout 调用」（以 git 包装调用日志为准）。
  · DRY-A6/A7/A10：verify 输出的单行 JSON `{"drift_count": N}`（既有格式，沿用）；
    报告 JSON 的 `repo_commit` 字段；`DRY-A10` 的基准来源字段 = 顶层/嵌套的键含
    base/source/基准/ref、值为 HEAD / stamp / 戳 之类（见 `_find_base_source`）。
  · DRY-A7/A10：输出里出现戳/HEAD 的提示词——任一即可：`戳`、`.deployed-commit`、
    `deployed-commit`、`stamp`（A7）；`HEAD`（A10 必含）。
  · DRY-A8：退出码 2；stderr/stdout 含 `解析` / `resolve` / `invalid` / `不可用` 之一
    或原样回显错误的 ref 字符串；**不得**是「未知参数 --base」形态。
  · DRY-A9：退出码 2；含 `戳` / `.deployed-commit` / `stamp` 之一，且含
    `解析` / `读取` / `不存在` / `无法` / `invalid` / `unknown` / `resolve` 之一；
    不得出现 `drift_count`（= 未回落到 HEAD 跑漂移清单）。
  · DRY-A12：非零退出；含 `戳` / `.deployed-commit` / `stamp` 之一，且含
    `--first-run` 或 `首次` 或 `恢复` 之一（plan §3.2 要求说清两种处置）。
  · DRY-A13：输出含 `HEAD` 与 (`戳`/`.deployed-commit`/`stamp`/`deployed`)；核验桩收到
    `--base <戳提交>`；不得 `REFUSE`。

===========================================================================
夹具与硬约束（plan §5.1；本机 Windows + Git Bash 实测通过）：
  · 每个测试自建临时目录：裸仓库当远端 + `--depth 1` 克隆镜像 ECS 部署克隆；把**真实的**
    `server/deploy/deploy.sh` 与 `server/deploy/verify-deploy.sh` 从工作树逐字节写入夹具仓库
    并提交（不手抄、不改写脚本内容——夹具随 builder 改动自动换被测对象）。
  · 夹具 manifest 为本件生成的最小清单（两条 owner=deploy.sh / verify=md5 条目），dst 全部
    指向临时 live 目录；真实 manifest 的 /opt/kidpal 绝对路径不进夹具。
  · PATH 垫片：`python3`（exec `sys.executable`，先例 test_deploy_observability_units.py）、
    `docker`（compose ps 报五容器 running，令 verify 尾部 Honcho 段判绿）、`curl` /
    `install` / `systemctl` 恒空操作、`git` 包装（记录每次调用；`GITWRAP_BLOCK=1` 时让
    `checkout` 打印 `GITWRAP-CHECKOUT-BLOCKED` 并以 42 退出，否则透传真实 git）。
  · 不越界写：正式部署路径只用受控 git 包装在「取码步」钉停（不靠权限不足自然失败），
    脚本写死的 `/opt/kidpal/...`（备份 / 积分 / 戳）永远到不了；核验一律 `KIDPAL_ALERTS_DIR`
    指向临时目录、`KIDPAL_DEPLOYED_COMMIT` 指向临时戳、`KIDPAL_HONCHO_DIR` 指向临时目录。
  · `/opt/kidpal` 真实存在（= 本机疑似 ECS）时整模块 SkipTest，防在 ECS 上运行。
  · verify 尾部 ECS 依赖段的判读口径：Honcho 段以 docker/curl 垫片判绿、engine-patch 段因
    夹具内无 engine_patch_check.py 而自然跳过、backfill 段以临时 honcho/backfill 目录判绿——
    故 **verify 退出码 0 ⇔ 清单比对段零漂移**；报告类断言另读 `deploy-drift.json` 的
    `repo_commit` / 基准来源字段。
  · DRY-A6/A7 断言「清单条目零漂移」以 `drift_count == 0` 与无 `DRIFT [` 行为准（不只认
    退出码），避免尾部段噪声污染语义。

===========================================================================
变异验证备注（DRY-X1：把基准改回 HEAD 的变异必须转红）：
  · DRY-A6：HEAD=B、live=A、戳=A；变异用 HEAD(B) 读源 → md5 漂移 → 本件断言 rc 0 /
    drift_count 0 转红。
  · DRY-A7：同上，缺省模式读戳；变异读 HEAD(B) → 漂移 → rc 0 / repo_commit=A 转红。
  · DRY-A11：正式部署把 `--base` 换成 HEAD(B) → 核验桩收到的 base != A → 转红。
  · DRY-A13：HEAD=B、戳=A；变异传 `--base HEAD(B)` → 桩 base != A → 转红。
  · DRY-A14：夹具初始 HEAD 即停在较新提交 B（plan §2 第二种失效形态：人工 pull / 旧空跑
    已移动 HEAD）、戳=A、live=A；先空跑再无参正式部署。变异把核验基准改回 HEAD(B) →
    部署前核验报漂移 → REFUSE → 「不报漂移 / 进入取码」两断言同时转红。

===========================================================================
强度申报（契约条目 → 承载断言 → 性质档）：
  · DRY-A1 空跑只读（HEAD + 工作树不变）→ 行为级（真跑 bash + 真实 git 状态 diff）
  · DRY-A2 预览内容来自目标提交 → 行为级（真跑 bash，断言列出/不列出的条目名）
  · DRY-A3/A4 正式部署顺序不变 → 行为级（真跑 bash，真实退出码 / REFUSE / 取码步头）
  · DRY-A5 不可解析引用 fail-loud → 行为级 + 机制级（退出码 + 报错 + git 调用日志证无 checkout）
  · DRY-A6/A7/A10 基准语义 → 行为级（真跑 verify，零漂移 + 报告 repo_commit + 基准来源字段）
  · DRY-A8/A9/A12 报错路径 → 行为级（真实退出码 2 / 非零 + 报错关键词 + 无回落）
  · DRY-A11/A13 部署前核验接线 → 机制级（核验桩记录 argv，断言 --no-alerts 与 --base 值）
  · DRY-A14 端到端复现 → 行为级（真 verify，空跑后正式部署不被误拦）
缺口（承载断言强度低于 plan 期望处，逐条）：
  1. 报错文字措辞 plan 未逐字钉死；本件按上方「依赖关键词」清单钉「方案必现」信号，
     不钉具体句式。builder 若产出等价但完全不含这些关键词的措辞，属于与本件不对齐，
     回 planner 协调后按 tighten-only 纯 additive 补关键词。
  2. 基准来源字段名 plan 未钉；本件以「键名含 base/source/基准/ref 且值为 HEAD/stamp/戳」
     机制探测，不钉具体字段名。
  3. 夹具 manifest 是最小化的（两条 md5 条目、无 cron_jobs），不是生产 manifest 的全文；
     本件断言的是基准读取与空跑只读语义，不覆盖 cron/trigger / engine-patch / Honcho
     真实 live 判红——那些归既有冻结件与 live 轮。

fixture 自含性声明：仓根由 __file__ 显式推导；全部临时资产自建（裸仓库 / 克隆 / 垫片 /
manifest / live 桩文件），零网络、零真实 /opt/kidpal 写入、零真 docker/systemd/openclaw。
行为 seam 驱动方对账：deploy.sh ← 运维（live）/ 本件真跑；verify-deploy.sh ← deploy.sh
第 0/5 步与 systemd timer（live）/ 本件真跑；git 包装与各垫片 ← 本件夹具驱动；
`.deployed-commit` 戳 ← deploy.sh 落戳（live）/ 本件临时文件。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \
      acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py
  （standalone: python 本文件）

红基线（冻结时点 2026-12-12，builder 未动工；详见本包交付报告实测段）：
  设计态红 = DRY-A1 / A5 / A6 / A7 / A8 / A9 / A10 / A11 / A12 / A13 / A14；
  现态绿 = DRY-A2 / A3 / A4；零收集错误。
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

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"
DEPLOY_SH = DEPLOY / "deploy.sh"
VERIFY_SH = DEPLOY / "verify-deploy.sh"

CHANGE_ID = "261212-deploy-dry-run-readonly-stamp-baseline"

PY_EXE = str(sys.executable).replace("\\", "/")
REAL_GIT = shutil.which("git")
REAL_BASH = shutil.which("bash")

# 沙箱标记（git 包装在 checkout 步打印并退出）：本件只用于让正式部署路径在取码步钉停。
CHECKOUT_BLOCKED = "GITWRAP-CHECKOUT-BLOCKED"

DOCKER_SHIM_PY = '''import sys
a = sys.argv[1:]
if a[:1] == ["compose"] and "ps" in a:
    for i in range(5):
        print("svc%d running" % i)
    sys.exit(0)
sys.exit(0)
'''

GIT_WRAPPER = '''#!/bin/sh
echo "ARGV $*" >> "@LOG@"
if [ "$1" = "checkout" ]; then
  if [ "${GITWRAP_BLOCK:-0}" = "1" ]; then
    echo "GITWRAP-CHECKOUT-BLOCKED $*" >&2
    exit 42
  fi
fi
exec "@GIT@" "$@"
'''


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


def setUpModule():  # noqa: N802 (unittest 钩子)
    if os.path.isdir("/opt/kidpal") or Path("/opt/kidpal").exists():
        raise unittest.SkipTest(
            "/opt/kidpal 真实存在——本离线验收只在 host 跑，不在 ECS / 正式部署环境运行")


def _run(cmd, cwd=None, env=None, timeout=180):
    return subprocess.run(
        cmd, cwd=str(cwd) if cwd else None, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout)


def _git(*args, cwd=None):
    assert REAL_GIT, "git 不可用，夹具无法构建（infra）"
    return _run([REAL_GIT, *args], cwd=cwd)


class _Fixture:
    """一次性夹具：裸远端 + depth-1 部署克隆 + 真实脚本 + 垫片环境。"""

    def __init__(self):
        assert REAL_GIT, "git 不可用（infra）"
        assert REAL_BASH, "bash 不可用（infra）"
        self.tmp = Path(tempfile.mkdtemp(prefix="kpt-dry-"))
        self.bindir = self.tmp / "bin"
        self.bindir.mkdir()
        self.live = self.tmp / "live"
        self.live.mkdir()
        self.alerts = self.tmp / "alerts"
        self.alerts.mkdir()
        self.honcho = self.tmp / "honcho"
        (self.honcho / "backfill").mkdir(parents=True)
        self.git_log = self.tmp / "git.log"
        self._install_shims()
        self._build_repo()

    # -- shims ---------------------------------------------------------- #
    def _write(self, path: Path, text: str, mode: int = 0o755) -> None:
        path.write_text(text, encoding="utf-8", newline="\n")
        try:
            os.chmod(path, mode)
        except OSError:
            pass

    def _install_shims(self) -> None:
        b = self.bindir
        self._write(b / "python3", '#!/bin/sh\nexec "%s" "$@"\n' % PY_EXE)
        self._write(b / "curl", "#!/bin/sh\nexit 0\n")
        self._write(b / "install", "#!/bin/sh\nexit 0\n")
        self._write(b / "systemctl", "#!/bin/sh\nexit 0\n")
        self._write(b / "docker_shim.py", DOCKER_SHIM_PY, 0o644)
        self._write(
            b / "docker",
            '#!/bin/sh\nexec "%s" "%s" "$@"\n'
            % (PY_EXE, str(b / "docker_shim.py").replace("\\", "/")))
        self._write(
            b / "git",
            GIT_WRAPPER.replace("@LOG@", str(self.git_log).replace("\\", "/"))
            .replace("@GIT@", str(REAL_GIT).replace("\\", "/")))

    # -- repository ----------------------------------------------------- #
    def _build_repo(self) -> None:
        t = self.tmp
        seed = t / "seed"
        seed.mkdir()
        for args in (("init", "-b", "main"),
                     ("config", "user.email", "acceptance@example.invalid"),
                     ("config", "user.name", "acceptance")):
            r = _git(*args, cwd=seed)
            assert r.returncode == 0, r.stderr
        dep = seed / "server" / "deploy"
        dep.mkdir(parents=True)
        # 真实脚本逐字节进夹具（不手抄、不改写——builder 改动即被测）。
        (dep / "deploy.sh").write_bytes(DEPLOY_SH.read_bytes())
        (dep / "verify-deploy.sh").write_bytes(VERIFY_SH.read_bytes())
        (seed / "payload").mkdir()
        (seed / "payload" / "one.txt").write_text("vA\n", encoding="utf-8", newline="\n")
        (seed / "payload" / "two.txt").write_text("wA\n", encoding="utf-8", newline="\n")
        liveposix = str(self.live).replace("\\", "/")
        manifest = (
            "version: 1\n"
            "entries:\n"
            "  - {src: payload/one.txt, dst: %s/one.txt, owner: deploy.sh, "
            "verify: md5, restart: front}\n"
            "  - {src: payload/two.txt, dst: %s/two.txt, owner: deploy.sh, "
            "verify: md5, restart: none}\n" % (liveposix, liveposix))
        (dep / "manifest.yaml").write_text(manifest, encoding="utf-8", newline="\n")
        _git("add", "-A", cwd=seed)
        _git("commit", "-m", "A", cwd=seed)
        self.commit_a = _git("rev-parse", "HEAD", cwd=seed).stdout.strip()
        self.remote = t / "remote.git"
        _git("clone", "--bare", str(seed), str(self.remote))
        self.clone = t / "clone"
        _git("clone", "--depth", "1",
             "file:///" + str(self.remote).replace("\\", "/"), str(self.clone))
        # B = 远端较新提交（one.txt 变了、two.txt 未变）。
        (seed / "payload" / "one.txt").write_text("vB\n", encoding="utf-8", newline="\n")
        _git("commit", "-am", "B", cwd=seed)
        self.commit_b = _git("rev-parse", "HEAD", cwd=seed).stdout.strip()
        assert self.commit_a != self.commit_b
        _git("push", str(self.remote), "main", cwd=seed)
        # live 桩 = 已部署提交 A 的内容。
        (self.live / "one.txt").write_text("vA\n", encoding="utf-8", newline="\n")
        (self.live / "two.txt").write_text("wA\n", encoding="utf-8", newline="\n")
        self.stamp = t / "stamp"
        self.write_stamp()

    # -- helpers -------------------------------------------------------- #
    def write_stamp(self, content: str | None = None) -> None:
        if content is None:
            content = "commit=%s\ndeployed_at=2026-12-12T00:00:00+00:00\n" % self.commit_a
        self.stamp.write_text(content, encoding="utf-8", newline="\n")

    def env(self, block_checkout: bool = False) -> dict:
        env = dict(os.environ)
        env["PATH"] = str(self.bindir) + os.pathsep + env.get("PATH", "")
        env["KIDPAL_ALERTS_DIR"] = str(self.alerts)
        env["KIDPAL_DEPLOYED_COMMIT"] = str(self.stamp)
        env["KIDPAL_HONCHO_DIR"] = str(self.honcho)
        env["GITWRAP_BLOCK"] = "1" if block_checkout else "0"
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return env

    def bash(self, command: str, block_checkout: bool = False):
        script = "cd '%s' && %s" % (str(self.clone).replace("\\", "/"), command)
        return _run([REAL_BASH, "-c", script], env=self.env(block_checkout))

    def deploy(self, *args, block_checkout=False):
        extra = (" " + " ".join(args)) if args else ""
        return self.bash("bash server/deploy/deploy.sh" + extra, block_checkout=block_checkout)

    def verify(self, *args):
        extra = (" " + " ".join(args)) if args else ""
        return self.bash("bash server/deploy/verify-deploy.sh" + extra)

    def head(self) -> str:
        return _git("-C", str(self.clone), "rev-parse", "HEAD").stdout.strip()

    def status(self) -> str:
        return _git("-C", str(self.clone), "status", "--porcelain").stdout

    def checkout_remote_main(self) -> None:
        """夹具侧模拟「HEAD 已被推到较新提交」（plan §2 第二种失效形态）。"""
        _git("-C", str(self.clone), "fetch", "origin", "main")
        _git("-C", str(self.clone), "checkout", "origin/main")

    def clear_git_log(self) -> None:
        if self.git_log.exists():
            self.git_log.unlink()

    def git_calls(self) -> str:
        return self.git_log.read_text(encoding="utf-8", errors="replace") if self.git_log.exists() else ""

    def stub_verify(self) -> Path:
        """用记录 argv 并以 0 退出的核验桩替换克隆工作树里的 verify-deploy.sh（未提交改动）。"""
        log = self.tmp / "verify-argv.log"
        body = ('#!/bin/sh\n'
                'echo "ARGV: $*" >> "%s"\n'
                'echo "STUB-VERIFY-OK"\n'
                'exit 0\n') % str(log).replace("\\", "/")
        (self.clone / "server" / "deploy" / "verify-deploy.sh").write_text(
            body, encoding="utf-8", newline="\n")
        return log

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


def _find_base_source(report: dict):
    """在报告 JSON 里找「基准来源」字段：键名含 base/source/基准/ref，值为 HEAD/stamp/戳形。

    plan §3.2 要求「新增一个基准来源字段」但未钉字段名；本件按机制探测，不钉具体拼写。
    返回 (key, value) 或 None。
    """
    hits = []

    def walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(k, str) and re.search(r"(?i)(base|source|基准|ref)", k):
                    if isinstance(v, str):
                        hits.append((k, v))
                walk(v)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)

    walk(report)
    for k, v in hits:
        if re.search(r"(?i)head|stamp|deploy", v) or ("戳" in v):
            return k, v
    return None


class DeployDryRunStampBaselineAcceptance(unittest.TestCase):

    maxDiff = None

    def setUp(self):
        self.assertTrue(DEPLOY_SH.is_file(), f"被测脚本不在场：{DEPLOY_SH}")
        self.assertTrue(VERIFY_SH.is_file(), f"被测脚本不在场：{VERIFY_SH}")
        self.fx = _Fixture()

    def tearDown(self):
        _rmtree_retry(self.fx.tmp)

    # ================================================================== #
    # DRY-A1 · 空跑只读：HEAD 与工作树不变
    # coverage: DRY-A1 / sourceRefs: plan §3.1（空跑不 checkout）
    # ================================================================== #
    def test_dry_a1_dry_run_keeps_head_and_worktree(self):
        """coverage: DRY-A1 — 空跑前后 `git rev-parse HEAD` 相同、`git status --porcelain`
        输出相同。真跑 deploy.sh --dry-run（git 包装透传，让 checkout 若发生即自由移动 HEAD，
        从而旧实现的 checkout 行为可被如实观测）。设计态红（旧实现 fetch + checkout）。"""
        tag = "DRY-A1"
        head_before = self.fx.head()
        status_before = self.fx.status()
        self.assertEqual(head_before, self.fx.commit_a,
                         f"{tag} 夹具前置：克隆 HEAD 应为已部署提交 A，实得 {head_before}")

        p = self.fx.deploy("--dry-run")
        self.assertEqual(
            p.returncode, 0,
            f"{tag} RED: 空跑退出码 {p.returncode}（期望 0）。stdout={p.stdout!r} "
            f"stderr={p.stderr!r}")

        head_after = self.fx.head()
        status_after = self.fx.status()
        self.assertEqual(
            head_after, head_before,
            f"{tag} RED: 空跑改动了部署克隆 HEAD（{head_before} → {head_after}）——空跑必须只读，"
            "不得 checkout。")
        self.assertEqual(
            status_after, status_before,
            f"{tag} RED: 空跑改动了工作树（git status --porcelain 前后不同）：\n"
            f"before={status_before!r}\nafter={status_after!r}")

    # ================================================================== #
    # DRY-A2 · 预览内容来自目标提交
    # coverage: DRY-A2 / sourceRefs: plan §3.1（清单与条目内容从目标提交读取）
    # ================================================================== #
    def test_dry_a2_preview_reads_target_commit(self):
        """coverage: DRY-A2 — 目标提交 B 相对 live（= 已部署提交 A 的内容）有变化的条目
        one.txt 被列出、无变化的 two.txt 不列出。现态绿（旧实现 checkout 后按工作树比较，
        内容同样是 B；新实现按目标提交读内容）。"""
        tag = "DRY-A2"
        p = self.fx.deploy("--dry-run")
        self.assertEqual(
            p.returncode, 0,
            f"{tag} RED: 空跑退出码 {p.returncode}（期望 0）。stdout={p.stdout!r} "
            f"stderr={p.stderr!r}")
        out = _combined(p)
        self.assertIn(
            "payload/one.txt", out,
            f"{tag} RED: 目标提交里已变更的条目 payload/one.txt 未被列出——预览内容未来自"
            f"目标提交。输出：{out!r}")
        self.assertNotIn(
            "payload/two.txt", out,
            f"{tag} RED: 目标提交里未变更的条目 payload/two.txt 被列出——预览应只列变化条目。"
            f"输出：{out!r}")

    # ================================================================== #
    # DRY-A3 · 正式部署顺序：核验失败 → REFUSE，HEAD 不变，未取码
    # coverage: DRY-A3 / sourceRefs: plan §3.2（第 0 步在取码之前）
    # ================================================================== #
    def test_dry_a3_deploy_precheck_refusal_keeps_head(self):
        """coverage: DRY-A3 — live 与仓内源漂移时，不带参数正式部署：退出码 1、输出含
        REFUSE、HEAD 不变、未进入取码（无 `== git fetch + checkout` 头）。现态绿
        （真跑 verify-deploy.sh 作部署前核验）。"""
        tag = "DRY-A3"
        (self.fx.live / "one.txt").write_text("LIVE-DRIFT\n", encoding="utf-8", newline="\n")
        head_before = self.fx.head()
        p = self.fx.deploy()
        combined = _combined(p)
        self.assertEqual(
            p.returncode, 1,
            f"{tag} RED: 部署前核验失败时退出码 {p.returncode}（期望 1）。输出：{combined!r}")
        self.assertIn("REFUSE", combined,
                      f"{tag} RED: 核验失败未输出 REFUSE。输出：{combined!r}")
        self.assertEqual(
            self.fx.head(), head_before,
            f"{tag} RED: 部署前核验失败仍改动了 HEAD——应在取码前拒绝。")
        self.assertNotIn(
            "== git fetch + checkout", combined,
            f"{tag} RED: 核验失败后仍进入了取码步（出现 `== git fetch + checkout`）。"
            f"输出：{combined!r}")

    # ================================================================== #
    # DRY-A4 · --first-run 跳过部署前核验并进入取码
    # coverage: DRY-A4 / sourceRefs: plan §3.2（--first-run 语义不变）
    # ================================================================== #
    def test_dry_a4_first_run_skips_precheck_enters_fetch(self):
        """coverage: DRY-A4 — `--first-run` 跳过部署前核验并进入取码步（git 包装在 checkout
        步钉停以免越界写）。现态绿。"""
        tag = "DRY-A4"
        p = self.fx.deploy("--first-run", block_checkout=True)
        combined = _combined(p)
        self.assertNotIn(
            "== 部署前漂移核验 ==", p.stdout or "",
            f"{tag} RED: --first-run 仍跑了部署前核验。输出：{combined!r}")
        self.assertIn(
            "== git fetch + checkout", p.stdout or "",
            f"{tag} RED: --first-run 未进入取码步（无 `== git fetch + checkout` 头）。"
            f"stdout={p.stdout!r} stderr={p.stderr!r}")
        self.assertIn(
            CHECKOUT_BLOCKED, p.stderr or "",
            f"{tag} RED: 未观测到取码步的 checkout 调用（夹具钉停标记缺失）。"
            f"stderr={p.stderr!r}")
        self.assertNotIn("REFUSE", combined,
                         f"{tag} RED: --first-run 被拦截（不应 REFUSE）。输出：{combined!r}")

    # ================================================================== #
    # DRY-A5 · --ref 不可解析：非零退出、明确报错、HEAD 不变、无 checkout
    # coverage: DRY-A5 / sourceRefs: plan §3.1（引用不可解析时非零退出，HEAD 不变）
    # ================================================================== #
    def test_dry_a5_unresolvable_ref_fails_without_checkout(self):
        """coverage: DRY-A5 — `--ref does-not-exist-zzz` 空跑：非零退出、明确报错、HEAD 不变，
        且全程不调用 checkout（空跑只读的设计不变式）。设计态红（旧实现把 --ref 交给
        git checkout，失败前已实际调用 checkout）。"""
        tag = "DRY-A5"
        bad_ref = "does-not-exist-zzz"
        head_before = self.fx.head()
        self.fx.clear_git_log()
        p = self.fx.deploy("--dry-run", "--ref", bad_ref)
        combined = _combined(p)

        self.assertNotEqual(
            p.returncode, 0,
            f"{tag} RED: 不可解析的 --ref 空跑退出码 0（期望非零）。输出：{combined!r}")
        self.assertEqual(
            self.fx.head(), head_before,
            f"{tag} RED: 不可解析的 --ref 空跑改动了 HEAD。")
        self.assertFalse(
            re.search(r"(?m)^ARGV .*\bcheckout\b", self.fx.git_calls()),
            f"{tag} RED: 空跑过程中调用了 git checkout（空跑必须只读，不得 checkout）。"
            f"git 调用日志：{self.fx.git_calls()!r}")
        self.assertTrue(
            bad_ref in combined
            or any(tok in combined for tok in ("解析", "resolve", "invalid", "不可用", "无法")),
            f"{tag} RED: 不可解析的 --ref 未给出明确报错（未回显引用，也无解析/无效类措辞）。"
            f"输出：{combined!r}")

    # ================================================================== #
    # DRY-A6 · --base <已部署提交>：HEAD 在新提交上仍零漂移
    # coverage: DRY-A6 / sourceRefs: plan §3.2（--base 显式基准）
    # ================================================================== #
    def test_dry_a6_base_option_uses_deployed_commit(self):
        """coverage: DRY-A6 — HEAD 指向较新提交 B、live 等于已部署提交 A 的版本：
        `verify-deploy.sh --base A` 清单条目零漂移（rc 0、drift_count 0、报告 repo_commit
        == A）。设计态红（旧实现不认识 --base → 退出码 2）。事故复现。"""
        tag = "DRY-A6"
        self.fx.checkout_remote_main()
        self.assertEqual(self.fx.head(), self.fx.commit_b)
        p = self.fx.verify("--base", self.fx.commit_a)
        combined = _combined(p)
        self.assertEqual(
            p.returncode, 0,
            f"{tag} RED: `--base <已部署提交>` 退出码 {p.returncode}（期望 0）。"
            f"输出：{combined!r}")
        self.assertEqual(
            _drift_count(p.stdout), 0,
            f"{tag} RED: `--base <已部署提交>` drift_count != 0（期望 0）。输出：{combined!r}")
        self.assertNotIn(
            "DRIFT [", combined,
            f"{tag} RED: 以已部署提交为基准仍报漂移（应零漂移）。输出：{combined!r}")
        report = self.fx.report()
        self.assertIsNotNone(report, f"{tag} RED: 报告 deploy-drift.json 未落盘。")
        self.assertEqual(
            str(report.get("repo_commit")), self.fx.commit_a,
            f"{tag} RED: 报告 repo_commit != 已部署提交 A（实际读取的基准提交未记入报告）。"
            f"report={report!r}")

    # ================================================================== #
    # DRY-A7 · 缺省模式读戳（巡检 / 手工调用形态）
    # coverage: DRY-A7 / sourceRefs: plan §3.2（戳为缺省基准）
    # ================================================================== #
    def test_dry_a7_default_base_reads_stamp(self):
        """coverage: DRY-A7 — 戳指向 A、HEAD 指向 B、live 等于 A 的版本：不带参数运行
        verify-deploy.sh → 零漂移（rc 0、drift_count 0）、报告 repo_commit == A、输出显示
        基准来自戳记录。设计态红（旧实现读工作树 B → md5 漂移 → exit 1）。"""
        tag = "DRY-A7"
        self.fx.checkout_remote_main()
        self.assertEqual(self.fx.head(), self.fx.commit_b)
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(
            p.returncode, 0,
            f"{tag} RED: 缺省模式退出码 {p.returncode}（期望 0 —— 基准应取戳记录的 A，"
            f"而非 HEAD 的 B）。输出：{combined!r}")
        self.assertEqual(
            _drift_count(p.stdout), 0,
            f"{tag} RED: 缺省模式 drift_count != 0（期望 0）。输出：{combined!r}")
        self.assertNotIn(
            "DRIFT [", combined,
            f"{tag} RED: 缺省模式（戳 = 已部署提交）仍报漂移。输出：{combined!r}")
        report = self.fx.report()
        self.assertIsNotNone(report, f"{tag} RED: 报告 deploy-drift.json 未落盘。")
        self.assertEqual(
            str(report.get("repo_commit")), self.fx.commit_a,
            f"{tag} RED: 报告 repo_commit != 戳记录的提交 A —— 缺省模式未以戳为基准。"
            f"report={report!r}")
        self.assertTrue(
            any(tok in combined for tok in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"{tag} RED: 缺省模式输出未显示基准来自戳记录。输出：{combined!r}")

    # ================================================================== #
    # DRY-A8 · --base 不可解析：退出码 2、明确报错、不回落
    # coverage: DRY-A8 / sourceRefs: plan §3.2（显式 --base 不可解析即报错）
    # ================================================================== #
    def test_dry_a8_bad_base_fails_loud_no_fallback(self):
        """coverage: DRY-A8 — `--base no-such-base-ref-zzz`：退出码 2、明确报错（不是
        「未知参数」形态）、不输出漂移清单（drift_count 缺席）、不回落到 HEAD。设计态红
        （旧实现把 --base 当未知参数 → 报错不指向基准解析）。"""
        tag = "DRY-A8"
        bad = "no-such-base-ref-zzz"
        p = self.fx.verify("--base", bad)
        combined = _combined(p)
        self.assertEqual(
            p.returncode, 2,
            f"{tag} RED: 不可解析 --base 退出码 {p.returncode}（期望 2）。输出：{combined!r}")
        self.assertNotIn(
            "未知参数", combined,
            f"{tag} RED: --base 被当作未知参数处理（未进入基准解析）。输出：{combined!r}")
        self.assertTrue(
            bad in combined
            or any(tok in combined for tok in ("解析", "resolve", "invalid", "不可用", "无法", "基准")),
            f"{tag} RED: 不可解析 --base 的报错未指向基准解析（未回显引用也无解析类措辞）。"
            f"输出：{combined!r}")
        self.assertNotIn(
            "drift_count", p.stdout or "",
            f"{tag} RED: 不可解析 --base 仍输出了漂移清单（不应回落 / 不应继续核验）。"
            f"stdout={p.stdout!r}")

    # ================================================================== #
    # DRY-A9 · 戳坏 / 戳提交不存在：退出码 2、不回落
    # coverage: DRY-A9 / sourceRefs: plan §3.2（戳存在但读不出 / 不存在即报错）
    # ================================================================== #
    def test_dry_a9_stamp_unreadable_or_unknown_commit_exits_2(self):
        """coverage: DRY-A9 — 两种戳异常都不带参数跑 verify-deploy.sh：(a) 戳存在但读不出
        提交；(b) 戳里提交在克隆里不存在。均须退出码 2、明确报错（含戳与解析类措辞）、不输出
        drift_count（不回落到 HEAD）。设计态红（旧实现完全忽略戳 → 照常以 HEAD 为基准，rc 0）。"""
        tag = "DRY-A9"

        def _assert_bad(tag_suffix, content):
            self.fx.write_stamp(content)
            p = self.fx.verify()
            combined = _combined(p)
            self.assertEqual(
                p.returncode, 2,
                f"{tag}{tag_suffix} RED: 退出码 {p.returncode}（期望 2）。输出：{combined!r}")
            self.assertTrue(
                any(tok in combined for tok in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
                f"{tag}{tag_suffix} RED: 报错未指向戳文件。输出：{combined!r}")
            self.assertTrue(
                any(tok in combined for tok in
                    ("解析", "读取", "不存在", "无法", "invalid", "unknown", "resolve")),
                f"{tag}{tag_suffix} RED: 报错未说明提交不可解析 / 不存在。输出：{combined!r}")
            self.assertNotIn(
                "drift_count", p.stdout or "",
                f"{tag}{tag_suffix} RED: 戳异常时仍输出了漂移清单（回落到了 HEAD）。"
                f"stdout={p.stdout!r}")

        _assert_bad("(读不出)", "garbage-without-commit-line\n")
        _assert_bad("(提交不存在)", "commit=%s\n" % ("0" * 40))

    # ================================================================== #
    # DRY-A10 · 戳不存在：以 HEAD 为基准 + 明确提示 + 报告记基准来源
    # coverage: DRY-A10 / sourceRefs: plan §3.2（无戳回落 HEAD 须提示并记来源）
    # ================================================================== #
    def test_dry_a10_no_stamp_falls_back_to_head_with_notice(self):
        """coverage: DRY-A10 — 戳文件不存在：不带参数跑 verify → 以 HEAD 为基准（报告
        repo_commit == HEAD）、零漂移（rc 0）、输出有明确提示、报告里记下基准来源。
        设计态红（旧实现无提示、报告无基准来源字段）。"""
        tag = "DRY-A10"
        self.fx.stamp.unlink()
        head = self.fx.head()
        p = self.fx.verify()
        combined = _combined(p)
        self.assertEqual(
            p.returncode, 0,
            f"{tag} RED: 无戳回落 HEAD 退出码 {p.returncode}（期望 0 —— 无戳时以 HEAD 为基准）。"
            f"输出：{combined!r}")
        self.assertEqual(
            _drift_count(p.stdout), 0,
            f"{tag} RED: 无戳回落 HEAD drift_count != 0。输出：{combined!r}")
        report = self.fx.report()
        self.assertIsNotNone(report, f"{tag} RED: 报告 deploy-drift.json 未落盘。")
        self.assertEqual(
            str(report.get("repo_commit")), head,
            f"{tag} RED: 无戳时报告 repo_commit != HEAD —— 基准不是 HEAD。report={report!r}")
        self.assertIn(
            "HEAD", combined,
            f"{tag} RED: 无戳回落 HEAD 时输出无明确提示（未出现 HEAD）。输出：{combined!r}")
        self.assertIsNotNone(
            _find_base_source(report),
            f"{tag} RED: 报告未记下基准来源字段（键含 base/source/基准/ref、值为 HEAD/stamp/戳）。"
            f"report={report!r}")

    # ================================================================== #
    # DRY-A11 · 部署前核验接线：--no-alerts + --base == 戳提交
    # coverage: DRY-A11 / sourceRefs: plan §3.2（deploy.sh 第 0 步传参）
    # ================================================================== #
    def test_dry_a11_deploy_precheck_passes_no_alerts_and_base(self):
        """coverage: DRY-A11 — 正式部署第 0 步调用 verify-deploy.sh 时带 `--no-alerts`，
        且 `--base` 的值等于戳记录的提交。以记录 argv 的核验桩断言接线。设计态红（旧实现只传
        --no-alerts，无 --base）。"""
        tag = "DRY-A11"
        log = self.fx.stub_verify()
        self.fx.deploy(block_checkout=True)
        self.assertTrue(log.is_file(),
                        f"{tag} RED: 部署前核验桩未被调用（第 0 步没接上）。")
        argv = log.read_text(encoding="utf-8", errors="replace").strip()
        tokens = argv.replace("ARGV:", "", 1).split()
        self.assertIn("--no-alerts", tokens,
                      f"{tag} RED: 部署前核验调用未带 --no-alerts。argv={argv!r}")
        self.assertIn("--base", tokens,
                      f"{tag} RED: 部署前核验调用未带 --base —— 基准未接到戳记录。argv={argv!r}")
        base_val = tokens[tokens.index("--base") + 1] if "--base" in tokens else None
        self.assertEqual(
            base_val, self.fx.commit_a,
            f"{tag} RED: --base 的值 {base_val!r} != 戳记录的提交 {self.fx.commit_a!r}。"
            f"argv={argv!r}")

    # ================================================================== #
    # DRY-A12 · 戳缺失：报错、不核验、不取码
    # coverage: DRY-A12 / sourceRefs: plan §3.2（戳缺失直接报错，不取码）
    # ================================================================== #
    def test_dry_a12_missing_stamp_errors_before_verify_and_fetch(self):
        """coverage: DRY-A12 — deploy.sh 遇戳文件缺失：非零退出、明确报错（含戳与两种处置）、
        既不调用核验也不取码。以核验桩断言「未调用核验」。设计态红（旧实现照常调用核验并取码）。"""
        tag = "DRY-A12"
        log = self.fx.stub_verify()
        self.fx.stamp.unlink()
        self.fx.clear_git_log()
        p = self.fx.deploy(block_checkout=True)
        combined = _combined(p)
        self.assertNotEqual(
            p.returncode, 0,
            f"{tag} RED: 戳缺失时退出码 0（期望非零）。输出：{combined!r}")
        self.assertTrue(
            any(tok in combined for tok in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"{tag} RED: 戳缺失的报错未指向戳文件。输出：{combined!r}")
        self.assertTrue(
            any(tok in combined for tok in ("--first-run", "首次", "恢复")),
            f"{tag} RED: 戳缺失的报错未说明两种处置（首次铺放 --first-run / 否则恢复戳）。"
            f"输出：{combined!r}")
        self.assertFalse(
            log.exists(),
            f"{tag} RED: 戳缺失时仍调用了部署前核验（应报错退出、不调用）。"
            f"核验桩 argv：{log.read_text(encoding='utf-8', errors='replace') if log.exists() else ''!r}")
        self.assertFalse(
            re.search(r"(?m)^ARGV .*\bcheckout\b", self.fx.git_calls()),
            f"{tag} RED: 戳缺失时仍进入了取码步（调用了 git checkout）。"
            f"git 调用日志：{self.fx.git_calls()!r}")

    # ================================================================== #
    # DRY-A13 · HEAD 与戳不一致：提示、不拦截、以戳为基准、进入取码
    # coverage: DRY-A13 / sourceRefs: plan §3.2（HEAD/戳不一致只提示）
    # ================================================================== #
    def test_dry_a13_head_stamp_mismatch_hint_uses_stamp_base(self):
        """coverage: DRY-A13 — 克隆 HEAD（B）与戳记录（A）不一致时跑正式部署：输出提示
        （含 HEAD 与戳）、不被拦截、核验以戳为基准（核验桩收到 --base A）并进入取码步。
        设计态红（旧实现无提示、只传 --no-alerts）。"""
        tag = "DRY-A13"
        self.fx.checkout_remote_main()
        self.assertEqual(self.fx.head(), self.fx.commit_b)
        log = self.fx.stub_verify()
        p = self.fx.deploy(block_checkout=True)
        combined = _combined(p)

        self.assertIn(
            "HEAD", combined,
            f"{tag} RED: HEAD 与戳不一致时未给出提示（输出无 HEAD）。输出：{combined!r}")
        self.assertTrue(
            any(tok in combined for tok in ("戳", ".deployed-commit", "deployed-commit", "stamp")),
            f"{tag} RED: HEAD 与戳不一致的提示未指向戳记录。输出：{combined!r}")
        self.assertNotIn(
            "REFUSE", combined,
            f"{tag} RED: HEAD 与戳不一致被拦截（应只提示、继续核验）。输出：{combined!r}")
        self.assertTrue(log.is_file(), f"{tag} RED: 部署前核验桩未被调用。")
        argv = log.read_text(encoding="utf-8", errors="replace").strip()
        tokens = argv.replace("ARGV:", "", 1).split()
        self.assertIn("--base", tokens,
                      f"{tag} RED: 核验调用未带 --base。argv={argv!r}")
        base_val = tokens[tokens.index("--base") + 1] if "--base" in tokens else None
        self.assertEqual(
            base_val, self.fx.commit_a,
            f"{tag} RED: HEAD 与戳不一致时 --base 取 {base_val!r}（期望戳记录的 A "
            f"{self.fx.commit_a!r}）。argv={argv!r}")
        self.assertIn(
            "== git fetch + checkout", p.stdout or "",
            f"{tag} RED: 未进入取码步（无 `== git fetch + checkout` 头）。输出：{combined!r}")

    # ================================================================== #
    # DRY-A14 · 端到端：空跑之后正式部署不报假漂移
    # coverage: DRY-A14 / sourceRefs: plan §2 / §3（事故复现端到端）
    # ================================================================== #
    def test_dry_a14_dry_run_then_deploy_no_false_drift(self):
        """coverage: DRY-A14 — 空跑之后紧接不带参数的正式部署（真 verify）：部署前核验不报
        漂移、脚本进入取码步。夹具初始 HEAD 停在较新提交 B（plan §2 第二种失效形态：人工
        pull / 旧空跑已移动 HEAD）、戳 = A、live = A 的版本——保证「基准改回 HEAD」的变异也会
        转红。设计态红（旧实现空跑把 HEAD 推到 B，正式部署被误拦 REFUSE）。"""
        tag = "DRY-A14"
        self.fx.checkout_remote_main()
        self.assertEqual(self.fx.head(), self.fx.commit_b)

        dry = self.fx.deploy("--dry-run")
        self.assertEqual(
            dry.returncode, 0,
            f"{tag} RED: 空跑退出码 {dry.returncode}。stdout={dry.stdout!r} "
            f"stderr={dry.stderr!r}")

        dep = self.fx.deploy(block_checkout=True)
        combined = _combined(dep)
        self.assertNotIn(
            "REFUSE", combined,
            f"{tag} RED: 空跑之后的正式部署被部署前核验误拦（REFUSE）——核验基准应是戳记录"
            f"的已部署提交，不是 HEAD。输出：{combined!r}")
        self.assertNotIn(
            "DRIFT [md5]", (dep.stdout or ""),
            f"{tag} RED: 空跑之后的正式部署仍报 md5 假漂移。输出：{combined!r}")
        self.assertIn(
            "== 部署前漂移核验 ==", dep.stdout or "",
            f"{tag} RED: 正式部署跳过了部署前核验（应执行并零漂移）。输出：{combined!r}")
        self.assertIn(
            "== git fetch + checkout", dep.stdout or "",
            f"{tag} RED: 正式部署未进入取码步（应零漂移后继续）。输出：{combined!r}")
        self.assertIn(
            CHECKOUT_BLOCKED, dep.stderr or "",
            f"{tag} RED: 未观测到取码步的 checkout 调用（夹具钉停标记缺失）。"
            f"stderr={dep.stderr!r}")


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)