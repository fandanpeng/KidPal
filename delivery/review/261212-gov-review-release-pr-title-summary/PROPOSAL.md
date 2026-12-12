# PROPOSAL · 261212-gov-review-release-pr-title-summary

> **状态：FROZEN v1.0（2026-12-12 主线程冻结 —— architect-reviewer 设计评审三轮：第一轮 RED〔未消费 ARQ-261206，已修订〕、第二轮 RED〔两处事实表述错误，已修订〕、第三轮 GREEN；判档 = 常规流程、无附加加强。冻结的是意图、边界、关键方案与验收标准，不冻结实现字节；实质方向变化回 reviewer，新的 human 取舍回 human。）**
> **gov-flow**: direct-implementation
> **范围：只改 `release-pr.mjs`（远端发布脚本）在 dev 变更线上生成默认 PR 标题的那一段逻辑及其内置自检，并同步 `merge-to-main` 技能文档里描述默认标题的一句。不改 `--title` 覆盖、gov 变更线标题、直接提交分支标题、PR 正文、分支命名、push 参数白名单与 gh 子命令白名单。**
> **设计依据：human 2026-12-12 原话「PR title 写那没有意义，把本次改动 summary 精简作为 title」（本批 `events.jsonl` seq=1）。触发实例 = PR #80 的默认标题「release(261212-8): 1 个 Pod 合并」。本批同时消费债务账本条目 `ARQ-261206-release-pr-title-pod-count`（见 §2.4）并在收尾时关闭它（见 §3.7）。本文的来源覆盖率数字均为起草期在 `C:/AI/KidPal-gov` 实读实跑得出，并在设计评审第一轮后按评审意见重测，取数方法写在 §2.3。**

名词说明：`release-pr.mjs` 是把本地主干推成 `release/<YYMMDD>` 分支并开 PR 的发布脚本；「变更线」是脚本对本次发布区间里改动的分类（dev 线 = 有任务包合并，gov 线 = 有治理批，其余 = 直接提交）；「Pod」是一次开发循环的工作分支及其任务包，合并时本仓的合并脚本 merge-driver 会在本地主干上留下形如 `Merge <changeId> (merge-driver)` 的合并提交；「frontmatter」是 Markdown 文件开头用两行 `---` 包住的元数据块；「内置自检」是脚本自带的离线测试，用 `--self-check` 运行。

## 1. 目标与非目标

### 目标

1. `--publish` 不带 `--title`、且发布区间里有任务包合并时，默认 PR 标题改为本批改动的精简摘要，读标题就知道改了什么。
2. 正常情况下不再把「N 个 Pod 合并」当标题。
3. 取不到摘要时如实说明取不到，并点名是哪几个包，不编造摘要。
4. 技能文档里描述默认标题规则的那句话与脚本保持一致。
5. 结项债务账本里针对同一问题的条目 `ARQ-261206-release-pr-title-pod-count`。它的处理时机写的就是「下次动 `release-pr.mjs` 标题推导逻辑时顺手」，本批正好命中；结项动作由主线程执行（见 §3.7）。

以 PR #80 为例：按本设计，默认标题会变成 `feat(firmware): 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠`，与 human 手工改的标题（「feat(firmware): 首页温湿度/电量改为每分钟刷新 + SHTC3 数据校验与读后睡眠」）信息量相当。

### 非目标

- 不改 `--title` 覆盖：带了 `--title` 就原样使用，本批不动这条路径。
- 不改 gov 变更线（仅有治理批的发布）的标题与正文，它现在点名治理批，行为保持。
- 不改直接提交分支（既无任务包合并也无治理批）的标题与正文，它从 2026-12-04 起已经直接使用提交 subject。
- 不改 PR 正文（`buildPrBody`）。正文仍按变更线列出任务包编号或提交 subject。
- 不改分支命名、push 参数白名单、gh 子命令白名单、幂等闸和 `--sync`，发布防线整体不变。
- 不给任务包新增或强制一个「标题」字段（涉及开发循环的模板与多个 agent 定义，另批处理，见 §6 第 4 条）。

## 2. 现状与实证

### 2.1 脚本现状

- `derivePrTitle`（`release-pr.mjs:151-159`）按变更线出标题：dev 线 → `release(<日期><序号>): N 个 Pod 合并`；gov 线 → `release(<日期><序号>): gov 治理批 <编号列表>`；直接提交一条 → 原样用 commit subject，多条 → 首条加计数；都没有 → 「变更线未识别」。
- `publishFlow` 第 8 步（`:306-314`）先取任务包编号、治理批编号和直接提交 subject，再由 `title || derivePrTitle(...)` 得到标题。push 发生在第 7 步，标题在第 8 步才计算。
- 内置自检共 30 条，其中 `dev-lane-title`（`:726-732`）断言 dev 线标题等于「release(261025): 2 个 Pod 合并」，这条断言随本批改写。
- 全仓检索「个 Pod 合并」「derivePrTitle」「release-pr.mjs」：除脚本自身、技能文档第 25 行和几处只提到命令名的文档外，没有任何脚本或闸解析 PR 标题，改标题格式不会影响别的机械检查。

### 2.2 三个候选来源的实地查证

| 候选来源 | 实际形态 | 结论 |
|---|---|---|
| 任务包的 `taskpackage.json` | 实读最近 7 个包：没有专门的标题字段。最接近的是 `story`，但它是多句长文，且开头常是需求锚点而非改动本身 | 不采用 |
| `plan.md` 的 frontmatter `title` | 92 个已合并任务包里 33 个的元数据块内有这个字段，其余 59 个没有。在场时都是由 architect 在分流时写下的概括，质量稳定；长度最短 30 字、中位 58 字、最长 158 字，超过 100 字的 6 条都含「——」且破折号前就是短名 | 采用，作首选 |
| 合并提交区间内的 `feat` / `fix` 类提交 subject | 按唯一任务包计，92 个里 20 个一条都没有（多为 10 月及更早）。11 月中旬以来基本都有。PR #80 区间 15 条非合并提交里只有 1 条。缺点是同一包可能有多条，且会混入簿记类提交 | 采用，作第二来源 |

提交 subject 会混入噪声的实例：`261205-reminder-popup-idle-persist` 的两条 `fix` 类提交都在讲证据文件而不是产品改动；`261211-deploy-observability-batch` 有两条 `feat`，最早的一条是需求文档同步而不是部署改动；`261104-k4-reward-goal-config` 的区间里带着并行包 `k3` 的提交。这些实例说明两点：frontmatter `title` 在场时应优先用它；从提交里挑摘要时不能简单取第一条。

两个来源都没有的任务包共 12 个，最晚一条是 2026-10-31 的 `261031-openclaw-cron-trigger-gating`，其余都在 10 月 24 日及更早。

关于 33 与 34 的口径说明：如果把「文件里任何位置有一行 `title:`」都算数，带标题的包是 34 个、两处都没有的是 11 个，多出来的那一个正是 `261031-openclaw-cron-trigger-gating`——它的 `plan.md` 以一级标题起头，`title:` 写在紧随其后的一个 `yaml` 代码块里，而不是以 `---` 开头的元数据块内。本设计只认元数据块内的 `title`，代码块里的写法是模板之外的一次性写法，不为它另设分支（理由见 §3.6），所以采用 33 / 59 / 12 这组数字。

### 2.3 取数方法与自检基线

- 取数方法：对 `git log --merges --format=%H %s main` 里匹配 `Merge <changeId> (merge-driver)` 的每个合并提交，取其第一父到第二父之间的非合并提交 subject，并读取 `delivery/taskpackages/<changeId>/plan.md` 的 frontmatter。统计在起草期用临时脚本完成，脚本未入仓。
- 现有自检基线（2026-12-12 在 `C:/AI/KidPal-gov` 实跑）：

  ```
  node .claude/scripts/release-pr.mjs --self-check
  {"selfCheck":"release-pr","pass":30,"fail":0,"total":30,"ok":true}   （退出码 0）
  ```

