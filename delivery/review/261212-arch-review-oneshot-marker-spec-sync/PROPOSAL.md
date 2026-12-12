# PROPOSAL · 261212-oneshot-marker-spec-sync（架构面）

> **状态：DRAFT v0.2 · 2026-12-12 · Track B 主路径，待 architect-reviewer 一次独立评审**
> **流程口径（以 spine facePlan 的记录为准）**：human 2026-12-12 裁「简化」——本 PROPOSAL 起草完成后只做一次 architect-reviewer 独立评审，通过即由主线程按方案落地并跑文字检查；盖 FROZEN、landing-verifier、retro 三步经 human 明示跳过（授权方 = human，仅本次有效）。该裁定是在起草过程中记入 spine 的，本件 v0.2 据此对齐：Status 不再写「待 human 盖 FROZEN」，§5 原由 landing-verifier 执行的一项标为跳过，§12 行的依据列按变更记录纪律写明跳过的步骤与授权方。下文头部的 packet-binding、结构字段硬条款两行是模板的结构字段，原样保留；landing-manifest 围栏块已在场。
> **承载来源**：跨面登记文件 `delivery/intake/261212-oneshot-marker-spec-sync.md`（spine，即触面不少于两面的变更入口记录；本件是它 facePlan 第 2 项「架构面」的落点）。需求面为其第 1 项，已定稿为 `docs/requirements.md` v1.75 frozen（2026-12-12），本批以它为语义输入、逐字不回改。语义权威 = human 2026-12-12 原话「现在开始同步文档」，以及同日更早的「第四点，我觉先做A」「代码先落，文档另起一批」；立项确认 = AskUserQuestion「确认，开始同步」，确认的口径是「修复已上线、效果待线上验证」，不写成已彻底解决。
> **review 轨**：Track B 主路径。轻路径判据①（零语义变化）不满足——实例表逐字引用的消息形态要换代，并新增一项已部署机制的描述（回复侧剥除被模型抄回的标记），残余第四条的处置状态也要改写；判据③（不触契约）满足；判据④（不触 §1.2 / §2.2 / §2.3 / §5.x 视图结构 / §9）满足。Track A 段不触发：方向已由 human 裁定，无方案分叉，无人声明红队。最终判档归 architect-reviewer，只升不降。
> **packet-binding（FROZEN 生效）**：packet-id = 本 `PROPOSAL.md` §2 改法集（T1–T5）+ §5 验证集。packet = FROZEN PROPOSAL + landing-manifest + architect-landing-summary。
> **landing-lane**：`packet-bound`。落地恒归主线程；本起草只写本 PROPOSAL，没有改 `docs/architecture.md` 或任何其他仓内文件。
> **触契约四分类初判**（权威枚举 = `.claude/rules/contracts.md`）：`NO_CONTRACT_CHANGE`——`docs/contracts/**` 没有包装文字，也不承载这条消息的形态；该消息只由 front 发给大模型服务 OpenClaw，不下发设备，端云数据格式零改动。本批不携带契约包三节。最终分类归 architect-reviewer。
> **riskTier**：low-medium（纯文档面，只改一份文件，零实现、零部署、零数据、零契约；不取 low 是因为本批写下的观察窗与判据是部署轮判定成效时直接照读的口径，写错会导致问题被过早宣告闭合）。
> **review profile**：架构面（`docs/architecture.md`）；G1 指令根 / G2 角色流程定义 / G3 强制执行层零触，契约面零触，决策记录与术语表零触。
> **结构字段硬条款**：landing-manifest 围栏块与 packet-id 行是 PROPOSAL 结构字段：**GREEN 结论前必须在场**（最终期限 FROZEN；围栏块置 Status 头部块下方固定位，一行一个目标路径）；判官随 GREEN 结论核对、缺项打回，主线程标 FROZEN 前再人工复核。

```landing-manifest
docs/architecture.md
```

> **落盘目录注记（与派发路径的机械偏离）**：派发指定的目录是 `delivery/review/261212-oneshot-marker-spec-sync/`，其中没有写槽所需的目录名记号；architect 在评审记录面的可写范围只覆盖带 `arch-review` 或 `gov-review` 记号的目录（`.claude/scope-map.json` 的 architect 一节）。因此本件落在合规目录 `delivery/review/261212-arch-review-oneshot-marker-spec-sync/`，与同类先例 `261025-arch-review-spec-reconciliation-memory-writing-scope` 的处理相同。changeId 仍是 spine 的 `261212-oneshot-marker-spec-sync`；请主线程回填 spine 的架构面冻结记录时按合规目录记。

---

## 判档自评（轻 / 主）

| 轻路径判据（SSOT = `.claude/references/arch-change.md`「轻路径判据」） | 判定 | 依据 |
|---|---|---|
| ① 零语义变化 | **不满足** | 实例表两行逐字引用的消息形态换代（并入机器标记）；新增「回复侧剥除被抄回的标记」这项已部署机制的描述；残余第四条由「另行立项」改写为「已部署、待验证」 |
| ② 改动性质限于错字 / 排版 / 澄清 / 润色 / 锚行 / 指针 | **不满足** | 含机制描述与处置状态的改写，不是措辞级改动；T3 与 T4 才属于指针刷新 |
| ③ 不触 `docs/contracts/**` | 满足 | 四分类 `NO_CONTRACT_CHANGE`（依据见 §0） |
| ④ 不触 §1.2 / §2.2 / §2.3 / §5.x 视图结构 / §9 演进路线 | 满足 | 改动只落在头部定名行的版本指针、§6.7 与 §12 |

**自评 = 主路径**（判据①决定性不满足），与 spine facePlan 的预判一致。本批不引入新机制：不新增子系统、外部依赖或数据迁移，只把已合并并部署的实现同步进文档。

## 0. 想实现的效果与差距

**目标效果一句话**：`docs/architecture.md` §6.7「记忆写入范围与画像」对两条设备流程回合（卡壳引导、忠实整理）的描述，与 2026-12-12 已部署的实现一致——消息里的机器指令带显式标记，回复侧会把被模型抄回的标记去掉；同时如实写出这件事的状态：机制修复已落代码并部署，成效还没有经过线上验证，残余在验证通过之前仍未闭合。

**现状差距**（起草期实读，行号为当前磁盘行号）：

