---
id: 261205-reminder-popup-idle-persist
title: 提醒弹窗驻留——守住唯一 mid_mode=2 写点，idle 后重断言提醒外壳与内容
rigor: full
riskTier: high
sourceType: regression
reviewed-by: architect
date: 2026-12-05
status: pending
---

# plan · 提醒弹窗 idle 后驻留（261205-reminder-popup-idle-persist）

> 来源：/triage-change 2026-12-05，architect 比例化 review 判 **②单包 Full / riskTier high**，human 触点①已确认。四面探测触面 = 1（纯实现面），逃生门 = `NO_CONTRACT_CHANGE`（让实现回到已冻结的 S-F1.4 AC1/AC6，spec 一个字不改；无 wire/契约字段）。

## 判档理由（为什么 Full/high）

1. 改动落在**每次会话收尾的必经热路径**：`LcdDisplay::SetStatus(STANDBY)` 在每个 idle 进入都被调用（`application.cc:1488`），写错 = 所有语音轮结束后的首页 chrome 全局回退。
2. 目标区域是冻结锚最密的显示区：`kidpal_voice_apply_look`（`lcd_display.cc:1551`）与 `kidpal_chrome_mid_sync_locked`（`:2175`）互为区域切取锚，至少 5 件冻结验收依赖（chrome_ghost / keybar_three_slot / record_session_live / voice_round_ui / char_window_overlay）。
3. 修复本体**无 host 行为齿**：`lcd_display.cc` 是设备专有编译单元，host 只能给源锚；行为判分位在真机人眼。命中「all-mock acceptance」+「state machines with user impact」→ high；单向守卫禁止配 lite。

## 根因（含对 debt 建议的更正）

- 提醒弹窗物理载体 = 复用语音轮整页骨架（K4 overlay-unify）。`kidpal_chrome_mid_sync_locked()` 里 `g_kidpal_mid_mode == 1` **同时门控三处**：
  - `:2184-2186` `reminder_shell` 定义；
  - `:2188-2204` pose 显隐（`mid_mode==2` 分支无条件隐 pose）；
  - `:2229-2231` `voice_live`——**整页骨架容器（`g_kidpal_voice_page`）的开关**，提醒弹窗就画在它里面（`kidpal_lcd_reminder_show` 写 `g_kidpal_voice_answer_label`）。
- 进 idle 时 `SetStatus(STANDBY)` 无条件置 `g_kidpal_mid_mode = 2`（`lcd_display.cc:2304`，全仓唯一 `=2` 写点）→ 外壳被隐；但 `KIDPAL_LAYER_REMINDER` 仍在层栈顶、keybar 场景仍 REMIND。
- **更正**：只把 `reminder_shell` 的 mid_mode 依赖去掉**弹窗仍然不亮**（voice_live 仍为 0、pose 仍被隐）。必须走「守住唯一 `mid_mode=2` 写点」。
- **另一新发现**：提醒 TTS 期间 `LcdDisplay::SetChatMessage` 的 `role=="assistant"` 分支（`lcd_display.cc:1342-1348`）会覆写同一个 `g_kidpal_voice_answer_label`。只在 STANDBY 重跑 `apply_look` 不写 answer label，弹窗会留下 TTS 转录而非「HH:MM 事项」——因此必须**重跑 `kidpal_lcd_reminder_show`**。
- 键帽滞留的解释：提醒关窗路径 = 板级 `keya_overlay_consume` → `kidpal_reminder_key` 返 DISMISS → `kidpal_render_node_dismiss_front_overlay()` → 前台桥 `KidPalVoiceChromeFront` **同时**重跑 chrome sync 与 `kidpal_keybar_sync_locked()` → overlay_top=0 → 页槽表（`keybar.c:41-45` 基层忽略 scene 入参）。这正是真机「按 BOOT 后键帽正常」的机制。

## 修法（architect 裁决）

取「守 STANDBY 写点 + 重断言」，不取「sync 内解耦」：

```c
} else if (strcmp(status, Lang::Strings::STANDBY) == 0) {
    if (kidpal_render_node_front_is_reminder() == 1) {
        kidpal_alert_t a;
        if (kidpal_reminder_shown_alert(kidpal_reminder_default(), &a) == 1) {
            kidpal_lcd_reminder_show(&a);                /* 文案 + 骨架 look + sync 全量重断言 */
        } else {
            kidpal_voice_apply_look(KVST_SCENE_REMIND);  /* 降级：只重断言外观 */
        }
    } else {
        g_kidpal_mid_mode = 2;                           /* 既有语义逐字保留 */
        if (lvgl_port_lock(30000)) { kidpal_chrome_mid_sync_locked(); lvgl_port_unlock(); }
    }
}
```

