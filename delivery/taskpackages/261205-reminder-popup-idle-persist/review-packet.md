# Review Packet — 261205-reminder-popup-idle-persist

> 产物方 = integrator（Step 2 docs-sync + Step 4 范围圈定/final 终审 + Step 8 closeout）。本包 `rigor = full`、`riskTier = high`、`sourceType = regression`（workstream `tech-debt-reduction` lane B 第二包）。**本 Pod 未执行 merge、未 push、未跑 supervisor 门、未部署、未烧板、未做真机轮。** 本包 **不宣告真机收口、不 advance 里程碑、不合并**——真机门 = `awaiting-human:real-device`（RM-A10-DEV 五项），riskTier high 将触发 supervisor ESCALATE（设计内）。
> 承重人类判断 prose = 本文件；docs-sync 面结论见同目录 `docs-delta.md`。承重机器件 = `verifier-evidence/rounds/r5.json`（final 相位 verifier-round fact，`ok:true`、`observedGateExit:0`，`verifier-evidence-check` 复验 `factOk:true`）；`verdict.json` / `verification.json` = advisory 投影（non-bearing）；`current/verdict.json` 为脚本现推最新一轮投影（non-bearing）。

## Change Size

- **包级 base ref = `b5863f5563d8bac0583da23a184923a7161645f5`**（launch-card / planner 指定；不用 main）。
- **实现 + 验收面 diff（`git diff b5863f55 -- firmware/main/...`）= 2 件，+234 / −7**：
  - `firmware/main/display/lcd_display.cc`（+22/−7）：`LcdDisplay::SetStatus(STANDBY)` 分支改为「提醒层置顶时重断言、否则才置 `mid_mode=2`」+ 顶部补 `kidpal_lcd_reminder_show` 前置声明。
  - `firmware/main/test/reminder_overlay_unify.acceptance.c`（+212/−0）：纯追加 RM-A10 TEST 10/11/12 + RM-A10-DEV coverage marker + 文末真机证据要求段 + REVISION LOG 条目；既有 TEST 1~9 零改动。
- **docs 面 diff = 2 件，+13/−1**（append-only 承接注记，见 `docs-delta.md`）：`docs/debt/tech/TECH-261205-reminder-popup-dismiss-on-idle.md`、`docs/debt/tech/TECH-261014-post-speak-listening-lingering.md`（−1 = 原末行补尾换行，非改既有行）。
- **`git diff b5863f55 -- docs/contracts/` = 空；`-- docs/requirements.md docs/architecture.md` = 空；`-- server/` = 空**。
- **`changeManifest` 逐件对账**：实现/验收面 2 件 + docs 面 2 件，与 manifest（4 件）**逐件完全相等、差集 = ∅**；`change-manifest` 闸 final r5 PASS（`reconciledFaceCount` = 对账面 firmware 改动全在 manifest 内）。
- **test-scope 圈定清单落盘路径**：`delivery/taskpackages/261205-reminder-popup-idle-persist/test-scope-final.txt`（**12 条 host 验收件**）。合成源 = `detect_changes(project=C-AI-KidPal-pod-m2, since=b5863f55, direction=both, depth=2)` = changed_files 17（实现面 2 件）/ seed 3 / impacted_total 11（全在 `firmware/main/display`：`kidpal_render_node.front_is_reminder/front_layer`、`lcd_display.chrome_mid_sync_locked/keybar_sync_locked/lcd_reminder_show/voice_apply_look/voice_emblem_apply_locked/voice_v5_apply_locked`、`LvglDisplay.SetStatus`、`reminder_page.reminder_default`、`story_page.story_session_ctx_active`）∪ `acceptanceTestsFile`(1) ∪ blast radius 映射测试 ∪ 共享 seam ∪ 安全余量。**per-Pod 图索引可用，正常圈定（未降级）**。

## Verification Evidence

