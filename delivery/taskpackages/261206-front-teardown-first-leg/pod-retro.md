# pod-retro · 261206-front-teardown-first-leg（第一人称热记忆）

> 本件只记 planner 全程在场的主观体感与过程判断，不复述 tokens / gates / rounds / verdict / test results——那些以 machine artifacts、pod-events、verifier-evidence 为权威。

## 卡点

- 起包阶段最费脑的不是实现，而是 debt 闭账路径与 docs-sync 闸的时序咬合：triage plan 按 ARQ-261025 要求 `sourceRefs` / `docRefs` 直接写归档终态路径，但 scoped `docs-sync` 闸要求 `docRefs` 文件当场在场——归档件要等 integrator 跑 `debt-render` 才生成。round 1 因此红在 docs-sync，不是实现问题。后续改成「`docRefs` 用顶层在场路径、integrator 闭账后同批回填终态」，round 2 才绿。
- 这个时序在 plan §7 notes 里其实已经预判（「如 planner 起包改用顶层形态，须同批回填终态」），但我在落 taskpackage 时照抄了终态路径、没有照该注记走。对 planner 来说，plan 的 notes 不是装饰，落盘时要逐句对照。

## verifier ↔ fixer 绕轮

- 本包没有真正进入 fixer：round 1 红是任务包元数据与闸的时序冲突，修正归 planner（任务包写权），不是实现缺陷。我直接改 `docRefs` 后 round 2 绿，避免了无意义的 fixer 派发。

## 别扭的 acceptance / plan 内容

- FTL-A1 被设计成 must-stay-green（261021 行为已在世），这在一开始有点反直觉——新冻结件里放一条现树就绿的断言。但回头看这是对的：它把「引擎腿先死方向的行为本体」钉住了，A2/A3 只负责日志观测；如果 A1 也设计成红，反而分不清是行为回退还是日志缺失。
- `closed_with` 不可断言、设备腿真关闭只能归 live 面（GAP-1），这一点 acceptance-author 处理得干净：用 `receive_cancelled` 做机判 proxy，并在头注如实申报边界。没有为了「看起来更完整」去伪造关腿断言。

## 帮倒忙的钩子 / 规则

- ARQ-261025 的「起包即写终态路径」与 `docs-sync` 闸的「docRefs 必须在场」是一对结构性张力：前者防 final 轮红，后者防 scoped 轮红。本包靠「sourceRefs 终态 + docRefs 在场、闭账同批回填」绕开，但这条规则本身值得在下次治理批里写清楚，省得每个 debt 闭账包都踩一次。
- 另外，builder 的 `git diff --stat` 会带上 hook 再生的 `delivery/workstreams/INDEX.md` 机械脏件。虽然 plan notes 已说明，但子 agent 第一次看到容易误判「超 manifest」；交接时值得再点一句。

## 人工纠偏

- 无。human 只在范围选择（A/B/C/D）与档位确认（触点①）出场，实现与收口全自动。

## escalation themes

- 无 `agent-escalation` 事件；无 Red Flag。

## 下次改进

1. 落 taskpackage 时把 plan notes 当检查清单逐句对照，尤其是 debt 闭账路径这类「两个制品、两个相位」的时序。
2. 在 tech-debt-reduction 总流的 W1 销账行里已经写明「显式 close = 选项 B 已排除」；下个动 front 收尾的包应直接引用该行，不要再按 debt 旧字面重开。