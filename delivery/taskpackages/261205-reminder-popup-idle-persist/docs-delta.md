# docs-delta.md — 261205-reminder-popup-idle-persist

> 收口方 = integrator（Step 2 docs-sync + Step 4 范围圈定/final 终审 + Step 8 closeout）。本包 `docsSyncRequired = true`、`docsOwner = integrator`。本轮 docs-sync 面落点 = 两条 `docs/debt/tech/` 账本条目的 append 承接注记（见 §1）；spec 面（`docs/requirements.md` / `docs/architecture.md`）与契约面（`docs/contracts/**`）**零 diff、零回写义务**（见 §2–§3）。承重人类判断 prose 见同目录 `review-packet.md`。

## 1. `docsSyncRequired = true` 兑现：两条 debt 条目 append 承接注记

本包 `docRefs[]` = 两 debt 条目 + 本包 `plan.md`。按 TaskPackage `docsSyncReason`（docs-sync 归属 integrator closeout，`docs/debt` 写权归 integrator），本轮向两条 debt 条目追加承接段（**append-only，不改既有行**）：

| 文件 | 追加内容（提 RM-A10） | 状态影响 |
|---|---|---|
| `docs/debt/tech/TECH-261205-reminder-popup-dismiss-on-idle.md` | 「承接留痕（2026-12-06）」段：本条目由本包承接；实现落点 = `lcd_display.cc` `SetStatus(STANDBY)` 分支（+22/−7，守唯一 `g_kidpal_mid_mode=2` 写点 + 提醒层置顶重断言）；验收 = RM-A10 三条 host 结构锚 TEST 10/11/12 + 真机项 RM-A10-DEV；host 红基线 344/5 收敛为 344/3；闭账条件 = RM-A10-DEV 五项全过。 | **维持 `deferred`**（真机轮未跑，不结项） |
| `docs/debt/tech/TECH-261014-post-speak-listening-lingering.md` | 「承接留痕（2026-12-06）」段：本条「失败的一半」（弹窗驻留 + 键帽自愈）由本包以 **RM-A10** 承担修复、记实现落点；闭账条件不变 = 提醒轮四项全过；本轮 host 收口、真机未跑，**不结项**。 | **维持 `deferred`**（闭账条件 = 真机四项全过，未满足） |

- 两条 append 均不改既有行、不改 frontmatter 状态字段（`status: deferred` 保持不变）；真机轮通过后由后续轮同轮 append 结果并走 `debt-render.mjs` 归位 `_archive/`。
- 本包 `plan.md` 已由 planner 回填 RM-A10（原 RM-A9 因与既有 suite-gate id 冲突改名），本文件不重写。

## 2. spec 面零漂移

- 本包兑现既已冻结的需求 S-F1.4「提醒弹窗驻留到按键」（AC1）/ 键帽与关窗语义（AC2）/ 提醒层级（AC6），**spec 一个字不改**；逃生门 `NO_CONTRACT_CHANGE`（纯实现面回归，见 `plan.md` 头部）。
- `git diff --name-only b5863f55..HEAD -- docs/requirements.md docs/architecture.md` = 空；本包 `git diff --name-only b5863f55 -- docs/` 仅两条 debt 条目（§1），无 spec 文件。

## 3. 契约面零写权

- `git diff --name-only b5863f55 -- docs/contracts/` = 空。零 wire 变更（`crossEnd.exempt`：front alert_deliver/回执本轮已证正常，不在包内改）；契约面恒只读，本包零写权、无 `/arch-change` 触发。
- `contract-lint` 闸 final r5 PASS（仅一条既有断链 warning：260923 schedule-grid-cold-boot 的 CONTRACT-CHANGE-PACKET，非本包引入）。

## 4. ADR

- `adrRequired = false`：本包不改架构裁决，取的是既有 `chrome_mid_sync` 显隐纪律内的「守 STANDBY 唯一写点 + 重断言」形态（`plan.md` 修法节），不产新 ADR、无需归档。

## 5. 结论

`docsSyncRequired = true` 已兑现：两条 debt 条目 append 承接注记（提 RM-A10 + 实现落点 + 验收 + 红基线收敛 + 状态维持 deferred），spec / 契约零 diff、零回写义务；pod 内 docs-sync 义务 = 本文件 + 上述两次 append。真机轮结果 append（含 TECH-261014 闭账）待真机门（awaiting-human:real-device）闭合后由后续轮落地。