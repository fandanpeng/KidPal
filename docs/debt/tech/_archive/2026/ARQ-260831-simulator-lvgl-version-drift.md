---
id: ARQ-260831-simulator-lvgl-version-drift
title: 模拟器↔固件 LVGL 版本错位是常驻风险（本次 9.5→9.3 已对齐，构建期校验待自动化）
domain: tech
status: closed
severity: SHOULD
owner: ""
trigger: 固件 LVGL 组件锁变更 / 下次 simulator 相关 dev-loop 包立项（补构建期版本校验）
opened: 2026-08-31
closed: 2026-12-12
closedBy: "261212-simulator-lvgl-version-gate（tech-debt-reduction W4 项 16）"
paths: []
source: 260830-arch-review-ui-impl-strategy（PROPOSAL §2 T3 + §8.2-V1）
---

TP-C（260831-simulator-lvgl-align，2026-09-01）已把模拟器 LVGL 降到 9.3.x 与固件同版（`lv_version.h` 三号一致 + MSBuild exit 0 编译通过），本次 9.5 vs 9.3 错位已消除。残余 = 「版本对齐的构建期校验」仍未做成自动门：模拟器↔固件 LVGL 版本同步眼下靠人工记得，固件每次升 LVGL 组件锁仍可能无声再漂。原风险实证保留备查（详见 ARQ-260831-i1-indexed-asset-on-device）：9.5 软件渲染的 I1 索引图像路径绕过调色板——「模拟器结论不直接当真机结论」纪律仍须双端同资产验证。建议下次 simulator 相关包落地时，把「`lv_version.h` 三号 == 固件 dependencies.lock」做成构建期断言。

2026-12-12 追注（机械校验已落仓内，待合并后在主 checkout 实跑）：`261212-simulator-lvgl-version-gate` 已把上述「构建期断言」做成实体——新增 `tools/simulator/tests/check_lvgl_version.mjs`（三段版本 MAJOR.MINOR.PATCH 完全相等才通过；三值退出 0 = 一致 / 1 = 不一致 / 2 = 无法校验，恒不把「无法校验」当通过；只读 `firmware/dependencies.lock` 的 `lvgl/lvgl` 条目与模拟器 `tools/simulator/LvglPlatform/lvgl/lv_version.h`，路径可经环境变量 `KIDPAL_LVGL_LOCK` / `KIDPAL_LVGL_HEADER` 覆盖），并在三个时机调用：① 工程文件重生成 `regenerate-vcxproj-lvgl.mjs`（任何目录遍历与写入之前）；② 快照回归 `verify_p1_regression.mjs`（像素比对之前，失败先输出 `FAIL` 行并计入 failures）；③ 模拟器构建 `LvglWindowsSimulator.vcxproj` 的 `BeforeTargets="Build"` 目标（属性可覆盖以便本地验红）。三处共用同一判定函数，不另造路径入口。冻结验收 LVG-A1a..A6 本机 9/9 PASS（含 A1b 对主 checkout 真实头文件 9.3.0）、final 终验含 ESP-IDF 真编译全绿。**本条目 status 维持 `accepted-risk` 不变**：LVG-A7（MSBuild 绿、红各一次）只能在合并后于主 checkout 实跑（工程在求值期即导入 `LvglPlatform` 属性文件，Pod 工作树无此目录），证据落本包 `live-evidence.md` 后才具备结项条件；status 翻转归主线程。今日两侧实测仍一致：模拟器 `lv_version.h` = 9.3.0，`dependencies.lock` 的 `lvgl/lvgl` = 9.3.0。

**闭账（2026-12-12，主线程，tech-debt-reduction W4 项 16）**：构建期校验已落地并经合并后实跑验证。实现包 `261212-simulator-lvgl-version-gate`（② 单包 Lite / low）已合并本地 main（合并提交 `bc900cb8`，并随 PR #85 合入远端）：新增校验脚本 `tools/simulator/tests/check_lvgl_version.mjs`，比对模拟器 `lv_version.h` 与固件依赖锁定文件里 LVGL 的三段版本，完全相等才通过；不一致退出 1，无法校验退出 2。校验挂在三个时机：升降级后同步工程文件的脚本（写入前）、快照回归脚本（像素比对前）、模拟器工程的构建前目标。合并后在主 checkout 实跑：正常构建退出 0（固件与模拟器均为 9.3.0），用改成 9.5.0 的样例头文件时构建退出 1 并打印两边版本；证据见该包 `live-evidence.md`。残余提示：两侧版本将来升级时必须一起升，校验会在只升一侧时报错。
