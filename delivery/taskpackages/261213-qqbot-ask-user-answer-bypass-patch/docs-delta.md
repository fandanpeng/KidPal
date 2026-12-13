# docs-delta · 261213-qqbot-ask-user-answer-bypass-patch

> 变更：把 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 的部署副本 `dist/index.cjs` 补丁
> 工作台原地演进到第二版——在第一版（让提问文字送达家长）之上再加三处落点，让家长的回复
> 不再被插件并发保护扣在缓冲区、能被网关认领为提问的回答。前序包 = `261213-qqbot-ask-user-question-patch`
> （第一版，已合并并上线）。契约四分类 = `NO_CONTRACT_CHANGE`（零 wire、零契约、零固件；
> `docs/contracts/**` 零命中）。本 Pod 对 `docs/architecture.md` / `docs/requirements.md` 零写权。

## 一、随本包更新的文档（仓内，已落盘）

| 文档 | 改动 | 与实现一致性核对 |
|---|---|---|
| `server/deploy/README.md` | 补丁小节改写为「两版叠加」的完整说法：第一版让提问送达、第二版让回答被认领；apply 的三态识别；核验把「只含第一版」判漂移；分级回滚（缺省退回第一版、`--backup` 一步回原始）；并写明**「部署当天须在同一次操作里完成升级应用」**及其原因（升级前每日核验报漂移、下一次部署被拦） | 与三脚本 CLI / 退出码 / 状态件逐条对照一致；integrator 复核「部署当天须同一次操作完成升级应用」一句在位（builder 已写，本包不改） |
| `server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md` 第 6 条 | 补一句：家长直接回复即是回答这一点只在第二版补丁在位时成立；若回复仍几秒内未被采纳，先跑核验脚本确认第二版在位（normal 带 `patch_level: 2`；drift 提到「第一版」= 只含第一版、须重新 apply 升级） | 与核验脚本两版判定一致；保留补丁缺失时的旧绕行法 |
| `server/deploy/261213-qqbot-ask-user-question-patch/` 四件 | 声明新增 `patch_level: 2`；apply 三态识别 + 三落点插入；核验扩态（只含第一版判漂移）；回滚只改说明文字（两级回滚） | 与冻结验收 QQB-A1..A10 逐条一致 |

`server/deploy/manifest.yaml` 本包零改动（四条登记的 `src` / `dst` / `owner` / `verify` /
`restart` 取值不变，`verify-deploy.sh` 调用段不变）。

## 二、文档同步方案（`docs/architecture.md` / `docs/requirements.md`，本 Pod 无写权）

契约 / 需求面：**none（无漂移）**。本包只改 OpenClaw 托管第三方插件部署副本的补丁工作台
（版本演进），不改 wire 形状、不改设备消费面、不改产品语义；`docs/requirements.md` 全文无
QQ 插件补丁 / `ask_user` 投递与答复认领相关描述。

架构文档：本包**不新增独立的追平位置**，而是并入第一版包 `docs-delta.md` 已列的三处的**同一次**
实现追平——两版补丁共用一个工作台目录，一并补记即可，不分两批。逐条写出「现在应补记的完整
口径」（覆盖两版补丁：第一版让提问送达，第二版让回答被认领），**归 `/arch-change` 的实现追平
通道**照改：

