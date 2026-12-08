# 启动卡 · 261206-front-teardown-first-leg

跑 `261206-front-teardown-first-leg`（261115-session-channel-resident，W1 会话生命周期收口 / front 代理收尾反向残余；lite/medium，单包直启、无 mergeOrder）。

基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 现存量测——
- **server 面**：HEAD `2965c94c` / **534 passed / 0 failed / 9 deselected / 45 subtests passed**（命令 `python -m pytest -q --import-mode=importlib -m "not live" C:/AI/KidPal-pod-m2/server/acceptance`，2026-12-08）。差异判停：`git diff --quiet 2965c94c HEAD -- server` 零差异引用本行、有差异同命令重跑。
- **firmware 面**：本包 `changeManifest` ∩ `firmware/**` = ∅，不引用不跑。

本包 base ref：`2965c94cf1af56d09af64e05b02a80e767221510`（= 点火时目标树 `git rev-parse HEAD`，即包首提交父；常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。

上一包留根：`261205-story-list-screen-y` 的 `delivery/taskpackages/261205-story-list-screen-y/pod-retro.md`（若在场则 intake 逐条评估；构成 blockingDecision → fail-closed 上报）。

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开——firmware-build 闸读进程环境变量，未设即降级，此声明行随卡走不得省；261015 批 T3 起 defer > required——lite 包 scoped 相位 defer 短路优先于本行，final 相位恒跑。本包 server-only，firmware-build 相位天然 N/A）。

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}

会话标识：`<点火后由 launch 执行者回填 pid / 终端标识 / 启动时刻>`

命令行（两形态并列，标注适用条件）：
① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）

非 CLI 形态降级面（VS Code 扩展会话 / IDE 内会话）：
该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 supervisor-gate-check 门、PostToolUse 的 portfolio-sync 自动 reconcile、permissions.ask 的 git merge/rebase 三件按缺席处理，per-agent allow/deny 对主线程恒不生效（enforce-scope.mjs:9）。本包若在扩展形态起步，须在 pod-events 记 settings-presence（declaredForm=extension-session），并在收尾相位手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile。

> 本包 server-only（`server/gateway/front/front_app.py` 单发射点日志 + 新冻结件），零 firmware 面、零 wire/契约 diff。真机项无（FTL-X5 部署后 live journal 顺带观察，非 blocking）。