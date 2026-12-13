# progress · tech-debt-reduction（append-only）

## 2026-12-05 · 立项

- human 裁：新建 `tech-debt-reduction` 总流；W0 三件全上（故事 display 块 / 提醒弹窗驻留 / 固件小修批）；`261024-qa-session-timeout-producer` 与 W0 并行点火。
- 同日真机清理轮已把 tech 未结从 42 降到 39，并落两条 MAJOR 新债（TECH-261205 两件）；账本已提交 `f034a833`。
- 下一步：W0 三包走 `/triage-change` 判档与拆包；261024 包做 intake 复核对齐 261117 的 `EndVoiceSession` 扩展后点火。

## 2026-12-05 · 261024 包核实：已被 261116 替代（不点火）

- 实读 `firmware/main/application.cc:570-593`：60s 无语音超时已在 `261116-channel-resident-core` P1 T2 落地（`session_voice_watch` + `KVW_ACT_IDLE_FIRE` + `session_idle_timeout` → `HandleEndVoiceSessionEvent`）；`firmware/main/qa_session_timeout.*` 不存在。
- 结论：`delivery/taskpackages/261024-qa-session-timeout-producer` 是陈旧重复包，**不点火**（待主线程按 superseded 关闭）；TECH-261014-session-end-channels-unwired 方向①的剩余问题 = TECH-261203 的 quiet_s 入口复位，修好后 60s 收尾可同轮真机复验。

## 2026-12-05 · W0 拆包落盘（architect review + human 触点①）

- 四包落盘：`261205-story-organize-fence-strip`（Lite/medium）、`261205-reminder-popup-idle-persist`（Full/high）、`261205-session-watch-entry-race`（Full/high）、`261205-story-list-screen-y`（nano/low）。
- 两处根因更正已写入各 plan：3a = 事件序竞态（不是入口漏复位）；2 = 三处 mid_mode 门控 + TTS 覆写 answer label。
- 261024 包判 superseded（261116 P1 T2 已交付 60s 超时）；plan.md append 裁决、不点火、目录保留。
- 执行 lane：A（front 包 1）与 B（固件 3a→2→3b 串行）可同时起；各包到真机门前停等。
- 四包 + 261024 superseded 裁决 + INDEX 重建已 `6a68d578` 提交；剩触点③ `/build-feature` 点火。

## 2026-12-05 · W0-3a 点火（lane B 首包）

