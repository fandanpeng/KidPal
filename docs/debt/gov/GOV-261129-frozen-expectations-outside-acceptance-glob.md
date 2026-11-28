---
id: GOV-261129-frozen-expectations-outside-acceptance-glob
title: 承载冻结期望值的 server/tests/*_units.py 落在 scope-map 的 **/acceptance/** glob 代理之外，「builder 改不动冻结验收」这条不变量在其上无机械牙（静默削弱判别力风险）
domain: gov
status: deferred
severity: SHOULD
owner: /gov-change loop
trigger: 下一个「换代既有冻结期望值」的实现包（本包 261124-preset-points-config 为先例，换代类需求会随每次出厂默认值变更重现）；或任何一次实际发现 builder/fixer 改弱 server/tests/** 断言的事故
opened: 2026-11-29
closed: ""
closedBy: ""
paths: [".claude/scope-map.json", ".claude/references/dev-loop.md", ".claude/agents/acceptance-author.md", ".claude/scripts/mutation-check.mjs"]
source: ["delivery/taskpackages/261124-preset-points-config/plan.md §4.1/§4.2", "delivery/taskpackages/261124-preset-points-config/taskpackage.json notes 13(14) 与 13(15)", "delivery/taskpackages/261124-preset-points-config/dispatch-progress-builder.md"]
---

**问题陈述**：scope-map 的 per-agent deny 用**路径 glob**（`**/acceptance/**` 与 `**/*.acceptance.c`）作为「冻结验收」的**代理**，把 builder/fixer 挡在冻结验收件之外。但本仓也把一批**冻结期望值**放在 `server/tests/*_units.py`（spike / ledger / cli / goal 四件）——它们承载出厂默认分值等硬期望（如 `test_points_spike_units.py` 的 `assertEqual(points.DEFAULT_TARGET["points"], N)`），却落在上面两个 glob 的**可写侧**（`scope-map` 的 deny 不覆盖 `server/tests/**`）。于是「builder 改不动冻结验收」这条不变量在这四件上**只是 convention-only，没有机械牙**。

**代理与语义边界失配是结构性的，不是本包的一次性意外**：凡是要换代出厂默认值/冻结文本的实现包，都要动这四个文件里的硬期望。失效模式 = **静默削弱判别力**——套件仍全绿、数字看不出异常，而某条断言被删、被放宽（`assertEqual→assertIn` / 去掉 `msg=` / 从拒值循环里摘成员 / `assertRaises` 改 `try/except pass`），或用「顺手改成让别道门挡住」的方式制造假绿。本包实读确认：`server/acceptance/server/tests` 的 `**/acceptance/**` glob 代理覆盖不到 `server/tests/*_units.py`。

**证据（本包 261124-preset-points-config 是先例）**：
- 本包须改这四件的期望值（40→100 及其耦合算术簇）。`taskpackage.json` notes 13(14) 逐字：「这 4 件里承载冻结期望值但 builder/fixer 机械可写……『冻结验收 builder 改不动』这条不变量在这 4 件上没有机器牙」。
- 本包采用的**零新门**临时处置（见 `dev-loop` 收口实践）= ① per-file 授权行集对账（verifier scoped 轮读 `git diff -U0` 逐行映射授权行集）；② 「禁删禁松断言」规则（任何删除/放宽 assert 的 hunk 按定义出范围）；③ `dispatch-progress-builder.md` 留痕；④ integrator review-packet 单列一节（改行数 / 授权行号 / 「无断言删除或放宽」声明 / 假绿行 mutation 指针）。本包实测四件 assert 调用计数全 Δ=0、`assertRaises` 合计 31→31 零减少、11 处删除行全部有配对替换、循环成员数守恒——但这靠人核与 mutation 证据接，不是机械边界。
- `mutation-check` 对 `cli_units:326` 这类假绿有机械牙（删余额门即转红），但只覆盖它点名的行；**残余暴露面 = 四件的其余行**，mutation 覆盖不到。

**候选修法（交治理批裁，不预设结论；Step 1g 倾向附后）**：
1. 给承载冻结期望的 `server/tests/*_units.py` 加**命名 / marker 约定**并把 `scope-map` deny 扩到它们（例如 `*_units.py` 内的 `# frozen-expectation` 块或专用文件名后缀）——但 marker 约定本身仍无强制，等于把 convention 换个位置再写一遍，且扩 deny 面会挡住 builder 合法的单元测试新增。
2. 把这类冻结期望值**迁进 `server/**/acceptance/**`**，让机械边界与语义边界真正重合（消除代理失配本身，而非给失配加牙）——长期方向，动面较大。
3. **维持现状 + 把本包用过的**「`git diff -U0` 授权行集对账 + 禁删禁松断言」复核规则**成文**进 `.claude/references/dev-loop*.md`（收口实践条目），并把 integrator review-packet 的「四件对账表」变成 dev-loop 的固定产物位。

**Step 1g 倾向**：（3）立刻做（成本最低、零机械面，且本包已产出可直接复用的规则文本与实测对账表）；（2）作为长期方向（消除代理失配）；（1）不推荐（扩 deny 面会挡住 builder 合法的单元测试新增，而 marker 约定本身仍无强制）。

**风险**：riskTier 行内（改 `scope-map` / `dev-loop` 文面 / 可能的脚本搭车）。正当性不是「加牙感觉更安全」，而是「代理失配会在每个换代包重现，且失效模式是静默削弱判别力（套件仍绿）」——正是 DEV-GOVERNANCE「Rules must have teeth / 防 fake-green」点名的族。