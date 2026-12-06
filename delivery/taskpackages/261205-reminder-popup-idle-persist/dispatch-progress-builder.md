# dispatch-progress · builder — 261205-reminder-popup-idle-persist

> 代落 = planner（builder Write 未落盘，按派发书硬约定①代存）。

## 已完成
- 实现 `lcd_display.cc` SetStatus STANDBY 修复（守唯一 `g_kidpal_mid_mode = 2` 写点 + 提醒层置顶重断言），顶部补 `kidpal_lcd_reminder_show` 前置声明。
- 实跑 mutation A1（还原旧形态）验证 TEST 10/11 双红（344/5），已还原并复跑回 344/3。
- host 构建 BUILD_EXIT=0；套件 `344 Tests / 3 Failures / 0 Ignored`（3 = AB-A1/A2/A4 存量美术红）；RM-A10 TEST 10/11/12 全 PASS。

## 已落盘文件（工作树，未 commit）
- `firmware/main/display/lcd_display.cc`（唯一改动，+22/−7）

## 下一步
- planner 已代落 mutationEvidence 到 `mutation-evidence/per-acceptance.md` + taskpackage `mutationEvidence.perAcceptance[]`。
- verifier 跑 verify.mjs 判定；RM-X2 firmware 真目标编译由 verifier（VERIFY_FW_BUILD_REQUIRED=1）。
- 真机门 awaiting-human:real-device（RM-A10-DEV 五项 + TECH-261014 四项 append）。