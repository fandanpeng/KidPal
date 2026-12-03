# Review Packet — 261128-pfd-device-confirm（W2）

> 产物方 = integrator（Step 4 范围圈定 + scoped 收口 + Step 8 closeout）。本包 riskTier = **high**、rigor = full、sourceType = proposal；mergeOrder 80（序在 W1 = 79 之后）。**本 Pod 未执行 merge、未 push、未跑 supervisor 门、未部署、未烧板、未做真机轮。** 本包 **不宣告收口完成、不 advance 里程碑、不合并**——原因见「本包特有条目 f）」（PDD-E7 真机收口轮相位前置 = W1 已 merged 且 live，当前未满足）。
> 承重人类判断 prose = 本文件；docs-sync 面结论见同目录 `docs-delta.md`。本轮为 **scoped 收口**：承重机器件 = `current/verdict.json`（verify.mjs scoped 投影，8 闸全绿）+ `verify-runs.jsonl` 第 2 条 verifier-round；`verdict.json` / `verification.json` 为本包 advisory 投影（non-bearing）。**final bearing verification（timing=full 的 unit/acceptance 两闸）本轮未跑**，`test-scope-final.txt` 已备好待相位前置闭合后消费。

## Change Size

- **包级 base ref = `b4112a68`**（= W1 头、`base/261128-pfd-device-confirm` 同指；launch 卡记录）。以下全部用此 ref，不用 main。
- **实现 + 验收 + 构建面 diff（`git diff --name-status b4112a68..HEAD -- firmware/`）= 16 件**，net **+2277 / −14**，与 `changeManifest`（18 件，其中 `firmware/**` 恰 16 件实现/验收/构建面 + taskpackage/current 双制品另计）**逐件完全相等、零新增零删除 —— 差集 = ∅**。逐件：
  - 实现面 13 件：`application.cc`、`display/keybar.c`、`display/keybar.h`、`display/kidpal_render_node.cc`、`display/kidpal_render_node.h`、`display/lcd_display.cc`（1g 扩单）、`display/points_page.c`、`display/points_page.h`、`display/view_router.c`、`display/view_router.h`、`mcp_server.cc`、`protocols/protocol.cc`、`protocols/protocol.h`。
  - 验收/构建面 3 件：`test/points_deduct_confirm.acceptance.c`（新冻结验收，+1651）、`test/points_spike.acceptance.c`（+9：F-06 平行负锚）、`test/host_app/main/CMakeLists.txt`（+14：append-only 登记 + host smoke 前置）。
- **`git diff --name-only b4112a68..HEAD -- docs/` = 空；`-- server/` = 空；`-- docs/contracts/` = 空**（F-09 写域硬边界成立；可编译性由 `firmware-build` 闸真编译单独证明）。
- **test-scope 圈定清单落盘路径**：`delivery/taskpackages/261128-pfd-device-confirm/test-scope-final.txt`（**19 条 = 18 件 `.acceptance.c` + 1 件 `CMakeLists.txt` host 构建守卫**）。合成源 = `detect_changes(project=C-AI-KidPal-pod-m2, since=b4112a68, direction=both, depth=2)` = 28 changed_files（含 2 个工作树未跟踪再生/临时件，非实现面）/ 196 seed_symbols / impacted_total 156（impacted_modules firmware/main 154 / firmware/scripts 1 / builtins 1）∪ `acceptanceTestsFile`(2) ∪ `impactedTestsSeed`(18) ∪ 共享 seam 回归件 ∪ 安全余量。**per-Pod 图索引可用，正常圈定（未降级）**；固件面可编译性由 `firmware-build` 闸真编译单独证。

## Verification Evidence

- **scoped 收口轮（verifier，承重前轮，`current/verdict.json` + `verify-runs.jsonl` 第 2 条）**：8 闸全 PASS，`observedGateExit=0`、`ok:true`：
  - `taskpackage-required`（ok）/ `change-manifest`（manifestSize 18，reconciledFaceCount 0，对账面改动全在 changeManifest 内）/ `firmware-build`（真编译 build-pass，xiaozhi.bin 生成）/ `contract-lint`（仅一条既有断链 warning，非本包）/ `acceptance-coverage`（17 个 acceptance id 全覆盖 PFD-A1..C7，structural=[]、suiteGates=[]）/ `mutation-check`（functional 17，零 warnings、零 missingSensitive——第 1 轮曾因 PFD-C7 缺敏感证据红，`fd16af9f` 补 live-manual mutation 证据后复跑转绿）/ `docs-sync`（docsSyncRequired=false）/ `security`（securityReviewRequired=false）。