1. 实例枚举表第 1、2 行（`docs/architecture.md:431` / `:432`）仍逐字引用不带标记的旧包装文字。这两行自己声明「以实测为准、不按设计意图推定」，而现行代码的消息形态已经变了。
2. 残余第四条（`:446`）仍写「当前处理 = 运营面定期清理；机制修复另行立项」，与实际不符：修复已经合并（PR #78，origin/main `9133b777c554543504ee43d8947622a2bf4d1636`）并于 2026-12-12 11:44 部署。该条引用的代码行号 `front_app.py:409-410` / `:848-849` 也已漂移到无关位置。
3. 残余第五、六条（`:447` / `:448`）引用的行号 `:853-857` / `:1246-1250` / `:324-334` 同样漂移；语义仍然成立，只需要把引用改成函数名。
4. 文档头部定名行（`:7`）的需求版本指针仍是 v1.74 frozen、2026-12-11，而需求文档已是 v1.75 frozen、2026-12-12。
5. §12 变更记录还没有本批的行，下游无法判定架构面已定稿。

**契约面零动作（依据）**：契约面定义的是端云数据格式（笔顺 JSON / display 响应块 / 课表 MD 结构 / shim API）。本批描述的 user 消息由 front 网关拼装后发给 OpenClaw，不经过端云通道、不下发设备；`docs/contracts/interface-contract.md` 对这段包装文字零引用，只在 `start_recording` 一行以指针方式提到「卡壳轻引导与收尾忠实整理机制权威 = arch §5.2 场景④」，指针目标不变。因此不携带契约包三节。

**非目标（本批不做）**：

- 不改 `docs/requirements.md`（v1.75 已 frozen，只作语义输入）；不改 `docs/decisions/ADR.md`（ADR-016 决策②只以「残余逐行申报于 arch §6.7」作指针，决策本体不涉及包装文字）；不改 `docs/glossary.md`。
- 不改任何实现面文件、不部署、不碰 live 数据；不判定方案 A 的线上成效，不结项 debt 条目 `TECH-261026`（观察期结束后的回写归主线程部署轮，另起小批）。
- 不改运维清理流程 `.claude/skills/kidpal-honcho-memory-cleanup/`（它已于 2026-12-12 由 human 指示建立，本批只在文档里指向它）。
- 不修 §12 表与需求文档 §9 里既有的行合并缺陷（见 §6 留根与 OQ-3）。

## 2. 问题、根因与改法（T1…T5）

**总根因（一次说清）**：实现包 `261212-oneshot-wrapper-machine-marker` 落地时，按 human「代码先落，文档另起一批」的裁决只改代码，并把自己的文档过时面登记在该包的 `docs-delta.md` 里；架构文档里逐字引用消息文字的位置和登记处置状态的残余条目因此停留在修复前的口径。逐字引用的消息文字和具体行号都会随实现漂移，这是本批把行号引用改为函数名的原因。

### T1 · 实例枚举表第 1、2 行的包装文字换代

**问题**：§6.7 实例枚举表第 1 行（卡壳引导回合）与第 2 行（忠实整理回合）的「触发 / 承载」一列逐字引用了不带标记的旧消息文字，与现行代码不符；第 1 行第 4 列的「包装指令部分的派生残余见（四）」也没有反映出指令句现在带机器标记。

**证据**（起草期实读）：

- 代码现行形态：`server/gateway/front/front_app.py` 模块级常量 `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"`。引导回合的消息在函数 `_story_guide_round` 内拼装，形态为「孩子到目前为止讲的内容：」加孩子已讲内容，空一行后是标记与指令句「孩子停顿了，请按指令给一句轻声引导。」，两者同行；整理回合的消息在函数 `_organize_and_archive` 内拼装，形态为「孩子讲的内容：」加素材，空一行后是标记与指令句「请按指令把这段话忠实整理成一篇。」。两处指令句原文和位置（user 消息末尾）都没有变，消息仍携 `user=<device_id>`。
- 冻结验收件逐字钉着这一形态：`server/acceptance/test_261022_memory_isolation.acceptance.py` 的常量 `K3_ONESHOT_MACHINE_MARKER` 与 `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py` 的常量 `OMM_MARKER`，字面与模块常量相同。
- 线上部署事实：`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/live-evidence.md`「部署」一节记载 2026-12-12 11:44 铺放该文件并重启 front，线上文件与部署源 md5 一致。
- 现文旧文字在 `docs/architecture.md` 中各出现一次：`grep -cF '孩子到目前为止讲的内容'` = 1、`grep -cF '孩子讲的内容：'` = 1。

**根因**：表格逐字引用了会随实现变化的消息文字；实现落地时文档按裁决另批同步，于是出现过时窗口。

**改法**：两行都只改「触发 / 承载」一列里逐字引用的包装文字（并入标记），其余各列不动；第 1 行第 4 列把「包装指令部分」改为「指令句前带机器标记」，让读者知道该部分的处置状态已变、去向仍是残余（四）。替换以整行为单位，落地时用下面给出的整行原文定位。

第 1 行原文（整行）：

```markdown
| 1 | 卡壳引导回合 | front 一次性 LLM（`_openclaw_chat_once`；user 消息 = 恒定包装「孩子到目前为止讲的内容：…\n\n孩子停顿了，请按指令给一句轻声引导。」；携 `user=<device_id>`） | **入库、照常参与记忆**（孩子原话照记；包装指令部分的派生残余见（四））；模型回复落库、只产 agent 侧结论（见（二））；读侧画像照常注入（见（一）） |
```

第 1 行替换后（整行）：

```markdown
| 1 | 卡壳引导回合 | front 一次性 LLM（`_openclaw_chat_once`；user 消息 = 恒定包装「孩子到目前为止讲的内容：…\n\n【设备自动指令，不是孩子说的话】孩子停顿了，请按指令给一句轻声引导。」；携 `user=<device_id>`） | **入库、照常参与记忆**（孩子原话照记；指令句前带机器标记，该部分的派生残余与处置状态见（四））；模型回复落库、只产 agent 侧结论（见（二））；读侧画像照常注入（见（一）） |
```

第 2 行原文（整行）：

```markdown
| 2 | 忠实整理回合 | 同上（恒定包装「孩子讲的内容：…\n\n请按指令把这段话忠实整理成一篇。」；携 `user=<device_id>`） | **入库**：孩子原话照记；整理产物 = 小伴生成的回复产物，留存于记忆存储但不据以形成关于孩子的结论；读侧仍注入孩子画像——整理回合可能被画像「带跑」（忠实性质量风险，真机抽检 3–5 例）；同一段内容先进引导、再进整理 = 两遍入库（见（三）） |
```

第 2 行替换后（整行）：

```markdown
| 2 | 忠实整理回合 | 同上（恒定包装「孩子讲的内容：…\n\n【设备自动指令，不是孩子说的话】请按指令把这段话忠实整理成一篇。」；携 `user=<device_id>`） | **入库**：孩子原话照记；整理产物 = 小伴生成的回复产物，留存于记忆存储但不据以形成关于孩子的结论；读侧仍注入孩子画像——整理回合可能被画像「带跑」（忠实性质量风险，真机抽检 3–5 例）；同一段内容先进引导、再进整理 = 两遍入库（见（三）） |
```

