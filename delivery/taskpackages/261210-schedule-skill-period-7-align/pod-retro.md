# pod-retro · 261210-schedule-skill-period-7-align（第一人称热记忆）

> 本件只记 planner 全程在场的主观体感与过程判断，不复述 tokens / gates / rounds / verdict / test results——那些以 machine artifacts、pod-events、verifier-evidence 为权威。标签：第一人称热记忆。

## 卡点

- 起包时 `current/` 指针还指着上一包（261206），差一点就带着旧包上下文开工。按 checklist 先改投影再动，关键但机械——这条纪律真救场。
- 本包实质劳动量极小（两份 skill 各一行），几乎全部「卡点」都在簿记面：投影刷新、brief 双份、pod-events 起点、scope-map 预核。工具链对这些已很顺，但每次起包仍要手动确认一圈，体感上是「小包也不便宜」。

## verifier ↔ fixer 绕轮

- 没有进入 fixer，也没有绕轮。冻结件落地后一次 scoped 全绿、final 全绿。对纯文案包这是预期形态；真正的工作量前置在 acceptance-author 的断言设计上，不在修复上。

## 别扭的 acceptance / plan 内容

- plan §4 的 SPA-A5 字面自相矛盾：既写「第7节 出现在正文」又写「现树绿」。acceptance-author 没有硬凑，而是把 A5 收缩为纯结构在场（frontmatter + 步骤节 + 表列是行在节内），第7节正文覆盖交给 A1+A3，并在冻结件头注与回执里把矛盾摆明。这个处理干净，我在 taskpackage 里同步订正措辞并留痕——**冻结件比 plan 更可信时，应该信冻结件并经 planner 留痕修文档**，而不是反过来。
- plan §11 的 `parents[1]` 仓根推导是笔误（实际应 `parents[2]`）。acceptance-author 直接照同目录既有件写法纠正。这提醒我：plan 里的「既有写法」声称不必逐字照抄，机械事实优先。

## 帮倒忙的钩子 / 规则

- acceptance-author 回填 `taskpackage.json` 的 `redBaselineResult` 被 enforce-scope 拦下——完全符合预期（scope-map 没有这个写权），但每次 acceptance 阶段都产生一次「拟写文本 → planner 代存」的跨棒。这是设计内的窄 allow 收紧带来的代价，可接受，只是体感上多一步。
- 上一包 pod-retro 提到的「builder `git diff --stat` 会看见钩子再生脏件」本包又复现（`current/*`、`inputs` 等证据面出现在 diff 里）。builder 这次识别得对，但每个新子 agent 都要重新学一遍这个形状，值得在简报里常驻一句。

## 人工纠偏

- 无。human 只在 2026-12-10 给出「不修 P1，只做 P2」这一句范围裁决，其余全自动。

## escalation themes

- 无 `agent-escalation` 事件；无 Red Flag。

## 下次改进

1. 起包时先做 current/ 指针核对已是条文，继续保持；同时留意 `current/` 下残留的旧 `verdict.json` 是否会在新包 verify 前误导任何人（本包 verify 首轮会覆盖它，但中间窗口存在）。
2. 对小包，可以在派 acceptance-author 前就把「plan 字面与事实可能冲突」的提示写进 brief 附加句，鼓励其先核事实再冻结，而不是等回执里报矛盾。
3. final 相位 firmware-build 会写 `firmware/sdkconfig` 装饰空节——本包已按既有做法排除出提交，但这条副作用每个 server-only 包都会遇到，值得在某次治理批里让构建闸自己还原。