| 文档位置 | 现在写的什么 | 应改成什么口径（覆盖两版补丁的完整口径） | 依据 | 备注 |
|---|---|---|---|---|
| `docs/architecture.md` §5.1 组件表「OpenClaw 侧补丁」行（约 :211） | 该行内容列 `server/deploy/openclaw-patch/` 的提醒生产分层、`char_stroke_lib.py` / `warm_char_cache.py`、`make_openclaw_patch.py`（OpenClaw dist hold-and-replace 补丁），**未提及 QQ 插件 ask_user 补丁工作台** | 在 OpenClaw 侧补丁的同族位置补记：`server/deploy/261213-qqbot-ask-user-question-patch/`（声明工件 + apply / rollback / 漂移核验三脚本）给第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 的部署副本 `dist/index.cjs` 打**两版叠加的窄补丁**——**第一版（patch_level 1）**让带 `channelData.askUser` 的工具类消息补发提问文字（提问能送达家长）；**第二版（patch_level 2）**再加三处落点：模块级映射 `kidPalAskUserPending`（`${scope}:${targetId}` → 过期时刻）、提问放行投递时登记该会话键（过期 180 秒）、并发保护「忙」分支里对未过期登记的非空文字消息立即放行（`await next()`，不清空缓冲、不改并发保护状态），使家长的文字回复不再被插件并发保护扣住、能被网关认领为提问的回答。补丁后的插件文件不入仓、不入清单，完整性由 `qqbot_patch_check.py` 漂移核验承载（两版覆盖；「只含第一版」判漂移） | 本包 `manifest.yaml` 四条登记（dst 在 `/opt/kidpal/openclaw-patch/261213-...` 消费位）、`server/deploy/261213-qqbot-ask-user-question-patch/` 四件、`TECH-261030` 两版修复段 | 与「引擎部署副本补丁」行同族但不同宿主（引擎 vs OpenClaw 托管插件）；文档追平批按此口径补一次（两版合记），不扩成新组件类别 |
| `docs/architecture.md` §5.3.3「部署后机械核验（`261211-deploy-observability-batch`，live 已实证）」条（约 :279） | 描述 `verify-deploy.sh` 三个时机运行、尾部调 `engine_patch_check.py`、TTS 探针与告警闸四来源；**未提 QQ 插件补丁核验** | 在该条补一句：`verify-deploy.sh` 尾部在引擎补丁段之后另有 QQ 插件 ask_user 补丁核验段（调 `qqbot_patch_check.py`，判漂移把部署核验总退出码置 1、状态件 `/opt/kidpal/alerts/qqbot-plugin-patch.json`，部署前调用透传 `--no-alerts` 不写状态件）。核验两版覆盖：第二版完整在位判 normal（带 `patch_level: 2`）；**只含第一版判漂移**（有意——只修了一半，发现出口 = 每日核验非零退出 + 下一次部署被拦），因此第二版部署当天须在同一次操作里完成升级应用。并明确：该状态件**不并入** `ops_alert_gate.py` 的每小时 QQ 告警（human 2026-12-13 裁决②） | 本包 `verify-deploy.sh` 新增段（前序包接线，本包零改动）；human 2026-12-13 裁决②；`TECH-261030` 两版修复段 | 告警闸四来源清单因此维持四条不变，文档不必改告警闸来源表 |
| `docs/architecture.md` §8.1 风险表（约 :483，风险 1「引擎部署副本补丁漂移」） | 只有「引擎部署副本补丁漂移（bind-mount 覆盖官方镜像 core/）」一行，缓解 = `engine_patch_check.py` + 告警闸 + 升级前对上游 diff；**无第三方面向 OpenClaw 托管插件的补丁漂移风险行** | 在风险表同族位置补一行（或并入风险 1 的注释）：**QQ 插件部署副本补丁漂移**——插件升级会覆盖 `dist/index.cjs`、两版补丁随之丢失；缓解 = `qqbot_patch_check.py` 在每日与部署时核验（两版覆盖），判漂移把部署核验退出码置 1、挡住下一次部署，apply 对未知版本/哈希一律拒绝零写入；不接入每小时 QQ 告警（裁决②）；残余 = 漂移只在每日核验或下一次部署时被发现，网关对「被改动过的插件文件」是否照常加载仍属线上观测项；owner = dev-loop 运维面 | 本包 plan §6 已知风险；human 2026-12-13 裁决②；`TECH-261030` 两版修复段 | 语义与引擎补丁漂移行同型（部署副本与上游演进解耦），但发现出口不同（插件更新覆盖 vs 镜像更新），故独立成行更清晰 |

## 三、簿记面（随收口提交）

- `docs/debt/tech/TECH-261030-qqbot-ask-user-block.md`：正文 append「第二版补丁已入库、待线上应用与验证」段（记本包编号、human 2026-12-13 裁决与原话、两个默认取舍、第二版补丁做了什么、线上剩余步骤、「部署当天须同一次操作完成升级应用」）；**status 维持 `deferred`、不填结项信息**（live 门只认 live 证据）。随后 `debt-render.mjs` 再生 `docs/debt/tech/INDEX.md`（状态未翻，INDEX 未变）。
- `delivery/workstreams/tech-debt-reduction/task_plan.md`：W3 项 13 追加第二版子项交付（append-only）。
- `delivery/workstreams/tech-debt-reduction/progress.md`：追加第二版交付段（append-only）。
- 本包不涉及里程碑状态跳变（`delivery/milestones` 零改），无跨面 spine（单包只触实现面）。

## 四、残余（不随本包处理的文档面）

- 三处架构文档追平不由本包落地（本 Pod 对 `docs/architecture.md` 零写权），合并后经 `/arch-change` 的实现追平通道照上表改一次（两版合记）。
- `docs/requirements.md` 零改动，无需追平。