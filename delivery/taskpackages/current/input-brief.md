# input-brief · 261212-simulator-lvgl-version-gate

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-12T07:25:01.042Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261212-simulator-lvgl-version-gate/taskpackage.json` · subsystem: tools/simulator（LVGL 模拟器版本校验脚本 + 工程同步脚本 + 快照回归脚本 + MSBuild 工程） · rigor: lite

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `tools/simulator/regenerate-vcxproj-lvgl.mjs` | — | 无锚点（整文件） | — | bare |
| `tools/simulator/tests/verify_p1_regression.mjs` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261212-simulator-lvgl-version-gate/plan.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | — | 无锚点（整文件） | — | bare |
| `docs/architecture.md` | — | 无锚点（整文件） | — | bare |
| `tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj` | — | 无锚点（整文件） | — | bare |
| `firmware/dependencies.lock` | — | 无锚点（整文件） | — | bare |

## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

本包声明 **exempt**（不适用跨端对端阅读）：

> 纯本地开发工具变更：校验脚本只读两个文件并打印结果，不触 wire、不触设备、不触云端；无固件或服务端消费面。

豁免理由留痕，integrator / loop-retro 可事后复核；如复核认定实有对端面，回灌 counterparts 条目并重跑本脚本。

## ③ 先例（同 subsystem 已 merged 包，封顶 3 个，按 changeId 日期前缀倒序）

（无同 subsystem 的已 merged 先例包）

## ④ 清单外阅读申报（超读是常态动作，不申报才是问题）

交付报告须原样带下表回传。清单外阅读**允许**；空表 = 本次未超读。planner 据非空表落一条 `over-scan` friction（advisory 记账，绝不当门）。

| 清单外文件 | 原因（一句话） |
|---|---|
| （无） | — |

## ⑤ 跨包承接面（上游登记的、**承接包 = 本包**的跨包行为）

`none` —— 两写面（包面 `taskpackage.json` / workstream `decision-coverage.json`）中无「承接包 = 本包」的登记。

`none` 是**结论**、不是省略：若你确信本包该承接某项跨包行为而上游未登记，写进 ④ 超读申报段并回报 planner（那正是本路要消的那类缝）。

## ⑥ 非阻断 advisory 明细（终端只打汇总；此处保留定位）

- **info · whole-document** · ref=`docs/contracts/interface-contract.md`：Markdown 整文件引用（不自动猜章节）：docs/contracts/interface-contract.md
- **warning · bare-non-markdown** · ref=`tools/simulator/regenerate-vcxproj-lvgl.mjs`：ref 无锚点，清单退化为整文件引用：tools/simulator/regenerate-vcxproj-lvgl.mjs（非 Markdown 路径不适用文档豁免，起包期核对引用形态）
- **warning · bare-non-markdown** · ref=`tools/simulator/tests/verify_p1_regression.mjs`：ref 无锚点，清单退化为整文件引用：tools/simulator/tests/verify_p1_regression.mjs（非 Markdown 路径不适用文档豁免，起包期核对引用形态）
- **info · whole-document** · ref=`delivery/taskpackages/261212-simulator-lvgl-version-gate/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261212-simulator-lvgl-version-gate/plan.md
- **info · whole-document** · ref=`docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md
- **info · whole-document** · ref=`delivery/workstreams/tech-debt-reduction/task_plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/tech-debt-reduction/task_plan.md
- **info · whole-document** · ref=`docs/architecture.md`：Markdown 整文件引用（不自动猜章节）：docs/architecture.md
- **warning · bare-non-markdown** · ref=`tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj`：ref 无锚点，清单退化为整文件引用：tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj（非 Markdown 路径不适用文档豁免，起包期核对引用形态）
- **warning · bare-non-markdown** · ref=`firmware/dependencies.lock`：ref 无锚点，清单退化为整文件引用：firmware/dependencies.lock（非 Markdown 路径不适用文档豁免，起包期核对引用形态）

