#!/usr/bin/env bash
# deploy.sh — KidPal ECS 部署入口（manifest 驱动，单一写者）
# 261013-gov-review-deploy-single-source-loop 落地件（PROPOSAL T2）。
#
# 在 ECS deploy clone（/opt/kidpal/deploy-clone，见 ecs-bootstrap.md）内执行：
#   git fetch + checkout 指定 ref → 按 manifest 铺 owner=deploy.sh 条目 →
#   按变更集决定重启面（front / engine 分开判，引擎重启 = 设备全断，谨慎）→
#   引擎面有变更时跑 apply-xiaozhi-overlay.sh 渲染 → 落 .deployed-commit 戳 →
#   自动跑 verify-deploy.sh 自检。
#
# 用法：
#   bash server/deploy/deploy.sh [--ref REF] [--dry-run] [--first-run]
#     --ref REF     部署到的 git ref（默认 origin/main）
#     --dry-run    只读预览：只 fetch、不 checkout、不建工作树、不写任何文件；铺放清单与
#                  各条目源内容一律从目标提交（git show）读取，报告将要铺放/重启的面，
#                  部署克隆的 HEAD 保持不动
#     --first-run  首次对账铺放：跳过「部署前漂移拦截」（首铺按定义必有漂移——
#                  2026-10-13 基线 = PROPOSAL §2 实测的 6 处漂移 + 2 处配置缺位）；
#                  铺完后的 verify 自检仍须绿
#
# 设计约束（PROPOSAL 冻结面）：
#   - secrets 豁免：secrets.env 仅 ECS，manifest 不含、本脚本不碰；
#   - owner=overlay 条目本脚本不铺（单一写者——overlay 渲染面由
#     apply-xiaozhi-overlay.sh 负责，本脚本在引擎面变更时调用它）；
#   - live 紧急热修允许存在，但部署前 verify 拦截未回流漂移（fail-loud）。
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "ERROR: 不在 git clone 内运行（deploy clone = /opt/kidpal/deploy-clone，见 ecs-bootstrap.md）" >&2
  exit 2
}
cd "$REPO_ROOT"
MANIFEST="$REPO_ROOT/server/deploy/manifest.yaml"
[ -f "$MANIFEST" ] || { echo "ERROR: manifest 不存在：$MANIFEST" >&2; exit 2; }

if [ -x /opt/kidpal/venv/bin/python3 ]; then
  PY=/opt/kidpal/venv/bin/python3
else
  PY=python3
fi

# 戳文件路径单源：env KIDPAL_DEPLOYED_COMMIT 覆盖，未设时 /opt/kidpal/.deployed-commit。
# 第 0 步（读已部署提交）与第 5 步（落戳）共用；导出给 verify-deploy.sh 读取同一路径（261212）。
STAMP="${KIDPAL_DEPLOYED_COMMIT:-/opt/kidpal/.deployed-commit}"
export KIDPAL_DEPLOYED_COMMIT="$STAMP"

REF="origin/main"
DRY_RUN=0
FIRST_RUN=0
while [ $# -gt 0 ]; do
  case "$1" in
    --ref)       REF="$2"; shift 2 ;;
    --dry-run)   DRY_RUN=1; shift ;;
    --first-run) FIRST_RUN=1; shift ;;
    *) echo "ERROR: 未知参数 $1" >&2; exit 2 ;;
  esac
done