- 锁安全：基类 `LvglDisplay::SetStatus` 的 DisplayLockGuard 返回时已释放；`reminder_show` / `apply_look` 各自取放锁、递归互斥、无嵌套死锁。
- 层栈无副作用：推 REMINDER 是 mcp_server 的事；`kidpal_lcd_reminder_show` 重复调用幂等。
- 反 fork 对齐：RM-A1 tooth 1 是 `n >= 1`，新增第二处 `apply_look(KVST_SCENE_REMIND)` / `reminder_show` 消费合法且强化「不另立第二渲染源」。

## 包边界

- **动**：`lcd_display.cc` 的 `LcdDisplay::SetStatus` STANDBY 分支（一处）+ `reminder_overlay_unify.acceptance.c` 新增一个 TEST_CASE（含 REVISION LOG 条目）。
- **不动**：`kidpal_chrome_mid_sync_locked` 的三处判据；`kidpal_voice_apply_look` 的 reminder_persist 早退守卫（`:1568-1572`）；`application.cc:1524` 的键帽复位豁免守卫（SCR-A4 冻结项）；`keybar.c` / `reminder_page.c` / `kidpal_render_node.cc`；两个函数签名与相对位次；**不新增关窗路径 scene 复位**（零行为收益，且邻近两处冻结锚）。
- **区域锚红线**：不得在 `kidpal_voice_apply_look`（:1551）与 `kidpal_chrome_mid_sync_locked`（:2175）之间插入任何新函数定义——该区间被 4 件冻结验收当作「apply_look 区」切取。修复体在 `SetStatus`（:2284 之后），本就在两锚之外。

## changeManifest

```
firmware/main/display/lcd_display.cc
firmware/main/test/reminder_overlay_unify.acceptance.c
docs/debt/tech/TECH-261205-reminder-popup-dismiss-on-idle.md
docs/debt/tech/TECH-261014-post-speak-listening-lingering.md
```

`firmware/main/test/host_app/main/CMakeLists.txt` 不入清单（扩既有已登记件，无新文件）。

## 验收断言（RM-A10；原计划 id RM-A9 因与既有 suite-gate 冲突改名）

- **正锚 a**：`SetStatus` 的 STANDBY 区内 `kidpal_render_node_front_is_reminder(` >= 1，且 `kidpal_lcd_reminder_show(` 或 `kidpal_voice_apply_look(KVST_SCENE_REMIND` >= 1。
- **正锚 b**：全文件 `g_kidpal_mid_mode = 2` **恰 1 处**，且不在 STANDBY 区提醒守卫之前（钉「唯一写点已被守住」）。
- **负锚 c**：`kidpal_chrome_mid_sync_locked` 区内 `g_kidpal_mid_mode == 1` 出现次数**不得增加**（防走 A 方案双写判据）。
- **行为齿（既有 must-stay-green）**：`keybar_three_slot` 基层忽略 scene（`:691-694`）；`reminder_overlay_unify` RM-A2 / RM-A6 / RM-A1；`chrome_ghost` CG-A1；`session_channel_resident` SCR-A4。
- **可选行为齿**：`kidpal_reminder_shown_alert` 在 `receive + mark_rendered` 后回读同一 title/fire_at（`reminder_page.c` 纯逻辑、host 可编，能真跑）。

## 真机项（一条测试提醒即可复现，与 TECH-261014 提醒轮同轮四项）

1. 提醒语音播完 `speaking -> idle` 后**弹窗仍在屏**（期望 `chrome_mid_sync mid_mode=1 front=0 reminder=1 voice_live=1`，不再出现 `mid_mode=2 reminder=0`）。
2. 键帽仍为「知道了 / 关闭」。
3. **弹窗内容仍是「HH:MM 事项」，不是 TTS 播报转录**（re-show 形态专属验证项）。
4. 按 BOOT/KEY 关窗后弹窗消失、键帽回当前页页槽、首页 chrome 干净。
5. 回归：普通问答轮播完回 idle 首页干净；提醒压查字窗层级序（REMINDER 最高）；录音态提醒延后到收尾才弹（RM-A3）。
6. 复验后把四项结果 append 进 `TECH-261014-post-speak-listening-lingering.md`（该条闭账条件 = 四项全过）。

## 风险 / 顺序

- riskTier high → supervisor 会升级 human，设计内，不降档。
- lane B 建议序：3a → **本包** → 3b；3b 可搭本包持板会话顺带看屏。