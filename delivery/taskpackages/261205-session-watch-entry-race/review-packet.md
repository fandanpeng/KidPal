# Review Packet — 261205-session-watch-entry-race

> 产物方 = integrator（Step 4 范围圈定 + scoped/final 收口 + Step 8 closeout）。本包 `rigor=full`、`riskTier=high`、`sourceType=regression`、`gateProfile=state-machine/scheduler/test-quality/evidence-integrity/device-round`。workstream `261115-session-channel-resident` 的 tech-debt-reduction **W0-3a / lane B 首包**。
> 承重人类安全判断 prose = 本文件；docs-sync 面结论见同目录 `docs-delta.md`。承重机器件 = `current/verdict.json`（verify.mjs 程序 fs-write 投影，final 10 闸全绿 `ok:true`）+ `verify-runs.jsonl`（verifier-round 记录）；`verdict.json` / `verification.json` 为 advisory 投影（non-bearing）。
> **本 Pod 未执行 merge、未 push、未跑 supervisor 门、未部署、未烧板、未做真机轮。** 本包 `deviceOutcome=true`（真机门前停等 `awaiting-human:real-device`）；`riskTier=high` → 合并门由 planner 交 supervisor 机械闸，预期升级 human（`awaiting-human:merge-gate`）。integrator 仅备齐 feature 分支已绿 diff 与收口制品，不宣告收口完成、不合并不 advance 里程碑。

## Change Size

- **包级 base ref = `add8e8c662b98382c33df21cc334bf0446db5f00`**（launch 卡记录；包级 diff / 圈定 / 合并范围恒用此 ref，不用 main）。
- **实现 + 验收面 diff（`git diff add8e8c6 -- firmware/`）**：
  - `firmware/main/application.cc`：**+12 / −2**（唯一实现文件）。CLOCK_TICK 块顶新增 `const int state_change_pending = (xEventGroupGetBits(event_group_) & MAIN_EVENT_STATE_CHANGED) ? 1 : 0;`（+8 行含解释注释），两个 producer（60s `session_idle_timeout`、D3 `story_empty_session_timeout`）的 if 各加 `!state_change_pending &&` 门控（各 +1/−1）。
  - `firmware/main/test/session_channel_resident.acceptance.c`：**+141 / −0**（新冻结验收 case `SCR-A16`）。
  - 合计 **+153 / −2**。
- **文档面（`git diff add8e8c6 -- docs/`）**：两条 debt 条目 append 收口注记（`TECH-261203` +4/−1〔末行无尾换行 artifact，正文逐字保留〕、`TECH-261014` +2/−0）。spec（requirements/architecture）与契约（contracts）**零 diff**。
- **`docs/contracts/**` = 空；`server/**` = 空**（F 写域硬边界成立；可编译性由 `firmware-build` 闸真编译单独证明）。
- **`changeManifest`（4 件）= application.cc + acceptance.c + 两 debt 文档**；实际 diff ⊆ changeManifest，**差集 = ∅**（change-manifest 闸 PASS 实证：`manifestSize:4`、`对账面改动全部在 changeManifest 内`）。
- **test-scope 圈定清单落盘路径**：`delivery/taskpackages/261205-session-watch-entry-race/test-scope.txt`（**7 条**：1 件本包 acceptance 种子 + 1 件 blast-radius host 单测 + 5 件共享缝 record 会话 / 结束意图 acceptance）。合成源 = `detect_changes(project=C-AI-KidPal-pod-m2, since=add8e8c6, direction=both, depth=2)` = 10 changed_files / 46 seed_symbols / impacted_total 58（全在 `firmware/main`，无 server）∪ `acceptanceTestsFile`(1) ∪ blast radius 映射测试 ∪ 共享缝相关测试（D3 producer / `HandleEndVoiceSessionEvent`）∪ 安全余量。**per-Pod 图索引可用（`C-AI-KidPal-pod-m2` 在册），正常圈定、未降级**。

## Verification Evidence

