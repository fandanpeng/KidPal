# 启动卡 · 261211-dashscope-tts-backup

跑 `261211-dashscope-tts-backup`（tech-debt-reduction W2 项 9 包二，mergeOrder N/A，单包串行；包一 `261211-deploy-observability-batch` 已合并本地 main）。

- 基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-11 行（server 面）——`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"` @ `5a3bbb7b2c093a37856966726db294214d7e4d69`，结果 `555 passed, 9 deselected, 45 subtests passed, 1 warning in 65.94s`。差异判停：本包 server 面从该 SHA 起算；零差异可直接引用，有差异重跑。
- 本包 base ref：`5a3bbb7b2c093a37856966726db294214d7e4d69`（= 点火时目标树 `C:/AI/KidPal-pod-m2` 的 `git rev-parse HEAD`，常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。
- 上一包留根：`delivery/taskpackages/261211-deploy-observability-batch/pod-retro.md`，intake 逐条评估（构成 blockingDecision → fail-closed 上报）。重点留根：① live 容器已内置 `alibl_stream`，不新增 provider 文件/挂载；② 容器内 `md5sum` 依赖风险；③ 新增每小时 cron 作业会带动 verify-deploy 的 `expect_schedule` 泛化（包一已做）。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包零固件编译面，lite scoped 相位 defer 短路优先，final 相位照常）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}
- 会话标识：本会话（pod-m2 worktree，VS Code 扩展会话，2026-12-11 启动；planner 在本会话内联执行）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在 pod-m2 扩展会话内联跑 `/build-feature 261211-dashscope-tts-backup`（human 2026-12-11「就在这个 pod 做，可以 headless 也可以不 headless，你看怎么方便怎么来」）。
- 非 CLI 形态降级面：该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`；Stop 的 supervisor-gate-check、PostToolUse 的 portfolio-sync、permissions.ask 的 git merge/rebase 三件按缺席处理。本包收尾相位须手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile，并在 pod-events 记 settings-presence（declaredForm=extension-session）。
- 需求面前置：`requirements.md` v1.74 frozen 已回填 spine `anchors.req`（NFR-SEC-2 第⑥条出网路径）；本包 launch 不 awaiting-upstream。