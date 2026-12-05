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

## 2026-12-05 · W0 lane A 点火准备（261205-story-organize-fence-strip）

- **调度判定**：lane B 的 3a（`261205-session-watch-entry-race`）已于 13:21 占用 pod-m2（board status=running），故 lane A（本包）不与 3a 同树；按 human 2026-12-05 裁定复用空闲树 `C:/AI/KidPal-pod-channel`（常驻分支 `dev/pool-channel`）。该树上一包 `261116-channel-resident-core` board status=merged；复位前无 queued/running 等活跃 Pod 占树/占分支（互斥租用检查过）。
- **树同步**：`dev/pool-channel` 原 HEAD `79e5aea9`（261128 W2 launch-prep 残留，落后 main 36 提交、非 main 祖先）；已复位到 main `add8e8c6`（W0 拆包制品均在 main，复位零丢未点火制品）；复位前残留提交已备份至 `backup/pool-tip-20261205-2203`。复位后 0/0 vs main、工作树净。
- **launch 机械门**：`portfolio-reconcile.mjs --check-launch 261205-story-organize-fence-strip --base-ref main` = GREEN（blocking ∅；decision-coverage.json 在册 warn）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN。
- **board 预填**：`261205-story-organize-fence-strip.json` status=`queued`、worktreePath=`C:/AI/KidPal-pod-channel`。
- **图索引**：复用树沿用 `C-AI-KidPal-pod-channel`（`list_projects` 在册）；复位含 112 文件差，索引由 watcher 自动增量刷新。
- **固件环境**：本包 server-only、`firmware/**` 零触碰——复用树沿用，无需等价化；真机轮按需退主 checkout 构建烧录。
- **lane A 基线锚（server 面，五要素）**：**527 passed / 0 failed / 9 deselected / 43 subtests passed**，exit 0 · 命令 `python -m pytest -q --import-mode=importlib -m "not live" server/acceptance`（仓根起）· 2026-12-05 · 量测时 HEAD `add8e8c6`（= main tip；量测在 pod-m2 树执行，server 面与 pod-channel 复位后同点）· 面域 = server。上游已知红 = 0。consumer 差异判停：`git diff --quiet add8e8c6 HEAD -- server` 零差异引用本行、有差异同命令重跑。
- **载体**：`delivery/taskpackages/261205-story-organize-fence-strip/{taskpackage.json,plan.md,launch-card.md}`；本提交在 `dev/pool-channel` 上，点火时本树 HEAD 即本包 base ref。