- **scoped 收口轮**：`node .claude/hooks/verify.mjs --phase=scoped`（`VERIFY_FW_BUILD_REQUIRED=1`）→ **8 闸全 PASS，`ok:true`**：`taskpackage-required` / `change-manifest`（manifestSize 4）/ `firmware-build`（工具链可用，真编译 `build-pass`，xiaozhi.bin `/ art.bin` 生成）/ `contract-lint`（仅一条既有断链 warning，非本包）/ `acceptance-coverage`（`SCR-A16`×2 + `SCR-A16-DEV`，structural=`[SCR-A16-DEV]`、suiteGates=[]）/ `mutation-check`（a/b 两条 functional 敏感变异回填，零 warnings）/ `docs-sync`（修复后 PASS）/ `security`（`securityReviewRequired=false`）。
- **final 相位（timing=full 的 `unit` / `acceptance` 两闸，按 scope-file 影响面圈定）**：`node .claude/hooks/verify.mjs --phase=final --scope-file=delivery/taskpackages/261205-session-watch-entry-race/test-scope.txt` → **10 闸全 PASS，`ok:true`，`gatesRun:10`、`gatesNotExecuted:[]`**：`unit` PASS（scope 内 2 件 host 单测有 runner 入口）+ `acceptance` PASS（`phase=oracle-pass`，`firmwareAcceptanceFiles:5` = scope 内 5 件 `.acceptance.c`，有 host runner 入口，不静默跳过）。**注**：这两闸是「有验收文件 ⇒ 有验收入口」结构 oracle，不亲自跑 ELF；真跑证据见下条。
- **host ELF 真跑（integrator 本轮实跑，独立于 final 闸执行）**：`WSL bash firmware/main/test/host_app/espidf_wsl.sh build && host_infra_test.elf` → **`341 Tests / 3 Failures / 0 Ignored`，`SCR-A16: PASS`**。3 红 = `p1_auxbar_style.acceptance.c` 的 `AB-A1`（ic_batt_15）/ `AB-A2`（ic_thermo_12）/ `AB-A4`（ic_wifi_14）存量美术锚，与本包 `knownRedFloor` 逐字同源、**零新增红**。红基线（`add8e8c6` + SCR-A16 冻结后）= 341/4（SCR-A16 红）；修复后 **341/3**（SCR-A16 转绿，仅剩 3 条 auxbar 存量红）。SCR-A16 为结构源锚（tree-scan `application.cc` CLOCK_TICK 区）：正锚 a = 区内 `xEventGroupGetBits(` ≥1 且 `MAIN_EVENT_STATE_CHANGED` ≥1；正锚 b = 两个 producer 审计 token 定位到的 `if (` 条件各含 `state_change_pending` ≥1。
- **device build**：`idf.py build` 由 `firmware-build` 闸真编译 PASS（固件树整体可编译）。**device round：none（未触发执行）**——真机六项待 human 持板。
- **final bearing verification 说明**：本 Pod 以 `--phase=final --scope-file=...` legacy 形态收口（planner 派单口径），未走 `--evidence-mode=round`（未消耗 bearing round、未产 final immutable fact）。合门所需 fact 由 planner 后续相位按需产。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| —— | （本包无 `minimal:` 简化标记） | —— | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| —— | —— | —— | （无 finding） | —— | —— |

> **无 BLOCKING / SHOULD / NIT finding；无 hard-violation finding**。无契约/spec 漂移、无负向 scope 越界、无越界实现范围外工作。结构闸 PASS/FAIL 不复述为 finding（归 verifier evidence）。
> 说明两条审慎核对结论：① `session_voice_watch.c/.h` 零 diff（负锚 c），复位分派与 `s_watch_prev_state` 语义不动 —— `git diff add8e8c6 -- firmware/main/session_voice_watch.c firmware/main/session_voice_watch.h` 为空。② 门控只是「状态迁移已置位但 handler 未跑期间不判收尾」，不触碰任何计数（`quiet_s` / `asr_seen` / `clock_ticks_`），SCR-A15/A8 等 must-stay-green 锚零回归（host 全量 341/3 实证）。

## Five-Axis Review

1. **Correctness（state-machine / scheduler 轴）**：根因 = 事件序竞态——`HandleStateChangedEvent` 只在 `Run` 的 `xEventGroupWaitBits` 快照含 `MAIN_EVENT_STATE_CHANGED` 时才跑，状态迁移本身同步置位、该位**下一轮才被取走** → 存在窗口 `GetDeviceState()==Listening` 但 voice watch 复位尚未落地；CLOCK_TICK 同轮更靠后的两个 producer 用陈旧 `quiet_s`（隔夜累计 `quiet=34905`）在复位落地前秒退。修法语义精确：块顶取一次 `state_change_pending`，两个 producer 各加 `!state_change_pending` 门控 → 「状态迁移已发生但 handler 尚未跑」期间不做基于会话级累加器的收尾裁决。同包覆盖 D3（`story_empty_session_timeout`，同型 race，机制性风险、未观测，同包一行门控 + 如实申报），未来 producer 自动继承该门控。host 结构源锚（SCR-A16 a/b）+ 341/3 实证。
2. **Test quality**：SCR-A16 为结构源锚（非「没报错就算过」）——精确切 CLOCK_TICK 消费区，断言 `xEventGroupGetBits(` / `MAIN_EVENT_STATE_CHANGED` 在场，并以两个 producer 的审计 token（`"session_idle_timeout` / `"story_empty_session_timeout`，带前导引号区分注释裸字面）定位各自 if 条件、断言内含门控符号；负锚 c（`session_voice_watch.c/.h` 零 diff）由 change-manifest 闸承载。mutation-check 两条 functional acceptance 各有敏感变异回填（`mutationEvidence.perAcceptance` a/b：turnedRed / restored 全真，基于真实红↔绿：红 341/4、绿 341/3，两态均经 ELF 真执行）。
3. **Contract/boundary safety**：零 `docs/contracts/**` diff、零 spec diff、零 `server/**` 写。`[S8]` 属验收件内文、非契约面，主选修法无需修订（`NO_CONTRACT_CHANGE`）。负向 scope 零命中：`session_voice_watch.c/.h`、复位分派、`s_watch_prev_state`、`kSessionIdleTimeoutS`/`kStoryEmptySessionTimeoutS` 常量与单源注入点均零改动。
4. **Operability/security**：`securityReviewRequired=false`——设备侧纯本地面、无新 wire/无输入面扩大、无新依赖；门控为防御性收窄（少判而非多判），fail-safe 方向（不误收尾）。可观测性：两 producer 审计 token（`session_idle_timeout src=idle` / `story_empty_session_timeout src=empty_story`）保持原样，真机按 KPLOG 不变量判分。
5. **Maintainability/simplicity**：改动局部（`application.cc` 一处块顶取值 + 两个 if 门控），复用既有 `event_group_`/`MAIN_EVENT_STATE_CHANGED` 事件位、不新造第二套状态源、不触缝（`session_voice_watch.*` 零改）。无 yagni/delete/native/shrink 命中；明确否决了两条更重的替代（给缝加 `armed()`/`*_due()` 谓词、首 tick 不 fire 防卫）。