# ── 0. 部署前漂移拦截（fail-loud；--first-run 跳过：首铺对账基线；
#      --dry-run 也跳过——预览不该被漂移拦死，真部署才拦）。
#      261212：核验基准 = 戳记录的已部署提交（不依赖克隆 HEAD）。戳缺失或不可解析时
#      直接报错、不回落到 HEAD；HEAD 与戳不一致只提示、不拦截。──
if [ "$FIRST_RUN" -ne 1 ] && [ "$DRY_RUN" -ne 1 ]; then
  if [ ! -f "$STAMP" ]; then
    echo "ERROR: 部署戳 $STAMP 不存在——无法确定已部署提交，拒绝在未知基线上部署。" >&2
    echo "（确属首次对账铺放请用 --first-run；否则先恢复戳记录——见 /opt/kidpal/deploy-backups/。）" >&2
    exit 2
  fi
  STAMP_COMMIT="$(sed -n 's/^commit=//p' "$STAMP" | head -n 1)"
  if [ -z "$STAMP_COMMIT" ] || ! git rev-parse --verify "${STAMP_COMMIT}^{commit}" >/dev/null 2>&1; then
    echo "ERROR: 部署戳 $STAMP 中的提交无法解析（commit=${STAMP_COMMIT:-<空>}）——拒绝回落到 HEAD。" >&2
    echo "（确属首次对账铺放请用 --first-run；否则先恢复戳记录。）" >&2
    exit 2
  fi
  STAMP_COMMIT="$(git rev-parse --verify "${STAMP_COMMIT}^{commit}")"
  HEAD_COMMIT="$(git rev-parse HEAD 2>/dev/null || true)"
  if [ -n "$HEAD_COMMIT" ] && [ "$HEAD_COMMIT" != "$STAMP_COMMIT" ]; then
    echo "提示：部署克隆 HEAD=$HEAD_COMMIT 与戳记录 commit=$STAMP_COMMIT 不一致；核验以戳记录的已部署提交为基准继续。"
  fi
  echo "== 部署前漂移核验 =="
  if ! bash server/deploy/verify-deploy.sh --no-alerts --base "$STAMP_COMMIT"; then
    echo "REFUSE: 上面清单显示 live 与仓库漂移。核验基准是上次已部署的提交（戳记录），不是克隆 HEAD。" >&2
    echo "首选处置：把 live 热修回流仓，或按 manifest 对账 live，再部署。" >&2
    echo "（--first-run 会跳过这道核验，仅用于首次对账铺放；漂移详情已由 verify 输出。）" >&2
    exit 1
  fi
fi

# ── 1. 取代码（空跑只读：只 fetch 不 checkout，目标提交用 rev-parse 解析）──
echo "== git fetch + checkout $REF =="
git fetch origin
if [ "$DRY_RUN" -eq 1 ]; then
  COMMIT="$(git rev-parse --verify "${REF}^{commit}" 2>/dev/null)" || {
    echo "ERROR: 无法解析 --ref $REF 为提交（git rev-parse --verify ${REF}^{commit} 失败）；HEAD 保持不变。" >&2
    exit 2
  }
  echo "dry-run：目标提交 $COMMIT；部署克隆 HEAD 保持 $(git rev-parse HEAD) 不变（不 checkout）。"
else
  git checkout "$REF"
  COMMIT="$(git rev-parse HEAD)"
  echo "deploying commit $COMMIT"
fi

# ── 2. 按 manifest 铺放（owner=deploy.sh）+ 收集重启面 ──
# 备份策略：铺放前把旧 live 快照进 /opt/kidpal/deploy-backups/<commit-ts>/，
# 替代历史手工 .bak 习惯；回滚 = 从快照目录拷回 + 按重启面重启。
BACKUP_DIR="/opt/kidpal/deploy-backups/$(date +%Y%m%d-%H%M%S)"

if [ "$DRY_RUN" -eq 1 ]; then
  # 空跑只读：铺放清单从目标提交读取（git show），不读工作树 manifest。
  PLAN="$("$PY" -c '
import json, sys, yaml
manifest = yaml.safe_load(sys.stdin.read())
plan = []
for e in manifest.get("entries", []):
    if e.get("owner") != "deploy.sh" or not e.get("src"):
        continue
    plan.append({"src": e["src"], "dst": e["dst"], "restart": e.get("restart", "none")})
print(json.dumps(plan))
' < <(git show "$COMMIT:server/deploy/manifest.yaml"))"
else
  PLAN="$("$PY" - "$MANIFEST" <<'PYEOF'
