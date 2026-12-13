---
id: TECH-261030-qqbot-ask-user-block
title: QQ 渠道 `ask_user` 提问送不出去——run 卡死 900 秒、后续消息全排队，家长侧只看到「不回」
domain: tech
status: deferred
severity: MAJOR
owner: 主线程（OpenClaw 插件运维面）；修复面可能需向插件上游报缺陷
trigger: QQ 侧再现「发了没回」；或升级 openclaw-qqbot / OpenClaw 主体时
opened: 2026-10-30
closed: ""
closedBy: ""
paths: ["server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md", "server/deploy/openclaw-skills/workspace-main/AGENTS.md"]
source: 2026-09-21 QQ 会话实录（转存于 2026-10-30 main 会话 compact 摘要）+ 仓内 qqbot-reply-diagnosis SKILL.md 第 6 条 + 2026-10-30 live 复核
handoff: 插件升级 / 替换批；或向 @tencent-connect/openclaw-qqbot 上游报缺陷
---

**证据**：

1. 2026-09-21 实录：会话 `agent:main:qqbot:direct:7fc1c647fd88af785487ebb35ac0d99c`（sessionId `78f7f8ef-6cde-4e9c-9aa4-0a59d5e2b38c`）当时 `state=processing reason=blocked_tool_call activeTool=ask_user`，卡到 900 秒超时，期间家长后续消息全部排队、无任何回复；日志里 ask_user 的提问没有发送记录，而正常回复都有 `Sent markdown chunk`。
2. 仓内已有诊断条目把该现象写成排障知识：`server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md:24`（现象判据 + 绕行法：从 webchat 面拿到答案、`sessions_send` 带「不要再调 ask_user」回灌、或重启网关清卡死 run）。
3. 当时已建任务 `task_946b172d-df48-4440-bb4c-2d5500e545e2`「修复 QQ 渠道 ask_user 卡死会话」，未见修复动作。
4. 2026-10-30 复核：插件仍是 `openclaw-qqbot 2.0.3`（enabled，旧 `qqbot 2026.7.1` 已 disabled，配置未变）；家长 direct 会话最后更新 2026-10-15、`status=done`；近两日日志无 `blocked_tool_call` 复现（OpenClaw 日志只留 2 天）。即：机制未修，只是这段时间没踩到。

**影响面**：家长在 QQ 上问到含糊问题，agent 一旦走 `ask_user` 澄清就静默卡 15 分钟，后面的消息全排队，家长看到的是「发了没回」，也没有任何错误提示；只能靠人从 webchat 面把答案带过去。QQ 是家长主用通道，静默失败比报错更难发现。

**建议改动**（候选，交 review、不自批）：① 至少在 workspace-main `AGENTS.md` 与相关 skill 里写死「QQ 渠道不要调用 ask_user，含糊就先按最可能理解执行并说明」——prompt 层兜底，落地最快；② 插件侧做短超时降级（blocked 超过 30s 自动改发普通消息），需动第三方插件或包一层；③ 向上游 `@tencent-connect/openclaw-qqbot` 报缺陷（提问通道未接线）；④ 加监控：日志出现 `blocked_tool_call` 即告警——可与「DeepSeek 欠费导致 cron 静默禁用」合并成同一条 OpenClaw 告警出口。

**风险**：riskTier: medium——①是 prompt 面纪律、不是机械门，只能降概率；②要动第三方插件或包一层，需真机/真 QQ 复证；全程不触 `docs/contracts/**`。

**关联**：`qqbot-reply-diagnosis` skill 第 6 条已是本缺陷的运维兜底（现象判据 + 绕行法），本条记的是缺陷本身与修复候选，两者不互相替代。

---

**2026-12-13 线上复现与取证（append-only，主线程，status 未改）**：human 要求先实测「提问能否发到 QQ」，能收到再谈结项。当日 OpenClaw 2026.8.1 + `openclaw-qqbot` 2.0.3，做了两次测试，结论是**收不到**。

