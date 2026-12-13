#!/usr/bin/env bash
# verify-deploy.sh — KidPal ECS 部署漂移机检（manifest 驱动）
# 261013-gov-review-deploy-single-source-loop 落地件（PROPOSAL T3）。
#
# 读 server/deploy/manifest.yaml，逐条核验 live 与仓内源一致：
#   - verify=md5    → 行尾归一 md5 比对（src vs dst）
#   - verify=marker → 逐锚 grep dst（secret 承载件；禁 md5 禁期望值）
#   - cron_jobs     → openclaw cron show <name> --json 与期望命令串/归属比对
#
# 三个时机共用本脚本：部署前前置（deploy.sh 调）、部署后自检（deploy.sh 调）、
# 每日 systemd timer（kidpal-deploy-drift.timer）。
# 261022-m5-k1-prompt-carrier-migration：渲染件 marker 锚集随 prompt 承载反转同批换
# （v11 静态内容锚退役、换动态 context 块锚）；本脚本恒 manifest 驱动、对全部条目
# 一视同仁执行 md5 / marker 两路径核验——不为任何单文件设特例减免。
# 漂移时：写 /opt/kidpal/alerts/deploy-drift.json（机器可读告警面）+ exit 1。
#
# 用法：bash server/deploy/verify-deploy.sh [--alerts-dir DIR] [--no-alerts] [--base COMMIT]
#   --base COMMIT  核验基准提交：仓库侧的清单 / 条目源文件 / 触发器源文件一律从该提交
#                  （git show）读取；live 侧读取与断言不变。未给时按戳记录解析基准——
#                  戳（env KIDPAL_DEPLOYED_COMMIT 覆盖，缺省 /opt/kidpal/.deployed-commit）
#                  里第一行 commit= 即已部署提交；戳不存在时回落 HEAD 并打印提示（261212）。
# 退出码：0 = 全绿；1 = 有漂移；2 = 脚本自身错误（manifest 缺失/解析失败、基准不可解析等）。
set -uo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "ERROR: 不在 git clone 内运行（deploy clone = /opt/kidpal/deploy-clone，见 ecs-bootstrap.md）" >&2
  exit 2
}
MANIFEST="$REPO_ROOT/server/deploy/manifest.yaml"
[ -f "$MANIFEST" ] || { echo "ERROR: manifest 不存在：$MANIFEST" >&2; exit 2; }

# python 解释器：ECS venv 优先（3.11 + PyYAML），退化裸 python3
if [ -x /opt/kidpal/venv/bin/python3 ]; then
  PY=/opt/kidpal/venv/bin/python3
else
  PY=python3
fi

# openclaw CLI 可达性（cron 核验用）；PATH 兜底 npm-global
export PATH="/root/.npm-global/bin:$PATH"

ALERTS_DIR="${KIDPAL_ALERTS_DIR:-/opt/kidpal/alerts}"
NO_ALERTS=0
BASE_ARG=""
BASE_ARG_SET=0
while [ $# -gt 0 ]; do
  case "$1" in
    --alerts-dir) ALERTS_DIR="$2"; shift 2 ;;
    --no-alerts)  NO_ALERTS=1; shift ;;
    --base)       BASE_ARG="$2"; BASE_ARG_SET=1; shift 2 ;;
    *) echo "ERROR: 未知参数 $1" >&2; exit 2 ;;
  esac
done

# ── 核验基准解析（261212：基准只决定「从仓库读什么」，早于任何漂移输出）──
# 顺序：① 显式 --base 必须可解析，失败退出码 2、不回落到 HEAD；
#       ② 未给 --base 且戳存在：取戳第一行 commit=；读不出 / 提交在本克隆不存在 → 退出码 2；
#       ③ 未给 --base 且戳不存在：回落 HEAD 并打印提示。
STAMP_FILE="${KIDPAL_DEPLOYED_COMMIT:-/opt/kidpal/.deployed-commit}"
if [ "$BASE_ARG_SET" -eq 1 ]; then
  if [ -z "$BASE_ARG" ] || ! BASE_COMMIT="$(git rev-parse --verify "${BASE_ARG}^{commit}" 2>/dev/null)"; then
    echo "ERROR: --base 指定的基准提交无法解析：${BASE_ARG}（不回落到 HEAD）" >&2
    exit 2
  fi
  BASE_SOURCE="explicit"
