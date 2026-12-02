# pod-retro · 261128-pfd-device-confirm（W2）

> 第一人称热记忆（planner 全程在場的主观体感）。**不复述机器件**：tokens / gates / rounds / verdict / 测试结果以其自身制品为准（`verifier-evidence/rounds/`、`review-packet.md`、`pod-events.jsonl`、`verify-runs.jsonl`）。

## 这次顺在哪

- **叠 W1 之上的决定是 human 拍准的、但代价要记清**：W1 尚停 `awaiting-human:merge-gate`，按「一树一活跃 Pod」禁令本应换空闲树。human 明确「就在当前pod」并在 AskUserQuestion 里确认「叠 W1 之上 + 本会话直接驱动」。防串包靠的是把 base ref 钉在 W1 头 `b4112a68`，包级 diff 不背 W1。这条能走通，是因为两包文件面 `server/**` 与 `firmware/**` 交集为零——换个有交集的批次，叠包会在合并时炸。
- **builder 的诚实上报是这个包最关键的一次止损**：它 host 全绿、device build pass 之后，没有把「键帽画不出」当小问题咽下去，而是停下上报「`lcd_display.cc` 不在 manifest」。如果它顺手改了 lcd，这个包会以「实际 diff 越界」在合并门被拦；如果它不改也不报，缺陷会拖到真机轮才暴露，且符合「不报红就过」的假绿形态。
- **architect 的 1g 扩单评估把「一处」升级成「两处」**：builder 只报了 lcd；architect 顺着 `kidpal_render_node_points_substate()` 的 layer 门往下挖，指出「只改 lcd 不改 getter 仍然画不出」，并顺手抓到 tick② 的 fail-dangerous 残留（弹窗没了但子态还在 → 无关 KEY 可误确认扣分）。这三处接线是一次派单落完的。
- **acceptance-author 的红基线是四态实证，不是嘴过**：独立设计态红 / 真实链接红 / 参考实现绿，证明 17 条断言既真红又非空过。这让后面的 fixer 补丁有确定的落点，而不是在「全绿但不知道测没测到」的雾里改。

## 卡点与别扭处

- **plan「跨包事实」第 6 条漏列第五处同源消费点**，是本批唯一实质设计缺口。它列了 points_page 枚举 / `:1143` 上界 / keybar slots / render_node 分派 / application 语境，却漏了 lcd 的键帽标签写点。根因不是粗心，是「host 可编面 + device TU 写点」的分界没在拆包期用「谁把字面写进 LVGL」这一问过一遍。下次遇到「host 断言绿 + device 消费」的包，要专门扫「唯一把纯逻辑结果落到硬件/UI 的写点」。
- **mutation-check 对 live-manual 没有豁免通道**：PFD-C7 是真机收口轮，host 无自动断言，acceptance-author 按「live-manual 不设 mutation」处理，结果闸只认 `sensitive:true` 记录、把 C7 判红。这是一次「验收作者语义」与「机械闸判据」的形状差。处置是对的（补一条设备级故障可证伪记录），但下个同类包应在 acceptance 冻结时就给 live-manual 条目预置敏感记录，别等 verify 第一轮才发现。
- **final bearing verification 本包主动没跑**（integrator 的判断）：因为 deviceOutcome=true 且 PDD-E7 相位前置（W1 live）未满足，包不进合并路径，跑 final 会产出一个暗示 merge-readiness 的 bearing fact。这个取舍我认同，但代价是：将来相位闭合后要**补跑 final 两闸 + 真机轮**才能真正合并，别以为 scoped 绿就等于可合。

## 帮倒忙的钩子 / 规则

- **enforce-scope 把 acceptance-author 的 taskpackage / CMakeLists 写权挡在外面**：它只能写 `*.acceptance.c` 与 `dispatch-progress-*.md`，于是 taskpackage 四字段得回落 planner 原样并入、CMake 登记归 builder FIRST ACTION。流程没断，但「作者产出 → 机械携带」多了一段人工搬砖，容易在拼接时引入格式差（我用了 json 往返字节相等校验来兜）。
- **冻结件 marker 区块 3 vs 4 的静默不一致**：`points_deduct_confirm.acceptance.c` 头注只写了 3 条 host-uncompilable-path，扩单后实际 4 条。它不红（pre-merge 闸取并集、lcd 已登记），但这是一处长寿命冻结件与 launch-card 的口径分叉。本包按「权威 = launch-card」记进 review-packet，没有为此再走一次 acceptance-author 的 tighten-only 仪式——值不值可以再议。

## 人工纠偏体感

- **human 这次只出场两次，两次都定边界**：① 「启动W2开发，就在当前pod」+ 二问确认落点与执行形态，直接关掉了「新建树」和「拆成两次会话」两条岔路；② 此前的 C-5 授权（W1）让 W2 的上游契约无需再动。两次都不是细节，是方向与例外。
- **子 agent 真正纠正我的是三次实读/实跑**：builder 的 lcd 缺口、architect 的 getter 第二断点 + tick② 残留、acceptance-author 的 live-manual 形状差。三次共同点依旧是「它们读/跑了代码，我凭文本推理」。这条和 W1、261124 同主题——「以实读/实跑为准」还是没沉淀成派单模板的硬句。

## escalation themes（cross-reference pod-events by eventId）

- `cf14e174`（human-decision）：叠 W1 之上 + 本会话驱动的显式授权与「一树一活跃 Pod」豁免，本包唯一定边界的 human 触点。
- `2b906f2a`（settings-presence）：extension-session 起步，`basis=launch-card`。例行。
- `644ccecc`（friction/degraded）：UI-ready 文句判据的 human 豁免记录。
- `921eab80`（friction/scan-miss）：plan 漏列 lcd 键帽写点 → 1g 扩单。本包最值得回看的一条摩擦。
- 无 blocked 往返、无 fixer 复验轮（fixer 一次落完三处接线）、无契约/需求升级。

## 下次改进（自用，不立条目）

1. **拆包期加一问**：对「host 可编纯逻辑 + device TU 消费」的包，专项扫「纯逻辑结果落到硬件/UI 的唯一写点」，避免 lcd 型漏列。
2. **acceptance 冻结时给 live-manual 条目预置 `sensitive:true` 记录**，别等 mutation-check 第一轮才补。
3. **叠包起包的防串包 checklist**：base ref 钉上一包头、包级 diff 用 base ref、文件面交集为零三项必写进 progress；本次三项都做了，可固化成条文。
4. **merger 前相位核对**：deviceOutcome=true 的包，scoped 绿 ≠ 可合；把「final 两闸 + 真机轮」写成相位闭合清单，避免相位前置未做就以为收口完了。