- 起草期间本地主干已随 PR #80 的合并前进到 `d5a5e754`，治理工作树 `gov/kidpal` 已同步到同一提交，两件目标文件在两个分支上内容相同。
- 重测口径（设计评审第一轮后，同一棵树）：唯一任务包编号取自全部 subject 形如 `Merge <changeId> (merge-driver)` 的合并提交并去重，共 92 个；每个包的提交区间按它最早的那个合并提交计算。若按合并提交逐个计，101 个里有 26 个没有类型化提交，与按包计的 20 个之间的差额来自同一包被合并过多次。

### 2.4 本批消费的账本条目 ARQ-261206

`docs/debt/gov/ARQ-261206-release-pr-title-pod-count.md` 记录的是同一个问题：PR #67 的标题只剩「1 个 Pod 合并」，human 当时反馈「又是一个『1 个 Pod 合并』」。该条目状态为 deferred、优先级 SHOULD、负责人 architect，处理时机写的是「下次动 `release-pr.mjs` 标题推导逻辑时顺手」，本批正是这种情况，所以在本批消费并关闭它。

该条目列的候选改法有三个，本设计都没有采用，理由如下。

- 单包时用任务包编号当标题（如 `261212-home-env-battery-periodic-refresh`）。编号是给机器定位用的英文短名，能看出大致方向，但不如一句中文概括直白，而且它和 PR 正文里已经列出的编号重复。本设计取到的摘要（如「首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠」）信息量更高。
- 多包时写「首个编号 等 N 个」。这样只有第一个包被提到，其余包完全看不出改了什么。本设计每个包各取一条摘要，最多列 3 条，并注明其余见正文。
- 可选地读 `taskpackage.json` 的 `story` 作摘要。实读最近 7 个包，`story` 是多句长文，开头常是需求锚点而不是改动本身（见 §2.2），不适合截成标题。本设计改用 `plan.md` 的 `title` 和提交 subject。

该条目还提到它和 `ARQ-261027-publish-diverged-shell-reconcile` 在同一个文件里、可以并批。后一条讲的是发布预检时报告「本地与远端分叉」的问题，属于预检逻辑，本批不改预检，所以不消费它。

## 3. 关键方案

### 3.1 逐包取摘要，按固定顺序降级

dev 变更线上，对每个任务包编号（现有 `extractChangeIds` 的输出，保持原顺序）单独取一条摘要，顺序如下。

1. **首选：`plan.md` 的 frontmatter `title`。** 读取本地主干上 `delivery/taskpackages/<changeId>/plan.md` 开头元数据块里的单行 `title`。发布预检已保证脚本运行在干净的本地主干上，所以直接读工作树文件即可。
2. **第二：该包合并区间内的类型化提交 subject。** 在「该包合并提交的第一父到第二父」之间的非合并提交里，只看类型为 `feat`、`fix`、`perf`、`refactor` 的 subject（类型指 `feat(范围): 说明` 这种写法的开头）。多条时按三个条件排序：优先取内容里出现了本包编号的（包括编号的 6 位日期前缀，或日期后第一段短名）；同条件下优先 `feat`；仍相同取最早的一条。这样能跳过证据簿记、需求文档同步和并行包带入的提交。
3. **都没有：判定该包没有摘要。** 不猜测，不拿别的字段拼。

查找过程出错（找不到合并提交、合并提交没有第二父、文件读不到或元数据块解析不了）一律按「没有摘要」处理并向终端打一行提示，不让发布因为取标题失败而中断。

### 3.2 提交 subject 的「去头」

提交 subject 的说明部分如果以本包编号或 6 位日期开头，这个开头是冗余的，去掉后再用。例如 `feat(firmware): 261212 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠` 去掉 `261212 ` 后成为标题素材。类型和范围前缀（如 `feat(firmware):`）保留，它本身说明了改动性质。frontmatter `title` 不做去头。

### 3.3 精简与多包拼接

- **单条摘要上限 100 个字符。** 超长时，如果摘要里有「——」且破折号前的部分不短于 6 个字符，只保留破折号前的短名（现有数据里超长的 frontmatter `title` 都符合这个形态，如「预置奖励分值可配置——……」保留为「预置奖励分值可配置」）；否则截到上限并加「…」。
- **多包用「；」连接，每包一条，最多列 3 条。** 超过 3 个包时列出前 3 条，后面加「（共 N 项，其余见正文）」。正文本来就列出全部任务包编号。
- **整条标题上限 200 个字符**（GitHub 的上限是 256，留出余量）。加入下一条会超限时停止，同样加「（共 N 项，其余见正文）」收尾。
- 某个包没有摘要而其它包有：有摘要的照常列出，没有摘要的包以「<任务包编号>（未找到改动摘要）」列入。
- 所有包都没有摘要：标题为 `release(<日期><序号>): N 个 Pod 合并（<编号列表>）——未找到可读的改动摘要`，并在终端提示可以用 `--title` 指定。这是本设计里唯一保留「N 个 Pod 合并」字样的情形，因为它明确说明了取不到摘要并点名了包。

### 3.4 是否保留 `release(<日期>-<序号>)` 前缀

建议：取到摘要时不保留前缀，标题只由摘要组成。理由有三点。日期和序号与分支名 `release/261212-8` 重复，而分支名在 PR 页面上直接可见；human 给 PR #80 手工改的标题也没有前缀；直接提交分支从 12 月 4 日起就是不带前缀的 commit subject，三条变更线的形态因此更接近。

前缀只保留在两种兜底标题上：取不到摘要的 dev 线标题，以及现有的「变更线未识别」标题。gov 线标题本批不动，仍带前缀，这个不一致留待 human 决定是否另批统一。

### 3.5 接线位置

- 新增纯函数：逐包取摘要（输入是 frontmatter `title` 和该包的提交 subject 列表，输出一条摘要或空）、单条精简、多包拼接。它们不读文件、不调用 git，便于自检直接调用。
- `derivePrTitle` 增加一个输入（每个任务包的摘要查找结果），dev 线分支改用它，其余分支的逻辑不变。
- `publishFlow` 第 8 步为每个任务包编号调用两个新的可注入依赖：取该包合并区间的非合并提交 subject，读 `plan.md` 的 frontmatter `title`。两个依赖在自检里用假数据替换，自检保持离线、不触网、不读真实文件。
- 脚本头部用法说明（`:14-15`）和 `derivePrTitle` 的注释同步改写。

### 3.6 真实发布时如何定位一个包的合并提交区间

- **用哪份日志**：与现有的任务包编号提取（`extractChangeIds`）用同一份日志，即本地主干相对远端主干这段区间里沿第一父的提交列表（`git log --first-parent origin/main..main`），只是额外带出每条提交的提交号。这样「编号从哪里来」和「区间从哪里取」同源，不会出现提取到编号却找不到合并提交的情况。
- **同一个包出现多个合并提交时取哪一个**：取最早的那一个。一个包被合并两次通常是因为后来又补了一轮，最早那次合并带入的是原始实现提交，标题要的正是它；后一次合并带入的只是补充轮的提交。GitHub 合并 PR 产生的「Merge pull request #N」和回同步产生的「Merge branch 'main' into …」这两种提交的 subject 不符合「Merge <编号> (merge-driver)」的形态，自然不会被选中。
- **`plan.md` 不存在时**：已合并的任务包里有 12 个没有这个文件（如 `260911-key-route-a1`、`260829-hardware-validation`）。按「没有元数据标题」处理，转去取提交 subject。
- **元数据块解析不了时**：文件不是以 `---` 起头，或者找不到收尾的 `---`，按「没有元数据标题」处理。本设计只认以 `---` 开头的元数据块里的 `title`。`title:` 写在其它位置时不采用，即使那里是一个结构清楚的代码块：那是模板之外的一次性写法，只有 `261031-openclaw-cron-trigger-gating` 一例（它的 `title:` 写在文件顶部的一个 `yaml` 代码块里，而不是元数据块内），不值得为它另设一条分支。这个包会落到提交 subject 或「未找到改动摘要」。

### 3.7 收尾：结项账本条目 ARQ-261206

