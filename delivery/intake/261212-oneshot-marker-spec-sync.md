---
changeId: 261212-oneshot-marker-spec-sync
sources: human 2026-12-12 原话逐字「现在开始同步文档」。同日关联裁决（转引自 debt 正文与本会话记录）——「第四点，我觉先做A」；AskUserQuestion 选「代码先落，文档另起一批」。关联引用 = `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`（主关联 debt，仍在观察期，**本批不结项它**）、`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/`（已合并部署的实现包：`plan.md`、`docs-delta.md` 的过时面清单、`live-evidence.md` 的观察窗与判据）、`delivery/intake/261025-spec-reconciliation-memory-writing-scope.md` 与 `delivery/review/261025-arch-review-spec-reconciliation-memory-writing-scope/PROPOSAL.md`（写下现行这批文字的旧口径来源批）、`docs/requirements.md` §9 v1.68 行、`.claude/skills/kidpal-honcho-memory-cleanup/`（治理面事实注记）。查重结论：`delivery/intake/` 在册 21 份无同意图的未结件（最近邻 `261025-spec-reconciliation-memory-writing-scope` 已 closed，历史批重启 = 新立 changeId 引旧批）；debt 四域只命中 `TECH-261026`，它在 live 证据落定前不得结项，本批是它的规格同步伴生批，不走晋升结项路径。→ 新建本 spine。
faceMap: 需求面**动（档 1 语义修改）**——`docs/requirements.md:637` S-F5.1 补充规则「已知残余」句的括注「当前处理方式 = 运营面定期清理，机制修复另行立项」已过时；§9 追加一行新版本行（v1.75），头部状态行随流程翻转。`:954` 是 §9 v1.68 历史行（只追加不改写，不动）；NFR-PRIV-1 的回指句与 AC5 正文不涉及包装文字与处置状态（不动）。架构面**动（主路径）**——`docs/architecture.md:431` 与 `:432`（§6.7 实例枚举表第 1、2 行逐字引用了旧包装文字）；`:446`（残余第四条的处置状态，并引用了已漂移的行号）；`:447` / `:448`（残余第五、六条引用的 `front_app.py` 行号也已漂移，同节顺手刷新，语义不动）；头部第 8 行的需求 frozen 指针（v1.74 → v1.75）；§12 变更记录追加一行。`:199` 是纯指针（不动）；经检索确认不需改的位置 = §4 `:157`、§5.1.2 `:212` / `:309` / `:310`、§5.2 场景④ `:234`、§8.1 / §8.2、`docs/decisions/ADR.md`、`docs/glossary.md`、`docs/ui/UIUX-DESIGN-BRIEF.md`。契约面**不动**——`docs/contracts/**` 无包装文字，`interface-contract.md:257` 只是机制指针；该消息只送 OpenClaw、不下发设备，不触 wire（四分类 `NO_CONTRACT_CHANGE`）。治理面**不动（事实注记）**——运维 skill `kidpal-honcho-memory-cleanup` 已于 2026-12-12 落地，本批不改它；两份规格的新口径会把「兜底清理」指向它。实现面**不动**——实现已合并并部署（PR #78、`9133b777`，2026-12-12 11:44）；线上成效判定归主线程部署轮，不属于本 spine。触面 = 2（需求 + 架构）。
facePlan: 执行顺序——**1. 需求面**（第一个执行）= `/requirement-change` 档 1：story-author 盘上起草（头部状态行置 updating）→ requirement-reviewer 四查 → 主线程翻 frozen 并追加 §9 版本行；档 1 无 human 终确认（意图已由 human「现在开始同步文档」裁定）。不升档 2 的理由：只动单个 story 的补充规则，不改 AC、不动 NFR、不触 UI、不跨 story；唯一牵连面是架构文档，由架构面独立承接。**2. 架构面**（第二个执行，前置 = 需求 v1.75 frozen）= `/arch-change` Track B 主路径：architect 起草 PROPOSAL → architect-reviewer 四查与判档 → human 盖 FROZEN → 主线程按方案落地 → landing-verifier 核验 → 合并。走主路径的理由：要改的是消息形态描述（并入标记，以及新增「回复侧剥除被抄回的标记」这一项现已部署的机制）、一条残余申报的处置状态，超出指针刷新的范围。**3. 契约面**：零动作。**4. 治理面**：零动作（仅事实注记）。**5. 实现面**：零动作。**6. 观察期结束后的回写**（预先登记，归主线程部署轮，另起小批、不复用本 changeId）：验证通过 → 需求「成效待验证」改「已验证」、架构残余第四条改写为已闭合、`TECH-261026` 翻 closed；验证不通过 → 回滚或改道，两份规格同步改成「未通过」。不设 companion 设计稿（跨面但非档 2、无 human 设计取舍点）。**架构面简化（human 2026-12-12 裁「简化」）**：human 质疑「这只是补文档，有必要走这个流程吗」后，在三个选项中选「简化」——PROPOSAL 起草完成后只做一次 architect-reviewer 独立评审，通过即由主线程按方案落地并跑文字检查；**human 盖 FROZEN、landing-verifier、retro 三步经 human 明示跳过**（授权方 = human，仅本次有效）。同时 human 指示优化治理流程，为「补文档」类变更定义常设的轻量通道——另行走 `/gov-change`，见 OQ-7。
anchors: {req: "已回填——/requirement-change 档 1 完成（2026-12-12）：requirements **v1.75 frozen**（S-F5.1 补充规则「已知残余」句更新为三层口径：机制修复已落代码并部署 / 成效待线上验证、残余仍未闭合 / 存量已清理一次、清理流程作兜底；定稿载体 = §9 v1.75 行）。流程 = story-author 盘上起草（状态行置 updating、改前 / 改后句级对照、spec-anchor-check 绿）→ requirement-reviewer 四查 PASS 零必改项 → 主线程翻 frozen + §9 追加版本行。**过渡态**：本句指向架构文档 §6.7 的「标记形态与成效判定口径」，而 §6.7 在架构面落地前仍是旧文——过渡由架构面本批收口，收口前下游读 §6.7 以需求 v1.75 为准。触 UI：否", arch: "已回填——架构文档同步完成（2026-12-12，简化路径）：PROPOSAL = delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md（目录名带 arch-review 记号是 architect 可写范围的机械要求，changeId 仍是本 spine 的编号）；architect-reviewer 四查 GREEN、必改项 0 条（唯一一次独立评审），主线程按方案 T1–T5 落地 docs/architecture.md 七处——§6.7 实例表第 1、2 行包装文字更新为带标记的现行形态、残余第四条改写为「机制修复已部署、成效待线上验证」并列观察窗与判据（新增过程性结论按全库计数为 0 才算通过）、残余第五、六条行号改为函数名、头部需求指针 v1.75、§12 追加一行；文字检查与 spec-anchor-check 全绿。human 盖 FROZEN、landing-verifier、retro 三步经 human 明示跳过（仅本次有效）。", contract: "零动作（四分类 NO_CONTRACT_CHANGE，architect 2026-12-12 四面探测复核）", gov: "零动作（事实注记：.claude/skills/kidpal-honcho-memory-cleanup 已落地）", imp: "零动作（实现已合并部署，PR #78 / 9133b777）"}
openQ: OQ-1（已裁，主线程，2026-12-12）残余第五、六条的行号刷新纳入本批——与第四条同在一个列表，性质是指针刷新，同节顺手处理。OQ-2（已裁，主线程，2026-12-12）「回复侧剥除被抄回的标记」写进架构文档——它是已部署的行为，不写则文档对当前消息链路的描述不完整；由 architect 起草、architect-reviewer 审。OQ-3（已裁，主线程，2026-12-12）`docs/requirements.md:639` 可行性行仍写「AC5 的记忆归属与类级边界待架构面定形」而架构面已于 261025 定形——与本批意图不同，**不并入本批**，记为一条低优先级发现待另行处理。OQ-4（已裁，主线程，2026-12-12）观察期结束后的回写归主线程部署轮，另起小批，已在 facePlan 第 6 项登记。OQ-5（已裁，human，2026-12-12）运维 skill `kidpal-honcho-memory-cleanup` 由 human 当日指示「把清理脏记忆总集成一个skill，下一次还要用」直接建立，未走 `/gov-change`。human 经 AskUserQuestion 选「认可，补一句记账」——**记账：该 skill 的建立属于 human 2026-12-12 明示指示的一次性操作，授权方 = human；未经治理变更评审流程**。OQ-7（新立，走 `/gov-change`，2026-12-12）human 指示「优化 gov 流程，定义补文档这种情况怎么处理」——开发包实现与现行设计文档不一致时，开发过程中的架构评审应标出文档哪些位置需要同步并留下同步方案，下一个文档同步批直接按该方案修改文档、不再走重流程。治理面变更独立成批，不在本 spine 内实施。OQ-8（新立，低优先级，2026-12-12 起草与评审中发现）docs/architecture.md §12 中 `261128-arch-review-points-freeform-deduct` 一行与 docs/requirements.md §9 中 v1.73 一行，行首单元格在早先的提交里丢失，内容被接到上一行行尾（提交分别为 `880965ee` 与 `32adb759`）。后果是按行首查这两个批次的编号时查不到。本批不修，待另起一次勘误；两次都是在表首插入新行时出的事，今后插入后要核对行数与原首行是否完整。OQ-6（提示，归部署轮判读时采用）消息库里仍有约 80 条不带标记的历史一次性回合消息（承载孩子原话，不得删除）；观察期判读「新增过程性结论为 0」时应看全库而不只看带标记的来源，重跑历史回灌前需先评估旧语料会以无标记形态重新入库。
status: closed
---

