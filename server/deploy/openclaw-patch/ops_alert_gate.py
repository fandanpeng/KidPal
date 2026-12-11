#!/usr/bin/env python3
"""KidPal 261211-deploy-observability-batch + 261212-ops-alert-coverage —
运维告警闸（四来源：漂移 / edge 探针 / 引擎补丁漂移 / 备份探针 → QQ）。

纯只读消费四份状态件，输出是否触发的判决；带去重与确认状态件——同一条告警在确认前
不重复推送。stdout **恒为严格单行 JSON** `{fire: bool, message?, state?}`。

输入（env，均带 ECS 默认值；接受同一语义的别名）：
  KIDPAL_ALERTS_DIR / KIDPAL_DEPLOY_DRIFT_JSON | KIDPAL_DEPLOY_DRIFT_FILE
  KIDPAL_TTS_PROBE_JSON | KIDPAL_TTS_PROBE_FILE              （edge 主路径探针槽）
  KIDPAL_ENGINE_PATCH_JSON | KIDPAL_ENGINE_PATCH_FILE        （引擎补丁漂移；缺省 engine-patch.json）
  KIDPAL_TTS_ALIBL_JSON | KIDPAL_TTS_ALIBL_FILE              （备份 TTS 探针；缺省 tts-probe-alibl.json）
  KIDPAL_OPS_ALERT_STATE        确认状态件路径（本闸原子写；缺省 alerts/ops-alert-state.json）
  KIDPAL_OPS_ALERT_STATE_JSON   可选：上一轮判决回灌的 state 快照（JSON 串，优先于状态件）
  KIDPAL_OPS_ALERT_TZ_SEC       保留（未用；占位防 env 漂移）

去重语义（对应 DOB-A9 / OAC-A3）：
  · 每个活动告警算一个内容指纹（漂移/引擎漂移 = 逐 finding 的内容哈希；探针 = state+reason 哈希）；
  · 状态件 `notified` 记录「已推送且尚未恢复」的指纹集合；
  · 任一活动告警指纹不在 `notified` 里 → fire:true，并把当前活动指纹写回 `notified`；
  · 全部活动告警都在 `notified` 里（确认前）→ fire:false（不重复推送）；
  · 无活动告警 → fire:false，`notified` 清空（恢复后再次出现会重新推送）。

四来源各管各的、互不压制（指纹前缀：`drift:` / `tts:` / `engine:` / `tts-alibl:`）；
任一状态件缺失 / 非 JSON / 形态异常都按「该来源无告警」处理，不崩溃、不误报。

消费方 = `ops-alert.trigger.js` 薄壳（OpenClaw cron `trigger.script`），每小时无模型跑一次：
fire:false 不起 agent 回合；fire:true 由 main agent 经 QQ 告知家长。

python 3.6-safe（ECS 有 3.6 解释器先例；本脚本用 venv 3.11 跑，但保持 3.6-safe 写法）。
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timezone

DEFAULT_ALERTS_DIR = "/opt/kidpal/alerts"


def _now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _env_path(names, default):
    for name in names:
        val = os.environ.get(name)
        if val and str(val).strip():
            return str(val).strip()
    return default


def _load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _sha1(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _fingerprint(obj):
    return _sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False))


def _drift_alerts(doc):
    """deploy-drift.json → [alert]。drift_count>0 才有告警，逐 finding 一枚指纹。"""
    if not isinstance(doc, dict):
        return []
    count = doc.get("drift_count")
    findings = doc.get("findings")
    if (isinstance(count, int) and count <= 0) and not findings:
        return []
    alerts = []
    if isinstance(findings, list) and findings:
        for f in findings:
            if not isinstance(f, dict):
                continue
            alerts.append({
                "source": "drift",
                "fingerprint": "drift:" + _fingerprint(f),
                "message": "部署漂移：%s %s —— %s" % (
                    f.get("kind", ""), f.get("id", ""), f.get("detail", "")),
            })
    # drift_count>0 但无 findings（形态异常）：以整件指纹兜底，宁可报一次也不静默。
    if not alerts and isinstance(count, int) and count > 0:
        alerts.append({
            "source": "drift",
            "fingerprint": "drift:" + _fingerprint({"count": count}),
            "message": "部署漂移：drift_count=%d（无 findings 明细）" % count,
        })
    return alerts


def _tts_alerts(doc):
    """tts-probe.json → [alert]。state==red 才告警。"""
    if not isinstance(doc, dict):
        return []
    if doc.get("state") != "red":
        return []
    reason = doc.get("reason") or "TTS 探针判红"
    fp_src = {"state": "red", "reason": reason,
              "consecutive_unknown": doc.get("consecutive_unknown")}
    return [{
        "source": "tts",
        "fingerprint": "tts:" + _fingerprint(fp_src),
        "message": "TTS 合成探针判红（target=%s）：%s" % (doc.get("target", "?"), reason),
    }]


def _engine_patch_alerts(doc):
    """engine-patch.json → [alert]。仅 status=="drift" 告警，逐 finding 一枚指纹。

    与 deploy-drift 同法：drift_count 取当前状态件的值（缺省退 findings 条数）；
    status=="drift" 但 findings 为空（形态异常）时以整件指纹兜底报一次，宁可报一次也不静默。
    status 为 ok / pending 不告警。
    """
    if not isinstance(doc, dict):
        return []
    if doc.get("status") != "drift":
        return []
    count = doc.get("drift_count")
    findings = doc.get("findings")
    if not isinstance(count, int):
        count = len(findings) if isinstance(findings, list) else 0
    alerts = []
    if isinstance(findings, list) and findings:
        for f in findings:
            if not isinstance(f, dict):
                continue
            alerts.append({
                "source": "engine",
                "fingerprint": "engine:" + _fingerprint(f),
                "message": "引擎补丁挂载漂移（drift_count=%d）：%s %s —— %s" % (
                    count, f.get("kind", ""), f.get("id", ""), f.get("detail", "")),
            })
    # status==drift 但无 findings（形态异常）：整件指纹兜底，宁可报一次也不静默。
    if not alerts:
        alerts.append({
            "source": "engine",
            "fingerprint": "engine:" + _fingerprint({"count": count}),
            "message": "引擎补丁挂载漂移（drift_count=%d）：无 findings 明细" % count,
        })
    return alerts


def _tts_alibl_alerts(doc):
    """tts-probe-alibl.json → [alert]。仅 state==red 告警（备份红 = 警告级）。

    unknown / green 不告警（连续 unknown 升级后 state 即为 red，自然被覆盖）。
    """
    if not isinstance(doc, dict):
        return []
    if doc.get("state") != "red":
        return []
    reason = doc.get("reason") or "TTS 备份探针判红"
    fp_src = {"state": "red", "reason": reason,
              "consecutive_unknown": doc.get("consecutive_unknown")}
    return [{
        "source": "tts-alibl",
        "fingerprint": "tts-alibl:" + _fingerprint(fp_src),
        "message": "TTS 备份探针判红（警告 warning，target=alibl）：%s" % reason,
    }]


def _read_state(path):
    raw = os.environ.get("KIDPAL_OPS_ALERT_STATE_JSON")
    if raw is not None and str(raw).strip():
        try:
            doc = json.loads(raw)
            if isinstance(doc, dict):
                return doc
        except ValueError:
            pass  # 损坏快照只是个反刷屏提示，退回状态件
    doc = _load_json(path)
    return doc if isinstance(doc, dict) else {}


def _atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def compute(drift_doc, tts_doc, prev_state, now_iso, engine_doc=None, alibl_doc=None):
    """纯函数判决（单测可直接调）。返回 {fire, message?, state?}。

    四来源合并后走同一去重；engine_doc / alibl_doc 缺省 None = 该来源无告警（fail-safe）。
    """
    alerts = (_drift_alerts(drift_doc) + _tts_alerts(tts_doc)
              + _engine_patch_alerts(engine_doc) + _tts_alibl_alerts(alibl_doc))

    if not alerts:
        return {"fire": False, "state": {"notified": {}, "checked_at": now_iso}}

    notified = prev_state.get("notified") if isinstance(prev_state, dict) else None
    if not isinstance(notified, dict):
        notified = {}

    active_fps = {}
    for a in alerts:
        active_fps[a["fingerprint"]] = now_iso
    # 只保留「仍在活动」的已通知指纹（恢复的告警从集合里清掉，再次出现会重新推送）。
    kept = {fp: notified.get(fp) or now_iso for fp in active_fps if fp in notified}

    unsuppressed = [a for a in alerts if a["fingerprint"] not in notified]
    if not unsuppressed:
        return {"fire": False, "state": {"notified": kept, "checked_at": now_iso}}

    message = "；".join(a["message"] for a in unsuppressed)
    return {
        "fire": True,
        "message": message,
        "state": {"notified": active_fps, "checked_at": now_iso},
    }


def _force_utf8_stdio():
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if reconf is not None:
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:  # noqa: BLE001
                pass


def main(argv=None):
    _force_utf8_stdio()
    try:
        alerts_dir = os.environ.get("KIDPAL_ALERTS_DIR", DEFAULT_ALERTS_DIR)
        drift_path = _env_path(
            ("KIDPAL_DEPLOY_DRIFT_JSON", "KIDPAL_DEPLOY_DRIFT_FILE"),
            os.path.join(alerts_dir, "deploy-drift.json"))
        tts_path = _env_path(
            ("KIDPAL_TTS_PROBE_JSON", "KIDPAL_TTS_PROBE_FILE"),
            os.path.join(alerts_dir, "tts-probe.json"))
        engine_path = _env_path(
            ("KIDPAL_ENGINE_PATCH_JSON", "KIDPAL_ENGINE_PATCH_FILE"),
            os.path.join(alerts_dir, "engine-patch.json"))
        alibl_path = _env_path(
            ("KIDPAL_TTS_ALIBL_JSON", "KIDPAL_TTS_ALIBL_FILE"),
            os.path.join(alerts_dir, "tts-probe-alibl.json"))
        state_path = _env_path(
            ("KIDPAL_OPS_ALERT_STATE",),
            os.path.join(alerts_dir, "ops-alert-state.json"))

        drift_doc = _load_json(drift_path)
        tts_doc = _load_json(tts_path)
        engine_doc = _load_json(engine_path)
        alibl_doc = _load_json(alibl_path)
        prev_state = _read_state(state_path)

        now_iso = _now_iso()
        result = compute(drift_doc, tts_doc, prev_state, now_iso,
                         engine_doc=engine_doc, alibl_doc=alibl_doc)

        # 原子写确认状态件（纯只读消费 + 状态写，不碰其它文件）。
        try:
            parent = os.path.dirname(state_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            _atomic_write(state_path, json.dumps(result.get("state", {}),
                                                 ensure_ascii=False, indent=2))
        except OSError:
            pass  # 状态写失败不影响本轮判决正确性

        sys.stdout.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        sys.stdout.write("\n")
        return 0
    except Exception as exc:  # noqa: BLE001 — fail-loud：异常 → exit≠0、无判决 JSON
        sys.stderr.write("ops_alert_gate: internal error: %r\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())