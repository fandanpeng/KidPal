#!/usr/bin/env python3
"""KidPal 261211-deploy-observability-batch + 261211-dashscope-tts-backup —
容器内 TTS 合成探针（主路径 edge-tts + 备份阿里云 DashScope）。

在**引擎容器内**跑合成（docker exec + 内嵌小程序）：只有容器内才解析到被 bind-mount
遮蔽的 edge-tts（主路径）与内置 `core/providers/tts/alibl_stream.py`（备份），并走与
引擎相同的网络路径；宿主 venv 会测到宿主自己的依赖（假绿）。

两个目标（`--target`）：
  · edge（默认，主路径）：容器内 edge_tts.Communicate().stream() 合成一小段。
  · alibl（备份，261211-dashscope-tts-backup）：按 live 渲染产物 `.config.yaml` 的
    `TTS.AliBL` 块读 model/voice/format，走标准 DashScope WS 协议
    （wss://dashscope.aliyuncs.com/api-ws/v1/inference/，run-task → continue-task →
    finish-task）合成；密钥经 `docker exec -e DASHSCOPE_API_KEY=...` 注入（env 传参，
    不进容器内进程命令行）。前置先验容器内 alibl_stream.py 在位（镜像升级删掉 provider
    = 备份降级，按协议直连抓不到）。主备都要探：一个从不演练的备份会悄悄失效。

判据（三态，不改主路径语义 —— 保留既有 edge 三态判定与连续 unknown 升级）：
  收到音频字节 > 0                 → green
  握手被拒 401/403 / 备份零音频     → red
  握手成功但零音频                 → red
  引擎容器未运行                    → red
  备份降级（缺 provider / 缺 key / 缺 TTS.AliBL 块 / config 缺失）→ red
  超时 / 其它 4xx/5xx / DNS 或网络失败 / 输出无法解析 → unknown
  宿主 docker 不可用 / 脚本异常     → 退出 2

严重性：主路径（edge）红 = urgent（紧急）；备份（alibl）红 = warning（警告）。
持续不可判升级：连续 3 次 unknown 升级为 red（计数从上一份状态件读取），避免单次网络
抖动误报，也避免永远判不了而假绿。

退出码：0 = green 或未升级 unknown；1 = red（任一目标红）；2 = 自身错误。

**独立状态件**：`<alerts>/tts-probe.json`（edge 主路径槽）/ `<alerts>/tts-probe-alibl.json`
（备份槽）。探针只写自己的状态件、**不进 verify-deploy.sh**——部署漂移核验（live 与仓库
是否一致）与探针（外部依赖现在是否可用）语义不同，外部网络抖动不得误拦部署。

默认（edge）运行会**同轮加探备份**（主备都要探），前提是 live 渲染产物 `.config.yaml`
可读；离线单测环境无 live config → 跳过备份探测，保持既有 edge-only 行为不被改动。

用法：python3 tts_probe.py [--no-alerts] [--alerts-dir DIR] [--target edge|alibl]
env 覆盖：KIDPAL_ALERTS_DIR / KIDPAL_ENGINE_CONTAINER / KIDPAL_TTS_PROBE_TIMEOUT /
          KIDPAL_TTS_PROBE_TEXT / KIDPAL_TTS_PROBE_VOICE /
          KIDPAL_TTS_CONFIG（备份目标读取的 .config.yaml）/
          KIDPAL_ALIBL_PROVIDER_PATH（容器内 alibl_stream.py）/ KIDPAL_SECRETS
默认路径（261212）：DEFAULT_TTS_CONFIG 与默认 secrets 文件都派生自
          DEFAULT_ENGINE_DEPLOY_DIR（引擎 live 部署目录）；
          密钥优先级 env DASHSCOPE_API_KEY > KIDPAL_SECRETS > <引擎部署目录>/secrets.env。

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
DEFAULT_ALIBL_TARGET = "alibl"
DEFAULT_TEXT = "小伴语音探针"
DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"
STATE_BASENAME = "tts-probe.json"
ESCALATE_AFTER = 3

# 引擎 live 部署目录（= manifest.yaml 中 server/deploy/docker-compose.yml 条目 dst 的父目录）。
# 默认 secrets / 渲染产物路径都由它派生（单源；261212 修：原默认回落脚本同目录，live 上
# deploy-clone 的同目录没有 secrets.env，备份槽恒判 red）。
DEFAULT_ENGINE_DEPLOY_DIR = "/opt/kidpal/xiaozhi-esp32-server/deploy"

# 备份目标默认面：live 渲染产物 / 默认 secrets 文件 / 容器内 provider 文件（均 env 可覆盖）。
DEFAULT_TTS_CONFIG = DEFAULT_ENGINE_DEPLOY_DIR + "/xiaozhi-docker-data/.config.yaml"
DEFAULT_SECRETS_FILE = DEFAULT_ENGINE_DEPLOY_DIR + "/secrets.env"
DEFAULT_ALIBL_PROVIDER = "/opt/xiaozhi-esp32-server/core/providers/tts/alibl_stream.py"

# 容器内合成小程序（edge）：恒打印**单行 JSON**，让宿主解析；不在宿主侧 import edge_tts。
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

# 容器内前置检查：provider 文件在位判断（缺失 = 备份降级）。
_PREFLIGHT_SNIPPET = (
    "import os, sys; sys.exit(0 if os.path.exists(sys.argv[1]) else 1)")

# 容器内合成小程序（alibl）：标准 DashScope 双流 WS 协议。model/voice/format/text/
# sample_rate 以字面量注入（非 secret）；**密钥只经 os.environ 读**（docker exec -e 注入，
# 不进容器进程命令行 / ps）。恒打印单行 JSON。
_ALIBL_SNIPPET = r'''
import asyncio, json, os, sys, uuid
MODEL = __MODEL__
VOICE = __VOICE__
FMT = __FORMAT__
TEXT = __TEXT__
SAMPLE_RATE = __SAMPLE_RATE__
WS_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/inference/"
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
KEY = os.environ.get("DASHSCOPE_API_KEY", "")
async def _run():
    if not KEY:
        return {"result": "auth_error", "detail": "DASHSCOPE_API_KEY empty in container"}
    try:
        import websockets
    except Exception as exc:
        return {"result": "error", "detail": "import websockets failed: %r" % (exc,)}
    headers = {"Authorization": "Bearer " + KEY,
               "X-DashScope-DataInspection": "enable"}
    got = 0
    try:
        async with websockets.connect(WS_URL, additional_headers=headers,
                                      ping_interval=30, ping_timeout=10,
                                      close_timeout=10, max_size=10 * 1024 * 1024) as ws:
            sid = uuid.uuid4().hex
            run_msg = {
                "header": {"action": "run-task", "task_id": sid, "streaming": "duplex"},
                "payload": {"task_group": "audio", "task": "tts",
                            "function": "SpeechSynthesizer", "model": MODEL,
                            "parameters": {"text_type": "PlainText", "voice": VOICE,
                                           "format": FMT, "sample_rate": SAMPLE_RATE,
                                           "volume": 50, "rate": 1.0, "pitch": 1.0},
                            "input": {}},
            }
            await ws.send(json.dumps(run_msg))
            started = False
            while not started:
                msg = await asyncio.wait_for(ws.recv(), timeout=15.0)
                if isinstance(msg, str):
                    d = json.loads(msg)
                    ev = d.get("header", {}).get("event")
                    if ev == "task-started":
                        started = True
                    elif ev == "task-failed":
                        return {"result": "error",
                                "detail": "task-failed: " + json.dumps(d, ensure_ascii=False)[:300]}
            cont = {"header": {"action": "continue-task", "task_id": sid,
                               "streaming": "duplex"},
                    "payload": {"input": {"text": TEXT}}}
            await ws.send(json.dumps(cont))
            fin = {"header": {"action": "finish-task", "task_id": sid,
                              "streaming": "duplex"}, "payload": {"input": {}}}
            await ws.send(json.dumps(fin))
            while True:
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=20.0)
                except asyncio.TimeoutError:
                    break
                if isinstance(msg, (bytes, bytearray)):
                    got += len(msg)
                elif isinstance(msg, str):
                    d = json.loads(msg)
                    ev = d.get("header", {}).get("event")
                    if ev == "task-finished":
                        break
                    if ev == "task-failed":
                        break
        if got > 0:
            return {"result": "ok", "audio_bytes": got}
        return {"result": "zero_audio", "audio_bytes": 0}
    except Exception as exc:
        msg = str(exc)
        low = msg.lower()
        code = getattr(exc, "status_code", None) or getattr(exc, "status", None)
        if code in (401, 403) or "401" in msg or "403" in msg \
                or "unauthorized" in low or "forbidden" in low:
            return {"result": "auth_error", "detail": msg[:300]}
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


def _docker_exec_with_env(container, env_map, cmd, timeout):
    """docker exec 注入 env（`-e KEY=VALUE`）+ 在容器内跑 cmd。密钥走 env 传参，
    不在 cmd 参数里（容器内进程命令行 / ps 看不到）。"""
    args = ["exec"]
    for k, v in env_map.items():
        args.extend(["-e", "%s=%s" % (k, v)])
    args.append(container)
    args.extend(cmd)
    return _docker(args, timeout)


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


def _last_json_line(stdout):
    line = ""
    for ln in (stdout or "").splitlines():
        if ln.strip():
            line = ln.strip()
    return line


def _synthesize(container, text, voice, timeout):
    """edge 主路径：→ (result_kind, detail, audio_bytes, latency_ms)。kind ∈ green/red/unknown。"""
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
    line = _last_json_line(proc.stdout)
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


# ---- 备份目标（alibl）：config 读取 / 前置检查 / 合成 ----------------------- #
def _resolve_alibl_config_path():
    return os.environ.get("KIDPAL_TTS_CONFIG") or DEFAULT_TTS_CONFIG


def _resolve_alibl_provider_path():
    return os.environ.get("KIDPAL_ALIBL_PROVIDER_PATH") or DEFAULT_ALIBL_PROVIDER


def _resolve_dashscope_key():
    """密钥来源（优先级不变）：env DASHSCOPE_API_KEY > KIDPAL_SECRETS 文件 > 默认
    `<引擎部署目录>/secrets.env`；空 = 备份降级。密钥值只在本进程内流转，不打印、
    不落状态件、不进 reason。"""
    key = os.environ.get("DASHSCOPE_API_KEY", "")
    if str(key).strip():
        return str(key).strip()
    secrets = os.environ.get("KIDPAL_SECRETS") or DEFAULT_SECRETS_FILE
    try:
        with open(secrets, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("DASHSCOPE_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


def _parse_alibl_from_text(text):
    """从 .config.yaml 抽取 TTS.AliBL 的 model/voice/format/sample_rate。缺块 = {}。"""
    try:
        import yaml  # noqa: PLC0415 — 可选依赖；缺席走最小解析器（探针不强制 PyYAML）
    except ImportError:
        return _min_parse_alibl(text)
    try:
        doc = yaml.safe_load(text) or {}
    except Exception:  # noqa: BLE001 — 解析失败走最小解析器
        return _min_parse_alibl(text)
    tts = doc.get("TTS") if isinstance(doc, dict) else None
    block = tts.get("AliBL") if isinstance(tts, dict) else None
    if not isinstance(block, dict):
        return {}
    out = {}
    for k in ("model", "voice", "format", "sample_rate"):
        if block.get(k) is not None:
            out[k] = str(block[k])
    return out


def _min_parse_alibl(text):
    """最小解析器（无 PyYAML 时）：定位顶层 `TTS:` → 缩进 2 的 `AliBL:` → 读其子键。"""
    result = {}
    in_tts = False
    in_alibl = False
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        s = raw.strip()
        if indent == 0:
            in_tts = (s == "TTS:")
            in_alibl = False
            continue
        if in_tts and indent == 2:
            in_alibl = s.startswith("AliBL:")
            continue
        if in_alibl and indent > 2 and ":" in s:
            k, v = s.split(":", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in ("model", "voice", "format", "sample_rate") and k not in result:
                result[k] = v
    return result


def _read_alibl_params(config_path):
    """读 live 渲染产物 → TTS.AliBL 参数字典；文件缺失/不可读 → None（= 备份降级）。"""
    try:
        with open(config_path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return None
    return _parse_alibl_from_text(text)


def _preflight_provider(container, provider_path, timeout):
    """容器内 alibl_stream.py 在位检查 → (present_bool_or_None, detail)。"""
    try:
        proc = _docker(["exec", container, "python3", "-c",
                        _PREFLIGHT_SNIPPET, provider_path], timeout=min(timeout, 30))
    except subprocess.TimeoutExpired:
        return None, "前置检查超时 after %ss" % min(timeout, 30)
    if proc.returncode == 0:
        return True, ""
    if proc.returncode == 1:
        return False, (proc.stderr or "").strip()[:200]
    return None, "前置检查 docker exec rc=%d: %s" % (
        proc.returncode, (proc.stderr or "").strip()[:200])


def _synthesize_alibl(container, params, key, text, timeout):
    """备份目标合成：→ (kind, detail, audio_bytes, latency_ms)。密钥经 -e 注入。"""
    model = str(params.get("model"))
    voice = str(params.get("voice"))
    fmt = str(params.get("format"))
    try:
        sample_rate = int(str(params.get("sample_rate") or "24000"))
    except (TypeError, ValueError):
        sample_rate = 24000
    snippet = (_ALIBL_SNIPPET
               .replace("__MODEL__", json.dumps(model, ensure_ascii=False))
               .replace("__VOICE__", json.dumps(voice, ensure_ascii=False))
               .replace("__FORMAT__", json.dumps(fmt, ensure_ascii=False))
               .replace("__TEXT__", json.dumps(text, ensure_ascii=False))
               .replace("__SAMPLE_RATE__", str(sample_rate)))
    started = time.time()
    try:
        proc = _docker_exec_with_env(container, {"DASHSCOPE_API_KEY": key},
                                     ["python3", "-c", snippet], timeout)
    except subprocess.TimeoutExpired:
        return "unknown", "timeout after %ss" % timeout, 0, int((time.time() - started) * 1000)
    latency_ms = int((time.time() - started) * 1000)
    if proc.returncode != 0:
        return ("unknown",
                "docker exec rc=%d: %s" % (proc.returncode, (proc.stderr or "").strip()[:200]),
                0, latency_ms)
    line = _last_json_line(proc.stdout)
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
        return "red", "备份握手成功但零音频", audio, latency_ms
    if kind == "auth_error":
        return "red", "备份鉴权失败（密钥无效/过期）：%s" % (res.get("detail") or ""), audio, latency_ms
    return "unknown", (res.get("detail") or "未知结果 %r" % (kind,)), audio, latency_ms


def _probe_alibl(container, timeout, text):
    """备份目标全流程 → (kind, reason, audio_bytes, latency_ms, extra)。"""
    extra = {"container": container}
    config_path = _resolve_alibl_config_path()
    extra["config_path"] = config_path
    running = _container_running(container, timeout=min(timeout, 30))
    if running is None:
        return "red", "引擎容器 %s 不可 inspect（docker/容器缺失）——备份不可判" % container, 0, 0, extra
    if not running:
        return "red", "引擎容器 %s 未运行——备份不可判" % container, 0, 0, extra
    params = _read_alibl_params(config_path)
    if params is None:
        return ("red",
                "live 渲染产物 .config.yaml 缺失/不可读：%s——备份降级" % config_path,
                0, 0, extra)
    if not params.get("model") or not params.get("voice") or not params.get("format"):
        return "red", "TTS.AliBL 块缺 model/voice/format（.config.yaml）——备份降级", 0, 0, extra
    provider_path = _resolve_alibl_provider_path()
    extra["provider_path"] = provider_path
    present, detail = _preflight_provider(container, provider_path, timeout)
    if present is None:
        return "unknown", detail, 0, 0, extra
    if not present:
        return ("red",
                "容器内 alibl_stream.py 缺失（%s）——备份降级（镜像升级可能删了 provider）"
                % provider_path, 0, 0, extra)
    key = _resolve_dashscope_key()
    if not key:
        return "red", "DASHSCOPE_API_KEY 为空——备份降级", 0, 0, extra
    kind, reason, audio_bytes, latency_ms = _synthesize_alibl(container, params, key, text, timeout)
    return kind, reason, audio_bytes, latency_ms, extra


# --------------------------------------------------------------------------- #
def _finalize_report(alerts_dir, no_alerts, target, kind, reason, audio_bytes, latency_ms,
                     extra, severity_on_red):
    """三态落定 + 连续 unknown 升级 + 状态件落盘 + 打印。返回最终 state。"""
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

    severity = severity_on_red if state == "red" else "none"

    report = {
        "checked_at": now_iso,
        "target": target,
        "state": state,
        "severity": severity,
        "reason": reason,
        "latency_ms": latency_ms,
        "audio_bytes": audio_bytes,
        "consecutive_unknown": consecutive_unknown,
        "first_red_at": first_red_at,
        "last_green_at": last_green_at,
    }
    if isinstance(extra, dict):
        report.update(extra)

    print(json.dumps({"target": target, "state": state, "severity": severity,
                      "reason": reason, "audio_bytes": audio_bytes,
                      "consecutive_unknown": consecutive_unknown},
                     ensure_ascii=False))

    if not no_alerts:
        os.makedirs(alerts_dir, exist_ok=True)
        _atomic_write(_state_path(alerts_dir, target),
                      json.dumps(report, ensure_ascii=False, indent=2))
    return state


def _run_edge(alerts_dir, no_alerts, timeout, container, text, voice):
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
        kind, reason, audio_bytes, latency_ms = _synthesize(container, text, voice, timeout)
    state = _finalize_report(
        alerts_dir, no_alerts, DEFAULT_TARGET, kind, reason, audio_bytes, latency_ms,
        {"edge_tts_version": edge_ver, "container": container}, "urgent")
    return 1 if state == "red" else 0


def _run_alibl(alerts_dir, no_alerts, timeout, container, text):
    kind, reason, audio_bytes, latency_ms, extra = _probe_alibl(container, timeout, text)
    state = _finalize_report(
        alerts_dir, no_alerts, DEFAULT_ALIBL_TARGET, kind, reason, audio_bytes, latency_ms,
        extra, "warning")
    return 1 if state == "red" else 0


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

        # 备份独立目标：只探备份（运维轮切到 AliBL 后复验备份路径）。
        if target == DEFAULT_ALIBL_TARGET:
            return _run_alibl(alerts_dir, no_alerts, timeout, container, text)

        # 默认 = 主路径（edge）。主备都要探：live 渲染产物在位时同轮加探备份
        # （离线单测无 live config → 跳过，保持既有 edge-only 行为不被改动）。
        voice = os.environ.get("KIDPAL_TTS_PROBE_VOICE", DEFAULT_VOICE)
        edge_rc = _run_edge(alerts_dir, no_alerts, timeout, container, text, voice)
        backup_rc = 0
        if os.path.isfile(_resolve_alibl_config_path()):
            backup_rc = _run_alibl(alerts_dir, no_alerts, timeout, container, text)
        return 1 if (edge_rc == 1 or backup_rc == 1) else 0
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