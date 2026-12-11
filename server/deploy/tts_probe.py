#!/usr/bin/env python3
"""KidPal 261211-deploy-observability-batch — 容器内 edge-tts 合成探针。

在**引擎容器内**跑合成（docker exec + 内嵌小程序）：只有容器内才解析到被 bind-mount
遮蔽的 edge-tts，并走与引擎相同的网络路径；宿主 venv 会测到宿主自己的 edge-tts（假绿）。

判据（三态，不采纳「非 403 即绿」）：
  收到音频字节 > 0                 → green
  握手被拒且状态码 403              → red
  握手成功但零音频                 → red
  引擎容器未运行                    → red
  超时 / 其它 4xx/5xx / DNS 或网络失败 / 输出无法解析 → unknown
  宿主 docker 不可用 / 脚本异常     → 退出 2

持续不可判升级：连续 3 次 unknown 升级为 red（计数从上一份状态件读取），避免单次网络
抖动误报，也避免永远判不了而假绿。

退出码：0 = green 或未升级 unknown；1 = red；2 = 自身错误。

**独立状态件**：`<alerts>/tts-probe.json`（按 target 分槽：非默认 target 落
`tts-probe-<target>.json`）。探针只写自己的状态件、**不进 verify-deploy.sh**——
部署漂移核验（live 与仓库是否一致）与探针（外部依赖现在是否可用）语义不同，外部网络
抖动不得误拦部署。

用法：python3 tts_probe.py [--no-alerts] [--alerts-dir DIR] [--target NAME]
env 覆盖：KIDPAL_ALERTS_DIR / KIDPAL_ENGINE_CONTAINER / KIDPAL_TTS_PROBE_TIMEOUT /
          KIDPAL_TTS_PROBE_TEXT / KIDPAL_TTS_PROBE_VOICE

python 3.6-safe 写法（ECS 有 3.6 解释器先例；本脚本用 venv 3.11 跑）。
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

DEFAULT_CONTAINER = "xiaozhi-esp32-server"
DEFAULT_ALERTS_DIR = "/opt/kidpal/alerts"
DEFAULT_TIMEOUT = 20
DEFAULT_TARGET = "edge"
DEFAULT_TEXT = "小伴语音探针"
DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"
STATE_BASENAME = "tts-probe.json"
ESCALATE_AFTER = 3

# 容器内合成小程序：恒打印**单行 JSON**，让宿主解析；不在宿主侧 import edge_tts。
_SNIPPET = r'''
import asyncio, json, sys
TEXT = __TEXT__
VOICE = __VOICE__
def _emit(obj):
    try:
        sys.stdout.write(json.dumps(obj))
        sys.stdout.write("\n")
    except Exception:
        pass
    try:
        sys.stdout.flush()
    except Exception:
        pass
try:
    import edge_tts
except Exception as exc:
    _emit({"result": "error", "detail": "import edge_tts failed: %r" % (exc,)})
    sys.exit(0)
async def _run():
    got = 0
    try:
        comm = edge_tts.Communicate(TEXT, VOICE)
        async for chunk in comm.stream():
            if isinstance(chunk, dict) and chunk.get("type") == "audio":
                data = chunk.get("data")
                if data:
                    got += len(data)
        if got > 0:
            return {"result": "ok", "audio_bytes": got}
        return {"result": "zero_audio", "audio_bytes": 0}
    except Exception as exc:
        msg = str(exc)
        code = getattr(exc, "status_code", None) or getattr(exc, "status", None)
        low = msg.lower()
        if code == 403 or "403" in msg or "forbidden" in low:
            return {"result": "handshake_403", "detail": msg[:300]}
        return {"result": "error", "detail": msg[:300]}
try:
    loop = asyncio.new_event_loop()
    try:
        res = loop.run_until_complete(_run())
    finally:
        loop.close()
    _emit(res)
except Exception as exc:
    _emit({"result": "error", "detail": repr(exc)[:300]})
'''


# --------------------------------------------------------------------------- #
def _docker(args, timeout):
    return subprocess.run(
        ["docker"] + args, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def _env_int(name, default):
    raw = os.environ.get(name)
    if raw is None or not str(raw).strip():
        return default
    return int(str(raw).strip())


def _state_path(alerts_dir, target):
    if target and target != DEFAULT_TARGET:
        return os.path.join(alerts_dir, "tts-probe-%s.json" % target)
    return os.path.join(alerts_dir, STATE_BASENAME)


def _load_prev(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


def _atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _container_running(container, timeout):
    proc = _docker(["inspect", "--format", "{{.State.Running}}", container], timeout=timeout)
    if proc.returncode != 0:
        return None
    return (proc.stdout or "").strip().lower() == "true"


def _read_edge_version(container, timeout):
    try:
        proc = _docker(["exec", container, "python3", "-c",
                        "import edge_tts; print(edge_tts.__version__)"], timeout=timeout)
        if proc.returncode == 0:
            return (proc.stdout or "").strip() or None
    except Exception:  # noqa: BLE001 — 版本只作观测，失败不阻断
        pass
    return None


def _synthesize(container, text, voice, timeout):
    """→ (result_kind, detail, audio_bytes, latency_ms)。kind ∈ green/red/unknown。"""
    snippet = _SNIPPET.replace("__TEXT__", json.dumps(text, ensure_ascii=False)) \
                      .replace("__VOICE__", json.dumps(voice, ensure_ascii=False))
    started = time.time()
    try:
        proc = _docker(["exec", container, "python3", "-c", snippet], timeout=timeout)
    except subprocess.TimeoutExpired:
        return "unknown", "timeout after %ss" % timeout, 0, int((time.time() - started) * 1000)
    latency_ms = int((time.time() - started) * 1000)
    if proc.returncode != 0:
        return ("unknown",
                "docker exec rc=%d: %s" % (proc.returncode, (proc.stderr or "").strip()[:200]),
                0, latency_ms)
    line = ""
    for ln in (proc.stdout or "").splitlines():
        if ln.strip():
            line = ln.strip()
    if not line:
        return "unknown", "容器无输出", 0, latency_ms
    try:
        res = json.loads(line)
    except ValueError:
        return "unknown", "输出无法解析：%r" % line[:200], 0, latency_ms
    if not isinstance(res, dict):
        return "unknown", "输出结构未知", 0, latency_ms
    kind = res.get("result")
    audio = res.get("audio_bytes", 0)
    if not isinstance(audio, int):
        audio = 0
    if kind == "ok" and audio > 0:
        return "green", "", audio, latency_ms
    if kind == "zero_audio":
        return "red", "握手成功但零音频", audio, latency_ms
    if kind == "handshake_403":
        return "red", "握手被拒 403：%s" % (res.get("detail") or ""), audio, latency_ms
    return "unknown", (res.get("detail") or "未知结果 %r" % (kind,)), audio, latency_ms


# --------------------------------------------------------------------------- #
def _parse_args(argv):
    alerts_dir = os.environ.get("KIDPAL_ALERTS_DIR", DEFAULT_ALERTS_DIR)
    no_alerts = False
    target = DEFAULT_TARGET
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--no-alerts":
            no_alerts = True
            i += 1
        elif a == "--alerts-dir" and i + 1 < len(argv):
            alerts_dir = argv[i + 1]
            i += 2
        elif a == "--target" and i + 1 < len(argv):
            target = argv[i + 1]
            i += 2
        else:
            raise SystemExit("未知参数：%s" % a)
    return alerts_dir, no_alerts, target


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
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        alerts_dir, no_alerts, target = _parse_args(argv)
        container = os.environ.get("KIDPAL_ENGINE_CONTAINER", DEFAULT_CONTAINER)
        timeout = _env_int("KIDPAL_TTS_PROBE_TIMEOUT", DEFAULT_TIMEOUT)
        text = os.environ.get("KIDPAL_TTS_PROBE_TEXT", DEFAULT_TEXT)
        voice = os.environ.get("KIDPAL_TTS_PROBE_VOICE", DEFAULT_VOICE)

        running = _container_running(container, timeout=min(timeout, 30))
        edge_ver = None
        audio_bytes = 0
        latency_ms = 0
        if running is None:
            kind, reason = "red", "引擎容器 %s 不可 inspect（docker/容器缺失）" % container
        elif not running:
            kind, reason = "red", "引擎容器 %s 未运行" % container
        else:
            edge_ver = _read_edge_version(container, timeout=min(timeout, 30))
            kind, reason, audio_bytes, latency_ms = _synthesize(
                container, text, voice, timeout)

        prev = _load_prev(_state_path(alerts_dir, target))
        prev_unknown = prev.get("consecutive_unknown")
        prev_unknown = prev_unknown if isinstance(prev_unknown, int) else 0
        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")

        consecutive_unknown = prev_unknown + 1 if kind == "unknown" else 0
        state = kind
        if kind == "unknown" and consecutive_unknown >= ESCALATE_AFTER:
            state = "red"
            reason = "连续 %d 次 unknown 升级 red（最近：%s）" % (consecutive_unknown, reason)

        first_red_at = prev.get("first_red_at")
        last_green_at = prev.get("last_green_at")
        if state == "red":
            if not first_red_at:
                first_red_at = now_iso
        else:
            first_red_at = None
        if kind == "green":
            last_green_at = now_iso

        report = {
            "checked_at": now_iso,
            "target": target,
            "state": state,
            "reason": reason,
            "latency_ms": latency_ms,
            "audio_bytes": audio_bytes,
            "edge_tts_version": edge_ver,
            "consecutive_unknown": consecutive_unknown,
            "first_red_at": first_red_at,
            "last_green_at": last_green_at,
            "container": container,
        }

        print(json.dumps({"target": target, "state": state, "reason": reason,
                          "audio_bytes": audio_bytes, "consecutive_unknown":
                          consecutive_unknown}, ensure_ascii=False))

        if not no_alerts:
            os.makedirs(alerts_dir, exist_ok=True)
            _atomic_write(_state_path(alerts_dir, target),
                          json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if state == "red" else 0
    except FileNotFoundError:
        sys.stderr.write("tts_probe: 宿主 docker 不可用\n")
        return 2
    except SystemExit as exc:
        sys.stderr.write("tts_probe: %s\n" % exc)
        return 2
    except Exception as exc:  # noqa: BLE001 — fail-loud：脚本异常 → exit 2
        sys.stderr.write("tts_probe: internal error: %r\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())