- **scoped 收口轮（verifier round 4，`verifier-evidence/rounds/r4.json`，invocationId `1bdb3cb4-894f-4727-b9a0-5f9b9fb85701`）**：8 闸全 PASS，`observedGateExit=0`、`ok:true`——`taskpackage-required` / `change-manifest`（manifestSize 4）/ `firmware-build`（真编译 build-pass）/ `contract-lint`（一条既有断链 warning）/ `acceptance-coverage`（RM-A10 ×3 + RM-A10-DEV 全覆盖）/ `mutation-check`（functional 3 + structural 1，零 warnings）/ `docs-sync` / `security`（`securityReviewRequired=false`）。
- **final bearing verification（verifier round 5，`verifier-evidence/rounds/r5.json`，invocationId `7a836b9c-0d4f-4ec9-b9ee-be09717156f6`）**：**10 闸全 PASS，`ok:true`、`observedGateExit=0`**：
  - 8 个 scoped 闸复跑全绿（`firmware-build` 真编译 75s PASS）。
  - `unit`（timing=full）：`ok:true`，但 `notExecuted:true` = 本仓固件无 `*.test.c`、server 无 pytest → executor-skipped（诚实绿，非假绿；代码级行为面由 acceptance 与真机承载）。
  - `acceptance`（timing=full）：`--scope-file` 圈定 12 条 host 验收件，`ok:true`（oracle-pass：本仓固件 acceptance 闸担保「有验收文件 ⇒ 有验收入口」不静默跳过，不担保 on-target 已过）。
  - `node .claude/scripts/verifier-evidence-check.mjs --change-id ... --phase final --round 5 --invocation-id ...`：`ok:true`、`factOk:true`、`observedGateExit:0`，exit 0。
- **host runner 面（据实现相位 builder 实跑，非 final 闸执行器）**：`344 Tests / 3 Failures / 0 Ignored`。3 红仅 `p1_auxbar_style.acceptance.c` 的 AB-A1 / AB-A2 / AB-A4 存量美术红（`knownRedFloor`；不在 changeManifest，不得本包修）；本包 RM-A10 的 TEST 10/11/12 全 PASS，零新增红。**红基线 = `344 Tests / 5 Failures`**（+RM-A10 正锚 a/b 双红），修复后收敛为 344/3。integrator 本轮未重跑 host 测试（final 闸不执行固件 host ELF；acceptance.c 自 builder 实跑后零改动）。
- **mutation 取证（`mutation-evidence/per-acceptance.md`）**：A1 实跑（删修复体）令 TEST 10 + TEST 11 双 FAIL（344/5），还原复跑回 344/3；B1/B2/B3/C1 为设计变异（正锚 b 三形态、负锚 c 双写判据）。负锚 c 基线即绿（负面守卫本性，判别力由 C1 承载），如实申报、不空过。

## 验收 ↔ 断言映射

冻结验收件 `firmware/main/test/reminder_overlay_unify.acceptance.c` 以 3 个 TEST_CASE（源文本结构锚）承载 3 条 host acceptance id；真机项 RM-A10-DEV 为 live-manual（human 持板），host 不造伪断言。

| acceptance | 断言载体 | 说明 |
|---|---|---|
| RM-A10 正锚 a | TEST 10 `[stanby-reassert]` | STANDBY 区内 `kidpal_render_node_front_is_reminder(` >= 1 且（`kidpal_lcd_reminder_show(` 或 `kidpal_voice_apply_look(KVST_SCENE_REMIND`）>= 1——idle 进 STANDBY 时对提醒层重断言外观与内容（未修复态双零 → RED） |
| RM-A10 正锚 b | TEST 11 `[unique-writepoint]` | 全文件 `g_kidpal_mid_mode = 2` 恰 1 处，且该写点在 STANDBY 区提醒守卫之后（`p_write > p_guard`）——钉「唯一写点被守住」（未修复态写点无前置守卫 → RED） |
| RM-A10 负锚 c | TEST 12 `[negative]` | `kidpal_chrome_mid_sync_locked` 区内 `g_kidpal_mid_mode == 1` <= 冻结基线 3（按签名第 2 次出现=定义切区，CRLF 无关）——防「sync 内解耦双写判据」错方案（基线即绿，判别力靠 C1 mutation） |
| RM-A10-DEV | live-manual（`plan.md` 真机项五项 + 文件文末「RM-A10-DEV 真机证据要求」段） | ① 播完回 idle 弹窗仍在 ② 键帽仍「知道了/关闭」 ③ 内容是 HH:MM 事项非 TTS 转录 ④ 按 BOOT 关窗键帽回页槽、首页 chrome 干净 ⑤ 回归普通问答/查字层级/录音延后；**本轮未跑（human 持板）** |

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| —— | （本包无 `minimal:` 简化标记） | —— | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | maintainability / declaration duplication | `lcd_display.cc` 顶部以本地 `extern "C" int kidpal_lcd_reminder_show(const kidpal_alert_t*);` 前置声明提醒材料壳 C 桥，而强定义在同编译单元尾部（`:2639` 区）——两处原型并存、未抽共享头。同 TU 内类型冲突会被编译期捕获，风险低；但签名若未来改动需两处同步。 | changed-code hunk：`lcd_display.cc:37-39`（新增本地 extern）对照同文件 `kidpal_lcd_reminder_show` 定义；`plan.md` 修法节明确「顶部补前置声明」为选定形态。 | 不本包修（实现已冻结、`extern` 与定义同 TU 零漂移风险）。记为 **TECH 债候选交主线程登记**：下一个动 C 桥声明面的批次顺手抽共享头或统一前置声明位。 |