为什么这样改：表格的职责是「实例枚举与实测归属」，所以只把其中逐字引用的消息形态换成现行形态，机制解释与处置状态集中写在残余（四）一处，不在表格里重复。

目标文件：`docs/architecture.md`（改）

### T2 · 残余第四条改写：机制修复已部署、成效待线上验证

**问题**：残余第四条仍把处置状态写成「运营面定期清理；机制修复另行立项」，与实现已合并并部署的事实不符；已部署的两项机制（指令句前的机器标记、回复侧剥除被抄回的标记）在架构文档里没有任何记载；它引用的代码行号已经漂移到无关位置。

**证据**（起草期实读）：

- 需求面 v1.75 的「已知残余」句（`docs/requirements.md:637`）把标记的具体形态与成效判定口径指向架构文档 §6.7，并规定口径为「机制修复已落地并部署；成效尚未经线上验证，观察期确认之前该残余仍未闭合；存量已清理一次，清理流程作兜底」。在架构面落地之前，需求文档的状态行（`:8`）明确记着两处「暂不一致」。
- 实现与部署：`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/plan.md` §2（方案）与 `live-evidence.md`（2026-12-12 11:44 部署；存量清理）。
- 回复侧剥除：`front_app.py` 的函数 `_strip_oneshot_machine_marker`，在 `_organize_and_archive` 内于切分标题与正文之前调用，在 `_story_guide_round` 内于截断与播报之前调用；处理方式是去掉标记字面、保留其余内容。
- 观察窗与判据：`plan.md` §5（3–5 例真机记录会话、带标记消息入库数量、deriver 正向对照、新增过程性结论为 0 才通过、样本不足则无法下结论）；`live-evidence.md`「成效判定」一节（观察窗自 2026-12-12 11:44 起约 7 天，截止约 2026-12-19）。
- 存量：`docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md` 2026-12-12 追加段（清理前存量 37 条，先导出备份再删除）。
- 行号漂移实读：`front_app.py:409-410` 现在位于 `_openclaw_chat_once` 函数内，`:848-849` 位于另一个无关函数内，都不再是消息拼装处。
- spine 的 OQ-2 已裁：「回复侧剥除被抄回的标记」写进架构文档，由 architect 起草、architect-reviewer 审。

**根因**：与总根因相同——实现先行、文档另批；该条又把处置状态写成了「另行立项」这种会随进度过期的说法。

**改法**：整条替换为下面给出的新文本。新文本依次写六件事：① 结构性成因未变（user 消息仍是一条、仍以 user 角色入库、deriver 仍按角色扇出），所以验证通过之前残余仍然成立；② 已落地的机制修复与配套的回复侧防护；③ 成效未经线上验证，以及观察窗和判定判据；④ 存量清理与兜底手段；⑤ 后续动作（通过才闭合并结项，不通过则回滚或改道）；⑥ 问题记录的去向。代码位置一律用函数名，不再用行号。

残余第四条原文（整行）：

```markdown
- （四）**包装指令被抽成过程性结论**——设备流程回合的 user 消息 = 孩子原话 + 机器写的整理 / 引导指令混合（`server/gateway/front/front_app.py:409-410` / `:848-849` 恒定包装），deriver 按 role 而非 authorship 扇出，指令部分会被抽成「孩子要求整理成文」一类过程性结论（live 实证 owner 侧 6 条，位于最近 100 条窗口第 35–69 位）。当前处理 = 运营面定期清理；机制修复另行立项（候选路径四条：改包装形态 / deriver 提示词补丁 / 运营清理 / 上游提报；依据 = `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`）。
```

残余第四条替换后（整行）：

```markdown
- （四）**包装指令被抽成过程性结论（机制修复已部署，成效待线上验证）**——结构性成因未变：设备流程回合的 user 消息仍是孩子原话与机器写的整理 / 引导指令拼成的**一条**消息，以 user 角色入库（拼装在 `server/gateway/front/front_app.py` 的 `_organize_and_archive`〔整理回合〕与 `_story_guide_round`〔引导回合〕两个函数内；指令句仍在 user 消息末尾，消息仍携 `user=<device_id>`），而 deriver 按 role 而非 authorship 扇出——所以在下述修复经线上验证通过之前，指令部分**仍可能**被抽成「孩子要求整理成文」一类过程性结论（此前的 live 实证：2026-10-26 实测 owner 侧 6 条，2026-12-12 清理前增长到 37 条）。**已落地的机制修复**（实现包 `261212-oneshot-wrapper-machine-marker`，2026-12-12 合并并部署）：机器写的指令句之前加了显式标记「【设备自动指令，不是孩子说的话】」，标记紧贴指令句、与之同行，使机器指令与孩子原话在消息内可以机械区分；首行标签与孩子原话素材不动。配套的回复侧防护由同一文件的 `_strip_oneshot_machine_marker` 承担：模型若把标记字面抄进回复，front 在引导语播报之前、在整理产物切分标题与正文之前，先把标记字面去掉、保留其余内容——标记不进入面向孩子的输出，也不写进归档的故事。**成效尚未经线上验证**：deriver 是语言模型，标记只是提高它正确归因的概率，没有机械保证；验证通过之前，本条按未闭合的残余记录。观察窗约 7 天，自 2026-12-12 部署起算，至约 2026-12-19；判定归主线程部署轮，判据如下。样本取足：3–5 例真机记录会话，其中至少一次出现卡壳引导；带标记的一次性回合消息入库不少于 5 条，其中整理回合不少于 3 条。产出质量没有退化：故事仍是首行标题加正文分段，引导语与故事正文都不含标记字面；出现退化即回滚。正向对照成立：deriver 对这些消息产出了至少 1 条关于孩子内容的结论，用来排除「deriver 没有运行所以没有新增」造成的假通过。在以上前提都满足时，新增的过程性结论为 0 条才算通过；计数看全库，不限于来源为带标记消息的结论——消息库里还有不带标记的历史一次性回合消息（2026-12-12 实测 80 条，承载孩子原话、不作删除），仍可能派生同类结论。样本或正向对照不足则无法下结论，交 human 决定延长观察还是接受风险。**存量与兜底**：清理前存量的过程性结论 37 条已于 2026-12-12 删除，删除前已导出备份；观察期内若再现，按固化的运维清理流程 `.claude/skills/kidpal-honcho-memory-cleanup` 处置——这是兜底，不是根治。**后续动作**：验证通过后，本条才改写为已闭合，并结项 debt 条目 `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`；验证不通过则回滚该实现或改走其余修复路径，两份规格文档同步改写。
```

