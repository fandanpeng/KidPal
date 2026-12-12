---
changeId: 261212-oneshot-wrapper-machine-marker
title: 一次性回合包装的机器指令显式标记（TECH-261026 方案 A）
rigor: lite
riskTier: medium
sourceType: arch-review
reviewed-by: architect（/triage-change 分流审，2026-12-12；human 同日确认 ②单包 Lite / medium）
date: 2026-12-12
---

# 261212-oneshot-wrapper-machine-marker · plan.md（lite · 技术语义权威）

## 0. 分流裁决记录（/triage-change，2026-12-12）

- **五档 = ② 单包 Lite；riskTier = medium**。rationale 摘要：单切片、单归属——改动只落在 `server/gateway/front/front_app.py` 的两处消息拼装（`:601-602` 整理回合、`:2101-2102` 引导回合），不改任何函数签名；被改函数的生产调用点各只有一处（`_organize_and_archive` 在 `:689`、`_story_guide_round` 在 `:2072`，文本搜索所得）；无悬而未决的契约或人工决策（human 已选方案 A）；无迁移与删数；预计一轮 verifier/fixer 可收。不判 ⓪ 档 0 nano：本变更的目的需要新行为验收断言承载（机器指令与孩子原话可机械区分、标记不进入面向孩子的输出），且既有冻结断言钉着旧文字，必须由 acceptance-author 重锚。不升 Full：不触 `core.*`、不跨系统、不触安全轴、不涉迁移或删数。riskTier 不取 low：有运行时行为变化，且「标记让两个回合的产出质量退化」的风险真实存在（2026-10-24 修正案 R2 那次线上才暴露的回退）。
- **新机制 spike 前置问：未命中，非新机制批**。本变更不引入新子系统、不集成新外部依赖、不做数据迁移，只是改一条既有消息里的文字，由既有管线（OpenClaw、honcho 插件、deriver）照常消费。
- **lite 判注（快路径资格）：host 验收可闭环**。`front_app` 可离线装载，两个回合的 LLM 调用都可被既有测试用桩替换，server pytest 可完成全部验收内循环；不涉及固件与设备编译，lite 快路径适用。
- **范围约束：本包只改代码和验收，不清理已入库数据**。删除既有过程性结论属于数据删除，且是主线程的运维动作，不在本包。
- **逃生门（architect-reviewer 四分类，2026-12-12）：契约面 `NO_CONTRACT_CHANGE`**。`docs/contracts/**` 对现有包装文字零命中；契约只钉「请求携 `user=<device_id>`」，本变更保留该字段与语义不动。**规格面不属于五值枚举**：实现落地后 `docs/architecture.md:431` / `:432` / `:446` 与 `docs/requirements.md:637` 四处对现状的描述会过时，须另起批次同步——架构面走 `/arch-change` 主路径，需求面走 `/requirement-change` 档 1；dev-loop 包对这两份文档无写权，不得并入本包。
- **human 2026-12-12 四项裁决**（原话「第四点，我觉先做A」；AskUserQuestion 逐项确认）：① 按「单包 Lite」起包；② 加写侧防护——模型把标记抄进回复时，在播报或存入故事之前去掉；③ 代码先落，架构文档与需求文档的同步另起一批；④ 上一轮记账提交合到本地 main（与本包无关，已执行）。
- **本 plan 是 architect 审过的 reviewed plan，planner 只读消费、改需留痕**；§3/§4 可视作 Step 1g 前置技术预评的等价产出（留痕 = frontmatter 的 reviewed-by 行）。builder/fixer 发现 changeManifest 不够 → 经 planner 带根因假设走扩单通道回评 architect。

## 1. 建什么

front 的两条一次性 LLM 回合（忠实整理、卡壳引导）把机器写的指令与孩子原话拼成一条
user 消息。这条消息以孩子（owner）身份进入 Honcho 记忆库后，deriver 会把指令抽成
「孩子要求把这段话整理成文章」这类孩子从未说过的过程性结论。本包给消息里的机器
指令部分加显式标记，让机器部分与孩子部分可机械区分，并期望 deriver 不再把指令
当成孩子的话语。

方向权威：human 2026-12-12「第四点，我觉先做A」。来源条目：
`docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`（`docs/debt/` 即原 ARQ 账本改名后的家，本条出自架构评审批 `261025-spec-reconciliation-memory-writing-scope` 的可行性核实，故 `sourceType` 取 `arch-review`）。总流 = `delivery/workstreams/tech-debt-reduction/task_plan.md` W3 项 12；包归属 workstream = `device-memory-overhaul`。

## 2. 方案

1. `server/gateway/front/front_app.py` 两处包装加标记，共用一个模块级常量
   `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"`：
   - 整理回合（现 `:601-602`）：首行「孩子讲的内容：」与素材不动，末行改为
     「【设备自动指令，不是孩子说的话】请按指令把这段话忠实整理成一篇。」
   - 引导回合（现 `:2101-2102`）：首行「孩子到目前为止讲的内容：」与素材不动，末行改为
     「【设备自动指令，不是孩子说的话】孩子停顿了，请按指令给一句轻声引导。」
   - 指令句原文不改、仍留在 user 消息末尾（2026-10-24 修正案 R2：request 级
     system 指令线上不被跟随，指令必须留在 user 消息里）。
   - 标记插在「素材之后、指令句之前」，**只加不挪**：首行标签保持为消息开头，两份历史语料测试对「孩子到目前为止讲的内容」做的子串匹配不受影响。
2. 标记不得进入面向孩子的输出：引导播报文本与归档故事标题、正文都不含标记字面
   （模型在回复里抄写标记时，写侧剥离或拒绝；具体做法由前置技术预评定）。