> **无 BLOCKING / 无 SHOULD finding；无 hard-violation finding**（无契约/spec 漂移、无 scope 越界、无未经批准新增依赖、无绕过 contracts 的本地类型）。结构闸 PASS/FAIL 不复述为 finding（归 verifier evidence）。

## Five-Axis Review

1. **Correctness**：兑现 S-F1.4 AC1（提醒弹窗驻留到按键，不设无操作自动消失）/ AC2（键帽与关窗语义）/ AC6（提醒最高层覆盖、不穿透底层）。根因准确（`chrome_mid_sync` 的 `mid_mode==1` 同时门控 `reminder_shell`/pose/`voice_live` 整页骨架，STANDBY 无条件置 `mid_mode=2` 即隐壳）；修法守住全仓唯一 `mid_mode=2` 写点，提醒层置顶时重跑 `kidpal_lcd_reminder_show`（文案 + 骨架 look + sync 全量，覆盖 `SetChatMessage` assistant 分支对 `answer_label` 的 TTS 转录覆写）或降级 `apply_look(KVST_SCENE_REMIND)`，非提醒前台保留既有 idle 清空语义。
2. **Test quality**：三条结构锚各钉一个真实缺失面（正锚 a 守卫+重断言双零、正锚 b 写点无前置守卫、负锚 c 双写判据不增）；A1 实跑变异令正锚 a/b 双红（344/5）、还原回 344/3，证明正锚有真判别力；负锚 c 基线即绿经设计变异 C1 承载判别力并如实申报。切区失败即 infra 红、不静默空过（防空集假绿）。
3. **Contract/boundary safety**：零 `docs/contracts/**` diff、零 spec diff、零 `server/**` 写；`changeManifest` 4 件与实现/验收/docs 面 diff 逐件相等、差集 ∅。零 wire 变更（`crossEnd.exempt`）。不新增关窗路径 scene 复位、不动 `kidpal_chrome_mid_sync_locked` 三处判据、不动 `apply_look` reminder_persist 早退守卫、不动 SCR-A4 键帽复位豁免守卫、不改 `keybar.c`/`reminder_page.c`/`kidpal_render_node.cc`、不改两函数签名与相对位次、不在冻结区 `apply_look(:1551)~chrome_mid_sync(:2175)` 间插入函数定义。
4. **Operability/security**：`securityReviewRequired=false`；零新增依赖、零 wire 面改动。锁安全：基类 `LvglDisplay::SetStatus` 的 DisplayLockGuard 返回时已释放，`reminder_show`/`apply_look` 各自取放锁、递归互斥、无嵌套死锁；`kidpal_lcd_reminder_show` 重复调用幂等。idle 热路径（每会话收尾必经）改动局部、既有 must-stay-green 面零新增红。
5. **Maintainability/simplicity**：修复体 `+22/−7` 收敛在单一 STANDBY 分支，复用既有材料壳桥（`kidpal_lcd_reminder_show`）与既有 `apply_look`，不新造第二渲染源、不新造关窗路径；本仓显隐单源纪律（唯一 `mid_mode=2` 写点）被结构锚机械看守。

## Residual Risk