elif [ -f "$STAMP_FILE" ]; then
  STAMPED="$(sed -n 's/^commit=//p' "$STAMP_FILE" | head -n 1)"
  if [ -z "$STAMPED" ]; then
    echo "ERROR: 部署戳 $STAMP_FILE 存在但读不出 commit——无法解析基准提交（不回落到 HEAD）" >&2
    exit 2
  fi
  if ! BASE_COMMIT="$(git rev-parse --verify "${STAMPED}^{commit}" 2>/dev/null)"; then
    echo "ERROR: 戳记录的提交 $STAMPED 在本克隆中不存在——无法解析基准（戳=${STAMP_FILE}，不回落到 HEAD）" >&2
    exit 2
  fi
  BASE_SOURCE="stamp"
  echo "核验基准：戳记录的已部署提交（${STAMP_FILE}）$BASE_COMMIT"
else
  BASE_COMMIT="$(git rev-parse HEAD)"
  BASE_SOURCE="head"
  echo "提示：未找到部署戳 ${STAMP_FILE}——本次核验以克隆 HEAD（$BASE_COMMIT）为基准。"
fi

"$PY" - "$MANIFEST" "$ALERTS_DIR" "$NO_ALERTS" "$BASE_COMMIT" "$BASE_SOURCE" <<'PYEOF'
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

manifest_path, alerts_dir, no_alerts = sys.argv[1], sys.argv[2], int(sys.argv[3])
base_commit, base_source = sys.argv[4], sys.argv[5]
repo = Path(manifest_path).resolve().parents[2]

def git_show(rel_path):
    """从基准提交读取仓库侧内容（浅克隆里基准提交的对象已随 fetch 到位）。"""
    proc = subprocess.run(
        ["git", "-C", str(repo), "show", "%s:%s" % (base_commit, rel_path)],
        capture_output=True)
    if proc.returncode != 0:
        raise FileNotFoundError(rel_path)
    return proc.stdout

manifest_rel = Path(manifest_path).resolve().relative_to(repo).as_posix()
try:
    manifest = yaml.safe_load(git_show(manifest_rel).decode("utf-8"))
except Exception as exc:  # noqa: BLE001
    print(f"ERROR: manifest 解析失败（基准 {base_commit}）: {exc}", file=sys.stderr)
    sys.exit(2)

