---
id: TECH-261014-session-end-channels-unwired
title: 会话结束三通道有两通道未接线——60 秒超时设备侧零 timer producer、结束意图（云端判）WS 链路无下发，致一轮聊完后设备常驻聆听（实测：说「拜拜」后仍开着麦直到 WS 通道超时约 137 秒）
domain: tech
status: closed
severity: MAJOR
owner: dev-loop（固件面 + 引擎/网关面）
trigger: human 排期后的会话生命周期修复包；或下次动 session_state_machine / 会话收尾链的包顺带评估（本条体量含双阈值与云端判据取舍，不建议纯顺带）
opened: 2026-10-14
closed: 2026-12-05
closedBy: 主线程（2026-12-05 闭账——方向①残余缺陷由 261205-session-watch-entry-race（PR #65, `8eba32b0`）修复、真机第①项 PASS；方向②结束意图 2026-11-21 轮B B1 + 2026-12-05 00:04 两次真机复验通过；两通道齐闭、方向③手动早可用；证据见收口节）
paths: ["firmware/main/session_state_machine.cc", "firmware/main/application.cc", "server/deploy/（引擎侧兜底配置）"]
source: 2026-10-14 真机联测（human 持板 + 串口全程捕获 /c/tmp/live-261014-round2-r2.log，说「先到这儿」「好，拜拜」两轮后状态停在 listening）；requirements.md §2.1（:43 结束三通道）+ :47 ⚠️ 60 秒超时实现侧对账（Phase 1 修复项）；代码锚 ses_machine_dispatch 全仓仅测试调用
handoff: 独立包（体量含录音态 120 秒双阈值 + 云端/设备侧判据取舍）；与本日 261014-voice-round-entry-exit-fixes 的出口守卫同族但不同面，不并入该包
---

**现象（2026-10-14 真机联测 human 报）**：正常问答多轮后孩子说「先到这儿」「好，拜拜」，设备播完告别语即停在聆听态、麦克风常开，直到 WS 通道超时（约 137 秒，`Protocol: Channel timeout`）才落 idle。串口证据：`State: speaking -> listening`（:300）后无任何后续收尾转换。

**设计口径（requirements §2.1 结束三通道，:42-45）**：① 超时 = 60 秒无语音自动关闭；② 结束意图 = 孩子说「拜拜/不用了」→ **云端判为**结束意图 → 关闭；③ 再按 KEY/BOOT 手动关闭。三者任一即应关闭。

**实现侧对账（两通道均未接线，逐条核实）**：

- **① 60 秒超时**：`SESSION_TIMEOUT_60S` 在纯模型（`session_state_machine.cc`）有逻辑与迁移表，但 `ses_machine_dispatch` **全仓调用点仅在 `firmware/main/test/**`（含 archive，逐点核实）——生产代码零调用、零 timer producer**。requirements.md:47 ⚠️ 已登记（2026-09-14 查证）：**真机 60 秒自动关闭从未发生**；MVP 实际代管 = 引擎侧（已修正为 24h 兜底 + 告别语关闭）。本条目 = 该 ⚠️ 注记所指 Phase 1 修复项的正式账目落点（原仅存于需求注记与 261014-post-speak-listening-lingering 条目的引用中，无独立条目）。
- **② 结束意图**：需求明写「**云端**判为结束意图」——设备侧 `SES_EVT_END_INTENT` 同样只有纯模型、无活侧 producer；而 `goodbye` 消息处理仅在 **MQTT 协议**（`firmware/main/protocols/mqtt_protocol.cc:115`），**现役 WebSocket（方向 B）链路无 goodbye/关闭语义的消费**，引擎侧亦无该下发（设备 `OnIncomingJson` 只处理 tts/stt/llm/mcp/system/alert/custom）。故「拜拜」不会被任何一侧判成结束。

**影响面**：日常每次对话结束（尤其孩子主动道别）设备都继续开麦，一是与 261014-post-speak-listening-lingering 同族的「AI 插话 / 环境音被当输入」风险（本轮已修的是提醒/查字旁路与多句轮出口，本条是**正常对话轮的自然收尾**），二是白耗电量与网络。触发频率 = 每轮对话。

**修法方向（归包计划期裁，含真取舍）**：

- ① 设备侧补 timer producer（60 秒，需带**录音态 120 秒例外**——requirements §2.1 录音态超时口径，双阈值随接线一并落地）；
- ② 结束意图二选一：**引擎/网关侧**判「拜拜/不用了」→ 下发关闭（贴合需求原文「云端判」；需新 wire 语义或复用既有 `alert`/新 message type，**若走新消息形态即触「固件协议与服务端语义同时动」→ 命中跨系统结构性升级判据，走 Track A + 契约面评估**）vs **设备侧**本地判据（不动 wire，但与需求「云端判」口径不符，需需求面确认改口径）。
- 两条**独立但也可能合并**：若仅接 ①，设备在说了拜拜后仍要空等 60 秒；若仅做 ②，则无 goodbye 的会话（家长不在、孩子走开）仍永不超时。

**风险**：riskTier 预估 medium-high——①纯设备侧且口径已成文，但 ② 的选择可能触跨系统结构性升级（存疑向严，排期时由 architect 裁）；双阈值接线触会话状态机核心路径，回归面覆盖各会话类型（问答 / 记录 / 查字 / 提醒）。

