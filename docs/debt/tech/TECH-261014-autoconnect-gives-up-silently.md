---
id: TECH-261014-autoconnect-gives-up-silently
title: 自动重连任务固定 3 次尝试后静默退出——服务端重启/断网窗口超过约 15 秒即设备离线且不自愈，须用户动作（KEY/唤醒）才重建连；后果：离线期间提醒推送（MCP 下发）全丢
domain: tech
status: accepted-risk
severity: SHOULD
owner: dev-loop（固件面）
trigger: human 2026-12-10 裁「断网不好测，也跳过」→ accepted-risk；重开条件 = 连接/重连面再次动工，或现场出现「离线不自愈」类反馈时按新证据重评
opened: 2026-10-14
paths: ["firmware/main/application.cc"]
source: 2026-10-14 真机联测（主线程重启 kidpal-front 造服务端侧断，/c/tmp/live-261014-round2-r2.log：三次 `WS: Connecting` 均 `Connection reset by peer` → `AutoConnect task exit` 后零重试，设备离线约 2 分钟直至 human 按 KEY 才重建连成功，`WS: Session ID: 5a255d44-...`）
handoff: 独立小项；判「是否为缺陷」需先定产品口径（K6 原设计是否即「3 次即止、其余靠用户动作」）
---

**现象（2026-10-14 真机联测发现，非本日 261014 包引入）**：主线程重启 `kidpal-front.service` 制造服务端侧断连，设备正确识别为服务端侧断并启动自动重连（`AutoConnect` task 起），但 **3 次尝试（退避 5s/10s）全部落在 front 重启窗口内失败后，任务直接退出、此后零重试**——设备静默离线约 2 分钟，直到 human 按 KEY 触发 `OpenAudioChannel()` 才重建连成功。

**代码锚**：`firmware/main/application.cc:527-541` — `for (int attempt = 0; attempt < 3; attempt++) { ... if (attempt < 2) vTaskDelay(kAutoConnectBackoffS[attempt] * 1000); }`，退避表 `:77 kAutoConnectBackoffS[3] = {5, 10, 20}`，循环结束即 `AutoConnect task exit`（:541）。触发点 = `:682`（`OnAudioChannelClosed` lambda 内 `TryStartAutoConnect()`）与 `:423/:477`（网络事件、boot 自动建连）。

**影响面**：

- **可靠性**：服务端短时重启、家庭网络瞬断等超过约 15 秒的窗口 → 设备离线不自愈；孩子/家长下次用之前不会恢复（语音问话时才走 `HandleWakeWordDetectedEvent` → `OpenAudioChannel()` 建连，可用但用户感知为「喊了没反应一次」）。
- **提醒必达性**：设备离线期间，front 经 MCP 下发的考试/上课提醒（`kidpal/alert`）**全部丢失**（无重投、无补发）——这是本条目最重的后果，直接冲 S-F1.4 提醒必达语义。2026-10-14 实测窗口恰好印证：设备离线期间提醒推送无面。
- 该行为**不是** 2026-10-14 `261014-voice-round-entry-exit-fixes` 引入——该包 A2 只改 `websocket_protocol.cc` 的旧通道拆除分类，自动重连逻辑（K6 批 260915 建）逐字未动；真机第 4 项回归已验「合法服务端断仍被正确识别并触发重连」，A2 无误伤。

**修法方向（归包计划期裁，含产品口径取舍）**：① 拉长/改为持续重试（如指数退避封顶后按固定间隔长期重试，或至少重试次数与时长覆盖常见服务端重启窗口）；② 保留短预算但补「周期性兜底重试」（如每分钟一次），避免与省电冲突；③ 维持现状 + 改提醒链路（离线留待补发）——③ 面更大、不推荐。取舍点 = 重试频率 vs 功耗，以及"离线期间提醒补发"要不要另做。

**风险**：riskTier 预估 low-medium——纯固件侧、改动面小（重试预算/策略），但需真机验证功耗与重连风暴（多次失败下的退避行为），且判「是否缺陷」依赖产品口径先定。

**收口注记（`261117-session-end-intent-longretry` P2，integrator 2026-11-19，append、status 维持 deferred、不结项）**：修法方向①的封顶长跑已由本包实现落地——`application.cc` 退避表改 `{5,10,20,40,60}` + 新增 `kAutoConnectSteadyRetryS=60`（档位耗尽后恒 60s 稳态、无上限），`TryStartAutoConnect` task 去 `attempt < 3` 有界退出、三退出条件（成功 / bail / 网络断退出请求位 `network_exit_requested_`）；长跑承重配套 = 人工意向位 `pending_manual_intent_`（离线期五入口置位 + 审计行，连上后先清 in-flight 再 `Schedule` 补投，孩子那一次动作不丢）。机判面全绿（SEI-A2/A3/A4 源锚 + 19 条 must-stay-green，final r2 十闸绿）。**结项凭据 = 真机轮 B B4（拔网线退避 5/10/20/40/60 后稳态 60s、恢复自动重连）/ B5（重启 front 60s 内自愈）/ B8（长跑期人工入口不僵死、连上后接续）**，须 human 持板。触发刷新 = 「提醒必达（S-F1.4 离线期）」与「断网自愈」面后续批先核对轮 B 结论；B6（离线期提醒覆盖窗）/ B7（离线 30 分钟电量差）为本包轮 B 观测项，覆盖不到如实记录、不在本批扩范围。

---

**真机复验补记（2026-12-05 20:06-20:07，主线程 append，status 维持 deferred）**：本轮覆盖 **B5**——front `systemctl restart kidpal-front`（20:06:54 重启完），设备 20:06:54 识别断链 → 首试撞重启窗口失败（`AutoConnect: suppressing network error while in-flight`）→ 20:06:59 第二次尝试 → 20:07:00 `WS: Session ID: 8301e0e3-…` → `AutoConnect task exit`；front 侧 20:07:01 `WebSocket / [accepted]`。**约 6 秒自愈、零用户动作，B5 PASS**。

**未覆盖项（如实记录）**：B4（断网 >15s 走 5/10/20/40/60 退避序列）与 B8（长跑窗口内按 KEY/唤醒不僵死、恢复后接续）本轮未做；B6（离线期提醒覆盖窗）/ B7（离线 30 分钟电量差）亦未做。本条**不结项**——B4/B8 是长重试主证据，需一次专门的断网轮（B4 需短暂关闭路由 WiFi 或用路由器禁用设备 MAC；B8 与 B4 同轮按 KEY 即可）。B5 已过只说明「快速恢复」路径正常，不能替代退避/长跑判据。

---

**2026-12-10 human 裁决（append-only，status: deferred → accepted-risk）**：human 原话「这个断网不好测，也跳过吧」。据此：

- **实现已落地、不再改**：261117-session-end-intent-longretry 已把退避表改为 `{5,10,20,40,60}` + 恒 60s 稳态长跑，并落地离线期人工意向位（`pending_manual_intent_`）；B5（front 重启约 6 秒自愈）已于 2026-12-05 真机 PASS。
- **残余证据接受不验**：B4（完整退避序列）/ B8（长跑窗口人工入口接续）/ B6 / B7 不再安排真机轮；human 判断网测试成本高于残余风险。
- **风险接受内容**：长跑退避与人工意向补投的**设备侧完整序列**无真机旁证，仅有机判面（SEI-A2/A3/A4 源锚 + 19 条 must-stay-green）与 B5 快速恢复旁证。
- **重开条件**：连接/重连面再次动工，或现场出现「离线不自愈 / 按键后不恢复」类反馈时，按新证据重评；重开 = 新 changeId 引本条目，不原地改本条目。
