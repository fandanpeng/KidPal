# input-brief · 261210-schedule-skill-period-7-align

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-10T14:34:19.457Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261210-schedule-skill-period-7-align/taskpackage.json` · subsystem: server/deploy/openclaw-skills（workspace-kidpal 与 workspace-main 两份 kidpal-schedule-answer skill 的第 2 步取数列范围）+ server/acceptance（新冻结件 SPA 五齿） · rigor: lite

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | — | 无锚点（整文件） | — | bare |

## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

本包声明 **exempt**（不适用跨端对端阅读）：

> 纯 skill 文案对齐，零 wire、零固件消费面、零 front 代码；live 消费方 = ECS OpenClaw 两个 workspace agent（workspace-kidpal 板侧课表问答、workspace-main 家庭侧/QQ 入口），部署走既有 manifest 两条 verify=md5 条目（deploy.sh / verify-deploy.sh），live 复证归主线程部署轮。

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
- **info · whole-document** · ref=`docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md
- **info · whole-document** · ref=`delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md
- **info · whole-document** · ref=`delivery/workstreams/tech-debt-reduction/task_plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/tech-debt-reduction/task_plan.md

