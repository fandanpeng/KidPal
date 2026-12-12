# dispatch-progress · builder · 261212-simulator-lvgl-version-gate

## 已完成段落

- [x] 读齐输入（brief / plan / 冻结验收件 / taskpackage changeManifest）。
- [x] 新增 `tools/simulator/tests/check_lvgl_version.mjs`：导出 `checkLvglVersion()` / `formatMessage()`，
      三值退出（0 一致 / 1 不一致 / 2 无法校验），仅 fs+正则，环境变量 `KIDPAL_LVGL_LOCK` / `KIDPAL_LVGL_HEADER`
      覆盖路径，仓根由脚本位置推导。
- [x] `tools/simulator/regenerate-vcxproj-lvgl.mjs`：在任何目录遍历与写入之前调用判定；不一致/无法校验非零退出（1/2）；
      一致时打印 OK 行并继续。头注释同步。
- [x] `tools/simulator/tests/verify_p1_regression.mjs`：像素比对之前调用判定，失败时先输出一条 `FAIL` 行
      （含 `firmware=<ver>` 与 `simulator=<ver>`）并计入 failures；头注释同步。
- [x] `LvglWindowsSimulator.vcxproj`：末尾新增 `<PropertyGroup>`（可覆盖路径属性）+ `BeforeTargets="Build"` 的
      `Exec` 目标，映射到 `KIDPAL_LVGL_LOCK` / `KIDPAL_LVGL_HEADER`；BOM+CRLF 保持，仅 +8 行。
- [x] 冻结验收件 `lvgl_version_gate.acceptance.mjs` 跑通：LVG-A1a/A1b/A2a/A2b/A3/A4a/A4b/A5/A6 全 PASS，exit 0。
- [x] 边界自测：无版本宏头文件→2；两段版锁→2；MAJOR 漂移→1。

## 已落盘路径

- tools/simulator/tests/check_lvgl_version.mjs（新增）
- tools/simulator/regenerate-vcxproj-lvgl.mjs（修改，+11 行）
- tools/simulator/tests/verify_p1_regression.mjs（修改，+13 行）
- tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj（修改，+8 行）

## 下一步

- 交 planner / verifier：跑验收件复现绿态；LVG-A7（MSBuild 绿/红各一次）合并后在主 checkout 实跑。