import json, sys
import yaml
manifest = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
plan = []
for e in manifest.get("entries", []):
    if e.get("owner") != "deploy.sh" or not e.get("src"):
        continue
    plan.append({"src": e["src"], "dst": e["dst"], "restart": e.get("restart", "none")})
print(json.dumps(plan))
PYEOF
)"
fi

echo "== 铺放清单（manifest owner=deploy.sh，共 $(echo "$PLAN" | "$PY" -c 'import json,sys;print(len(json.load(sys.stdin)))') 条）=="
CHANGED_ANY=0
CHANGED_FRONT=0
CHANGED_ENGINE=0
CHANGED_LIST=""

while IFS= read -r line; do
  SRC_REL="$(echo "$line" | cut -f1)"
  DST="$(echo "$line" | cut -f2)"
  RESTART="$(echo "$line" | cut -f3)"
  SRC="$REPO_ROOT/$SRC_REL"

  if [ "$DRY_RUN" -eq 1 ]; then
    # 空跑只读：源内容从目标提交读取（git show），不 checkout、不建 worktree、不写文件。
    git cat-file -e "$COMMIT:$SRC_REL" 2>/dev/null || {
      echo "ERROR: 目标提交 $COMMIT 缺少源文件 $SRC_REL（无法预览该条目）" >&2
      exit 2
    }
    # 行尾归一比对：一致则跳过（md5 判同与 verify-deploy.sh 同口径，输入字节 = 目标提交内容）
    SAME="$(git show "$COMMIT:$SRC_REL" | "$PY" -c "
import hashlib,sys
def m(b):
    return hashlib.md5(b.replace(b'\r\n',b'\n')).hexdigest()
import os
d='$DST'
print('same' if os.path.exists(d) and m(sys.stdin.buffer.read())==m(open(d,'rb').read()) else 'diff')
")"
  else
    [ -f "$SRC" ] || { echo "ERROR: 仓内源缺失 $SRC" >&2; exit 2; }

    # 行尾归一比对：一致则跳过（md5 判同与 verify-deploy.sh 同口径）
    SAME="$("$PY" -c "
import hashlib,sys
def m(p):
    return hashlib.md5(open(p,'rb').read().replace(b'\r\n',b'\n')).hexdigest()
import os
d='$DST'
print('same' if os.path.exists(d) and m('$SRC')==m(d) else 'diff')
")"
  fi
  if [ "$SAME" = "same" ]; then
    continue
  fi
  CHANGED_ANY=1
  CHANGED_LIST="$CHANGED_LIST$SRC_REL -> $DST"$'\n'
  case "$RESTART" in
    front)  CHANGED_FRONT=1 ;;
    engine) CHANGED_ENGINE=1 ;;
  esac
  echo "  $SRC_REL -> $DST  [restart:$RESTART]"
  if [ "$DRY_RUN" -eq 0 ]; then
    mkdir -p "$BACKUP_DIR$(dirname "$DST")"
    if [ -f "$DST" ]; then cp "$DST" "$BACKUP_DIR$DST"; fi
    mkdir -p "$(dirname "$DST")"
    cp "$SRC" "$DST"
  fi
