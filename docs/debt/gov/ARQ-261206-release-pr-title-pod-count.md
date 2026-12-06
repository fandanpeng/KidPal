---
id: ARQ-261206-release-pr-title-pod-count
title: release-pr --publish 的 PR 标题在 dev lane 写死「N 个 Pod 合并」，应改为本次 PR 的一句话摘要
domain: gov
status: deferred
severity: SHOULD
owner: architect
trigger: 下次 --publish 出 dev-lane 标题时并批；或下次动 release-pr.mjs 标题推导逻辑时顺手（与 ARQ-261027-publish-diverged-shell-reconcile 同文件，可并批）
opened: 2026-12-06
paths: [.claude/scripts/release-pr.mjs]
source: [https://github.com/fandanpeng/KidPal/pull/67, delivery/taskpackages/261205-reminder-popup-idle-persist/pod-events.jsonl]
---

**证据**：`.claude/scripts/release-pr.mjs:146-152` 的 `derivePrTitle` 在 dev lane 分支（`changeIds.length > 0`）恒返回 `release(<ymd><suffix>): ${changeIds.length} 个 Pod 合并`——只看 Pod 数、不看内容。PR #67 实测标题 = `release(261206): 1 个 Pod 合并`（human 2026-12-06 反馈「又是一个『1 个 Pod 合并』」）。脚本**已支持** `--title` 覆盖（`release-pr.mjs:11`、`:796`），但默认仍产计数门面；已用 `gh pr edit 67 --title "fix(firmware): 提醒弹窗播完回 idle 后驻留（RM-A10 · 261205-reminder-popup-idle-persist）"` 手工补救。

**影响面**：每次 dev-lane `--publish` 生成的 PR 标题都丢失语义（只剩 Pod 数），human 在 GitHub 上无法从标题判断这批改了什么；对所有 dev 包发布复现。不修的代价 = 持续人读成本 + 靠每次手动带 `--title` 兜（易漏，本 PR 即漏例）。gov lane 已有「点名治理批」的正向配对自检（`release-pr.mjs:713-724`），dev lane 缺同等待遇。

**建议改动**（候选，交 review、不自批）：将 `derivePrTitle` 的 dev-lane 分支改为带 changeId——单包 → `release(<ymd>): <changeId>`；多包 → `release(<ymd>): <首 changeId> 等 N 个`。可选增强：若能读该 Pod 的 `taskpackage.json` 的 `story` 一句，进一步用其作摘要。自检夹具（`release-pr.mjs` 内 `dev-lane-title` 断言，`:726-731` 等）改后同步更新期望值。

**风险**：riskTier: low——纯 PR 标题文面，零实现 / 门语义变更；改动仅 `release-pr.mjs` 的标题推导 + 对应自检期望值；`--title` 覆盖路径与 `planPrCreate`/`publishFlow` 主流程不变。