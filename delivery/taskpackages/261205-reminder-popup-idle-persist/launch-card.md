# 启动卡 · 261205-reminder-popup-idle-persist

跑 `261205-reminder-popup-idle-persist`（tech-debt-reduction，lane B 第二包；W0 固件三包串行序 3 → **2** → 4，无独立 mergeOrder）。

基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 现存量测——
- **firmware（host）面**：上次 producer 锚 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红为既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/A2/A4）。**差异判停：须重跑**——firmware 自 `add8e8c6` 起含 W0-3a（`application.cc` + `session_watch_entry_race.acceptance.c`）增量，旧锚作废；由 acceptance-author 冻结轮红基线现跑实测回填（`taskpackage.json` `redBaselineResult` / `knownRedFloor`）。
- **server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。

本包 base ref：`b5863f5563d8bac0583da23a184923a7161645f5`（= 点火时目标树 `git rev-parse HEAD`，即包首提交父；常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。

上一包留根：`261205-session-watch-entry-race` **未留 `pod-retro.md`**（无留根件）；intake 无 pod-retro 可逐条评估，改读该包 `delivery/taskpackages/261205-session-watch-entry-race/` 现有制品（review-packet / device-round-evidence / dispatch-progress-*）与 progress.md W0-3a 段作前情。

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开——firmware-build 闸读进程环境变量，未设即降级，此声明行随卡走不得省；defer > required——本包 Full/high，scoped 与 final 两相位均需固件真编译）。

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":true,"acceptanceRefs":["RM-A10-DEV"],"hostUncompilablePaths":["firmware/main/display/lcd_display.cc"],"reason":"提醒弹窗驻留属真机人眼可见结果，host 无法编 lcd_display.cc 设备专有单元"}}

会话标识：`<点火后由 launch 执行者回填 pid / 终端标识 / 启动时刻>`

命令行（两形态并列，标注适用条件）：
① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）

非 CLI 形态降级面（VS Code 扩展会话 / IDE 内会话）：
该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 supervisor-gate-check 门、PostToolUse 的 portfolio-sync 自动 reconcile、permissions.ask 的 git merge/rebase 三件按缺席处理，per-agent allow/deny 对主线程恒不生效（enforce-scope.mjs:9）。本包若在扩展形态起步，须在 pod-events 记 settings-presence（declaredForm=extension-session），并在收尾相位手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile。

> 真机项：RM-A10-DEV 五项（播完回 idle 弹窗仍在 / 键帽仍「知道了·关闭」/ 弹窗内容是 HH:MM 事项非 TTS 转录 / 按 BOOT 关窗键帽回页槽 / 回归普通问答与非提醒层级律）。planner 到真机门前停等（`awaiting-human:real-device`），不自行烧录。