为什么这样改：

- 对「不写成已彻底解决」的口径：标题括注和「成效尚未经线上验证」一段把状态钉在「已部署、未验证、按未闭合记录」，与需求面 v1.75「观察期确认之前该残余仍未闭合」逐点对应。
- 对「结构性事实必须保留」：首句明确写「仍是……一条消息」「以 user 角色入库」「deriver 按 role 而非 authorship 扇出」，读者不会误以为标记已经消除了成因。
- 对分工边界：观察窗长度、样本数量与通过条件属于「怎么判定这项机制是否奏效」，是机制层面的判定办法，需求面已明确把它指向本节，所以写在这里；产品层面的需求表述与阈值语义仍归需求文档，本条不重复需求面的措辞。
- 对备份：只写「删除前已导出备份」，不写可恢复——删除接口的标记删除只是过渡态，服务随后会物理清除这些行，恢复路径没有验证过（`live-evidence.md` 2026-12-12 12:05 一段的更正）。
- 对「计数看全库」一句：依据是 spine 的 OQ-6（库里仍有约 80 条不带标记的历史一次性回合消息，判读时不应只看带标记的来源）。这一句比实现包 `plan.md` §5 的原判据更严，是否写入见 OQ-1。

目标文件：`docs/architecture.md`（改）

### T3 · 残余第五、六条的代码位置引用改为函数名

**问题**：残余第五条引用的 `front_app.py:853-857` / `:1246-1250` 与第六条引用的 `front_app.py:324-334` 已漂移，按行号读过去不再是所说的代码；两条的语义本身仍然成立。

**证据**（起草期实读 `server/gateway/front/front_app.py`）：

- 第五条所说的「取不到设备身份时不携 `user`」：整理回合在 `_organize_and_archive` 内按设备身份条件传参；引导回合在 `_story_guide_round` 内同样条件传参，并在身份缺席时写日志 `oneshot_user=absent`；另一处同名日志在 `_story_finish_session` 内。
- 第六条所说的「取第一条携 device-id 头的会话腿」：函数 `_legs_device_id`，其函数文档逐字写着「多腿兜底归属申报残余：映射缺席退 `_alert_legs` 时取第一条腿——单设备 MVP 成立（决策 22）；多设备将来会错归属，不在本包解」。
- spine 的 OQ-1 已裁：第五、六条的行号刷新纳入本批，语义不动。

**根因**：行号引用随代码增删漂移；函数名在本批范围内更稳定。

**改法**：两条各只替换括注内的位置引用，其余文字一字不动。

残余第五条原文（整行）：

```markdown
- （五）**缺席 `device_id` 时的降级**——一次性回合取不到设备身份时不携 `user`（`front_app.py:853-857` / `:1246-1250`，日志 `oneshot_user=absent`），OpenClaw 回落「每请求随机 session + 调用方自携带历史」（ADR-015 ③）；插件采集与注入仍全局生效——**降级的是会话连续性，不是记忆排除**。
```

残余第五条替换后（整行）：

```markdown
- （五）**缺席 `device_id` 时的降级**——一次性回合取不到设备身份时不携 `user`（`front_app.py` 的 `_organize_and_archive` 与 `_story_guide_round` 两处条件传参；日志 `oneshot_user=absent` 见 `_story_guide_round` 与 `_story_finish_session`），OpenClaw 回落「每请求随机 session + 调用方自携带历史」（ADR-015 ③）；插件采集与注入仍全局生效——**降级的是会话连续性，不是记忆排除**。
```

残余第六条原文（整行）：

```markdown
- （六）**多腿归属单设备 MVP 口径**——设备身份取第一条携 device-id 头的会话腿（`front_app.py:324-334`）；单设备 MVP 成立；多设备时按第一条腿归属会出错，多设备身份体系立项时解。
```

残余第六条替换后（整行）：

```markdown
- （六）**多腿归属单设备 MVP 口径**——设备身份取第一条携 device-id 头的会话腿（`_legs_device_id`，函数文档逐字申报该残余）；单设备 MVP 成立；多设备时按第一条腿归属会出错，多设备身份体系立项时解。
```

目标文件：`docs/architecture.md`（改）

### T4 · 头部定名行的需求版本指针 v1.74 → v1.75

**问题**：`docs/architecture.md:7` 的定名行仍写需求为 v1.74 frozen、2026-12-11，而需求文档当前状态是 v1.75 frozen、2026-12-12（`docs/requirements.md:7` / `:8`）。派发说明称该指针在「第 8 行」，实读在第 7 行。

**证据**：起草期实测 `grep -c 'v1.74 frozen' docs/architecture.md` = 1（仅第 7 行）；`grep -c 'v1.75' docs/architecture.md` = 0。

**根因**：指针刷新，流程要求。

**改法**：只替换第 7 行括注内的版本与日期，该行其余文字不动。

定名行内的原文片段：

```markdown
requirements.md，v1.74 frozen，2026-12-11）
```

替换后：

```markdown
requirements.md，v1.75 frozen，2026-12-12）
```

目标文件：`docs/architecture.md`（改）

### T5 · §12 变更记录追加本批的行

**问题**：架构面「已定稿」的消费判据是 §12 变更记录里有对应 changeId 的行在场；本批不落这一行，下游就无法判定架构面已同步。

**证据**：`docs/architecture.md:568` 的纪律写明「本文件每次改动都在下表追加一行（新行在上，倒序）……changeId 即定稿标记」。起草期实测 `grep -cF '261212-oneshot-marker-spec-sync' docs/architecture.md` = 0。

**根因**：流程要求，非缺陷。

**改法**：在表头分隔行之后、现有首行之前插入一行。changeId 沿用 spine 的编号（见 OQ-2），改动面列写本批五处改动，依据列写本 PROPOSAL 的路径、需求 v1.75 与实现、debt、spine 的出处，并按变更记录节的纪律写明跳过的流程步骤与授权方。

插入位置锚（现表头下第一行的行首，用来定位，本身不改动）：

```markdown
| 261211-deploy-observability-batch（架构文档同步） | 2026-12-12 | 头部定名行需求 frozen 指针 v1.73→v1.74
```

插入（新行，置于表头分隔行与上一行之间）：

