# dispatch-progress · acceptance-author · 261205-reminder-popup-idle-persist

- 角色：acceptance-author（验收作者）
- 时间：2026-12-05
- 工作树：C:/AI/KidPal-pod-m2（分支 dev/pod-m2）
- 状态：**冻结件已落盘 + 红基线已确认**（待 planner 回填 taskpackage 后交 builder）

## 已完成

1. 读 plan.md / taskpackage.json / input-brief.md / S-F1.4 / lcd_display.cc 现状
   （`LcdDisplay::SetStatus` STANDBY 分支、`kidpal_chrome_mid_sync_locked`、
   `kidpal_voice_apply_look`、`kidpal_lcd_reminder_show`）。
2. 解决 id 冲突：**RM-A9 已被既有 host runner 终跑 suite-gate 占用**（TEST 8 + 文末
   「RM-A9 终跑判读」段），本包新验收改用 **RM-A10**，真机项 **RM-A10-DEV**。
3. 在唯一可写实现面 `firmware/main/test/reminder_overlay_unify.acceptance.c` 追加：
   - TEST 10（RM-A10 正锚 a）：STANDBY 区内 `kidpal_render_node_front_is_reminder(`
     >=1 且（`kidpal_lcd_reminder_show(` 或 `kidpal_voice_apply_look(KVST_SCENE_REMIND`)
     >=1。
   - TEST 11（RM-A10 正锚 b）：全文件 `g_kidpal_mid_mode = 2` 恰 1 处且该写点在 STANDBY
     区提醒守卫之后。
   - TEST 12（RM-A10 负锚 c）：`kidpal_chrome_mid_sync_locked` 区内
     `g_kidpal_mid_mode == 1` <= 冻结基线 3（按「签名第 2 次出现=定义」切区，CRLF 无关）。
   - RM-A10-DEV coverage marker 行 + 文末「RM-A10-DEV 真机证据要求」段（真机人眼项，
     host 不造伪断言，照 RM-A8 范式）。
   - 文件头 REVISION LOG 追加 2026-12-05 条目。既有 TEST 1~9 零改动（纯追加）。
4. 红基线实跑（host ELF）：**344 Tests / 5 Failures / 0 Ignored**。
   - 新增 3 条结构锚中：正锚 a RED、正锚 b RED（= 给 builder 的红），负锚 c 基线即绿
     （负面守卫本性，判别力靠 mutation）。
   - 既有 3 条存量美术红不变：AB-A1 / AB-A2 / AB-A4（`p1_auxbar_style.acceptance.c`）。
   - C 类冻结编译通道 error 为零（build exit 0）。

## 已落盘文件

- `firmware/main/test/reminder_overlay_unify.acceptance.c`（TEST 10-12 + RM-A10-DEV
  段 + REVISION LOG，纯追加）
- `delivery/taskpackages/261205-reminder-popup-idle-persist/dispatch-progress-acceptance-author.md`（本文件）

## 下一步（planner）

1. 回填 taskpackage.json：`acceptance[]` 把 `RM-A9` 改 `RM-A10`、`RM-A9-DEV` 改
   `RM-A10-DEV`；`redBaselineCommand` / `redBaselineResult` 按交接报告逐字转写；
   `knownRedFloor` 记 3 条美术红。
2. 交 builder：按 plan.md 修法实现 `lcd_display.cc` STANDBY 分支，令正锚 a/b 转绿、
   负锚 c 保持绿、其余零新增红。
3. 风险：plan/taskpackage 原定「三条结构锚均 RED」与负锚 c 的负面本性冲突——c 是
   must-stay-green 守卫，已在交接报告如实申报，请 planner 据此回填（勿把 c 记成红）。