# spine · 一次性回合机器指令标记的规格同步

> 触面 ≥2 跨面变更的路由账本（[change-intake.md](../../.claude/references/change-intake.md) 程序；spine 免冻——各面冻结语义由各面制品承载，anchors 记录冻结事实）。

## 为什么改

实现包 `261212-oneshot-wrapper-machine-marker` 已合并并部署：front 的整理回合与引导回合发给大模型的消息里，机器写的指令句前加了显式标记「【设备自动指令，不是孩子说的话】」，并在回复侧剥除被模型抄回的标记。`docs/architecture.md` 与 `docs/requirements.md` 仍逐字引用旧的消息文字，并把这个问题登记为「机制修复另行立项」——与实际不符。

## 往哪改

- 需求文档：`docs/requirements.md:637` 的「已知残余」句，改为表达三层意思——机制修复已落地并部署；成效尚未经线上验证，确认之前该残余仍未闭合；存量已做一次清理，观察期内若再现按固化的运维手段清理（兜底，不是根治）。
- 架构文档：`docs/architecture.md:431` / `:432` 的消息文字更新为现形态；`:446` 残余第四条改写（保留「user 消息仍是孩子原话与机器指令拼成一条、按角色入库」这一结构性事实，补上已落地的标记与写侧剥除，写明成效待验证与后续动作）；`:447` / `:448` 行号刷新；头部需求版本指针与 §12 变更记录随批更新。
- 统一口径：**「机制修复已落代码、成效待线上验证」，不写成已闭合**；`TECH-261026` 在线上证据落定前保持未结。