- **调度判定**：依赖满足（四包 + superseded 裁决已在 main `add8e8c6`）；运行时树 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`）空闲——上一个 dev Pod `261128-pfd-device-confirm` board status=`merged`（2026-12-04），无 `queued/running/verifier-green/ready-to-merge/merging/awaiting-human*` 活跃 Pod 占树/占分支（互斥租用检查过）。lane A（front `261205-story-organize-fence-strip`）与 lane B（固件 3a→2→3b 串行）可并行；**本包为 lane B 3a 首点火**（W0 三包排序 3→2→4 之 3）。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261205-session-watch-entry-race --base-ref add8e8c6` = GREEN（blocking ∅；PROPOSAL 检查 n/a——upstreamRef 是 debt md 非 PROPOSAL；decision-coverage.json 在册，launchPreconditions 本包无待核项）。`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261205-session-watch-entry-race.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-m2`。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-m2`（已 `list_projects` 核在册；ARQ-260905 launch 面必办项满足，不降级读文件）。
- **固件环境**：复用树沿用（无需等价化步骤 4）；`host_app/sdkconfig` 交接按纪律未保留→本轮 host 构建自 `sdkconfig.defaults` 冷重生成。
- **基线锚（host 面 / firmware）**：命令 = `wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build` 建 + `host_infra_test.elf` 跑（仓根起）；日期 2026-12-05；量测 HEAD `add8e8c6`；面域 = host（firmware）。firmware 自上一个 host 锚 `b4112a68`（324/3）起含 W2 增量，**旧锚作废须本轮实跑**；具体计数见下一行（构建完成后 append）。
- **consumer 差异判停**：consumer 跑 `git diff --quiet add8e8c6 HEAD -- firmware`——零差异引本锚、有差异重跑该面。**server 面**：本包 changeManifest 与 `server/**` 交集 = ∅，不引用不跑。
- **载体**：`delivery/taskpackages/261205-session-watch-entry-race/{taskpackage.json,plan.md,launch-card.md}`；真机门前停等（`awaiting-human:real-device`），不自行烧录。
- **基线锚实测回填（host 面 / firmware，量测 HEAD `add8e8c6`，2026-12-05）**：**340 Tests / 3 Failures / 0 Ignored**。3 红全为既有存量美术锚 `p1_auxbar_style.acceptance.c`（AB-A1 `ic_batt_15` / AB-A2 `ic_thermo_12` / AB-A4 `ic_wifi_14`，RED(infra)/RED 库存），与 `b4112a68` 锚同型、非本包责任；W2 增量零新增红。命令 verbatim：`wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build` 建 + `cd firmware/main/test/host_app && ./build/host_infra_test.elf` 跑（仓根起）。→ `taskpackage.json` 的 `knownRedFloor` 即此三锚，acceptance-author 冻结轮新增红才是本包责任。

## 2026-12-05 · W0-3a dev-loop 到达 human 门（ESCALATE，待真机 + 合并）

- **实现**：`application.cc` CLOCK_TICK 顶取 `state_change_pending`（`xEventGroupGetBits & MAIN_EVENT_STATE_CHANGED`）+ 两 producer（60s / D3）各加 `!state_change_pending` 门控（builder，+14/−2，零缝改动、`session_voice_watch.*` 零 diff）。SCR-A16 冻结（acceptance-author，additive +141/−0）。
- **验收红→绿**：红基线 341/4（SCR-A16 正锚 a 红：CLOCK_TICK 区 `xEventGroupGetBits`=0）→ 修复后 **341/3**（SCR-A16 绿，仅 3 auxbar 存量红）。mutationEvidence.perAcceptance（a/b）基于此真实两态回填。
- **verify**：scoped 8/8 + final 10/10 全绿（final 需 `--scope-file`=test-scope.txt）；scope 圈定正常（10 changed_files 全 `firmware/main`，实现 diff ⊆ changeManifest；`docs/contracts/**`、`server/**` 零 diff）。
- **收口**：integrator commit `880a5a41`（docs-sync 两 debt 条目 append 提 SCR-A16、status 维持 deferred；closeout ok，INDEX 单行 closed；docs-delta / review-packet / test-scope 齐）。
- **supervisor 合并门**：机械裁决 **ESCALATE**（riskTier=high、declared-raises、priority-before-evidence；evidenceComplete=true、bearingFactOk=true、r1 scoped + r2 final 均 observedGateExit=0）；commit 承重证据。
- **停 human（两个门）**：① **真机六项 SCR-A16-DEV**（human 持板，race 不可靠复现，host 只有结构源锚）；② **合并门**（riskTier=high → 人批后 `merge-driver --pod 261205-session-watch-entry-race --human-approval-ref <eventId>`，planner 落 pod-events `approve-escalated-merge`）。Pod 不 push / 不 merge / 不烧板。
- **闭账联动**：TECH-261203 与 TECH-261014 方向① status 维持 deferred；真机第①项（静置 60s → `session_idle_timeout src=idle`）PASS 后由主线程翻 accepted。

## 2026-12-05 · W0 lane A 点火准备（261205-story-organize-fence-strip）

- **调度判定**：lane B 的 3a（`261205-session-watch-entry-race`）已于 13:21 占用 pod-m2（board status=running），故 lane A（本包）不与 3a 同树；按 human 2026-12-05 裁定复用空闲树 `C:/AI/KidPal-pod-channel`（常驻分支 `dev/pool-channel`）。该树上一包 `261116-channel-resident-core` board status=merged；复位前无 queued/running 等活跃 Pod 占树/占分支（互斥租用检查过）。
- **树同步**：`dev/pool-channel` 原 HEAD `79e5aea9`（261128 W2 launch-prep 残留，落后 main 36 提交、非 main 祖先）；已复位到 main `add8e8c6`（W0 拆包制品均在 main，复位零丢未点火制品）；复位前残留提交已备份至 `backup/pool-tip-20261205-2203`。复位后 0/0 vs main、工作树净。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261205-story-organize-fence-strip --base-ref main` = GREEN（blocking ∅；decision-coverage.json 在册 warn）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261205-story-organize-fence-strip.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-channel`。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-channel`（`list_projects` 在册）；复位含 112 文件差，索引由 watcher 自动增量刷新。
- **固件环境**：本包 server-only、`firmware/**` 零触碰——复用树沿用，无需等价化；真机轮按需退主 checkout 构建烧录。
- **lane A 基线锚（server 面，五要素）**：**527 passed / 0 failed / 9 deselected / 43 subtests passed**，exit 0 · 命令 `python -m pytest -q --import-mode=importlib -m "not live" server/acceptance`（仓根起）· 2026-12-05 · 量测时 HEAD `add8e8c6`（= main tip；量测在 pod-m2 树执行，server 面与 pod-channel 复位后同点）· 面域 = server。上游已知红 = 0。consumer 差异判停：`git diff --quiet add8e8c6 HEAD -- server` 零差异引用本行、有差异同命令重跑。
- **载体**：`delivery/taskpackages/261205-story-organize-fence-strip/{taskpackage.json,plan.md,launch-card.md}`；本提交在 `dev/pool-channel` 上，点火时本树 HEAD 即本包 base ref。

## 2026-12-05 · W0-3a 闭环（PR #65 合入 + debt 结项）

- **合并**：`261205-session-watch-entry-race` 经 PR #65（`release/261205-3` → `main`）合入远端；本地 main 已 `release-pr.mjs --sync` ff 追平至 `8eba32b0`。
- **真机**：六项 SCR-A16-DEV 全 PASS（human 持板；①②③⑤ kplog 实证、④⑥ human observed）；第①项「静置 60s → `session_idle_timeout src=idle`」= 方向①闭账凭据。
- **debt 结项**：`TECH-261203-session-watch-not-reset-on-toggle`（单一方向）与 `TECH-261014-session-end-channels-unwired`（方向①②两通道齐闭，方向③手动早可用）status 由 `deferred` 翻 `closed`，`closed: 2026-12-05`，尾部各补收口段，渲染脚本自动归位 `_archive/2026/`。
- **剩余**：本 lane 下一包 = `261205-reminder-popup-idle-persist`（Full/high，固件，待点火）；`261205-story-list-screen-y`（nano/low）随后。

## 2026-12-05 · W0-2 点火准备（261205-reminder-popup-idle-persist，lane B 第二包）

- **调度判定**：3a（`261205-session-watch-entry-race`）已于 PR #65 合 origin/main、board status=`merged`；复用树 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`）空闲——树上全部历史 Pod = `merged`，无 `queued/running/verifier-green/ready-to-merge/merging/awaiting-human*` 活跃 Pod 占树/占分支（互斥租用检查过）。另两处非 merged Pod（`260829-audio-bargein-hw` queued、`261024-qa-session-timeout-producer` blocked/superseded）均不在本树。按 task_plan W0「固件三包串行序 3 → 2 → 4」，本包为 3a 之后的第二包。
- **树同步**：`dev/pod-m2` 原 HEAD `48415ff3`（0 ahead / 6 behind origin/main、是 main 祖先）→ `git merge --ff-only main` 到 `b5863f55`（= main tip，含 PR #66 / W0-3a 闭账归档）；工作树净。交接卫生：删除 stale gitignored `firmware/main/test/host_app/sdkconfig`（Nov 28 残留，强制本包 host 冷构建自 `sdkconfig.defaults` 重生成）。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261205-reminder-popup-idle-persist --base-ref main` = GREEN（blocking ∅；warn = 既有 `tech-debt-reduction/decision-coverage.json` 在册提示）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261205-reminder-popup-idle-persist.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-m2`（随后 intake 翻 running）。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-m2`（`list_projects` 在册；ARQ-260905 launch 面必办项满足，不降级读文件）；ff 同步 6 提交差由 watcher 自动增量刷新。
- **固件环境**：复用树沿用（无需等价化步骤 4）；host 冷构建自 defaults 重生成（见上交接卫生）。
- **基线锚（firmware / host 面，差异判停）**：上次 producer 锚 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红 = 既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/A2/A4）。**firmware 自 `add8e8c6` 起含 W0-3a 增量（`application.cc` + `session_watch_entry_race.acceptance.c`）→ 差异判停结论 = 须重跑**，由 acceptance-author 冻结轮红基线现跑实测回填 `redBaselineResult` / `knownRedFloor`（不在 launch 面重复重头跑，避免与 acceptance-author 双烧）。**server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。
- **本包 base ref**：`b5863f5563d8bac0583da23a184923a7161645f5`（= 点火时目标树 HEAD，包首提交父；常驻分支 `dev/pod-m2`）。
- **载体**：`delivery/taskpackages/261205-reminder-popup-idle-persist/{taskpackage.json,plan.md,launch-card.md}`；真机门前停等（`awaiting-human:real-device`），不自行烧录。

## 2026-12-06 · W0-3b 点火准备（261205-story-list-screen-y，lane B 第三包 / 固件收尾）

- **调度判定**：lane B 上一包 `261205-reminder-popup-idle-persist` 已经 PR #67 合 origin/main（`27ab84a9`）、board status=`merged`；复用树 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`）空闲——树上全部历史 Pod = `merged`，无 `queued/running/verifier-green/ready-to-merge/merging/awaiting-human*` 活跃 Pod 占树/占分支（互斥租用检查过）。按 task_plan W0「固件三包串行序 3 → 2 → 4」，本包为 3a→2 之后的收尾包。
- **树同步**：`dev/pod-m2` HEAD `9f674faf`（= 当前 main tip，0 ahead / 0 behind，工作树净）；无需 ff 同步。交接卫生：删除 stale gitignored `firmware/main/test/host_app/sdkconfig`（W0-2 遗留再生面，强制本包 host 冷构建自 `sdkconfig.defaults` 重生成）。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261205-story-list-screen-y --base-ref main` = GREEN（blocking ∅；warn ∅；present = 本包 taskpackage + `m4-star-notebook/decision-coverage.json`）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261205-story-list-screen-y.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-m2`（随后 intake 翻 running）。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-m2`（`list_projects` 在册；ARQ-260905 launch 面必办项满足，不降级读文件）。
- **固件环境**：复用树沿用（无需等价化步骤 4）；host 冷构建自 defaults 重生成（见上交接卫生）。
- **基线锚（firmware / host 面，差异判停）**：上次带锚量测 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红 = 既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/A2/A4）。**firmware 自 `add8e8c6` 起含 W0-3a + W0-2 增量 → 差异判停结论 = 须重跑**，由 acceptance-author 冻结轮红基线现跑实测回填 `redBaselineResult` / `knownRedFloor`（不在 launch 面重复重头跑，避免与 acceptance-author 双烧）。**server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。
- **验证形态申报**：`deviceOutcome.userVisible=false`——`story_page.c` 属 host 可编译单元（host 真帧可见 262 处标签），不在 `verify-gates.deviceOutcomeGate.hostUncompilablePaths` 登记集，故机械设备轮不绑定本包；键帽条裁切属设备叠加层现象，真机可见性由 SLSY-X3 人工目检兜底（nano 判档前提）。
- **本包 base ref**：`9f674faf89d54b91cc4d1e5895f98133d005e049`（= 点火时目标树 HEAD，包首提交父；常驻分支 `dev/pod-m2`）。
- **载体**：`delivery/taskpackages/261205-story-list-screen-y/{taskpackage.json,plan.md,launch-card.md}`；真机目检（SLSY-X3）作为合并前人工门停等。

## 2026-12-08 · W1 点火准备（261206-front-teardown-first-leg，TECH-261011 残余补齐）

- **背景**：W1 项 5 `front-half-open-proxy`（TECH-261011）复核结论——原始 teardown 悬挂病灶已由 261021 F1（`asyncio.wait FIRST_COMPLETED`，commit `e4b6847c`）+ 261116 心跳回收消解；残余 = ① engine-leg-first 方向无冻结齿（现有 RCL-A3 / SCRF-B5 只覆盖设备腿先断）② 收尾零日志（两泵吞异常、`ws_pump_ended` 永不命中）。human 2026-12-06 裁**范围 A**：补反向行为齿 + 收尾归因日志 + debt 闭账；显式 `websocket.close`/1011（选项 B）显式排除。
- **调度判定**：单包直启、无 mergeOrder；包归属 workstream `261115-session-channel-resident`，程序级记忆留本流。复用树 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`）空闲——树上全部历史 Pod = merged，无 queued/running 等活跃 Pod 占树/占分支（互斥租用检查过）。
- **树同步**：`dev/pod-m2` HEAD `4f2cfb9d`（0 ahead / 5 behind origin/main）→ `git merge --ff-only main` 到 `2965c94c`（= main tip，含 PR #69 / W0 全批闭账）；工作树净。
- **launch 面**：`/triage-change`（2026-12-06：architect 判 ②单包 Lite / riskTier medium，human 触点①确认）→ plan.md 落 `delivery/taskpackages/261206-front-teardown-first-leg/plan.md`；planner intake 建 `taskpackage.json` + `current/taskpackage.json`（Lite、maintenance、upstreamRef = TECH-261011、changeManifest 9 路径、FTL-A1..A4）。
- **settings 机检**：`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **基线锚（server 面，五要素）**：**534 passed / 0 failed / 9 deselected / 45 subtests passed**，exit 0 · 命令 `python -m pytest -q --import-mode=importlib -m "not live" C:/AI/KidPal-pod-m2/server/acceptance` · 2026-12-08 · 量测 HEAD `2965c94c` · 面域 = server。上游已知红 = 0。consumer 差异判停：`git diff --quiet 2965c94c HEAD -- server` 零差异引用本行、有差异同命令重跑。
- **固件面**：本包 `changeManifest` ∩ `firmware/**` = ∅，不引用不跑；lite 快路径适用（server pytest 离线闭环）。
- **board 预填**：`261206-front-teardown-first-leg.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-m2`（随后 intake 翻 running）。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-m2`（ARQ-260905 launch 面必办项满足，不降级读文件）。
- **本包 base ref**：`2965c94cf1af56d09af64e05b02a80e767221510`（= 点火时目标树 HEAD，包首提交父；常驻分支 `dev/pod-m2`）。
- **载体**：`delivery/taskpackages/261206-front-teardown-first-leg/{taskpackage.json,plan.md,launch-card.md}`。

## 2026-12-06 · W0-3b 闭环（261205-story-list-screen-y 合并 main + 真机目检 PASS + debt 结项）

- **实现**：`firmware/main/display/story_page.c:67` `KSTORY_LIST_SCREEN_Y` 262 → **244**（单常量 + 注释；footer 226 未动）。兜底坐标：line_height 18 / 键帽条上沿 262 / footer 226..244 → 可容区间 y∈[244,244]。
- **验证**：scoped r2 8 闸绿（firmware-build nano defer）；10c 白盒复核（architect）PASS（是所说事 / 无出界 / 覆盖申报属实）；host 套件 344/3（3 红 = 既有 auxbar 美术锚、零新增红，story_page_v2+story_typography 两族全绿）；integrator final r3 十闸绿（含 ESP-IDF 真编译 exit 0）。
- **合并**：supervisor **APPROVE**（low）→ pre-merge-escalation PASS → **SLSY-X3 真机目检 PASS**（human 持板「可以了」，pod-events human-decision `16179d63`）→ `merge-driver --pod` 本地合 main（merge `7f619b29`，Step 5b 簿记 `d38dda23`）。board status=merged。
- **debt 结项**：`TECH-261105-p3-list-screen-label-clipped` status `deferred` → **`closed`**（closed 2026-12-06，closedBy `261205-story-list-screen-y`），尾部补闭账段，`debt-render` 自动归位 `docs/debt/tech/_archive/2026/`。
- **W0 收尾**：W0 四包（front 1 + 固件 3a/2/3b）全部闭环；tech-debt-reduction 的 W0 止血批完成，下一步进 W1（会话生命周期收口，挂 261115）。
- **待办**：远程发布 = 主线程跑 `release-pr.mjs --publish`（推 `release/*` + 开 PR，PR 合并 human 点）。

## 2026-12-08 · W1 项 5 闭环（261206-front-teardown-first-leg，TECH-261011 闭账）

- **实现**：`server/gateway/front/front_app.py` ws_gateway 收尾 try 块内、`_done` 异常检查后、finally 前加**恰一处**结构化日志 `ws_session_teardown corr_id=%s first_leg=%s`（`first_leg ∈ {engine, device, both}`，按 pump_up/pump_dn 在 FIRST_COMPLETED 的 `_done` 成员判定）。零控制流变更、`ws_pump_ended`（异常逃逸语义）不动、不触 `websocket.close`/1011 面。新冻结件 `server/acceptance/test_front_teardown_first_leg.acceptance.py`（FTL-A1..A4，双桩重建；不依赖 mock 库）。
- **验证**：acceptance-author 冻结红基线 3F/1P（A2/A3/A4 红于 token 不在世、A1 must-stay-green 绿）。verifier scoped r2 绿；integrator **final r3 十闸全绿** `observedGateExit=0`（`--scope-file` 圈定；含 **ESP-IDF 真编译** pass / idf.py via venv）。实跑：unit 闸 575 passed / 9 deselected / 45 subtests / 0 failed；acceptance 闸 538 passed（= 上游基线 534 + 4 条新 FTL，全绿）/ 9 deselected / 45 subtests / 0 failed——零新增红、既有冻结件零回退。`verifier-evidence-check` factOk=true。
- **debt 结项**：`TECH-261011-front-half-open-proxy` status `deferred` → **`closed`**（closed 2026-12-08，closedBy `261206-front-teardown-first-leg`），正文 append 闭账段（含 human 2026-12-06 范围 A / 选项 B 排除）；`debt-render` 自动归位 `docs/debt/tech/_archive/2026/`，两 INDEX 再生。
- **W1 销账口径收窄**：task_plan W1 项 5「泵收场时主动收设备腿」经 human 范围 A 裁决读法收窄 = 261021 F1 FIRST_COMPLETED + 正常路径设备腿 **ASGI 隐式关闭**；显式 close 属**选项 B、已排除**（不欠）。
- **证据指针**：`delivery/taskpackages/261206-front-teardown-first-leg/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/r3.json}`。

## 2026-12-10 · W1 项 6 裁决：vad-recording-enter 接受现状（不建包）

- **human 原话**：「这个不改了，就当前这种实现方式行了。我觉得影响不大」。
- **处置**：`TECH-261122-vad-edge-recording-enter` status `deferred` → **`accepted-risk`**——切 REC 判据维持 VAD 电平沿现状，需求文本零改动，不采 architected 方案 A，不建包、不进任何面 loop；task_plan W1 项 6 销账行记同一裁决；重开条件 = 观感反馈升级 / 需求重评 / 记录会话入口或页态转移面再次动工时按新需求评估。
- **W1 剩余** = autoconnect B4/B8 真机轮（非包，需 human 持板断网）；B5 已于 2026-12-05 PASS。
- **发布**：PR #70（`release/261210`，tip `d2678dee`）已合并 origin/main（merge `9dfc6826`），本地 main 已 `release-pr.mjs --sync` 追平。

## 2026-12-10 · W1 项 7 裁决：autoconnect B4/B8 真机轮跳过（accepted-risk）

- **human 原话**：「这个断网不好测，也跳过吧」。
- **处置**：`TECH-261014-autoconnect-gives-up-silently` status `deferred` → **`accepted-risk`**——长重试实现已由 261117 落地（退避 `{5,10,20,40,60}` + 恒 60s 稳态 + 离线期人工意向位），B5（front 重启约 6 秒自愈）2026-12-05 真机 PASS；B4/B8/B6/B7 不再安排真机轮，残余证据接受不验；重开条件 = 连接/重连面再次动工或现场出现离线不自愈反馈。
- **W1 收口**：项 4 superseded、项 5 闭环（261206）、项 6/项 7 接受现状 → **W1 会话生命周期收口全部处理完毕**；下一波 = W2 提醒与课表链路（`schedule-chain-batch` / `deploy-observability-batch`）。

## 2026-12-10 · W2 项 8 triage：schedule-chain-batch 拆解（P1 accepted-risk / P2 立包 / TECH-261012 不立包）

- **复核触发**：human 质疑「补 ※ 前缀——这不是已经改成下划线了吗，为什么还补？」要求先确认问题是否仍存在。
- **实跑复核**：需求 v1.69 退役的是**可见的 ※ 字形**（`requirements.md:225/:277/:953`）；`firmware/main/display/home_p1.c:849-866` 以 name 首字符 `0x203B` 作**不可见带内信号**触发下划线并剥离字形；`home_upcoming_payload` 实跑输出裸名（`{"time":"14:00","name":"牙医复诊"}`）、无 ※；固件冻结件 `p1_home_16px.acceptance.c:107-108` 自述「上游须落 ※，否则真机永不触发」。→ **问题真实存在**（首页下划线真机从未触发），但属观感项、非数据错误。
- **human 裁决**：**不修 P1，只做 P2**。`ARQ-261029-home-temp-marker-producer` status `blocker → accepted-risk`（M6 P3 观测按「受限」记录）；milestone M6 nextAction 同步改写。
- **P2 立包**：`261210-schedule-skill-period-7-align`（Lite/low，挂 m3-schedule）——两份 `kidpal-schedule-answer/SKILL.md` 的 `第1节…第6节` → `第7节`（第7节 = 下午第三节课 = 兴趣课）；来源 = `TECH-261030-schedule-answer-skill-period-stale`。
- **TECH-261012**：仓内离线面已 100% 闭（2026-10-13 的 261013 批逐条实读复核）；仅剩 QSW-A5 live 运维验证 → 不立包，交主线程部署轮/运维账。
- **契约 §2.2 样本表第 6 节陈旧**：示例陈旧、解析器 N-agnostic，不单起 `/arch-change`；建议登记 contract 域 debt 等下次契约门（待落）。

## 2026-12-10 · W2 项 8 P2 收口：`261210-schedule-skill-period-7-align`（TECH-261030 仓内半闭环）

- **交付**：两份 `kidpal-schedule-answer/SKILL.md`（`workspace-kidpal` / `workspace-main`）第 2 步枚举行 `第1节…第6节` → `第1节…第7节`，并在括号内补「第7节 = 下午第三节课 = 兴趣课」映射。连同早已正确的 `workspace-main/AGENTS.md:224`，仓内三处口径一致；skill 目录内无第三份陈旧副本（`第1节…第6节` 全目录计数撤至 0）。零代码 / 零契约 / 零 firmware diff（NO_CONTRACT_CHANGE）。
- **验证**：新冻结件 `server/acceptance/test_schedule_skill_period_align.acceptance.py`（SPA-A1..A5）5/5 绿；server 全量 acceptance 离线基线 543 passed / 0 failed（相对冻结前 538 增 5 条 SPA，零新增红）。scoped r1 + integrator final r2 走 `--scope-file` 圈定（全量 acceptance 面 + 内容读取面）。
- **debt 处置（SPA-X3）**：`TECH-261030-schedule-answer-skill-period-stale` 正文 append 修复段，**status 维持 `deferred`、不填 `closedBy`**——live 两处副本同步 + 真机/QQ 第7节复证归主线程部署轮（SPA-X5），live 证据落账时再翻 closed（合并 ≠ 部署，live 门只认 live 证据）。
- **任务卡面**：task_plan W2 项 8 的 P2 行已加仓内交付 / 剩余 live 销账注记；本段 + m3-schedule progress 同步簿记。
- **证据指针**：`delivery/taskpackages/261210-schedule-skill-period-7-align/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/r1.json, verifier-evidence/rounds/r2.json}`。

## 2026-12-11 · W2 项 8 P2 合并落账（261210 合本地 main）

- **dev-loop**：headless planner 2026-12-10 22:33 点火（`/build-feature 261210-schedule-skill-period-7-align`），22:51 收口；board `awaiting-human:merge-gate`。SPA-A1..A5 5/5 绿、全量 acceptance 543 passed / 0 failed（主线程独立复跑确认）、final 十闸绿、`evidenceComplete=true`。
- **合并门**：supervisor 机械闸 ESCALATE——`all-mock` 启发式对纯文本静态断言件结构性假阳（测试面天然无 DB/事件标记；与 261206 同型）。human 2026-12-11 AskUserQuestion 选「批准合并」（不额外登记同型先例），pod-events human-decision `7033e669`；merge-driver `--pod … --human-approval-ref` → 前置升级闸 PASS → 本地 main **merge `ebc8b93a`**、Step 5b 簿记 `db5e0e83`；board `merged`。
- **剩余（非 blocking，主线程部署轮）**：ECS `deploy.sh` 铺设两处 live skill 副本 + `verify-deploy.sh` md5 回绿 + 真机/QQ 问一轮课表（含「下午第三节课」）→ 证据落账后翻 `TECH-261030` closed；远程发布 = `release-pr.mjs --publish` + human 网页合 PR。

## 2026-12-11 · W2 项 8 P2 部署 + 真机复证 + 闭债（W2 项 8 完结）

- **部署**：PR #71（`release/261211`）由 human 合并 origin/main（merge `f7b2aef5`）；`release-pr.mjs --sync` 追平本地 main。ECS `deploy.sh` 部署 `f7b2aef5`——铺放 3 件（两份 `kidpal-schedule-answer/SKILL.md` + 261206 顺带的 `front_app.py`），引擎面零变更未重启，front 重启后 `active`、8000 在听；部署前漂移 0、部署后 `verify-deploy.sh` `{"drift_count": 0}`，快照 `/opt/kidpal/deploy-backups/20261211-214623`。
- **live 核验**：两处副本 `:19` = `第1节…第7节` + 「第7节 = 下午第三节课 = 兴趣课」，`第6节` 计数 0。
- **真机复证（human 持板「都正常」+ engine log 实证）**：front 重启后 21:46:34 设备重连、新会话加载新 skill；21:47:56 ASR「周一下午第三节课是什么？」→「周一不在今天和明天的课表摘要里，我去翻一下课表哈」→「周一的下午第三节课（第 7 节，也就是兴趣课）是**足球**」。核对 live `schedule.md` 周一第 3 节、第 7 节均为足球——回答准确，路径 = 摘要窗口外读文件（skill 正路径）。
- **闭债**：`TECH-261030-schedule-answer-skill-period-stale` status `deferred` → **`closed`**（2026-12-11，closedBy `261210-schedule-skill-period-7-align`），正文 append live 复证段，`debt-render` 归位 `docs/debt/tech/_archive/2026/`。
- **W2 项 8 收口**：P1 accepted-risk（不修）、P2 仓内 + live 双半齐闭、TECH-261012 离线面已闭（仅剩 QSW-A5 live 运维验证）——`schedule-chain-batch` 处理完；W2 剩 `deploy-observability-batch`。

## 2026-12-11 · W2 项 9 包一交付：`261211-deploy-observability-batch`（部署可观测性，仓内面）

- **范围**：把 engine-patch 的挂载/标记行核验与 edge-tts 可用性从人工升级为机械核验 + 主动探针 + QQ 告警；对应 `TECH-261023-edge-tts-drm-single-point`（发现路径）、`ARQ-260907-engine-deploy-patch-drift`（机械门）、`TECH-261012-edgetts-403-hotpatch`（重建复证证据面）。零 wire、零契约、零固件 diff（NO_CONTRACT_CHANGE）。
- **实现内容**：① `engine_patch_check.py`（期望挂载集只从 `docker-compose.yml` 现推，四项核验：挂载在位 / 单文件容器内 md5 == 宿主源 / edge-tts 版本与 `__file__` 遮蔽 / 标记行三态——有标记绿、无标记且超宽限期建连红、无标记无建连不判、`persistent-session patch INACTIVE` 确定性红），由 `verify-deploy.sh` 尾部 engine-patch 段接入（非零置 `VERIFY_RC=1`、`--no-alerts` 透传、零网络合成调用）；② `tts_probe.py` + 独立 `kidpal-tts-probe.service/.timer`（每 6h :41 错开整点、`Persistent=true`，容器内经 `docker exec` 调 `edge_tts.Communicate().stream()`，green/red/unknown 三态、连续 3 次 unknown 升级 red，落独立 `tts-probe.json`，**不进 verify-deploy.sh / 不写 deploy-drift.json**）；③ 告警通知 `openclaw-patch/ops_alert_gate.py` + `ops-alert.trigger.js` 薄壳 + manifest `cron_jobs` 增 `kidpal-ops-alert`（每小时，指纹去重 + 确认状态件，确认前不重复推送）；④ 接线泛化 `deploy.sh`（两个 timer 都 daemon-reload + enable，判据改为 `/etc/systemd/system/` 单元文件在位）/ `manifest.yaml`（tts-probe 两条 unit + 告警作业）/ `ecs-bootstrap.md`（新 timer 安装步）/ `README.md`（核验方式改述为机械核验，保留镜像升级前上游 `core/` diff 提示，补 `--first-run` 脱困口）。
- **验证证据**：新冻结件 `test_deploy_observability_batch.acceptance.py`（DOB-A1..A12）12/12 绿；新单测 `test_deploy_observability_units.py`（假 docker 可执行子进程真跑）18 passed；server 全量离线基线 555 passed / 9 deselected / 45 subtests passed（相对冻结前 543 新增 12 条 DOB，零新增红）。scoped r1 绿（`verifier-evidence/rounds/r1.json`，observedGateExit=0）；integrator final r2 走 `--scope-file` 影响面圈定（内容读取面 20 件验收 + 新单测 + 告警闸/engine-patch 同族），终验结果见 `verifier-evidence/rounds/r2.json`。
- **debt 处置**：三条（`TECH-261023` / `ARQ-260907` / `TECH-261012`）**status 维持 `deferred`、不填 closedBy**——机制已在仓内，live 运维证据未落，live 门只认 live 证据；正文各 append「仓内已交付」段，live 证据落账后由主线程翻 closed / 降级。
- **剩余（非 blocking 本包合并，主线程 + human 运维窗口）**：DOB-L1 手动触发探针服务退出 0、状态件 `state=green`（edge 7.3.1）；DOB-L2 `verify-deploy.sh` 退出 0 且 engine-patch 段挂载全在位；DOB-L3 `systemctl list-timers` 见探针下一跳；DOB-L4 告警闸演练一次确认 QQ 通道可达；证据落 `live-evidence.md`。首铺需 `deploy.sh --first-run`（manifest 新增两 unit 在 live 尚无对应文件）。
- **后续**：包二 `261211-dashscope-tts-backup`（DashScope 备份 TTS 预接线 + 探针双目标 + 切换手册）待开发，launch 前置 = 需求面 `32adb759`（v1.74 NFR-SEC-2 第⑥条出网路径）已回填；架构文档批（§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）按 spine 顺序 4 在两包合并后另走 `/arch-change`。
- **证据指针**：`delivery/taskpackages/261211-deploy-observability-batch/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/r1.json, verifier-evidence/rounds/r2.json}`。

## 2026-12-11 · W2 项 9 包二交付：`261211-dashscope-tts-backup`（阿里云 DashScope TTS 备份预接线，仓内面）

- **范围**：把 `TECH-261023-edge-tts-drm-single-point` 的「备选 TTS 未接通」风险从「edge 失效需 human 临时写代码」降为「人工改一个开关 + 重启引擎」——备份 TTS 预先接好但保持休眠，**人工切换 + 机械发现**（不做引擎内自动故障转移）。对应需求面 v1.74 · NFR-SEC-2 第⑥条出网路径（回复文本 → 阿里云 DashScope TTS，切换后生效）。零 wire、零契约、零架构、零固件 diff（NO_CONTRACT_CHANGE）。
- **live 事实修订**：引擎容器已内置 `core/providers/tts/alibl_stream.py`（`type=alibl_stream`、默认 `format=pcm`），引擎 `initialize_tts` 按 `TTS[selected_module.TTS].type` 装载 → 备份**不新增 provider 文件、不新 bind-mount、不为备份重建容器**，只改 overlay 与配置。
- **实现内容**：① `server/deploy/provider.config.yaml` 增备份 TTS 声明块（`type: alibl_stream` / `model: qwen-audio-3.1-tts-flash` / `voice: longanhuan_v3.1` / `format: pcm` / `api_key_env: DASHSCOPE_API_KEY`，休眠态）；② `server/deploy/apply-xiaozhi-overlay.sh` 的 `selected_module.TTS` 由 `KIDPAL_TTS_SELECTED` 决定（默认 `EdgeTTS`，env 优先回落 `secrets.env`；**非法开关值 / 选中备份但 `DASHSCOPE_API_KEY` 为空 → 写产物前 fail-closed 拒绝渲染**，避免引擎每次建连初始化抛异常 = 语音全哑），`TTS.AliBL` 与 `TTS.EdgeTTS` 两块并存恒渲染；③ `server/deploy/manifest.yaml` 的 `.config.yaml` 锚集增备份锚（`AliBL` / `qwen-audio-3.1-tts-flash`，休眠态也恒渲染故默认 EdgeTTS 部署即命中）；④ `server/deploy/tts_probe.py` 扩第二目标（`--target alibl`，model/voice/format 从 live 渲染产物 `.config.yaml` 读、密钥经 `docker exec -e` 注入不进命令行/ps、先验容器内 `alibl_stream.py` 在位——缺 = 备份降级、主备同轮加探，主路径红=urgent / 备份红=warning，独立状态件 `tts-probe-alibl.json`）；⑤ `server/deploy/README.md` 切换 / 回切 / 回退手册。
- **验证证据**：新冻结件 `test_dashscope_tts_backup.acceptance.py`（DTB-A1..A8）8/8 绿；新单测 `test_tts_backup_switch_units.py` 17 passed；server 全量离线基线 563 passed / 9 deselected / 45 subtests passed（相对包一 555 新增 8 DTB，零新增红）。scoped r1 绿（`verifier-evidence/rounds/r1.json`，observedGateExit=0）；integrator final r2 走 `--scope-file` 影响面圈定（读 overlay / provider.config / manifest 的 20 件验收 + 新单测 + 包一单测，detect_changes per-Pod 索引可用、impacted_total=0 属数据/脚本叶面形态），十闸全绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0、`verifier-evidence-check` factOk=true）：acceptance gate 296 passed / 9 deselected、unit gate 331 passed / 9 deselected。
- **debt 处置**：`TECH-261023-edge-tts-drm-single-point` 正文 append「包二仓内已交付」段，**status 维持 `deferred`、不填 closedBy**——live 切换演习证据未落，live 门只认 live 证据；证据落 `live-evidence.md` 后由主线程评估结项 / 降级。
- **剩余（非 blocking 本包合并，主线程 + human 持板窗口）**：**live 切换演习**——改 `secrets.env` 的 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart xiaozhi-esp32-server` → 探针 `--target alibl` 状态件 green（红 = 备份降级 warning）→ human 听音（出声、音色可接受）→ **触发一轮会出画面的对话**（查字 / 课表 / 积分）确认 display 下发正常、播报不混入 display 原文（双流 provider 与 display 剥离的配合从未验证，此步必做）→ 切回 `EdgeTTS` 复验；证据落 `live-evidence.md`，失败则回退 Edge 并登记不兼容点。
- **残余风险（申报）**：a) 备份降级（`tts-probe-alibl.json` severity=warning + systemd failed）**不接 QQ 告警闸**——`ops_alert_gate` 当前只读 edge 主路径槽，属清单外、本包未扩（备份降级 ≠ 服务中断，主路径另由包一探针 + QQ 覆盖）；b) 真实 DashScope WS 合成只在 offline 用假 docker 桩验证控制流（协议直连逻辑由 live 只读探针先例背书），真实出网归切换演习；c) 双流 provider × display 剥离配合未验，切换演习必须触发出画面对话。
- **证据指针**：`delivery/taskpackages/261211-dashscope-tts-backup/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2}.json}`。

## 2026-12-12 · W2 项 9 live 收口回归包：`261212-deploy-observability-live-fix`（launch 面准备）

- **调度判定**：单包（无 dependsOn / mergeOrder），复用 tree `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`）；同树既有 Pod 全部 merged，互斥租用通过。
- **触发**：261211 两包 live 首铺（deploy-clone @ e69919ca）暴露三处默认路径/静默失败缺陷 + human 听音定选备份音色 `longwan_v3.1` + overlay 注释插值密钥（原包 NIT 5）。
- **分档**：② 单包 Lite（medium / regression）；architect 比例化 review + human 触点①确认；plan 落 `delivery/taskpackages/261212-deploy-observability-live-fix/plan.md`。
- **launch 面**：check-launch `--base-ref dev/pod-m2` ok（warn = decision-coverage，regression 不适用）；settings-lint 3 files / 0 RED；专属图索引 `C-AI-KidPal-pod-m2` 在册；board queued + worktreePath 预填；启动卡已在包目录。
- **基线锚（server 面）**：`563 passed, 9 deselected, 45 subtests passed, 1 warning in 65.83s`；命令 `python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"`；量测日期 2026-12-12；量测时 HEAD `bedd296a72f5361d68f1d5ab6414c5aca62344a2`；面域 `server`。
- **live 现状（同窗口实测）**：容器重建 3081820c→d67ace1c，edge-tts 7.3.1、四条补丁标记行 active、engine-patch 断言（指向 live compose）drift 0；切换演习 human 确认功能面通过（声音 + display 下发 + 不混播原文），音色不合已回切 EdgeTTS；两槽探针 green（edge 11952 bytes / alibl 72960 bytes，alibl 当前需 `KIDPAL_SECRETS` 覆盖，待本包修默认路径）。
- **剩余**：dev loop → 合并 → `deploy.sh --first-run` → 创建 `kidpal-ops-alert` cron → 干净 verify → 三 debt 翻账 + 告警闸扩展小包（human 已裁两个都推 QQ）。

## 2026-12-12 · W2 项 9 live 收口回归包交付：`261212-deploy-observability-live-fix`（仓内面）

- **范围**：收口 261211 两包 live 首铺暴露的三处默认路径 / 静默失败缺陷（engine_patch_check 相对挂载源展开基目录、tts_probe 默认 secrets 路径、deploy.sh timer 启用失败可见），按 human 2026-12-12 听音定选把备份音色改为 `longwan_v3.1`（龙婉），并修掉 overlay 渲染注释的密钥插值泄漏（261211 包二 pod-retro NIT 5）。零 wire、零契约、零架构、零需求、零固件 diff（NO_CONTRACT_CHANGE）。
- **实现内容**：① `engine_patch_check.py` 新增 `DEFAULT_ENGINE_DEPLOY_DIR`（= manifest 中 `docker-compose.yml` 条目 dst 的父目录），`_resolve_compose()` 同时返回 compose 内容来源与相对挂载源展开基目录——显式 compose 文件 env 优先、其次 `KIDPAL_DEPLOY_DIR`、默认落引擎 live 部署目录；状态件增记 `compose_path` / `mount_base_dir`；② `tts_probe.py` 的 `DEFAULT_TTS_CONFIG` 与 `DEFAULT_SECRETS_FILE` 同源派生自该常量，默认 secrets 文件 = `<引擎部署目录>/secrets.env`（优先级 env > `KIDPAL_SECRETS` > 默认文件）；③ `deploy.sh` 两个 timer 的 `systemctl enable --now` 不再抑制 stderr、不再 `|| true`，失败输出 `WARN` + timer 名 + 捕获的 stderr，部署继续；④ `provider.config.yaml` 与 `apply-xiaozhi-overlay.sh` 的备份音色同步 `longwan_v3.1`；⑤ overlay 第 108 行注释 `$DASHSCOPE_API_KEY` 转义，渲染注释不再携带密钥；⑥ `README.md` 补「默认路径口径」节（默认基目录 / 默认 secrets 文件 / 三个 env 覆盖口）。
- **验证证据**：新冻结件 `test_deploy_observability_live_fix.acceptance.py`（DOL-A1..A6）**6/6 绿**；重钉后 DTB-A1..A8 **8/8 绿**（两件联跑 14 passed）；两个单测文件 **40 passed**（`test_deploy_observability_units.py` 21 + `test_tts_backup_switch_units.py` 19）；server 全量 acceptance 离线基线 **569 passed / 9 deselected / 45 subtests passed**（相对 261211 包二 563 新增 6 条 DOL，零新增红）。scoped r2 绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0）；integrator final r3 走 `--scope-file` 影响面圈定（22 件 = 20 件验收 + 2 件单测，`test-scope-final.txt` 落包目录）十闸全绿（`verifier-evidence/rounds/r3.json`，`ok:true`、observedGateExit=0）：unit gate **330 passed / 6 deselected / 6 subtests passed**、acceptance gate **290 passed / 6 deselected / 4 subtests passed**；`verifier-evidence-check.mjs --phase final --round 3` → **factOk=true**。
- **docs-sync（integrator）**：README 默认路径口径节已由 builder 补齐、integrator 复核在场；workstream progress / task_plan 本段与 W2 项 9 在途态已落；契约 / 架构 / 需求文本零改动（`docs-delta.md`）。**spine imp anchors 回填与三条 debt（`TECH-261023` / `ARQ-260907` / `TECH-261012`）翻账归主线程**——debt status 本包不动，live 门只认 live 证据。
- **剩余（非 blocking 本包合并，主线程运维轮）**：① `bash server/deploy/deploy.sh --first-run` 部署本包（部署前拦截会因 cron 缺失 + engine-patch 旧脚本假红两处 REFUSE 普通部署；provider.config.yaml 变更会重跑 overlay 并重启引擎，设备断连数秒自愈）；② 按 README 手工创建 `kidpal-ops-alert` cron 作业后**立刻**不带 env 跑一次 `verify-deploy.sh`（预期退出 0、`drift_count=0`、engine-patch 段 `OK`）；③ 手工跑告警闸确认 `fire:false`；④ `systemctl start kidpal-tts-probe.service` 确认 edge 与 alibl 两槽 green（alibl 使用真实密钥与 `longwan_v3.1` 合成）；⑤ 核对 live 渲染产物 `.config.yaml`（voice = `longwan_v3.1`、注释为字面 `$DASHSCOPE_API_KEY`、密钥只在两处 `api_key:` 承载位）。证据落 `live-evidence.md` 并补上原包未闭合的 DOB-L2。
- **证据指针**：`delivery/taskpackages/261212-deploy-observability-live-fix/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2,r3}.json}`。


## 2026-12-12 · W2 项 9 live 运维轮与收口（261211 两包 + 261212 回归包）

- **部署**：PR #74 合并（origin/main `78734b21`）→ ECS deploy-clone `deploy.sh --first-run`（07:25）→ 铺 `provider.config.yaml`/`apply-xiaozhi-overlay.sh`、重渲染 `.config.yaml`、重启引擎；自检仅剩 `kidpal-ops-alert` cron 缺失（engine-patch 段 `OK`）。
- **建 cron**：`kidpal-ops-alert`（id `28180914-a8c0-4151-ba6d-89044f40dbc6`，every 1h，trigger 内联 `ops-alert.trigger.js`，delivery none）；随后无 env `verify-deploy.sh` → `VERIFY_RC=0` / `drift 0` / engine-patch `OK`。
- **探针**：`kidpal-tts-probe.service` exit 0；edge green 11,952 bytes / 7.3.1；alibl green 96,000 bytes（`longwan_v3.1`）。
- **渲染产物**：`selected_module.TTS: EdgeTTS`；AliBL `voice: longwan_v3.1`；注释字面 `$DASHSCOPE_API_KEY`；真密钥恰 2 处（两 `api_key:` 行）、含密钥注释 0。
- **容器重建**：03:45 强制重建 3081820c→d67ace1c；edge-tts 7.3.1 遮蔽生效、四条 `patch active`、探针 green（TECH-261012 证据）。
- **切换演习**：03:47 AliBL（`longanhuan_v3.1`）→ human 功能面通过（设备出声 + display 下发 + 播报不混入原始 display 内容）→ 音色「太叼」回切 EdgeTTS；随后 12 个官方候选样音试听，human 定选 `longwan_v3.1`。
- **debt 翻账**：TECH-261012 / ARQ-260907 / TECH-261023 均 `closed`（2026-12-12，closedBy `261212-deploy-observability-live-fix`），`debt-render` 归位 `docs/debt/tech/_archive/2026/`。
- **残余**：QQ 实际投递未演练（`fire:false` 无消息；要验证需向家长 QQ 发一条真实通知，待 human 同意）；alibl 红与 engine-patch 真实漂移仍不进告警闸（human 2026-12-12 已裁另起小包）；架构文档批（§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）仍待 `/arch-change`。

## 2026-12-12 · 附带小包 `261212-ops-alert-coverage`（launch 面准备）

- **调度判定**：单包（human-ad-hoc，无 dependsOn / mergeOrder），复用 tree `C:/AI/KidPal-pod-m2`（`dev/pod-m2`）；前一包 `261212-deploy-observability-live-fix` 已 merged / 部署 / live 收口，同树无活跃 Pod。
- **分档**：② 单包 Lite / low / human-ad-hoc；architect 比例化 review + human 触点①确认；human 批准一次带测试标识的真实 QQ 端到端投递（OAC-L3）。plan 落 `delivery/taskpackages/261212-ops-alert-coverage/plan.md`。
- **基线锚（server 面）**：`569 passed, 9 deselected, 45 subtests passed, 1 warning in 68.90s`；命令 `python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"`；量测日期 2026-12-12；量测时 HEAD `288f1111ac4e62fb2667bfa09e8935d7a845ec67`；面域 `server`。
- **剩余**：dev loop → 合并 → 部署（deploy.sh 铺 `ops_alert_gate.py`，无引擎重启）→ OAC-L1/L2 隔离演练 → OAC-L3 一次真实 QQ（带测试标识）→ live 证据。

## 2026-12-12 · 附带小包 `261212-ops-alert-coverage` 交付（仓内面）

- **范围**：把 261211 落地的两类机械核验状态件接入既有 QQ 告警闸——`engine-patch.json`（`status=drift`，逐 finding 一枚 `engine:` 指纹）与 `tts-probe-alibl.json`（`state=red`，`tts-alibl:` 指纹）两来源新增，沿用既有指纹去重/确认状态件语义，四来源合并去重、互不压制。零 wire、零契约、零架构、零需求、零固件 diff（NO_CONTRACT_CHANGE）；零 `docs/contracts/**`、`docs/architecture.md`、`.claude/**` 改动。
- **实现内容**：`ops_alert_gate.py` 新增 `_engine_patch_alerts()` / `_tts_alibl_alerts()` 两个纯函数，`compute()` 新增 `engine_doc` / `alibl_doc` 两参（缺省 None = 该来源无告警，fail-safe），`main()` 新增两 env 口（`KIDPAL_ENGINE_PATCH_JSON|FILE`、`KIDPAL_TTS_ALIBL_JSON|FILE`，缺省 `<alerts>/engine-patch.json` / `tts-probe-alibl.json`）。`status==drift` 但 findings 为空时整件指纹兜底报一次；`ok`/`pending`/`unknown`/`green` 不告警；闸仍只读状态件、只写确认状态件、stdout 单行 JSON 契约不变。`ops-alert.trigger.js` 与 `manifest.yaml` 零改动（薄壳透传 + md5 登记）。
- **验证证据**：新冻结件 `test_ops_alert_coverage.acceptance.py`（OAC-A1..A5）**5/5 绿**；新单测 `test_ops_alert_gate_units.py` 17 条，与同 seam 单测 `test_cron_triggers_units.py`（7）+ `test_schedule_health_gate_units.py`（14）合计 **单测 38 绿**；server 全量 acceptance 离线基线 **574 passed / 9 deselected / 45 subtests passed / 1 warning**（相对已知红底 569 新增 5 条 OAC，DOB-A9/A10 must-stay-green，零新增红）。scoped r1 绿（`verifier-evidence/rounds/r1.json`，`ok:true`、observedGateExit=0）。
- **integrator final r2（唯一一次）**：走 `--scope-file` 影响面圈定（6 件 = 2 新测试件 + DOB 冻结回归件 + cron trigger 门禁冻结件 + 2 同 seam 单测，`test-scope-final.txt` 落包目录；base ref `288f1111`，per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用、detect_changes 圈定正常、impacted_total=1）；十闸全绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0）：unit gate **80 passed / 2 deselected / 2 subtests passed**、acceptance gate **42 passed / 2 deselected**；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- **docs-sync（integrator）**：README 四来源告警语义节（表 + 去重/恢复口径 + env 覆盖口）已由 builder 补齐、integrator 复核在场；workstream progress / task_plan 本段已落；契约 / 架构 / 需求文本零改动（`docs-delta.md`）。**spine imp anchors 回填归主线程**。
- **剩余（非 blocking 本包合并，主线程运维轮）**：① `deploy.sh` 部署本包（铺 `ops_alert_gate.py`，无引擎重启）；② OAC-L1 隔离临时 alerts + 隔离确认状态件演练 `fire:true`→回灌`fire:false`（零 QQ）；③ OAC-L2 真实 alerts 目录手工 `fire:false` + 观察一次整点 trigger；④ OAC-L3 一次带测试标识的真实 QQ 端到端投递（human 已批准，演练后立即恢复状态件并清理该指纹）。证据落 `live-evidence.md`。
- **证据指针**：`delivery/taskpackages/261212-ops-alert-coverage/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2}.json}`。


## 2026-12-12 · 附带小包 `261212-ops-alert-coverage` live 闭环

- **合并**：supervisor ESCALATE（all-mock 启发式，riskTier high）→ human 批准（pod-events `e6ff4623`）→ merge-driver 本地合并 `5b984f4a` → PR #75 merge `0a9a9e10`。
- **部署**：普通通道 `deploy.sh`（08:08）——部署前后 `drift 0`、engine-patch `OK`、只铺 `ops_alert_gate.py`、引擎零重启、`DEPLOY OK`；普通部署自锁解除。
- **OAC-L1 隔离演练**：临时 alerts + 隔离状态件，engine drift `fire:true`（含 drift_count 与 finding id）→ 回灌 `fire:false`；alibl red `fire:true`；转绿后 `notified` 清空；新状态件缺失不误报。6/6 PASS，零 QQ。
- **OAC-L2**：真实 alerts 目录 `fire:false`。
- **OAC-L3**：合成带「【测试】」标识的 engine-patch drift → `openclaw cron run` → main agent 经 QQ 私聊发送（爸爸），**human 确认「收到 qq 消息」**；演练后恢复状态件，闸复核 `fire:false`、`notified` 为空。首次尝试因过早恢复状态件未触发（时序竞态，非缺陷）。
- **残余**：状态件新鲜度判定未做（另起小包）；架构文档批待 `/arch-change`；loop-retro 阈值已达，待主线程发起。

## 2026-12-12 · 架构文档同步（deploy-observability-batch 收尾）

- **授权**：human 2026-12-12 明示「架构文档只是同步，不用走那个流程了，改吧」——跳过 `/arch-change`，由主线程直改；跳过流程与授权方记在 `docs/architecture.md` §12 该行依据列与 spine `delivery/intake/261211-deploy-observability-batch.md` anchors.arch。
- **改动面**：`docs/architecture.md` 头部需求指针 v1.74；§1.2 新增阿里云 DashScope TTS 备份行（出网路径⑥）并改述镜像行与 edge-tts 行；§1.1 / §2 上下文图 TTS 标注；§3.1 与 §4 出网路径五条→六条；§3.3 两行；§5.1 引擎部署副本补丁行；§5.3.3 新增 TTS 备份切换、部署后机械核验、告警闸三条并改写漂移告警语义；§6.6 日志源行；§8.1 风险 1。
- **机检**：`node .claude/scripts/spec-anchor-check.mjs` 绿（errors 空）。
- **未做**：ADR 未写（人工切换、DashScope 选型、主备都探的理由留痕在 spine）；loop-retro 阈值已达，待主线程发起。

## 2026-12-12 · W3 项 12 `oneshot-wrapper` 交付（仓内面，integrator）

- **包**：`261212-oneshot-wrapper-machine-marker`（Lite / riskTier=medium / sourceType=arch-review，走 `/triage-change` ② 单包 Lite，human 2026-12-12「第四点，我觉先做A」；总流 = 本 workstream W3 项 12，包归属 workstream = `device-memory-overhaul`）。对象 = TECH-261026 方案 A：给两条一次性回合（忠实整理 / 卡壳引导）的 user 消息加机器指令显式标记，使 deriver 不再把机器指令当成孩子的话语。
- **成果**：`server/gateway/front/front_app.py` 新增模块级常量 `_ONESHOT_MACHINE_MARKER`（两处消息拼装 + 写侧剥离单源消费）+ 回复侧 `_strip_oneshot_machine_marker` 写侧防护（播报 / 切标题正文 / 落盘前去掉标记、保留内容）；标记紧贴指令句之前、与指令句同行、只加不挪；不改函数签名、仍携 `user=<device_id>`。零 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`firmware/**`、`server/deploy/**` diff（NO_CONTRACT_CHANGE）。
- **验证口径**：新冻结件 OMM-A1..A6 + 重锚 memory_isolation K3 三处整条消息逐字相等断言；OMM-A7 must-stay-green 回归面（honcho_backfill / backfill 单测 / story_cancel 等 7 件）。final r3 十闸全绿（acceptance 101 passed / 3 deselected / 12 subtests；unit 176 passed / 3 deselected / 15 subtests；firmware-build 真编译），`factOk=true`、`observedGateExit=0`；test-scope 清单 9 件落包目录（base ref `9dc8c896`，per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用、detect_changes 圈定正常、impacted_total=15）。
- **停等位（非 blocking 本包合并）**：**live 抽检**——方案 A 成效离线不可证，停待主线程部署轮（观察窗约 7 天，3–5 例真机记录会话 + deriver 正向对照，新样本过程性结论为 0 才算通过）。通过后追加证据回 TECH-261026 并翻 closed；debt 现维持 `deferred`。**本段只记仓内交付，不含 live 结论。**
- **证据指针**：`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2,r3}.json}`；debt 正文方案 A 落代码段 = `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`。

## 2026-12-12 · 附带小包 `261212-home-env-battery-periodic-refresh`（launch 面准备）

- **调度判定**：单包（human-ad-hoc，无 dependsOn / mergeOrder），复用 tree `C:/AI/KidPal-pod-channel`（`dev/pool-channel`）；该树既有两包（261116-channel-resident-core / 261205-story-organize-fence-strip）均 merged，同树无活跃 Pod。
- **分档**：② 单包 Lite / medium / human-ad-hoc；architect 比例化 review + human 触点①确认（Lite；温湿度读失败保留上次值、连续 3 次失败后隐藏；SHTC3 读后睡眠一并处理；首页电量周期刷新并入本包）。plan 落 `delivery/taskpackages/261212-home-env-battery-periodic-refresh/plan.md`。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261212-home-env-battery-periodic-refresh --base-ref HEAD` = GREEN（blocking ∅；warn = 既有 `tech-debt-reduction/decision-coverage.json` 在册提示）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261212-home-env-battery-periodic-refresh.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-channel`（随后 intake 翻 running）。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-channel`（`list_projects` 在册；ARQ-260905 launch 面必办项满足）；本树快进同步 main 的 102 个提交差由 watcher 自动增量刷新。
- **固件环境**：复用树沿用（无需等价化步骤 4）；换包卫生已删除过期的 `firmware/main/test/host_app/sdkconfig`（gitignored 再生面，host 冷构建自 defaults 重生成）。
- **基线锚（firmware / host 面，差异判停）**：上次 producer 锚 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红 = 既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/A2/A4）。**firmware 自 `add8e8c6` 起有差异 → 差异判停结论 = 须重跑**，由 acceptance-author 冻结轮红基线现跑实测回填 `redBaselineResult` / `knownRedFloor`（不在 launch 面重复重头跑）。**server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。
- **本包 base ref**：`5aa32a9885ef01bac797196d11fe61ba2c1aa391`（= 建包提交；常驻分支 `dev/pool-channel`）。
- **载体**：`delivery/taskpackages/261212-home-env-battery-periodic-refresh/{taskpackage.json,plan.md,launch-card.md}`；真机门前停等（`awaiting-human:real-device`），不自行烧录。

## 2026-12-12 · 附带小包 `261212-home-env-battery-periodic-refresh` 交付（仓内面）

- **范围**：首页辅助条的温湿度与电量从「开机读一次后永不刷新」改为随既有分钟节拍（`TimeSyncPeriodicLoop`）周期重读重注入；同包补 SHTC3 读回 CRC 校验、温湿度四舍五入到最近整数、读后睡眠（0xB098）与测量等待 12 ms→20 ms。温湿度读失败保留上次值、连续 3 次失败后隐藏、读成功即恢复（human 触点①）。零 wire、零契约、零需求、零架构、零债务账本 diff（NO_CONTRACT_CHANGE）。
- **实现内容**：新建纯逻辑单源 `firmware/main/env_sensor.{h,c}`（`kidpal_env_crc8` / `kidpal_env_decode` / `kidpal_env_fail_step` / `kidpal_env_stale`，C linkage、零芯片依赖、零 ESP-IDF include，host 与设备同源）；板文件 `waveshare-s3-rlcd-4.2.cc` 新增 `RefreshEnv()` / `RefreshBattery()` 并按值捕获经 `Application::GetInstance().Schedule` 派回主循环 task，两调用排在 `ReinjectRtcTime();` 之后；`ReadShtc3` 读回后先发睡眠命令再经 `kidpal_env_decode` 校验换算，删除旧截断写法与错误注释 0x7852；两侧 CMakeLists 登记（host 侧两行排在 `host_infra_smoke.acceptance.c` 之前）。
- **验证证据**：冻结件 `firmware/main/test/env_refresh.acceptance.c`（EBR-A1/A2/A3）**3/3 PASS**；host 全量套件 **347 Tests / 3 Failures / 0 Ignored**，3 红 = `p1_auxbar_style.acceptance.c` AB-A1(:522) / AB-A2(:608) / AB-A4(:754) 存量美术锚，零新增红（EBR-X1 / EBR-A4）；变异证据 9 条（EBR-A1 四条、EBR-A2 两条、EBR-A3 三条）实跑转红并还原，写入 `taskpackage.json` 的 `mutationEvidence`。scoped r1 绿（`verifier-evidence/rounds/r1.json`）；integrator final r2（本包唯一一次）走 `--scope-file` 影响面圈定（19 件验收文件，`test-scope-final.txt` 落包目录；per-Pod 图索引 `C-AI-KidPal-pod-channel` 可用、detect_changes 圈定正常、impacted_total=4），十闸全绿且 firmware-build 真编译通过（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0）：unit 闸 scope 内 0 条可跑（诚实绿跳过，固件 host 真跑由同一 ELF 覆盖）、acceptance 闸 19 件结构对账通过；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- **docs-sync（integrator）**：契约 / 需求 / 架构文本与债务账本本包零改动——本包只改设备本地传感器读取与首页周期注入，不改版式、图标、布局优先级与 wire 形状，也不清偿任何 debt 条目，故「无需修改」；`docs/notes/board-hardware-esp32-s3-rlcd-4.2.md` 不在 Pod 内任何角色写权内，未改。workstream progress / task_plan 本段与登记已落（`docs-delta.md`）。
- **剩余事项（非 blocking 本包合并）**：① 真机确认五项（EBR-X3 / EBR-A5-DEV，清单=plan.md §5.2）**尚未执行**，需 human 持板烧录，planner 到真机门前停等（`awaiting-human:real-device`），本 Pod 不自行烧录、不伪造 PASS；② 参考树厂商驱动减 4 °C 温度补偿的做法说明模组自身发热可能使读数偏高约 4 °C——是否采用属产品层面决定，需对照参考温度计的真机数据由 human 另行裁定，不在本包范围（plan.md §7.6 范围外线索）。
- **证据指针**：`delivery/taskpackages/261212-home-env-battery-periodic-refresh/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2}.json}`。

## 2026-12-12 · W4 启动：卫生与勘误（逐条复核 + 项 14 需求面闭账）

- **复核方法**：五条债务条目（项 14 两条、项 15 两条、项 16 一条）逐条读原文，再对仓内现状核实（代码、契约、配置实读，sdkconfig 一项做了构建实测）。
- **项 14 需求对账注（`TECH-261011-spec-v5-reconcile-note-drift`）——已闭账**：`docs/requirements.md` S-F1.1 补充规则里 v1.57 登记的「V5 版式对账」注把首页描述成待修复的旧版式，而首页实现早已是常规字号文字行流、卡顶「接下来」帽标和英文简写日期。按 requirement-change 档 0 勘误通道由主线程直改：对账注改写为「对账已闭合」，版本升 v1.76 勘误，§9 变更记录表追加一行，架构文档头部需求指针同步到 v1.76；`spec-anchor-check` 通过，需求语义零变化。债务转 closed，渲染脚本已归位 `docs/debt/tech/_archive/2026/`。同一段里另有两处对账注（电量百分比取不到、明天区多项化待契约变更）也落后于实现，不在本条范围，未改，留作后续勘误候选。
- **项 14 契约 §1.5 措辞（`ARQ-260907-contract-1-5-strip-wording`）——问题仍在，另起 `/arch-change` 批**：契约 §1.5 第 3 条仍写「网关用正则切出 display 块」，而 display 块的物理剥离实际落在引擎部署副本（`server/deploy/engine-patch/connection.py` 加 `kidpal_display_strip.py`），网关是校验与下发的唯一权威并保留单帧纵深防御。按条目原定的校准口径起草契约批，同批顺带修正 §2.2 学校课程表示例只列到第 6 节的陈旧问题（真实课表为 7 节）。
- **项 15 协议版本常量（`ARQ-260906-protocol-version-pinned-constant`）——问题仍在，待 triage 定档**：`firmware/main/protocols/websocket_protocol.cc:103-106` 仍从 NVS 读 `version` 覆写默认值 1；写入面有两处（`ws_provision.cc` 的 `Provision`，全仓无调用方；`ota.cc` 激活应答的 websocket 段逐键写入）。
- **项 15 sdkconfig 空节（`TECH-261014-sdkconfig-decorative-empty-section`）——噪声方向已反转，待随固件包顺带**：在 `C:/AI/KidPal-pod-m2` 实跑 `idf.py reconfigure`，构建产物比跟踪文件**少** 5 行——10-28 的一次性操作提交（`6a360ecf`）把当时再生出的空节带进了跟踪文件，而当前依赖锁定下已没有组件登记这个菜单。把重生成后的形态提交进去即可收敛；实测后已还原文件，未直改固件实现面。
- **项 16 模拟器 LVGL 版本校验（`ARQ-260831-simulator-lvgl-version-drift`）——当前一致、断言未自动化，待 triage 定档**：模拟器（`tools/simulator/LvglPlatform/lvgl/lv_version.h`，不入库）与固件（`managed_components/lvgl__lvgl`）均为 9.3.0；架构文档 §130 的「版本必须对齐」仍只靠人工核对。
- **下一步**：契约批走 `/arch-change`；项 15 两件并入同一个固件包、项 16 单独一个工具面包，各经 `/triage-change` 由 architect 比例化 review 后交 human 确认路由。

## 2026-12-12 · W4 分流与裁定（三项各定去向）

- **项 16 模拟器版本校验——已立包并点火**：architect 比例化 review 裁 ② 单包 Lite / low，只动 `tools/`。落点 = 一个独立校验脚本挂三个时机（升降级后同步工程文件、快照回归、MSBuild 构建前目标），比对基准取固件依赖锁定文件。human 三项裁定原话「1.同意，2按你的建议，3.完全对齐吧」：档位 Lite；保留构建前目标、接受它的实跑证据后置到合并后在主 checkout 取；三段版本完全相等。包 = `261212-simulator-lvgl-version-gate`（立包提交 `bd69f2d1`），已在 `C:/AI/KidPal-pod-m2` 后台拉起开发循环。
- **项 15 协议版本常量——立包，待点火**：architect 裁 ② 单包 Lite / low，方案 = 固件把协议版本钉为常量 1、不再从设备存储读取，存了非 1 的值时打一条告警并照常工作。human 确认：写死为 1 并加告警；删掉配网函数里没有调用方的 version 形参；升级应答里的写入代码不动；v2/v3 的帧解析旧代码保留；不设真机轮。包 = `261212-ws-protocol-version-pin`。合并后 `docs/architecture.md` 有四处把 version 列为设备凭证的表述要同步，由该包的文档同步方案接手。
- **项 15 sdkconfig 空节——已闭账**：分流评审查明两项不能并包（`firmware/sdkconfig` 在合并闸的关键路径清单里，并入会让整个低风险包被升级成人工合并）。human 选「一次性提交并留记录」：在主工作目录直接提交构建重生成后的形态（恰删 5 行空注释，与真实构建产物逐字节一致），提交说明与债务条目均如实记录跳过流程。`TECH-261014` 转 closed。
- **项 14 契约措辞——契约批评审中**：`/arch-change` 批 `261212-arch-review-contract-wording-calibration`（工作树 `C:/AI/KidPal-gov-w4`）。起草范围三处契约文字（§1.5 切分职责措辞、§2.2 学校课程表示例补到第 7 节、Opus 二进制帧行按协议版本 1 的现行形态校准）加架构文档协议层一行的半句与 §12 记账；PROPOSAL 已起草并送 architect-reviewer 四查。
- **分流中新查明的事实**：契约里 Opus 二进制帧那一行自 2026-09-03 写入起就与实现不符（线上一直是版本 1 的裸帧），属既有漂移，随本批契约校准；`WsProvision::Provision` 与 `Ota::CheckVersion` 在固件内都没有调用方，历史事故的入口是直接改写设备存储。

## 2026-12-12 · W4 项 16 交付：`261212-simulator-lvgl-version-gate`（仓内面）

- **范围**：给「模拟器与固件 LVGL 版本必须对齐」（`docs/architecture.md:130`，锁 9.3.x）配构建期机械校验，清偿 `ARQ-260831-simulator-lvgl-version-drift` 的机械缺失面。单面实现，只动 `tools/simulator`；零契约 / 零架构 / 零需求 / 零固件 / 零 `.claude` diff（NO_CONTRACT_CHANGE）。
- **实现内容**：① 新增 `tools/simulator/tests/check_lvgl_version.mjs`：导出 `checkLvglVersion()` / `formatMessage()`，三段版本 MAJOR.MINOR.PATCH 完全相等才通过，三值退出（0 一致 / 1 不一致 / 2 无法校验，恒不把「无法校验」当通过），只读 `firmware/dependencies.lock` 的 `lvgl/lvgl` 条目与模拟器 `lv_version.h`，路径可经 `KIDPAL_LVGL_LOCK` / `KIDPAL_LVGL_HEADER` 覆盖；② `regenerate-vcxproj-lvgl.mjs` 在任何目录遍历与写入之前调用，不一致 / 无法校验即非零退出（1 / 2），不写工程文件；③ `verify_p1_regression.mjs` 在像素比对之前调用，失败先输出一条 `FAIL` 行（含两边版本）并计入 failures；④ `LvglWindowsSimulator.vcxproj` 末尾新增 `PropertyGroup`（可覆盖路径属性）+ `BeforeTargets="Build"` 的 `Exec` 目标（BOM + CRLF 保持，仅 +8 行）。三处调用共用同一判定函数与同一组路径入口，不另造第三套。
- **验证证据**：新冻结件 `tools/simulator/tests/lvgl_version_gate.acceptance.mjs`（LVG-A1a/A1b/A2a/A2b/A3/A4a/A4b/A5/A6）**9/9 PASS**、exit 0（A1b 对主 checkout 真实头文件 9.3.0 实跑；A5 真实脚本 + 真实工程文件 sha256 前后不变；A6 版本 FAIL 行先于像素行）。红基线（builder 动工前）全红、红因全部对应待建行为。scoped r2 绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0）；integrator final r3 走 `--scope-file` 影响面圈定（tools 面不在图索引覆盖内 → 降级圈定留痕；清单 2 件落 `test-scope-final.txt`），十闸全绿（`verifier-evidence/rounds/r3.json`，`ok:true`、observedGateExit=0），含 **ESP-IDF 真编译**（工具链可用、真编译通过）；unit / acceptance 两闸对 scope 求交后诚实绿跳过（本包验收件为 `tools/*.mjs`，不经 pytest / Unity）；`verifier-evidence-check.mjs --phase final --round 3` → `factOk=true`。
- **docs-sync（integrator）**：两个既有脚本的头注释已由 builder 随实现补齐、integrator 复核在场；本段与 task_plan W4 项 16 状态、债务条目正文追注已落；契约 / 架构 / 需求文本零改动（`docs-delta.md`）。**债务 status 维持 `accepted-risk` 不翻转**——LVG-A7（MSBuild 绿、红各一次）只能在合并后于主 checkout 实跑（工程在求值期即导入 `LvglPlatform` 属性文件），证据落 `live-evidence.md` 后由主线程翻 closed。
- **剩余（非 blocking 本包合并，主线程 / human 合并后轮）**：① 合并后在主 checkout 跑 LVG-A7——正常构建应退出 0；用 `-p:KidpalLvglVersionHeader=<不一致夹具>`（或等价属性覆盖）再构建应非零退出并打印两边版本；② 证据落本包 `live-evidence.md`，之后 `ARQ-260831` 具备结项条件（status 翻转归主线程）。
- **证据指针**：`delivery/taskpackages/261212-simulator-lvgl-version-gate/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2,r3}.json}`。
## 2026-12-12 · W4 项 14 契约批评审、落地与合并

- **批**：`261212-arch-review-contract-wording-calibration`（`/arch-change` 主路径）。PROPOSAL 由 architect 起草，architect-reviewer 两轮评审：第一轮 GREEN，留一项落地前订正——三处改动的四分类须逐项写（§1.5 切分职责 = `SPEC_CONTRACT_DRIFT`、学校课程表示例 = `CONTRACT_CHANGE_REQUIRED`、Opus 二进制帧行 = `ACCOMPANIES_SPEC_CHANGE`）；修订时另把 Opus 帧行与架构文档协议层行的新文字改成不依赖「协议版本由设备配置决定」的表述，第二轮复核 GREEN。
- **跨批协调**：并行的协议版本包（`261212-ws-protocol-version-pin`，固件把协议版本钉为常量）会让「版本由设备配置决定」的说法失效，而契约改动不能走文档追平通道，所以在契约批落地前就改成了对两种状态都成立的措辞；该固件包合并后需要同步的只剩架构文档里四处把 version 列为设备存储读取参数的表述。
- **落地与核验**：主线程按定稿方案装配 9 条编辑并覆盖契约与架构文档，逐字节与装配产物一致；契约格式检查、锚点检查、引文对账通过；landing-verifier 独立核验 PASS（13 条证伪判据全部未命中）；前置升级闸 PASS。
- **合并**：本地 main 合并提交 `172e956b`。债务 `ARQ-260907-contract-1-5-strip-wording` 转 closed，渲染脚本已归位 `docs/debt/tech/_archive/2026/`。未做：没有为这四处契约改动另建契约决策账条目（2026-10 以来各契约批均未建），需要时再补。
- **复盘**：批目录 `retro.md`。要点：起草前应先把同一事实在契约与架构文档里的全部落点查全；并行的批触碰同一事实时要交叉核对对方的新文字（这次靠这一点避免了契约刚落地就过时）。

## 2026-12-12 · W4 项 15 交付：`261212-ws-protocol-version-pin`（仓内面）

- **范围**：把 ws 协议版本从「设备存储里可漂移的 NVS 键」改为固件常量 1，清偿 `ARQ-260906-protocol-version-pinned-constant` 的读侧缺陷（历史事故：配网脚本误写 `version=2` → 设备按 v2 拆裸 Opus 帧 → 无声且无告警）。human 2026-12-12 裁定：写死为 1 并加告警；删配网函数零调用方的 version 形参与写入；`ota.cc` 写入面不动（读侧钉死后最多触发告警、无害）；v2/v3 帧解析旧代码保留；不设真机轮。零 wire、零契约、零架构、零需求、零固件 SDK 配置 diff（NO_CONTRACT_CHANGE）。
- **实现内容**：① `websocket_protocol.h` 成员 `int version_ = 1;` → `static constexpr int kProtocolVersion = 1`，类内 7 处引用随改名（v2/v3 分支保留但不再可达）；② `websocket_protocol.cc` 删「存储非零即覆写版本」，保留 `Settings settings("websocket", false)` 与 `GetInt("version")` 读作告警判据——存储值非 0 且非 1 时 `ESP_LOGW` 说明已忽略、照常用版本 1 建连；`Protocol-Version` 请求头与 hello `version` 字段改引用常量；③ `ws_provision.{h,cc}` 的 `Provision` 删 `version` 形参与 `SetInt("version")` 写入块（全仓零调用方），头注释同步；④ `firmware/main/test/host_app/main/CMakeLists.txt` 登记新冻结验收件（置于 `host_infra_smoke.acceptance.c` 之前，登记序守卫）。
- **验证证据**：冻结件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c`（WPV-A1..A5，源码结构扫描 + 扫描器自检）**5/5 PASS**（host `host_infra_test.elf` 实跑）；host 全量套件 **352 Tests / 3 Failures / 0 Ignored**（3 红 = `p1_auxbar_style` AB-A1(:522) / AB-A2(:608) / AB-A4(:754) 既有存量美术锚，零新增红；boot_auto_connect 既有锚保持绿）；红基线两通道（通道1 独立 gcc 5/4 红、通道2 冷构建 347/3）；变异取证 A1–A4 各单点转红并还原（taskpackage.mutationEvidence）；scoped r1 绿；integrator final r2 走 `--scope-file` 影响面圈定（6 件，`test-scope-final.txt` 落包目录；per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用、detect_changes 正常圈定、impacted_total=2），十闸全绿且 **firmware-build 真编译通过**（xiaozhi.elf 链接、`xiaozhi.bin` 生成、0 warning / 0 error；`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0）；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- **docs-sync（integrator）**：契约面净影响为零——契约 §四 Opus 帧行由并行批 `261212-arch-review-contract-wording-calibration` 以机制中立措辞收口（已合 main `172e956b`），本包不携带契约改动、也不把契约写进文档追平批；`docs/architecture.md` 四处（:187 协议层行 / :301 设备凭证数据表 / :373 介质禁令白名单 / :552 决策 24）把 `version` 列为设备存储读取参数的表述在本包合并后过时，「文档同步方案」逐条写入 `docs-delta.md`、走后续文档追平通道（integrator 对 spec 面零写权）；`.claude/skills/kidpal-nvs-ops/SKILL.md` 的 version 语义（:22-30）同样过时，属治理面普通文件、记为后续 `/gov-change` 事项。
- **债务处置**：`ARQ-260906-protocol-version-pinned-constant` 正文追注「仓内已清偿」段；**status 维持 `deferred`、不填 closedBy**——翻转归主线程（合并后）。可选真机实证（存储 `version=2` → 告警且语音正常）归下次真机轮由 human 决定，非合并前提。
- **证据指针**：`delivery/taskpackages/261212-ws-protocol-version-pin/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/{r1,r2}.json}`。

## 2026-12-12 · W4 收尾：项 15、16 交付与结项

- **项 15 协议版本常量——已交付并结项**：包 `261212-ws-protocol-version-pin` 的开发循环由主线程在后台拉起，验收、实现、验证、集成一次通过，机械裁决为自动批准（低风险），已合并本地 main（合并提交 `21942068`）。固件把协议版本钉为常量 1，不再用设备存储里的值覆写；存储值不是 0 也不是 1 时打一条告警并照常工作；配网函数删除了没有调用方的 `version` 形参与写入。冻结验收 5 条全绿，既有 host 套件只剩 3 条已知存量红，固件真编译零警告，四条断言各做了单点变异取证。没有安排真机轮。债务 `ARQ-260906` 转 closed。
- **项 16 模拟器版本校验——合并后实跑证据已落，已结项**：在主 checkout 实跑模拟器工程：正常构建退出 0（固件与模拟器均为 9.3.0），用改成 9.5.0 的样例头文件时构建退出 1 并打印两边版本。证据见该包 `live-evidence.md`。该包已随 PR #85 合入远端。债务 `ARQ-260831` 由 accepted-risk 转 closed。
- **合并时遇到的两处摩擦**：模拟器版本校验包运行期间，主线程往 main 追加了本流的进度记录，与包自己的记录落在同两个簿记文件上，包的前置升级闸因此报「与 main 的提交文本相撞」并停下；后台流程无权执行合并，由主线程把 main 并入开发分支、双方内容全保留后放行。它的合并驱动会改写提交历史并在同样的簿记文件上再次冲突，所以最终改用快进合并。协议版本包运行期间没有再往 main 提交簿记，一次通过。做法上要注意：开发包在后台运行时，不要往 main 提交本流的进度记录。
- **进行中**：架构文档里四处把协议版本写成「从设备存储读取」的表述，按开发包留下的同步方案走文档追平通道（批 `261212-arch-review-ws-protocol-version-docs-sync`）。
- **尚未处理**：`.claude/skills/kidpal-nvs-ops/SKILL.md` 里对 `version` 键语义的描述已过时（现在改设备存储里的 version 不再能改变协议版本），属治理面，需另起一个小批更新；开发循环的周期复盘已达到发起阈值，尚未发起；需求文档首页补充规则里另两条过时的对账注（电量百分比取不到、明天区多项化）留作后续勘误。

## 2026-12-12 · W4 全部收口：文档追平与治理批合并

- **架构文档追平——已合并本地 main**：实现追平批 `261212-arch-review-ws-protocol-version-docs-sync` 按 `261212-ws-protocol-version-pin` 留下的同步方案，改了 `docs/architecture.md` 四处把协议版本写成「从设备存储读取」的表述（协议层行、设备凭证数据表、介质白名单、决策 24），并在变更记录表加了一行。独立评审一次通过，未建跨面入口记录、未派第二核验。
- **治理批 `261212-gov-review-w4-followups`——已合并本地 main**：三份普通治理文件的过时内容已更正。`kidpal-nvs-ops` 技能说明改为「协议版本是固件常量，设备存储里的 version 键被忽略、不是 0 或 1 时只告警」，并去掉「把存储里的 version 刷成 1」的修补配方；`kidpal-live-smoke-debug` 技能说明的一句同步更正；`arch-change.md` 流程说明补上两处与合并闸实际要求一致但文档漏写的内容（清单每行要带归属与保护标记两列，冻结状态行要带版本号）。设计评审与真实改动评审均为 GREEN，前置升级闸放行后快进合并。
- **W4 三项最终状态**：项 14、15、16 全部闭环，五条债务已结项（`TECH-261011`、`ARQ-260907`、`TECH-261014-sdkconfig`、`ARQ-260906`、`ARQ-260831`）。
- **发布状态**：模拟器版本校验包与 sdkconfig 清理已随 PR #85 合入远端；协议版本常量包、架构文档追平、债务结项、本流簿记与治理批目前只在本地 main，尚未发布。
- **尚未处理**：`gov-change.md` 流程说明同样没写冻结状态行要带版本号，合并闸与共享库两个状态行解析器宽严不一，可另起小批；开发循环的周期复盘已达到发起阈值，尚未发起；需求文档首页补充规则里另两条过时的对账注（电量百分比取不到、明天区多项化）留作后续勘误。

## 2026-12-12 · 附带小包 `261212-deploy-dry-run-readonly-stamp-baseline`（launch 面准备）

- **起因**：2026-12-12 部署课表修复时，`deploy.sh --dry-run` 把 ECS 部署克隆的 HEAD 推到未部署的提交，随后的正式部署被部署前漂移核验误拦（线上文件与上一已部署提交版本一致）。human 指示「脚本问题现在起包处理」。
- **调度判定**：单包（regression，无 dependsOn / mergeOrder），复用 tree `C:/AI/KidPal-pod-channel`（`dev/pool-channel`）；该树既有各包均 merged，同树无活跃 Pod。点火前把本地 main 合回常驻分支（合并提交 `4138009f`，无冲突）。
- **分档**：② 单包 Lite / medium / regression；architect 比例化 review，human 触点①确认档位并裁定把方向 C（漂移核验以 `.deployed-commit` 戳记录的已部署提交为基准，含每晚巡检）并入本包，戳文件缺失或不可解析时直接报错。plan 落 `delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/plan.md`。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261212-deploy-dry-run-readonly-stamp-baseline --base-ref HEAD` = GREEN（blocking ∅；warn = 既有 `tech-debt-reduction/decision-coverage.json` 在册提示）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261212-deploy-dry-run-readonly-stamp-baseline.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-channel`（随后 intake 翻 running）。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-channel`（`list_projects` 在册）。
- **固件环境**：复用树沿用；换包卫生已删除过期的 `firmware/main/test/host_app/sdkconfig`。
- **基线锚（server 面，差异判停）**：上次 producer 锚 = HEAD `288f1111` / 569 passed；server 面自该 SHA 起有差异 → 重跑。结果 `580 passed, 9 deselected, 1 warning, 45 subtests passed`；命令 `python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-channel/server/acceptance"`；量测日期 2026-12-12；量测时 HEAD `4138009feb513862696368c8ce996977090f3377`；面域 `server`。firmware / host 面：本包零固件改动，不引用不跑（final 相位 firmware-build 闸照常）。
- **本包 base ref**：`4138009feb513862696368c8ce996977090f3377`（= 启动卡提交的父提交；常驻分支 `dev/pool-channel`）。
- **载体**：`delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/{taskpackage.json,plan.md,launch-card.md}`。

## 2026-12-12 · 附带小包 `261212-deploy-dry-run-readonly-stamp-baseline` 交付（仓内面）

- **范围**：修掉部署入口两个缺陷——`deploy.sh --dry-run` 会 `git checkout` 移动部署克隆 HEAD（空跑不读只写）；部署前漂移核验与每晚巡检隐含依赖「克隆 HEAD = 上次已部署提交」，HEAD 停在新提交上把未部署变更误判成线上漂移。修复后空跑只读（只 fetch 不 checkout，清单与条目内容从目标提交 `git show` 读取）；`verify-deploy.sh` 增 `--base`，缺省基准取 `.deployed-commit` 戳记录的已部署提交，戳缺失/不可解析 fail-loud（rc2、不回落 HEAD）。零固件 / 零契约 / 零需求 / 零架构 / 零 `.claude` diff（NO_CONTRACT_CHANGE）。
- **实现内容**：① `deploy.sh` 头部 `--dry-run` 说明改写；新增 `STAMP` 单源（env `KIDPAL_DEPLOYED_COMMIT` 覆盖，未设 `/opt/kidpal/.deployed-commit`）；第 0 步读戳、导出 env、`--base "$STAMP_COMMIT"` 传参、HEAD≠戳只提示不拦、戳缺失/坏戳 rc2 不取码；空跑分支只 `rev-parse --verify` 解析目标提交、铺放清单与各条目内容从 `git show` 读取、逐条目判同读目标提交字节、结束提示基准提交与 HEAD 不变；REFUSE 提示改述（基准 = 上次已部署提交、首选热修回流仓/按清单对账、`--first-run` 仅首铺）。② `verify-deploy.sh` 参数增 `--base`；开头基准解析三态（显式 / 戳 / 无戳回落 HEAD 并提示）；`git_show` 从基准提交读清单、条目源、触发器源；报告 `repo_commit` 记实际基准并新增 `base_source`。③ README 部署入口/核验段、ecs-bootstrap 一句短注。
- **验证证据**：冻结件 `test_deploy_dry_run_stamp_baseline.acceptance.py`（DRY-A1..A14）红基线 11 failed / 3 passed、修复后 **14/14 绿**；新单测 `test_deploy_dry_run_units.py` 9 绿；14 条功能性验收全部敏感变异实测转红并还原（M1–M5 + N1–N9，含 DRY-X1 强化的五条基准相关断言）。scoped r2 绿（`verifier-evidence/rounds/r2.json`）；integrator final r3 走 `--scope-file` 影响面圈定（9 件 = 2 本包 + 4 impactedTestsSeed + 3 读脚本字节的共享 seam 件，`test-scope-final.txt` 落包目录；per-Pod 图索引 `C-AI-KidPal-pod-channel` 可用、detect_changes 圈定正常、impacted_total=3），十闸全绿（`verifier-evidence/rounds/r3.json`，`ok:true`、observedGateExit=0，3m51s）：**unit 闸 135 passed / 2 subtests**、**acceptance 闸 86 passed**（6 件验收冻结件）、**firmware-build 真编译 pass**；`verifier-evidence-check.mjs --phase final --round 3` → **`factOk=true`**。
- **docs-sync（integrator）**：README「部署入口」「核验」两段与 ecs-bootstrap 一句已由 builder 补齐、integrator 复核与实现逐条一致（DRY-X4 三要点齐）；`docs-delta.md` 记 spec 面零漂移（`none`：架构文档 §5.3.3 三时机描述不因本修复失真——engine-patch 段仍读工作树 compose、三个核验时机不变；需求面无 deploy 描述）。workstream progress / task_plan 本段已落。**spine / debt 面零改动**（本包无 spine、无 debt 条目）。
- **残余（非 blocking 本包合并）**：① `verify-deploy.sh` 尾部 engine-patch 段脱困口提示措辞未改（plan §3.2 与 §6 冲突取窄，记 pod-events escalation `3bc98da6` / resolved `67eb3fa2`）；② 基准与克隆 HEAD 不一致时 engine-patch 段仍读工作树 compose；③ plan §5.2 线上核对五项 DRY-L1..L5 未执行，归主线程部署轮，证据落 `live-evidence.md`。**上线注意**：修复部署完成前不要在 ECS 跑 `--dry-run`；部署前核对 deploy-clone HEAD = `.deployed-commit`；用不带参数的正式部署、不带 `--first-run`。
- **证据指针**：`delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/{review-packet.md, docs-delta.md, test-scope-final.txt, verdict.json, verification.json, verifier-evidence/rounds/{r1,r2,r3}.json}`。

## 2026-12-12 · 需求文档 v1.77 勘误：电量与明天区两条对账注

- **已合并本地 main（`be185a74`）**：human 2026-12-12 指示「需求文档，现在就同步吧」。`docs/requirements.md` 升 v1.77（档 0 勘误，主线程直改），S-F1.1 补充规则里两条过时的对账注改写为已闭合——辅助条电量注（电量链路 2026-09 已接通并通过真机轮，2026-12 起按分钟重读）与明天区多项化注（契约 2026-10-11 已改多项数组，云端、设计稿、固件均已落地）。AC 与需求语义零改动；`docs/architecture.md` 头部需求版本指针随之改为 v1.77；spec-anchor-check 通过。
- **如实注明未验证的两点**：低电闪烁的真机可见性仍是 2026-09 真机轮的在案观察项；明天区空态话术的真机实证未见留档记录。
- **尚未处理**：`docs/architecture.md` 电池一行仍写着「固件三处未接线、真机恒显满电」，已过时，须经文档追平通道更正；需求文档里另有四条「需求先行、代码后改」的对账注（60 秒超时、键位路由、故事页改名、查字页）未逐条核对，其中 60 秒超时一项按 W1 记录看很可能也已过时。
- **真机实证补记（同日稍后，`docs/requirements.md` v1.77 勘误补记行）**：human 看真机首页后确认「明天」区空态话术「明天没有什么课喽」显示正常（原话「首页看了，有，正常」），AC6 的真机实证据此在案；上一条「空态话术真机实证未见留档」对明天区一句不再成立，接下来区（AC5）与数据未达态（AC7）两句的真机实证仍未见留档。口头确认，无日志或截图。

## 2026-12-13 · 债务处置四条 + QQ 提问补丁立包

- **债务处置（human 2026-12-13 逐条裁定）**：`TECH-261012`（QQ 课表录入）与 `TECH-261022-openclaw-prep-tax-memory-pressure`（整理回合固定延迟）转 `closed`；`TECH-261023-openclaw-tool-face-prompt-only-readonly` 转 `accepted-risk`；`TECH-261023-story-voice-discard-no-text-carrier` 随需求 v1.78（`261213-story-voice-cancel-removed`，撤录音态「讲错啦」语音取消）转 `closed`。
- **`TECH-261030-qqbot-ask-user-block` 取证与立包**：human 要求先实测提问能否发到 QQ。当日线上三次复现均为收不到；经 human 同意临时把网关日志调到调试级后定位到根因——QQ 插件对「工具类」消息只转发图片附件、丢弃文字，而 `ask_user` 的提问正是以这类消息交给插件的（日志级别事后已按备份原样恢复）。2.0.4 发布包同段逻辑仍在。human 原话「同意，打一个补丁，做吧」。
- **分流裁决（`/triage-change` 2026-12-13）**：② 单包 Lite / medium / regression；四面探测只触实现面，不建 spine；非新机制批；lite 快路径适用（三个脚本只用 Python 标准库，对副本真跑可闭环）。human 触点①四项确认：按单包 Lite / medium 起包、补丁丢失不接入每小时 QQ 告警、带提问标记的消息一律放行、暂不向插件上游报告。
- **立包**：包 = `261213-qqbot-ask-user-question-patch`，立包提交 `8d6dc646`（plan + taskpackage 草案）；债务与需求文档的账面提交 `bd664f3c`。
- **调度判定**：单包、无 dependsOn / mergeOrder，复用树 `C:/AI/KidPal-pod-channel`（常驻分支 `dev/pool-channel`）；该树各包均已合并，同树无活跃 Pod。
- **launch 机械门**：`settings-lint.mjs` = 3 files / 0 RED / 0 WARN；`portfolio-reconcile.mjs --check-launch` 首跑因 taskpackage.json 未入基准 ref 而 blocking，立包提交后复查（结果见下一行）。
- **基线锚（server 面）**：命令 = `python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-channel/server/acceptance"`（仓根起）；日期 2026-12-13；量测时 HEAD `bd664f3c`；面域 = server（firmware / host 面本包零改动，不引用不跑）。结果 `594 passed, 9 deselected, 1 warning, 45 subtests passed`。

## 2026-12-13 · W3 项 13 qqbot ask_user 子项交付：`261213-qqbot-ask-user-question-patch`（仓内面）

- **范围**：给 OpenClaw 托管的第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 的部署副本 `dist/index.cjs` 打窄补丁——带提问标记（`channelData.askUser`）的工具类消息不再「只转发附件后返回」，而是落到紧随其后的通用投递路径，复用插件原有文字去抖发送、引用回复与已发送文字登记，把提问文字发给家长。配套声明工件 + apply / rollback / 漂移核验三脚本，及部署清单、部署核验、说明文档、排障知识四处接线。清偿 `TECH-261030-qqbot-ask-user-block` 的仓内修复面。零 wire、零契约、零需求、零架构、零固件 diff（NO_CONTRACT_CHANGE）；被补丁插件文件本身不入仓、不入清单，完整性由核验脚本承载。
- **实现内容**：① `server/deploy/261213-qqbot-ask-user-question-patch/qqbot-ask-user-patch-declaration.json`（包名 / 声明版本 2.0.3 / 线上原始文件 sha256 / 插件定位 glob / 标记串 / 备份命名 / 已应用标记路径 / 回滚脚本名；零密钥）；② `apply_qqbot_ask_user_patch.py`（定位恰一个 / 已打补丁 SKIP / 版本与哈希闸 exit 3 / 锚点唯一 / 写前时间戳备份 / 原子替换保留权限 / `node --check` 失败自动还原 exit 1 / 已应用标记单写；`--dry-run` / `--node-bin` 注入桩 / `--skip-syntax-check`）；③ `rollback_qqbot_ask_user_patch.py`（取同目录最新备份还原 + 删标记，`--dry-run` 零写）；④ `qqbot_patch_check.py`（normal / not_applied / drift 三态，状态件原子写，`--no-alerts` 透传）；⑤ `manifest.yaml` 四条登记 + `verify-deploy.sh` 尾部核验段（非零置 `VERIFY_RC=1`）+ `README.md` 新小节 + `DEPLOY-RUNBOOK.md` §9 升级后必跑核验 + `qqbot-reply-diagnosis` SKILL.md 第 6 条改写。三脚本仅 Python 标准库、Python 3.6-safe。
- **验证证据**：新冻结件 `test_261213_qqbot_ask_user_question_patch.acceptance.py`（QQP-A1..A10）**10/10 绿**。scoped r2 绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0；r1 因新建落位目录未在版本管理登记为单文件被 change-manifest 拦下，登记后 r2 过，不涉代码返工）。integrator final r3 走 `--scope-file` 影响面圈定（19 件 = 17 验收 seam 件 + 2 单测，`test-scope-final.txt` 落包目录；per-Pod 图索引 `C-AI-KidPal-pod-channel` 可用、detect_changes 圈定正常、impacted_total=9 为 builtins / 同名方法噪声），十闸全绿（`verifier-evidence/rounds/r3.json`，`ok:true`、observedGateExit=0）：unit 闸 **288 passed / 5 deselected**、acceptance 闸 **258 passed / 5 deselected**、firmware-build **真编译 build-pass**；`verifier-evidence-check.mjs --phase final --round 3` → **factOk=true**。
- **docs-sync（integrator）**：`TECH-261030` 正文 append「修复已入库、待线上应用与验证」段，**status 维持 `deferred`、不填 closedBy**（live 门只认 live 证据）；`debt-render` 再生（状态未翻，INDEX 未变）。`docs-delta.md` 列全架构文档三处追平面（§5.1 OpenClaw 侧补丁同族位置 / §5.3.3 部署后机械核验描述 / §8.1 风险表补丁漂移同族位置）并指明归 `/arch-change` 实现追平通道，本 Pod 对 `docs/architecture.md` / `docs/requirements.md` 零写权。README 应用顺序补入「应用前手工 `node --check`」一步（planner 裁决：预检只做检查、不改写、不执行语法检查），已记入 review-packet。
- **剩余（非 blocking 本包合并，主线程部署轮）**：部署铺放四个工作台文件 → 人跑 apply `--dry-run` 预检 → 应用前手工 `node --check` → 正式 apply → 选窗口重启 `openclaw-gateway` → 在 QQ 上请助手指问一个问题、确认几秒内收到提问文字并回复答案、助手继续完成任务，另做一次普通 QQ 对话回归。证据落包目录并通过后，才把 `TECH-261030` 翻 `closed` 并填 `closedBy`。human 四项裁决（单包 Lite / medium；补丁丢失不接每小时告警；带提问标记一律放行；暂不报上游）已记入 debt 条目与包 origin。
- **证据指针**：`delivery/taskpackages/261213-qqbot-ask-user-question-patch/{review-packet.md, docs-delta.md, test-scope-final.txt, verdict.json, verification.json, verifier-evidence/rounds/{r1,r2,r3}.json}`。

### 2026-12-13 · QQ 提问补丁第二版立包 + server 面基线锚（主线程）

- **起因**：第一版补丁（`261213-qqbot-ask-user-question-patch`）当晚 19:38 应用到线上后，家长已能在 QQ 上收到提问，但回复的答案没有被采纳。经 human 同意临时开调试日志复现一次（19:52），根因定位为 QQ 插件的并发保护把家长的回复扣在插件缓冲区，直到提问超时才交给网关；取证后日志级别已按备份恢复。
- **立包**：`261213-qqbot-ask-user-answer-bypass-patch`（② 单包 Lite / medium / regression；architect 分流评审，human 确认档位并采用两个默认取舍：登记的等待状态 180 秒后自动失效；每日核验发现只含第一版补丁时按漂移报出）。方案 = 提问放行投递时登记待回答会话，并发保护据此把文字回复立即交给网关；补丁工作台原地演进到第二版。
- **server 面基线锚（launch 面）**：`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-channel/server/acceptance"` @ `a214347b`，结果 `604 passed, 9 deselected, 1 warning, 45 subtests passed`。
- **账面状态（截至立包时）**：`TECH-261030-qqbot-ask-user-block` 维持 `deferred`，正文已追加线上应用与验证记录、答复认领失败的根因两段；线上验证记录见 `delivery/taskpackages/261213-qqbot-ask-user-question-patch/live-evidence.md`。

## 2026-12-13 · W3 项 13 qqbot ask_user 子项·第二版交付：`261213-qqbot-ask-user-answer-bypass-patch`（仓内面）

- **范围**：在第一处补丁之上再给同一 QQ 插件 `dist/index.cjs` 打第二处补丁，让家长的回复不再被插件并发保护扣在缓冲区——模块级映射 `kidPalAskUserPending`（`${scope}:${targetId}` → 过期时刻）、提问放行投递时登记该会话键（过期 = 当前 + 180 秒）、并发保护「忙」分支里对未过期登记的非空文字消息立即 `await next()` 放行（不清空已有缓冲、不改并发保护状态、非文字消息不消费登记）。补丁工作台原地演进到第二版：声明工件新增 `patch_level: 2`；apply 三态识别（第二版在位幂等 SKIP / 第一版在位反向核对整文件哈希后升级 / 原始文件全新应用）；核验把「只含第一版」有意判漂移；回滚逻辑不变、只改说明（两级回滚：缺省退回第一版、`--backup` 指向原始备份一步回到原始文件）。零 wire、零契约、零需求、零架构、零固件 diff（NO_CONTRACT_CHANGE）。
- **实现内容**：`server/deploy/261213-qqbot-ask-user-question-patch/` 四件原地演进（声明 / apply / 核验 / 回滚说明）+ `server/deploy/README.md` 补丁小节改写为两版演进（含「部署当天须在同一次操作里完成升级应用」说明）+ 排障 `qqbot-reply-diagnosis` SKILL.md 第 6 条补「回复仍不被采纳先跑核验确认第二版在位」。`server/deploy/manifest.yaml` 零改动（四条登记 src/dst/owner/verify/restart 不变）。
- **验证证据**：冻结件 `test_261213_qqbot_ask_user_question_patch.acceptance.py` 原地改写为第二版契约（QQB-A1..A10，文件名不变）**10/10 绿**；全量离线 604 passed。scoped r1 一次全绿（`verifier-evidence/rounds/r1.json`，`ok:true`、observedGateExit=0）。integrator final r2 走 `--scope-file` 影响面圈定（19 件 = 17 验收 seam 件 + 2 单测，`test-scope-final.txt` 落包目录；detect_changes changed_files=10、seed_symbols=0、impacted_total=0——部署脚本与 delivery 制品不在图符号面，按「读工作台目录 / README / manifest / verify-deploy 的验收件」直接圈定），十闸全绿（`verifier-evidence/rounds/r2.json`，`ok:true`、observedGateExit=0，3m17s）：unit 闸 **288 passed / 5 deselected**、acceptance 闸 **258 passed / 5 deselected**（17 件验收冻结件）、firmware-build **真编译 build-pass**；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- **docs-sync（integrator）**：`TECH-261030` 正文 append「第二版补丁已入库、待线上应用与验证」段，**status 维持 `deferred`、不填 closedBy**（live 门只认 live 证据；回复能否被认领只能在 QQ 上验证）；`debt-render` 再生（状态未翻，INDEX 未变）。`docs-delta.md` 把第一版包已列的三处架构文档追平面（§5.1 组件表 OpenClaw 侧补丁同族位置 / §5.3.3 部署后机械核验描述 / §8.1 风险表补丁漂移位置）写成为覆盖两版补丁的完整口径，指明并入同一次 `/arch-change` 实现追平，本 Pod 对 `docs/architecture.md` / `docs/requirements.md` 零写权。README 补丁小节已含「部署当天须在同一次操作里完成升级应用」及其原因（integrator 核对，已记入 review-packet）。
- **剩余（非 blocking 本包合并，主线程部署轮）**：部署铺放四个工作台文件 → 人跑 apply `--dry-run` 预检（应报「第一版在位、将升级」+ 三锚点各命中一次）→ 应用前手工 `node --check` → 正式 apply → 选窗口重启 `openclaw-gateway` → 重跑核验与 `verify-deploy.sh` 零退出 → 在 QQ 上确认提问送达、回复几秒内被采纳且助手继续、普通对话回归。证据落包目录并通过后，才把 `TECH-261030` 翻 `closed` 并填 `closedBy`。
- **证据指针**：`delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/{review-packet.md, docs-delta.md, test-scope-final.txt, verdict.json, verification.json, verifier-evidence/rounds/{r1,r2}.json}`。
