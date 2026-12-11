# input-brief · 261212-ops-alert-coverage

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-11T23:42:58.821Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261212-ops-alert-coverage/taskpackage.json` · subsystem: server/deploy/openclaw-patch（ops_alert_gate.py / ops-alert.trigger.js）+ server/deploy/README.md + server/tests + server/acceptance · rigor: lite

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `server/deploy/README.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261212-ops-alert-coverage/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261211-deploy-observability-batch/live-evidence.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261212-deploy-observability-live-fix/live-evidence.md` | — | 无锚点（整文件） | — | bare |
| `server/deploy/openclaw-patch/ops_alert_gate.py` | — | 无锚点（整文件） | — | bare |
| `server/deploy/engine_patch_check.py` | — | 无锚点（整文件） | — | bare |
| `server/deploy/tts_probe.py` | — | 无锚点（整文件） | — | bare |

## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

本包声明 **exempt**（不适用跨端对端阅读）：

> 服务端运维脚本单端变更：闸只读状态件并写确认状态件，不触 wire、不触设备、不触 front；QQ 投递走既有 OpenClaw cron trigger 通道。无固件消费面。

豁免理由留痕，integrator / loop-retro 可事后复核；如复核认定实有对端面，回灌 counterparts 条目并重跑本脚本。

## ③ 先例（同 subsystem 已 merged 包，封顶 3 个，按 changeId 日期前缀倒序）

| 先例包 | 冻结验收文件 |
|---|---|
| 261212-deploy-observability-live-fix | `server/acceptance/test_deploy_observability_live_fix.acceptance.py` · `server/acceptance/test_dashscope_tts_backup.acceptance.py` |
| 261211-dashscope-tts-backup | `server/acceptance/test_dashscope_tts_backup.acceptance.py` |
| 261211-deploy-observability-batch | `server/acceptance/test_deploy_observability_batch.acceptance.py` |

封顶即上限：**不得再自行扩先例阅读面**（治「把先例读了个遍」长尾）。确需更多先例 → 写进超读申报段。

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
- **info · whole-document** · ref=`server/deploy/README.md`：Markdown 整文件引用（不自动猜章节）：server/deploy/README.md
- **info · whole-document** · ref=`delivery/taskpackages/261212-ops-alert-coverage/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261212-ops-alert-coverage/plan.md
- **info · whole-document** · ref=`delivery/taskpackages/261211-deploy-observability-batch/live-evidence.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261211-deploy-observability-batch/live-evidence.md
- **info · whole-document** · ref=`delivery/taskpackages/261212-deploy-observability-live-fix/live-evidence.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261212-deploy-observability-live-fix/live-evidence.md
- **warning · bare-non-markdown** · ref=`server/deploy/openclaw-patch/ops_alert_gate.py`：ref 无锚点，清单退化为整文件引用：server/deploy/openclaw-patch/ops_alert_gate.py（非 Markdown 路径不适用文档豁免，起包期核对引用形态）
- **warning · bare-non-markdown** · ref=`server/deploy/engine_patch_check.py`：ref 无锚点，清单退化为整文件引用：server/deploy/engine_patch_check.py（非 Markdown 路径不适用文档豁免，起包期核对引用形态）
- **warning · bare-non-markdown** · ref=`server/deploy/tts_probe.py`：ref 无锚点，清单退化为整文件引用：server/deploy/tts_probe.py（非 Markdown 路径不适用文档豁免，起包期核对引用形态）

