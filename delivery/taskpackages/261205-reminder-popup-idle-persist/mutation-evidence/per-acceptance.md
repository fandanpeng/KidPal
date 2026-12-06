# 变异取证 · 261205-reminder-popup-idle-persist（提醒弹窗 idle 后驻留）

> 执行者 = builder（dispatch：实现轮）；落盘 = planner（builder 对 `delivery/taskpackages/**` 无写权，按派发书硬约定③代落）。
> 还原方式 = 工作树写回原修复形态 + 复跑比对（实跑 A1 变异后已还原并复跑回基线）。
> 命令基准：host = 仓根起 `MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build` 建 + `bash -lc 'cd /mnt/c/AI/KidPal-pod-m2 && ./firmware/main/test/host_app/build/host_infra_test.elf'` 跑。

## 一、实现落点基线

- 唯一实现改动：`firmware/main/display/lcd_display.cc` 的 `LcdDisplay::SetStatus` STANDBY 分支 + 顶部补 `kidpal_lcd_reminder_show` 前置声明（+22/−7）。
- 基线（修复后）测试：`344 Tests / 3 Failures / 0 Ignored`（3 红 = 上游存量 `p1_auxbar_style` AB-A1/A2/A4）；RM-A10 TEST 10/11/12 全 PASS。
- 红基线（修复前）：`344 Tests / 5 Failures`（+RM-A10 正锚 a/b 双红，实跑于 acceptance-author 冻结轮）。

## 二、变异表

| # | Acceptance | 精确变异 | 转红测试 | 实跑/设计 | 还原 |
|---|---|---|---|---|---|
| A1 | RM-A10 正锚 a | 删修复体：STANDBY 还原为 `g_kidpal_mid_mode = 2; if (lvgl_port_lock(30000)) { kidpal_chrome_mid_sync_locked(); lvgl_port_unlock(); }`（去守卫+去重断言） | TEST 10 tooth1（front_is_reminder=0）+ tooth2（reminder_show/apply_look=0/0）；**同时 TEST 11 FAIL** | **实跑**：344 / 5 Failures；还原后复跑 344 / 3 | 已还原，复跑比对一致 |
| A1b | RM-A10 正锚 a | 仅删 `reminder_show`+`apply_look` 两行、保留空 `if (front_is_reminder()==1){}` 守卫 | TEST 10 tooth2（重断言 0/0），tooth1 仍过 | 设计（A1 更严，已覆盖双 tooth） | — |
| B1 | RM-A10 正锚 b | 把唯一 `g_kidpal_mid_mode = 2;` 移回守卫前 | TEST 11 tooth2（p_write < p_guard） | 设计（A1 实跑令 TEST 11 FAIL 佐证） | — |
| B2 | RM-A10 正锚 b | 复制第 2 处 `g_kidpal_mid_mode = 2;` | TEST 11 tooth1（恰 1 处 → 2） | 设计 | — |
| B3 | RM-A10 正锚 b | 删 `kidpal_render_node_front_is_reminder()` 守卫 | TEST 11 tooth2（p_guard==NULL） | 设计 | — |
| C1 | RM-A10 负锚 c | 在 `kidpal_chrome_mid_sync_locked` 区内新增一处 `g_kidpal_mid_mode == 1` 判据 | TEST 12（区计数 3→4 > 基线 3） | 设计（负锚本性基线即绿，判别力靠 mutation） | — |

## 三、诚实申报

1. **负锚 c 基线即绿是设计**：`g_kidpal_mid_mode == 1` 计数的「不得增加」是负面守卫，基线（现 3 处、无增加）逻辑上只能绿；其判别力由变异 C1（新增 A 方案双写判据 → 3→4 转红）承载，不是空过。故 RM-A10 三条结构锚的**基线红**恰 2 条（正锚 a/b），负锚 c 基线绿。
2. **A1 实跑变体同时令 TEST 10 与 TEST 11 FAIL**（344/5），证明两正锚真实判别力；还原后复跑回 344/3。
3. B1/B2/B3/C1 为设计变异（未逐条实跑重建），落在上表「设计」列；A1 实跑已覆盖正锚 a/b 的主判别路径。
4. `RM-A10-DEV`（真机人眼五项）：无 host 齿、无 host mutation；判分位在 human 持板真机轮，mutation 面记 `N/A (live-manual)`。