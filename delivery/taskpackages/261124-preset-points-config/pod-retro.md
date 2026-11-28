# pod-retro · 261124-preset-points-config

> 第一人称热记忆（planner 全程在场的主观体感）。**不复述机器件**：tokens / gates / rounds / verdict / test results 以其自身制品为准（`verifier-evidence/rounds/r1–r3.json`、`review-packet.md`、`pod-events.jsonl`）。

## 这次顺在哪

- **launch 面预检拦住了我一次**。`/build-feature <changeId>` 的五件预检查出 board 条目与启动卡都缺，逼我先走 launch-prep 再进 intake。要按我的惯性直接开干，board 就没有 worktreePath、merge-driver 定位不到，收尾时才发现就要回补一轮。这个预检是文面路由不是机械闸，但它确实有效。
- **Step 1f「拆包快照保鲜核验」是本包最划算的一步**。我逐条对磁盘核了 106 个行号锚（13 个承重结构锚 + 89 个授权行 + 14 个声明面/代码锚），零漂移。这件事看着像形式劳动，但它让我在派单时能给出**精确到行**的授权边界与「不得碰」清单，后面 builder 与 acceptance-author 一次都没越界、也没来问「这行能不能改」。相比之下 261128 批我几次靠 agent 自陈吃过亏。
- **实证 scope-map 写权矩阵**（用 `enforce-scope.mjs` 的同一 glob 语义跑，而不是读 glob 猜）非常值。它一次告出两件事：17 件零孤儿、以及「4 件 `server/tests/*_units.py` 承载冻结期望值但 builder 机械可写」。后者我如果靠读 scope-map 的 deny 列表推断，很可能就漏了——`**/acceptance/**` 看着像覆盖了所有冻结件，实际不覆盖 units。
- **acceptance-author 与 builder 两次纠正上游**，两次都对，而且都是靠实跑而不是靠论证。这是我这个包最大的收获，见下面「人工纠偏体感」与「下次改进」。

## 卡点与别扭处

- **我自己制造的两次返工**。第一次：转录 acceptance-author 回执里的 acceptance 条目时，把它分节写的 C4、C5 合并成了一条 `PPC-C4C5`，闸自然找不到这个 id，白拦一轮。第二次：把 `--help` 当查询旗标传给 `verify.mjs`，触发了一次无参全闸跑（还跑了 firmware-build 这种重闸）。两件事同源——**我在「以为无害的机械动作」上不核实**。`verify.mjs` 没有 `--help`，查调用面应该读源码或读 planner.md 的 `[SCOPED/FINAL]` 条文。运气好那次没带 `--evidence-mode=round`，没发布 fact、没消耗 round 序数；要是消耗了，后面就得跳号或补轮。
- **`acceptance[]` 的 id 与冻结件 coverage marker 的对应关系没有机械前置检查**。`acceptance-coverage-check` 是 finalize 之后才跑得到的，而 acceptance 条目是 acceptance-author 写、我代落，中间没有任何一步会提醒我「你合并了两个 id」。我落盘后立刻跑了一次才发现。这条检查应该前移成 finalize 的即时后置动作（我已经这么做了，但那是自觉，不是闸）。
- **`mutation-check` 的判据我是撞红之后才去读源码搞清的**。它要求「每个 functional acceptance id 各一条带敏感信号的记录」，而 id 是**整条 prose**（脚本明写有意不提短 id）。我派单时只说了「六处敏感点」，builder 老老实实交了 8 条覆盖 9 个 id，然后闸红。**这是我的派单缺口，不是 builder 的过失**——但代价是它多跑了一轮。
- **PPC-D 这条 live-manual 条目放进 `acceptance[]` 是 triage 期的设计瑕疵**。它在结构上不可能有离线变异证据，而 `mutation-check` 的豁免通道（`kind:'structural'` / `suiteGate:true`）又都是**误标**。最后靠翻 `261104-k4` 的先例才确定「live 层条目不进 acceptance[]，只以 coverage marker + exitCriteria 承载」。这个先例我是临时找到的，不是哪里写着的——**`live-manual` 层的验收条目该放哪，应该有条文**。

## 帮倒忙的钩子 / 规则

- **VS Code 扩展形态的三件缺席**这次没咬到我，但代价是「board 状态全靠我自觉」。我在收尾相位手工跑了 `portfolio-reconcile`，也手工会跑 `supervisor-gate-check`。启动卡里写了降级面、`settings-presence` 也记了，流程上没断——但这是**靠记得**，不是靠机制。261117 的 retro 写过同一条，这次仍是同一条，说明它没被消化成机制。
- **`journal-append.mjs` 与 `pod-events-append.mjs` 的重叠让我记重了一条 friction**。post-cutoff 下 `journal-append` 的 friction 会自动重定向到 `pod-events.jsonl`，我不知道，又调了一次 `pod-events-append`，于是同一件事两条记录（`9ccaeae3` 与 `4daccefc`）。pod-events 是 append-only、不覆盖既有行，所以两条都留着了。**教训：post-cutoff 下 friction 只调 `journal-append` 一次。**
- **`taskpackage-required-check.mjs` / `acceptance-coverage-check.mjs` / `mutation-check.mjs` 的位置参数必须是 `taskpackage.json` 路径**，传 `--change-id` 会报一个很容易误读成「包不存在」的错（`TaskPackage file does not exist`，路径显示成 `--change-id`）。我这个包踩了两次。planner.md 只写了 `taskpackage-required-check` 的无参形态，另外两个脚本同族但没写。
- **`git ls-files --eol` 与 `od -c | grep '\\r'` 打架过一次**，我差点以为 WSL 脚本是 CRLF 要去做 `/tmp` LF 副本（那样反而会让脚本里的 `cd "$(dirname "$0")"` 指错目录、构建直接失败）。`git ls-files --eol` 报 `w/lf` 才是权威；我那个 grep 数出来的 3 是因为单引号里的 `\r` 被当成正则匹配到了字母 r。**自己的核查脚本也要核。**