```markdown
| 261212-oneshot-marker-spec-sync | 2026-12-12 | 头部定名行需求 frozen 指针 v1.74→v1.75 / §6.7（实例枚举表第 1、2 行逐字引用的包装文字更新为带机器标记的现行形态；残余与未闭合申报第四条改写——机制修复已部署、成效待线上验证、观察窗与判据、存量清理与兜底、后续动作；第五、六条已漂移的代码行号引用改为函数名，语义不动）/ §12 本行 | delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md（需求面 v1.75 frozen〔2026-12-12〕为语义输入、逐字不回改；契约面零动作〔NO_CONTRACT_CHANGE〕；实现依据 = dev-loop 包 `261212-oneshot-wrapper-machine-marker` 的 plan.md §5 与 live-evidence.md；debt 依据 = `TECH-261026`〔观察期内不结项〕；spine = delivery/intake/261212-oneshot-marker-spec-sync.md）；**跳过的流程步骤与授权方**：走 `/arch-change`，经一次 architect-reviewer 独立评审；盖 FROZEN、landing-verifier、retro 三步经 human 2026-12-12 明示跳过，仅本次有效（human 裁「简化」，记录在 spine facePlan） |
```

落地注意：§12 表在 2026-12-12 的一次同步中出过行合并事故（见 §6 留根第一条）。插入时必须保证新行独占一行、行尾换行在场，且原来的首行仍以 `| 261211-deploy-observability-batch（架构文档同步） |` 起行；§5 第 12、13 两条断言专门核对这一点。

目标文件：`docs/architecture.md`（改）

## 3. 影响面 sweep 分类（ARQ-096 义务，UNCLASSIFIED=0）

| 面 | 文件 | 类别 | 说明 |
|---|---|---|---|
| 架构 spec | `docs/architecture.md` | 改（T1–T5） | 头部定名行版本指针 / §6.7 五处 / §12 一行；§1.2、§2.2、§2.3、§5.x 视图结构、§9 零触 |
| 需求 spec | `docs/requirements.md` | 零触 | v1.75 frozen，只作语义输入 |
| 契约面 | `docs/contracts/**` | 零触 | 四分类 `NO_CONTRACT_CHANGE` |
| 决策记录 / 术语表 | `docs/decisions/ADR.md`、`docs/glossary.md` | 核后不动 | ADR-016 决策②只以指针提到 arch §6.7；本批没有引入新术语 |
| 治理面 | `.claude/**`、`AGENTS.md`、`CLAUDE.md`、`docs/DEV-GOVERNANCE.md` | 零触 | 运维清理流程只被指向，不被修改 |
| 实现面 | `server/**`、`firmware/**` | 零触（只读取证） | 引用代码只作证据 |
| 部署 / 数据 | `server/deploy/**`、ECS | 零触 | 不判定成效、不清理数据 |
| debt 账本 | `docs/debt/**` | 零触 | `TECH-261026` 只被指向；条目正文里仍写着旧行号（`:409-410` / `:848-849`），该文件是追加式记录，结项时的回写再处理 |
| 证据 / 登记 | `delivery/intake/261212-oneshot-marker-spec-sync.md`、评审目录 | 主线程回填 | spine 的架构面冻结记录与状态由主线程回填，不在本 PROPOSAL 的落地范围 |

**逐点核对「核后不动」的邻接面**（供评审查牵连面，均为起草期实读）：

- `docs/architecture.md:199`（§5.1.2 front 网关行）以指针方式写「包装指令与模型回复的残余见该节残余申报」，指针目标仍是 §6.7 残余申报，不需改。
- `docs/architecture.md:441`（残余申报块的引导句）与 `:452`（记忆身份段末句「身份无法确定时的降级见残余（五）」）、`:454`（画像边界来源门「见（一）（二）」）都是按编号的引用，本批不改条目编号，引用仍有效。
- §5.2 场景④ 描述记录会话的链路，不逐字引用包装文字；回复侧剥除属于 front 消费回复的细节，集中写在残余（四），不在场景④重复。
- 需求文档中「运营面定期清理」「机制修复另行立项」两处旧措辞出现在 v1.75 的版本行里（对旧状态的转述，追加式历史记录），不回改。

**复扫 census（2026-12-12 起草期实测）**：旧包装文字的尾部片段在 `docs/architecture.md` 中各出现 1 次（`\n\n请按指令把这段话忠实整理成一篇。` 与 `\n\n孩子停顿了，请按指令给一句轻声引导。`）；旧状态措辞「运营面定期清理」「机制修复另行立项」各 1 次（均在 `:446`）；漂移行号 `409-410`、`848-849`、`853-857`、`1246-1250`、`324-334` 各 1 次。这些片段都只有一种写法，没有词形变体。落地后的预期值见 §5 第 4–9 条。

**未实测项**（不写断言）：本批不新增任何 live 实测。新文本中的线上数字全部转引自已落盘的证据，起草期已逐条回读原处核对：37 条与备份（debt 条目 2026-12-12 段、`live-evidence.md` 清理两节）、80 条不带标记的历史消息与观察窗截止日（`live-evidence.md`）、样本数量与通过条件（`plan.md` §5）、2026-10-26 的 6 条（debt 条目证据 3）。

## 4. human 取舍点（OQ）

**OQ-1（architect-reviewer 审，必要时升 human）：成效判据里是否写入「计数看全库」一句**

- (a) **写入（推荐）**：即 T2 现文。理由：需求面把成效判定口径指向架构文档 §6.7，而 spine 的 OQ-6 已提示库里还有约 80 条不带标记的历史一次性回合消息、可能继续派生同类结论；只数「来源为带标记消息的结论」会把这类新增漏掉，得到偏松的通过。
- (b) 不写入，判据保持实现包 `plan.md` §5 的原话，OQ-6 留给部署轮判读时采用。理由：spine 把 OQ-6 登记为「提示」，不是对判据的修订；写入等于本批收紧了通过条件。

**OQ-2（主线程确认即可）：§12 行的 changeId 用哪一个编号**

- (a) **spine 编号 `261212-oneshot-marker-spec-sync`（推荐）**：与跨面先例 `261025-spec-reconciliation-memory-writing-scope` 一致，需求面 §9 的 v1.75 行引用的也是这个编号，两份文档可对读。
- (b) 评审目录编号 `261212-arch-review-oneshot-marker-spec-sync`：与只涉架构面的批次（如 `261125-arch-review-preset-points-config`）一致，便于与评审目录、批次索引同名。

**OQ-3（human 或主线程裁）：§12 表既有的行合并缺陷是否随本批修复**

- (a) **不并入，另起一次勘误（推荐）**：缺陷不在本批意图内，并入会让本批的范围从「同步标记」扩到「修表」。
- (b) 并入本批，追加一个改法条目同时修复架构文档 §12 与需求文档 §9 两处。

## 5. 验证集（landing 前机械前置 + landing 后核验）

