# 启动卡 · 261205-story-list-screen-y

跑 `261205-story-list-screen-y`（tech-debt-reduction，lane B 第三包 / W0 固件三包串行收尾；nano/low，无独立 mergeOrder）。

基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 现存量测——
- **firmware（host）面**：上次带锚量测 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红为既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/A2/A4）。**差异判停：须重跑**——firmware 自 `add8e8c6` 起含 W0-3a（`application.cc` + `session_watch_entry_race.acceptance.c`）与 W0-2（`lcd_display.cc` + `reminder_overlay_unify.acceptance.c`）增量，旧锚作废；由 acceptance-author 冻结轮红基线现跑实测回填（`taskpackage.json` `redBaselineResult` / `knownRedFloor`）。
- **server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。

本包 base ref：`9f674faf89d54b91cc4d1e5895f98133d005e049`（= 点火时目标树 `git rev-parse HEAD`，即包首提交父；常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。

上一包留根：`261205-reminder-popup-idle-persist` 的 `delivery/taskpackages/261205-reminder-popup-idle-persist/pod-retro.md`（若在场则 intake 逐条评估；构成 blockingDecision → fail-closed 上报）。

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开——firmware-build 闸读进程环境变量，未设即降级，此声明行随卡走不得省；261015 批 T3 起 defer > required——lite/nano 包 scoped 相位 defer 短路优先于本行，final 相位恒跑真编译。本包触 `firmware/main/display/story_page.c`）。

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"分屏指示绘于 host 可编译的 story_page.c，host 真帧可见该标签；键帽条裁切是设备叠加层现象，非 host 不可编结果面，真机可见性另列 SLSY-X3 人工目检"}}

会话标识：`<点火后由 launch 执行者回填 pid / 终端标识 / 启动时刻>`

命令行（两形态并列，标注适用条件）：
① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）

非 CLI 形态降级面（VS Code 扩展会话 / IDE 内会话）：
该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 supervisor-gate-check 门、PostToolUse 的 portfolio-sync 自动 reconcile、permissions.ask 的 git merge/rebase 三件按缺席处理，per-agent allow/deny 对主线程恒不生效（enforce-scope.mjs:9）。本包若在扩展形态起步，须在 pod-events 记 settings-presence（declaredForm=extension-session），并在收尾相位手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile。

> 真机项（SLSY-X3，人工目检兜底）：故事列表 ≥2 屏（16 条）时屏上「第 x 屏 · 共 y 屏」完整可见、不被键帽条上沿 262 裁切、不与 footer「说『我要讲故事』…」粘连、翻屏随动。planner 到真机门前停等（`awaiting-human:real-device`），不自行烧录。