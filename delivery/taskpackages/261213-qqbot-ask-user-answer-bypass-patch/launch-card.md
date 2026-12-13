# 启动卡 · 261213-qqbot-ask-user-answer-bypass-patch

跑 `261213-qqbot-ask-user-answer-bypass-patch`（tech-debt-reduction 的 W3 OpenClaw 运维批里的一条；单包、无 dependsOn / mergeOrder；前序包 = 261213-qqbot-ask-user-question-patch，已合并、线上已应用第一版补丁）。

- 基线锚：`delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-13「QQ 提问补丁第二版立包」节的 server 面锚——`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-channel/server/acceptance"` @ `a214347b`，结果 `604 passed, 9 deselected, 1 warning, 45 subtests passed`。差异判停：server 面自该 SHA 起算，零差异可直接引用，有差异重跑。
- 本包 base ref：`a214347b`（= 启动卡提交的父提交，常驻分支 `dev/pool-channel`）——包级 diff（终验 scope 圈定 / detect_changes / 合并范围）恒用此 ref，不用 main。
- 上一包留根：`delivery/taskpackages/261213-qqbot-ask-user-question-patch/pod-retro.md`，intake 逐条评估（构成 blockingDecision → fail-closed 上报）。
- 本包专属提醒（来自 plan §2 与 §8）：① 三个脚本（apply / rollback / 核验）只对**传入路径**上的文件操作，开发循环内不得对 ECS 做任何写入、不得重启网关、不得往 QQ 会话发消息——线上应用与重启是人在部署窗口执行的动作；② 被补丁的插件文件（线上 `dist/index.cjs`）不入库，仓内只放补丁脚本与声明；③ `server/acceptance/test_261213_*.acceptance.py` **仅 acceptance-author 可写**，builder 与 fixer 禁写；④ 补丁工作台**原地演进**，不并排新建第二套工作台；⑤ 清单四条登记的 src / dst / owner / verify / restart 取值不得变；⑥ `server/deploy/verify-deploy.sh`、`server/deploy/deploy.sh`、`docs/architecture.md`、`docs/requirements.md`、`docs/contracts/**`、告警闸脚本不在本包改动面；⑦ 第一版核验脚本对第二版文件会误判漂移，所以 apply 与核验必须同批升级，不能只改其中一个。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包零固件改动，lite scoped 相位 defer 短路优先，final 相位照常）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"none"}}
- 会话标识：本会话（pod-channel worktree，VS Code 扩展会话，2026-12-13 启动；planner 在本会话内联执行）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在 pod-channel 扩展会话内联跑 `/build-feature 261213-qqbot-ask-user-answer-bypass-patch`。
- 非 CLI 形态降级面：该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`；Stop 的 supervisor-gate-check、PostToolUse 的 portfolio-sync、permissions.ask 的 git merge/rebase 三件按缺席处理。本包收尾相位须手工跑 `supervisor-gate-check.mjs`、合并前手工把任务板推进到 ready-to-merge，并在 pod-events 记 settings-presence（declaredForm=extension-session）。
- 人类触点已过：`/triage-change` 2026-12-13 裁 ② 单包 Lite（medium / regression）；human 触点①确认档位并采用两个默认取舍（登记 180 秒后失效；只含第一版的状态按漂移报出）。本包 launch 不 awaiting-upstream。
