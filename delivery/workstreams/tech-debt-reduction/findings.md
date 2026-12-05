# findings · tech-debt-reduction

## 2026-12-05 全量盘点（34 未结 + 5 accepted）

- 分簇：A 用户可见缺陷 7、B 会话/连接生命周期 5、C 提醒/部署/外部依赖 7、D OpenClaw 记忆/工具 6、E 固件/协议卫生 3、F 文档/需求勘误 2、G 产品决策/观察 4；另有 5 条 accepted risk。
- 真机清理轮（同日）已关 5 条：wakeword 入口、engine ASR 幻听、speak await、reader key、P3 记录会话演出族；新增 2 条 MAJOR（TECH-261205 两件）。
- `TECH-261014-post-speak-listening-lingering` 半通过：回 idle 通过，提醒弹窗驻留失败（机制见 TECH-261205）。提醒轮的四项（回 idle / 弹窗驻留 / 键帽正确 / 按键关窗）是它的最终闭账条件。

## 关键机制发现

- **提醒弹窗显隐与语音演出耦合**：`lcd_display.cc` 的 `reminder_shell` 要求 `g_kidpal_mid_mode == 1`；进 idle 时 `SetStatus(STANDBY)` 置 2，于是提醒外壳被隐，但 REMINDER 层仍在栈顶、键帽场景仍 REMIND。261014 修掉「提醒播完滞留聆听」后，原先被 Listening 态掩盖的耦合才暴露。
- **故事归档正文未剥 display fence**：整理回合由 kidpal agent 产出，模型按全局回复格式在正文尾部追加 ```display；`front_app._organize_and_archive` 只做「首行标题 / 其余行正文」，从不剥 fenced 块。现存 20 篇中仅 2026-12-05-s82f52925 受影响（11-17 及更早干净），但机制上每次新录都可能复现。
- **ARQ-261029 仍有效**：v1.69 的「※ 前缀全设备退役」只退役字形；`home_p1.c` 与冻结验收 `p1_home_16px.acceptance.c` 仍以 name 首字符 ※（0x203B）作临时信号并渲染下划线。缺的是 producer 侧写前缀——`group_upcoming` 的 onetime 候选可标记、`home_upcoming_payload` 落前缀，不必动 schedule.md。

## 现有 workstream 映射

- `261115-session-channel-resident`：60s 超时 producer **已由 261116 P1 T2 落地**（`application.cc:574-592`），不再欠包；`261024-qa-session-timeout-producer` 是陈旧重复包，判 superseded 不点火。方向①剩余 = `261205-session-watch-entry-race` 的事件序修复。
- `device-memory-overhaul` 的 M5 五包已交付；TECH-261022-device-memory-prompt-overhaul 的大部分范围已消费，需一次对账再决定剩项。
- `m3-schedule` 是课表链路的最近主题流；`m4-star-notebook` 是 P3 故事面的最近主题流。

## 策略判断

- W0 全部是「已定根因、无决策依赖」的止血项，先做；front 与固件可并行，固件两包同树串行。
- 高价值但高风险的 D 簇（AGENTS.md 瘦身、工具面收窄）必须带真机四类回合回归，不与止血批混装。
- 观察类/产品类不进批：进批只会把决断成本伪装成工程成本。

## 2026-12-05 architect review 更正（W0 判档来源）

- **TECH-261203 根因更正**：复位已在唯一单点（`application.cc:1611-1627`），病灶是**事件序**——状态已迁移为 Listening 但 `STATE_CHANGED` handler 尚未跑，CLOCK_TICK 块里的两个 producer 用陈旧 `quiet_s` 提前裁决。debt 建议的「首 tick 不 fire 防卫」无效（任何 reset 派生标志都不存在）。修复 = producer 门控 `xEventGroupGetBits(...) & MAIN_EVENT_STATE_CHANGED`。
- **TECH-261205 提醒弹窗更正**：`mid_mode==1` 在 chrome sync 里同时门控 `reminder_shell` / pose / `voice_live`（整页骨架容器）三处，只改判据定义弹窗仍不亮。正解 = 守住唯一 `mid_mode=2` 写点，并在 STANDBY 且提醒驻留时重跑 `kidpal_lcd_reminder_show`——提醒 TTS 的 `SetChatMessage(role=assistant)` 会覆写 `g_kidpal_voice_answer_label`。
- **TECH-261105 坐标更正**：`font_puhui_14_1.line_height=18`、footer 226..244、键帽条上沿 262 ⇒ 唯一可用 y = **244**；debt 的 240–248 带上界会落到 248..266 仍被裁。
- **261024 superseded**：功能意图已被 261116 以更好的 `quiet_s` 判据 100% 交付；残余 `EndVoiceSession(cause)` 仅观测性装饰，无独立价值。
- 四包判档：1 Lite/medium、2 Full/high、3a Full/high、3b nano/low；四件全部 `NO_CONTRACT_CHANGE`。