1. **真实路径复现（家长 QQ 私聊，11:15:26）**：家长在 QQ 上发「请用提问工具问我一个问题，测试一下我能不能收到」。网关日志显示：模型在 11:15:27 返回并调用了 `ask_user`，随后会话进入等待回答；到 11:17:28 等待结束，用时约 120 秒（日志 `question.waitAnswer 119974ms`），期间没有任何人回答。**整个等待期间网关没有向 QQ 接口发起任何消息发送**：这段时间 QQ 接口只有三次调用（11:15:26、11:16:14、11:17:04，间隔约 50 秒），与平时每轮对话开始时的调用形态一致，判断为「正在输入」类通知，而不是消息；真正发出消息只有一次，是 11:17:34 等待结束后的最终回复（家长收到了）。助手在最终回复里自述这次提问「等满 2 分钟，没有收到任何答复，以 no_answer 结束」。
2. **命令行注入路径（11:05:50，同一会话）**：主线程用 `openclaw agent` 往家长的 QQ 会话注入一条指令，让助手调用 `ask_user`。结果相同：工具调用 1 次、失败 1 次，网关等待约 97 秒后因运行超时中止，期间没有向 QQ 发送，只在结束时发出一条「⚠️ ❓ Ask User failed」。这条路径与家长从 QQ 发消息的路径不完全相同，所以以第 1 条为准。
3. **与 9 月记录的差异**：9 月那次等待了约 900 秒，这次约 120 秒，且超时后助手会继续回复，不再表现为「之后的消息一直排队 15 分钟」。家长侧的观感从「发了没回」变成「一条消息要等约 2 分钟才有回复」，等待期间后发的消息仍然排队。严重度是否下调留待修复时一并评估。
4. **已排除的方向**：不是 QQ 接口报错（没有任何发送请求，也就没有失败响应）；不是配置里关掉了提问或工具进度显示（`openclaw.json` 里没有相关设置，都是默认值）。从源码看，提问文本是作为运行途中的一条即时回复交给网关的回复管线，并在到达 QQ 插件之前被丢弃；具体丢弃在哪个判断上还没有定位，现有日志级别（info）下这一段不输出任何内容。
5. **下一步**：定位需要把该会话的日志级别临时调到调试级再复现一次（需要家长再发一条 QQ 消息），才能判断是可以靠配置解决，还是只能等 OpenClaw 或 QQ 插件升级解决。修复落点仍归「OpenClaw 运维批」（`tech-debt-reduction` 工作流 W3 项 13）。建议改动①（在指令文件里约束助手的提问方式）human 2026-12-13 明确否决，原话「有问题肯定要问啊，有问题不问，那不出问题了吗」。

---

**2026-12-13 根因定位（append-only，主线程，status 未改）**：human 同意后把网关日志级别临时调到调试级，复现一次（家长 11:46:58 在 QQ 发消息，助手 11:49:08 回复，结果与前两次相同），查完后配置已按备份原样恢复。

- **根因 = QQ 插件丢弃「工具类」消息里的文字**。提问的传递路径是：助手调用 `ask_user` → OpenClaw 网关把提问文本作为一条「工具类」消息（kind = tool）交给 QQ 插件发送。调试日志显示网关确实完成了这一步（11:47:04 `[dad][dispatch] deliver kind=tool textLen=181`），但插件随后的代码是：只要是「工具类」消息，就只转发其中的图片附件，然后直接返回，不发送文字（`openclaw-qqbot` 2.0.3 的 `dist/index.cjs`，`deliver` 回调里 `if (kind === "tool") { await forwardMediaUrls(...); return; }`）。提问没有图片，所以整条消息被丢掉，没有任何发送请求。
- **新版插件没有修**：下载 `@tencent-connect/openclaw-qqbot` 2.0.4 的发布包核对，同一段逻辑原样存在（`deliverDispatchPayload` 开头仍是 `kind === "tool"` 只转发附件后返回）。所以单独升级 QQ 插件解决不了。
- **顺带确认的事实**：对话开始时 QQ 接口收到的那几次调用，请求体是 `msg_type: 6` 的「正在输入」通知（`input_notify`，有效 60 秒），与消息发送无关，前一条取证里的判断成立。
- **修法方向**：在插件的这个分支里，对携带提问标记（`channelData.askUser`）的工具类消息补发文字；家长随后在 QQ 里回复的文字会被网关当作这条提问的回答。这是一处第三方插件补丁，需要随部署源入库并接入部署核验，避免下次升级时被悄悄覆盖；同时可向插件上游报告。修复落地走开发循环立包，线上应用需要重启网关。