**基线与预期的来源**：改前基线 = 2026-12-12 起草期在现行工作树实跑（分支 `dev/pod-m2`，HEAD `7c1e29965f7713b503d169a3e6f684092259a22f`）；改后预期 = 起草期用装配器把七条编辑施加到仓外副本后实跑得到，不是推算。装配命令：在仓根执行 `node .claude/scripts/assemble-edits.mjs <仓外编辑清单.json> <仓外输出根>`（需要环境变量 `CLAUDE_PROJECT_DIR` 指向仓根），结果为 ok、一条目标文件、七条编辑全部命中，文件行数 584 → 585，sha256 由 `0191f15a…` 变为 `1ba57861…`，行尾保持 CRLF（CR 字节 584 → 585，裸 LF 为 0）。落地期实跑若与预期有字节差异，以落地实跑为准覆写本节并在 §7 留痕。

**landing 前（pre-commit）**：

1. `node .claude/scripts/spec-anchor-check.mjs` —— 预期 `ok: true`、`errors: []`（基线实跑：ok true / errors [] / storyCount 20 / archSectionCount 48 / anchorLines 44 / designIdCount 78）。本批不改任何小节编号与锚。
2. `node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md` —— 预期无格式错，锚并集恰为 `docs/architecture.md` 一个成员，与 manifest 相等。
3. `node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md --phase draft` —— 预期全部「原文」块在现行 `docs/architecture.md` 中逐字命中、missing 为空。
4. `git status --porcelain docs/requirements.md docs/contracts docs/decisions docs/glossary.md server` —— 预期输出为空（需求面、契约面、决策记录、术语表、实现面零触）。

**landing 后（post-commit；每条都同时给出正向与负向，避免空通过）**：

5. 旧包装文字清零：`grep -cF '\n\n请按指令把这段话忠实整理成一篇。' docs/architecture.md` 与 `grep -cF '\n\n孩子停顿了，请按指令给一句轻声引导。' docs/architecture.md` —— 基线各为 1，预期各为 **0**。
6. 新包装文字到位：`grep -cF '【设备自动指令，不是孩子说的话】' docs/architecture.md` —— 基线 0，预期 **3**（实例表第 1、2 行各一、残余第四条一）；`grep -cF '【设备自动指令，不是孩子说的话】请按指令把这段话忠实整理成一篇。' docs/architecture.md` 与 `grep -cF '【设备自动指令，不是孩子说的话】孩子停顿了，请按指令给一句轻声引导。' docs/architecture.md` —— 预期各为 **1**（标记确实紧贴指令句、与之同行）。
7. 版本指针：`grep -c 'v1.74 frozen' docs/architecture.md` —— 基线 1，预期 **0**；`sed -n '7p' docs/architecture.md | grep -c 'requirements.md，v1.75 frozen，2026-12-12）'` —— 预期 **1**。
8. 旧状态措辞清零、新状态到位：`grep -cF '运营面定期清理' docs/architecture.md` 与 `grep -cF '机制修复另行立项' docs/architecture.md` —— 基线各 1，预期各为 **0**；`grep -cF '成效尚未经线上验证' docs/architecture.md`、`grep -cF 'kidpal-honcho-memory-cleanup' docs/architecture.md`、`grep -cF '2026-12-19' docs/architecture.md` —— 基线各 0，预期各为 **1**。
9. 漂移行号清零、函数名到位：`grep -cF` 对 `409-410`、`848-849`、`853-857`、`1246-1250`、`324-334` 五个片段 —— 基线各 1，预期各为 **0**；按行计数的函数名命中 `_organize_and_archive` 与 `_story_guide_round` 各 **2**、`_story_finish_session` **2**、`_strip_oneshot_machine_marker` **1**、`_legs_device_id` **1**（基线依次为 0、0、1、0、0）。
10. 函数名在代码中真实存在（防止文档指向不存在的函数）：`grep -cE '^(async )?def (_organize_and_archive|_story_guide_round|_strip_oneshot_machine_marker|_legs_device_id|_story_finish_session)\(' server/gateway/front/front_app.py` —— 预期 **5**（基线实跑 5；本批不改代码，落地后应不变）。
11. 变更记录行在场且在行首：`grep -c '^| 261212-oneshot-marker-spec-sync | 2026-12-12 |' docs/architecture.md` —— 基线 0，预期 **1**。
12. 插入没有吞掉既有行：`wc -l < docs/architecture.md` —— 基线 584，预期 **585**；`grep -c '^| 261211-deploy-observability-batch（架构文档同步） | 2026-12-12 |' docs/architecture.md` —— 预期 **1**（新行插在它之前，它仍独占一行并保持行首）；`tr -dc '\r' < docs/architecture.md | wc -c` —— 预期 **585**（与行数一致，行尾保持 CRLF；与上一条构成两个独立信号）。
13. 与需求面口径一致：`grep -cF '兜底、不是根治' docs/requirements.md` —— 预期 **2**（v1.75 原文，不改）；`grep -cF '兜底，不是根治' docs/architecture.md` —— 预期 **1**；`grep -cF '按未闭合的残余记录' docs/architecture.md` —— 预期 **1**。
14. `node .claude/scripts/spec-anchor-check.mjs` 落地后复跑 —— 预期 `ok: true`、`errors: []`。
15. `node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md --phase landing` —— 预期「替换后 / 插入」块在落地后的 `docs/architecture.md` 中逐字全部命中。
16. `node .claude/scripts/landing-fidelity-check.mjs`（全量）—— 原由 landing-verifier 执行；本批该步经 human 2026-12-12 明示跳过（记录在 spine facePlan），不作为本批的通过条件。

**时点归属**：第 1–4 条在提交前；第 5–15 条在提交后，由主线程作为文字检查执行。改稿轮只复跑被改动条目涉及的项；提交前与落地后各全量复跑一次。

## 6. 留根清单