- **host runner 面（据本包实现相位实跑，非 final 闸执行）**：`340 Tests / 3 Failures`，3 红仅 `p1_auxbar_style.acceptance.c` 的 `AB-A1` / `AB-A2` / `AB-A4` 存量美术锚，与本包起包基线（`324 passed, 3 failed`，新件登记前 327/3）逐字同源、**零新增红**。其中本包新件 `points_deduct_confirm.acceptance.c` 的 13 个 `TEST_CASE` 全绿。**integrator 本轮未重跑 host 测试**（scoped-only 收口，且 build 产物与本包 diff 一致）；final 相位 timing=full 的 `unit` / `acceptance` 两闸本轮未跑。
- **final bearing verification：本轮未跑**（见上「承重机器件」段与特有条目 f）。原因 = deviceOutcome=true 而 PDD-E7 真机收口轮相位前置未满足（W1 未 merged/live）；本包不进合并路径，故不消耗 final round、不产 bearing fact。`test-scope-final.txt` 为将来 final 闸预备。
- **device build**：`idf.py build` 由 `firmware-build` 闸真编译 PASS（固件树整体可编译；xiaozhi.bin 0x32a9d0 bytes）。

## 验收 ↔ 断言映射

冻结验收件 `firmware/main/test/points_deduct_confirm.acceptance.c` 以 13 个 `TEST_CASE`（150 处 `TEST_ASSERT`）承载 17 个 acceptance id；行为级真跑纯逻辑 seam、结构级以 tree-scan 源锚代理 host 不可编的 device TU：

| acceptance | 断言载体（TEST #） | 说明 |
|---|---|---|
| PFD-A1 | TEST 1 | view 路由第 10 view（`kidpal_display_route("points_confirm")=9`，既有 0..8 零偏移，越界/NULL=-1） |
| PFD-A2 | TEST 2 | 五键 shape fail-closed（缺键/类型错/非正/负余额/空串/restore 全拒，不留半态） |
| PFD-A3 | TEST 3 | deduct_points/redeem_points/add_points 恒 UNKNOWN；既有 end_session..start_organizing 零偏移 |
| PFD-B1 | TEST 4 | set(3) 后 get==3 不被 `points_page.c` 上界静默归零；越界 99/-1 仍 NONE |
| PFD-B2 / PFD-B3 | TEST 5 | 三手势 decide（KEY→OK / BOOT→CANCEL / 其余 NONE）；帧 timeout_sec 生效 + timeout 恒 CANCEL |
| PFD-B5 | TEST 6 + keybar_three_slot 回归 | 扣分子态三槽「确认/取消」（UIUX §9.4 逐字）；既有 LEDGER/DELETE_CONFIRM 槽零偏移 |
| PFD-B4 | TEST 7 + 源锚（mcp/render_node）+ 真机轮 | keybar_dots overlay_top 页点隐藏真跑；覆盖层进 `front_is_overlay` 闭集；BOOT 不翻页 |
| PFD-B6 / PFD-B7 | TEST 8 | command_id 原样转义回传、不回传数值、设备零本地余额算术；有界重发 + points_home 隐式 ack 对账 |
| PFD-B8 | TEST 9（application.cc 源锚） | 扣分覆盖层前台语音轮仍有积分语境（source_page=points_home） |
| PFD-C1 / PFD-C3 | TEST 10 | points_home 解析/四态/进度线/刻度几何零回归；删除确认三手势 + 10s 静默零回归 |
| PFD-C2 | TEST 11（voice_end 源锚） | R2 canary：语音轮结束回落原页而非首页，函数签名与 scene_reset 调用不漂移 |
| PFD-C4 | TEST 12 | points_page.h delta 注释 + view_router.c 负锚换向，零行为改动 |
| PFD-C6 | TEST 13 | 新件在 HOST_ACCEPTANCE_SRCS、置于 host smoke 之前、既有三条逐字保留（append-only） |
| PFD-C7 | live-manual（`fd16af9f` 补 mutation 证据；载体 = device-round-evidence.md） | 真机收口轮八项；**本轮未做**（相位前置未满足） |

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| —— | （本包无 `minimal:` 简化标记） | —— | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | maintainability / layer naming | `KIDPAL_LAYER_STORY_DELETE` 层被故事删除与扣分确认两族共用；`kidpal_layer.h:48-50`、`kidpal_layer.c:20/139/148` 注释仍称「P3 删除确认覆盖层」，未反映本次扣分确认复用。代码行为正确（`front_is_overlay` 闭集复用 + `points_substate`/`story_substate` 同层两族互斥对偶由 TEST 7/11 与源锚看守），但注释与实况有语义落差。 | changed-code hunk：`kidpal_render_node.cc:1949-1965`（`points_substate` 报 DEDUCT_CONFIRM）+ `:2052-2063`（`story_substate` 同层返 -1）+ 层文件 `kidpal_layer.h/.c` 未在 changeManifest（本包不改，注释滞后）。 | 不本包修（`kidpal_layer.h/.c` 不在 manifest）。记为 **TECH 债候选交主线程登记**：下一触及层文件的批次顺手把注释改为「故事删除 / 扣分确认共用覆盖层」。 |
| NIT | judgement-call | evidence integrity / frozen marker | 冻结验收件 `points_deduct_confirm.acceptance.c` 头注 marker 区块只申报 **3 条** `host-uncompilable-path`（application.cc / mcp_server.cc / kidpal_render_node.cc），未含 1g 扩单后的 `firmware/main/display/lcd_display.cc`；而 launch-card.md 的 deviceOutcome 申报为 **4 条**（含 lcd_display.cc）。**权威申报以 launch-card.md 为准**；pre-merge-escalation-gate 的 declaredPaths 取 launch-card ∪ marker 并集，故 lcd_display.cc 仍被正确绑定、不产生闸失败。 | 实读冻结件头注 :45-47（3 条）vs launch-card.md deviceOutcome.hostUncompilablePaths（4 条）+ `pre-merge-escalation-gate.mjs:588-610`（declaredPaths 取并集、unknownPaths 校验登记集，lcd_display.cc 已登记）。 | 不本包修（冻结验收件已冻结、且 marker 属写它的包）。此处显式留痕、不静默；若真机轮前需收齐，由 planner 裁是否 amend 冻结件 marker 区块。 |