architect 没有债务账本的写权限，结项由主线程执行，依据是治理面流程里「写权不足时由主线程代为落地」的通道。具体动作与账本 README 的结项约定一致，先例是同类的 `ARQ-261026-release-pr-gov-lane-zero-pods`：

1. 把条目文件的 `status` 从 `deferred` 改为 `closed`，填写 `closed`（结项日期）和 `closedBy`（本批编号 `261212-gov-review-release-pr-title-summary`），并在正文末尾追加一段结项注记，写明本批落地的方案和自检结果。
2. 合并前运行 `node .claude/scripts/debt-render.mjs`。渲染脚本会把已结条目自动归位到 `docs/debt/gov/_archive/2026/`，并重新生成 `docs/debt/gov/INDEX.md` 与归档目录的 `INDEX.md`；这两个索引是生成件，不手工修改。

## 4. 保护边界

- 不改 `assertPushArgv`、`planPush`、`judgeGhArgs`、`runGh`、`pickBranchName`，也不改 `publishFlow` 第 1 到第 7 步的顺序与判定。改动集中在第 8 步的标题计算。
- 自检里 push 参数白名单（`push-plan-source-main`）和 gh 子命令白名单（`gh-argv-whitelist`）两条用例不改动，继续作为发布防线未被触碰的判别。
- 不改 `docs/contracts/**`。两件目标文件都是 architect 可写的普通治理文件；账本条目的结项属于主线程代为落地的部分，architect 不直接写 `docs/debt/**`。

## 5. 验收标准

实施后在 `C:/AI/KidPal-gov` 运行 `node .claude/scripts/release-pr.mjs --self-check`，须全部通过，退出码 0。

**需要改写的既有用例（1 条）**

- `dev-lane-title`：默认假数据里有两个任务包且没有提供摘要，断言改为标题等于 `release(261025): 2 个 Pod 合并（260101-p1、260102-p2）——未找到可读的改动摘要`，并且不再等于原来的「release(261025): 2 个 Pod 合并」。

**保持不变、不得改动的既有用例**

- `gov-lane-title`、`gov-lane-body-pointer`、`gov-lane-no-zero-pod`、`unknown-lane-title`、`unknown-lane-body`、`direct-single-title`、`direct-multi-title` 及各自的正文件：断言一字不改，仍然通过，用来证明 gov 线、直接提交分支和「变更线未识别」三条路径没有被动到。
- `publish-happy-path`、`push-plan-source-main`、`gh-argv-whitelist`：断言一字不改，仍然通过。

**需要新增的用例**

| 场景 | 判别内容 |
|---|---|
| 单包，只有 frontmatter `title` | 标题等于该 `title` 原文，不含「个 Pod」 |
| 单包，只有类型化提交 | 以 PR #80 的 subject 为夹具：区间里另有一条 `chore` 类提交，标题等于 `feat(firmware): 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠` |
| 单包，两个来源都有 | frontmatter `title` 胜出 |
| 单包，多条类型化提交 | 以 `261211-deploy-observability-batch` 的形态为夹具：优先取出现了本包编号的那条，而不是更早的需求文档同步提交 |
| 单包，没有元数据标题，区间里混有并行包的功能类提交 | 本包与并行包各有一条 `feat`，且并行包那条更早：取本包那条。分别用三种自我指认形态各验一次——说明里带完整编号、带 6 位日期前缀、只带日期后的第一段短名（如编号 `261104-k4-reward-goal-config` 对应范围 `k4`） |
| 单包，同一个编号在区间里有两个合并提交 | 取最早那个合并提交带入的提交作摘要来源 |
| `plan.md` 缺失、元数据块解析不了、`title:` 写在元数据块之外 | 三种情况都按没有元数据标题处理，转去取提交 subject |
| 两个包，各有摘要 | 标题为两条摘要按任务包顺序用「；」连接 |
| 一包有摘要、一包没有 | 标题为「<摘要>；<编号>（未找到改动摘要）」 |
| 超长摘要含「——」 | 只保留破折号前的短名，长度不超过 100 |
| 超长摘要不含「——」 | 截断并加「…」，长度不超过 100 |
| 四个包，每条摘要长到两条就已接近 200 | 加入第 3 条会超过 200：只列前 2 条并以「（共 4 项，其余见正文）」收尾，整条标题长度不超过 200。夹具必须让「三条全列」超过 200，否则这条用例没有判别力 |
| 四个包，每条摘要都很短 | 列满 3 条并以「（共 4 项，其余见正文）」收尾，验证条数上限独立于长度上限 |
| 摘要查找出错 | 按没有摘要处理，发布流程照常完成，不抛异常 |
| 带 `--title` | 传入的标题原样生效，优先于推断结果 |
| 区间里只有 `chore` 类提交 | 不取 `chore` 类提交作摘要，按没有摘要处理 |

另外用 `--dry-run` 做一次人工核对：在本地主干上有任务包合并的前提下运行 `node .claude/scripts/release-pr.mjs --publish --dry-run`，终端打印的标题符合 §3 的规则。这一条是目检项，由实施者把输出记进批记录。

## 6. 已定的取舍与后续建议

以下三点在起草时列为待定，设计评审第一轮同意维持设计现状，human 没有另外表态，按现状保留，不再作为待定项。

1. 取到摘要时不保留 `release(<日期>-<序号>)` 前缀（理由见 §3.4）。
2. 三个数值不变：单条上限 100 个字符、最多列 3 条、整条上限 200 个字符。
3. 全部任务包都取不到摘要时，兜底标题保留「N 个 Pod 合并」字样，后面附任务包编号和「未找到可读的改动摘要」，并在终端提示可以用 `--title` 指定。

后续建议（不在本批）：让任务包有一个稳定的必填标题字段，例如把 `plan.md` 的元数据块内的 `title` 定为必填。目前它只在三分之一的已合并任务包里出现，是本设计需要第二来源的主要原因。

## 7. 轻量 landing-manifest

```landing-manifest
.claude/scripts/release-pr.mjs | architect | ordinary | 主改点：dev 线默认标题改为改动摘要，含新增纯函数、两个可注入依赖和内置自检的改写与新增
.claude/skills/merge-to-main/SKILL.md | architect | ordinary | 只同步第 7 步里描述默认标题规则的那一句
docs/debt/gov/ | main-thread | protected | 结项 ARQ-261206：条目文件改状态与结项字段，渲染脚本再生 INDEX.md 并把条目归位到 _archive/2026/
```

说明：

- 本批目录 `delivery/review/261212-gov-review-release-pr-title-summary/` 属于证据尾，不列入清单。
- 清单是预计范围，实际非证据改动必须落在上述三条路径内。如果实施时发现需要改其它文件，先回到评审说明理由，不自行扩大范围。
- `docs/debt/gov/` 一行由主线程落地，architect 没有这个目录的写权限。该行覆盖条目文件 `ARQ-261206-release-pr-title-pod-count.md`、`INDEX.md` 和 `_archive/2026/INDEX.md`，后两件由 `debt-render.mjs` 再生，不手工修改（见 §3.7）。
- 没有发现其它需要同步的文件：`AGENTS.md` 和其它文档只提到发布命令本身，没有描述标题规则；`merge-driver.mjs` 里带「N 个 Pod」字样的那句是合并完成后的交接提示，不是 PR 标题，不需要改。

## 设计评审（architect-reviewer）

> 本段由 architect-reviewer 独立撰写、append-only，不改上文设计正文。评审时树 = `C:/AI/KidPal-gov`（分支 `gov/kidpal`，HEAD=`d5a5e754` 与本地 main 同提交，tree=`c728c3f4`，除本批 review 目录未跟踪外净树）。以下 file:line、计数与命令行为均自读自跑亲核，不采信设计自述。

### 四查结论

