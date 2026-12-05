# docs-delta — 261205-session-watch-entry-race

> 产物方 = integrator（Step 2 docs-sync + Step 4 范围圈定 + Step 8 closeout）。本包 `docsSyncRequired=true`、`docsOwner=integrator`。docs-sync 面结论在本文件；承重人类安全判断 prose 见同目录 `review-packet.md`。
> 结论：**spec 面零漂移（`docs/requirements.md` / `docs/architecture.md` 零 diff）；契约面零改动（`docs/contracts/**` 零 diff）**；本包文档面改动 = 两条 debt 条目的 append 收口注记 + 包自身制品，全部落在 `changeManifest` 与包制品面内。

## 1. 本包改动面总览（`git diff add8e8c6 -- docs/`）

| 文件 | 变更 | 性质 | 对账面 |
|---|---|---|---|
| `docs/debt/tech/TECH-261203-session-watch-not-reset-on-toggle.md` | +append 一段「收口注记」 | 未结决策项账本正文 append（append-only、status 维持 `deferred`、不结项） | changeManifest 已列 |
| `docs/debt/tech/TECH-261014-session-end-channels-unwired.md` | +append 一段「方向①收口注记」（对齐其既有「方向①载体更正」段） | 同上 | changeManifest 已列 |

- **spec 面**：`git diff add8e8c6 -- docs/requirements.md docs/architecture.md` = 空。本包恢复 §2.1（:42）「①60s 无语音超时关闭」的**既有规定行为**，非新需求、非架构变更；故 spec 零改动、无需交 architect 更新（无 `ARQ-260929-docs-sync-spec-handoff` 触发）。
- **契约面**：`git diff add8e8c6 -- docs/contracts/` = 空。`[S8]`（voice watch 复位分派冻结文本）属验收件内文，非 `docs/contracts/**`；主选修法连 `[S8]` 都无需修订（`NO_CONTRACT_CHANGE`）。
- **server 面**：`git diff add8e8c6 -- server/` = 空。

## 2. 两条 debt 条目的收口注记（append-only，不删旧行）

- **`TECH-261203-session-watch-not-reset-on-toggle`**：append「收口注记（`261205-session-watch-entry-race`，integrator 2026-12-05）」——记录根因实读更正为事件序竞态、修复落 `application.cc` CLOCK_TICK 块、冻结验收 `SCR-A16`、红基线 341/4 → 修复后 341/3、**闭账条件 = 该包 device-round 第①项真机通过、闭账由主线程在真机 PASS 后处理**。原文末段未改（仅因原文件无尾换行，diff 呈现为末行重写；正文逐字保留）。
- **`TECH-261014-session-end-channels-unwired`**：append「方向①收口注记」，对齐其既有「方向①载体更正」段——记录方向①残余缺陷（`quiet_s` 入口事件序竞态）由本包承担、冻结验收 `SCR-A16`、闭账条件与该包 device-round 第①项一致。frontmatter `status` 维持 `deferred`，**未翻 `accepted`**（status 语义待真机 PASS 后由主线程闭账，integrator 不自行结项）。

> docs-sync 闸（`docMentionsAcceptance`）判据 = `docRefs[]` 每份须提及至少一个 acceptance id（`SCR-A16` / `SCR-A16-DEV`）。修复前两份 debt 条目零 `SCR-A16` 字样 → 红；append 后两份均命中 → 绿（见 §4）。

## 3. 包自身制品面（非实现面，归 launch / 收口）

- `delivery/taskpackages/261205-session-watch-entry-race/taskpackage.json` + `delivery/taskpackages/current/taskpackage.json`：planner finalize（`acceptance` 重构 = `SCR-A16` 正锚 a/b + `SCR-A16-DEV`(structural)；`mutationEvidence.perAcceptance` 填 a/b 两条；`knownRedFloor` / `redBaselineResult` / `docsOwner` 填）。两文件逐字一致（已 diff 核对 IDENTICAL）。
- `delivery/taskpackages/261205-session-watch-entry-race/launch-card.md`（+38）：launch 面制品（base ref / deviceOutcome 申报 / 真机六项 / 合并发布边界）。
- `delivery/workstreams/tech-debt-reduction/progress.md`（+12）：workstream 进展 + 基线锚（2026-12-05 段）。
- `delivery/taskpackages/261205-session-watch-entry-race/test-scope.txt`（新）：final 范围圈定清单（integrator Step 4）。
- `delivery/taskpackages/current/verdict.json` + `delivery/taskpackages/261205-session-watch-entry-race/verify-runs.jsonl`：verify.mjs 程序 fs-write 投影（non-bearing / advisory）。

## 4. docs-sync 闸验证

- 修复前：`docs-sync-check.mjs` 红 = `docRefs do not mention any declared acceptance ids`（两份 debt 条目缺 `SCR-A16`）。
- 修复后：`docs-sync` PASS（`acceptance: [SCR-A16, SCR-A16, SCR-A16-DEV]`，`docRefs` 三份全部命中，`docsNoChangeReason: null`）。scoped + final 两相位均绿。

## 5. 结论

- docs-sync 面 **无需 spec/契约/架构更新**；两份 debt 条目 append 收口注记即满足 `docRefs` 提及 acceptance 的 docs-sync 判据。
- 闭账（status 翻转）不在本包 integrator 权限内，待 device-round 第①项真机 PASS 后由主线程处理。