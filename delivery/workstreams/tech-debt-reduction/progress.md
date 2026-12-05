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
