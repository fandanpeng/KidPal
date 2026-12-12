# pod-retro · 261212-oneshot-wrapper-machine-marker

- 日期：2026-12-12
- 包：`261212-oneshot-wrapper-machine-marker`（② 单包 Lite / medium / arch-review；TECH-261026 方案 A）
- 标签：第一人称热记忆（planner 全程在场的主观感受，不是事实源；机器事实见 verifier-evidence / pod-events / closeout 制品）

## 过程体感

1. **立包质量很高，起包很轻**。triage 交来的任务书把验收种子、写完侧防护的裁决、文档另批的边界都钉好了，我这边基本只做了保鲜核验、投影刷新、brief 生成与方向核对。唯一让我停下来想了一下的是 workstream roadmap 没有本包条目——按纪律不能在派单里引用不存在的节锚，于是用 plan §1/§4 做等效效果段锚并在 taskpackage notes 留了注记。下次这类自建包不妨在立包时顺手补 roadmap 条目，省得每个消费方各自解释。
2. **这一轮真正的卡点是验收覆盖门，而且它抓到的是真问题**。scoped 第一轮红在 acceptance-coverage：OMM-A6 的断言实际由重锚后的既有用例承载，OMM-A7 是套件级回归门，但两者都没有 coverage 标记。我第一反应是「让 acceptance-author 补标记」，再读闸的实现才意识到 A7 的正确形态是 TaskPackage 里的 `suiteGate: true` 显式豁免，而不是在某个文件里写一行没有真实断言支撑的标记。这个区分值得记住：**「承载文件的标记」和「套件级豁免」是两件事，前者要真断言，后者要显式声明**。
3. **修这一处时我没有派 fixer，而是回到 acceptance-author**。因为红在冻结验收的缺口，不在实现。事后看这是对的：fixer 的根因枚举里虽然有 acceptance-gap，但让 fixer 去改冻结件只会破坏「验收归 acceptance-author」的边界。体会是：verifier 红先分清「实现缺陷 / 验收缺口 / 环境」，再决定派谁；这一步想清楚比急着开修更省时间。
4. **A4 的「剥离还是拒绝」在冻结时被 acceptance-author 主动举了出来**，我很满意这个动作。plan 原文写了「剥离或拒绝」的弹性，但 human 原话是「去掉」，且如果取「拒绝」，「归档故事的标题、正文不含标记」这条断言会变成空转。我拿 human 原文回核后确认了 strip 语义，并要求「去掉标记但内容不可丢」的收紧断言。这类弹性的收敛就应该发生在冻结相位，而不是等 verifier 用红来逼问。
5. **integrator 的终验比预期重**。lite 包我以为宿主验收跑完就差不多了，结果 final 相位真跑了固件编译（工具链在当地可用），多花了几分钟；好在全绿，没有把 server-only 包拖成假红。它也顺手发现固件构建重生成 `sdkconfig` 的漂移并还原了，这个自觉值得肯定。
6. **settings 形态我是按 unknown 申报的**。启动卡把交互式与 headless 两种命令行并列列出、会话标识行没有回填，我在会话里也拿不到可靠判据；按「不得猜测」的纪律记了 unknown，收尾的 supervisor 闸与 board 动作就按手工路径走。申报档本身没有造成任何流程变化，但确实让我在收尾时多确认了一遍「哪些是扩展形态会缺席的自动动作」。

## 升级主题

本轮没有 `agent-escalation` 事件：唯一一次红在 loop 内由 acceptance-author 重钉解决，未升级到 human，也未派 fixer。合并门结果与人工触点在收尾相位处理，另行留痕。

## 下次改进

1. 立包时若包归属某 workstream，顺手补该 workstream roadmap 的本包条目，避免派发侧引用不存在的节锚。
2. acceptance-author 冻结件交付前，最好自己先跑一遍 `acceptance-coverage-check.mjs`——它比 verifier 早一轮发现覆盖缺口。
3. triage 阶段对明显的「套件级回归」验收项直接落 `suiteGate: true` 对象形态，而不是先写成字符串再在 verifier 红后补声明。
4. 继续把「剥离类写侧防护」的语义在 plan 里写成单值（strip / reject 二选一），别留「或」——留弹性就要在冻结时显式收敛并留痕。