**范围收窄注记（`261019-p3-record-dialogue-guide`，2026-10-19，spine q4 裁定 = 主线程 append、结项不归该批）**：本条目「双阈值 60s/120s timer 零 producer」中的 **120s 录音态阈值已随 requirements v1.65 + ADR-013 作废**——记录会话自动收尾改归网关侧卡壳计时器族（卡壳引导 2 轮无回应自动收尾，取代 120s 纯静默超时；架构权威 = architecture.md §5.2 场景④ / §5.1.2，120s 语义联动对账见该批 §12 变更记录行）。修法方向①的接线范围相应**收窄为单阈值**（60s 问答会话超时 timer producer）；方向②的结束意图取舍不受影响。结项仍归独立包（体量重估后含单阈值接线 + 结束意图二选一），不随该批闭环。

**收口注记（`261117-session-end-intent-longretry` P2，integrator 2026-11-19，append、status 维持 deferred、不结项）**：方向②的结束意图通道已由本包实现落地——实现面 = 契约 §1.4/§1.5/§1.6（上游 261115 架构批 FROZEN）兑现：设备 `mcp_server.cc` control `case 0` 收口统一处理器 `EndVoiceSession()`（不再只 `AbortSpeaking`）；front `display_schema` self_push 豁免口扩至 `end_session` + `front_app._consume_end_session_intent` 截获-自推恰一帧；告别回合纪律落 `workspace-kidpal/AGENTS.md`。机判面已全绿（SEI-A1/A2 源锚 + SEI-B1..B4 行为级，final r2 十闸绿）。**结项凭据 = 真机轮 B B1（说「拜拜」全链通：模型产薄意图 → front 截获 → 自推恰一帧 → 设备结束会话、麦克风关、OQ3=c 回落、通道常驻）**，须 human 持板，结项由主线程在轮 B PASS 后处理。触发刷新 = 下次动「会话结束意图 / 告别回合」面的批先核对轮 B 结论，不再重复实现接入。

---

**真机复验补记（2026-12-05 00:04，主线程 append，status 维持 deferred）**：方向②（结束意图）本轮再次现场复验通过——00:04:17 引擎 `识别文本: 拜拜。` → 00:04:19 `发送第一段语音: 拜拜～今天聊得真开心`，设备播完直接回 idle、麦克风关、通道不重连（C 步「没有异常」）；随后唤醒词可正常开新会话。与 2026-11-21 轮 B 的 B1 PASS 一致，方向②的结项凭据齐备。**本条不整体关账**：方向①（问答会话 60 秒无语音超时，单阈值接线）仍未实现，预置包 `delivery/taskpackages/261024-qa-session-timeout-producer/`（reviewed plan + 启动卡齐、从未点火）仍是在途载体；方向①落地并真机验过后再闭本条。

**方向①载体更正（2026-12-05，主线程 append，status 维持 deferred）**：上句「261024 仍是在途载体」已过时。实读 `firmware/main/application.cc` 主循环 CLOCK_TICK 块：60 秒无语音超时 producer 已在 `261116-channel-resident-core` P1 T2 落地（`session_voice_watch` + `KVW_ACT_IDLE_FIRE` + `session_idle_timeout src=idle` → `HandleEndVoiceSessionEvent()`，阈值 `kSessionIdleTimeoutS=60` 单源注入）；`261024` 包因此判 **superseded，不点火**（裁决已 append 至其 plan.md §⑬）。方向①残余的真实缺陷 = `TECH-261203` 的 `quiet_s` 入口事件序竞态（producer 用陈旧 `quiet_s` 提前裁决，导致入口秒退），修复包 `261205-session-watch-entry-race` 承担；**闭账条件 = 该包 device-round 第 ① 项「静置 60s → `session_idle_timeout src=idle`」真机通过**，同轮即本条方向①的结项凭据。

**方向①收口注记（`261205-session-watch-entry-race`，integrator 2026-12-05，append 对齐上方「方向①载体更正」段、status 维持 deferred、不结项）**：上段所指的方向①残余缺陷（`TECH-261203` 的 `quiet_s` 入口事件序竞态）已由修复包 `261205-session-watch-entry-race` 实现落地——修复 = `firmware/main/application.cc` CLOCK_TICK 块顶取 `state_change_pending`、两个 producer（60s `session_idle_timeout` / D3 `story_empty_session_timeout`）各加 `!state_change_pending` 门控；冻结验收 = `SCR-A16`（正锚 a/b 结构源锚 + `SCR-A16-DEV` 真机六项）；红基线 341/4 → 修复后 341/3。本条方向①的闭账条件与该包 device-round 第①项一致 = 「静置 60s → `session_idle_timeout src=idle`」真机通过；闭账由主线程在真机 PASS 后处理。

---

## 收口（2026-12-05 主线程，方向①②两通道齐闭）

**结项**：两条未接线通道均已落地并真机验证。**方向②（结束意图）**——`261117-session-end-intent-longretry` P2 实现，2026-11-21 轮B B1 + 2026-12-05 00:04 两次真机复验通过（说「拜拜」→ front 截获自推 → 设备结束会话、麦克风关、通道常驻）。**方向①（问答会话 60 秒无语音超时）**——60s producer 已在 `261116-channel-resident-core` P1 T2 落地，其残余的事件序竞态缺陷（`quiet_s` 入口提前裁决，见 `TECH-261203`）由 `261205-session-watch-entry-race` 修复；真机第①项「静置 60s → `session_idle_timeout src=idle`」PASS = 方向①结项凭据，修复包经 PR #65 合入 main（`8eba32b0`）。120s 录音态阈值早前已随 requirements v1.65 + ADR-013 作废、改归网关卡壳计时器族，不在本条范围。三通道（60s 超时 / 结束意图 / KEY·BOOT 手动）现已全部可用。
