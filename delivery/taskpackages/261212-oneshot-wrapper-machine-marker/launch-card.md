# 启动卡 · 261212-oneshot-wrapper-machine-marker

跑 `261212-oneshot-wrapper-machine-marker`（device-memory-overhaul，W3 OpenClaw 降本与收权 / TECH-261026 方案 A：一次性回合包装的机器指令显式标记；lite/medium，单包直启、无 mergeOrder）。

基线锚：2026-12-12 点火前实跑——
- **server 面**：HEAD `d37601a5` / **574 passed / 0 failed / 9 deselected / 45 subtests passed**，exit 0（命令 `python -m pytest -q --import-mode=importlib -m "not live" server/acceptance`，仓根起）。差异判停：`git diff --quiet d37601a5 HEAD -- server` 零差异引用本行、有差异同命令重跑。
- **firmware 面**：本包 `changeManifest` ∩ `firmware/**` = ∅，不引用不跑。

本包 base ref：`9dc8c89640b021b9637bda6401b28d9ab895711b`（= 立包提交；常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。

上一包留根：`261212-ops-alert-coverage` 的 `delivery/taskpackages/261212-ops-alert-coverage/pod-retro.md`（若在场则 intake 逐条评估；构成 blockingDecision → fail-closed 上报）。

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开——firmware-build 闸读进程环境变量，未设即降级，此声明行随卡走不得省；261015 批 T3 起 defer > required——lite 包 scoped 相位 defer 短路优先于本行，final 相位恒跑。本包 server-only，firmware-build 相位天然 N/A）。

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}

会话标识：`<点火后由 launch 执行者回填 pid / 终端标识 / 启动时刻>`

命令行（两形态并列，标注适用条件）：
① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`——print 模式默认只等后台子任务 600s 即 terminate，会掐断长时 Pod）

非 CLI 形态降级面（VS Code 扩展会话 / IDE 内会话）：
该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 supervisor-gate-check 门、PostToolUse 的 portfolio-sync 自动 reconcile、permissions.ask 的 git merge/rebase 三件按缺席处理，per-agent allow/deny 对主线程恒不生效（enforce-scope.mjs:9）。本包若在扩展形态起步，须在 pod-events 记 settings-presence（declaredForm=extension-session），并在收尾相位手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile。

> 本包要点：`server/gateway/front/front_app.py` 两处一次性回合 user 消息的指令句前加标记常量（只加不挪）+ 回复侧标记防护；**冻结验收件 `server/acceptance/test_261022_memory_isolation.acceptance.py` 的包装常量与三处逐字相等断言必须由 acceptance-author 重锚，builder 不得静默改**；新冻结件 OMM-A1..A7。零 firmware 面、零 wire / 契约 diff。`docs/architecture.md` 与 `docs/requirements.md` 本包零写权（四处过时描述只在 docs-delta 列全，归后续独立批次同步）。真机项无（部署与约 7 天的线上抽检归主线程部署轮，非 blocking）。
