# input-brief · 261212-deploy-observability-live-fix

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-11T20:13:53.727Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261212-deploy-observability-live-fix/taskpackage.json` · subsystem: server/deploy（engine_patch_check.py / tts_probe.py / deploy.sh / provider.config.yaml / apply-xiaozhi-overlay.sh / README）+ server/tests + server/acceptance · rigor: lite
> **改动指令源 = plan.md**：`delivery/taskpackages/261212-deploy-observability-live-fix/plan.md`（bug 类包——本 brief ①b 为指针形态，真实改动指令在此）。

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `server/deploy/README.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261211-deploy-observability-batch.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261212-deploy-observability-live-fix/plan.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/TECH-261012-edgetts-403-hotpatch.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261211-deploy-observability-batch/pod-retro.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261211-dashscope-tts-backup/pod-retro.md（NIT 5 = overlay 注释插值密钥）` | — | （文件不存在） | — | missing |

## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

本包声明 **exempt**（不适用跨端对端阅读）：

> 服务端运维脚本与引擎配置面单端变更：设备下行仍为引擎既有 Opus 帧、wire 零新形状；变更只涉及核验脚本的默认路径解析、探针密钥来源、部署脚本输出语义、备份音色配置值与渲染注释。无固件消费面、无 front 代码变更。live 消费方 = systemd timer / verify-deploy / 引擎 TTS provider；部署走既有 manifest 通道 + --first-run，切换演习归主线程 + human 持板。

豁免理由留痕，integrator / loop-retro 可事后复核；如复核认定实有对端面，回灌 counterparts 条目并重跑本脚本。

## ③ 先例（同 subsystem 已 merged 包，封顶 3 个，按 changeId 日期前缀倒序）

| 先例包 | 冻结验收文件 |
|---|---|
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
- **info · whole-document** · ref=`delivery/intake/261211-deploy-observability-batch.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261211-deploy-observability-batch.md
- **info · whole-document** · ref=`delivery/taskpackages/261212-deploy-observability-live-fix/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261212-deploy-observability-live-fix/plan.md
- **info · whole-document** · ref=`docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md
- **info · whole-document** · ref=`docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md
- **info · whole-document** · ref=`docs/debt/tech/TECH-261012-edgetts-403-hotpatch.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/TECH-261012-edgetts-403-hotpatch.md
- **info · whole-document** · ref=`delivery/taskpackages/261211-deploy-observability-batch/pod-retro.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261211-deploy-observability-batch/pod-retro.md
- **warning · missing-ref** · ref=`delivery/taskpackages/261211-dashscope-tts-backup/pod-retro.md（NIT 5 = overlay 注释插值密钥）`：ref 指向的文件不在磁盘上：delivery/taskpackages/261211-dashscope-tts-backup/pod-retro.md（NIT 5 = overlay 注释插值密钥）（引用腐坏——验收文件/冻结件/文档可能已迁移或归档，起包期核对 intake 四问）