done < <(echo "$PLAN" | "$PY" -c '
import json, sys
for e in json.load(sys.stdin):
    print("\t".join((e["src"], e["dst"], e["restart"])))
')

if [ "$CHANGED_ANY" -eq 0 ]; then
  echo "无变更条目（live 已与 $COMMIT 一致）。"
fi

# ── 2b. 积分运行态目录（261104-k1-points-ledger-core；arch §5.3.2 权威布局）──
# state = /opt/kidpal/points/state.json（env KIDPAL_POINTS_STATE 单源覆盖口，未设时
# 代码缺省即本路径）；锁 = 同目录 `.lock`（写入临界区的进程间文件锁，常驻不删）。
# 运行态数据**不入清单**（runtime data，与 OpenClaw 运行态同纪律）；目录在此幂等铺放
# （代码侧 _write_state 亦 os.makedirs 兜底，本步只让布局显式可见）。
# 迁移注记：K0 live 现状 /opt/kidpal/points.json —— env 名不动，由运维轮把
# KIDPAL_POINTS_STATE 改指 /opt/kidpal/points/state.json 并搬既有内容（一次性动作）。
if [ "$DRY_RUN" -eq 0 ]; then
  install -d -m 755 /opt/kidpal/points
fi

# systemd timer 单元铺放后需 reload（幂等）。判据 = 单元文件在 /etc/systemd/system/ 在位
# （原 list-unit-files 判据要等 bootstrap 手工安装 + reload 后才成立，新 timer 首铺不会被启用）。
# 泛化到 kidpal-deploy-drift 与 kidpal-tts-probe 两个 timer（261211-deploy-observability-batch）。
# 261212：enable --now 失败不再抑制 stderr / 不再 `|| true`——失败输出 WARN（含 timer 名与
# 捕获的 stderr），脚本继续（不因 timer 启用失败中止整次部署、不加重试）；成功路径不变。
if [ "$DRY_RUN" -eq 0 ]; then
  TIMER_DIR=/etc/systemd/system
  TIMER_PRESENT=0
  [ -f "$TIMER_DIR/kidpal-deploy-drift.timer" ] && TIMER_PRESENT=1
  [ -f "$TIMER_DIR/kidpal-tts-probe.timer" ] && TIMER_PRESENT=1
  if [ "$TIMER_PRESENT" -eq 1 ]; then
    systemctl daemon-reload
    for t in kidpal-deploy-drift.timer kidpal-tts-probe.timer; do
      [ -f "$TIMER_DIR/$t" ] || continue
      if ! out="$(systemctl enable --now "$t" 2>&1)"; then
        echo "WARN: systemctl enable --now $t 失败（部署继续，请手工启用并排查）：$out" >&2
      fi
    done
  fi
fi

# ── 3. 引擎面变更 → overlay 渲染（.config.yaml 是 overlay 的渲染产物）──
if [ "$CHANGED_ENGINE" -eq 1 ]; then
  echo "== 引擎面有变更：跑 apply-xiaozhi-overlay.sh 渲染 =="
  if [ "$DRY_RUN" -eq 0 ]; then
    bash /opt/kidpal/xiaozhi-esp32-server/deploy/apply-xiaozhi-overlay.sh
  fi
else
  echo "引擎面无变更——不跑 overlay、不重启引擎。"
fi

# ── 4. 重启（按变更集；dry-run 只报告）──
if [ "$CHANGED_FRONT" -eq 1 ]; then
  echo "== restart kidpal-front =="
  [ "$DRY_RUN" -eq 0 ] && systemctl restart kidpal-front
fi
if [ "$CHANGED_ENGINE" -eq 1 ]; then
  echo "== docker restart xiaozhi-esp32-server（设备将全断重连）=="
  [ "$DRY_RUN" -eq 0 ] && docker restart xiaozhi-esp32-server
fi

# ── 5. 落戳 + 自检 ──
if [ "$DRY_RUN" -eq 0 ]; then
  {
    echo "commit=$COMMIT"
    echo "deployed_at=$(date -Is)"
    echo "backup_dir=$BACKUP_DIR"
    printf '%s' "$CHANGED_LIST"
  } > "$STAMP"
  echo "== 部署后自检 =="
  bash server/deploy/verify-deploy.sh
  echo "DEPLOY OK @ $COMMIT（快照 $BACKUP_DIR）"
else
  echo "== dry-run 完成（未写未重启；部署克隆 HEAD 保持 $(git rev-parse HEAD) 不变）=="
  echo "预览基于目标提交 $COMMIT（$REF）。"
  [ "$CHANGED_ANY" -eq 1 ] && echo "将要变更的条目："$'\n'"$CHANGED_LIST"
fi
