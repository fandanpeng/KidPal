# 启动卡 · 261205-session-watch-entry-race

跑 `261205-session-watch-entry-race`（workstream `261115-session-channel-resident` 的 tech-debt-reduction **W0-3a / lane B 首包**，rigor=full，riskTier=**high**，sourceType=regression，gateProfile=`state-machine / scheduler / test-quality / evidence-integrity / device-round`）；W0 固件三包同树串行 3a→2→3b，本包 = **3a 首点火**。

- **reviewed plan**：`delivery/taskpackages/261205-session-watch-entry-race/plan.md` + `taskpackage.json`（均在 base ref 内）。根因 = **事件序竞态**（非入口漏复位）：`HandleStateChangedEvent` 只在 `Run` 的 `xEventGroupWaitBits` 快照含 `MAIN_EVENT_STATE_CHANGED` 时才跑（`application.cc:418-420`），状态迁移本身同步置位、该位**下一轮才被取走** → 存在窗口 `GetDeviceState()==Listening` 但复位还没跑；CLOCK_TICK 同轮更靠后的两个 producer（60s 无语音 `:585-592`、D3 空素材 `:605-613`）用陈旧 `quiet_s`（隔夜累计 `quiet=34905`）在复位落地前秒退。
- **修法（主选，零缝改动）**：CLOCK_TICK 块顶取一次 `state_change_pending = (xEventGroupGetBits(event_group_) & MAIN_EVENT_STATE_CHANGED)`，两个 producer 的 if 各加 `!state_change_pending` 门控（关闭整类风险，未来 producer 自动继承）。语义精确：状态迁移已发生但 handler 尚未跑期间，不得基于会话级累加器做收尾裁决。**`session_voice_watch.c/.h` 零 diff**（负锚 c，change-manifest 闸承载）；复位分派 `:1611-1627` 与 `s_watch_prev_state` 语义不动；`kSessionIdleTimeoutS`/`kStoryEmptySessionTimeoutS` 常量与单源注入点（`:308-309`）不动；不触 `docs/contracts/**` 与 `requirements.md`。**明确否决**：给缝加 `armed()`/`*_due()` 谓词（触 `[S8]` 冻结文本修订 + 验收件镜像同步）；「首 tick 不 fire」防卫（reset 派生信号在本故障里不存在）。**必须同包覆盖 D3**（同型 race，机制性风险、未观测，同包一行门控 + 如实申报）。条件扩单通道 = 若 builder 判定必须动缝，按 architect 扩展回评，不得原地自扩。
- **上游三面 anchors（全平，逃生门 = `NO_CONTRACT_CHANGE`）**：req = `docs/requirements.md` §2.1（:42 结束三通道①60s 超时——本包恢复**既有规定行为**，非新需求）；arch = 无架构变更（纯实现面恢复既有行为）；contract = `NO_CONTRACT_CHANGE`（`[S8]` 是验收件冻结文本、**非** `docs/contracts/**`，主选修法连 `[S8]` 都无需修订）；spine = 无（本包触面 = 1，纯实现面，不经跨面 intake）。
- **基线锚**（producer 五要素 = 命令 + 日期 + 量测 HEAD SHA + 面域；落 `delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-05 段）：**host 面（firmware）** = `WSL bash firmware/main/test/host_app/espidf_wsl.sh build && host_infra_test.elf` 在 HEAD `add8e8c6` 实跑回填（firmware 自 `b4112a68` 起含 W2 增量，**禁止引用旧 324/3 锚**，须本轮实跑）；既有存量红逐条登记 `taskpackage.json` 的 `knownRedFloor`（acceptance-author 冻结轮实测回填）。**consumer 差异判停**：consumer 先跑 `git diff --quiet <anchor-sha> HEAD -- firmware`——零差异引锚、有差异重跑该面。**server 面** = 本包 `changeManifest` 全在 `firmware/**` 与 `docs/debt/**`，`server/**` 交集 = ∅，不引用、不跑。
- **本包 base ref**：`add8e8c662b98382c33df21cc334bf0446db5f00`（= 点火时目标树 `git rev-parse HEAD`、包首提交父；常驻分支 `dev/pod-m2`，运行时 worktree `C:/AI/KidPal-pod-m2`）。包级 diff（终验 scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**。本卡自身 commit 是该 ref 的直接子提交、属 launch 面制品（非实现面）：integrator scope 圈定时按 `delivery/taskpackages/261205-session-watch-entry-race/**` 与 `delivery/workstreams/tech-debt-reduction/progress.md` 归入包制品，不计入实现负向 scope 命中。同型先例 = `261117-session-end-intent-longretry/launch-card.md`。
- **上一包留根**：`delivery/taskpackages/261128-pfd-device-confirm/pod-retro.md`（同树最近一个 dev Pod，W2 收口）。intake 逐条评估，构成 blockingDecision → fail-closed 上报。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-m2`（在册；ARQ-260905 launch 面必办项已满足）。改动面 `firmware/main/**` 在图内；`docs/`、`delivery/` 在 `not_indexed`——查它们降级 Grep，不得凭图查询做负向断言。
- **固件严格模式默认开**：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；firmware-build 闸读进程环境变量，未设即降级，此声明行随卡走不得省；rigor=full 无 defer，final 相位恒跑）。
- **验证形态申报**（机器消费行，闸按顶格前缀解析）：

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":true,"acceptanceRefs":["SCR-A16","SCR-A16-DEV"],"hostUncompilablePaths":["firmware/main/application.cc"],"reason":"会话入口秒退是用户可见后果（隔夜后按K起会话即说不了话、hard reset 才恢复），修点在 application.cc 主循环事件序竞态、host 仅能结构性断言源锚（SCR-A16 a/b），时序竞态须真机按 KPLOG 不变量判分（SCR-A16-DEV 六项）。"}}

- **验收骨架（SCR-A16，acceptance-author 冻结）**：正锚 a = CLOCK_TICK 消费区内 `xEventGroupGetBits(` >= 1 且 `MAIN_EVENT_STATE_CHANGED` >= 1；正锚 b = 两个 producer 的 if 条件各含门控符号 >= 1（以 `session_idle_timeout` / `story_empty_session_timeout` 两个审计 token 为区锚）；负锚 c = `session_voice_watch.c/.h` 零 diff（change-manifest 闸承载）。**must-stay-green**：SCR-A15 六件、SCR-A8、SCR-A9/A10/A11/A13（含「reset 后首 tick quiet_s=1 / tick_s=1」）、SCR-A4，新增门控不触碰任何计数。
- **真机项（SCR-A16-DEV，race 不可靠复现、靠不变量判分）**：① 静置 60s → `session_idle_timeout src=idle` → `listening -> idle`（负锚 + `TECH-261014-session-end-channels-unwired` 方向①结项凭据）；② 静置 >10min 后 K 起会话 ×≥10 不秒退；③ 每次进入 `listening_diag src=enter` 先于任何 `session_idle_timeout` 且 `quiet=0 asr=0`；④ 唤醒词入口同验；⑤ 记录会话 D3 静置 >10min 后开录不误收、讲一句后正常归档；⑥ 常规多轮/引导往返回归。
- **闭账联动**：本包 device-round 第①项真机通过 = `docs/debt/tech/TECH-261014-session-end-channels-unwired.md` 方向①结项凭据；`TECH-261203` 亦由本包修复 + 真机六项收口。integrator 回写两条 debt 条目（append 收口注记；**status 语义待真机 PASS 后由主线程闭账**，integrator 不自行翻 accepted）。
- **退出判据**：SCR-X1 SCR-A16 转绿 + 既有锚零新增红；SCR-X2 firmware 真编译通过（`VERIFY_FW_BUILD_REQUIRED=1`）；SCR-X3 真机六项全过（60s 收尾项同作方向①闭账证据）。
- **合并与发布边界**：riskTier=high → supervisor 合并门升级 human（预期停 `status=awaiting-human:merge-gate`）。**真机门前停等**（`awaiting-human:real-device`，不自行烧录）。远程发布归主线程 `release-pr.mjs --publish` 推 `release/*`、PR 合并归 human。本包 Pod 不自推 main、不改契约。
- **会话标识**：VS Code 扩展内交互会话（planner 主线程，2026-12-05 点火，worktree `C:/AI/KidPal-pod-m2`，分支 `dev/pod-m2`）——叫停时核「进程确实已死」。

## 命令行

① 人在场交互式（CLI 形态）：

```
claude --settings .claude/dev-loop.settings.json --agent planner
```

② 无人值守 headless：

```
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner "/build-feature 261205-session-watch-entry-race —— 开场即读 delivery/taskpackages/261205-session-watch-entry-race/{taskpackage.json,plan.md,launch-card.md}；本包 rigor=full、riskTier=high，真机门前停等（awaiting-human:real-device），合并门到 human 即停（awaiting-human:merge-gate），见本启动卡"
```

**非 CLI 形态（VS Code 扩展会话 / IDE 内会话）降级面**：本次实际形态即此。该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 `supervisor-gate-check` 门、PostToolUse 的 portfolio-sync 自动 reconcile、`permissions.ask` 的 git merge/rebase 三件**按缺席处理**，per-agent allow/deny 对主线程恒不生效（`enforce-scope.mjs:9`）。故本包须在 pod-events 记 `settings-presence`（`declaredForm=extension-session`），并在收尾相位**手工**跑 `supervisor-gate-check.mjs`、board **手跑** `portfolio-reconcile.mjs`。同型先例 = `261128-pfd-device-confirm/launch-card.md`。