---

**2026-12-13 修复已入库、待线上应用与验证（append-only，integrator，status 未改）**：补丁工作台已随开发循环入库，包 = `261213-qqbot-ask-user-question-patch`（Lite / medium / regression）。**本段不代表问题已解决**——补丁是否真的让家长在 QQ 上收到提问只能线上验证，因此在 QQ 侧验证通过前，本条 `status` 维持 `deferred`、不填结项信息。

1. **human 2026-12-13 四项裁决**：① 按「单包 Lite / medium」起包；② 补丁丢失**不接入**每小时 QQ 告警，发现出口是每日部署核验的非零退出和下一次部署被拦；③ 带提问标记的消息**一律放行**，不单独排除凭据请求提示；④ **暂不**向插件上游报告缺陷。
2. **补丁落在仓内哪里**：`server/deploy/261213-qqbot-ask-user-question-patch/` 四件——声明工件 `qqbot-ask-user-patch-declaration.json`（包名 / 声明版本 2.0.3 / 线上原始文件 sha256 / 插件定位规则 / 标记串 / 备份命名 / 已应用标记路径 / 回滚脚本名）、应用脚本 `apply_qqbot_ask_user_patch.py`（幂等、版本与哈希闸、锚点唯一、写前备份、原子替换、`node --check` 失败自动还原）、回滚脚本 `rollback_qqbot_ask_user_patch.py`、漂移核验脚本 `qqbot_patch_check.py`。被补丁的第三方插件文件本身不入仓、不入部署清单，其完整性由核验脚本负责。四处接线：`server/deploy/manifest.yaml`（四条登记）、`server/deploy/verify-deploy.sh`（尾部核验段，判漂移把总退出码置 1）、`server/deploy/README.md`（应用 / 核验 / 回滚小节）、`server/deploy/openclaw-patch/DEPLOY-RUNBOOK.md` §9（升级后必跑核验）；排障知识 `qqbot-reply-diagnosis` SKILL.md 第 6 条已改写为「提问会以文字送达、家长直接回复即是回答」。
3. **线上还需要这些步骤（归主线程部署轮，非本包合并前提）**：① 部署铺放四个工作台文件（`deploy.sh`）；② 人跑 apply 的 `--dry-run` 预检，确认定位到一个文件、版本 2.0.3、哈希与声明一致、原始代码块命中一次；③ 应用前先手工对目标插件文件跑一次 `node --check`（预检模式不改写、不执行语法检查），确认本机 `node` 能解析该打包文件；④ 正式 apply（备份、替换、语法检查、写已应用标记）；⑤ 选窗口重启 `openclaw-gateway`；⑥ 在 QQ 上请助手指问一个问题，确认几秒内收到提问文字并可回复答案、助手继续完成任务，另做一次普通 QQ 对话回归。证据落包目录后，才把本条的 `status` 翻 `closed` 并填 `closedBy`。

---

**2026-12-13 线上应用与验证：提问已能送达，答复尚未被采纳（append-only，主线程，status 未改）**：补丁已于当日 19:38 应用到线上并重启网关，验证记录见 `delivery/taskpackages/261213-qqbot-ask-user-question-patch/live-evidence.md`。**本条不能结项**。

1. **已确认有效的一半**：家长在 QQ 上发消息请助手提问后约 8 秒就收到了提问文字（补丁前是整条丢弃、沉默约两分钟）。网关对改动过的插件文件照常加载，启动无报错。
2. **仍未解决的一半**：家长在提问发出 11 秒后回复了答案，但这条回复没有被当作提问的回答——提问工具仍等满约两分钟、以「没有答复」结束，这条回复是在对话结束之后才被当作一条新消息处理的。
3. **只读排查的结论**：网关代码里有「把下一条文字消息认领为提问回答」的逻辑，本次没有生效；卡在哪个判断上尚未定位，需要在调试日志级别下再复现一次才能区分两种可能（消息没有走到认领这一步，或认领时找不到这条会话的待回答提问登记）。
4. **当前线上状态**：补丁保持应用状态，未回滚。家长现在的观感是「能收到提问，但回复的答案不会被采纳」。
5. **待 human 决定**：是继续排查答复认领这一半，还是改为让助手在 QQ 上用普通消息提问（不使用提问工具）。