- **真机门未闭合（本包核心风险，结构性）**：`RM-A10-DEV` 五项 + TECH-261014 提醒轮四项全是 human 持板真机目检；`lcd_display.cc` 是设备专有编译单元，host 只能给源锚、不能验行为。真机门 = `awaiting-human:real-device`，本包**不得宣告真机收口、不 advance 里程碑、不合并**。`device-round-evidence.md` 本轮 = none（未触发/未做）。
- **riskTier high → supervisor ESCALATE**：命中「每次会话收尾热路径 + 冻结锚最密显示区 + 无 host 行为齿」，设计内，不降档。
- **known red floor**：host 3 红 = `p1_auxbar_style` AB-A1/A2/A4 存量美术红（upstream，零 diff，不得本包修）。
- **sdkconfig 装饰性回写（已登记 debt `TECH-261014-sdkconfig-decorative-empty-section`）**：任何 `idf.py build` 都会剪掉 `firmware/sdkconfig` 一个空节造成 tracked 脏；已在跑 final 前与 commit 前各 `git checkout -- firmware/sdkconfig` 一次，**不入 commit**。`firmware/dependencies.lock`（gitignored，从 main 同步）与 `firmware/build/` 同样不入 commit。
- **`unit` 闸 `notExecuted:true`**：本仓固件无 `*.test.c`、server 无 pytest → executor-skipped（诚实绿）；固件行为面由 acceptance 结构锚 + 真机轮承载，非假绿。
- **decisionCoverage `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**无**（本包 `taskpackage.json` 无 `decisionCoverage` 字段/条目）。
- **Follow-up**：主线程收 supervisor 合并门（high → ESCALATE 待 human 裁）→ 安排 human 持板真机轮（RM-A10-DEV 五项 + TECH-261014 四项 append，TECH-261205 / TECH-261014 两条 debt 同轮闭账）→ 真机 PASS 后 `debt-render.mjs` 归位归档；下一动 C 桥声明面的批次顺手消化 NIT（抽共享声明位）。

## Demo 对账行（workstream 包必填）

- **本包 demo = 真机轮 RM-A10-DEV**（一条测试提醒即可复现）：**待真机、human 持板**。本轮 host 面只证结构锚（TEST 10/11/12）与真编译，**不替代** demo；真机门 `awaiting-human:real-device` 未闭合。

## 未覆盖面申报（对照 acceptance[] / RM-A10-DEV）

- **覆盖轴差集 = device-round 轴**：`RM-A10-DEV` 五项（播完回 idle 弹窗驻留 / 键帽「知道了·关闭」/ 内容 HH:MM 非 TTS 转录 / 按 BOOT 关窗键帽回页槽 / 回归问答与提醒层级）与本包承接的 TECH-261014 提醒轮四项 append，是**唯一未覆盖轴**，原因 = human 持板真机轮未跑（`awaiting-human:real-device`），已显式申报、未伪装 PASS。
- 其余轴零缺口：`unit`（本仓固件无 `*.test.c` → 诚实绿跳过）、`acceptance-offline`（RM-A10 正锚 a/b + 负锚 c 由 TEST 10/11/12 实跑承载）、`firmware-build`（真目标编译 PASS）。**零隐藏缺口**。

## UI design-review 证据（纯文本）

- `uiux` block 不在场（`input-brief` ①c = none）——本包无新设计资产、无新增视口/布局。
- **viewport coverage summary**：无新视口（复用既有语音轮整页骨架与键帽三槽）；改动只影响提醒驻留时的显隐与键帽一致性。
- **a11y summary**：设备侧无独立屏读器；键帽字面「知道了 / 关闭」为既有冻结文案（RM-A10 断言看守不变）。
- **design-drift summary（brief↔实现）**：无 brief 变化；实况为既有冻结外观（弹窗 HH:MM 事项 + 提醒键帽槽），真机外观（字号/截尾/层次感）由 RM-A10-DEV 目检。
- **external artifact reference**：无（bootstrap 期不在仓内存截图/视频/HTML，仅本源文本摘要）。
- **residual risk**：真机外观与键帽自愈未在 host 面验证，归真机轮目检。

## 设备轮证据（deviceOutcome）

- **本轮 = none（未触发/未做）**。`deviceOutcome` 事实面 = RM-A10-DEV（userVisible，真机人眼），但相位前置（human 持板真机轮）未满足；`device-round-evidence.md` / `device-evidence/` 未产。真机观测须覆盖 `RM-A10-DEV` 五项 ∪ 本包承接的 TECH-261014 提醒轮四项。

## ADR

- `adrRequired = false`：本包不改架构裁决，取既有显隐纪律内的「守 STANDBY 唯一写点 + 重断言」形态（`plan.md` 修法节）；不产新 ADR。

## 集成执行回报（merge-chain）

- `none`——本 Pod 未触发 merge-driver 冲突消解（Merge-Chain Execution 条件未命中）；integrator 未 rebase/merge、未 push、未合并主干、未跑 supervisor 门。

## 里程碑

- **未动**。`delivery/milestones/milestones.jsonl` 与 `STATUS.md` 本包零改动；workstream `tech-debt-reduction` lane B 中段/未收口包不动 milestone state（真机门未闭合）。