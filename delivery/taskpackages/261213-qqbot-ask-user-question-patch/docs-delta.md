# docs-delta · 261213-qqbot-ask-user-question-patch

> 变更：给 OpenClaw 托管的第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 的部署副本
> `dist/index.cjs` 打窄补丁（带 `channelData.askUser` 的工具类消息补发提问文字）+ 声明 / 应用 /
> 回滚 / 漂移核验工作台 + 部署清单与 `verify-deploy.sh` 接线。契约四分类 = `NO_CONTRACT_CHANGE`
> （零 wire、零契约、零固件；`docs/contracts/**` 零命中）。

## 一、随本包更新的文档（仓内，已落盘）

| 文档 | 改动 | 与实现一致性核对 |
|---|---|---|
| `server/deploy/README.md` | 新增「QQ 插件 ask_user 提问补丁」小节：是什么 / 入库什么不入库什么 / 怎么应用（预检 → 应用前手工 `node --check` → 正式应用 → 重启网关）/ 怎么核验 / 怎么回滚 / 插件升级后怎么办 | 与三脚本 CLI、退出码与状态件路径逐条对照一致；「应用前手工 `node --check`」一步对齐 planner 裁决——预检模式只做检查、不改写、不执行语法检查，故人须在应用前手工确认本机 `node` 能解析该打包文件 |
| `server/deploy/openclaw-patch/DEPLOY-RUNBOOK.md` §9 | 新增一条：升级 OpenClaw 或 QQ 插件后必须跑一次 `qqbot_patch_check.py`，判 `drift` 先停，按 README 重新核对补丁块与声明版本/哈希 | 与核验脚本三态判定（normal / not_applied / drift）一致 |
| `server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md` 第 6 条 | 由「提问送不到、只能从别的入口带话」改写为「提问以文字送达、家长直接回复即是回答；`deliver kind=tool` 后无发送先跑核验脚本判漂移」 | 与补丁行为一致；保留补丁缺失时的旧绕行法（从 webchat 面拿答案回灌） |
| `server/deploy/manifest.yaml` | 新增本包四条登记（声明 / apply / rollback / 核验脚本），`owner: deploy.sh`、`verify: md5`、`restart: none`，落点 `/opt/kidpal/openclaw-patch/261213-qqbot-ask-user-question-patch/`；注释写明被补丁插件文件由核验脚本负责、不入清单 | 与 A10 断言一致（四条各一、仓内源存在、dst 在消费位）；被补丁插件文件非仓内源、落点目录名带哈希，故不登记为清单条目 |
| `server/deploy/verify-deploy.sh` | 引擎补丁核验段之后、最终 `exit "$VERIFY_RC"` 之前新增本包核验段：非零退出置 `VERIFY_RC=1`、部署前调用透传 `--no-alerts`、不写状态件 | 与 A10 源锚断言一致；未引入任何网络合成调用（保留既有「无网络合成调用」约束） |

## 二、文档同步方案（`docs/architecture.md` / `docs/requirements.md`，本 Pod 无写权）

契约 / 需求面：**none（无漂移）**——本包只改 OpenClaw 托管第三方插件部署副本的补丁工作台与部署核验接线，不改 wire 形状、不改设备消费面、不改产品语义；`docs/requirements.md` 全文无 QQ 插件补丁 / `ask_user` 投递相关描述。架构文档合并后适合补记三处，逐条如下（归 `/arch-change` 的实现追平通道，本包只在本文列全并指明去向）：