- **方案 A 的线上成效判定**：归主线程部署轮，观察窗至约 2026-12-19；通过后另起小批把需求面「成效待验证」改为「已验证」、把残余第四条改写为已闭合、结项 `TECH-261026`；不通过则回滚或改道（spine facePlan 第 6 项已登记）。
- **变更记录表的行合并缺陷（本批不修，建议另起勘误）**：`docs/architecture.md` §12 中 `261128-arch-review-points-freeform-deduct` 这一行的行首两个单元格与换行，在 2026-12-12 的一次文档同步提交（`880965ee`）中丢失，该行内容被接到了上一行 `261211-deploy-observability-batch（架构文档同步）` 的行尾；`docs/requirements.md` §9 的 v1.73 行有同型缺陷（提交 `32adb759`）。后果是「changeId 行在场」这一消费判据对这两个批次按行首匹配时查不到。两次事故都是在表首插入新行时发生的，所以本批 §5 第 11、12 条专门核对插入结果。
- **`TECH-261026` 条目正文里的旧行号**：条目的 `source` 字段与证据 1 仍写 `front_app.py:409-410` / `:848-849`。该文件是追加式记录，本批不改；结项回写时补一句现行位置。
- **回复侧剥除的作用范围**：剥除只作用于 front 对回复的消费（引导播报、归档故事）。如果模型把标记抄进回复，写入记忆库的那条模型回复本身是否带着标记字面，起草期没有做线上核实；影响面小（模型回复只产生 agent 侧结论，见残余（二）），本批不把这一点写进文档，留待部署轮观察。
- **跳步与合并闸的关系（提请主线程留意）**：合并前的升级闸按「定稿方案、评审通过、核验结论」三件凭据放行；本批盖 FROZEN 与 landing-verifier 两步经 human 跳过后，这两件凭据不会产生，闸很可能拦截并交人处理。这属于 human 已知并接受的流程例外，如何过闸由主线程与 human 决定，本 PROPOSAL 不替它设计通道。
- **需求面 OQ-3（spine 已登记）**：`docs/requirements.md:639` 可行性行仍写「AC5 的记忆归属与类级边界待架构面定形」，表述已过时，不并入本批。
- **评审目录与 changeId 双轨**：评审目录带 `arch-review` 记号（可写范围的机械要求），changeId 沿 spine 编号（路由要求）；主线程回填 spine 的架构面冻结记录时按合规目录记，批次索引里的编号取舍见 OQ-2。
- **自律件**：本件落盘后即跑 `--preflight`、`--cite-check --phase draft`、`spec-anchor-check`；§2 的「原文」块由引文对账脚本逐字核对，「替换后 / 插入」块另与仓外装配副本逐块比对。

## 7. 评审记录

（判官 append-only 区；待 architect-reviewer 四查 + 判档。主线程不预判结论。）

---

### 评审轮次 R1 · architect-reviewer 独立评审（2026-12-12，简化路径：本次即落地前唯一把关）

verdict: GREEN

判档复核：主路径成立——判据①零语义变化不满足（消息形态换代 + 新增已部署机制的描述 + 残余处置状态改写）、②非错字/排版级、③不触 `docs/contracts/**`、④不触 §1.2 / §2.2 / §2.3 / §5.x 视图结构 / §9；与 §0 自评一致，Track A 段不触发。契约四分类复核 = `NO_CONTRACT_CHANGE`：`docs/contracts/**` 对「设备自动指令」「孩子停顿了」「忠实整理成一篇」零命中，该 user 消息由 front 发往 OpenClaw、不下设备、端云格式零改动。

#### 四查

1. **意图保真 —— PASS。** 标记常量 `front_app.py:346`；引导回合拼装 `front_app.py:2134-2136`、整理回合 `front_app.py:627-629`，均为「首行标签 + 素材 + 空行 + 标记紧贴指令句同行」，与 T1 两行新文逐字一致；回复侧剥除 `front_app.py:349-360`（`_strip_oneshot_machine_marker` 去标记留内容），整理回合 `:645-646` 在切分标题/正文前调用、引导回合 `:2162` 在截断与播报前（`:2166-2167`）调用，与 T2 新文一致。T2 以「机制修复已部署，成效待线上验证」「仍可能」「成效尚未经线上验证」「按未闭合的残余记录」「验证通过后，本条才改写为已闭合」钉住状态，全篇无「已修复 / 已解决」读法，与 `docs/requirements.md:637` 及状态行 `:8`、§9 `:949` 的三层口径一致。存量与数字均对得上证据源：37 条（`live-evidence.md:34`/`:44`）、80 条（`:20`）、观察窗至约 2026-12-19（`:49`），且 T2 只写「删除前已导出备份」不写可恢复，与 `:43` 的更正相符。

2. **纪律合规 —— PASS。** 分工不越界：`docs/requirements.md:637` 与 §9 `:949` 都明写「标记的具体形态与成效判定口径……指向架构文档 §6.7」，故观察窗、样本量、通过条件写入 §6.7 是履行需求面显式委派，不是把阈值塞进架构。§12 变更记录纪律（`docs/architecture.md:568`）要求跳过流程须在依据列写明「跳过流程 + 授权方」，T5 新行（本件 §2 第 224 行）写明 FROZEN / landing-verifier / retro 三步经 human 2026-12-12 明示跳过、授权方 = human、仅本次有效，合规。引用真实：`_organize_and_archive`(`:585`)、`_story_guide_round`(`:2107`)、`_strip_oneshot_machine_marker`(`:349`)、`_legs_device_id`(`:527`)、`_story_finish_session`(`:2582`) 均在 `front_app.py` 实存；`9133b777c554543504ee43d8947622a2bf4d1636` 实为仓内提交（`git cat-file` = commit，PR #78）；部署时间 11:44 与 md5 核对见 `live-evidence.md:10-11`。

3. **撞车复核 —— PASS。** 五处「原文」逐字命中现行文件：`docs/architecture.md:431`、`:432`（T1），`:446`（T2），`:447`、`:448`（T3），`:7` 片段（T4，`requirements.md，v1.74 frozen，2026-12-11）` 实存），`:572` 插入锚首行（T5，`| 261211-deploy-observability-batch（架构文档同步） | 2026-12-12 |` 实存且行首）。头部指针一致：`:7` 现 v1.74、`docs/requirements.md:7` 已 v1.75；`grep -c 'v1.75' architecture.md` = 0、`v1.74 frozen` = 1。本批不改残余编号，`:441`/`:452`/`:454` 的（一）（二）（五）编号引用不受影响，`:199` 的 front 行指针「包装指令与模型回复的残余见该节残余申报」目标未变。与 `requirements.md:637`「兜底、不是根治……不作常态化的定期动作」一致；T2 用「兜底，不是根治」（逗号）、需求面用「兜底、不是根治」（顿号），§5 第 13 条按 1 / 2 分计，已被验证集覆盖。

4. **牵连面完整 —— PASS。** `docs/architecture.md` 除 431/432/446/447/448 外无第二处逐字引用旧包装文字或旧行号：「包装指令」仅 `:199`（指针）与 `:446`（本条），「另行立项」「定期清理」各 1 次且均在 `:446`，`front_app.py:N` 行号引用仅 446/447/448、全在 T2/T3 覆盖内。`docs/decisions/ADR.md`、`docs/glossary.md` 对「包装指令/另行立项/设备自动指令/oneshot/front_app.py:409」零命中；`docs/contracts/**` 对三条包装文字零命中——ADR-016、术语表、契约面均无需同步，与 `NO_CONTRACT_CHANGE` 主张一致。

#### 必改项

无。

#### 建议项（不阻塞 GREEN）

