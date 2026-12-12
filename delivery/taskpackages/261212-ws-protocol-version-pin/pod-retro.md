# pod-retro · 261212-ws-protocol-version-pin

> 第一人称热记忆（planner 收尾相位；integrator closeout 之后、supervisor gate 之前）。只记过程体感，不复述也不承载 tokens / gates / rounds / verdict / test results —— 那些以 machine artifacts / pod-events / verifier-evidence 为权威。

## 这次顺到什么程度

这是少见的「一轮到底」包：intake、验收冻结、实现、scoped、final、集成收口，没有一次 fixer 回环、没有一次 escalation。原因我主观判断有三条：一是 plan.md 在 triage 期就被 architect 比例化 review 过，改哪个常量、删哪几行、哪行字面必须保绿（boot_auto_connect 的 `Settings settings("websocket", false);`）都写死了；二是这本质是「删除一条覆写路径 + 钉一个常量」的小diff，行为面窄；三是验收是源码结构锚，不依赖真机也不依赖 host 不可编的 TU。小包写清楚，工程量就真的小。

## 真正救场的那一步

起包第一件事查 `current/` 投影，发现它还指着上一个已 merged 的包（simulator-lvgl-version-gate）。`pod-events-append.mjs` 在没显式 `--change-id` 时会从 `current/taskpackage.json` 反推 changeId —— 也就是说，如果我按惯性先 append `pod-started`／`settings-presence`，这一整包的簿记会静默记到上一个包头上，事后再也理不清「谁在哪个包上做了什么」。⓪ 这一条差点被我当形式主义跳过，结果它是这个 Pod 里最值钱的一次检查。以后对任何复用的 worktree，起手先核 `current/`，别信它「上次是对的」。

## 两个别扭的点（下次想在 triage 侧就消掉）

1. **acceptance 的形态**。triage 起草时把 `acceptance[]` 写成了纯字符串（`"WPV-A1: ……；设计态红"`）。这对 downstream 是钝器：`mutation-check` 和 `acceptance-coverage` 都把整句当 id，于是 mutation 证据要逐字复述整句才匹配得上；而且没有 `kind` 就无法把「扫描器自检」这种套件级自检从「逐 AC 变异对象」里摘出来。我在 finalize 时把它们归一成 `{id, summary, kind?}` 对象、只给 A5 打 `kind:structural`，两个闸才顺畅。这是 planner 的 finalize 劳动，本可以在 triage 侧一次写对。

2. **新验收件「进不进 host runner」的时序错觉**。acceptance-author 的写面不含 `host_app/main/CMakeLists.txt`，所以红基线轮里新件**不在** host 全量套件里跑——它靠独立 wrapper（channel 1）单跑取证，而全量套件（channel 2）只用来确认「存量红底没动」。这俩通道各管各的，第一次看容易误以为「新件没跑＝漏了」。实际是：登记是 builder 的 FIRST ACTION，登记后才进全量。这层时序我写进了派单，但它是靠我记着，不是靠机制记着。

## 帮了忙 vs 帮了倒忙的规则

- 帮忙：`change-manifest-check` 对账面 → 我早先就把红基线 wrapper 补进了 `changeManifest`，收口时 7 个实现面文件全在册，闸一次过。要是漏了 wrapper 这一条，scoped 就红。
- 帮忙：mutation 证据由 builder 产出（他能改实现去做单点变异再还原），planner 只负责在 scoped 前把它写进 `taskpackage.mutationEvidence`。职责切得干净。
- 小别扭：integrator 想敲 `verify.mjs --help`，这脚本没有 help 分支，直接真跑了一次 scoped verify、顺手刷新了 `current/verdict.json`。无害（非承重投影），但属于「查个用法把活干了」的坑，脚本层面值得有个 `--help` 短路。

## 一个会「悬在半空」的收口义务

docs-sync 里 `docs/architecture.md` 四处（把 version 描述成设备存储参数）要改成「固件常量、不从存储读取」，但 integrator 的写面不含 `docs/architecture.md`，所以本包只产出了「同步方案」写进 docs-delta，真正改文档是指望主线程后续走文档追平通道；`.claude/skills/kidpal-nvs-ops/SKILL.md` 同理走 `/gov-change`；债务条目的 status 翻转也归主线程。这些「出 Pod 后由主线程直落」的事项如果没人盯，就容易在「包已 merge、债未销」的缝里静默遗留。我在回执里点给主线程了，但这是流程性风险，不是本 Pod 能闭合的。

## 人工纠偏体感

本 Pod 全程 human 只在 triage 期拍过一次板（写死为 1 并加告警／删配型 version 形参／v2v3 保留／不设真机轮），之后无人工介入。这符合「小包少请示」的预期——没有把已写明的东西再拿去问一遍。

## escalation

本 Pod 无 escalation 事件（无 agent-escalation / 无待裁 human-decision 阻塞）。过程仅一条 advisory friction（builder 为固件真编译取证超读了几个构建相关文件），已实时记账，非门。