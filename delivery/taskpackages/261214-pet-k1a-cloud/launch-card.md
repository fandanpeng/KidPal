# 启动卡 · 261214-pet-k1a-cloud（PET-K1a 云端包）

跑 `261214-pet-k1a-cloud`（workstream `261213-electronic-pet`，mergeOrder 81，与 `261214-pet-k1b-firmware` 并行，文件面零交集）。

- 基线锚：`delivery/workstreams/261213-electronic-pet/progress.md` 2026-12-14「launch 面准备」节的 server 面锚（命令、量测 SHA 与 failed 计数见该行）。差异判停：server 面自该 SHA 起算，零差异可引用，有差异重跑。
- 本包 base ref：`07c7afb5`（= 拆包制品提交，常驻分支 `dev/pool-channel`，运行时 worktree `C:/AI/KidPal-pod-channel`）——包级 diff（终验 scope 圈定 / detect_changes / 合并范围）恒用此 ref，不用 main。
- 上一包留根：`delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/pod-retro.md`（本树上一个小包），intake 逐条评估（构成 blockingDecision → fail-closed 上报）。
- 本包专属提醒（来自 plan.md 与架构方案 §5.10）：① 本包只改 `server/**`，固件与 `tools/**` 不在改动面；② 需求版本是 **v1.79**（v1.78 被另一批占用，撞号勘误见 spine oq-14）；③ 宠物状态必须进积分状态文件的读取与落盘键名单，否则任何普通积分写入都会把它丢掉；④ 购买扣分与购买分录登记在同一次原子写入里完成；⑤ 讲故事加分走专用入口、以故事 id 幂等、不受十分钟短窗去重限制；⑥ 购买分录在详细账本、家长 QQ、积分页语音会话三条通道都拒绝删除，固定提示「买东西的记录不能删哦」；⑦ 不对 ECS 做任何写入或重启，部署由 human 在部署窗口执行。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包零固件改动，final 相位照常）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"云端包只改 server/**，设备侧无新增可见行为；真机联合轮由固件包 261214-pet-k1b-firmware 承接"}}
- 会话标识：headless planner 会话，worktree `C:/AI/KidPal-pod-channel`，2026-12-14 由主线程点火（进程号在点火后回填到 pod-events）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在该 worktree 以形态②拉起 headless planner，提示词为「跑 261214-pet-k1a-cloud」。
- 人类触点已过：workstream PROPOSAL FROZEN v0.2（human 2026-12-14「同意」）；human 2026-12-14「拆好了，就开始开发吧」授权点火。门 1 评审结论见 workstream `review.md` 的「门 1」节。