**一、意图保真：PASS。** 核对 human 原话（本批 `events.jsonl` seq=1）与本设计目标一致：默认标题改为本批改动摘要、不再以 Pod 计数当标题；`--title` 覆盖、gov 变更线、直接提交三条既有路径列入非目标并要求断言不动。PR #80 实例亲核成立：`261212-home-env-battery-periodic-refresh` 的合并提交 `c9207a8c` 区间实为 1 条 `feat(firmware): 261212 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠` 加 14 条 `chore`、无 frontmatter title；按设计 §3.1 走提交回退、§3.2 去头后恰为设计 §1 给出的期望标题。意图层面无偏差。

**二、纪律合规：PASS（路由与写权）。** 路由正确：本批按 `/gov-change`、`gov-flow: direct-implementation`，不改契约、不触保护面。写权核对 `.claude/scope-map.json`：architect `allow` 含 `.claude/scripts/**` 与 `.claude/skills/**`，manifest 两件目标文件在写权内、标 `ordinary` 正确；`release-pr.mjs` 头部自称 `owner=architect`。作者≠最终审者维持，设计审由我出、真实 diff 由我复审。

**三、撞车复核：FAIL（阻塞 F1）。** 与现行债务账本的一项未结条目正面相撞，设计未消费，详见下节 F1。

**四、牵连面完整：PASS（消费方无缺口），另附非阻塞建议。** 设计"没有其它脚本或闸解析 PR 标题"经亲核属实：`.claude/scripts` 与 `.claude/hooks` 全量检索 `--title` / `prTitle` / `PR 标题` / `个 Pod`，非脚本自身命中者仅 `merge-driver.mjs:77`（合并完成后的交接提示"本地 main 已前进 N 个 Pod"，非标题）与 `loop-health-report.mjs` / `retro-efficiency.mjs`（无关统计）。描述默认标题规则的文档只有 `merge-to-main/SKILL.md:25` 一处，已在 manifest；`docs/architecture.md`、`docs/requirements.md` 命中的"标题"是 UI/需求语义，与本规则无关。机械解析方：无。故消费侧无缺口。

### 阻塞问题

**F1（阻塞）· 未消费 ARQ-261206 债务条目，且未安排其结项。**

- 事实：`docs/debt/gov/ARQ-261206-release-pr-title-pod-count.md` 现存，`status: deferred`、`severity: SHOULD`、`owner: architect`，其 `trigger` 原文为"下次 `--publish` 出 dev-lane 标题时并批；或下次动 `release-pr.mjs` 标题推导逻辑时顺手"。本批正是"动 `release-pr.mjs` 标题推导逻辑"，触发条件命中。该条目描述的正是本批要修的病（PR #67 标题只剩"1 个 Pod 合并"），其"建议改动"还给出候选方案（带 changeId，或用 `taskpackage.json` 的 `story` 作摘要）。设计正文与 `events.jsonl` 全程未提它。
- 纪律依据：`gov-change.md`"立项（含 ARQ 消费）……命令开场先读条目和 spine sources，不让人重述"；`docs/debt/README.md`"结项"约定把条目 `status` 翻成 `closed`、填 `closed`/`closedBy` 并跑 `node .claude/scripts/debt-render.mjs` 归位归档。先例完全平行：同文件同语义的 `ARQ-261026`（也是 release-pr 标题门面）就是由修它的 `261026-gov-review-p2-anchor-template-cluster` 批在批内以 `closedBy` 关闭、归档进 `_archive/2026/` 的。若不处理，本批修好问题后账本会留一条 stale 的 deferred 项，违背其自身 trigger。
- 写权约束（影响改法）：`.claude/scope-map.json` 中 architect 的 `allow` 不含 `docs/debt/**`，仅 `integrator`/`adjudicator` 可写；故结项不是 architect 能亲改的普通文件，正属 `gov-change.md`"条件加强 · 主线程代落地：……写权不足"的合理通道，由主线程以 `main-thread` 归属完成。
- 要改什么（小而明确，作者修订即可，不需 human 裁决）：
  1. 在设计里显式消费 ARQ-261206：点名该条目，说明本设计采用的方案（`plan.md` frontmatter `title` + 类型化提交回退）覆盖并优于其建议候选项（裸 changeId / `taskpackage.json` 的 `story`），记录这一取舍。
  2. 在目标或收尾处加入"关闭 ARQ-261206"一项，写明由主线程代落（architect 无 `docs/debt` 写权），跑 `debt-render.mjs` 归位。
  3. 在 `landing-manifest` 增补 `main-thread` 归属的账本路径（建议目录条目 `docs/debt/gov/`，一并覆盖条目文件、`docs/debt/gov/INDEX.md` 与 `docs/debt/gov/_archive/2026/INDEX.md` 两个再生/移动面）；或等价地在 manifest 外写清主线程结项路径，并确保真实 diff 子集核对时不判出界。

改完这三处我复审，其余设计可保持。

### 非阻塞问题（建议，不阻塞冻结）

**N1 · 来源覆盖率数字有起草期后的轻微漂移。** 我在同一树现算：唯一 merge-driver changeId = 92（与设计一致）；其中带 `plan.md` frontmatter `title` 的 = 34（设计写 33），缺 title = 58（设计写 59）；两来源皆无 = 11（设计写 12），最晚一条为 `261024`（设计称"全部 2026-10-31 及更早"，仍成立）；提交区间内无 feat/fix/perf/refactor 提交的包约 20 个（设计写"101 个里 26 个"，口径或含重复合并提交）。长度统计为 min 30 / 中位 59 / max 158、>100 的 6 条，与设计吻合；且这 6 条均含"——"、破折号前长度 7–25，§3.3 的短名收敛规则对现有数据全部成立。建议 FROZEN 前把 33/59/12/26 换成现测值或改为区间表述，免得证据面留旧数。

**N2 · 缺"并行包提交混入"的回退判别夹具。** 设计 §2.2 举了 `261104-k4` 区间混入并行 `k3` 提交的实例，但该包有 frontmatter title，回退路径实际不被走到；现有新用例只覆盖 `261211`（需求文档同步噪声）。真正的难点是"无 frontmatter、区间里同时有本包 feat 与并行包 feat"，当前验收表没有这种夹具。建议补一条：造一个无 frontmatter、区间里本包与并行包各有 feat 提交的假夹具，断言按"含本包编号 / 6 位日期前缀 / 日期后第一段短名"选对本包那条。否则 §3.1 第 2 步的排序规则无判别力。

**N3 · 整条 200 字上限的用例可能侥幸通过。** 若"四个包以上"夹具的三条摘要都很短，拼起来本就不到 200，"总长不超过 200"恒真，测不到截断分支。建议该夹具用足够长的摘要，使加入第 3 条会越过 200、从而强制走"（共 N 项，其余见正文）"截断，才真正具备判别力。

**N4 · live 依赖"定位某包合并提交再取区间"的写法未细化。** 设计只为可注入依赖给了语义，未写清 live 侧在存在重复/回同步合并提交时如何确定"该包合并提交"，也未写清 `plan.md` 缺失或元数据块解析失败的半开情形。建议补一句取值口径（与 `extractChangeIds` 同一 first-parent 源、取首个匹配、读不到按无摘要处理），避免实现期各写各的。

### 判档

**判"常规流程 + 无附加加强"（direct-implementation 照旧）。** 依据 `gov-change.md`"条件加强（不按路径机械触发）"逐项核对：

- `release-pr.mjs` 不在核心落点清单（前置升级闸、共享闸库、merge-driver、deny-main-push、enforce-scope、INDEX landed 推导），不机械触发第二独立核验。
- 改动只动 PR 标题文本生成；`assertPushArgv`/`planPush`/`judgeGhArgs`/`runGh`/`pickBranchName`、`publishFlow` 第 1–7 步与 `--sync` 均不动，且 `push-plan-source-main`、`gh-argv-whitelist`、`gov-lane-*`、`direct-*`、`unknown-*` 断言要求"一字不改"，构成发布防线未触的判别。
- 取值失败 fail-open、不中断发布；标题错了可 `gh pr edit` 或重发恢复，属可逆、低影响。
- 无评审争议、无自身/review-loop 权限变更、无难回滚高影响。
- 结论：不需要 landing-verifier、无需新鲜 reviewer 实例、无需完整普查（消费方已聚焦检索圈定）。我在真实 diff 审阶段会亲跑 `--self-check`（当前基线 30 条全绿、exit 0）并确认上述白名单用例未变，作为对实现面的独立拦截判别。

