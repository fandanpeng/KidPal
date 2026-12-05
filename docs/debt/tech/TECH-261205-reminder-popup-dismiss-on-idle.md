---
id: TECH-261205-reminder-popup-dismiss-on-idle
title: 提醒弹窗在语音播完后随 idle 进入被隐掉（不复驻留到按键），且 REMINDER 层仍在栈顶、键帽条滞留「知道了/关闭」不自愈
domain: tech
status: deferred
severity: MAJOR
owner: dev-loop（固件面：chrome 显隐 + 键帽场景）
trigger: 下一个动提醒弹窗 / chrome 显隐纪律 / 键帽场景复位面的包；或排期后的小修（判据清晰、单点改动，倾向 nano/①直接修）
opened: 2026-12-05
paths: ["firmware/main/display/lcd_display.cc", "firmware/main/display/keybar.c", "firmware/main/application.cc", "firmware/main/test/reminder_overlay_unify.acceptance.c", "firmware/main/test/chrome_ghost.acceptance.c"]
source: 2026-12-05 20:01 真机提醒轮（TECH-261014-post-speak-listening-lingering 的提醒复验轮，human 持板；设备 KPLOG031 20:00:59-20:01:06 逐行 + front alert_deliver ack=true + 引擎日志逐字）
handoff: 修后与 TECH-261014-post-speak-listening-lingering 同轮复验（提醒轮：播完回 idle + 弹窗驻留 + 键帽正确 + 按键关窗）；本条目只登记实测缺陷与根因，未建包
---

**现象（2026-12-05 真机，human 原话）**：「弹窗出来了，语音也出来了。语音播完之后，弹窗立马就消失了。现在应该是首页页面，但是按键文案不对，显示的是『知道了』和『关闭』，应该对不上，按了 BOOT 之后，那个键帽会切到首页正常的键帽。」

两点同源：

1. **弹窗不驻留**：需求 S-F1.4「提醒弹窗驻留到按键」——实测语音播完（`speaking -> idle`）的同一刻弹窗消失，屏上落回首页。
2. **键帽不自愈**：弹窗消失后键帽条仍显示提醒槽「知道了 / 关闭」，与首页内容矛盾；按一次 BOOT 后键帽才切回首页正常槽。

**设备日志（KPLOG031，逐字）**：

```
20:00:59 MCP: alert_render corr_id=rmd-test-202612052000 raised=1 actions=7 tone=ogg_popup speak_leg=engine armed=1
20:00:59 MCP: alert_receipt corr_id=rmd-test-202612052000 rpc_id=1781958469 ack=true dequeued=true
20:00:59 LcdDisplay: KEYBAR ovl=1 page=0 substate=-1 last_known=-1 left=知道了 right=关闭
20:00:59 LcdDisplay: chrome_mid_sync mid_mode=1 front=0 reminder=1 force_hide=0 voice_live=1
20:01:03 StateMachine: State: idle -> speaking
20:01:03 LcdDisplay: voice_look_skip scene=2 top=7 reason=reminder_persist
20:01:06 StateMachine: State: speaking -> idle
20:01:06 LcdDisplay: chrome_mid_sync mid_mode=2 front=0 reminder=0 force_hide=0 voice_live=0
```

`top=7` = `KIDPAL_LAYER_REMINDER` 仍在栈顶；front 侧投递与回执均正常（`alert_deliver delivered=True`，20:02 轮 `acked=1`，无重推）。

**根因（代码锚）**：

- 提醒弹窗物理载体 = 复用语音轮整页骨架（K4 overlay-unify），其显隐判据住 [lcd_display.cc](../../../firmware/main/display/lcd_display.cc) `kidpal_chrome_mid_sync_locked()` 的 `reminder_shell`：要求 `g_kidpal_mid_mode == 1` **且** `keybar_scene == KVST_SCENE_REMIND` **且** `front_is_reminder()`。
- 语音播完进 idle 时 `LcdDisplay::SetStatus(STANDBY)` 无条件置 `g_kidpal_mid_mode = 2` 并调 sync（[lcd_display.cc](../../../firmware/main/display/lcd_display.cc) :2285-2308 区）→ `reminder_shell=0`、`voice_live=0` → 整页骨架（含提醒外壳）被隐，**但 REMINDER 层未出栈、keybar 场景仍是 REMIND**。
- 键帽滞留的直接原因：`kidpal_keybar_scene_reset()` 的会话收尾复位带 `front_is_reminder() != 1` 守卫（[application.cc](../../../firmware/main/application.cc) :1524 区），提醒驻留时故意不复位；而本次收尾不是会话收尾（提醒语音从 idle 插入、无 VOICE 层，`voice_end` 早退），没有任何路径把场景从 REMIND 复位——直到下一次按键路由重算。

**为什么现在暴露**：261014-voice-round-entry-exit-fixes 修掉了「提醒播完滞留聆听」——修复前状态停在 Listening（`mid_mode=1`），提醒外壳被顺带留在屏上；修复后回 idle（`mid_mode=2`），把「外壳显隐依赖演出活跃」这个隐藏耦合顶了出来。即本条是 261014 提醒轮复验（此前从未真机做过）的净新发现，不是 261014 引入的行为回退。

**修法方向（交 triage 判档，不自批）**：

- ① 判据解耦：`reminder_shell` 去掉 `g_kidpal_mid_mode == 1` 依赖，改为「`keybar_scene == KVST_SCENE_REMIND && front_is_reminder()`」即点亮（提醒驻留是独立于五态演出的稳定态）；或在 `SetStatus(STANDBY)` 分支检测 `front_is_reminder()` 时不降 mid_mode / 重跑 `kidpal_voice_apply_look(KVST_SCENE_REMIND)`。
- ② 键帽自愈：提醒关窗路径（key handler）统一做「出 REMINDER 层 + 复位 keybar 场景 + chrome sync」；同时补 idle + REMINDER 顶层的兜底同步，任何一次 chrome sync 都不得让「层顶 = REMINDER」与「键帽槽 = 非提醒」并存。
- ③ 验收：host 侧可钉结构/纯函数断言（reminder_shell 判据与 mid_mode 解耦；场景复位闭集）；真机轮复验 = 播完回 idle 后弹窗仍在、键帽仍为「知道了/关闭」；按键关窗后弹窗消失且键帽回当前页。回归面 = 提醒压查字窗 / 删除确认覆盖层的层级序（REMINDER 最高）与 chrome_ghost 的语音轮键帽复位（CG-A1）不得回退。

**风险**：riskTier medium——改动落在 chrome 显隐与键帽场景单源，波及语音轮整页骨架的显隐纪律；但判据清晰、有既有冻结验收件（`reminder_overlay_unify.acceptance.c` / `chrome_ghost.acceptance.c` / `voice_round_ui.acceptance.c`）兜底，真机验证便宜（一条测试提醒即可复现）。