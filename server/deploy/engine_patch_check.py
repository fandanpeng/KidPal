#!/usr/bin/env python3
"""KidPal 261211-deploy-observability-batch — engine-patch 机械断言。

读 deploy 目录下 docker-compose 的 `services.<engine>.volumes`，从**宿主侧以
`./engine-patch/` 开头的条目现推「期望挂载集」**（不另抄清单——备份 provider 等后续
新增挂载自动被覆盖），再对运行中的引擎容器做四类机械核验：

  1. 挂载在位：docker inspect Mounts 逐条核对 Source / Destination；
  2. 单文件字节一致：宿主为文件的挂载，容器内 md5 == 宿主源 md5（排除宿主原子替换、
     容器仍看旧 inode 的假绿）；
  3. edge-tts 版本与遮蔽生效：期望版本从 compose 里 `edge_tts-<版本>.dist-info` 目录名
     现推；容器内 `edge_tts.__file__` 必须落在被 bind-mount 遮蔽的 site-packages 目录下；
  4. 标记行三态：`docker logs --since <StartedAt> --timestamps`：
       - 出现 `kidpal display-strip patch active` → 绿；
       - 出现 `kidpal persistent-session patch INACTIVE` → 红（确定性红，盖过标记行）；
       - 无标记但存在**超过宽限期的建连行**（上游原生代码在 handle_connection 开头打印的
         `conn - Headers:`，补丁丢失时原生代码同样打印，是独立于补丁的活动信号）→ 红；
       - 无标记也无建连 → 不判（pending），不算漂移（消安静时段假红）。

失败语义：退出码 0 = 全绿或不判 / 1 = 有漂移 / 2 = 脚本自身错误。
状态件（除非 --no-alerts）：`<alerts>/engine-patch.json` 原子写。

用法：python3 engine_patch_check.py [--no-alerts] [--alerts-dir DIR]
env 覆盖：KIDPAL_ALERTS_DIR / KIDPAL_COMPOSE_FILE / KIDPAL_COMPOSE / KIDPAL_DEPLOY_DIR /
          KIDPAL_ENGINE_CONTAINER / KIDPAL_ENGINE_GRACE_SEC
默认路径口径（261212）：无 compose 系 env 时 compose 内容取脚本同目录副本，相对挂载源
展开基目录 = DEFAULT_ENGINE_DEPLOY_DIR（引擎 live 部署目录）；显式 compose 文件 env →
基目录 = 该文件所在目录；KIDPAL_DEPLOY_DIR → 基目录 = 该目录。

python 3.6-safe 写法（ECS 有 3.6 解释器先例；本脚本用 venv 3.11 跑）。
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

DEFAULT_COMPOSE_NAME = "docker-compose.yml"
DEFAULT_CONTAINER = "xiaozhi-esp32-server"
DEFAULT_ALERTS_DIR = "/opt/kidpal/alerts"
DEFAULT_GRACE_SEC = 120
ENGINE_PATCH_PREFIX = "./engine-patch/"
STATE_BASENAME = "engine-patch.json"
# 引擎 live 部署目录（= manifest.yaml 中 server/deploy/docker-compose.yml 条目 dst 的父目录）。
# 默认调用形态（systemd timer / verify-deploy.sh）在 deploy-clone 内跑：compose 内容取自仓库
# 副本，而 compose 里的相对挂载源（./engine-patch/...）须展开到该 live 目录（261212 修）。
DEFAULT_ENGINE_DEPLOY_DIR = "/opt/kidpal/xiaozhi-esp32-server/deploy"


# --------------------------------------------------------------------------- #
# compose 解析（期望挂载集只从 compose 现推，绝不另抄清单）
# --------------------------------------------------------------------------- #
def _read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _split_volume(item):
    """`host:dest[:mode]` → (host, dest)。compose engine-patch 卷为相对宿主路径。"""
    if ":" not in item:
        return None, None
    host, rest = item.split(":", 1)
    if ":" in rest:
        dest, _mode = rest.split(":", 1)
    else:
        dest = rest
    return host.strip(), dest.strip()


def _engine_volumes(compose_text, service):
    """取 `services.<service>.volumes` 列表（yaml 优先，缺 PyYAML 时退回行解析）。"""
    try:
        import yaml  # noqa: WPS433 — ECS venv / 验收宿主均带 PyYAML

        doc = yaml.safe_load(compose_text) or {}
        vols = ((doc.get("services") or {}).get(service) or {}).get("volumes") or []
        out = []
        for item in vols:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                src, dst = item.get("source"), item.get("target")
                if src and dst:
                    out.append("%s:%s" % (src, dst))
        return out
    except Exception:  # noqa: BLE001 — 退回纯文本行解析
        out = []
        for raw in compose_text.splitlines():
            m = re.match(r"^\s*-\s+(\S+:\S+)\s*$", raw)
            if m:
                out.append(m.group(1))
        return out


def _engine_patch_mounts(compose_path, service, mount_base_dir=None):
    """→ [(host_abs, dest)]，只含宿主以 ./engine-patch/ 开头的卷。

    mount_base_dir = compose 内相对宿主源的展开基目录；缺省取 compose 所在目录。
    默认调用形态下 compose 内容取自 deploy-clone 仓库副本，而相对源须展开到引擎 live
    部署目录（见 `_resolve_compose`）——两者分工不同，故显式传入基目录。
    """
    compose_dir = os.path.dirname(os.path.abspath(compose_path))
    base_dir = mount_base_dir or compose_dir
    text = _read_text(compose_path)
    mounts = []
    for item in _engine_volumes(text, service):
        host, dest = _split_volume(item)
        if not host or not dest:
            continue
        if not host.startswith(ENGINE_PATCH_PREFIX):
            continue
        rel = host[len("./"):]
        host_abs = os.path.normpath(os.path.join(base_dir, rel))
        mounts.append((host_abs, dest))
    return mounts


def _expected_edge_version(compose_text):
    m = re.search(r"edge_tts-([0-9][0-9A-Za-z._\-]*)\.dist-info", compose_text)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- #
# docker 子命令封装
# --------------------------------------------------------------------------- #
def _docker(args, timeout=60):
    return subprocess.run(
        ["docker"] + args, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def _norm_path(p):
    return os.path.normcase(os.path.normpath(str(p or "")))


def _md5_raw(path):
    import hashlib

    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


# --------------------------------------------------------------------------- #
# 时间戳解析（docker --timestamps 用 RFC3339Nano；3.6-safe）
# --------------------------------------------------------------------------- #
def _parse_ts(value):
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    # 纳秒级小数位缩到 6 位（datetime.fromisoformat/strptime 都只认微秒）
    m = re.match(r"^(.*\.\d{6})\d+(.*)$", text)
    if m:
        text = m.group(1) + m.group(2)
    dt = None
    if hasattr(datetime, "fromisoformat"):
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            dt = None
    if dt is None:
        for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
            try:
                dt = datetime.strptime(text, fmt)
                break
            except ValueError:
                dt = None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _line_ts(line):
    """日志行（--timestamps 前缀）→ 该行时间戳；不可解析 → None。"""
    parts = (line or "").strip().split(None, 1)
    if not parts:
        return None
    return _parse_ts(parts[0])


# --------------------------------------------------------------------------- #
# 四类检查
# --------------------------------------------------------------------------- #
def _check_mounts(container, expected):
    """挂载在位：逐条核对 inspect Mounts 的 Source/Destination。"""
    findings = []
    proc = _docker(["inspect", "--format", "{{json .Mounts}}", container])
    if proc.returncode != 0:
        findings.append({
            "kind": "mount",
            "id": container,
            "detail": "无法 inspect 容器 Mounts（容器未运行？）：%s"
                      % (proc.stderr.strip()[:200] or proc.stdout.strip()[:200]),
        })
        return findings, None
    try:
        live = json.loads(proc.stdout or "[]")
    except ValueError:
        findings.append({"kind": "mount", "id": container,
                         "detail": "inspect Mounts 输出非 JSON"})
        return findings, None
    by_dest = {}
    by_source = {}
    for m in live:
        if not isinstance(m, dict):
            continue
        by_dest[_norm_path(m.get("Destination"))] = m
        by_source[_norm_path(m.get("Source"))] = m
    for host_abs, dest in expected:
        hit = by_dest.get(_norm_path(dest))
        if hit is None or _norm_path(hit.get("Source")) != _norm_path(host_abs):
            findings.append({
                "kind": "mount",
                "id": dest,
                "detail": "期望 bind-mount 不在位：宿主 %s → 容器 %s" % (host_abs, dest),
            })
    return findings, live


def _check_single_file_digest(container, expected):
    """单文件挂载容器内 md5 == 宿主源 md5。"""
    findings = []
    for host_abs, dest in expected:
        if not os.path.isfile(host_abs):
            if os.path.isdir(host_abs):
                continue  # 目录挂载不做逐文件 md5（版本/遮蔽由 edge-tts 项覆盖）
            findings.append({"kind": "digest", "id": host_abs,
                             "detail": "宿主挂载源缺失：%s" % host_abs})
            continue
        want = _md5_raw(host_abs)
        proc = _docker(["exec", container, "md5sum", dest])
        if proc.returncode != 0:
            findings.append({"kind": "digest", "id": dest,
                             "detail": "容器内 md5sum 失败：%s"
                                       % (proc.stderr.strip()[:200] or "无输出")})
            continue
        token = (proc.stdout or "").split()
        got = token[0].strip().lower() if token else ""
        if got != want:
            findings.append({
                "kind": "digest",
                "id": dest,
                "detail": "容器内字节与宿主源不一致：容器 %s… != 宿主 %s…（旧 inode？）"
                          % (got[:8] or "?", want[:8]),
            })
    return findings


def _check_edge_tts(container, expected, compose_text):
    """edge-tts 版本一致且 __file__ 落在被挂载遮蔽的 site-packages 下。"""
    findings = []
    expected_ver = _expected_edge_version(compose_text)
    if not expected_ver:
        findings.append({"kind": "config", "id": "edge-tts",
                         "detail": "compose 未声明 edge_tts-<版本>.dist-info，无法推导期望版本"})
        return findings, None

    proc = _docker(["exec", container, "python3", "-c",
                    "import edge_tts; print(edge_tts.__version__)"])
    if proc.returncode != 0:
        findings.append({"kind": "edge-tts", "id": "version",
                         "detail": "容器内 edge_tts 不可导入：%s"
                                   % (proc.stderr.strip()[:200] or "无输出")})
        return findings, None
    live_ver = (proc.stdout or "").strip()
    if live_ver != expected_ver:
        findings.append({
            "kind": "edge-tts",
            "id": "version",
            "detail": "容器内 edge_tts 版本 %r != compose 推导 %r（遮蔽未生效或回退）"
                      % (live_ver, expected_ver),
        })

    proc = _docker(["exec", container, "python3", "-c",
                    "import edge_tts; print(edge_tts.__file__)"])
    if proc.returncode != 0:
        findings.append({"kind": "edge-tts", "id": "__file__",
                         "detail": "容器内 edge_tts.__file__ 不可读：%s"
                                   % (proc.stderr.strip()[:200] or "无输出")})
        return findings, live_ver
    file_path = (proc.stdout or "").strip()
    shadow_dirs = [d.rstrip("/") for _, d in expected if d.rstrip("/").endswith("/edge_tts")]
    under = any(file_path == d or file_path.startswith(d + "/") for d in shadow_dirs)
    if not under:
        findings.append({
            "kind": "edge-tts",
            "id": "__file__",
            "detail": "edge_tts.__file__=%r 未落在被挂载遮蔽的 site-packages（%r）"
                      % (file_path, shadow_dirs),
        })
    return findings, live_ver


def _check_marker_line(container, grace_sec):
    """标记行三态判定。返回 (findings, state, started_at)。"""
    findings = []
    proc = _docker(["inspect", "--format", "{{.State.StartedAt}}", container])
    started_raw = (proc.stdout or "").strip() if proc.returncode == 0 else ""
    started = _parse_ts(started_raw)

    logs_proc = _docker(["logs", "--since", started_raw or "1h", "--timestamps", container],
                        timeout=120)
    logs = (logs_proc.stdout or "") + "\n" + (logs_proc.stderr or "")
    if logs_proc.returncode != 0 and not logs.strip():
        findings.append({"kind": "marker", "id": container,
                         "detail": "无法获取容器日志（docker logs 失败）"})
        return findings, "unknown", started

    if "kidpal persistent-session patch INACTIVE" in logs:
        findings.append({
            "kind": "marker",
            "id": container,
            "detail": "日志出现 kidpal persistent-session patch INACTIVE —— openai.py 遮蔽丢失，"
                      "持久会话补丁未生效",
        })
        return findings, "inactive", started

    if "kidpal display-strip patch active" in logs:
        return findings, "present", started

    # 无标记行：仅当存在「超过宽限期的建连行」才判红；否则 pending（不判）。
    conn_lines = [ln for ln in logs.splitlines() if "conn - Headers:" in ln]
    if not conn_lines:
        return findings, "pending", started

    beyond = False
    for ln in conn_lines:
        ts = _line_ts(ln)
        if ts is None or started is None:
            beyond = True  # 时间无法解析 → fail-loud 判超期
            break
        if (ts - started).total_seconds() > grace_sec:
            beyond = True
            break
    if beyond:
        findings.append({
            "kind": "marker",
            "id": container,
            "detail": "无 display-strip 标记行，但存在超过宽限期的建连行"
                      "（conn - Headers:）——补丁副本未在容器内运行",
        })
        return findings, "absent-beyond-grace", started
    return findings, "within-grace", started


# --------------------------------------------------------------------------- #
# 状态件原子写
# --------------------------------------------------------------------------- #
def _atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def _resolve_compose():
    """→ (compose_path, mount_base_dir)。compose **内容**来源不变（显式 env / 部署目录 /
    脚本同目录仓库副本）；相对宿主挂载源的展开基目录按冻结规则与内容来源同源解析：

      1. KIDPAL_COMPOSE_FILE / KIDPAL_COMPOSE 指向的文件 → 基目录 = 该文件所在目录
         （显式覆盖即全权；live 手工指定 compose 的既有用法不变）；
      2. 否则 KIDPAL_DEPLOY_DIR → compose = <该目录>/docker-compose.yml，基目录 = 该目录；
      3. 否则（脚本同目录的仓库副本，即 systemd timer 与 verify-deploy.sh 的默认调用形态）
         → 基目录 = DEFAULT_ENGINE_DEPLOY_DIR（引擎 live 部署目录）。

    无静默回退脚本同目录：基目录下挂载源缺失由「宿主挂载源缺失」判红（exit 1）。
    """
    for env in ("KIDPAL_COMPOSE_FILE", "KIDPAL_COMPOSE"):
        val = os.environ.get(env)
        if val and os.path.isfile(val):
            path = os.path.abspath(val)
            return path, os.path.dirname(path)
    deploy_dir = os.environ.get("KIDPAL_DEPLOY_DIR")
    if deploy_dir:
        return (os.path.abspath(os.path.join(deploy_dir, DEFAULT_COMPOSE_NAME)),
                os.path.abspath(deploy_dir))
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, DEFAULT_COMPOSE_NAME), DEFAULT_ENGINE_DEPLOY_DIR


def _env_int(name, default):
    raw = os.environ.get(name)
    if raw is None or not str(raw).strip():
        return default
    return int(str(raw).strip())


def _parse_args(argv):
    alerts_dir = os.environ.get("KIDPAL_ALERTS_DIR", DEFAULT_ALERTS_DIR)
    no_alerts = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--no-alerts":
            no_alerts = True
            i += 1
        elif a == "--alerts-dir" and i + 1 < len(argv):
            alerts_dir = argv[i + 1]
            i += 2
        else:
            raise SystemExit("未知参数：%s" % a)
    return alerts_dir, no_alerts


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
        alerts_dir, no_alerts = _parse_args(argv)
        container = os.environ.get("KIDPAL_ENGINE_CONTAINER", DEFAULT_CONTAINER)
        grace_sec = _env_int("KIDPAL_ENGINE_GRACE_SEC", DEFAULT_GRACE_SEC)
        compose_path, mount_base_dir = _resolve_compose()
        if not os.path.isfile(compose_path):
            sys.stderr.write("engine_patch_check: compose 不存在：%s\n" % compose_path)
            return 2
        service = container
        expected = _engine_patch_mounts(compose_path, service, mount_base_dir)
        if not expected:
            sys.stderr.write(
                "engine_patch_check: compose 未声明 engine-patch bind-mount（%s）\n"
                % compose_path)
            return 2
        compose_text = _read_text(compose_path)

        findings = []
        mount_findings, live_mounts = _check_mounts(container, expected)
        findings.extend(mount_findings)
        findings.extend(_check_single_file_digest(container, expected))
        edge_findings, live_ver = _check_edge_tts(container, expected, compose_text)
        findings.extend(edge_findings)
        marker_findings, marker_state, _started = _check_marker_line(container, grace_sec)
        findings.extend(marker_findings)

        status = "drift" if findings else (
            "pending" if marker_state == "pending" else "ok")
        report = {
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": status,
            "drift_count": len(findings),
            "findings": findings,
            "container": container,
            "compose_path": compose_path,
            "mount_base_dir": mount_base_dir,
            "expected_mounts": [{"source": s, "destination": d} for s, d in expected],
            "edge_tts_version": live_ver,
            "marker": marker_state,
        }

        if findings:
            for f in findings:
                print("DRIFT [%s] %s: %s" % (f["kind"], f["id"], f["detail"]))
        elif marker_state == "pending":
            print("PENDING engine-patch: 无 display-strip 标记行且无建连行，不判（不算漂移）")
        else:
            print("OK engine-patch: 挂载全在位、字节一致、edge-tts %s、标记行在场" % (live_ver,))
        print(json.dumps({"status": status, "drift_count": len(findings)},
                         ensure_ascii=False))

        if not no_alerts:
            alerts = alerts_dir
            os.makedirs(alerts, exist_ok=True)
            _atomic_write(os.path.join(alerts, STATE_BASENAME),
                          json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if findings else 0
    except FileNotFoundError:
        sys.stderr.write("engine_patch_check: 宿主 docker 不可用\n")
        return 2
    except Exception as exc:  # noqa: BLE001 — fail-loud：脚本异常 → exit 2
        sys.stderr.write("engine_patch_check: internal error: %r\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())