## 人工纠偏体感

- **human 这次没有介入纠正我**，但两次介入定义了边界：一次是触点① 授权改 12 件已 merged 冻结验收（我在呈报时把「不适用 tighten-only 窗口」「三条假绿陷阱须复证判别力而不是看用例绿」两件事讲明了，human 选的是带这些前提的选项）；一次是更早的「就用 pod-m2 开发」，它让我直接复用空闲树、不去评估建新树。261117 的 retro 写过「human 有明确指令时，launch 面 skill 的『按需新建』分支应当先被指令短路」——这次我照做了，开局就核树在不在、board 有没有冲突，没铺开再收。
- **真正纠正我的是两个子 agent**，这值得单说：
  - **acceptance-author 拒绝执行 plan.md §4.2 C5**。plan 要求把「余额 83、激活礼物 50、兑 40 拒」改成兑 100。它没照做，理由是删掉目标门后 `40 ≤ 83` 会兑换成功从而转红（判别力在），而改成 100 会被余额门 `83 < 100` 兜住而恒绿（判别力静默丢失）。我复核后判它成立——**reviewed plan 的这一行如果照做，会亲手制造一个本包最该防的假绿**。我随后要求它把理由写成代码现场的就地注释，因为裁定只活在回执与 notes 里的话，下一次出厂值换代的人会「顺手」改回 100。
  - **builder 推翻了我给它的变异判据**。我把 Step 1g 的「回执必须带 target dict」直接当成 PPC-B4 的变异点写进派单，它实测单删那一行 **B4 仍然绿**——重放的重执行被同值 no-op 吸收了。也就是说 Step 1g 点名的「本包最容易静默出货的缺陷」，在冻结验收里一根机械牙都没有。**如果我当时接受了它「改用两处联立变异」的交差方式，`mutation-check` 会绿，缺陷照旧无牙。**

## escalation themes（cross-reference pod-events by eventId）

- `44f03342`（settings-presence）：扩展形态起步申报，`declaredForm=extension-session`、`basis=launch-card`。例行，非异常。
- `ac2ac3ad`（human-decision）：触点① 授权，本包唯一一次 human 出场，在起包前。
- `9ccaeae3` + `4daccefc`（friction，重复记账）：PPC-E8 三处与机械现实不符（`--upsert` 是 review-lane 专用 / INDEX 已有本包行 / spine anchors 已回填）。同一条记了两遍，见上「帮倒忙」。
- `3ed9d23e` → `4a6dcc86`（agent-escalation → resolved）：`acceptance-coverage` 拦红三条 id。这是本包唯一一次走 ESCALATION-BRIDGE，category 记 `ambiguous-acceptance`，严重度 low，当轮闭合。
- `f59ce2de`（friction / degraded）：我误传 `--help` 给 `verify.mjs` 触发无参全闸跑。
- **主题一：「自陈与实跑不一致」这个族在本包被反向使用了三次**——不是我抓子 agent 的自陈，而是子 agent 的实跑抓了上游（plan、Step 1g、我的派单）的推理。前几批这个族一直是我单向核验下游，这次下游核验了上游。**说明「实跑优先于推理」这条纪律要写进派单模板，而不只是写进 planner 的核验习惯。**
- **主题二：写权面与语义边界失配**。这个包撞上两次：4 件 `server/tests/*_units.py` 承载冻结期望值但 builder 可写（已登记 `GOV-261129-frozen-expectations-outside-acceptance-glob`）；mutation 证据的执行者与落盘者分离（builder 跑、planner 代落，因为 builder 无 `delivery/taskpackages/**` 写权）。261117 的 retro 也记过同族（CMake 注册写权缺口）。**三次同族，够立案了。**

## 下次改进（一句话清单）

1. **派单里写「某缺陷应当被某条验收抓住」时，必须要求执行者实跑该单点变异并回报**；单点变异不转红 = 验收缺陷，要补判别面，不许改用联立变异把记录凑绿。
2. **转录子 agent 回执的结构化条目时，逐条核对 id 与其在冻结件里的 marker 一一对应**，不按回执分节合并；`acceptance-coverage-check` 前移为 finalize 的即时后置动作。
3. **`mutation-check` 的判据要写进 acceptance-author 与 builder 的派单模板**：每个 functional id 各一条敏感记录、id 是整条 prose、live-manual 层条目不进 `acceptance[]`。
4. **不给任何脚本传试探性旗标**。查调用面读源码或读 reference 条文。
5. **post-cutoff 下 friction 只调 `journal-append.mjs` 一次**，不再叠 `pod-events-append.mjs`。
6. **三个 `*-check.mjs` 的位置参数是 `taskpackage.json` 路径**，这条该进 planner.md 的同族先例注记（现在只写了 `taskpackage-required-check` 一个）。
7. **live-manual 层验收条目的归属需要条文**（先例是 `261104-k4` 的 K4G-L1，但那是靠翻出来的，不是查出来的）——建议出 Pod 后交 loop-retro 与 `GOV-261129` 一并议。
