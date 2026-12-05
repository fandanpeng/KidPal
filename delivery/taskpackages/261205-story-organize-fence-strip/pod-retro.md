# pod-retro · 261205-story-organize-fence-strip（W0 lane A · front 故事归档 fence 剥离）

> **第一人称热记忆**（planner，2026-12-05 收尾相位）。只记我全程在场的主观体感：卡在哪、为什么绕、哪些规则帮了倒忙、下次怎么改。**不复述也不冠权威**任何机器件内容——tokens / gates / rounds / verdict / test results 一律以 pod-events、verifier-evidence、closeout 制品为权威，本文不载。

## 一、这轮最值钱的一步：architect 预评抓到两条会当场红的接缝

acceptance-author 还没动工，architect 的前置技术预评（Step 1g）就点出两个「朴素接线必红」的承重点：① 整条 reply 是 fence 时，朴素「剥完再切行」会落进既有的 `empty_reply`（丢稿类，会给孩子播安抚句），而验收要的是 `empty_body`（静默释放）——token 语义不同、孩子体验不同；② `strip_fenced_blocks` 若无 fence 时也 `splitlines()+join` 重建，就会把 CRLF 抹成 LF，逐字节负锚当场穿。两条都不是「吹毛求疵」，而是真会让行为与验收同时错的形态。

体感：**"验收冻结在前、实现在后"的价值，七成在预先把承重缝点破**。如果没有这次预评，验收作者可能照样钉出 A3/A6，但 builder 会在两处反复红、fixer 兜圈子；预评把返工从实现期挪到了纸面期。

## 二、我自己犯/差点犯的两个坑

1. **acceptance[] 的 id 形态**：mutation-check 对字符串条目取「整串」做 id（有意保留 raw），我最初用的 `"SDF-A1: 描述"` 字符串条目让证据命中全串、逐条缺敏感证据而红。改成对象条目 `{id, summary}` 后 raw 提取也回到 `SDF-Ax`。这不是验收作者的错，是我起草 TaskPackage 时没对齐两个 gate 对 id 的不同口径（coverage 用短名、mutation 用全串）。**下次起包：acceptance[] 一律对象条目 `{id, summary}`**，一次省一轮。
2. **docs-sync 与 integrator 相位的错位**：docRefs 放了上游 debt 条目，但该条目要等 integrator 闭账时才回引 SDF id；scoped 先于 integrator，于是 docs-sync 在 scoped 红。处置是 docRefs 只留已提 id 的 plan.md、debt 改由 sourceRefs + changeManifest 承载。教训：**docRefs 应是「此刻已能回引验收 id 的文档」**，需要后置更新的源条目归 sourceRefs/manifest，不要塞 docRefs。

## 三、integrator 被中途停止：断点恢复靠进度快照 + 考古

integrator 在 final r4 全绿之后被停止，没留 review-packet/commit。我没有信它的部分回执（它报「round 4」，但我先 `git status` + 数 `rounds/` 才确认 r3 是 transient ninja 失败、r4 才是权威绿）。恢复动作 = 读盘面（rounds/docs-delta/git status）→ 清 `firmware/sdkconfig` 编译噪声 → 更正 debt 注记轮次 → 补 review-packet/closeout/commit。

体感：**「agent 自述」与「盘上事实」之间永远差一层核对**。尤其「绿了」这类结论，要以不可变 fact 为准，不以回执文字为准。

## 四、帮倒忙/别扭的地方（如实记）

- **firmware-build 在 server-only 包里仍会在 final 真编译**，并把 `firmware/sdkconfig` 再生出空节噪声、污染工作树；若不 revert，合并门的 riskTier 会因 sdkconfig 路径轴直接判 critical/ESCALATE。server 包跑固件编译的性价比存疑，且副作用越界（改了本不该动的文件），值得登记。
- **supervisor 合并门的 all-mock 启发式**只看 ESP-IDF/Unity/fopen 类 real-effect marker；Python 的 `Path.write_text` 真落盘往返不被认，server-only 包容易被判 high→ESCALATE。这是启发式覆盖面的缺口，不是本包实现的问题。
- **T6 旗标教训沿用上一包**：dispatch-stamp / journal 全程带 `--task-package-id`，本轮未误投。

## 五、人工纠偏体感

human 在 integrator 被停后只做了一次「怎么继续」的选择（继续 planner 收口），方向清楚、不越位；其余设计细节（seam 1/2、docRefs 收窄、debt 闭账形态）都在 planner 职权内裁定并留痕，未升级。粒度舒适。

## 六、escalation themes（cross-ref pod-events）

- 无 agent-escalation 事件。acceptance-author 的超读申报（5 行，均为 plan 点名的断言目标/先例）落一条 `over-scan` friction（advisory）。
- 待合并门：预计因 all-mock 启发式 ESCALATE 到人类（非缺陷，是启发式覆盖缺口）。

## 七、下次改进（我的 checklist）

1. 起草 TaskPackage 时，`acceptance[]` 一律 `{id, summary}` 对象条目（对齐 coverage 短名 + mutation raw 名）。
2. docRefs 只放「此刻已能回引验收 id 的文档」；后置更新的 source 条目归 sourceRefs + changeManifest。
3. server-only 包建议在 final 前显式 revert `firmware/sdkconfig` 编译噪声，或推动 firmware-build 闸自清，避免污染合并面。
4. agent 被中断时，先读 rounds/制品盘面与 git status，再信回执。
5. 承重接缝前置到预评（Step 1g）成习惯：token 语义、逐字节恒等这类「接线错即红」的点，先在纸面上钉死。