| 文档位置 | 现在写的什么 | 应改成什么口径 | 依据 | 备注 |
|---|---|---|---|---|
| `docs/architecture.md` §5.1 组件表「OpenClaw 侧补丁」行（约 :211） | 该行内容列 `server/deploy/openclaw-patch/` 的提醒生产分层、`char_stroke_lib.py` / `warm_char_cache.py`、`make_openclaw_patch.py`（OpenClaw dist hold-and-replace 补丁），**未提及 QQ 插件 ask_user 补丁工作台** | 在 OpenClaw 侧补丁的同族位置补记本包工作台：`server/deploy/261213-qqbot-ask-user-question-patch/`（声明工件 + apply / rollback / 漂移核验三脚本）——给第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 的部署副本 `dist/index.cjs` 打窄补丁，使带 `channelData.askUser` 的工具类消息补发提问文字；补丁后的插件文件不入仓、不入清单，完整性由 `qqbot_patch_check.py` 漂移核验承载。可并入该行内容或紧邻新增一行，落点归属 = OpenClaw 运维面（`/opt/kidpal/openclaw-patch/...`） | 本包 `manifest.yaml` 四条登记（dst 在 `/opt/kidpal/openclaw-patch/261213-...` 消费位）、`server/deploy/261213-qqbot-ask-user-question-patch/` 四件、`TECH-261030` 修复段 | 与「引擎部署副本补丁」行同族但不同宿主（引擎 vs OpenClaw 托管插件）；文档追平批按此口径补，不扩成新组件类别 |
| `docs/architecture.md` §5.3.3「部署后机械核验（`261211-deploy-observability-batch`，live 已实证）」条（约 :279） | 描述 `verify-deploy.sh` 三个时机运行、尾部调 `engine_patch_check.py`、TTS 探针与告警闸四来源；**未提 QQ 插件补丁核验** | 在该条补一句：`verify-deploy.sh` 尾部在引擎补丁段之后另有 QQ 插件 ask_user 补丁核验段（调 `qqbot_patch_check.py`，判漂移把部署核验总退出码置 1、状态件 `/opt/kidpal/alerts/qqbot-plugin-patch.json`，部署前调用透传 `--no-alerts` 不写状态件）。并明确：该状态件**不并入** `ops_alert_gate.py` 的每小时 QQ 告警（human 2026-12-13 裁决②），发现出口 = 每日核验非零退出 + 下一次部署被拦 | 本包 `verify-deploy.sh` 新增段；human 2026-12-13 裁决②；`TECH-261030` 修复段第 3 条 | 告警闸四来源清单因此维持四条不变，文档不必改告警闸来源表 |
| `docs/architecture.md` §8.1 风险表（约 :483，风险 1「引擎部署副本补丁漂移」） | 只有「引擎部署副本补丁漂移（bind-mount 覆盖官方镜像 core/）」一行，缓解 = `engine_patch_check.py` + 告警闸 + 升级前对上游 diff；**无第三方面向 OpenClaw 托管插件的补丁漂移风险行** | 在风险表同族位置补一行（或并入风险 1 的注释）：**QQ 插件部署副本补丁漂移**——插件升级会覆盖 `dist/index.cjs`、补丁随之丢失；缓解 = `qqbot_patch_check.py` 在每日与部署时核验，判漂移把部署核验退出码置 1、挡住下一次部署，apply 对未知版本/哈希一律拒绝零写入；不接入每小时 QQ 告警（裁决②）；残余 = 漂移只在每日核验或下一次部署时被发现，网关对「被改动过的插件文件」是否照常加载仍属线上观测项；owner = dev-loop 运维面 | 本包 plan §6 已知风险；human 2026-12-13 裁决②；`TECH-261030` 修复段 | 语义与引擎补丁漂移行同型（部署副本与上游演进解耦），但发现出口不同（插件更新覆盖 vs 镜像更新），故独立成行更清晰 |

## 三、簿记面（随收口提交）

- `docs/debt/tech/TECH-261030-qqbot-ask-user-block.md`：正文 append「修复已入库、待线上应用与验证」段（记本包编号、human 四项裁决、补丁落点、线上剩余步骤）；**status 维持 `deferred`、不填结项信息**（live 门只认 live 证据）。随后 `debt-render.mjs` 再生 `docs/debt/tech/INDEX.md`。
- `delivery/workstreams/tech-debt-reduction/task_plan.md`：W3 项 13 追加本包子项交付/剩余（append-only）。
- `delivery/workstreams/tech-debt-reduction/progress.md`：追加本包交付段（append-only）。
- 本包不涉及里程碑状态跳变（`delivery/milestones` 零改），无跨面 spine（单包只触实现面）。

## 四、残余（不随本包处理的文档面）

- 三处架构文档追平不由本包落地（本 Pod 对 `docs/architecture.md` 零写权），合并后经 `/arch-change` 的实现追平通道照上表改。
- `docs/requirements.md` 零改动，无需追平。