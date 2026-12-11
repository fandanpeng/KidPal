"""Frozen acceptance tests — TaskPackage 261212-ops-alert-coverage
（rigor=lite / riskTier=low / sourceType=human-ad-hoc；plan =
delivery/taskpackages/261212-ops-alert-coverage/plan.md §4）

subsystem = `server/deploy/openclaw-patch/ops_alert_gate.py`——告警闸消费面扩展：在既有
`deploy-drift.json`（漂移）与 `tts-probe.json`（edge 主路径探针）两源之外，接入
`engine-patch.json`（引擎补丁真实漂移，status=drift）与 `tts-probe-alibl.json`（备份 TTS
探针，state=red）两源，沿用既有指纹去重/确认状态件语义，合并后走同一去重。闸本身仍只读
状态件、只写确认状态件、向 stdout 打一行 JSON，不发送任何消息（QQ 由 OpenClaw trigger 扇出）。

冻结信息
  changeId : 261212-ops-alert-coverage
  冻结日期 : 2026-12-12（acceptance-author）
  覆盖 AC  : OAC-A1 .. OAC-A5（plan §4 验收表；live 段 OAC-L1/L2/L3 归主线程运维轮，
             不在本件、不 auto-run）
  写域     : 本件 = 本包唯一冻结验收写点；builder/fixer 只读，禁改断言语义
             （tighten-only 见 docs/DEV-GOVERNANCE.md「验收测试纪律」§6）。

===========================================================================
强度申报（契约条目 → 承载断言 → 性质档）：
  · OAC-A1  engine-patch.json status=drift 接入：逐 finding 一枚 `engine:` 指纹，
            message = 「引擎补丁挂载漂移（drift_count=N）：<kind> <id> —— <detail>」
            → test_oac_a1_engine_patch_drift_fires → 行为级（临时 alerts 目录 + 真跑子进程，
              读真实退出码 / stdout 单行 JSON / 写回的状态件）
  · OAC-A2  tts-probe-alibl.json state=red 接入：message 含 alibl / warning / reason 原文
            → test_oac_a2_alibl_red_fires → 行为级
  · OAC-A3  两新来源的去重与恢复：run1 fire / run2 回灌去重 fire:false / run3 reason 改变
            产生新指纹只报这一条 / run4 转绿 fire:false 且 notified 清空
            → test_oac_a3_dedup_and_recovery_for_new_sources → 行为级（状态往返）
  · OAC-A4  既有 deploy-drift 与 edge 行为不回归：四源混合下旧两源的指纹前缀（drift: / tts:）
            与文案形态（「部署漂移：」/「TTS 合成探针判红（target=edge）」）不变
            → test_oac_a4_existing_sources_unchanged → 行为级（轻量）；**DOB-A9 为 must-stay-green
              回归护栏**（同仓 test_deploy_observability_batch.acceptance.py，本件不重写其断言）
  · OAC-A5  fail-safe：两新状态件缺失 / 非 JSON 垃圾 / status=pending|ok 均不崩溃不误报；
            deploy-drift.json 缺失而 engine-patch drift → 仍独立 fire:true
            → test_oac_a5_fail_safe → 行为级

缺口（承载断言强度低于 plan 期望处，逐条；不猜、不静默）：
  1. OAC-A1 逐 finding 指纹的「内容哈希」具体算法 plan 未钉（沿用漂移同法），本件只钉
     「每 finding 一枚、前缀 engine:」这一可观测形态，不锁哈希值；若 gate 以整件指纹而非
     逐 finding 指纹，engine: 计数 ≠ 2，按红处理。
  2. OAC-A2 / OAC-A3 的 alibl 指纹前缀 plan §2.2 记为 `tts-alibl:`；本件在 A2/A3 不锁该字面前缀
     （只锁 fire / message 语义与去重行为），避免对实现细节过度收紧；前缀只在 A1 的 engine 面
     按 plan 明示钉为字面 `engine:`。
  3. OAC-A4 是既有语义的轻量回归代理，不是全量重钉：漂移与 edge 的完整去重语义由 DOB-A9
     承载（must-stay-green），本件仅确认四源混合下旧两源的指纹前缀与两种文案形态字面未被改。
     若 builder 顺带改了 edge/漂移文案，DOB-A9 + 本件双红。
  4. OAC-A5 的「非 JSON 垃圾按缺失处理」以「exit 0 且 fire:false」为可观测判据；闸把垃圾当
     缺失还是显式报错但静默吞下，在本件观测面上等价（plan §4 只要求 fail-safe 不误报不崩溃）。
  5. 全部断言为 host 离线行为级：临时目录构造状态件 + sys.executable 子进程真跑
     ops_alert_gate.py，读真实退出码与 stdout 单行 JSON；状态件路径与确认状态件全部经 env
     指向临时目录，绝不写真实 /opt/kidpal/alerts。真实 ECS 上 timer 触发、OpenClaw 拉起
     main agent 发 QQ 的接线归 live 段 OAC-L1/L2/L3，不在本件。

fixture 自含性声明：仓根由 __file__ 显式推导（parents[2]），不依赖调用点 cwd；每个用例自建
tempfile.TemporaryDirectory 并内嵌生成四份状态件；状态件路径用本包新增 env 口
（KIDPAL_ENGINE_PATCH_JSON|FILE / KIDPAL_TTS_ALIBL_JSON|FILE）与既有 env 口显式指向临时目录；
确认状态件 KIDPAL_OPS_ALERT_STATE 隔离到同一临时目录；回灌用 KIDPAL_OPS_ALERT_STATE_JSON。
零网络、零 OpenClaw、零 QQ、零第三方服务、零凭据。行为 seam 驱动方对账：ops_alert_gate.py
← ops-alert.trigger.js（live）；本件以 env 直接驱动闸，不触 trigger 薄壳（薄壳语义归 261031
CRG 面与 DOB-A10）。

Run protocol（文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" \
      acceptance/test_ops_alert_coverage.acceptance.py
  （standalone: python 本文件）

红基线（冻结时点 2026-12-12，builder 未动工；实测）：
  · 本件单跑（cd server && python -m pytest -q --import-mode=importlib -m "not live"
    acceptance/test_ops_alert_coverage.acceptance.py）：**4 failed / 1 passed**（无 live 项）。
      - 4 failed = OAC-A1 / A2 / A3 / A5 设计态红：现闸不读 engine-patch.json 与
        tts-probe-alibl.json（A1/A2 判 fire:false；A3 run1 判 fire:false；A5 子场景 (4)
        deploy-drift 缺失而 engine drift 仍判 fire:false）。逐条均为断言失败，无 collection
        error、无环境/测试自身错误。
      - 1 passed = OAC-A4 现态绿（既有 deploy-drift / edge 语义未变，plan §2.3 零改动）。
  · 全量 server/acceptance 离线（仓根起 python -m pytest -q --import-mode=importlib
    -m "not live" server/acceptance）：**4 failed / 570 passed / 9 deselected /
    45 subtests passed / 1 warning** —— 对照上游基线 @ 288f1111（569 passed / 9 deselected /
    45 subtests passed）：570 = 569 + 本件 OAC-A4 一绿，4 红**全部**落在本件，零新增回退。
    DOB-A9（must-stay-green 回归护栏）实测绿。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
DEPLOY = SERVER / "deploy"
OPS_GATE = DEPLOY / "openclaw-patch" / "ops_alert_gate.py"

CHANGE_ID = "261212-ops-alert-coverage"

# 四源状态件的缺省文件名（与 plan §2.1 缺省 <alerts>/<name> 对齐）
DRIFT = "deploy-drift.json"
TTS_EDGE = "tts-probe.json"
ENGINE = "engine-patch.json"
TTS_ALIBL = "tts-probe-alibl.json"


def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


class OpsAlertCoverageAcceptance(unittest.TestCase):

    maxDiff = None

    # ------------------------------------------------------------------ #
    # fixtures / helpers
    # ------------------------------------------------------------------ #
    def _write_clean(self, alerts: Path) -> None:
        """把四个来源都写成「干净」态：漂移 0、edge 探针绿、engine ok、alibl 绿。"""
        _write_json(alerts / DRIFT,
                    {"checked_at": "2026-12-12T00:00:00+00:00",
                     "drift_count": 0, "findings": []})
        _write_json(alerts / TTS_EDGE,
                    {"target": "edge", "state": "green", "reason": "",
                     "consecutive_unknown": 0})
        _write_json(alerts / ENGINE,
                    {"checked_at": "2026-12-12T00:00:00+00:00",
                     "status": "ok", "drift_count": 0, "findings": []})
        _write_json(alerts / TTS_ALIBL,
                    {"target": "alibl", "state": "green", "severity": "none",
                     "reason": "", "consecutive_unknown": 0})

    def _run_gate(self, alerts: Path, state=None):
        """真跑 ops_alert_gate.py 子进程；全部输入/状态路径经 env 指向临时目录。"""
        env = dict(os.environ)
        # 清掉可能的全局泄漏，避免上一轮 STATE_JSON 影响本轮确认判定
        env.pop("KIDPAL_OPS_ALERT_STATE_JSON", None)
        env.update({
            "KIDPAL_ALERTS_DIR": str(alerts),
            "KIDPAL_DEPLOY_DRIFT_JSON": str(alerts / DRIFT),
            "KIDPAL_DEPLOY_DRIFT_FILE": str(alerts / DRIFT),
            "KIDPAL_TTS_PROBE_JSON": str(alerts / TTS_EDGE),
            "KIDPAL_TTS_PROBE_FILE": str(alerts / TTS_EDGE),
            # 本包新增的两条读入口（JSON 别名优先，FILE 别名同义）
            "KIDPAL_ENGINE_PATCH_JSON": str(alerts / ENGINE),
            "KIDPAL_ENGINE_PATCH_FILE": str(alerts / ENGINE),
            "KIDPAL_TTS_ALIBL_JSON": str(alerts / TTS_ALIBL),
            "KIDPAL_TTS_ALIBL_FILE": str(alerts / TTS_ALIBL),
            # 确认状态件隔离到同一临时目录，绝不碰真实 /opt/kidpal/alerts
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

    def _gate_json(self, p, tag: str) -> dict:
        """断言闸未崩溃、stdout 严格单行 JSON（契约 §2.3），返回解析后的判决对象。"""
        self.assertNotIn(
            "internal error", (p.stderr or ""),
            f"{tag} RED: 闸内部异常崩溃：stderr={p.stderr!r}")
        lines = [ln for ln in (p.stdout or "").splitlines() if ln.strip()]
        self.assertEqual(
            len(lines), 1,
            f"{tag} RED: stdout 必须严格单行 JSON（plan §2.3）；实得 {len(lines)} 行：{p.stdout!r}")
        try:
            return json.loads(lines[0])
        except ValueError as e:  # noqa: BLE001
            self.fail(f"{tag} RED: stdout 非合法 JSON：{e!r} 原文={lines[0]!r}")

    def _notified(self, obj: dict, tag: str) -> dict:
        state = obj.get("state")
        self.assertIsInstance(state, dict, f"{tag} RED: 判决缺 state 对象：{obj!r}")
        notified = state.get("notified")
        self.assertIsInstance(notified, dict,
                              f"{tag} RED: state.notified 缺或非 dict：{obj!r}")
        return notified

    @staticmethod
    def _engine_drift_doc():
        return {
            "checked_at": "2026-12-12T00:00:00+00:00",
            "status": "drift",
            "drift_count": 2,
            "findings": [
                {"kind": "mount", "id": "engine-patch/connection.py",
                 "detail": "期望 bind-mount 不在位：宿主 /opt/kidpal/deploy-clone/... → 容器 ..."},
                {"kind": "digest", "id": "engine-patch/openai.py",
                 "detail": "容器内字节与宿主源不一致（旧 inode？）"},
            ],
        }

    @staticmethod
    def _alibl_red_doc(reason: str):
        return {
            "checked_at": "2026-12-12T00:00:00+00:00",
            "target": "alibl",
            "state": "red",
            "severity": "warning",
            "reason": reason,
            "latency_ms": 0,
            "audio_bytes": 0,
            "consecutive_unknown": 0,
        }

    # ================================================================== #
    # OAC-A1 · engine-patch.json status=drift 接入（设计态红）
    # coverage: OAC-A1 / plan §2.2 / §4
    # ================================================================== #
    def test_oac_a1_engine_patch_drift_fires(self):
        """coverage: OAC-A1 — engine-patch.json status=drift / drift_count=2 / 两 findings，
        其余三源干净 → exit 0、fire:true；message 含 drift_count=2 与两条 finding 的 id；
        state.notified 含两枚 engine: 前缀指纹。设计态红（现闸不读 engine-patch.json）。"""
        tag = "OAC-A1"
        self.assertTrue(OPS_GATE.is_file(), f"{tag} RED: {OPS_GATE} 不在位。")
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            self._write_clean(alerts)
            _write_json(alerts / ENGINE, self._engine_drift_doc())

            p = self._run_gate(alerts)
            self.assertEqual(
                p.returncode, 0,
                f"{tag} RED: 应 exit 0（非崩溃）；rc={p.returncode} stdout={p.stdout!r} "
                f"stderr={p.stderr!r}")
            o = self._gate_json(p, tag)
            self.assertIs(
                o.get("fire"), True,
                f"{tag} RED: engine-patch.status=drift 应 fire:true —— 现闸未读该校验源：{o!r}")
            msg = o.get("message") or ""
            self.assertIn("drift_count=2", msg,
                          f"{tag} RED: message 未含 drift_count=2（drift_count 取自当前状态件）：{msg!r}")
            self.assertIn("engine-patch/connection.py", msg,
                          f"{tag} RED: message 未含 finding#1 的 id：{msg!r}")
            self.assertIn("engine-patch/openai.py", msg,
                          f"{tag} RED: message 未含 finding#2 的 id：{msg!r}")

            notified = self._notified(o, tag)
            engine_fps = [k for k in notified if k.startswith("engine:")]
            self.assertEqual(
                len(engine_fps), 2,
                f"{tag} RED: state.notified 应有且仅有两枚 engine: 前缀指纹（逐 finding 一枚）；"
                f"实得 {sorted(notified)!r}")
            self.assertEqual(
                len(notified), 2,
                f"{tag} RED: 其余三源干净时 notified 只应含两条 engine 指纹，不应有幽灵告警；"
                f"实得 {sorted(notified)!r}")

    # ================================================================== #
    # OAC-A2 · tts-probe-alibl.json state=red 接入（设计态红）
    # coverage: OAC-A2 / plan §2.2 / §4
    # ================================================================== #
    def test_oac_a2_alibl_red_fires(self):
        """coverage: OAC-A2 — tts-probe-alibl.json state=red / severity=warning，其余三源干净
        → fire:true；message 含 alibl、warning 与 reason 原文。设计态红。"""
        tag = "OAC-A2"
        reason = "alibl 备份合成超时（无音频返回）"
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            self._write_clean(alerts)
            _write_json(alerts / TTS_ALIBL, self._alibl_red_doc(reason))

            p = self._run_gate(alerts)
            self.assertEqual(
                p.returncode, 0,
                f"{tag} RED: 应 exit 0（非崩溃）；rc={p.returncode} stdout={p.stdout!r} "
                f"stderr={p.stderr!r}")
            o = self._gate_json(p, tag)
            self.assertIs(
                o.get("fire"), True,
                f"{tag} RED: alibl.state=red 应 fire:true —— 现闸未读 tts-probe-alibl.json：{o!r}")
            msg = o.get("message") or ""
            self.assertIn("alibl", msg,
                          f"{tag} RED: message 未标识 target=alibl：{msg!r}")
            self.assertIn("warning", msg,
                          f"{tag} RED: message 未体现 severity=warning（备份红=警告级）：{msg!r}")
            self.assertIn(reason, msg,
                          f"{tag} RED: message 未含 reason 原文：{msg!r}")

    # ================================================================== #
    # OAC-A3 · 两新来源的去重与恢复（设计态红）
    # coverage: OAC-A3 / plan §2.2 / §4
    # ================================================================== #
    def test_oac_a3_dedup_and_recovery_for_new_sources(self):
        """coverage: OAC-A3 — run1（engine drift + alibl red）fire:true；run2 同输入回灌
        run1 的 state → fire:false；run3 仅 alibl 的 reason 改变（新指纹）→ fire:true 且
        message 只含这一条；run4 两新来源转绿 → fire:false 且 state.notified 为空。设计态红。"""
        tag = "OAC-A3"
        r1 = "alibl 备份合成超时（无音频返回）"
        r2 = "alibl 备份连接被拒（TLS 失败）"
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            self._write_clean(alerts)
            _write_json(alerts / ENGINE, self._engine_drift_doc())
            _write_json(alerts / TTS_ALIBL, self._alibl_red_doc(r1))

            # run1：两条新来源都首见 → fire:true
            p1 = self._run_gate(alerts)
            self.assertEqual(p1.returncode, 0,
                             f"{tag} RED run1: rc={p1.returncode} stderr={p1.stderr!r}")
            o1 = self._gate_json(p1, tag + " run1")
            self.assertIs(o1.get("fire"), True,
                          f"{tag} RED run1: 两新来源首见应 fire:true：{o1!r}")
            state1 = o1.get("state")

            # run2：同输入 + 回灌 run1 state → 已通知，不重复推送
            p2 = self._run_gate(alerts, state=state1)
            self.assertEqual(p2.returncode, 0,
                             f"{tag} RED run2: rc={p2.returncode} stderr={p2.stderr!r}")
            o2 = self._gate_json(p2, tag + " run2")
            self.assertIs(o2.get("fire"), False,
                          f"{tag} RED run2: 同一新来源告警确认前被重复推送 —— 去重失效：{o2!r}")

            # run3：仅 alibl 的 reason 改变（engine 指纹不变 → 仍被抑制；alibl 新指纹 → 只报这一条）
            _write_json(alerts / TTS_ALIBL, self._alibl_red_doc(r2))
            p3 = self._run_gate(alerts, state=state1)
            self.assertEqual(p3.returncode, 0,
                             f"{tag} RED run3: rc={p3.returncode} stderr={p3.stderr!r}")
            o3 = self._gate_json(p3, tag + " run3")
            self.assertIs(o3.get("fire"), True,
                          f"{tag} RED run3: alibl reason 改变产生新指纹应 fire:true：{o3!r}")
            msg3 = o3.get("message") or ""
            self.assertIn(r2, msg3,
                          f"{tag} RED run3: message 应含新 alibl reason：{msg3!r}")
            self.assertNotIn(
                "engine-patch/connection.py", msg3,
                f"{tag} RED run3: engine 未变（已通知）不应重现，message 只应含 alibl 这一条：{msg3!r}")
            self.assertNotIn(
                "engine-patch/openai.py", msg3,
                f"{tag} RED run3: engine 未变（已通知）不应重现，message 只应含 alibl 这一条：{msg3!r}")

            # run4：两新来源转绿（旧两源亦干净）→ fire:false，notified 清空（恢复后再次出现会重推）
            self._write_clean(alerts)
            p4 = self._run_gate(alerts, state=o3.get("state"))
            self.assertEqual(p4.returncode, 0,
                             f"{tag} RED run4: rc={p4.returncode} stderr={p4.stderr!r}")
            o4 = self._gate_json(p4, tag + " run4")
            self.assertIs(o4.get("fire"), False,
                          f"{tag} RED run4: 两新来源转绿应 fire:false：{o4!r}")
            notified4 = self._notified(o4, tag + " run4")
            self.assertEqual(
                notified4, {},
                f"{tag} RED run4: 无活动告警时 notified 应清空（恢复后再次出现要重推）：{notified4!r}")

    # ================================================================== #
    # OAC-A4 · 既有 deploy-drift 与 edge 行为不回归（现态绿）
    # coverage: OAC-A4 / plan §2.3 / §4；护栏 = DOB-A9（本件不重写）
    # ================================================================== #
    def test_oac_a4_existing_sources_unchanged(self):
        """coverage: OAC-A4 — 四源混合、旧两源活动时，旧两源的指纹前缀（drift: / tts:）与
        两种文案形态（「部署漂移：」/「TTS 合成探针判红（target=edge）」）字面未被改变。
        现态绿。完整去重语义由 DOB-A9（must-stay-green）承载，本件只做轻量回归代理。"""
        tag = "OAC-A4"
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            self._write_clean(alerts)
            _write_json(alerts / DRIFT, {
                "checked_at": "2026-12-12T00:00:00+00:00",
                "drift_count": 1,
                "findings": [{"kind": "md5", "id": "/opt/kidpal/front/front_app.py",
                              "detail": "front_app.py md5 漂移"}],
            })
            _write_json(alerts / TTS_EDGE, {
                "target": "edge", "state": "red", "reason": "edge 合成超时",
                "consecutive_unknown": 0,
            })
            # engine-patch ok + alibl 绿（clean）→ 四源混合，仅旧两源活动

            p = self._run_gate(alerts)
            self.assertEqual(p.returncode, 0,
                             f"{tag} RED: rc={p.returncode} stderr={p.stderr!r}")
            o = self._gate_json(p, tag)
            self.assertIs(o.get("fire"), True,
                          f"{tag} RED: 旧两源活动应 fire:true：{o!r}")
            msg = o.get("message") or ""
            self.assertIn("部署漂移：", msg,
                          f"{tag} RED: 漂移告警文案形态被改（应前缀「部署漂移：」，plan §2.3 零改动）：{msg!r}")
            self.assertIn("TTS 合成探针判红（target=edge）", msg,
                          f"{tag} RED: edge 探针告警文案形态被改（plan §2.3 零改动）：{msg!r}")

            notified = self._notified(o, tag)
            self.assertTrue(
                any(k.startswith("drift:") for k in notified),
                f"{tag} RED: 漂移指纹前缀被改（应 drift:）：{sorted(notified)!r}")
            self.assertTrue(
                any(k.startswith("tts:") for k in notified),
                f"{tag} RED: edge 探针指纹前缀被改（应 tts:）：{sorted(notified)!r}")
            self.assertEqual(
                len(notified), 2,
                f"{tag} RED: 四源混合、新两源干净时 notified 只应含旧两源各一枚指纹；"
                f"实得 {sorted(notified)!r}")

    # ================================================================== #
    # OAC-A5 · fail-safe（设计态红，含四子场景）
    # coverage: OAC-A5 / plan §2.2 / §4
    # ================================================================== #
    def test_oac_a5_fail_safe(self):
        """coverage: OAC-A5 — fail-safe：
          (1) 两新状态件缺失 → exit 0、不崩溃、fire:false（其余干净）；
          (2) 新状态件内容为非 JSON 垃圾 → 按缺失处理、exit 0、fire:false；
          (3) engine-patch.json status=pending / ok → 不产生告警；
          (4) deploy-drift.json 缺失而 engine-patch 为 drift → 仍该来源独立 fire:true。
        设计态红（现闸不读 engine-patch.json，(4) 判据必红）。"""
        tag = "OAC-A5"

        # (1) 两新状态件缺失：只写旧两源干净
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            _write_json(alerts / DRIFT, {"drift_count": 0, "findings": []})
            _write_json(alerts / TTS_EDGE, {"target": "edge", "state": "green",
                                            "reason": "", "consecutive_unknown": 0})
            p = self._run_gate(alerts)
            self.assertEqual(
                p.returncode, 0,
                f"{tag}[缺失] RED: 新状态件缺失应 exit 0 不崩溃；rc={p.returncode} "
                f"stderr={p.stderr!r}")
            o = self._gate_json(p, tag + "[缺失]")
            self.assertIs(
                o.get("fire"), False,
                f"{tag}[缺失] RED: 新状态件缺失、其余干净应 fire:false（不误报）：{o!r}")

        # (2) 非 JSON 垃圾 → 按缺失处理
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            self._write_clean(alerts)
            (alerts / ENGINE).write_text("{ 这不是 JSON 对象 ", encoding="utf-8")
            (alerts / TTS_ALIBL).write_text("definitely-not-json at all", encoding="utf-8")
            p = self._run_gate(alerts)
            self.assertEqual(
                p.returncode, 0,
                f"{tag}[垃圾] RED: 非 JSON 新状态件应按缺失处理、exit 0；rc={p.returncode} "
                f"stderr={p.stderr!r}")
            o = self._gate_json(p, tag + "[垃圾]")
            self.assertIs(
                o.get("fire"), False,
                f"{tag}[垃圾] RED: 非 JSON 应静默按缺失、不误报不崩溃：{o!r}")

        # (3) status=pending / ok → 不告警
        for status in ("pending", "ok"):
            with tempfile.TemporaryDirectory() as d:
                alerts = Path(d)
                self._write_clean(alerts)
                _write_json(alerts / ENGINE,
                            {"checked_at": "2026-12-12T00:00:00+00:00",
                             "status": status, "drift_count": 0, "findings": []})
                p = self._run_gate(alerts)
                self.assertEqual(
                    p.returncode, 0,
                    f"{tag}[{status}] RED: rc={p.returncode} stderr={p.stderr!r}")
                o = self._gate_json(p, tag + "[" + status + "]")
                self.assertIs(
                    o.get("fire"), False,
                    f"{tag}[{status}] RED: engine-patch status={status} 不应产生告警：{o!r}")

        # (4) deploy-drift.json 缺失而 engine-patch drift → 来源相互独立，仍 fire:true
        with tempfile.TemporaryDirectory() as d:
            alerts = Path(d)
            # 注意：不写 deploy-drift.json（模拟该状态件缺失）
            _write_json(alerts / TTS_EDGE, {"target": "edge", "state": "green",
                                            "reason": "", "consecutive_unknown": 0})
            _write_json(alerts / ENGINE, {
                "checked_at": "2026-12-12T00:00:00+00:00",
                "status": "drift", "drift_count": 1,
                "findings": [{"kind": "mount", "id": "engine-patch/connection.py",
                              "detail": "bind-mount 缺失"}],
            })
            _write_json(alerts / TTS_ALIBL, {"target": "alibl", "state": "green",
                                             "severity": "none", "reason": "",
                                             "consecutive_unknown": 0})
            p = self._run_gate(alerts)
            self.assertEqual(
                p.returncode, 0,
                f"{tag}[独立] RED: rc={p.returncode} stderr={p.stderr!r}")
            o = self._gate_json(p, tag + "[独立]")
            self.assertIs(
                o.get("fire"), True,
                f"{tag}[独立] RED: deploy-drift.json 缺失不得压掉 engine-patch drift 的独立告警：{o!r}")
            notified = self._notified(o, tag + "[独立]")
            self.assertTrue(
                any(k.startswith("engine:") for k in notified),
                f"{tag}[独立] RED: 应有 engine: 前缀指纹落盘：{sorted(notified)!r}")


if __name__ == "__main__":  # standalone: python 本文件
    unittest.main(verbosity=2)