> **无 BLOCKING / 无 SHOULD finding；无 hard-violation finding**（无契约/spec 漂移、无负向 scope 越界、无越界实现 W2 范围外工作）。结构闸 PASS/FAIL 不复述为 finding（归 verifier evidence）。

## Five-Axis Review

1. **Correctness**：兑现契约 §1.3⑨（points_confirm 五键 + 第 10 view additive）、§1.4（网关决定类三动作恒 UNKNOWN）、§四（kidpal_points_confirm 上行：command_id 原样、decision 闭集、不回传数值、有界重发 + points_home 隐式 ack）、requirements §2.3 矩阵与 S-F6.3 AC4（整屏覆盖压当前页之上、KEY 确认 / BOOT 取消 / 帧值静默取消、取消与超时不落账不跳页、确认后跳积分本页）。13 个 `TEST_CASE` 对应 17 个 acceptance id，逐条 1:1 或合并覆盖；行为级真跑纯逻辑 seam、结构级源锚代理 device TU。
2. **Test quality**：断言验真实行为（route 数值零偏移、payload 逐类拒收、上界放宽后 get==3、timeout 帧值 vs 硬编 10000 的区分、command_id 转义逐字节、设备零本地余额算术的源锚否决、oversell 时 host 不可编面的 tree-scan 否决），非「没报错就算过」。mutation-check 每条 functional acceptance 各有敏感变异回填（17 条，见 taskpackage.mutationEvidence.perAcceptance：turnedRed / restored 全真），第 1 轮 PFD-C7 缺敏感证据、补 live-manual 证据后转绿（`fd16af9f`）。
3. **Contract/boundary safety**：零 `docs/contracts/**` diff、零 spec diff、零 `server/**` 写（F-09）。wire 形状严格照 frozen 契约；command_id 设备不造、原样回传，无 stoi/atoi/sscanf；设备不回传 points/reason/balance_after 数值（防伪造）；设备零本地算余额/扣分/乐观更新（pending 只存 RAM、掉电即失，不落 NVS/SD）。**负向 scope 零命中**：target 全族 / 进度线几何 / 预置四场景美术 / 删除确认三手势与 10s 静默 / keyset 分页与删除重算均零改动（PDD-E5/E6）。
4. **Operability/security**：`securityReviewRequired=false`——设备侧 security 轴由 frozen 契约 + 既有 UNKNOWN 负锚 + 本包追加的 deduct_points 平行负锚机械看守；上行帧丢失兜底显式为 ① 有界重发（5000ms × 3）+ points_home 隐式 ack 对账，**任何情形设备侧不得「超时即确认」**（`kidpal_points_confirm_timeout_decision` 恒 CANCEL，TEST 5 看守）。`tick②` 安全守卫（见特有条目 b）兜住「故事删除覆盖层在途 + points_confirm 复用同层 → 子态残留致无关 KEY 误确认」的 fail-dangerous 残留路径。
5. **Maintainability/simplicity**：改动局部（display/* + mcp_server + application + protocols），复用既有单源机制（delete 族三手势/10s idle 先例、keybar 三槽、front_is_overlay 页点隐藏、SendKidpalPointsDelete 拼串形态）——不新造第二套页点隐藏开关、不新造转义工具、不新造余额算术。points_page.h additive seam 只增不改/移（K0/K2/K4 冻结面零触碰）。无 yagni/delete/native/shrink 命中。

## Residual Risk

- **Known limitation（相位前置未满足，结构性）**：本包 `deviceOutcome=true`，PDD-E7 真机收口轮结构上要求 **W1（`261128-pfd-cloud-deduct`）已 merged 且云端已部署 live**；W1 当前停 `awaiting-human:merge-gate`（supervisor ESCALATE 待 human 裁）。故本包**不得宣告收口、不得 advance 里程碑、不得合并**（mergeOrder W1→W2 与文件面结构决定）。真机证据（`device-round-evidence.md`）本轮 = none（未触发/未做）。
- **Known limitation（1g 扩单的评估依据）**：`lcd_display.cc` 入 manifest 属 PROPOSAL §3.4 第 6 条普通扩单（architect 1g 评估，commit `11160092`）——它是 keybar 积分子态槽表在设备侧唯一把槽位字面写进 LVGL 标签的写点（`kidpal_keybar_sync_locked`，全仓另一处 `mcp_server.cc:2517` 只进日志）。plan「跨包事实」第 6 条列了四处同源消费点、漏列此第五处；builder 实测触发（pod-events friction `921eab80`）。
- **accepted residual / additive 安全守卫（不在 acceptance 断言内）**：`tick②` 安全守卫（commit `97316871`，`mcp_server.cc`）——architect 建议的 fail-dangerous 残留防护：故事删除覆盖层在途 + points_confirm 复用同层时，若不加「非 DEDUCT_CONFIRM」守卫，10s 后 tick 会按故事删除 dismiss 弹层而积分子态残留 DEDUCT_CONFIRM，造成「屏上无弹窗却可被一次无关 KEY 短按确认扣分」。这是 advisory 派生的防御行为，**不在 acceptance 断言内**，如实记为 additive 安全守卫（非契约/需求硬约束）。
- **Known limitation（host 无守卫面）**：`lcd_display.cc` 1g 接线 + `kidpal_render_node_points_substate()` 无任何冻结件锚过（本包新验收件只锚到 render_node 源锚与 keybar 槽表，不含 lcd 真机标签写点）——仅 `idf.py build`（firmware-build）+ PDD-E7 真机轮兜底。真机轮须目检「底栏左确认 / 右取消 + 中槽页点消失 + BOOT 三手势不翻页」。
- **Known limitation（冻结件 marker 区块 3 vs 4）**：见 Findings 第 2 条 NIT——权威申报以 launch-card.md（4 条）为准，闸取并集故不失败；此处显式留痕不静默。
- **Known limitation（层命名债）**：`KIDPAL_LAYER_STORY_DELETE` 注释仍称「P3 删除确认覆盖层」——TECH 债候选交主线程登记（见 Findings 第 1 条 NIT），不本包修。
- **Follow-up recommended**：① 主线程收 W1 合并门（human 裁 ESCALATE）→ W1 merged + 部署 live → 安排 W2 烧板 + 真机收口轮（PDD-E7 八项 + PFD-C7）；② 真机轮同时记 NFR-PERF-4 两段时延（说完→弹窗出现 / 确认→积分页刷新），定数回填 arch §6.5 第 4 条；③ 下一触及层文件的批次顺手清层命名注释；④ 真机轮前由 planner 裁是否 amend 冻结件 marker 区块补 lcd_display.cc。
- **Human decision needed**：W1 合并门 ESCALATE（riskTier=high，单向守卫正常升级）；W1 live 部署与 W2 烧板时序（部署序 = 先烧固件 W2 → 后部署云端 W1，D-13 / arch §5.3.3）。
- **decisionCoverage `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**无**（本包 18 条决策的 `landsIn` 全部为 `exitCriteria:*` 或 `package:261128-pfd-cloud-deduct`，无 `dropped` 条目）。

---

## 本包特有条目（逐条，不得省略）

### a）1g 扩单：`lcd_display.cc` 入 manifest

- **评估依据**（commit `11160092`，architect 1g 评估）：`keybar.c` 积分子态槽表在设备侧唯一把槽位字面写进 LVGL 标签的写点是 `lcd_display.cc` 的 `kidpal_keybar_sync_locked`（`:1455-1461`，全仓另一处 `mcp_server.cc:2517` 只进日志）。该分支只认 LEDGER / DELETE_CONFIRM，扣分确认覆盖层复用 STORY_DELETE 层致 `kidpal_render_node_points_substate()`（`:1950-1961`，唯一消费方即该分支）恒返 -1，故「确认/取消」键帽真机永不落屏——plan「跨包事实」第 6 条列了四处同源消费点、**漏列此第五处**。非契约/需求/治理/target 面问题，走 PROPOSAL §3.4 第 6 条普通扩单，changeManifest 17→18；launch-card deviceOutcome.hostUncompilablePaths 补 lcd_display.cc（3→4 处，userVisible 仍 true，acceptanceRefs 不变）。地雷（已遵守）：lcd 新注释禁写 `KP_PAGE_POINTS_HOME` / `KP_PAGE_SCHEDULE` / `KP_PAGE_CHAR` 字面（retract_p4 tooth 6）与 `TEMP-DIAG` 字样（story_page_v2 TB-A2）。

### b）tick② 安全守卫（additive，不在 acceptance 断言内）

- commit `97316871`，`mcp_server.cc` `StoryTickTimerCb` 的 `②` 分支加 `&& kidpal_points_ui_substate() != KPTS_SUBSTATE_DEDUCT_CONFIRM` 守卫。属 architect 建议的 fail-dangerous 残留防护（故事删除覆盖层在途 + points_confirm 复用同层 → 弹窗消失但子态残留 → 无关 KEY 短按可误确认扣分）。**这是 advisory 派生的防御行为、不在 acceptance 断言内**，如实记为 additive 安全守卫；对故事族常态零行为变化。

### c）层命名债

- `KIDPAL_LAYER_STORY_DELETE`（=6）被故事删除与扣分确认共用；`kidpal_layer.h:48-50`、`kidpal_layer.c:20/139/148` 注释仍称「P3 删除确认覆盖层」。本包未动层文件（不在 manifest）。记为 **TECH 债候选交主线程登记**，不本包修。

### d）lcd 接线 = host 无守卫面

- `lcd_display.cc` 的 DEDUCT_CONFIRM 分支 + `kidpal_render_node_points_substate()` 的 STORY_DELETE+DEDUCT_CONFIRM 早退，均无任何冻结件锚过；仅 `idf.py build`（firmware-build）+ PDD-E7 真机轮兜底。真机轮须目检「底栏左确认右取消 + 中槽页点消失 + BOOT 三手势不翻页」。

### e）冻结件 marker 区块 3 vs 4

- `points_deduct_confirm.acceptance.c` 头注 marker 区块只申报 3 条 host-uncompilable-path（未含 lcd_display.cc），**权威申报以 launch-card.md 为准（已 4 条）**。闸取 declaredPaths 并集、lcd_display.cc 已登记，故不失败；此处如实记一句，不静默留不一致（详见 Findings 第 2 条 NIT）。

### f）PDD-E7 真机收口轮 = 阶段前置未满足（不宣告收口 / 不 advance 里程碑 / 不合并）

- W1（`261128-pfd-cloud-deduct`）尚停 `awaiting-human:merge-gate`，未 merged/live；本包真机端到端取证（含 PFD-C7）结构上要求 W1 已 live。故本包**不宣告收口完成、不 advance 里程碑（M9-points-freeform-deduct 仍留 `in_delivery`）、不合并**。mergeOrder W1→W2。

## UI design-review 证据（纯文本）

- `uiuxRequired=true` / `uiuxLevel=1` / `designReviewRequired=false`（human 2026-11-27 裁 spine openQ.q11=(b)「不出图、真机轮看实物」，豁免范围窄读为仅新增覆盖层 points-deduct-confirm；主页不重画、V9 指针不升版）。
- **viewport coverage summary**：新增覆盖层复用既有 points-delete-confirm 整屏覆盖坐标（`rn_render_points_confirm_locked`，400×300 屏，标题/扣几分/事由/扣后余额四行），无新视口尺寸。
- **a11y summary**：设备侧无独立屏读器；键帽字面「确认/取消」为 UIUX §9.4 逐字（PFD-B5 断言），语义对语音环境可由 KEY/BOOT 手势区分。
- **design-drift summary（brief↔实现）**：brief 权威 = `docs/ui/UIUX-DESIGN-BRIEF.md` §9.4「确认/取消」+ WF-F6-03 同族布局；实现 `keybar.c` 三槽 case 与 `rn_render_points_confirm_locked` 逐字对齐，无发新图（human 豁免）。真机外观由 PDD-E7 目检。
- **external artifact reference**：无（bootstrap 期不在仓内存截图/HTML，仅本源文本摘要）。
- **residual risk**：真机外观（字号/截尾/覆盖层次感）未在 host 面验证，归真机轮目检。

## 设备轮证据（deviceOutcome）

- **本轮 = none（未触发/未做）**。`deviceOutcome=true`（userVisible），但 PDD-E7 真机收口轮相位前置（W1 merged + live）未满足，`device-round-evidence.md` 未产。真机观测须同时覆盖 launch-card 的 story AC 并集 ∪ 本件 `device-outcome: PFD-B2 PFD-B4 PFD-B6 PFD-C2 PFD-C7`（见冻结件头注）。

## ADR

- `adrRequired=false`，本包不产新架构决策（ADR-021 / ADR-022 已随架构批 landed）。

## 集成执行回报（merge-chain）

- `none`——本 Pod 未触发 merge-driver 冲突消解（Merge-Chain Execution 条件未命中）；integrator 未 rebase/merge、未 push、未合并主干、未跑 supervisor 门。

## 里程碑

- **未动**。`delivery/milestones/milestones.jsonl` 与 `STATUS.md` 本包零改动；`M9-points-freeform-deduct` 保持 `in_delivery`（中段/未收口包不动 state，device round 未做、W1 未 live）。

## 真机收口轮（2026-12-03，device-round-evidence.md）

- **确认环端到端真机成立**（PDD-E7③）：front 下发 → 弹窗 → KEY → 上行 → 落账 → 余额变化，两次实证（-10：88→78；-5：78→73）。时延：说完→弹窗 ≈1s，确认→新余额 <1s（NFR-PERF-4 宽裕）。确认后才落账、不确认不扣。
- **三处真机修复**（由本轮发现，`f97b7d9e`，host 340/3 零回归、device build pass、复验通过）：① 确认超时改为「语音播完再起算」（10s 不变，起点改）；② 按确认后结束本轮回待机（EndVoiceSession 单源）；③ 确认覆盖层版式对齐删除确认整屏框/单行分录。
- **附带发现（出 W2 scope，待独立处置）**：
  - 【需独立修】**久置 ~10h 后新会话瞬间超时**（`session_voice_watch.c` 的 `quiet_s` 未在会话启动软复位）→ 早上一开口即 `idle→listening→idle`、零 ASR、说不了话；复位设备即恢复。`session_voice_watch.c/.h` 不在本包 changeManifest，属既有 infra bug。
  - 【已处置】旧持久会话 `redeem_points` 污染（删会话修复）；生产迁移隐患 = 既有孩子旧会话需重置或换更稳模型档。
  - ② 三句式「我要兑换游乐场」一句未单独跑（同族 phrasing 已覆盖）。
- 合并仍需 human（supervisor ESCALATE / high）+ 本证据满足 pre-merge device-outcome 门（requiredRefs 见下）。
