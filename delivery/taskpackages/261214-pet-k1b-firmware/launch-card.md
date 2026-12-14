# 启动卡 · 261214-pet-k1b-firmware（PET-K1b 固件与资产包）

跑 `261214-pet-k1b-firmware`（workstream `261213-electronic-pet`，mergeOrder 82，与 `261214-pet-k1a-cloud` 并行，文件面零交集）。

- 基线锚：`delivery/workstreams/261213-electronic-pet/progress.md` 2026-12-14「launch 面准备」节——server 面锚供跨端联调参考；本包的固件 host 面基线在本树冷构建后现测并回填，不引用其它树的数字。
- 本包 base ref：`07c7afb5`（= 拆包制品提交，常驻分支 `dev/pod-petfw`，运行时 worktree `C:/AI/KidPal-pod-petfw`，本批新建树）——包级 diff（终验 scope 圈定 / detect_changes / 合并范围）恒用此 ref，不用 main。
- 上一包留根：本树为新建树，无本树上一包；参考最近两包的 retro：`delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/pod-retro.md` 与 `delivery/taskpackages/261213-qqbot-ask-user-question-patch/pod-retro.md`，intake 逐条评估（构成 blockingDecision → fail-closed 上报）。
- 本包专属提醒（来自 plan.md 与架构方案 §5.10）：① 本包只改 `firmware/**` 与 `tools/asset-pipeline/**`，云端代码不在改动面；② 需求版本是 **v1.79**；③ 设计权威 = `docs/ui/V10/` 的 13 张正式图与 `docs/ui/UIUX-DESIGN-BRIEF.md` §10，首页小伴显示区 114 像素、七枚表情资产须进 512KB art 分区并实测预算；④ 确认窗带商品名时才是购买确认（键帽「买下 / 算了」、屏上不显示倒计时），不带商品名时普通扣分确认的行为逐字不变；⑤ 状态帧不抢前台，成交演出帧在首页在屏时演出、演后回状态表情；⑥ 盖章画面的金币与「积分 +1」只在故事正文帧带加分键时显示；⑦ 删除被拒只在账本帧的拒绝标记与待删编号相符时生效，其余情形行为不变；⑧ 真机十条是联合收口，前置 = 云端包已合并且云端已部署 live，未完成前不得宣告联合收口。
- 固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开，final 相位恒跑）。
- 验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":true,"acceptanceRefs":["S-F7.1","S-F7.2","S-F7.3","S-F7.4"],"hostUncompilablePaths":["firmware/main/display/home_p1.c","firmware/main/display/points_page.c","firmware/main/display/story_page.c"],"reason":"首页宠物表情、购买确认窗、成交演出与盖章画面都是孩子可见的真机结果"}}
- 会话标识：headless planner 会话，worktree `C:/AI/KidPal-pod-petfw`，2026-12-14 由主线程点火（进程号在点火后回填到 pod-events）。
- 命令行（两形态并列，标注适用条件）：
  - ① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
  - ② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）
  - 本包实际形态：主线程在该 worktree 以形态②拉起 headless planner，提示词为「跑 261214-pet-k1b-firmware」。
- 人类触点已过：workstream PROPOSAL FROZEN v0.2（human 2026-12-14「同意」）；human 2026-12-14「拆好了，就开始开发吧」授权点火。门 1 评审结论见 workstream `review.md` 的「门 1」节。