3. 不变项：两条回合仍携 `user=<device_id>`，落同一设备 session 键族；部署声明
   `server/deploy/261022-openclaw-honcho-plugin/honcho-plugin-declaration.json` 零改动；
   不恢复任何整条丢弃机制；回灌脚本零改动。

**标记文字的约束**：不得含 `User: ` 或 `Assistant: ` 字面——回灌脚本
`server/deploy/honcho/backfill/backfill_honcho.py:178` 用正则 `(?<=\s)(User|Assistant): `
切分内嵌回合，将来的历史语料回灌会把带这类字面的消息切错；也不应与该脚本
`:171-174` 的 `_WRAPPER_MARKERS` 两个协议标签相同。推荐文本两条都满足。

## 3. 影响面

- 实现：`server/gateway/front/front_app.py`（两处消息拼装，以及第 2 点的回复防护）。
- 验收：重锚 `server/acceptance/test_261022_memory_isolation.acceptance.py`
  （常量 `:459-462` 与三处逐字相等断言 `:923-932` / `:954-961` / `:1007-1014`，architect 2026-12-12 实读；
  保持逐字相等的强度，不降成「包含标记」；常量字面写在测试里，不从 `front_app` 导入；
  降级路径部分 `:962-982` 不动）；新增
  `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py`。
- 零改动必须保持绿：`server/acceptance/test_261022_honcho_backfill.acceptance.py`、
  `server/deploy/honcho/backfill/test_backfill_honcho_unit.py`（两处是手写的历史语料样本，
  「历史照记」的语义要求解析器继续原样接受旧包装，不随线上包装变化），以及
  `test_record_cancel_lifecycle.acceptance.py`、`test_record_front_polish.acceptance.py`、
  `test_story_organize_fence.acceptance.py`、`test_session_channel_resident.acceptance.py`、
  `server/tests/test_story_cancel_lifecycle_units.py`（都只做桩替换，不检查消息内容）。
- 文档过时面（随包 docs-delta 申报，同步归后续独立批次，本包不写）：
  `docs/architecture.md:431` / `:432`（逐字引用了旧包装文字）、`:446`（残余第四条：处置状态与已漂移的行号）、
  `docs/requirements.md:637`（「已知残余」一句）。`docs/architecture.md:199` 只是指针、不需改；
  `docs/requirements.md:954` 是版本记录行（只追加不改写）、不需改。先例 = `261024-oneshot-user-uniformity`：实现包列举过时的规格面，后续规格面批次同步。

## 4. 验收要点

1. 机械可区分：出站 user 消息 = 常量头 + 素材逐字 + 常量尾；标记只在尾段、恰出现一次。
2. 标记与指令句同行且在其前；指令句不出现在尾段以外（排除「只在消息最后补一行标记」的表面修复）。
3. 素材含标记字面或整句指令时，切分规则仍成立。
4. 桩回复含标记字面时，引导播报文本与归档故事的标题、正文都不含标记字面。
5. 桩回复正常时，整理仍成功归档，标题正文与桩回复一致，消费链不变。
6. 指令仍在 user 消息内；payload 仍带 `user=<device_id>`（由重锚后保留的既有断言覆盖）。

离线测试用桩 LLM，只能证明指令句还在、位置还在、消费链没变；整理与引导的产出质量只能线上验证。

## 5. live 验证（成效只认线上抽检，非 blocking 本包合并，归主线程部署轮）

1. 部署前取基线：在 ECS 上只读查询记忆库，取 owner 侧过程性结论的现存条数与最新一条的时间（10-26 实测 6 条，当时共 404 条，当前未知）。查询通道 = `docker exec honcho-database-1 psql` 只读 SELECT，查 messages 与 documents 表。
2. 部署后做 3 到 5 例真机记录会话，其中至少一次出现卡壳引导；核对整理与引导的产出质量（故事仍是「首行标题 + 正文分段」、忠实、无聊天腔、无标记字面；引导语不超过 20 字、无标记字面）。**这一项不过即按产出退化处理，直接回滚。**
3. 确认带标记的一次性回合消息入库至少 5 条（整理回合至少 3 条）。
4. 确认 deriver 处理过这些消息，且至少产生 1 条关于孩子内容的结论（正向对照——只看「没有新增过程性结论」不够，deriver 没跑也会得到同样结果）。
5. 判定：样本量与正向对照都满足的前提下，来源为带标记消息的新增过程性结论为 0 条即通过；有即不通过；观察窗 7 天内样本或正向对照不足则「无法下结论」，交 human 决定延长观察还是接受风险。
6. 回滚 = 把 `front_app.py` 还原到上一个提交并重新部署、重启 front；不涉及 Honcho、插件或镜像；已入库的带标记消息不需清理（它们是真实对话数据，标签内容如实）。
7. 通过后由主线程把证据追加回 debt 条目并结项；不通过则回 human 在剩余路径里选（运营面定期清理或向上游提报；方案 B 已排除）。

## 6. 已知风险与未决点（architect findings）

- **方案 A 可能无效**（human 已知情）：deriver 是语言模型，标记只是提高它正确归因的概率，没有机械保证；§5 的判定标准区分「通过」「不通过」「无法下结论」三种结果。
- **历史存量不会因本包消失**：基线里的过程性结论仍占画像窗口，也可能经 `honcho_search_conclusions` 被检索召回；是否清理由 human 另行决定，属主线程运维轮。
- **产出质量只能线上验证**：真机质量核对是 live 验证的第一道门。
- **已接受的残余**：孩子在原话里复述标记字面的情形无法从机制上解决——机械切分不受影响，但 deriver 仍可能被误导。
- **方法说明**：判档时调用方数量用文本搜索得到，没有用图工具的入度追踪；结论离阈值很远，不影响判档。
