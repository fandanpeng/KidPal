---
id: ARQ-260907-engine-deploy-patch-drift
title: 引擎部署副本代码补丁（engine-patch）的漂移治理缺机械门：镜像更新即丢补丁或补丁语义漂移，当前只靠 compose bind-mount 在位 + 启动标记行人工核验
domain: tech
status: closed
severity: SHOULD
owner: dev-loop（运维面）
trigger: 下次动 server/deploy 部署面 / 引擎镜像升级前
opened: 2026-09-07
closed: 2026-12-12
closedBy: 261212-deploy-observability-live-fix
paths: []
source: "260907-g-relay-fix（review-packet Findings #1 + docs-delta §C，2026-09-07）"
---

**证据**（260907-g-relay-fix 收口，2026-09-07）：G 包 live relay 缺陷修复引入本仓首例部署副本代码补丁（human 批准，pod-events decision `engine-patch-approval` 事件 `37469170`）——`server/deploy/engine-patch/` 的 `connection.py`（0.9.6 部署副本）+ `kidpal_display_strip.py` 经 `docker-compose.yml` bind-mount 覆盖官方镜像内 `core/`。**风险面**：① 官方镜像 `server_latest` 拉新重建后，镜像内 `core/connection.py` 上游演进，宿主部署副本可能与新版引擎内部 API 不匹配（标记行仍在但行为异常，属语义漂移）；② 卷映射被改动或部署副本文件缺失时容器静默回退原生 `connection.py`，fence 剥离与 relay 链整体失效，唯一机械报警锚 = 启动标记行 `kidpal display-strip patch active`（每次设备建连打一行）不再出现——无 cron 式自动核验、无部署期断言。**缓释现状**：核验方式与漂移告警语义已写入 `server/deploy/README.md`「引擎部署副本补丁」节（`docker logs … | grep` 标记行 + `docker inspect` 核对 Mounts），每次部署/重启后人工执行。**建议改动**（候选，交 review，不自批）：① 部署期断言脚本（`cert-warn-expiry.sh` 先例）挂 cron/systemd 定期核标记行 + Mounts 在位，缺失即告警；② 镜像升级 checklist 步骤（升级前核对上游 `core/` diff 与部署副本基线）；③ 长期评估把 fence 剥离上收为引擎上游 PR 或 front 单点（消部署副本形态）。**riskTier: medium**（静默回退 = live 缺陷整体回归）。owner=dev-loop（运维面）。

---

**2026-12-11 包一仓内已交付（append）**：`261211-deploy-observability-batch` 落地候选①——新增 `server/deploy/engine_patch_check.py` 机械断言（期望挂载集只从 `docker-compose.yml` 现推、不另抄清单；四项核验：挂载在位 / 单文件容器内 md5 == 宿主源（排除旧 inode 假绿）/ edge-tts 版本与 `__file__` 遮蔽 / 标记行三态判定——有标记绿、无标记且超宽限期建连红、无标记无建连不判、`persistent-session patch INACTIVE` 确定性红），由 `verify-deploy.sh` 尾部 engine-patch 段接入（部署前拒铺 + 部署后自检 + 每日 drift timer 三个时机共用），判红置 `VERIFY_RC=1`，脱困口 `deploy.sh --first-run`（README 写明）。当日人工核验已升为机械核验。**status 维持 `deferred`、不填 closedBy**——live 门只认 live 证据：DOB-L2 `verify-deploy.sh` 退出 0 且 engine-patch 段挂载全在位落 `live-evidence.md` 后，由主线程翻 closed。候选②（镜像升级 checklist 上游 diff）与候选③（上收上游/ front 单点）仍待评估。

**2026-12-12 live 结项（append）**：机械门的 live 默认形态证据已落。
- 2026-12-12 07:25 以 deploy-clone @ 78734b21 执行 `deploy.sh --first-run`；部署后自检 engine-patch 段 `OK engine-patch: 挂载全在位、字节一致、edge-tts 7.3.1、标记行在场` / `{"status":"ok","drift_count":0}`。
- 创建 `kidpal-ops-alert` cron 后无 env 跑 `verify-deploy.sh` → `VERIFY_RC=0`、`{"drift_count":0}`、engine-patch OK（默认调用形态，无 `KIDPAL_COMPOSE_FILE`/`KIDPAL_DEPLOY_DIR` 覆盖）。
- 每日 `kidpal-deploy-drift.timer` 下一跳 2026-12-13 04:17（04:17 的 pre-fix 运行因旧脚本默认路径假红 failed，已在修复部署后闭合）。
- 残余：候选②（镜像升级前上游 `core/` diff checklist）与候选③（上收上游 / front 单点）仍待评估；镜像升级后的**语义**漂移风险不因本门消失（标记行仍在但行为异常需人工判）。机械缺失面已闭合，本条 closed，closedBy = `261212-deploy-observability-live-fix`（机制 = `261211-deploy-observability-batch`）。
