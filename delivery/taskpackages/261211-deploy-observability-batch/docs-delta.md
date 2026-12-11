# docs-delta · 261211-deploy-observability-batch

> integrator 收口制品（2026-12-11）。声明本包实现面 / 需求面 / 契约面 / 架构面的文档漂移与同步落点。**本包实现面 docs-sync 责任 = integrator**；spec 面（`docs/requirements.md` / `docs/architecture.md`）本包零改动。

## ① 本包实现面改动（changeManifest 内，server/deploy 运维面）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `server/deploy/engine_patch_check.py` | 新增（engine-patch 机械断言） | README「核验方式」节改述为机械核验 |
| `server/deploy/tts_probe.py` | 新增（容器内 edge-tts 合成探针） | README 探针 timer 段 + ecs-bootstrap 安装步 |
| `server/deploy/kidpal-tts-probe.service` / `.timer` | 新增（独立 6h :41 探针 unit） | manifest 两条 unit 登记 + ecs-bootstrap |
| `server/deploy/openclaw-patch/ops_alert_gate.py` | 新增（告警闸） | README 告警通知闸段 |
| `server/deploy/openclaw-patch/triggers/ops-alert.trigger.js` | 新增（cron trigger 薄壳） | manifest `cron_jobs` 作业条目 |
| `server/deploy/verify-deploy.sh` | 修改（尾部接 engine-patch 段） | README 三个时机 + 脱困口 |
| `server/deploy/deploy.sh` | 修改（timer 重载泛化两 unit） | README / ecs-bootstrap |
| `server/deploy/manifest.yaml` | 修改（+两 unit +告警作业） | 自描述 |
| `server/deploy/README.md` | 修改（核验方式改述） | 本体即 docRef |
| `server/deploy/ecs-bootstrap.md` | 修改（+新 timer 安装步） | 本体即 docRef |
| `server/tests/test_deploy_observability_units.py` | 新增（单测 18 条） | 测试面 |
| `server/acceptance/test_deploy_observability_batch.acceptance.py` | 新增（冻结件 DOB-A1..A12） | 测试面 |
| `delivery/workstreams/tech-debt-reduction/progress.md` | append（W2 项 9 包一交付段） | 本包簿记 |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | append 注（W2 项 9 行） | 本包簿记 |
| `docs/debt/tech/{TECH-261023,ARQ-260907,TECH-261012}.md` | append「仓内已交付」段（status 维持 deferred） | debt 账本正文 |
| `docs/debt/tech/INDEX.md` | 渲染再生（status 未变 → 未变） | debt 生成件 |

## ② 需求面 `32adb759` = spine 顺序 2 独立提交，**不计入本包 changeManifest**

- commit `32adb759`（`feat(requirement): NFR-SEC-2 增补第⑥条出网路径（v1.74）`）改动 `docs/requirements.md`（+ `delivery/intake/261211-deploy-observability-batch.md` 的 spine 回填）。
- **归属声明**：该提交属 spine（`delivery/intake/261211-deploy-observability-batch.md`）的**需求面**、`/requirement-change` 档 1 流程产物（顺序 2），与包二 `261211-dashscope-tts-backup` 的备份 TTS 出网路径是否被记录相关；**不是本包 `261211-deploy-observability-batch` 的 changeManifest 成员**，不计入本包实现 diff，不还原。
- 本包 story / changeManifestNotes 已明示「需求 / 架构 / 契约文本本包零改动」；本包实现面与 `32adb759` 的 docs/requirements.md 改动无耦合，仅因同处 `dev/pod-m2` 分支、在 base ref `395d2c69` 之后落盘而在 diff 中并存。

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- 设备下行仍为引擎既有 Opus 音频帧、wire 零新形状；TTS provider 选择是引擎内部配置（`selected_module.TTS`），不在 `docs/contracts/**` 任一节；新增 `tts-probe.json` / `engine-patch.json` / `ops-alert-state.json` 告警状态件与既有 `deploy-drift.json` / `schedule-parse-error.json` 同族，是运维内部机器可读件、无固件或跨系统消费者。
- 不派 `architect-reviewer` 四分类（无「疑似触契约」点，plan §0 已裁定）。`docs/contracts/**` 零 diff。

## ④ 架构面零改动（文档批另走 /arch-change）

- `docs/architecture.md` 零 diff。按 spine facePlan **顺序 4**，§1.2 外部依赖表（TTS 备份）/ §3.3 假设表（换 provider 的配置级路径）/ §5.3.3 运维面（部署后核验三件改述为机械核验 + 探针 timer + 切换手册）/ §8.1 风险 1（标记行机械锚真正落地）在两包合并后由主线程另走 `/arch-change` 轻判档，同批建议一份 ADR。本包不触。
- `.claude/**` 零 diff；`docs/requirements.md` 本包零改动（其 diff 全归 `32adb759` 需求面，见 ②）。

## 结论

本包 docs-sync 仅涉 `server/deploy` 运维面（README / bootstrap / manifest 自述）与 tech-debt-reduction workstream 簿记 + debt 正文 append；契约 / 架构 / 需求文本本包零改动。docs-sync 闸（`docs-sync` gate）scoped r1 绿、final r2 见 `verifier-evidence/rounds/r2.json`。