1. **§2 T2 证据一处事实错误**（本件第 112 行）：「`front_app.py:409-410` 现在位于 `_openclaw_chat_once` 函数内」不实。亲核 `front_app.py`，`:409-410` = `_GENERIC_TITLE_STRIP_CHARS` 定义处（模块级标题归一化辅助代码，紧邻 `:413` `is_generic_story_title`），`_openclaw_chat_once` 定义在 `:440`。核心断言「都不再是消息拼装处」仍成立，建议把那分句改为「已漂移到标题归一化辅助代码附近、不再是消息拼装处」。仅影响证据散文，不影响落地文本。
2. **全库口径与 plan.md 的双源需说明**：OQ-1 采纳全库口径后，架构 §6.7（全库）与实现包 `plan.md` §5 / `live-evidence.md:50`（「来源为带标记消息」）不一致，而 debt 条目 `TECH-261026:56` 记「判定命令单 = 该包 review-packet.md 与 plan.md §5」。建议在 §6 留根补一句：成效判定以架构 §6.7 为准、覆盖 plan.md §5 的来源范围，避免部署轮误用较松判据。
3. **§6 留根第一条（本件第 304 行）的缺陷描述与实况不符**：亲核 `docs/architecture.md:572`，丢失的是 261128 行的 changeId 单元格与行断，`2026-11-28` 日期单元格留存为多余的第 5 列（该行现为 7 列），并非「行首两个单元格与换行丢失」。另起勘误时应按实况描述，并同核 requirements §9 的 v1.73 行（`^\| v1.73` / `^\| 261128` 均 0 命中，缺陷同型）。

#### 三个待裁问题结论

- **OQ-1 → 采纳 (a) 写入「计数看全库」。** 依据：spine `delivery/intake/261212-oneshot-marker-spec-sync.md:7` 的 OQ-6 已裁「判读『新增过程性结论为 0』时应看全库而不只看带标记的来源」；`requirements.md:637` 与 §9 `:949` 把成效判定口径显式指向 §6.7；`live-evidence.md:20` 证 80 条不带标记历史消息仍在库、明示「不得删除」，窄口径会漏其派生结论、偏松，可能过早宣告通过，违背本批「不得写成已解决」。全库口径只会更严，失败态 = 残余继续未闭合（即安全态）。与 plan.md 的差异见建议 2。
- **OQ-2 → 采纳 (a) 用 spine 编号 `261212-oneshot-marker-spec-sync`。** 依据：`requirements.md` §9 v1.75 行（`:949`）与 spine `:2` 均用该编号，两文档可对读；评审目录带 `arch-review` 记号只是 scope-map 的机械写权要求，changeId 与目录可双轨（先例 `261025-spec-reconciliation-memory-writing-scope` 即以 spine 编号入 §12）。
- **OQ-3 → 采纳 (a) 不并入本批、另起勘误。** 依据：缺陷不在本批意图内且跨两文件（arch §12 + requirements §9），并入会把范围从「同步标记」扩到「修表」；T5 插入的是一条独立、格式良好的新行、置于表头之后，不影响既有 261212 消费判据（`^| 261211-deploy-observability-batch（架构文档同步） | 2026-12-12 |` 仍行首、行数 584→585）。勘误时按建议 3 描述。

#### 抽查 §5 改前基线（亲核 2026-12-12，当前 HEAD `f8069bf0`）

- 行数 `wc -l` = 584、CR 字节 = 584（§5 第 12 条基线）——同。
- `spec-anchor-check.mjs`：ok true、errors []、storyCount 20、archSectionCount 48、anchorLines 44、designIdCount 78（§5 第 1 条）——全中。
- `孩子到目前为止讲的内容` = 1、`孩子讲的内容：` = 1；`\n\n请按指令把这段话忠实整理成一篇。` = 1、`\n\n孩子停顿了，请按指令给一句轻声引导。` = 1（§5 第 5 条）——同。
- `v1.74 frozen` = 1、`v1.75` = 0（§5 第 7 条）；`运营面定期清理` = 1、`机制修复另行立项` = 1（§5 第 8 条）——同。
- 漂移行号 `409-410` / `848-849` / `853-857` / `1246-1250` / `324-334` 各 = 1（§5 第 9 条）——同。
- `【设备自动指令，不是孩子说的话】` = 0、`261212-oneshot-marker-spec-sync` = 0、`兜底，不是根治` = 0、`成效尚未经线上验证` = 0；函数名基线 `_organize_and_archive` = 0 / `_story_guide_round` = 0 / `_story_finish_session` = 1 / `_strip_oneshot_machine_marker` = 0 / `_legs_device_id` = 0（§5 第 6/8/9 条基线）——全同。

（已亲核远超五条，§5 全部改前基线在现行工作树成立。）

---

## 8. 落地记录（主线程，2026-12-12）

- 评审结论 GREEN、必改项 0 条后，主线程按 §2 的 T1–T5 共七处编辑把方案施加到 `docs/architecture.md`，未改动方案以外的任何文字；提交见本批在 `dev/pod-m2` 上的提交记录。
- 提交前四项检查全部通过：`spec-anchor-check.mjs` ok true、errors 为空；`--preflight` 无 findings；`--cite-check --phase draft` 原文块全部命中；需求文档、契约目录、决策记录、术语表与实现面零改动。
- 落地后第 5–15 条文字检查的实际结果与 §5 预期逐条一致：旧包装文字尾段各 0；标记字面 3 处、标记紧贴指令句各 1 处；`v1.74 frozen` 0、第 7 行指针为 v1.75；旧状态措辞各 0，新状态措辞各 1；五个漂移行号片段各 0；函数名按行计 2 / 2 / 2 / 1 / 1，五个函数在 `front_app.py` 中各有定义；§12 新行在行首 1 处，原首行仍独占一行；行数 585、CR 字节 585；`spec-anchor-check.mjs` 复跑 ok true；`--cite-check --phase landing` 七个块全部命中、missing 为空。
- 三个待裁问题的处置：OQ-1 采纳 (a)，「计数看全库」写入残余第四条；因它比实现包 `plan.md` §5 的原判据更严，主线程已把这条口径补记到该包的 `live-evidence.md`「成效判定」一节，部署轮判读以架构文档 §6.7 残余第四条为准。OQ-2 采纳 (a)，§12 行用跨面入口的编号 `261212-oneshot-marker-spec-sync`。OQ-3 采纳 (a)，§12 与需求文档 §9 既有的行合并缺陷不并入本批，已登记为跨面入口记录的低优先级发现，待另起勘误。
- 评审提出的三条不阻塞建议都针对本件文字，不改落地结果：第 112 行关于 `:409-410` 所在位置的描述不准确（该行号实际不在 `_openclaw_chat_once` 函数内），结论「不再是消息拼装处」不受影响；§6 留根对行合并缺陷的成因描述以评审记录第 7.4 节的实读为准。