### 三点 human 待定项的意见

1. **去掉 `release(<日期>-<序号>)` 前缀：** 同意设计默认（取到摘要时不保留）。与 human 手改 PR #80 的形态一致、分支名已含日期序号、与直接提交线形态靠拢。这是纯外观选择，human 若想保留只需加回前缀，不影响其它方案。请 human 一句确认即可。
2. **三个长度数值（单条 100 / 最多 3 条 / 整条 200）：** 合理，建议保留。单条 100 能容纳现有超长项的"——"短名收敛结果，又不至让标题臃肿；整条 200 给 GitHub 256 上限留足余量。唯一附加要求是实现的多包夹具要真正触发 200 截断（见 N3）。
3. **全无摘要时保留「N 个 Pod 合并（编号列表）——未找到可读的改动摘要」：** 我倾向保留「N 个 Pod 合并」字样。它是唯一保留该字样的情形，且明确标注"取不到摘要"并点名包，比只列编号更能表明这是兜底而非正常形态；同时终端提示 `--title`。若 human 坚持去掉、改成只列编号也可，实现改动极小。此项属 human 口味，不因未表态而阻塞。

verdict: RED

## 设计复审第二轮（architect-reviewer）

> 本段继第一轮评审段之后 append，不改设计正文与第一轮评审文字。复核树 = `C:/AI/KidPal-gov`（分支 `gov/kidpal`，HEAD `d5a5e754`）。以下逐条亲核 architect 修订，不采信自述。

### F1 与四条非阻塞意见的核销

**F1（未消费 ARQ-261206）：已核销。**
- §2.4（:67-77）显式消费 ARQ-261206，逐条说明未采用其三个候选改法的理由（裸 changeId、多包"首 等 N"、`taskpackage.json` 的 `story`），并说明 ARQ-261027 不并批。亲核 `ARQ-261206` 现仍为 `deferred / SHOULD / owner=architect`，其 `trigger` 命中属实。
- 目标新增第 5 条（:18）、§3.7（:123-128）写明由主线程结项（`status→closed`、填 `closed`/`closedBy`、追加结项注记、跑 `debt-render.mjs` 归位归档），与 `docs/debt/README.md` 结项约定、先例 `ARQ-261026` 一致。
- manifest 增补 `docs/debt/gov/ | main-thread | protected`（:187、:194）。亲核网关解析器 `.claude/scripts/lib/governance-gate-shared.mjs:200` 只校验 owner∈{architect,main-thread}、protection∈{ordinary,protected}，此行合法；目录条目按 `startsWith('docs/debt/gov/')` 匹配，覆盖条目文件、`INDEX.md` 与 `_archive/2026/INDEX.md` 三面。

**N1（覆盖率数字）：已核销，且我第一轮的宽松口径数字应让位于 architect 的严格口径。** 严格只认 `---` frontmatter 时：33 带标题 / 59 无 / 12 两源皆无；按合并提交计 101 个里 26 个无类型化提交、按包计 20 个。我复算：严格 `^Merge <id> (merge-driver)` 合并提交 = 101、去重 92；`---` 起头的 plan.md = 68、`#` 起头 = 12、缺文件 = 12；仅在 `---` 块内的 `title:` 计得 33 带标题、20 无类型化提交。33/59/12、20/26 全部自洽属实。（我第一轮报的 34/58/11 用的是"任意 `^title:` 行"的宽松口径，已被 architect 的 §2.2 口径说明与 §2.3 重测充分覆盖。）

**N2（并行包夹具）：已核销。** §5 新增用例（:157）"本包与并行包各一条 feat、并行包更早：取本包那条"，覆盖完整编号 / 6 位日期前缀 / 日期后短名三种自我指认形态各验一次。

**N3（200 字上限判别力）：已核销。** §5 拆成两条（:164、:165）：一条让"三条全列"超 200、强制走"（共 N 项，其余见正文）"截断，一条短文验证条数上限独立于长度上限。

**N4（live 定位口径）：规则已核销，但 §3.6 的佐证事实有两处错误（阻塞 F2、F3）。** §3.6（:116-121）把取值源（与 `extractChangeIds` 同一份 `--first-parent origin/main..main`）、多合并提交取最早、GitHub 壳与回同步合并不匹配、`plan.md` 缺失与元数据解析失败的处理都写清了，规则本身正确；但佐证事实有误，见下。

### 口径裁定（261031 的 frontmatter 口径分歧）

**裁定：维持严格口径——只认文件开头 `---` 元数据块内的 `title`，不放宽到 ` ```yaml ` 代码块。33 / 59 / 12 这组数字成立，不需要改回 34 / 58 / 11。** 依据四点：

1. 68/92 个已合并 `plan.md` 用 `---`；` ```yaml ` 是一次性写法，不再复现。
2. 设计 §6 后续建议已指向"把 frontmatter 的 `title` 定为必填"，收窄到一个规范优于在发布脚本里为一次性格式分支。
3. 261031 是 2026-10-31 的旧包，早已发布过，不会再出现在未来 dev 线的 `origin/main..main` 区间里——放宽与不放宽对运行时零影响，只有统计表意义，故取更简单的一侧。
4. 单一 delimiter 也避免误把正文里出现的 `title:` 行当成标题。

### 阻塞问题

**F2（阻塞）· §3.6 的两处佐证事实错误。**
- 计数错误：§3.6（:120）写"已有两个历史任务包没有这个文件（261011-key-route-a1、260829-hardware-validation）"。亲核：已合并任务包里没有 `plan.md` 的实际是 **12 个**——`260911-key-route-a1`、`260829-hardware-validation`、`260901-ui-art-integration`、`260903-device-ws-switch`、`260907-g-relay-fix`、`260829-char-stroke`、`260829-home-p1`、`260829-schedule-p2`、`260829-schedule-reminder`、`260829-session-logic`、`260829-story-p3`、`260829-voice-roundtrip`。
- 编号错误：文中 `261011-key-route-a1` **没有这个目录**；缺 `plan.md` 的那个包编号是 `260911-key-route-a1`（`261011` 是 `260911` 的日期位误写）。
- 要改：把该句改成准确表述（12 个没有 `plan.md`，可举 `260911-key-route-a1`、`260829-hardware-validation` 为例），删掉不存在的 `261011-key-route-a1`。规则"`plan.md` 不存在→按无元数据标题处理、转取提交 subject"本身不变。

**F3（阻塞）· §3.6 对 261031 的排除理由与实况不符。**
- 事实：`261031-openclaw-cron-trigger-gating` 的 `plan.md` 第 1 行是 `# Plan · …`，第 3–12 行是一个 ` ```yaml ` 代码块，`title:` 在该 yaml 块内（:5），**不是**写在"正文普通文字"里。§3.6（:121）"写在正文里而不在元数据块内……无法与正文里的普通文字区分"的措辞与实况不符——它是一个结构化 yaml 块，本可与正文区分。
- 要改：把排除理由改写为"只认 `---` 首部元数据块；` ```yaml ` fence 是模板外的一次性写法，发布脚本不为其分支（口径见上）"，并把 §2.2（:52）对 261031 的描述同步改成准确说法（`title:` 在 ` ```yaml ` 块内，不在 `---` 块内）。数字 33/59/12 与 §2.2/§2.3 的 33、59、12、20、26 一概不动。

### 不并批 ARQ-261027 的裁定

**合理，同意不消费。** 亲核 `ARQ-261027-publish-diverged-shell-reconcile`：它讲的是 `--publish` 预检命中 diverged 时人裁问询的自动化，`trigger` = "下次 `--publish` 报 diverged 时并批；或下次动 `release-pr.mjs` 预检逻辑时顺手"。本批不改预检（`publishFlow` 第 1–7 步不动），也没有 diverged 事件；两个触发条件都未命中，不并批正确。虽然它 `paths` 也含 `merge-to-main/SKILL.md`，但本批只动第 7 步发布段那一句、不碰 diverged 处置段，仍不构成"顺手"。