def norm_md5_bytes(raw: bytes) -> str:
    """行尾归一 md5——repo（Windows CRLF）与 ECS（LF）两侧可比。"""
    return hashlib.md5(raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")).hexdigest()

def norm_md5(path: Path) -> str:
    return norm_md5_bytes(path.read_bytes())

def want_schedule_minutes(spec):
    """解析 manifest 的 expect_schedule（'every 15m' / 'every 1h' / 'hourly'）→ 分钟；
    不可解析 → None（跳过该腿，不误报）。261211：泛化原硬编码 every_min==15，
    使每小时（60m）的非 15m 作业（kidpal-ops-alert）也能核验而不假报漂移。"""
    s = str(spec or "").strip().lower()
    m = re.match(r"every\s+(\d+)\s*(m|min|minute|minutes|h|hour|hours)", s)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        return n * 60 if unit.startswith("h") else n
    if s in ("hourly", "every hour"):
        return 60
    return None

findings = []

def drift(kind: str, ident: str, detail: str) -> None:
    findings.append({"kind": kind, "id": ident, "detail": detail})
    print(f"DRIFT [{kind}] {ident}: {detail}")

for entry in manifest.get("entries", []):
    dst = Path(entry["dst"])
    src = entry.get("src")
    ident = entry["dst"]
    if not dst.exists():
        drift("missing", ident, "live 缺文件（src=%s）" % src)
        continue
    if entry.get("verify") == "marker":
        for anchor in entry.get("anchors", []):
            if anchor not in dst.read_text(encoding="utf-8", errors="replace"):
                drift("anchor", ident, f"锚未命中: {anchor!r}")
    else:  # md5（须有 src）
        if not src:
            drift("config", ident, "verify=md5 但无 src——manifest 配置错误")
            continue
        try:
            src_bytes = git_show(src)
        except FileNotFoundError:
            drift("config", ident, f"基准 {base_commit[:8]} 内缺少源: {src}")
            continue
        want, got = norm_md5_bytes(src_bytes), norm_md5(dst)
        if want != got:
            drift("md5", ident, f"src={src} 仓内 {want[:8]}… != live {got[:8]}…")

for job in manifest.get("cron_jobs", []):
    name = job["name"]
    proc = subprocess.run(
        ["openclaw", "cron", "show", name, "--json"],
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        drift("cron", name, f"openclaw cron show 失败: {proc.stderr.strip()[:200]}")
        continue
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        drift("cron", name, "cron JSON 解析失败")
        continue
    if "expect_argv" in job:
        argv = " ".join(payload.get("payload", {}).get("argv", []))
        # argv[2] 是 sh -lc 的整条命令串；与期望串做去空白比对
        cmd = payload.get("payload", {}).get("argv", ["", "", ""])[2] if len(
            payload.get("payload", {}).get("argv", [])) >= 3 else ""
        joined = (cmd or argv).split()
        expect = job["expect_argv"].split()
        if joined != expect:
            drift("cron", name, "命令串漂移（期望 %s）" % job["expect_argv"][:80])
    if "expect_agent" in job and payload.get("agentId") != job["expect_agent"]:
        drift("cron", name, f"agent 漂移: live={payload.get('agentId')!r} 期望={job['expect_agent']!r}")
    if "expect_schedule" in job:
        live_sched = payload.get("schedule", {})
        every_min = live_sched.get("everyMs", 0) // 60000
        want_min = want_schedule_minutes(job["expect_schedule"])
        if live_sched.get("kind") == "every" and want_min is not None and every_min != want_min:
            drift("cron", name, f"调度漂移: live=every {every_min}min 期望={job['expect_schedule']}")
    # ── trigger 核验（261031-openclaw-cron-trigger-gating）──
    # ① expect_trigger_file：job.trigger.script 与盘上文件行尾归一后逐字相等
    #    （抓「盘上变了但 job 内联没更新」）；② once 不得为 true（变更驱动须周期复判）；
    # ③ 全局 cron.triggers.enabled 不得为 false（带 trigger 的 job 会每轮 status=error）。
    trigger = payload.get("trigger")
    if isinstance(trigger, dict) and trigger.get("once") is True:
        drift("cron", name, "trigger.once=true —— 必须 false（变更驱动需每周期复判）")
    if "expect_trigger_file" in job:
        rel = job["expect_trigger_file"]
        if not isinstance(trigger, dict) or not str(trigger.get("script") or "").strip():
            drift("cron", name, "缺 trigger.script（manifest 已登记 expect_trigger_file）")
        else:
            try:
                want = git_show(rel).replace(b"\r\n", b"\n").replace(b"\r", b"\n") \
                    .decode("utf-8", "replace").strip()
            except FileNotFoundError:
                drift("config", name, f"仓内 trigger 源缺失: {rel}")
            else:
                got = str(trigger.get("script")).replace("\r\n", "\n").replace("\r", "\n").strip()
                if want != got:
                    drift("cron", name,
                          f"内联 trigger 文本与仓内 {rel} 不一致（重跑 cron_triggers.py apply）")

# 全局 trigger 开关守卫：只在能确证 false 时报警（不可读 → 不判漂移，L1 live 观测兜底）。
def _trigger_global_enabled():
    try:
        p = subprocess.run(
            ["openclaw", "config", "get", "cron.triggers.enabled", "--json"],
            capture_output=True, text=True, timeout=60)
    except Exception:  # noqa: BLE001
        p = None
    if p is not None and p.returncode == 0:
        txt = (p.stdout or "").strip()
        if txt.lower() in ("true", "false"):
            return txt.lower() == "true"
        try:
            val = json.loads(txt)
            if isinstance(val, dict):
                val = val.get("value", val.get("cron.triggers.enabled"))
            if isinstance(val, bool):
                return val
        except ValueError:
            pass
    for cand in (os.environ.get("OPENCLAW_HOME"), "/root/.openclaw"):
        if not cand:
            continue
        cfg = Path(cand) / "openclaw.json"
        if not cfg.is_file():
            continue
        try:
            doc = json.loads(cfg.read_text(encoding="utf-8", errors="replace"))
            val = doc.get("cron", {}).get("triggers", {}).get("enabled")
            if isinstance(val, bool):
                return val
        except Exception:  # noqa: BLE001
            pass
    return None

if _trigger_global_enabled() is False:
    drift("config", "cron.triggers.enabled",
          "全局 trigger 开关为 false —— 带 trigger 的 job 每轮 status=error（功能停摆）")


report = {
    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "repo_commit": base_commit,
    "base_source": base_source,
    "drift_count": len(findings),
    "findings": findings,
}

print(json.dumps({"drift_count": len(findings)}, ensure_ascii=False))
for f in findings:
    print(f"  [{f['kind']}] {f['id']}")

if not no_alerts:
    alerts = Path(alerts_dir)
    alerts.mkdir(parents=True, exist_ok=True)
    (alerts / "deploy-drift.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

sys.exit(1 if findings else 0)
PYEOF
VERIFY_RC=$?

# ── 积分运行态面（261104-k1-points-ledger-core；arch §5.3.2）──
# 部署漂移核验只覆盖**代码**（manifest 已登记 server/gateway/points.py → front/gateway/）；
# 积分账本 state（/opt/kidpal/points/state.json）与同目录 `.lock` 是**运行态数据**，
# 与 OpenClaw 运行态同纪律：不入清单、不做 md5 核验、本脚本不判其内容。
# 路径单源 = env KIDPAL_POINTS_STATE（front_app.POINTS_STATE_PATH 与
# `python -m gateway.points` CLI 同一名字）；未设 env 时代码缺省 =
# /opt/kidpal/points/state.json。K0 live 旧位 /opt/kidpal/points.json 的搬迁是
# 一次性运维动作（deploy.sh §2b 注记），本核验面不为旧路径留分支。

# ── Honcho 记忆子系统核验段（261022-m5-k3 / K3-E1；arch §5.3.3 ③「记忆子系统
#    api 18100 仅本机可达、五容器其余端口公网不可达」的机检承载）──
# compose 声明面（published 端口全显式 127.0.0.1）+ 运行态双核验：
#   ① loopback 探针：127.0.0.1:18100 本机可达且监听面无非 loopback 绑定；
#   ② 五容器健康门：docker compose ps 全部 running/healthy（compose ps 路径，
#      端口探针不能替代容器健康）。
# 漂移同样并入口径：任何一段失败 → 本脚本 exit 1（每日 drift timer 消费同脚本）。
HONCHO_DIR_LIVE="${KIDPAL_HONCHO_DIR:-/opt/honcho}"
HONCHO_FAIL=0
if [ ! -d "$HONCHO_DIR_LIVE" ]; then
  echo "DRIFT [honcho] $HONCHO_DIR_LIVE 不在世——记忆子系统栈未部署（K3-E1 消费位缺失）"
  HONCHO_FAIL=1
else
  if command -v ss >/dev/null 2>&1 && ss -tln 2>/dev/null | grep -q ':18100 '; then
    if ! ss -tln 2>/dev/null | grep ':18100 ' | grep -q '127.0.0.1:18100'; then
      echo "DRIFT [honcho] 18100 存在非 127.0.0.1 监听——api 暴露公网（出网红线失守）"
      HONCHO_FAIL=1
    fi
  fi
  if command -v curl >/dev/null 2>&1; then
    if ! curl -sS -m 5 -o /dev/null http://127.0.0.1:18100/ 2>/dev/null; then
      echo "DRIFT [honcho] 127.0.0.1:18100 loopback 探针失败——api 未就绪"
      HONCHO_FAIL=1
    fi
  fi
  if command -v docker >/dev/null 2>&1; then
    HONCHO_PS="$(docker compose --project-directory "$HONCHO_DIR_LIVE" ps --format '{{.Service}} {{.State}}' 2>/dev/null || true)"
    HONCHO_TOTAL="$(printf '%s\n' "$HONCHO_PS" | grep -c . || true)"
    HONCHO_BAD="$(printf '%s\n' "$HONCHO_PS" | grep -cv 'running\|healthy' || true)"
    if [ "${HONCHO_TOTAL:-0}" -ne 5 ]; then
      echo "DRIFT [honcho] 五容器健康门不满足：compose ps 计数 ${HONCHO_TOTAL:-0}/5"
      HONCHO_FAIL=1
    fi
    if [ "${HONCHO_BAD:-0}" -ne 0 ]; then
      echo "DRIFT [honcho] 有容器非 running/healthy："
      printf '%s\n' "$HONCHO_PS" | grep -v 'running\|healthy' || true
      HONCHO_FAIL=1
    fi
  else
    echo "DRIFT [honcho] docker 不在位——五容器健康门不可核"
    HONCHO_FAIL=1
  fi
fi
[ "$HONCHO_FAIL" -ne 0 ] && VERIFY_RC=1

# ── Honcho backfill 迁移工具核验段（261022-m5-k4 / K4-E6；261013 纪律）──
# 两工具逐件 md5 比对已由上方 manifest 驱动段覆盖（entries dst =
# /opt/honcho/backfill/*）；本段核消费位目录在世——栈已部署而迁移工具
# 消费位缺位 = drift（执行面 = human ECS 轮 K4-E6）。
BACKFILL_DIR_LIVE="${KIDPAL_HONCHO_DIR:-/opt/honcho}/backfill"
if [ -d "${KIDPAL_HONCHO_DIR:-/opt/honcho}" ] && [ ! -d "$BACKFILL_DIR_LIVE" ]; then
  echo "DRIFT [honcho-backfill] $BACKFILL_DIR_LIVE 不在世——backfill 迁移工具消费位缺失（K4-E6；manifest 已登记两工具）"
  VERIFY_RC=1
fi

# ── engine-patch 机械断言段（261211-deploy-observability-batch / ARQ-260907）──
# 挂载在位 / 单文件字节一致 / edge-tts 遮蔽 / 标记行三态，全部由 engine_patch_check.py
# 现推 compose 后核验（期望挂载集只从 compose 推出，不另抄清单）。判红只影响 VERIFY_RC
# （与 Honcho 段同款接法）。**本段不做任何网络合成调用**：TTS 可用性归独立 timer
# （kidpal-tts-probe），漂移核验（live 与仓库是否一致）不被外部网络抖动误拦。
# 脱困口 = deploy.sh --first-run（README「核验方式」节写明）。
ENGINE_CHECK="$REPO_ROOT/server/deploy/engine_patch_check.py"
if [ -f "$ENGINE_CHECK" ]; then
  ENGINE_ARGS=""
  if [ "$NO_ALERTS" -eq 1 ]; then
    ENGINE_ARGS="--no-alerts"
  fi
  if ! "$PY" "$ENGINE_CHECK" --alerts-dir "$ALERTS_DIR" $ENGINE_ARGS; then
    echo "DRIFT [engine-patch] 机械断言判红（见上）；脱困口 = bash server/deploy/deploy.sh --first-run"
    VERIFY_RC=1
  fi
fi

# ── QQ 插件 ask_user 提问补丁核验段（261213-qqbot-ask-user-question-patch）──
# 第三方 QQ 插件的部署副本 dist/index.cjs 不在清单里（非仓内源、落点目录名带哈希），
# 它的在世与补丁完整性由 qqbot_patch_check.py 漂移核验承载：插件缺失 / 定位歧义 /
# 版本变化 / 补丁丢失 / 文件被别的改动改过都判漂移。判红只影响 VERIFY_RC（与上方
# Honcho / engine-patch 段同款接法）；部署前调用透传 --no-alerts，不写状态件。
# 发现漂移的处置 = 先跑 apply 的 --dry-run 预检，按输出决定重打或回滚。
QQBOT_PATCH_CHECK="$REPO_ROOT/server/deploy/261213-qqbot-ask-user-question-patch/qqbot_patch_check.py"
if [ -f "$QQBOT_PATCH_CHECK" ]; then
  QQBOT_PATCH_STATE="$ALERTS_DIR/qqbot-plugin-patch.json"
  QQBOT_PATCH_ARGS=""
  if [ "$NO_ALERTS" -eq 1 ]; then
    QQBOT_PATCH_ARGS="--no-alerts"
  fi
  if ! "$PY" "$QQBOT_PATCH_CHECK" --state-file "$QQBOT_PATCH_STATE" $QQBOT_PATCH_ARGS; then
    echo "DRIFT [qqbot-patch] QQ 插件 ask_user 提问补丁核验判红（见上）；先跑 apply 的 --dry-run 预检"
    VERIFY_RC=1
  fi
fi

exit "$VERIFY_RC"
