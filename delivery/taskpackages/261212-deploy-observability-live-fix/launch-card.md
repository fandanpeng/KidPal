# 启动卡 · 261212-deploy-observability-live-fix

跑 `261212-deploy-observability-live-fix`（tech-debt-reduction W2 项 9 的 live 收口回归包，单包串行；包一 `261211-deploy-observability-batch` 与包二 `261211-dashscope-tts-backup` 均已合并本地 main 并部署 live）。

- 基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-12 行（server 面）——`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"` @ `bedd296a72f5361d68f1d5ab6414c5aca62344a2`，结果 `563 passed, 9 deselected, 45 subtests passed, 1 warning in 65.83s`。差异判停：本包 server 面从该 SHA 起算；零差异可直接引用，有差异重跑。
- 本包 base ref：`bedd296a72f5361d68f1d5ab6414c5aca62344a2`（= 点火时目标树 `C:/AI/KidPal-pod-m2` 的 `git rev-parse HEAD`，常驻分支 `dev/pod-m2`）——包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。
- 上一包留根：`delivery/taskpackages/261211-deploy-observability-batch/pod-retro.md` 与 `delivery/taskpackages/261211-dashscope-tts-backup/pod-retro.md`，intake 逐条评估（构成 blockingDecision → fail-closed 上报）。重点留根：① overlay 是硬编码模板、不从 provider.config.yaml 渲染（音色两处必须同改）；② `server/acceptance/test_dashscope_tts_backup.acceptance.py` 的 DTB 常量修订**仅 acceptance-author 可写**，builder/fixer 禁写；③ 部署必须 `--first-run`（live 旧脚本假红自锁），部署后自检预期仅剩 `kidpal-ops-alert` cron 缺失一条；④ live 运维段（部署 / 建 cron / 干净 verify / 探针 / 渲染产物核对）归主线程，loop 内不做。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包零固件编译面，lite scoped 相位 defer 短路优先，final 相位照常）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}
- 会话标识：本会话（pod-m2 worktree，VS Code 扩展会话，2026-12-12 启动；planner 在本会话内联执行）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在 pod-m2 扩展会话内联跑 `/build-feature 261212-deploy-observability-live-fix`（沿用 human 2026-12-11「就在这个 pod 做，可以 headless 也可以不 headless，你看怎么方便怎么来」）。
- 非 CLI 形态降级面：该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`；Stop 的 supervisor-gate-check、PostToolUse 的 portfolio-sync、permissions.ask 的 git merge/rebase 三件按缺席处理。本包收尾相位须手工跑 `supervisor-gate-check.mjs`、board 手跑 reconcile，并在 pod-events 记 settings-presence（declaredForm=extension-session）。
- 人类触点已过：`/triage-change` 2026-12-12 裁 ② 单包 Lite（medium / regression），human 确认；音色定选 `longwan_v3.1` 与 DTB 重钉口径见 plan §2.4 / §3.3。本包 launch 不 awaiting-upstream。