### 结论

F1、N1、N2、N3 全部核销；N4 的规则正确。剩余 F2、F3 是 §3.6（及其 §2.2 呼应处）的两处事实/口径表述错误，属作者修订、不需 human。F2、F3 改完我复审即可 GREEN，其余设计与验收标准可保持，判档仍为"常规流程 + 无附加加强"。

verdict: RED

## 设计复审第三轮（architect-reviewer）

> 本段继第二轮评审段之后 append，不改设计正文与前两轮评审文字。复核树 = `C:/AI/KidPal-gov`（分支 `gov/kidpal`，HEAD `d5a5e754`）。只核 F2、F3 两处修订的落实与一致性，其余部分前两轮已核销，不重审。

**F2（§3.6 `plan.md` 计数与编号）：已核销。** §3.6（:120）现写「已合并的任务包里有 12 个没有这个文件（如 `260911-key-route-a1`、`260829-hardware-validation`）」。计数 12 与亲核一致（我复列 12 个缺 `plan.md` 的已合并包，与正文所举两例吻合）；`260911-key-route-a1` 目录存在且确为缺文件者；原先错误的 `261011-key-route-a1` 已删。设计正文（第 197 行之前）检索 `261011-key-route`、`两个历史任务包` 均无残留。

**F3（§3.6 与 §2.2 对 261031 的表述）：已核销。** §3.6（:121）现写「只认以 `---` 开头的元数据块里的 `title`……`title:` 写在其它位置时不采用，即使那里是一个结构清楚的代码块：那是模板之外的一次性写法，只有 `261031-openclaw-cron-trigger-gating` 一例（它的 `title:` 写在文件顶部的一个 `yaml` 代码块里，而不是元数据块内），不值得为它另设一条分支」；§2.2（:52）同步为「它的 `plan.md` 以一级标题起头，`title:` 写在紧随其后的一个 `yaml` 代码块里，而不是以 `---` 开头的元数据块内……代码块里的写法是模板之外的一次性写法，不为它另设分支（理由见 §3.6）」。两处说法彼此一致、且与实况一致（261031 第 1 行是 `# Plan · …`，第 3–12 行 ` ```yaml ` 块内含 `title:`）。旧措辞「写在正文里」「无法与正文里的普通文字区分」仅出现在第二轮评审段（:289，评审记录），属应保留的历史记录，不在设计正文。33/59/12 与 20/26 数字未动。

两处均核销，无残留旧说法、无新引入矛盾。第二轮遗留清空，设计可冻结。

verdict: GREEN

## 实施记录（主线程代落地）

> 本段由主线程追加。architect 对 `.claude/scripts/release-pr.mjs` 的写入被作用域钩子拒绝（钩子规定 architect 写脚本和钩子目录只允许在会话根目录所在的治理工作树内进行，而本会话根目录是开发工作树 `C:/AI/KidPal-pod-channel`，见 `events.jsonl` seq=10），因此按治理面流程「写权不足时由主线程代为落地」的通道，由主线程按 FROZEN v1.0 落地，并在此如实记录实际改动。真实 diff 仍由 architect-reviewer 独立评审。

**实际改动**

- `.claude/scripts/release-pr.mjs`：
  - 新增常量 `SUMMARY_MAX_CHARS`（单条摘要上限 100）、`SUMMARY_MAX_ITEMS`（最多列 3 条）、`TITLE_MAX_CHARS`（整条上限 200）。
  - 新增纯函数：`stripChangeIdPrefix`（提交说明去掉开头的包编号或 6 位日期）、`parseFrontmatterTitle`（只读文件开头 `---` 元数据块内的单行 `title`，找不到收尾的 `---` 也按没有标题处理）、`pickSummarySubject`（在类型化提交里按「指认本包、优先 feat、取最早」挑一条）、`trimSummary`（超长时保留「——」前的短名，否则截断加「…」）、`joinPodSummaries`（逐条拼接、条数与整条长度两个上限、收尾注记）、`pickEarliestMergeSha`（同一个包有多个合并提交时取最早的一个）。
  - `derivePrTitle` 增加输入 `podSummaries`，任务包这条变更线改为使用逐包摘要；全部取不到时落「N 个 Pod 合并（<编号>）——未找到可读的改动摘要」。治理批、直接提交、「变更线未识别」三条分支的代码未改。
  - `publishFlow` 第 8 步在没有传 `--title` 时为每个任务包查找摘要；查找出错按没有摘要处理并打一行提示；全部取不到时提示可以用 `--title` 指定。第 1 到第 7 步未改。
  - 新增两个可注入依赖：`readPlanTitle`（读工作树里该包的 `plan.md`，文件不存在返回空）与 `mergeRangeSubjects`（沿第一父的日志里定位该包最早的合并提交，取其第一父到第二父之间的非合并提交说明）。
  - 内置自检：改写 `dev-lane-title` 一条，新增 `dev-lane-no-summary-hint` 与 15 条摘要相关用例，共 46 条。
- `.claude/skills/merge-to-main/SKILL.md`：只改第 7 步里描述默认标题规则的那一句。

**与设计的一致性**

- 没有偏离冻结的设计，没有改动范围以外的文件。
- 设计 §5 写明不得改动的既有用例（`gov-lane-title`、`gov-lane-body-pointer`、`gov-lane-no-zero-pod`、`unknown-lane-title`、`unknown-lane-body`、`direct-single-title`、`direct-single-body`、`direct-multi-title`、`direct-multi-body`、`publish-happy-path`、`push-plan-source-main`、`gh-argv-whitelist`）断言一字未改。

**自测**

- 命令：在 `C:/AI/KidPal-gov` 运行 `node .claude/scripts/release-pr.mjs --self-check`。
- 结果：`{"selfCheck":"release-pr","pass":46,"fail":0,"total":46,"ok":true}`，退出码 0（改动前为 30 条全过）。
- 自检在实施过程中抓到一处真缺陷：`parseFrontmatterTitle` 最初在找不到收尾 `---` 时仍然返回了标题，与设计 §3.6 不符，已改正。

**真实数据验证**（临时脚本，未入仓；对指定发布区间复算，不推送、不开 PR）

- PR #80 的区间（基线 `33b7f5ab` 到发布端点 `c57be9a2`）：任务包 `261212-home-env-battery-periodic-refresh` 没有元数据标题，合并提交 `c9207a8c` 的区间内只有一条类型化提交，产出标题为 `feat(firmware): 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠`，与设计 §5 的期望一致。
- PR #67 的区间：任务包 `261205-reminder-popup-idle-persist` 取到元数据标题「提醒弹窗驻留——守住唯一 mid_mode=2 写点，idle 后重断言提醒外壳与内容」，产出标题即该标题。

**未执行的一项**

- 设计 §5 末尾要求用 `--publish --dry-run` 做一次目检。实施时本地主干与远端主干相同（PR #80 已合并），发布脚本会直接报「没有可发布的内容」而退出，无法走到计算标题的一步，所以这一项没有做；上面的真实数据验证覆盖了同一段逻辑。

## 实现评审（architect-reviewer）

> 本段 append，不改设计正文与前几轮评审文字。评审基线：`main...HEAD`，HEAD=`20f1c4bf3dab2186cde801a9d931b2a7fb8d89d1`、tree=`89c0f9ebaa0fadff0cf6e90e9be64d9e4b5ccd08`（与待钉点一致）。我亲跑 `node .claude/scripts/release-pr.mjs --self-check` 得 46/46、退出码 0。以下 file:line、计数、命令行为均自读自跑亲核。

### 条件加强记录：主线程代落地（写权不足）

architect 对 `.claude/scripts/release-pr.mjs` 的写入被作用域钩子拒绝。亲核 `.claude/hooks/enforce-scope.mjs:301-303`：`if (agentKey === 'architect' && /^\.claude\/(?:scripts|hooks)\//.test(rel)) { if (architectNonMainViolation(abs, projectDir)) block(...) }`——architect 对 scripts/hooks 的写只允许落在会话根目录所在的治理工作树，而本会话根目录是开发工作树 `C:/AI/KidPal-pod-channel`、目标在 `C:/AI/KidPal-gov`。events seq=10 记录 architect 未绕过、未提交、仓库无改动。处置 = `gov-change.md` 条件加强「主线程代落地（写权不足）」，由主线程按 FROZEN v1.0 落地两件普通治理文件。**作者≠最终审者维持**：主线程写、我独立审。这是一项流程性条件加强（写权通道），不触发 landing-verifier（`release-pr.mjs` 不在核心落点、改动可逆、无评审争议）。

### 逐项核对

**1. 意图（§3 关键方案）：基本符合，但有一处实现缺陷使核心目标在一类包上落空（见 F1）。** 逐条核：逐包降级顺序（frontmatter title 优先 → 合并区间内 feat/fix/perf/refactor 提交 → 都没有判无）`pickSummarySubject`/`lookupPodSummary` 正确；去头（编号或 6 位日期）`stripChangeIdPrefix` 正确，P80 去 `261212 ` 得期望标题；单条 100（`trimSummary`，含「——」且破折号前 ≥6 只留短名、否则截断加「…」）、最多 3 条、整条 200（`joinPodSummaries` 两条上限 + 收尾注记放得下才收，我按 4 包长/短两种推演与用例一致）；全部取不到落 `release(...): N 个 Pod 合并（ids）——未找到可读的改动摘要`；取到摘要不带 `release(...)` 前缀。这些均符合。

**2. 范围：符合。** 6 个改动文件全部落在 manifest 三条路径内或证据尾：`.claude/scripts/release-pr.mjs`（scope）、`.claude/skills/merge-to-main/SKILL.md`（scope）、`docs/debt/gov/` 下三件（INDEX、`_archive/2026/INDEX.md`、`_archive/2026/ARQ-261206-…md`，目录条目覆盖）、`delivery/review/<本批>/PROPOSAL.md`（证据尾）。无出界。

**3. 不得改动的部分：一字未改，符合。** diff 核查未见任何 `+`/`-` 行触及 `assertPushArgv`/`planPush`/`judgeGhArgs`/`runGh`/`pickBranchName`/`buildPrBody`/`planPrCreate`、`main()` 的 `--title` 解析、`publishFlow` 第 1–7 步；`derivePrTitle` 的 gov/直接提交/未识别三条分支代码未动；§5 列明的不得改用例（gov-lane-*、unknown-lane-*、direct-*、publish-happy-path、push-plan-source-main、gh-argv-whitelist）上下文行无增删。`.claude/skills/merge-to-main/SKILL.md` 只改第 7 步那一句，内容与新行为一致。

**4. 验收判别力：表里每一行都有对应用例，但对「真实 live 依赖」的集成无端到端用例——这正是一条阻塞缺陷的逃逸原因。** §5 各行映射到 `pod-summary-*` 用例（frontmatter 胜、P80 提交、自指优先/feat/最早、并行包排除、最早合并提交、frontmatter 严格、多包全/部分、200 截断、条数上限、单条截断、查找出错 fail-open、--title 覆盖、仅 chore），覆盖齐全。但所有投喂 `mergeRangeSubjects` 的用例都是**直接注入返回值**，绕过了 live 侧的「定位合并提交 → 取区间」；唯一测该定位的 `pod-summary-earliest-merge-commit`(release-pr.mjs:256 的 `pickEarliestMergeSha`) 只用**无后缀**的 `Merge <id> (merge-driver)` 行。于是 F1 的缺陷在 46 条全绿的掩盖下未被发现。

**5. 账本结项：符合设计 §3.7。** `ARQ-261206` 已 `status: closed`、`closed: 2026-12-12`、追加了结项注记，`debt-render.mjs` 已把它归位 `docs/debt/gov/_archive/2026/`、两个 INDEX 由 24→23（未结）/128→129（已结）自洽再生。一处小偏差：`closedBy` 填的是 `delivery/review/261212-gov-review-release-pr-title-summary/PROPOSAL.md`，而设计 §3.7 写「本批编号 `261212-gov-review-release-pr-title-summary`」（先例 ARQ-261026 用裸编号）。schema（`.claude/scripts/debt-ledger-shared.mjs` 的 `FM_ORDER` 无 `closedBy` 格式硬约束）接受、且路径更精确，故非阻塞（见 N-b）。

**6. `--dry-run` 目检未做能否被「真实区间复算」替代：方向可以，但现有实现不足以替代。** 实施记录对 PR #80（基线 `33b7f5ab` 到 `c57be9a2`）和 PR #67 做了临时脚本复算——方向正确（在真实区间上跑标题计算，等价于目检要核的 source-of-truth）。但两者覆盖不足：PR #80 的合并提交 `c9207a8c` **无后缀**（sha 定位能成功），PR #67 靠 frontmatter 命中（根本不走 sha 定位）。**没有任何一条真实区间复算走到「有 `human-approval-ref=…` 后缀的合并提交 + 无 frontmatter」这一路径**，而这恰是 F1 的失败面。故当前替代不成立；修 F1 时应补一条含后缀合并的真实区间复算（如 PR #75 / `261212-ops-alert-coverage`）才算有效替代。

### 阻塞问题

**F1（阻塞）· `pickEarliestMergeSha` 的正则用了 `$` 锚点，漏掉带 ` human-approval-ref=…` 后缀的真实合并提交，导致「提交 subject 回退」在一大类包上静默失效。**

- 位置：`.claude/scripts/release-pr.mjs:259`，`const m = /^([0-9a-f]{7,40})\s+Merge (\S+) \(merge-driver\)$/.exec(rows[i].trim());`。
- 机理：本仓经「升级闸 ESCALATE 人批放行」合并的包里，合并提交 subject 形如 `Merge <changeId> (merge-driver) human-approval-ref=<uuid>`。`extractChangeIds` 用的是**前缀**正则（`/^Merge (\S+) \(merge-driver\)/`，无 `$`），仍会抽到该编号；但 `pickEarliestMergeSha` 的 `$` 锚点要求行尾紧接 `(merge-driver)`，对带后缀的行不匹配 → 返回空 → 其调用方 `mergeRangeSubjects`（:605）抛 `no merge-driver commit found` → `lookupPodSummary`（:469）catch 后返回空 → 该包被判「无摘要」。若该包又无 frontmatter title，标题就落到兜底「未找到可读的改动摘要」，尽管合并区间里明明有可用的 feat/fix 提交。
- 真实复现（非推演）：对真实发布区间 `78734b21..696acd8d`（PR #75，`261212-ops-alert-coverage` 的随批发布端点）跑 live 的 `--first-parent --format="%H %s"`：`extractChangeIds` 得 `["261212-ops-alert-coverage"]`，而 `pickEarliestMergeSha("261212-ops-alert-coverage")` 返回**空**。该包 `plan.md` 无 frontmatter title、合并区间内有 `feat(deploy): 261212 告警闸扩接 engine-patch/alibl 两来源`——按设计应产出 `feat(deploy): 告警闸扩接 engine-patch/alibl 两来源`（去头后），实际会退成 `release(...): 1 个 Pod 合并（261212-ops-alert-coverage）——未找到可读的改动摘要`。这直接违背目标 1「读标题就知道改了什么」。
- 影响面：全仓已合并包中，缺 frontmatter title 且能靠提交 subject 回退的约 48 个里，约 38 个的合并提交带后缀、会被这条正则漏掉。即回退路径对「人批放行合并」这一常见类别系统性失效（PR #80 恰好是无后缀，故未暴露）。
- 要改：
  1. `pickEarliestMergeSha` 改为与 `extractChangeIds` 同口径的前缀匹配（去掉 `$`），或允许 `(merge-driver)` 后接空白/行尾（如 `/^([0-9a-f]{7,40})\s+Merge (\S+) \(merge-driver\)(?:\s|$)/`）。
  2. 在自检里增一条走 live 定位的用例：夹具的日志行带 `human-approval-ref=…` 后缀，断言 `pickEarliestMergeSha` 仍能取到；并把「单包只有类型化提交」的端到端用例改为经真实定位（而非直接注入 `mergeRangeSubjects`）跑一次。
  3. 补一条含后缀合并的真实区间复算（PR #75 / `261212-ops-alert-coverage`），作为 §5 末尾 dry-run 目检的有效替代，记进实施记录。

### 非阻塞问题

- **N-a（与 F1 修复配套）· dry-run 目检的替代要落在真实 live 路径上。** 现行「真实数据验证」只覆盖无后缀合并 + frontmatter 命中两例，未覆盖后缀合并真实路径；修 F1 时补上即闭环，单独不算独立阻塞。
- **N-b · `closedBy` 用路径而非裸编号。** 设计 §3.7 写「本批编号」，实现填了 PROPOSAL 路径。schema 不强制、渲染器接受、值更精确，结项有效；若要与先例一致可改裸编号，不影响本批判定。

### 判档

**常规流程 + 一项流程性条件加强（主线程代落地，写权不足）。** 依据 `gov-change.md`「条件加强」：主线程代落地属写权通道加强，已在上文记录事实依据；它不改变「`release-pr.mjs` 不在核心落点」的判定，故不新增 landing-verifier、无需新鲜 reviewer、无需完整普查。作者≠最终审者、契约/权限边界、机械合并检查均维持。

### 结论

范围与不得改动面无问题，账本结项有效，§5 用例覆盖齐全。但 F1 是一处会让人批放行合并的包静默丢失改动摘要的实现缺陷，直接伤到本批核心目标，且被「直接注入 substate」的夹具掩盖、未在 46 条自检里暴露。判 RED，不钉点；F1 修复（含两条自检补强与一条真实区间复算）后我复审。

verdict: RED

## 实现评审第一轮后的修正（主线程）

> 本段由主线程追加，记录按实现评审第一轮意见所做的修正。设计正文与前几轮评审段未改。

- **F1**：`pickEarliestMergeSha` 的匹配改为与 `extractChangeIds` 同口径的前缀匹配，合并提交说明带 ` human-approval-ref=…` 后缀时也能定位到。另把「定位合并提交并取其区间内提交说明」收成独立的纯函数 `findPodSubjects`，供自检直接调用。
- **自检补强**：`pod-summary-earliest-merge-commit` 增加带后缀的合并行；新增 `pod-summary-e2e-suffixed-merge`，合并行带后缀、包没有元数据标题，经真实的合并提交定位取到提交说明并产出标题。自检共 47 条，`{"selfCheck":"release-pr","pass":47,"fail":0,"total":47,"ok":true}`，退出码 0。
- **真实区间复算（替代 `--dry-run` 目检）**：PR #75 的区间 `78734b21..696acd8d`，任务包 `261212-ops-alert-coverage` 的合并提交说明带 `human-approval-ref=…` 后缀、包没有元数据标题，产出标题 `feat(deploy): 告警闸扩接 engine-patch/alibl 两来源`。PR #80 的区间 `33b7f5ab..c57be9a2` 复算结果不变，仍为 `feat(firmware): 首页温湿度/电量分钟级周期刷新 + SHTC3 CRC 与读后睡眠`。
- **N-b**：账本条目 `ARQ-261206` 的 `closedBy` 改为本批编号 `261212-gov-review-release-pr-title-summary`，与设计 §3.7 一致。

## 实现复审第二轮（architect-reviewer）

> 本段 append，不改设计正文与前几轮评审文字。评审基线：`main...HEAD`，HEAD=`7b8e40c7aaac217a8ac38b3b11d3719a6d4e99e4`、tree=`a95dc5a0c81d383af8a240fc4efbbed45a6157fa`。我亲跑 `node .claude/scripts/release-pr.mjs --self-check` 得 47/47、退出码 0；`node .claude/scripts/debt-doctor.mjs` 得 RED 零命中。以下均自读自跑亲核。

### 第一轮阻塞 F1 的核销

**F1 已核销（含独立复现）。**
- 正则修正：`.claude/scripts/release-pr.mjs` 的 `pickEarliestMergeSha` 已由 `…\(merge-driver\)$` 改为 `…\(merge-driver\)(?:\s|$)`，与 `extractChangeIds` 同前缀口径，带 ` human-approval-ref=…` 后缀的合并提交能定位。
- 收成纯函数：新增导出 `findPodSubjects(firstParentLog, changeId, rangeLog)`（定位合并提交 → 取区间提交说明），live 的 `mergeRangeSubjects` 改为委托它、`rangeLog` 由 live 侧注入；这样真实定位逻辑成可测纯函数。
- 自检补强：`pod-summary-earliest-merge-commit` 增加带后缀的合并行并断言取到该行；新增 `pod-summary-e2e-suffixed-merge`，经真实 `findPodSubjects` 走一遍（合并行带后缀、包无元数据标题），断言产出 `feat(deploy): 告警闸扩接 engine-patch/alibl 两来源`。
- 独立复现（不走作者夹具）：对真实 PR #75 区间 `78734b21..696acd8d` 用修正后的定位逻辑实跑——`pickEarliestMergeSha("261212-ops-alert-coverage")` 取到 `5b984f4a…`，其区间内 `feat(deploy): 261212 告警闸扩接 engine-patch/alibl 两来源` 被去头为 `告警闸扩接 engine-patch/alibl 两来源`，最终标题 = `feat(deploy): 告警闸扩接 engine-patch/alibl 两来源`，与修正前会落「未找到」形成对照。缺陷消除。

### 前一轮核对项在本轮的保持性

- **范围：** 三个提交共 6 文件，仍在 manifest 三路径 + 证据尾内；修正提交 `7b8e40c7` 只动 `release-pr.mjs`（scope）、`PROPOSAL.md`（证据尾）、`docs/debt/gov/_archive/2026/` 两件（scope）。无出界。
- **不得改动面：** 对 `main...HEAD` 全量 diff 复核，`+`/`-` 行仍不触及 `assertPushArgv`/`planPush`/`judgeGhArgs`/`runGh`/`pickBranchName`/`buildPrBody`/`planPrCreate`、`main()` 的 `--title` 解析、`publishFlow` 第 1–7 步、`derivePrTitle` 的 gov/直接/未识别分支，以及 §5 列明的不得改用例。本轮修正只动了定位函数与其测试，未回退任何前轮结论。

### 非阻塞项核销

- **N-b（closedBy 形式）：** 已改为裸编号 `closedBy: 261212-gov-review-release-pr-title-summary`，与设计 §3.7 及先例 ARQ-261026 一致；`debt-render` 再生后的归档索引「依据」列同为该编号，一致。

### `--dry-run` 目检替代的裁定

**成立。** 目检要核的是「脚本在真实仓库状态下算出的标题正确」。现在有两条独立覆盖：① 自检 `pod-summary-e2e-suffixed-merge` 经真实 `findPodSubjects` 走通带后缀合并的定位与产出；② 真实 PR #75 区间复算（我独立跑过）产出期望标题、且 PR #80 结果不变。二者合起来覆盖了 live 路径（读真实 `plan.md`、跑真实 `git log`、定位带后缀合并），比单次 `--dry-run` 更扎实，故可替代。

### 判档

**常规流程 + 一项流程性条件加强（主线程代落地，写权不足，事实见实现评审第一轮记录）；本轮无新增加强。** 作者≠最终审者维持（主线程写、我审），`release-pr.mjs` 不在核心落点，不触发 landing-verifier。

### 结论

F1 与两条非阻塞均已核销，范围与不得改动面维持，dry-run 替代成立。范围与实现均无遗留问题，判 GREEN。

verdict: GREEN
reviewedCommit: 7b8e40c7aaac217a8ac38b3b11d3719a6d4e99e4
reviewedTree: a95dc5a0c81d383af8a240fc4efbbed45a6157fa
