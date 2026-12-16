# architect-landing-summary · 261213-arch-review-electronic-pet

packet-id：FROZEN PROPOSAL §2 改法集（T1–T9，含契约包三节，50 条逐字编辑 E01–E50）+ §5 验证集 · 评审轮次 R1 BLOCK(F1..F5) → R2 GREEN → R3 GREEN → R4 GREEN → R5 GREEN（主路径 Track B / 契约四分类 `ACCOMPANIES_SPEC_CHANGE` / 不进 Track A）· change-id `arch-review-261213-electronic-pet`

落地执行者 = 主线程（packet-bound）。落地依据 = 本目录 `PROPOSAL.md` v0.5 **FROZEN**（头部状态行 `**状态：FROZEN v0.5 · 2026-12-14 · 主路径 Track B，R5 GREEN，由主线程凭判官 GREEN 标冻**）与 `landing-edits.json`（50 条，与 §2 围栏块逐字一致）。行为权威 = `docs/requirements.md` **v1.79 frozen**，已在落地提交之前提交（`4030b6fc`）；本批不改动需求文件。

## 1. 落地点 ↔ 改法对应

| 改法（FROZEN §2） | 落地文件 | 结果 |
|---|---|---|
| T1 · 购买确认窗复用扣分确认环，确认帧加可选键表示商品名 | `docs/architecture.md` §5.1.1 / §5.1.2 / §5.5.4；`docs/contracts/interface-contract.md` §1.3⑨ | 已落。不新增 view；确认帧由 front 只读计算产生，成交后落首页；旧固件只显示扣分样式、落点同样是首页 |
| T2 · 宠物状态由首页帧的可选键下发 | 架构 §5.1.1 / §5.5.4；契约 §1.3⑥ | 已落。状态帧不抢前台，只更新缓存；成交演出帧排在不带数据的首页帧之后，所以任何页面发起的购买都先回首页再演出 |
| T3 · 新增购买薄意图，网关决定类动作由四个增至五个 | 架构 §5.1.2；契约 §1.4 动作表与表后段、§1.5 | 已落。白名单基数维持 10；新意图由 front 截获并走确认环 |
| T4 · 宠物状态归积分执行器单写，购买是一笔原子写；购买分录不可删除 | 架构 §5.4、§5.2 场景⑥、§5.5.4；契约 §1.5 / §四 `kidpal_points_delete` / §1.3⑧ | 已落。宠物状态与购买分录登记表在同一次原子写入里落盘；删除购买分录被拒绝、零写入，账本帧加可选键 `delete_refused` 表示拒绝，设备在瞬时提示条显示「买东西的记录不能删哦」；讲故事加 1 分的记录仍可删 |
| T5 · 讲故事加 1 分走专用入口，以故事 id 作幂等键 | 架构 §5.1.2 / §5.2 场景④；契约故事正文帧的可选键 | 已落。不受十分钟短窗去重限制；盖章画面的金币与「积分 +1」只在确实加了分时显示 |
| T6 · 宠物状态进语音会话，新增专用摘要占位 | 架构 §5.1.2 / §5.2 场景② / §5.5.5；契约 §1.6 提示词纪律 | 已落。所有页面发起的会话都注入；模型不得宣称已购买或已删除积分记录，买东西的记录不能删被问到时如实说明 |
| T7 · 运行视图、设备端组件与部署序 | 架构 §5.1.1 / §5.2 / §5.3.3 | 已落。部署序写明前提：设备须已装有 261128 批的确认环与积分主页缓存逻辑，否则购买不成交、账本与状态不变 |
| T8 · 头部冻结指针、架构变更记录行与两条契约变更记录 | 架构头部与 §12；契约两处变更记录段 | 已落。头部指向需求 v1.79 frozen；§12 追加本批行，历史行未改 |
| T9 · 新增 ADR-023，并给 ADR-022 补 append-only amend 注记 | `docs/decisions/ADR.md` | 已落。纯追加，既有条目零改写；「删除时宠物状态一并退回」记为已放弃，理由是需要逐笔快照与重放规则 |

## 2. 验证证据

**落地前（主线程亲跑，不采信起草者与判官的自述）**

- `node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261213-arch-review-electronic-pet/PROPOSAL.md` → `ok: true`、`section2BodyFound: true`、`anchorCount: 3`、`anchorUnion` = 三份 canonical、`findings: []`、`advisories: []`。
- `node .claude/scripts/landing-fidelity-check.mjs --cite-check … --phase draft` → `ok: true`，无未命中。
- `node .claude/scripts/assemble-edits.mjs delivery/review/261213-arch-review-electronic-pet/landing-edits.json c:/tmp/pet-landing-main` → `ok: true`，50 条 oldStr 各恰命中一次。装配后 sha256：契约 `508dc0b3b1aa22cb3f0fd4c80cf23dd532ab7e235c1e9e561a233baf48e610c5`（423 行）、架构 `494813e881ea8f2327862001fd124e7bc26ece427553166a99be8b796b8c5d63`（597 行）、ADR `1307e78dbcb9efb806412629aa4cfc95623a754c925d421519e9ea9f30d0a4aa`（203 行）。这三个值与起草者 v0.5 的自述、判官 R4 与 R5 的独立复现值逐字相同。

**落地后（施加到 canonical 之后实跑）**

- **字节级对账**：主线程施加器输出的三份 after sha256 与上列装配值逐字相同，即落地文件与装配副本字节一致。三份文件行尾完整：597 / 423 / 203 行全部 CRLF，无混合行尾。
- `git diff --numstat`（相对需求冻结提交 `4030b6fc`）= 架构 29 增 / 23 删、契约 26 增 / 6 删、ADR 9 增 / 0 删。改动范围恰为 landing-manifest 三件，零越界。
- `--cite-check --phase landing` → `ok: true`、`checkedCount: 50`、`missing: []`，50 条落地引文逐字对账通过。
- `node .claude/scripts/spec-anchor-check.mjs` → `ok: true`、`errors: []`、`archSectionCount: 48`（落地前后同值）、`storyCount: 24`、`anchorLines: 48`、`designIdCount: 89`、design = `kidpal-ui-design-v10.html`。
- `node .claude/scripts/contract-lint.mjs` → `ok: true`，警告仍为基线同一条与本批无关的旧坏链接（归档 packet 的相对链接），未扩大。
- ADR 为纯追加：`git diff --numstat` 对 ADR 为 9 增 / 0 删，既有条目零改写。
- 冻结基数断言未反转：契约白名单基数仍写 10；`display_schema.VALID_VIEWS` = 10、`GATEWAY_DECISION_CONTROL_ACTIONS` = 4 个成员（本批不改代码，新意图由实现包扩成 5 个）。

## 3. 诚实注记

- **落地施加机制**：主线程用仓外的一次性施加器（`c:/tmp/apply-landing-edits.mjs`）按 FROZEN 清单机械施加，没有用 Edit 工具逐处手抄。理由与 261128 批先例相同：三份 canonical 全部是 CRLF 行尾，50 条编辑里有多条多行长块，手抄后用 sha256 抓错不如机械施加可靠。施加器逐条断言 oldStr 恰命中一次、文件级原子、行尾原样保留，不含任何业务判断。契约面的写防线（Bash 重定向写恒拦、实现面 agent 禁写）不受影响；packet-bound 落地是主线程的既定职责。正确性由三方 sha256 一致与 `--cite-check --phase landing` 50/50 通过保证，不依赖对施加器本身的信任。
- **需求冻结与落地的时序**：需求 v1.79 已冻结并提交 `4030b6fc`，本批落地在其后，符合「起草可并行、落地须在需求冻结之后」。落地前最后一次需求条文核对由判官 R5 完成（三轮通道拒绝、固定文案、讲故事加分记录可删），需求冻结动作只改头部状态行与 §9 版本行，未改 story 正文。
- **冻结验收断言反转 0 条**：本批不新增 view、不改白名单基数，三条既有基数断言无需修改。
- **下游实现未落**：方案 §5.10 的全部断言（购买原子性、宠物状态不被普通写入丢弃、删除拒绝与时间回拨、演出帧序、提示槽位等）交给实现面的云端包与固件包，不构成本文档批的绿灯。
- **本批不结项任何既有 debt**：`TECH-261213-story-same-title-overwrite`（同名故事互相覆盖）保持未结，由本批登记、不在本批处理。
- **CDQ 登记**：契约四分类 = `ACCOMPANIES_SPEC_CHANGE`（判官 R1 裁定、R2–R5 维持）。按收窄版证据规则，契约包三节已随批原子落在 PROPOSAL 与本摘要，无跨时间的未决项，主线程判断不另立契约域条目。
- **已知残余（human 知情）**：计时起点按「升级或新设备第一次连接时三项全满」，之后隔三天以上不用就会直接看到冬眠；模型误把购买说成普通扣分时不做确定性拦截，留提示词纪律与真机轮观察；家长在 QQ 里说买宠物商品走普通扣分、小伴状态不变，这类分录照常可删；同名故事先删后重存不会再加 1 分。

```landing-manifest
docs/architecture.md
docs/contracts/interface-contract.md
docs/decisions/ADR.md
```

## 4. 合并期撞号勘误（2026-12-14，主线程）

另一批 `261213-story-voice-cancel-removed`（撤录音态「讲错啦」语音取消）已于 2026-12-13 在 main 上把需求冻结为 v1.78，与本批撞号。本批的需求版本改记为 **v1.79**：需求文档头部与 §9 版本行、架构文档头部冻结指针与 §12 记账行、契约变更记录段、词汇表、设计简报与设计稿版本声明、变更记录与实现方案里的本批引用一律由 v1.78 改 v1.79；属于另一批的 v1.78 字样（需求 S-F2.2 AC4、§2.3 矩阵注记、§8 已砍清单行、§9 的 v1.78 行与头部「上一 frozen」段）逐字保留。这是纯版本号与簿记勘误，需求语义、契约 wire 形状与架构机制零变化。FROZEN 方案 `PROPOSAL.md` 与评审记录保持原样不改——其中出现的 v1.78 字样一律读作本批的 v1.79。落地核验 `landing-verdict.md` 钉的是撞号前的提交 `b4d8a826`；合并提交在此基础上只含 main 的内容并入与上述版本号替换，装配与核验的实质内容未变。
