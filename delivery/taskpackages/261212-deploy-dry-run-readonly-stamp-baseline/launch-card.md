# 启动卡 · 261212-deploy-dry-run-readonly-stamp-baseline

跑 `261212-deploy-dry-run-readonly-stamp-baseline`（tech-debt-reduction 的单包串行修复；无 dependsOn / mergeOrder）。

- 基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-12「附带小包 `261212-deploy-dry-run-readonly-stamp-baseline`（launch 面准备）」行的 server 面锚——`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-channel/server/acceptance"` @ `4138009feb513862696368c8ce996977090f3377`，结果 `580 passed, 9 deselected, 1 warning, 45 subtests passed`。差异判停：server 面自该 SHA 起算，零差异可直接引用，有差异重跑。
- 本包 base ref：`4138009feb513862696368c8ce996977090f3377`（= 启动卡提交的父提交，常驻分支 `dev/pool-channel`）——包级 diff（终验 scope 圈定 / detect_changes / 合并范围）恒用此 ref，不用 main。
- 上一包留根：`delivery/taskpackages/261212-home-env-battery-periodic-refresh/pod-retro.md`（本树上一个小包），intake 逐条评估（构成 blockingDecision → fail-closed 上报）。
- 本包专属提醒（来自 plan §5.3 与 §7）：① `server/acceptance/test_deploy_dry_run_*.acceptance.py` **仅 acceptance-author 可写**，builder 与 fixer 禁写；② `verify-deploy.sh` 的新写注释不得出现网络合成调用相关的标记词与探针脚本名（既有 DOB-A2 与单测钉着这些禁用词）；③ 两个脚本都从克隆工作树直接运行，ECS 部署与上线后核对（plan §5.2）归主线程，loop 内不做；修复上线前不要在 ECS 上跑 `--dry-run`。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包零固件改动，lite scoped 相位 defer 短路优先，final 相位照常）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}
- 会话标识：本会话（pod-channel worktree，VS Code 扩展会话，2026-12-12 启动；planner 在本会话内联执行）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在 pod-channel 扩展会话内联跑 `/build-feature 261212-deploy-dry-run-readonly-stamp-baseline`。
- 非 CLI 形态降级面：该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`；Stop 的 supervisor-gate-check、PostToolUse 的 portfolio-sync、permissions.ask 的 git merge/rebase 三件按缺席处理。本包收尾相位须手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile，并在 pod-events 记 settings-presence（declaredForm=extension-session）。
- 人类触点已过：`/triage-change` 2026-12-12 裁 ② 单包 Lite（medium / regression）；human 触点①确认档位、裁定把方向 C（核验以已部署提交为基准）并入本包，并确认戳文件缺失时直接报错。本包 launch 不 awaiting-upstream。
