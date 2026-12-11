# Review Packet · 261211-deploy-observability-batch

> rigor=lite · riskTier=medium · sourceType=planning-workstream · workstream=tech-debt-reduction（W2 项 9 包一）
> 包级 diff base ref = `395d2c69be515886edc9734d291652d3fef260b3`（= 点火时 HEAD，`dev/pod-m2`）。上游 = `docs/debt/tech/{TECH-261023-edge-tts-drm-single-point, ARQ-260907-engine-deploy-patch-drift, TECH-261012-edgetts-403-hotpatch}` + `delivery/intake/261211-deploy-observability-batch.md`（spine 顺序 1）。
> 本件 = closeout blocking 二人件之一；配 `docs-delta.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。
> **需求面归属声明**：分支上另有一独立提交 `32adb759`（`feat(requirement): NFR-SEC-2 增补第⑥条出网路径（v1.74）`，改 `docs/requirements.md`）属 spine **顺序 2 需求面**，**不是本包 changeManifest 成员、不计入本包实现 diff、不还原**（详见 `docs-delta.md §②`）。

## Change Size

- **Files changed**：
  - 实现面（`server/deploy/**`）：修改 5 件（`verify-deploy.sh` +36/−1、`deploy.sh` +17/−3、`manifest.yaml` +30、`README.md` +32/−3、`ecs-bootstrap.md` +9/−3）+ 新增 6 件（`engine_patch_check.py` 471 行、`tts_probe.py` 305 行、`kidpal-tts-probe.service` 11 行、`.timer` 9 行、`openclaw-patch/ops_alert_gate.py` 209 行、`openclaw-patch/triggers/ops-alert.trigger.js` 17 行）。
  - 测试面：新增 `server/tests/test_deploy_observability_units.py`（453 行，18 单测）+ `server/acceptance/test_deploy_observability_batch.acceptance.py`（891 行，DOB-A1..A12）。
  - docs-sync 簿记面：`delivery/workstreams/tech-debt-reduction/{progress.md,task_plan.md}`（append）、三条 debt 正文 append（`docs/debt/tech/{TECH-261023,ARQ-260907,TECH-261012}.md`）、`docs/debt/tech/INDEX.md`（渲染再生，status 未变→未变）、`delivery/taskpackages/current/` 投影（taskpackage/input-brief/verdict）。
- **Net diff**：tracked `server/deploy` = `113 insertions(+) / 11 deletions(−)`；新增实现/测试 = 2366 行；docs-sync append 面为簿记。
- **Scope**：server-only 部署运维面（核验脚本 + systemd timer + 告警闸 + shell/manifest/README 接线）。**零 firmware / 零契约 / 零架构 / 零 wire / 零需求文本（需求面 `32adb759` 另计、非本包）**。
- **Split recommendation**：不拆。单一 owning 面（`server/deploy/**`），一轮可收；Lite ②单包 / medium 判档（plan §0 architect 比例化 review + human 全权委托）。

## Verification Evidence

- **Structural gates（final r2，全绿 `observedGateExit=0`，见 `verifier-evidence/rounds/r2.json`）**：
  - `firmware-build` PASS —— 真编译（venv + idf_run.py，esp32s3）。**注**：本包固件面零 diff，此闸为 final 相位恒跑结构闸。
  - `contract-lint` PASS —— 唯一告警为既有历史断链（`260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md`，与本包无关）。
- **Acceptance / unit（final r2，`--scope-file` 影响面圈定）**：
  - 冻结件 `test_deploy_observability_batch.acceptance.py` DOB-A1..A12 **12/12 绿**（acceptance gate：20 件 serverAcceptanceFiles 求交圈定、327 passed / 9 deselected / 34 subtests passed）。
  - 新单测 `test_deploy_observability_units.py` 18 passed（假 `docker` 可执行子进程真跑，断言真实退出码与输出）；unit gate：370 passed / 9 deselected / 36 subtests passed。
  - 回归种子（`test_261022_honcho_memory` / `test_261031_openclaw_cron_trigger_gating` / `test_261010_engine_decision21_overlay_persist` / `test_261022_m5_k1_prompt_carrier_migration`）均在圈定清单内、全绿。scope 圈定依据见 `test-scope-final.txt`：detect_changes(project=C-AI-KidPal-pod-m2, since 395d2c69) changed_files=20、seed_symbols=0（standalone 脚本无代码调用边）→ 映射测试由内容读取面（grep 读部署脚本/manifest/unit 的 20 件验收）+ 新测试本体 + seed 合成；per-Pod 索引在册可用，属合法降级圈定（非「图不可用」）。**全量 server/acceptance 离线基线 555 passed / 9 deselected / 45 subtests passed**（冻结前 543 + 12 DOB，零新增红）为人工触发位，不在 final 默认跑全仓。
- **Security gate**：`securityReviewRequired=false` → skipped-pass。人工核：无 secret / 无权限提升面；`ops_alert_gate.py` 纯只读消费 + 原子写 state；`tts_probe`/`engine_patch_check` 经 `docker exec` 只跑容器内既定程序、无外部网络合成进部署核验。
- **Mutation check**：skipped（`mutationSkipReason`：无 DB/落库/事件存储；shell/python 运维脚本无变异算子面，行为断言由假 docker 子进程真跑承载）。
- **Docs sync**：PASS（`docs-delta.md` 逐条）——README 核验方式改述、ecs-bootstrap 新 timer 安装步、manifest 两条 unit + 告警作业登记；两 workstream 簿记；三条 debt 正文 append（status 维持 deferred、不翻 closed）；debt INDEX 机械再生（status 未变→未变）。契约 / 架构 / 需求文本本包零改动。
- **Verifier fact**：scoped `verifier-evidence/rounds/r1.json`（`ok:true`，observedGateExit=0）+ final `verifier-evidence/rounds/r2.json`（`ok:true`，observedGateExit=0）；`verifier-evidence-check.mjs --phase final --round 2 --invocation-id f3358af5-…` → `factOk:true`。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 无 `minimal:` 标记命中（grep 实现/测试面零命中） | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| — | — | — | 无 BLOCKING / 无 SHOULD / 无 NIT 命中（gate 全绿 + 五轴语义 review 无缺陷） | — | — |

> **Builder 申报的 md5sum 依赖风险**（非 finding，入 Residual Risk 追踪）：`engine_patch_check.py` 的「单文件容器内字节一致」核验依赖引擎容器内存在 `md5sum`（`docker exec <c> md5sum <dest>`）。若未来镜像瘦身去掉 coreutils，该校验返回非零 → 记为 `kind=digest` finding → 判红置 `VERIFY_RC=1`（**fail-loud，非静默**），由运维轮暴露并处理；当前引擎镜像为 Python Debian 基底、`md5sum` 在位（live 只读实测先例）。

## Five-Axis Review

1. **Correctness**：
   - `engine_patch_check.py` 期望挂载集**只从 `docker-compose.yml` 现推**（`services.<c>.volumes` 中以 `./engine-patch/` 开头的条目；service 名 = 容器名 `xiaozhi-esp32-server`，compose `container_name` 同名已核），不另抄清单——备份 provider 等后续新增挂载自动覆盖。四项核验逐条落地：挂载在位（Source/Destination 归一比对）/ 单文件容器内 md5 == 宿主源（排除旧 inode 假绿）/ edge-tts 版本从 `edge_tts-<版本>.dist-info` 现推 + `__file__` 落在遮蔽 site-packages（compose 实有 `/usr/local/lib/python3.10/site-packages/edge_tts` + `edge_tts-7.3.1.dist-info` 两条，推导命中）/ 标记行三态（有标记绿 / 无标记且超宽限期建连红 / 无标记无建连不判 / `persistent-session patch INACTIVE` 确定性红）。退出码 0/1/2 语义清晰，`--no-alerts` 透传不写状态件。
   - `tts_probe.py` 容器内经 `docker exec` 调 `edge_tts.Communicate().stream()`（只有容器内才解析到被遮蔽 7.3.1、走与引擎相同网络路径），green/red/unknown 三态、连续 3 次 unknown 升级 red（计数从上一份状态件读）、容错解析单行 JSON。
   - `ops_alert_gate.py` 读 `deploy-drift.json` + `tts-probe.json`，逐 finding/探针内容指纹去重，`notified` 集合语义正确（恢复清空、再现重推；确认前不重复）；纯函数 `compute` 可单测。
   - `deploy.sh` timer 泛化：判据从 `list-unit-files` 改为 `/etc/systemd/system/` 单元文件在位（首铺即生效），两类 timer 各自 daemon-reload + enable。`verify-deploy.sh` 尾部 engine-patch 段与 Honcho 段同款接法（非零置 `VERIFY_RC=1`），`want_schedule_minutes` 泛化原硬编码 `every_min==15` 使每小时（`every 60m`）作业也能核验不假报。
2. **Test quality**：DOB-A1..A12 方向独立不互替（A1 接入/RC/透传、A2 防并回网络合成的 must-stay-green、A3 manifest 两 unit 登记、A4 timer 错开整点+Persistent+执行路径、A5 deploy.sh 泛化判据、A6 不硬编码挂载清单、A7 README 改述+上游 diff 提示、A8 bootstrap 安装步、A9 告警去重、A10 trigger 在场+作业登记、A11 探针独立状态件不碰 deploy-drift、A12 标记行三态）；单测用假 docker 真跑子进程断言真实退出码/输出（沿 `test_cron_triggers_units.py` 先例），含隔离性（A11：探针不碰 deploy-drift.json、探针红不影响 verify 退出码）。红基线 11 failed / 1 passed（A2 must-stay-green）→ 绿 12 passed，零 collection error。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff（NO_CONTRACT_CHANGE：设备下行仍引擎既有 Opus 帧、wire 零新形状；TTS provider 选择是引擎内部配置；告警状态件与既有 `deploy-drift.json` 同族无固件/跨系统消费者）；`docs/architecture.md` 零 diff（文档批另走 spine 顺序 4 `/arch-change`）；`docs/requirements.md` 本包零改动（其 diff 全归需求面 `32adb759`）。无 events/tools/shared-types 漂移。
4. **Operability/security**：三处状态件写均 `tmp + fsync + os.replace` 原子；脚本异常一律 exit 2 fail-loud（不静默假绿）；探针独立 timer + 独立 `tts-probe.json`，**刻意不进 `verify-deploy.sh`/不写 `deploy-drift.json`**——部署前漂移 REFUSE 不被外部网络抖动误拦；engine-patch 判红脱困口 = `deploy.sh --first-run`（README 写明）。`--no-alerts` 在部署前核验透传避免部署前抖动写状态件。`ops-alert.trigger.js` 薄壳仅透传 `{fire,message,state}`，fire:false 不起 agent 回合（省 token）。
5. **Maintainability/simplicity**：三个独立 ECS-resident 脚本各自内联 `_atomic_write`（无共享 import 面，耦合成本高于重复成本，沿 `schedule_health_gate.py` 先例，非重复实现债）；`verify-deploy.sh` 只加尾部一段、`want_schedule_minutes` 是单点泛化；deletion test：删探针 → 回到「发现靠孩子卡思考页」盲区；删 engine-patch 段 → 回到人工核验；两者均非空壳。无过早抽象、无本地类型绕过 contracts。

## 未覆盖面申报

| 面 / 条目 | 设计性质 | 现状 | 去向 |
|---|---|---|---|
| DOB-A1..A12（engine-patch 断言 / 探针 / 告警闸 / 接线） | offline 源锚 + 假 docker 真跑 | 冻结件 12/12 绿、单测 18 passed | 已覆盖，无缺口 |
| DOB-L1 手动探针 green（edge 7.3.1） | live（offline 不可机判） | 未跑（非 blocking 本包合并） | 主线程运维轮 |
| DOB-L2 `verify-deploy.sh` 退出 0 且 engine-patch 段挂载全在位 | live | 未跑 | 主线程运维轮 |
| DOB-L3 `systemctl list-timers` 见探针下一跳 | live | 未跑 | 主线程运维轮 |
| DOB-L4 告警闸演练确认 QQ 通道可达 | live | 未跑 | 主线程运维轮 |
| 包二 `261211-dashscope-tts-backup`（备份 TTS 预接线 + 探针双目标 + 切换手册） | 独立实现包 | 未开发（依赖需求面 `32adb759` 已回填） | 串行 `/build-feature` |
| 架构文档批（§1.2/§3.3/§5.3.3/§8.1 + ADR） | 架构面 | 未做 | spine 顺序 4 `/arch-change`（两包合并后） |

> 零隐式缺口：offline 面全绿；live 面（DOB-L1..L4）与包二 / 架构批均显式申报并指向各自去向。

## Residual Risk

- **Builder 申报的 md5sum 依赖风险（known limitation）**：`engine_patch_check.py` 单文件字节一致核验依赖容器内 `md5sum`；镜像瘦身则该校验 fail-loud 判红（非静默），归运维轮处置。当前镜像 `md5sum` 在位。
- **Known limitation（live 盲区）**：DOB-L1..L4 全部 live 项 offline 不可机判 → 主线程运维轮（human 持板窗口，非 blocking 本包合并）；首铺需 `deploy.sh --first-run`（manifest 新增两 unit 在 live 尚无对应文件，否则部署前核验报缺失并拒绝）。
- **Known limitation（debt 不翻 closed）**：三条 debt 机制已仓内落地，但 live 证据未落 → status 维持 `deferred`、不填 closedBy；live 证据落 `live-evidence.md` 后由主线程翻 closed / 降级。live 门只认 live 证据。
- **`decisionCoverage` 中 `landsIn:dropped` 且 `reason` 以 `risk-accepted` 开头条目**：**none**（本包 `sourceType=planning-workstream`，decisionCoverage 不强制，无 dropped/risk-accepted 条目）。
- **回滚路径**：本包为 `dev/pod-m2` 上独立提交，回滚 = `git revert <本包 commit>`（仓内 diff 纯增量、可干净回退）；已部署 live 侧回滚 = ECS `deploy.sh` 重铺上一快照（`/opt/kidpal/deploy-backups/<ts>`）+ `systemctl disable --now kidpal-tts-probe.timer` + 删 `/opt/kidpal/alerts/{tts-probe,engine-patch}.json`；不 push、不 merge main（合并门 = supervisor 机械闸 + 前置升级闸放行后由 planner `merge-driver --pod` 本地合并）。
- **Follow-up recommended**：合并后主线程先部署包一（`deploy.sh --first-run`）→ 跑 DOB-L1..L4 → 证据落 `live-evidence.md` → 翻三条 debt；随后开发包二 `261211-dashscope-tts-backup`；两包合并后做架构文档批 `/arch-change`。
- **Human decision needed**：合并门无新增人工项（medium tier 走 supervisor 机械闸 + 前置升级闸；若 `all-mock` 启发式再次假阳升级 human，按 261206/261210 同型既有人工判通道处理）；live 运维轮归 human 持板窗口。