# pod-retro · 261128-pfd-cloud-deduct（W1）

> 第一人称热记忆（planner 全程在场的主观体感）。**不复述机器件**：tokens / gates / rounds / verdict / 测试结果以其自身制品为准（`verifier-evidence/rounds/`、`review-packet.md`、`pod-events.jsonl`）。

## 这次顺在哪

- **1g 前置技术预评是这次最划算的一次派发**。它抓到的三件事没有一件能被 Census 或机械闸自动发现：① `display_schema._points_floor` 是来源门禁集合的**第二消费点**——只把 `points_confirm` 加进集合、不加分支，确认弹窗会永远不出现在设备上，而且日志前缀还是误导性的 `story_display_push`；② 第五个部署面 `workspace-main/AGENTS.md:250` 用单字「兑」，两轴 census 与 `grep redeem` 双双失明；③ `server/tests` 里一条未授权的冻结正锚 C-5。如果按原 plan 直接进 builder，①②大概率会以「功能死路 / live 反例」的形态在 W2 真机轮才暴露。
- **C-5 的路由是干净的**。没有自裁、没有「同型推断着办」，Pod 内直接 AskUserQuestion 把「改冻结断言、超出已批 D-14 三条」这个例外摊到 human 面前，拿到「同型授权、amend D-14 到 v1.2」后按 PROPOSAL 单一授权源落 amend + pin 重算。事后回看，这一步花的几分钟值回全部。
- **builder 的两处主动纠偏都成立**：`device_ui` 的平行负锚如果按字面加，会把确认环的合法内联写账钉反（它改成了 `deduct_points(` 计数 = 1 正锚）；`--command-id` 可选 vs 冻结验收的冲突也如实上报而不是闷头改测试。前者我复核后保留，后者我判为验收写点缺口。

## 卡点与别扭处

- **验收冻结与实现开工的时序缺口是我自己造成的**。我在派 acceptance-author 时没有把 plan「PDC-A5：缺 command_id 为 usage error」和 PDC-E7 的语义断言逐条列成核对清单，结果冻结验收漏了两条、builder 又照着「验收优先」把 `--command-id` 做成可选。**这是「plan 义务 → acceptance 断言」缺一张对照表**，不是任何子 agent 的过失：我是在 builder 交付后才补的 8b 核对，晚了一步，多花了 acceptance 补钉 + builder 最小修复两个来回。
- **共享工作树里两个角色并行改不同面，静区其实很窄**。acceptance-author 补钉时 builder 的未提交改动还在树里；这次没撞，但下一次遇到「验收补钉 + 实现修复」同窗，我应该在派单时就写清「谁 stage 哪些文件、谁不提交」，而不是靠事后提醒。
- **`verify.mjs` 没有 `--help`**，我又踩了一次（无参调用直接跑了一轮 scoped 闸，产出一条 non-bearing 的失败投影）。这条在 261124 的 retro 里已经写过一次，说明我读自己的 retro 不够。

## 帮倒忙的钩子 / 规则

- **`enforce-scope` 拦了 integrator 改里程碑 state**——拦得对（integrator 的写面本就不含 `delivery/milestones`），但代价是收口最后一步要回到主线程补。流程上没断，只是「收口制品齐 / 里程碑未动」这个中间态需要主线程接住；我把它当默认分工记录下来，不视为缺陷。
- **模型档位申报与落档不一致**：派单写了 `model: opus`（重头形态），dispatch-stamp 从 transcript 派生出的实际生效模型是另一档。这不影响本包结果，但「申报的档位」和「实际跑的档位」分叉会让后续按 retro 统计模型成本失真，值得在 loop-retro 面上看一眼。
- **`current/verdict.json` 这类 non-bearing 瞬时投影**反复以未跟踪脏文件出现。merge-driver 与前置升级闸已白名单接受，属正常再生面；但每次收尾都要解释一遍，说明这个投影的位置/生命周期还可以再收口。

## 人工纠偏体感

- **human 只出场两次，两次都改变了路径**：一次是最早「就在这个 pod 做，别新建」——直接短路了 launch 面「按需扩容」的评估分支；一次是 C-5 的「同型授权，amend D-14 到 v1.2」——把一条会卡住整个包的外部授权缺口在一次问答里闭合。两次都不是细节纠错，而是边界与例外。
- **子 agent 真正纠正我的是三次实跑**：architect 的 `_points_floor` 死路、acceptance-author 的负锚方向、builder 的 `--command-id` 冲突。三次共同点是**它们读了代码/跑了命令**，而我是凭 plan 文本推理。这条和 261124 的 retro 同一主题，说明「派单模板里要写死『以实读/实跑为准』」还没沉淀成条文。

## escalation themes（cross-reference pod-events by eventId）

- `623c4f61`（settings-presence）：extension-session 起步申报，`basis=launch-card`。例行。
- `8bf5d4be`（human-decision）：C-5 同型授权，本包唯一一次 human 裁决，在 1g 后、builder 前。
- dispatch-stamp 三条（architect 1g / acceptance-author 两轮 / builder 两轮 / integrator）：按 dispatch-id 归因；architect 那条的生效模型与派单申报档不一致，已记入「帮倒忙」。
- `9c27108b`（pod-closed，integrator）：收口相位闭合事件。
- 无 agent-escalation / 无 blocked 往返 / 无 fixer 轮——本包从 scoped r1 到 final r2 一次通过。

## 下次改进（自用，不立条目）

1. **Step 8b 的核对前移到 acceptance 冻结当下**：做一张「plan exitCriteria / PDC 组 → acceptance 断言 → 测试文件」三列对照表，缺一列就不进 builder。这次的两个缺口都会在表上暴露。
2. **派单模板加一句「验收优先于 plan」的判据顺序**，并要求子 agent 遇冲突时回执上报而不是各自解释——builder 这次做对了，但正确做法应写成默认。
3. **共享工作树的 stage 纪律**：多角色同窗时，派单写明「提交责任人 + 允许 stage 的路径」。
4. **读自己的上一包 retro**：`verify.mjs` 无 `--help` 这类已知坑，进包前扫一眼上包 retro 的「帮倒忙」节。