## 改动多大

纯文档面——两份文件，无代码、无部署、无数据迁移；触面 2（需求 + 架构），契约面与治理面零动作。

## 不在本批

线上成效判定与观察期结束后的回写（归主线程部署轮）；`docs/requirements.md:639` 可行性行的陈旧表述（OQ-3）。

## 立项 ack

human 2026-12-12 经 AskUserQuestion 确认「确认，开始同步」——即本批的立项确认：为什么改 / 往哪改 / 改动多大三面按上文对齐；口径 =「机制修复已落代码、成效待线上验证」，不结项 `TECH-261026`；先需求后架构，架构文档的变更方案另经 human 盖 FROZEN 后才落地。同批一并裁定 OQ-5（清理 skill 的流程记账）。

## 收口

2026-12-12：需求面与架构面均已完成，两份规格文档现在都按「机制修复已落代码并部署、成效待线上验证、残余未闭合」的口径描述这件事，且互相一致。契约面、治理面、实现面按计划零动作。此后还有三件事：① 本 spine 连同两份文档的改动尚未合入 main，待发布；② 观察期（至约 2026-12-19）结束后的回写另起小批，不复用本编号；③ 变更记录表的行合并缺陷（OQ-8）另起勘误。本记录在改动合入 main 后改为 closed——2026-12-12 两份文档的改动已随 PR #82 合入远程 main（合并提交 fc462264），本记录随之关闭；观察期结束后的回写与变更记录表的勘误另起批次，不复用本编号。

补充说明（2026-12-12）：需求文档 v1.75 的头部状态行里写着「架构文档 §6.7 落地之前该节与本句暂不一致」，这是需求面先完成时如实记下的过渡状态；架构面落地后过渡已结束，两份文档现在一致。该句属于已冻结版本的状态说明，不在冻结后回改，留到下一次升版（观察期结束后的回写）时一并更新；读需求文档时以本条为准。

## 收口补充（2026-12-12）

OQ-8 所记的变更记录表行合并缺陷已于同日修复：架构文档 §12 的 `261128-arch-review-points-freeform-deduct` 行与需求文档 §9 的 v1.73 行，补回丢失的行首单元格与换行后，与损坏前的版本逐字一致。这是 human 明示「两件小事你现在就处理了」的一次性排版勘误，未走变更流程，已在架构文档 §12 留痕。
