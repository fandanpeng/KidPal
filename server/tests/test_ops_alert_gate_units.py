"""KidPal 261212-ops-alert-coverage — 判定器（ops_alert_gate.py）单测。

冻结验收是规格；本文件覆盖 `compute` 纯函数两个新来源（engine-patch / tts-alibl）的判定、
指纹前缀、message 文案，以及四来源混合后的去重与 notified 清空，外加 fail-safe（None /
非 dict / findings 形态异常）。既有 deploy-drift 与 edge 两源的完整语义由 DOB-A9 承载，
本文件只做轻量对照，不重写。

纯 stdlib、零网络、零外部资产：
  cd server && python -m pytest -q --import-mode=importlib tests/test_ops_alert_gate_units.py
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1]
GATE = SERVER / "deploy" / "openclaw-patch" / "ops_alert_gate.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None, f"{path} not loadable"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = _load("kidpal_ops_alert_gate_ut", GATE)

NOW = "2026-12-12T00:00:00+00:00"


# ---- 状态件构造 helper ----------------------------------------------------- #
def _drift_clean():
    return {"checked_at": NOW, "drift_count": 0, "findings": []}


def _tts_clean(state="green", reason="", cu=0):
    return {"target": "edge", "state": state, "reason": reason, "consecutive_unknown": cu}


def _engine(status="ok", findings=None, drift_count=0):
    return {"checked_at": NOW, "status": status, "drift_count": drift_count,
            "findings": findings if findings is not None else []}


def _alibl(state="green", reason="", cu=0):
    return {"target": "alibl", "state": state, "severity": "none", "reason": reason,
            "consecutive_unknown": cu}


def _compute(drift=None, tts=None, engine=None, alibl=None, state=None):
    return gate.compute(
        drift if drift is not None else _drift_clean(),
        tts if tts is not None else _tts_clean(),
        state, NOW,
        engine_doc=engine, alibl_doc=alibl,
    )


_ENGINE_DRIFT = _engine("drift", findings=[
    {"kind": "mount", "id": "engine-patch/connection.py", "detail": "bind-mount 缺失"},
    {"kind": "digest", "id": "engine-patch/openai.py", "detail": "字节不一致"},
], drift_count=2)


class EnginePatchUnits(unittest.TestCase):

    def test_engine_drift_fires_per_finding(self):
        obj = _compute(engine=_ENGINE_DRIFT)
        self.assertIs(obj["fire"], True)
        self.assertIn("drift_count=2", obj["message"])
        self.assertIn("engine-patch/connection.py", obj["message"])
        self.assertIn("engine-patch/openai.py", obj["message"])
        notified = obj["state"]["notified"]
        engine_fps = [k for k in notified if k.startswith("engine:")]
        self.assertEqual(len(engine_fps), 2,
                         f"逐 finding 一枚 engine: 指纹；实得 {sorted(notified)!r}")

    def test_engine_finding_messages_joined(self):
        obj = _compute(engine=_ENGINE_DRIFT)
        self.assertIn("mount engine-patch/connection.py —— bind-mount 缺失", obj["message"])
        self.assertIn("digest engine-patch/openai.py —— 字节不一致", obj["message"])

    def test_engine_pending_no_fire(self):
        self.assertIs(_compute(engine=_engine("pending")).get("fire"), False)

    def test_engine_ok_no_fire(self):
        self.assertIs(_compute(engine=_engine("ok")).get("fire"), False)

    def test_engine_drift_empty_findings_falls_back_once(self):
        obj = _compute(engine=_engine("drift", findings=[], drift_count=3))
        self.assertIs(obj["fire"], True)
        self.assertIn("drift_count=3", obj["message"])
        engine_fps = [k for k in obj["state"]["notified"] if k.startswith("engine:")]
        self.assertEqual(len(engine_fps), 1,
                         "drift 但无 findings 应以整件指纹兜底报一次")

    def test_engine_drift_count_falls_back_to_len(self):
        # drift_count 缺失时 message 用 findings 条数兜底（3）
        doc = _engine("drift", findings=[{"kind": "k", "id": "i", "detail": "d"}] * 3,
                      drift_count=None)
        obj = _compute(engine=doc)
        self.assertIs(obj["fire"], True)
        self.assertIn("drift_count=3", obj["message"])


class TtsAliblUnits(unittest.TestCase):

    def test_alibl_red_fires(self):
        reason = "alibl 备份合成超时"
        obj = _compute(alibl=_alibl("red", reason=reason))
        self.assertIs(obj["fire"], True)
        self.assertIn("alibl", obj["message"])
        self.assertIn("warning", obj["message"])
        self.assertIn(reason, obj["message"])
        self.assertTrue(any(k.startswith("tts-alibl:") for k in obj["state"]["notified"]))

    def test_alibl_unknown_no_fire(self):
        self.assertIs(_compute(alibl=_alibl("unknown", reason="超时")).get("fire"), False)

    def test_alibl_green_no_fire(self):
        self.assertIs(_compute(alibl=_alibl("green")).get("fire"), False)

    def test_alibl_reason_change_new_fingerprint(self):
        fp1 = list(_compute(alibl=_alibl("red", reason="reason A"))["state"]["notified"])[0]
        fp2 = list(_compute(alibl=_alibl("red", reason="reason B"))["state"]["notified"])[0]
        self.assertTrue(fp1.startswith("tts-alibl:"))
        self.assertNotEqual(fp1, fp2, "reason 改变应产生新指纹")


class DedupAndRecoveryUnits(unittest.TestCase):

    def _four_source_active(self, alibl_reason):
        return _compute(
            drift={"drift_count": 1, "findings": [
                {"kind": "md5", "id": "/opt/kidpal/front/front_app.py", "detail": "md5 漂移"}]},
            tts=_tts_clean("red", reason="edge 合成超时"),
            engine=_ENGINE_DRIFT,
            alibl=_alibl("red", reason=alibl_reason),
        )

    def test_four_sources_first_seen_fires_all_prefixes(self):
        obj = self._four_source_active("alibl 超时 A")
        self.assertIs(obj["fire"], True)
        notified = obj["state"]["notified"]
        for prefix in ("drift:", "tts:", "engine:", "tts-alibl:"):
            self.assertTrue(any(k.startswith(prefix) for k in notified),
                            f"缺 {prefix} 指纹：{sorted(notified)!r}")

    def test_same_input_with_prev_state_suppressed(self):
        run1 = self._four_source_active("alibl 超时 A")
        run2_dedup = _compute(
            drift={"drift_count": 1, "findings": [
                {"kind": "md5", "id": "/opt/kidpal/front/front_app.py", "detail": "md5 漂移"}]},
            tts=_tts_clean("red", reason="edge 合成超时"),
            engine=_ENGINE_DRIFT,
            alibl=_alibl("red", reason="alibl 超时 A"),
            state=run1["state"],
        )
        self.assertIs(run2_dedup["fire"], False,
                      f"同一告警确认前不应重复推送：{run2_dedup!r}")

    def test_reason_change_reports_only_new(self):
        run1 = self._four_source_active("alibl 超时 A")
        run3 = _compute(
            drift={"drift_count": 1, "findings": [
                {"kind": "md5", "id": "/opt/kidpal/front/front_app.py", "detail": "md5 漂移"}]},
            tts=_tts_clean("red", reason="edge 合成超时"),
            engine=_ENGINE_DRIFT,
            alibl=_alibl("red", reason="alibl 超时 B"),
            state=run1["state"],
        )
        self.assertIs(run3["fire"], True)
        self.assertIn("alibl 超时 B", run3["message"])
        # 其余三源指纹未变 → 已被抑制，不应重现
        self.assertNotIn("engine-patch/connection.py", run3["message"])
        self.assertNotIn("front_app.py", run3["message"])
        self.assertNotIn("edge 合成超时", run3["message"])

    def test_all_green_clears_notified(self):
        run1 = self._four_source_active("alibl 超时 A")
        run4 = _compute(state=run1["state"])  # 四源全干净（default helpers）
        self.assertIs(run4["fire"], False)
        self.assertEqual(run4["state"]["notified"], {},
                         "无活动告警时 notified 应清空（恢复后再现重推）")


class FailSafeUnits(unittest.TestCase):

    def test_none_docs_no_fire(self):
        obj = gate.compute(None, None, None, NOW, engine_doc=None, alibl_doc=None)
        self.assertIs(obj["fire"], False)
        self.assertEqual(obj["state"]["notified"], {})

    def test_non_dict_docs_no_crash(self):
        obj = gate.compute([], "garbage", None, NOW,
                           engine_doc="not-json", alibl_doc=42)
        self.assertIs(obj["fire"], False)

    def test_engine_drift_independent_of_missing_drift_doc(self):
        # drift_doc 缺失（None）不得压掉 engine-patch drift 的独立告警
        obj = gate.compute(None, _tts_clean(), None, NOW,
                           engine_doc=_ENGINE_DRIFT, alibl_doc=_alibl("green"))
        self.assertIs(obj["fire"], True)
        self.assertTrue(any(k.startswith("engine:") for k in obj["state"]["notified"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)