## Residual Risk

- **Known limitation（真机门前停等，结构性）**：本包 `deviceOutcome=true`、`userVisible=true`、`acceptanceRefs=[SCR-A16, SCR-A16-DEV]`。SCR-A16-DEV 六项真机不变量判分（① 静置 60s → `session_idle_timeout src=idle`；② 静置 >10min 后 K 起会话 ×≥10 不秒退；③ 进入 `listening_diag src=enter` 先于任何 `session_idle_timeout` 且 `quiet=0 asr=0`；④ 唤醒词入口同验；⑤ 记录会话 D3 不误收；⑥ 常规多轮/引导往返回归）**待 human 持板**。race 不可靠复现，host 仅能结构源锚，**真机是唯一闭合面**。真机证据 `device-round-evidence.md` 本轮 = none（未触发）。
- **Known limitation（合并门升级）**：`riskTier=high` → supervisor 合并门预期升级 human（`awaiting-human:merge-gate`）；合并前须真机 six 项 PASS。本 Pod 不自行合并、不 push、不部署、不烧板。
- **Known limitation（闭账联动待真机）**：`TECH-261203` 与 `TECH-261014`（方向①）的 status 维持 `deferred`，闭账条件 = 本包 device-round 第①项真机通过；闭账由主线程在真机 PASS 后处理，integrator 只 append 收口注记、不翻 `accepted`。
- **accepted residual / 审慎取舍**：D3 门控为同包扩张（未观测的同型 race，机制性风险）——按 launch 卡口径「必须同包覆盖、如实申报」；不加门控 = 未来同类入口秒退风险，加门控 = 状态迁移窗口内 D3 延后一轮判分（无害，状态迁移 handler 落地后下一 tick 正常判）。选前者（关闭整类风险）。
- **Follow-up recommended**：① human 持板跑 SCR-A16-DEV 六项 → 真机 PASS 后主线程闭两条 debt；② 若六项暴露新同族入口（如其它 listening 入口未覆盖），按 `TECH-261203` trigger 顺带承接；③ planner 交 supervisor 机械闸（预期 ESCALATE/upgrade human）。
- **Human decision needed**：合并门（riskTier=high，单向升级正常）；真机轮排期与烧板时序。
- **decisionCoverage `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**无**（本包 `taskpackage.json` 无 `decisionCoverage` 字段）。

---

## 本包特有条目

### a）可回滚路径

- **实现回滚**：`git revert <本包 commit>`，或直接复位 `firmware/main/application.cc` CLOCK_TICK 门控（删块顶 `state_change_pending` 取值 + 两 producer 的 `!state_change_pending &&`）→ 回到 `add8e8c6` 的 producer 形态。回滚后 host 全量回到 341/4（SCR-A16 红、3 条 auxbar 存量红）。
- **验收件**：`session_channel_resident.acceptance.c` 的 SCR-A16 case 为加法（+141/−0），revert 即移除，不动既有 case。
- **文档**：两条 debt 条目 append 段可整段删除（保留原正文），status 从未翻转。
- 无状态迁移、无数据迁移、无 wire/契约变更 → 回滚零外溢。

### b）真机六项（SCR-A16-DEV，停等 human 持板）

见 Residual Risk 第 1 条；本轮 device-round evidence = none。闭账联动见 launch-card「闭账联动」段。

### c）scope 圈定的「圈定 vs 事后全 blast radius」留根

- 圈定清单 = 7 条（本包 acceptance 种子 + blast-radius host 单测 + 5 共享缝）。detect_changes 的 impacted_total = 58 符号（全 firmware/main），但映射到测试文件后收敛为上述 7 条；host 全量 ELF 341 用例实跑 = 事后全 blast radius 的兜底观察面，二者差集未暴露新增红。圈定路径已落 `test-scope.txt` 首部注释 + 本文件 Change Size 末条 + verdict.json/verify-runs.jsonl（本轮 verify 输入即此文件）。