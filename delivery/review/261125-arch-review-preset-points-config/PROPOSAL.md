# PROPOSAL · 261125-arch-review-preset-points-config

> **状态：FROZEN v1.2 · 2026-11-26 · 主路径 Track B，packet-bound landing 待执行**（FROZEN 凭据 = human 2026-11-24/25 立项 ack（`/arch-change` 启动 + 三条 OQ 裁定：OQ-1=(c) 只预置 + 登记 debt、OQ-2=(a) 本批不做恢复出厂默认、OQ-3=暂不定死 + 登记 debt 并临时按 (a) 保留显式覆盖）+ architect-reviewer R1 GREEN（2026-11-26，四查 PASS / 主路径 / 契约 `ACCOMPANIES_SPEC_CHANGE` / spike 无新机制）+ R2 靶向复核 PASS（F1/F2 收口、落地字节零变）+ 主线程 FROZEN 前 §5 第 1–7 与第 10 项全量复跑全绿（2026-11-26；装配 after sha256 三件 = architecture `47c6ed1d…ca48` / ADR `1b63ed7a…4edd` / contract `395f822a…4793`）。作者≠判官，§7 由 reviewer 自写。立项依据 = spine `delivery/intake/261124-preset-points-config.md` facePlan 顺序 2 + requirements v1.72 已 frozen。）
> **修订注记（v1.0 → v1.1，2026-11-26）**：按 human 对 §4 三个 OQ 的裁定回灌——OQ-1=(c) 只预置 + 登记 debt、OQ-2=(a) 本批不做恢复出厂默认、OQ-3=暂不定死 + 登记 debt 并暂按 (a) 保留覆盖实施。相应改动 = Status 行与本注记、§4 三条裁定行、§6 两条 debt 引用、§3.1 证据/队列面行、§5 第 15 项判据口径、§7 回灌说明，以及 **§2 唯一一处改动 = T5 的 ADR-020 追加块**（决策② 与备选③⑦⑧ 把「交 human 确认为 OQ-N、推荐位 = …」的待定语气改为已裁口径 + debt 指针；理由 = ADR 是 append-only 决策档，照 v1.0 原文落地会把「待 human 确认」永久冻进决策记录、事后不可修正）。T1/T2/T3/T4/T6/T7 的 canonical 处方**零改动**——三个裁定的 canonical 面与 v1.0 推荐位一致。
> **修订注记（v1.1 → v1.2，2026-11-26，收口 architect-reviewer R1 的两条非阻塞 findings）**：**F1** = T6 两处「既有四条契约变更记录」计数错误，按实测订正（全文 13 条、§1.3 内 7 条 = `:89`/`:90`/`:111`/`:112`/`:113`/`:131`/`:163`，另 §1.4 末 2 条 + §四 末 4 条），只改 T6 的改法段散文与追加块 cue 行，**未动任何落地围栏块字节**；根因如实记在改法段（未对全文件机械枚举就落量化声明）。**F2** = 「同值 no-op」与「显式值等于种子也保留」的未覆盖交集，按裁定并入 §6 留根（新增一条，紧邻 `TECH-261126` debt 引用），写清两条路径差别、为何不违 requirements S-F6.5 AC5、本批保持 no-op 的三条理由、以及建议与该 debt 同批裁断而不另立条目；另附一段可直接追加到该 debt 条目「影响面」的散文（交主线程落笔，architect 不改 debt 文件），文本见 §6 该条末尾。**F3 = 明确不改**（§5.4 尾段与 §5.2 ⑥E 的 5–200 重复：改它要动 T1 落地块、使装配清单与三对 sha256 作废，收益不抵复跑成本，评审已 GREEN 通过）。本轮 §2 落地块零变，装配清单与三对 sha256 保持 v1.1 值（机械核对见 §5 留痕 ⑧）。
> **承载 ARQ**：无独立 ARQ 条目——根来源 = 上述 spine（faceMap.architecture「深层设计归 /arch-change」与 faceMap.contract「待判」两句）+ requirements v1.72 §9 版本行依据列（明确把「架构深层设计（预置常量改可配存储 + state 模型与迁移 + CLI 子命令）」与「契约 §1.3⑦⑧ 示例载荷」交给本批）。本批不借机结项任何既有 ARQ / TECH / CDQ 条目；起草期新发现的实现面引据漂移只写进 §6 留根，账本登记归主线程。
> **review 轨**：Track B 常驻轻路径入口，architect 预判**主路径**——轻路径判据①（零语义变化）不满足：新增「出厂种子 + 覆盖」状态模型语义与一条改值命令行为；③（不触契约）不满足：触 `docs/contracts/interface-contract.md`；④（不触 §5.x 视图结构）不满足：改 §5.1.2 / §5.2 / §5.3.3 / §5.4。Track A 段不触发：方向已由 human 逐条裁定（改什么、出厂默认多少、可配范围、区间尺度、线上收口方式全部有明确 ruling），无根本方案分叉，无人声明红队。最终判档归 architect-reviewer，只升不降。
> **packet-binding（FROZEN 生效）**：packet-id = 本 `PROPOSAL.md` §2 改法集（T1–T7，含 T6 契约包三节）+ §5 验证集。packet = FROZEN PROPOSAL + landing-manifest + architect-landing-summary。
> **landing-lane**：`packet-bound`。canonical 落地恒归主线程；本起草只写本 PROPOSAL，不直改 `docs/architecture.md`、`docs/decisions/ADR.md`、`docs/contracts/**`，也不碰任何实现面文件。
> **riskTier**：low-medium（本批 diff 只有三份 canonical/决策文档、零实现零 live 数据；但含契约面触点、一条新 ADR 与一处状态模型语义新增，且实现面换代面经机械枚举达 17 文件，故不判 low）。
> **review profile**：架构面 + 契约面（触契约分支，显式标注）+ ADR；G1 指令根 / G2 角色流程定义 / G3 强制执行层 = 零触。
> **触契约四分类初判（authoritative 枚举 = `.claude/rules/contracts.md`）**：`ACCOMPANIES_SPEC_CHANGE`——契约的规范形状零改动（无新增字段 / view / 控制动作 / 私有消息，`target.points` 仍为正整数、`asset` 闭集不变），本批只随架构与需求变更携带更新 §1.3⑦⑧ 与 §1.4 的示例载荷取值并补一句「不得硬编目标分值」的消费方约束，契约 diff 与架构改动同批原子落地。最终分类归 architect-reviewer（若 reviewer 判 `NO_CONTRACT_CHANGE`，则契约文件退出 manifest、示例值漂移按 §6 留根登记，本 PROPOSAL 的 T6 整条撤回）。
>
> **结构字段硬条款**：landing-manifest 围栏块与 packet-id 行是 PROPOSAL 结构字段：**GREEN 结论前必须在场**（最终期限 FROZEN；围栏块置 Status 头部块下方固定位，一行一个目标路径）；判官随 GREEN 结论核对、缺项打回，主线程标 FROZEN 前再人工复核。

```landing-manifest
docs/architecture.md
docs/decisions/ADR.md
docs/contracts/interface-contract.md
```

---

## 0. 想实现的效果与差距

**目标效果一句话**：把预置四项奖励的分值从「实现内冻结常量」变成「代码内出厂种子 + 家长通道可配覆盖」，让家长日后改预置分值是一次纯数据动作（不再走需求变更、不再改代码重新部署），同时把游乐场出厂默认从 40 分换代为 100 分，并让设备端进度线刻度与兑换门槛随改值自动跟随。

**现状差距**：

1. `server/gateway/points.py` 把四预置写成模块级冻结常量元组，分值不可在运行时改变；要改 40→100 必须改代码，并连带重钉多份冻结验收与 host 夹具（§3 census 实测 17 文件）。
2. `points/state.json` 的持久化形状里没有承载预置分值覆盖的位置：现有可选键只有自定义目标、激活目标与命令回执三族，旧 state 读进来后预置分值恒等于代码常量。
3. CLI 九个子命令里没有「改预置分值」这一动词；QQ 侧因此无法执行 requirements S-F6.4 AC6 / S-F6.5 AC5 已冻结的行为，家长说「把游乐场改成 120 分」当前只能报错或走人工改文件（后者违反单 writer 纪律）。
4. architecture §5.4 只有需求面批留下的逐字镜像句（「分值可经家长通道配置」），没有承载机制：覆盖存在哪、谁合并、旧 state 怎么解释、改值对 revision 与推送有什么影响，全部空缺；§5.2 场景⑥E 的目标配置行为句只覆盖新增/切换/删除，不含改值。
5. 契约 §1.3⑦⑧ 与 §1.4 的示例载荷仍写游乐场 40 分与 −40 兑换分录，与 requirements v1.72 的出厂默认 100 已经不一致（需求面批明确把这块交给本批）；这些示例同时是固件 host 冻结夹具的逐字来源，漂移会顺着夹具传下去。
6. 线上实况有一项临时状态：为凑 100 分目标而手工新增的自定义「游乐场 100」项且处于激活态（spine q5）。预置分值换代后它变成重复项，需要一条有序、可核验的收口步骤，而这条步骤目前无处登记。

**非目标（本批不做）**：

- 不改 `docs/requirements.md`（v1.72 已 frozen，本批只消费、逐字不回改）、不改 `docs/glossary.md`、不改 UI 设计母版 / brief / 设计帧（spine q4 human 裁「设计稿暂不动」）。
- 不改任何实现面文件：`server/gateway/points.py`、`server/gateway/front/front_app.py`、`server/gateway/display_schema.py`、`server/acceptance/**`、`server/tests/**`、`firmware/**`、`server/deploy/**`（含两个积分 SKILL.md 与 workspace-kidpal `AGENTS.md`）全部交 `/triage-change` 五档分流 + dev-loop，本批只在 §3 给清单与处置方向。
- 不动 live 数据：不连 ECS、不跑迁移、不删线上自定义目标；§5.3.3 只写部署步骤约束，执行归实现批与运维面。
- 不扩预置项的可配面（名称、场景美术、数量、增删预置项一律不开放），不新增端云消息 / view / 控制动作 / display 字段，不改 `asset` 闭集，不改分页与去重语义。
- 不引入多设备 / 多孩子身份，不把目标配置开放给设备端（requirements 明定「设备端不设目标、配置只走 QQ 家长通道」）。
- 不借本批结项 spine 之外的任何账本条目，也不在本批登记 debt 条目（登记归主线程）。

**spec 关系总说明**：本批全部行为语义均 `within-spec`——权威 = requirements v1.72 的 S-F6.5 AC1/AC5、S-F6.4 AC5/AC6、S-F6.3 AC3（兑换只认激活目标分值）与 S-F6.1 AC2（进度线刻度随激活目标伸缩）。存储键名、覆盖映射的具体形状、CLI 动词字面、回执字段名与日志 event 名一律标 `spec-silent`：它们是本 PROPOSAL 交实现面的设计载荷，**刻意不写进 canonical**（architecture §5.4 尾段已定「内部存储结构由 points.py 单源拥有，不在端云契约复制一份」，本批沿用该纪律，防止同一事实两处腐烂）。若 reviewer 认为必须改变 requirements 已冻结的行为语义，须退回需求面并把新前置条件登记进 spine，不在本批暗改。

---

## 2. 问题、根因与改法（T1…T7 + 契约包三节）

**【新机制 spike 申报】**（判据 = `.claude/references/change-triage.md`「新机制批判定」节）：**本批不引入新机制**——不接新外部服务、不引入新的存储 / 消息 / 检索组件、不新建端到端数据通路、不把存量数据灌进从未消费过它的链路。预置分值覆盖是 `points/state.json` 的 additive 可选键，沿用同模块既有三族可选键（自定义目标 / 激活目标 / 命令回执）的「缺席 = 出厂态、旧文件继续可读」先例，属既有依赖的常规新用法；且**不跑一次性数据迁移**（覆盖键缺席即按当前种子解释，见 T1/T4）。故 ①②③ 三种 spike 相位结论均不适用。**存疑向严的兜底**：若 architect-reviewer 判本批命中新机制（例如认为「既有 live 账本首次承载可配预置分值」构成新数据面），则按 ② 处置——实现面切片序最前放一个最小验证包，其消费端验收观测 = 家长经真实 QQ 改一次预置分值后，设备端真机可见进度线刻度与兑换门槛随新分值变化（不是生产者自证 state 文件里多了一个键），首尾 canary = 改值前后各一次只读列举与 `show` 回执对照；该裁定不改变本批的 canonical 落地范围。

### T1 · 预置分值改为「代码内出厂种子 + state 内稀疏覆盖」，合并点唯一在 points.py

**问题**：architecture §5.4 目前只有需求面批留下的逐字镜像句，说明「分值可经家长通道配置」，但没有任何机制承载：覆盖值存在哪里、谁负责把覆盖与出厂默认合并成有效分值、旧 state（无覆盖键）怎么解释、覆盖能改哪些字段、校验尺度是什么、改值对余额与分录有没有影响——全部空缺。实现面因此没有可依据的架构事实，只能各自发明；一旦 front、QQ skill、板侧问答兜底读源各钉一份「预置默认分值」，就会出现第二、第三份真相源（本仓已在板侧问答 skill 里发现这种硬编字面，见 §3 D 类）。

**证据**（起草期逐字机械提取，`--cite-check --phase draft` 对账）：

原文（`docs/architecture.md:292` §5.4 数据行生命周期格，逐字）：

```text
云端持久；保存分录、激活目标、自定义目标、revision 与命令回执；预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100
```

原文（`docs/architecture.md:307` §5.4 尾段逻辑事实句，逐字）：

```text
激活目标 id、自定义目标、revision 和命令回执。
```

原文（`docs/architecture.md:307` §5.4 尾段不变量句，逐字；与上一块同段、互不重叠）：

```text
预置目标删除拒绝，激活自定义目标删除拒绝，目标切换不改历史分录。
```

现状实现把分值钉死在代码里、注释自陈为「冻结常量」——现状代码逐字（`server/gateway/points.py:72-77`；证据引用，非本批 manifest 目标，不参与 cite 对账）：

```text
PRESET_TARGETS = (
    {"id": "preset-choco", "name": "巧克力", "points": 20, "asset": "sc-choco"},
    {"id": "preset-movie", "name": "看电影", "points": 30, "asset": "sc-movie"},
    {"id": "preset-playground", "name": "游乐场", "points": 40, "asset": "sc-wheel"},
    {"id": "preset-gift", "name": "礼物", "points": 50, "asset": "sc-gift"},
)
```

需求面已冻结的对应语义 = `docs/requirements.md:751`（S-F6.5 AC1「四项出厂默认分值只是初始种子——此后家长按需改值走家长通道配置（AC5），属正常使用、不构成需求变更」）与 `:755`（AC5「该预置项分值更新，名称、场景美术与预置数量固定不变，预置项仍不可删除；修改本身不产生分录、不改余额」）。

**根因**：261103 批把预置四场景设计成「实现内不可删常量」，当时的可配面只开放给自定义目标；需求 v1.72 把可配面扩到预置分值后，「常量」这一半成了缺口。缺口的本质不是「常量该改成变量」，而是**同一事实（预置项的有效分值）必须只有一个合并点**：种子是代码事实（可审计、随版本换代）、覆盖是数据事实（家长意图、跨部署存活），两者必须在唯一一处合并，任何消费方都只消费合并结果。

**改法**：§5.4 数据行在保留需求面镜像句逐字不动的前提下，把「预置分值覆盖」登记为 state 承载的事实之一并点明配置形态；§5.4 尾段把覆盖列入逻辑事实清单，并新增一段合并规则（合并点唯一、只承载分值、缺席即种子不迁移、显式值跨换代存活、校验同尺、损坏 fail-loud、直读路径同规则、改值零分录只 bump revision）。`spec 关系 = within-spec`（可配性与不可删/唯一激活/零分录语义）+ `spec-silent`（覆盖映射的具体键名与 JSON 形状）。

替换后（`docs/architecture.md:292` 生命周期格，逐字；镜像句「预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100」逐字保留，只在其前后增列事实与配置形态）：

```text
云端持久；保存分录、激活目标、自定义目标、预置分值覆盖、revision 与命令回执；预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100；配置形态 = 代码内出厂种子 + state 内稀疏覆盖，覆盖键缺席即按当前种子解释、不写回（合并规则见本节尾段，决策本体 = ADR-020）
```

替换后（`docs/architecture.md:307` 逻辑事实句，逐字）：

```text
激活目标 id、自定义目标、预置分值覆盖（预置 id → 分值的稀疏映射）、revision 和命令回执。
```

替换后（`docs/architecture.md:307` 不变量句，逐字；原句逐字保留并在其后接合并规则与改值不变量）：

```text
预置目标删除拒绝，激活自定义目标删除拒绝，目标切换不改历史分录。**预置目标的有效分值 = 代码内出厂种子被覆盖映射逐项替换后的结果**：合并点唯一在 points.py——目标列举、激活目标解析与 points_home / points_ledger 权威载荷生产共用同一合并结果，front、QQ skill 与板侧问答不得各自硬编一份预置默认分值；覆盖只承载分值，名称与场景美术恒由代码内种子拥有、不落 state（避免同一事实两处存储，也堵住「改预置名/换预置图」这条需求未开放的路）；覆盖键缺席的旧 state 按当前种子解释，**不做一次性写盘迁移**，故出厂种子换代对未显式改过的项立即生效、对已显式改过的项以其覆盖值为准（家长显式改过的值即使恰等于当时种子也保留，跨种子换代存活）；覆盖取值与自定义分值同一把尺（5–200 正整数，bool / float / 字符串一律拒），键不在预置 id 集合内 = 状态损坏，fail-loud 拒绝加载、不静默退回种子（静默退回会把家长配的值悄悄改掉，并连带改掉兑换门槛）；任何直读 state 文件的路径（如板侧问答的兜底读源）必须按同一「种子 + 覆盖」规则解释预置分值，prompt / skill 面出现的出厂分值字面属该种子的渲染副本，随种子换代同批刷新（ADR-001 三面相等）。预置分值改值不产生分录、不改余额，只 bump revision 并触发既有恢复推送（ADR-020）。
```

**交实现面的状态形状（示意，非落地文本、不进 canonical、不参与 cite 对账）**——推荐键名 `preset_points`，稀疏映射、只在非空时落盘，与既有 `targets` / `active_target` / `receipts` 三族可选键同纪律：

```json
{
  "revision": 7,
  "balance": 42,
  "entries": [
    {"id": "pt_9f...", "delta": 42, "reason": "主动洗碗",
     "occurred_at": "2026-11-25T19:10:00+08:00",
     "balance_before": 0, "balance_after": 42}
  ],
  "targets": [
    {"id": "target-3a...", "name": "看海", "points": 60, "asset": "sc-flag"}
  ],
  "active_target": "preset-playground",
  "preset_points": {"preset-playground": 120},
  "receipts": {"target:qq:20261125191000:ab12": {"id": "preset-playground",
    "kind": "target-set-points", "target": {"id": "preset-playground",
    "name": "游乐场", "points": 120, "asset": "sc-wheel"},
    "balance": 42, "revision": 7}}
}
```

读法三条（实现面据此写冻结验收）：① 上例的有效预置四项 = 巧克力 20 / 看电影 30 / **游乐场 120（覆盖生效）** / 礼物 50，未出现在 `preset_points` 里的三项恒取代码内种子；② 删掉 `preset_points` 整键即回到「全按种子」的出厂解释，旧 state 文件（无此键）读进来行为完全不变——这就是向后兼容的落点，不需要迁移脚本；③ `receipts` 里 `target:` 前缀的第四种 kind 只是示意，回执命名空间与 kind 字面归实现面（约束见 T3：同族前缀隔离、同 command_id 重放返回首次结果）。

目标文件：`docs/architecture.md`（改）

### T2 · points.py 组件职责行补「合并单源」，把双源防线写进组件面

**问题**：§5.1.2 的 points.py 组件行只写了「唯一确定性 writer」与「两个入口共享全部不变量」，讲的是**写**的单源；预置分值变成种子 + 覆盖两段之后，新增的风险面是**读**的单源——合并逻辑若被复制一份到 front、QQ skill 或板侧问答 prompt，写入仍然只有一支笔，但「有效分值是多少」会出现多个答案。组件行不补这句，实现面就没有架构级的禁止依据。

**证据**：原文（`docs/architecture.md:207` §5.1.2 组件行尾句，逐字）：

```text
设备语音经 front API、QQ 经同模块 CLI 进入，两个入口共享全部不变量，不各写一套。 |
```

已存在的反面实例（起草期实读，非本批 manifest 目标）：`server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md:22` 与 `:26` 把「缺 `active_target` 键 = 出厂默认目标「游乐场」40 分」写死在 prompt 面，`:30` 的示例话术同样写死 40；覆盖机制上线后，这段字面会让板侧问答在家长改值后仍报旧分值（模型无法 import 代码常量，只能照 prompt 字面说）。front 侧则相反、是正面先例：`server/gateway/front/front_app.py:918-934` 的积分语境摘要显式声明「刻意不 hard-code 任何权威值：全部取 points.py 当前状态」，因此 front 零改动即自动跟随。

**根因**：单 writer 纪律只约束写路径；「同一事实只有一个合并点」是读路径的对偶纪律，261103 批没有预置可配面，因此没有写下来。

**改法**：在 §5.1.2 points.py 行的尾句之后接一句读侧单源纪律，点名三类消费方（front / QQ skill / 板侧问答）不得各自硬编预置默认分值。`spec 关系 = within-spec`（单 writer 与只读边界）+ `spec-silent`（合并函数归属）。

替换后（`docs/architecture.md:207` 组件行尾句，逐字）：

```text
设备语音经 front API、QQ 经同模块 CLI 进入，两个入口共享全部不变量，不各写一套。预置目标分值的「代码内出厂种子 + state 内覆盖」合并单源也在本模块：目标列举、激活目标解析与权威载荷生产共用同一合并结果，front、QQ skill 与板侧问答等消费方只消费合并后的有效分值，不得各自硬编一份预置默认分值（ADR-020）。 |
```

目标文件：`docs/architecture.md`（改）

### T3 · 场景⑥E 补「改预置分值」的运行行为：只认 id、只改分值、零分录、只 bump revision、同值 no-op

**问题**：§5.2 场景⑥E 是目标配置的端到端行为权威，现在只覆盖新增 / 切换 / 删除三件事。改预置分值这条新路径若不写进场景⑥，实现面就没有可依据的行为口径：谁解析奖励名、区间尺度是哪一把、要不要产分录、要不要 bump revision、设备端怎么知道要重画刻度、重复提交怎么处理——每一个都可能被实现成另一个样子（尤其「不 bump revision」会直接让设备端停在旧刻度，违 S-F6.5 AC5）。

**证据**：原文（`docs/architecture.md:242` 场景⑥E 首句，逐字；本行内的两个子串锚分列如下）：

```text
E. 目标配置：QQ 新增/切换/删除自定义目标均走 points.py。
```

原文（`docs/architecture.md:242` 场景⑥E 中段至句尾，逐字；与上一块同行、互不重叠）：

```text
自定义分值只接受 5–200 正整数。切目标只改激活配置，不自动产生兑换分录，历史兑换名目保持原快照。
```

设备端联动无需新增机制的实证（起草期实读）：`firmware/main/display/points_page.c:1203-1213` 的 `kidpal_points_scale_x(target_points, points, track_w, x_out)` 与 `firmware/main/display/kidpal_render_node.cc:1090/1104/1133` 全部以帧内 `target_points` 为分母画实线长度、四等分刻度与场景标位置，固件生产面**零处**硬编 40（`points_page.h:31` 的 `KPTS_ENTRY_AT_CAP 40` 是分录条数上限，与分值无关）；推送侧 `server/gateway/front/front_app.py` 的 revision 观察缝以 revision 变化为唯一触发。故「改值 → bump revision → 既有恢复推送 → 设备按新 `target.points` 重画刻度与门槛」全程复用既有链路，零新增端云形状。

需求面口径 = `docs/requirements.md:755`（S-F6.5 AC5）与 `:739`（S-F6.4 AC6：说清奖励名 + 新分值才执行，歧义与越界一次性普通文本报错、不追问）。

**根因**：⑥E 原文把「目标配置」等同于「自定义目标的增删切」；预置分值进入可配面后，配置动作多出第四类，且它的副作用形状与前三类不同（不动 balance、不动 entries、只动配置与 revision），必须显式写清，否则实现面容易照 add/redeem 的形状给它配一条分录。

**改法**：⑥E 首句把改值并入「均走 points.py」的执行器单源；中段补尺度与「只认 id、只改分值」两条约束（名称→id 的解析归 QQ skill 先读只读列举，执行器不做模糊匹配——与既有 target-switch / target-delete 的 id 纪律同族）；尾段补零分录、只 bump revision、设备端联动、同族幂等与同值 no-op。`spec 关系 = within-spec`（AC5/AC6 全部行为）+ `spec-silent`（子命令字面、回执字段名、kind 字面、日志 event 名）。

替换后（`docs/architecture.md:242` 首句，逐字）：

```text
E. 目标配置：QQ 新增/切换/删除自定义目标与修改预置目标分值均走 points.py。
```

替换后（`docs/architecture.md:242` 中段至句尾，逐字；原句逐字保留并接续）：

```text
自定义分值只接受 5–200 正整数，预置分值改值同一把尺（5–200 正整数，bool / float / 字符串一律拒）且**只改分值**——名称、场景美术与预置数量固定不变、预置项仍不可删；改值命令**只接受预置目标 id**，对自定义目标 id 与未知 id 一律语义拒绝（自定义目标的分值不在可改面内，要改须先删除再新增，激活中的还要先切换）；执行器只认目标 id，奖励名到 id 的解析由 QQ skill 先读只读列举取得，执行器不做模糊匹配、不按名称猜目标。切目标只改激活配置，不自动产生兑换分录，历史兑换名目保持原快照；改预置分值同样**零分录、不改余额**，只 bump revision，由 front 既有 revision 观察缝推 points_home 恢复帧（restore 语义：只填缓存不抢前台）——激活项改值后设备端进度线刻度与兑换门槛随新分值更新，非激活项改值只体现为 revision 变化、设备端画面不变。改值与既有目标命令同族幂等：同一 command_id 重放返回首次结果、不重复 bump revision；新分值与当前生效分值相同 = 幂等 no-op（不写盘、不 bump revision、回执如实标未变更），与「删除已不存在 id 回执 deleted=false」「短窗去重回执 duplicate=true」同属诚实 no-op 回执族，不得为了让家长「看到成功」而伪造一次写入。
```

**交实现面的命令语义（设计载荷，字面归实现批）**：推荐子命令 `target-set-points --target-id ID --points N --command-id ID`，回执 kind 取同一 token（与既有 `target-add` / `target-switch` / `target-delete` 三族的「动词即 kind」形态一致）。**不推荐 `target-edit`**：edit 会暗示名称与美术也可改，而需求明确只开放分值，命名不该给出需求没开的口子。回执字段沿用 K4 冻结纪律「target 回执禁带 `delta=` / `entry_id=`」（防模型误读为记账），推荐 `points target-set-points ok target_id= name= points= balance= revision= command_id=`，其中 `balance=` 是「改值没扣分」的可对账事实（与 target-switch 回显 balance 同理）；同值 no-op 追加 `unchanged=true`。退出码沿用三分：0 成功（含 no-op）、1 语义拒绝（非预置 id / 越界 / 非整数——零写入、说明写 stderr）、2 用法错误（缺旗标 / 未知旗标）。区间常量必须与自定义目标共用同一把尺的单一常量源，不得复制第二份 5/200 字面（现有常量名以 CUSTOM_ 前缀命名，实现批宜一并正名为目标级共用常量，属实现面重命名、不进 canonical）。

目标文件：`docs/architecture.md`（改）

### T4 · 运维面登记出厂种子换代语义与线上收口三步（含临时自定义项）

**问题**：本批把游乐场出厂种子从 40 改到 100，这既是代码事实换代，也牵动一台在役设备的既有 state：线上现存一项为凑 100 分目标而手工新增的自定义「游乐场 100」且处于激活态（spine q5 已裁收口方式）。换代语义（旧 state 无覆盖键怎么解释）与收口顺序（先切激活再删自定义，否则删除被拒）目前无处登记；不写下来，实现批极可能顺序颠倒（删除激活中目标会被执行器拒绝）或干脆手工编辑 state 文件（违反单 writer 纪律）。

**证据**：§5.3.3 运维面现有六条（overlay 渲染 / 部署后核验三件 / 漂移告警语义 / 证书 / 提醒 cron / 已知怪癖），无一条覆盖积分目标配置；原文（`docs/architecture.md:281` 末条，逐字；本 T 的新条以它为定位锚）：

```text
- **已知怪癖**：容器 healthcheck 恒 unhealthy（镜像内无 ss/netstat）；引擎健康以标记行 + 设备可建连为准。
```

删除顺序约束的机制依据 = `server/gateway/points.py:994-997`：激活中的目标删除被拒并要求先切换（`delete_target refuses active target ... switch to another target first`）。spine q5 ruling 逐字：「实现上线并确认预置游乐场为 100 后，删除该自定义项并把激活目标切回 preset-playground；在此之前保留以维持设备端 100 分目标。」

**根因**：架构文档把「部署后核验」写成了引擎补丁与端口的核验清单，没有把**数据面换代**当作运维面的一等公民；而预置分值可配之后，出厂种子换代成了一个会反复发生的运维动作（下次改默认值同样要走这条路径），需要一条可复用的口径而不是一次性备注。

**改法**：§5.3.3 末尾追加一条运维条目，写清三件事：① additive 可选键 + 缺席即种子的换代语义（明确「不跑一次性数据迁移、不改写既有分录 / 回执 / 自定义目标」）；② 线上收口三步与其不可换序的理由；③ 收口完成的证据形态（全部为只读回执与设备端可见事实，不以「改过文件」为证据）。`spec 关系 = within-spec`（spine q5 ruling）+ `spec-silent`（子命令字面）。

追加（oldStr = 上方锚块即 `docs/architecture.md:281` 该条全文〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + 本块；即新条紧接 §5.3.3 末条之后成为该节第七条）：

```text
- **积分目标配置的出厂种子换代与线上收口（`261125-arch-review-preset-points-config`）**：预置分值覆盖是 `points/state.json` 的 additive 可选键，旧 state 无该键即按当前代码内出厂种子解释——**部署不跑一次性数据迁移、不改写既有分录 / 回执 / 自定义目标**，故出厂种子换代（本批 = 游乐场 40→100）对未显式改过该项的既有账本在下一次读取时即生效，对已显式改过的项以其覆盖值为准；这条口径对以后每一次改出厂默认值同样适用。线上收口三步（顺序不可换，全部经 points.py CLI、**零手工编辑 state 文件**）：① 部署后先只读列举核对预置游乐场已为 100；② 把激活目标切回 `preset-playground`（切目标零分录、不改余额）；③ 删除此前为凑 100 分目标而临时新增的自定义「游乐场」项——必须②在③前，因为激活中的目标删除被执行器拒绝。收口证据 = 只读列举里预置游乐场 100 在场且该自定义项不再出现、`show` 回执的激活目标 id 为 `preset-playground`、设备端积分页进度线刻度显示到 100（恢复推送、不抢前台）；三项齐备才算收口，「已经改过文件」不是证据。
```

目标文件：`docs/architecture.md`（改）

### T5 · 新增 ADR-020 记录种子/覆盖两段式、零分录改值与覆盖不入契约的取舍

**问题**：本批做的三个选择——覆盖用稀疏映射而不是把预置整体落盘、换代用惰性解释而不是迁移脚本、改值 bump revision 而不是新增端云消息——都是实现期容易被局部便利推翻的长期决策，且每个都有一条看起来更省事的反面路线（把预置写进 state、跑一次迁移、给改值加个新帧）。只改组件行与数据行不能保存「为什么不那样做」的理由。

**证据**：`docs/decisions/ADR.md` 现行末条 = ADR-019（起草期机械枚举：`grep -c "^## ADR-" docs/decisions/ADR.md` = 19；`grep -c "ADR-020"` 三份 canonical 文件均为 0，故本批新号 = ADR-020）。ADR-018 已承载积分账本的单 writer 与分页决策，但未涉及目标配置的可配面；ADR-001 的「渲染面 == 声明面 == 被测面」为「prompt / skill 面的出厂分值字面随种子同批刷新」提供既有不变式。

**根因**：需求面只钉「可配、只改分值、零分录、联动」，不钉存储形态与换代机制；这些是架构取舍，按本仓三份分工句「决策本体归 ADR.md」，必须落成 append-only 的决策条目，否则下一次改出厂默认值时同样的争论会重来一遍。

**改法**：在 `docs/decisions/ADR.md` 文件尾 append ADR-020（五小节固定格式），既有 ADR-001~019 零改、编号零跳号（基线 C 实证 ADR-020 三文件零命中、末条为 ADR-019）。逐字文本即下方追加块——**只此一份**，不在 §6 另附副本（两份逐字文本必然漂移，落地以本块为唯一装配来源）。`spec 关系 = within-spec`；存储形态与换代机制为 `spec-silent` 的架构裁量。

追加（oldStr = ADR-019 末行尾部子串「重评触发 = 真机出现「孩子隔了很久再说话，小伴把上一段语境当成当前话题」的可复现实例。」〔起草期 `grep -cF` 实测命中 = 1〕，newStr = 该 oldStr + CRLF + CRLF + 本块；即 append 到 `docs/decisions/ADR.md` 文件尾、既有 19 条零改，多行 newStr 按基线 F 用 CRLF）：

```text
## ADR-020 · 预置奖励目标分值 = 代码内出厂种子 + state 内稀疏覆盖；改值零分录、只 bump revision；覆盖不入端云契约

- **日期**：2026-11-25（`261125-arch-review-preset-points-config` 架构+契约面 Track B；行为输入 = requirements v1.72 S-F6.5 AC1/AC5 + S-F6.4 AC6，均 frozen；human 2026-11-24/25 原话与拍板见 spine `delivery/intake/261124-preset-points-config.md`）
- **决策**：① 预置四项目标的 **id、名称、场景美术与数量**继续由代码内出厂种子单源拥有、不可改不可删；**分值**改为「出厂种子 + 运行时覆盖」两段式——覆盖以稀疏映射（预置 id → 分值）持久化在 `points/state.json` 的 additive 可选键里，写者仍只有 points.py。② 有效分值的**合并点唯一在 points.py**：目标列举、激活目标解析与 points_home / points_ledger 权威载荷生产共用同一合并结果，front、QQ skill 与板侧问答只消费合并后的值；覆盖键缺席即按当前代码内种子解释，**不做一次性写盘迁移**，故出厂种子换代对未显式改过的项立即生效、对已显式改过的项以其覆盖值为准，且家长显式改过的值即使恰等于当时种子也保留（跨换代存活）——**这半句是本批的实施口径而非定案语义**：human 2026-11-26 裁「暂不定死、先让设备用起来观察」，长期口径（保留 vs 归一化删键）归 debt `TECH-261126-preset-override-seed-equal-semantics`，重评触发 = 下一次预置种子换代或积分目标配置架构批。③ 改值命令与既有目标命令同族：**只接受预置目标 id**（自定义目标 id 与未知 id 一律语义拒绝——自定义项要改分值须先删除再新增，激活中的还要先切换）、执行器只认 id 不认名称（奖励名 → id 由 QQ skill 先读只读列举取得，执行器不做模糊匹配）、只改分值、区间与自定义目标同一把尺（5–200 正整数，bool / float / 字符串一律拒）、**零分录、不改余额、revision +1**，由 front 既有 revision 观察缝推 points_home 恢复帧带动设备端进度线刻度与兑换门槛；同一 command_id 重放返回首次结果、不重复 bump revision；新分值与当前生效分值相同 = 幂等 no-op（不写盘、不 bump、回执如实标未变更），与 `deleted=false` / `duplicate=true` 同属诚实 no-op 回执族。④ 覆盖键的取值违约（越界、非整数、键不属预置 id 集）一律 fail-loud 拒绝加载，不静默退回种子——静默退回会在家长不知情时改掉兑换门槛。⑤ 本批把游乐场出厂种子由 40 改为 100（requirements v1.72 S-F6.5 AC1）。⑥ 覆盖映射属 state 内部存储结构，**不进端云契约**：wire 上仍只有 `points_home.data.target.points` 这一个「当前生效分值」正整数，设备与模型都不感知「种子 / 覆盖」之分；改值命令是云端内部 CLI 面，与既有三个 target 动词同样不入 wire 契约。
- **理由**：需求已把预置分值定为可配置的正常使用面（改值不再走需求变更），而现状把四项分值写成实现内冻结常量，任何改值都要改代码 + 重钉多份冻结验收与 host 夹具 + 重新部署（起草期机械枚举 = 17 文件 106 行字面耦合），与「可配置」的需求语义直接冲突。两段式（种子在代码、覆盖在数据）让「出厂默认」仍是可审计、可随版本换代的代码事实，又让家长改值成为纯数据动作；合并点唯一保证不会出现第二份预置默认值——本仓已在板侧问答 skill 里发现硬编「缺键 = 游乐场 40 分」的字面，覆盖上线后这类字面会直接报旧值，故读侧单源纪律必须与写侧单 writer 纪律成对写下。缺席即种子的惰性解释沿同模块三族可选键（`targets` / `active_target` / `receipts`）的既有先例，旧 state 零迁移可读。改值零分录是需求硬约束（改值不是记账事件、不动余额）；只 bump revision 则复用既有「revision 变化 → 恢复推送」缝，设备端刻度与兑换门槛自动跟随，无需新增任何端云消息或 display 形状（固件生产面本就以帧内 `target_points` 为分母动态换算、零硬编分值，故设备侧零改动）。覆盖不入契约是因为 wire 消费方只需要「当前生效分值」，把种子/覆盖之分暴露到端云面会诱导设备与模型各自实现合并逻辑，正是本决策要消除的双源。
- **备选与放弃原因**：① **把预置四项整体落盘成 state 里的完整目标对象**（与自定义同形）——放弃：名称与美术会同时存在代码与 state 两处，任一被改写即产生「预置项被改名 / 换图」这条需求未开放的语义，且出厂种子换代无法生效（盘上旧值恒胜），与 requirements「名称、场景美术与预置数量固定」冲突。② **一次性迁移脚本把当前种子值写进每个既有 state**——放弃：等于把出厂默认固化成每台设备的数据，此后每次换代都要跑迁移，而迁移写盘本身就是数据损坏面；也与本模块既有纪律「可选键缺席 = 出厂态」相反。③ **覆盖值等于种子时归一化删键**——本批不采：家长显式表达过的值会在下一次种子换代时被静默改成新种子，丢失「这是家长定的」这一事实（human 2026-11-26 裁：暂按「保留」实施、语义待观测，debt = `TECH-261126-preset-override-seed-equal-semantics`，重评归下一次 `/arch-change`；两种写法在下一代种子到来前行为等价，故本批选保守侧不构成不可逆承诺）。④ **改值不 bump revision**——放弃：front 的推送缝以 revision 变化为唯一触发，不 bump 就不推送，激活项改值后设备端刻度与兑换门槛会停在旧值，直接违 S-F6.5 AC5。⑤ **为改值新增端云消息或 display 字段**——放弃：既有 points_home 恢复帧已携带 `target.points`，新形状是纯增量成本且违反契约面最小化。⑥ **把预置分值配置开放给设备端**——放弃：requirements 明定「设备端不设目标、配置只走 QQ 家长通道」。⑦ **同时开放自定义目标改值**——放弃：需求面无此 AC，扩了就是架构面暗改需求（human 2026-11-26 裁 = 只预置 + 登记诉求，账本条目 = `REQ-261126-custom-target-points-edit`，owner = `/requirement-change`；将来若要做，先回需求面补 S-F6.5 AC2/AC5 与 S-F6.4 命令面，本决策的状态模型与命令形态无需改动即可承接）。⑧ **提供「恢复出厂默认」命令**——放弃：需求面无此 AC，且「说一个数值」与「说恢复默认」对家长成本相同（human 2026-11-26 裁 = 本批不做；未另立 debt 条目，重评触发见本批 PROPOSAL §6 留根，与备选③ 的 debt 相邻、届时一并评估）。
- **关联**：requirements v1.72（S-F6.5 AC1/AC5、S-F6.4 AC5/AC6、S-F6.3 AC3、S-F6.1 AC2 与 §9 v1.72 行）；arch §5.1.2 points.py 组件行（读侧合并单源）/ §5.2 场景⑥E（改值运行行为）/ §5.3.3（出厂种子换代与线上收口三步）/ §5.4 数据行与尾段（覆盖为逻辑事实 + 合并规则 + 直读路径同规则）；契约 §1.3⑦⑧ 示例载荷与 §1.3⑦ 字段约束句、§1.4 `redeem_points` 行示例同批改值（wire 形状零改动，四分类初判 = `ACCOMPANIES_SPEC_CHANGE`）；ADR-018（积分账本确定性单 writer 与分页）——本条是其目标配置面的延伸；ADR-001（渲染面 == 声明面 == 被测面）——支撑「prompt / skill 面的出厂分值字面随种子换代同批刷新」；ADR-002 / ADR-004（可机判性切分、确定性计算归代码）——支撑「合并与校验归 points.py、名称到 id 的语义解析归 skill」；spine = `delivery/intake/261124-preset-points-config.md`（q1–q5 全部 resolved）；本批 human 裁定衍生的两条账本条目 = `docs/debt/requirement/REQ-261126-custom-target-points-edit.md`（自定义目标分值可编辑诉求，deferred / SHOULD / owner = `/requirement-change`）与 `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`（覆盖值等于种子时保留 vs 归一化，deferred / COULD / owner = architect，下一次 `/arch-change`）；实现面（points.py 状态模型与改值子命令、12 个文件的冻结验收与 host 夹具换代、两个积分 SKILL.md 与 workspace-kidpal AGENTS.md 的字面刷新、线上收口三步）交 `/triage-change` + dev-loop，不在本批。
```

目标文件：`docs/decisions/ADR.md`（改，文件尾 append）

### T6 · 契约包三节：§1.3⑦⑧ 与 §1.4 示例载荷随种子换代，并补「不得硬编目标分值」的消费方约束

**问题**：契约 §1.3⑦⑧ 的示例载荷仍写游乐场 `"points": 40` 与一条 `"delta": -40` / `"balance_before": 63` 的兑换分录，§1.4 `redeem_points` 行示例仍写 `"points":40`。requirements v1.72 已把出厂默认改为 100，需求面批明确把这块留给本批。三处若不改，契约示例与需求面出厂默认直接矛盾；更实际的传导是：这些示例是固件 host 冻结夹具的逐字来源（`firmware/main/test/points_spike.acceptance.c:607-634` 注释自陈「§1.3⑦ 示例」、`firmware/main/test/reward_goal_config.acceptance.c:446-450` 自陈「出厂样本帧（K0 冻结件同形）」），示例漂移会顺着夹具把「出厂默认 40」这个已废事实继续钉进设备侧回归网。另一面，契约现在没有任何一句禁止消费方硬编目标分值——而 prompt 面已经出现了这种硬编（T2 证据），需要在契约面把这条约束立起来。

**证据**（起草期机械枚举 + 严格解析，命令与输出见 §5 基线 D / E）：`docs/contracts/interface-contract.md` 全文 `40` 值命中恰 4 行 = `:175`（⑦ `target.points`）、`:181`（⑦ `recent[0].delta`）、`:208`（⑧ `items[0].delta`）、`:244`（§1.4 `redeem_points` 示例）；12 个 `json` 围栏中 `points_home`（第 9 块）与 `points_ledger`（第 10 块）严格可解析且算术自洽（`balance_before + delta == balance_after`、`balance_after == balance`），故示例改值必须保持自洽（123 − 100 = 23）。原文（`docs/contracts/interface-contract.md:192` 字段约束句子串，逐字）：

```text
`target` 恒为当前唯一激活目标，`points` 为正整数，`asset` 只能取 `sc-choco/sc-movie/sc-wheel/sc-gift/sc-flag`；
```

原文（`docs/contracts/interface-contract.md:244` §1.4 示例子串，逐字）：

```text
`data={"action":"redeem_points","points":40}`
```

**根因**：契约示例既是形状说明又是事实上的夹具母版，因此示例里的取值会被下游当成权威事实复用；需求面换代时示例没有同批跟随，就产生了 spec↔contract 的取值漂移（不是形状漂移）。而「消费方不得硬编目标分值」这条约束过去不需要写——预置分值是常量，硬编也恰好正确；可配之后硬编就变成缺陷，约束需要显式化。

**改法**：四处示例取值同批改（⑦ `target.points` 40→100；⑦ `recent[0]` 与 ⑧ `items[0]` 的 `delta` −40→−100、`balance_before` 63→123，`balance_after` 与顶层 `balance` 23 保持不变以维持自洽）；§1.3⑦ 字段约束补「当前生效分值 + 预置分值可由家长通道配置 + 消费方不得硬编」一句；§1.4 `redeem_points` 行示例 40→100；§1.3 末尾追加一条契约变更记录（沿本文件既有记录的形态与落点惯例：记录段紧邻所触小节。**计数按 R1 F1 订正**：起草期 `grep -cF "（契约变更记录" docs/contracts/interface-contract.md` 实测全文 **13 条**，其中落在 §1.3〔`:44`–`:230`〕内 **7 条** = `:89`/`:90`/`:111`/`:112`/`:113`/`:131`/`:163`，另 §1.4 末 2 条〔`:248`/`:250`〕与 §四 末 4 条〔`:360`/`:362`/`:364`/`:366`〕；本批新条成为 §1.3 内第 8 条。v1.1 前稿写「既有四条」是错的——只数了 §四 尾部那一簇、漏了 §1.3 与 §1.4 的记录段，属未对全文件做机械枚举就落量化声明）。**wire 形状零改动**：无新增字段 / view / 控制动作 / 私有消息，`target` 四键、分录六键、`asset` 闭集、restore 语义、分页规则全部不变；改值命令是云端内部 CLI 面（QQ skill → points.py），不是端云 wire 面，故不入契约——与既有 `target-add` / `target-switch` / `target-delete` 三个命令同样不在契约内（起草期核实：契约全文零处提及这三个动词），本批不为此开新例。

**契约包三节**（字段名沿 architect-reviewer 输出格式）：

**proposedContractDiff**：

- **displayBlock**：§1.3⑦ `points_home` 示例 `target.points` 40→100、`recent[0].delta` −40→−100、`recent[0].balance_before` 63→123；§1.3⑦ 字段约束句补「`points` 为该项当前生效分值（预置目标分值可由家长通道配置，示例值不是固定出厂默认，消费方不得硬编任何目标分值——设备端进度线刻度与兑换门槛一律按本字段伸缩）」；§1.3⑧ `points_ledger` 示例 `items[0].delta` −40→−100、`items[0].balance_before` 63→123；§1.3 末尾追加契约变更记录一段。形状、字段名、类型、闭集与 restore 语义零改动。
- **controlAction**：§1.4 `redeem_points` 行示例 `{"action":"redeem_points","points":40}` → `{"action":"redeem_points","points":100}`；该行的规范句「points 必须等于当前激活目标分值」逐字不动（它本就是动态口径，是本批示例改值的依据）。`add_points` 行、网关决定类分型、relay/self_push 分流零改动。
- **shimApi / §四 端云协议剖面**：未触，不携 diff——改值不新增上行或下行消息，设备端经既有 `points_home` 恢复帧获知新分值。
- **strokeFormat（D3）/ scheduleMD（B1）**：未触，不携 diff。

逐字锚与替换后文本见本节下方四个块。

**impact**：契约消费方影响面 = ① 固件 host 冻结夹具三件（`points_spike.acceptance.c` / `points_device_ui.acceptance.c` / `reward_goal_config.acceptance.c`）中以契约示例为母版的字面帧与断言，须随示例同值换代（这些夹具是自洽字面帧 + 自洽断言，**不会因代码改值自动变红**，因此属于「不红但语义陈旧」——`reward_goal_config.acceptance.c:32` 自陈其覆盖意图为「出厂态回归：默认游乐场 40」，若不跟着改，这条回归就再也抓不住出厂默认漂移，属验收断言强度低于契约的既有风险族）；② 板侧解析生产面零影响（`points_page.c` 按帧内 `target_points` 动态换算，无硬编分值）；③ front / display_schema 零影响（形状 floor 只校验 `target` 四键在场与整数性，不校验取值）；④ prompt / skill 面的分值字面三处（QQ write skill 的 `redeem` 示例与报错话术、板侧 answer skill 的兜底读源规则与示例话术、workspace-kidpal `AGENTS.md` 的 redeem 薄意图示例）须随批刷新，按 ADR-001 三面相等与实现批同批落地。全部实现与夹具换代归 `/triage-change` + dev-loop，本批不落代码、不动夹具。部署顺序无新增约束（wire 形状零改动，旧固件与新固件对同一帧的解释完全一致）。

**validationPlan**：canonical 落地侧 = 契约示例严格 JSON 解析 + 算术自洽断言（`balance_before + delta == balance_after` 且 `balance_after == balance`）、旧值零残留与 new 值恰次数的正反配对断言、`contract-lint.mjs` warning 集合不扩大、三文件真实 diff 范围核对、`pre-merge-escalation-gate.mjs` 三件联立凭据；详细命令与预期见 §5 第 7/9/10/12 项。实现侧 = 状态模型与改值命令的正反验收、设备端刻度与兑换门槛联动的真机取证、冻结验收与夹具换代后五件 server 验收 + 三件 host + 四件 units 全绿、线上收口三步的只读证据；见 §5 第 14–18 项（明确标注为下游实现契约，不是本文档批的假绿灯）。

**CDQ / debt 登记（主线程账本动作，非本批 manifest 目标）**：reviewer 给出正式四分类后，主线程按 `.claude/references/contract-change-evidence.md` 决定是否在 `docs/debt/contract/` 登记条目（机读 `fourClass` 取正式裁定值、`loopEvidence` 指本 changeId 与 landing-verdict 结果摘要）；起草 agent 不写 debt 账本。

原文（`docs/contracts/interface-contract.md:175` §1.3⑦ 示例 `target.points` 行，逐字；单行锚，全文恰 1 命中）：

```text
      "points": 40,
```

原文（`docs/contracts/interface-contract.md:178-184` §1.3⑦ 示例 `recent` 块起段，逐字；多行锚，装配须按基线 F 用 CRLF）：

```text
    "recent": [
      {
        "id": "pt_01J...",
        "delta": -40,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 63,
```

原文（`docs/contracts/interface-contract.md:205-211` §1.3⑧ 示例 `items` 块起段，逐字；多行锚，装配须按基线 F 用 CRLF）：

```text
    "items": [
      {
        "id": "pt_01J...",
        "delta": -40,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 63,
```

替换后（§1.3⑦ `target.points`，逐字）：

```text
      "points": 100,
```

替换后（§1.3⑦ `recent` 块，逐字；`balance_after` 与顶层 `balance` 23 不动，123 − 100 = 23 保持自洽）：

```text
    "recent": [
      {
        "id": "pt_01J...",
        "delta": -100,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 123,
```

替换后（§1.3⑧ `items` 块，逐字）：

```text
    "items": [
      {
        "id": "pt_01J...",
        "delta": -100,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 123,
```

替换后（§1.3⑦ 字段约束句，逐字；原句三部分逐字保留，只在 `points` 一项内插入生效分值与禁硬编约束）：

```text
`target` 恒为当前唯一激活目标，`points` 为正整数且为该项**当前生效分值**（预置目标的分值可由家长通道配置，示例值不是固定出厂默认；消费方不得硬编任何目标分值——设备端进度线刻度与兑换门槛一律按本字段伸缩，云端兑换校验一律按 points.py 当前合并结果），`asset` 只能取 `sc-choco/sc-movie/sc-wheel/sc-gift/sc-flag`；
```

替换后（§1.4 `redeem_points` 行示例子串，逐字）：

```text
`data={"action":"redeem_points","points":100}`
```

追加（oldStr = `docs/contracts/interface-contract.md:229` 的 §1.3⑧「生产纪律」条全文〔起草期 `grep -cF` 实测命中 = 1，逐字保留不改一字〕，newStr = 该锚条 + CRLF + CRLF + 本块；落点 = §1.3 末尾、`### 1.4` 之前，与本文件既有契约变更记录的落位惯例一致〔记录段紧邻所触小节；计数见本 T 改法段：全文 13 条、§1.3 内 7 条，本条为 §1.3 内第 8 条〕）：

```text
（契约变更记录：2026-11-25 经 `/arch-change` 批准（`261125-arch-review-preset-points-config`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§1.3⑦⑧ 示例载荷与 §1.4 `redeem_points` 行示例随预置游乐场出厂分值 40→100 同批改值（`target.points` 40→100、示例兑换分录 `delta` −40→−100、`balance_before` 63→123；示例内部算术保持自洽 = 123 − 100 = 23 = `balance`），并在 §1.3⑦ 字段约束补「`points` 为当前生效分值、预置分值可由家长通道配置、消费方不得硬编目标分值」一句。**wire 形状零改动**：无新增字段 / view / 控制动作 / 私有消息，`target` 四键与分录六键形状、`asset` 闭集、restore 语义、keyset 分页规则全部不变；预置分值的「代码内出厂种子 + state 内覆盖」存储形态属 points.py 内部结构，按 §1.3⑦ 生产纪律与 arch §5.4 尾段不入契约；改预置分值的命令面是云端内部 CLI（QQ skill → points.py），与既有 `target-add` / `target-switch` / `target-delete` 同样不入 wire 契约。行为权威 = requirements v1.72 S-F6.5 AC1/AC5 + S-F6.4 AC6；架构同批 = arch §5.1.2 / §5.2 场景⑥E / §5.3.3 / §5.4；ADR-020 同批落；随 `261125-arch-review-preset-points-config` 同批原子落地，见 delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md。）
```

目标文件：`docs/contracts/interface-contract.md`（改）

### T7 · 头部 frozen 指针刷新与 §12 定稿记账

**问题**：architecture 头部定名行仍写「需求 = requirements.md，v1.71 frozen，2026-11-04」，而需求面已于 2026-11-24 frozen v1.72；§12 变更记录也还没有本批 changeId 行。前者是漂移的指针，后者是本仓架构内容变更的**定稿标记**（`launchPreconditions` 的「支撑语义 → architecture 已冻结」判据 = §12 对应 changeId 行在场），缺行等于本批没有定稿凭据。

**证据**：原文（`docs/architecture.md:7` 定名行内子串，逐字）：

```text
（需求 = requirements.md，v1.71 frozen，2026-11-04）
```

`docs/requirements.md:7` 现行 = 「当前版本 **v1.72**」，§9 版本表首行 = v1.72 / 2026-11-24（起草期实读）；§12 表首行现为 `261115-arch-review-session-channel-resident`（`docs/architecture.md:566`），本批新行须插在其上（倒序纪律：新行在上）。

**根因**：需求面批只按镜像句接缝改架构的镜像句，不刷架构头部的 frozen 指针（那是架构面自己的状态指针）；指针刷新与定稿记账因此必然落在紧随其后的架构面批，本批是 v1.72 之后的第一个架构面批。

**改法**：头部定名行的版本指针 v1.71/2026-11-04 → v1.72/2026-11-24（只刷指针，定名句其余逐字不动）；§12 表首插入本批 changeId 行，改动面逐节点名、依据列指向本 PROPOSAL 与 spine 并注明契约与 ADR 同批原子落。`spec 关系 = within-spec`（纯指针与记账，零语义变化；本 T 单独看满足轻路径判据，但随主路径批同包落地，不单独拆批）。

替换后（`docs/architecture.md:7` 子串，逐字）：

```text
（需求 = requirements.md，v1.72 frozen，2026-11-24）
```

追加（oldStr = `docs/architecture.md:566` 行首子串 `| 261115-arch-review-session-channel-resident | 2026-11-16 | §3.3`〔起草期 `grep -cF` 实测命中 = 1〕，newStr = 本块新行 + CRLF + 该 oldStr；即新行插在 261115 行之上、成为 §12 表首数据行，倒序纪律不破）：

```text
| 261125-arch-review-preset-points-config | 2026-11-25 | 头部定名行需求 frozen 指针 v1.71→v1.72 / §5.1.2 points.py 行（预置分值合并单源句）/ §5.2 场景⑥E（改预置分值行为句：只认 id、只改分值、零分录、只 bump revision、同值 no-op）/ §5.3.3 新增运维条（出厂种子换代语义 + 线上收口三步与证据形态）/ §5.4 积分数据行与尾段（预置分值覆盖登记为逻辑事实 + 合并点唯一 + 缺席即种子不迁移 + 显式值跨换代存活 + 校验同尺与 fail-loud + 直读路径同规则 + 改值零分录只 bump revision）/ §12 本行 | delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md（requirements v1.72 frozen 为语义输入、逐字不回改；契约 §1.3⑦⑧ 示例载荷、§1.3⑦ 字段约束句与 §1.4 `redeem_points` 示例同批原子落，wire 形状零改动；ADR-020 同批落；spine = delivery/intake/261124-preset-points-config.md，anchors.arch 由主线程回填；实现面 = points.py 状态模型与改值子命令、冻结验收与 host 夹具换代、两个积分 SKILL.md 与 workspace-kidpal AGENTS.md 分值字面刷新、线上收口三步，全交 /triage-change + dev-loop） |
```

目标文件：`docs/architecture.md`（改）

---

## 3. 影响面 sweep 分类（ARQ-096 义务，UNCLASSIFIED=0）

### 3.1 面级分类

| 面 | 文件 / 范围 | 类别 | 说明（消费方写清） |
|---|---|---|---|
| 架构面 | `docs/architecture.md`（头部定名行、§5.1.2 points.py 行、§5.2 场景⑥E、§5.3.3 新条、§5.4 数据行与尾段、§12 新行） | 本批落地（manifest） | 消费方 = planner / acceptance-author / builder / 运维面；§5.4 尾段是状态模型权威，§5.3.3 新条是部署与收口权威 |
| 决策面 | `docs/decisions/ADR.md`（文件尾 append ADR-020） | 本批落地（manifest） | 消费方 = 后续每次改出厂默认值的人与实现批；append-only，ADR-001~019 零改 |
| 契约面 | `docs/contracts/interface-contract.md`（§1.3⑦ 示例与字段约束句、§1.3⑧ 示例、§1.4 `redeem_points` 行示例、§1.3 末契约变更记录） | 本批落地（manifest，触契约分支） | 消费方 = 固件 host 夹具（示例为逐字母版）、front / display_schema（形状 floor）、板端解析；合并过 `pre-merge-escalation-gate.mjs` 三件联立 |
| 需求面 | `docs/requirements.md` | 未触（零改，机械保护） | v1.72 已 frozen 且为本批语义输入；§5 第 5/11 项以 `git hash-object` 双时点核对，防借本批回改 |
| 术语面 | `docs/glossary.md` | 未触 | 「出厂种子 / 覆盖」是本批单节内的机制名，定义随 §5.4 尾段与 ADR-020 承载，未跨文档复用；若实现批发现需跨面复用再登记词条 |
| 治理面 G1/G2/G3 | `AGENTS.md` / `CLAUDE.md` / `docs/DEV-GOVERNANCE.md` / `.claude/**` | 未触（零触） | 本批不新增门、不改判档判据、不改任何 agent 定义或脚本；spike 申报按既有判据填写，不改判据文件 |
| UI 设计面 | `docs/ui/kidpal-ui-design-v9.html` / `UIUX-DESIGN-BRIEF.md` / `UI-DESIGN-VERSIONS.md` / `docs/notes/showme/261103-star-points-home-wireframe.html` | 未触（human 裁定） | spine q4 human 2026-11-24 裁「设计稿暂不动」；运行时进度线随目标伸缩，设计稿的 40 分示例留待下次设计稿迭代同步（§6 留根） |
| 实现面·云端执行器 | `server/gateway/points.py` | 交 triage/dev-loop | 种子值换代（游乐场 40→100）、覆盖键的加载/校验/合并/落盘、改值函数与 CLI 子命令、区间常量正名共用；见 3.3 清单第 1 项 |
| 实现面·云端网关 | `server/gateway/front/front_app.py` / `server/gateway/display_schema.py` | 零改动（起草期核实） | front 的积分摘要与权威载荷全部经 points.py 取合并结果（`front_app.py:918-934` 显式「刻意不 hard-code 任何权威值」），revision 观察缝以 revision 变化为唯一触发；display_schema 的 points 形状 floor 只校验 `target` 四键在场与整数性、不校验取值（`display_schema.py:74-110`） |
| 实现面·固件生产代码 | `firmware/main/display/points_page.c` / `points_page.h` / `kidpal_render_node.cc` / `mcp_server.cc` | 零改动（起草期核实） | 刻度、实线长度与场景标位置全部以帧内 `target_points` 为分母动态换算（`points_page.c:1203-1213`、`kidpal_render_node.cc:1090/1104/1133`）；生产面零处硬编预置分值（`points_page.h:31` 的 `KPTS_ENTRY_AT_CAP 40` 是分录条数上限，与分值无关） |
| 实现面·冻结验收与夹具 | `server/acceptance/test_points_*.acceptance.py`（4 件）/ `test_qq_points_channel.acceptance.py` / `test_reward_goal_config.acceptance.py` / `firmware/main/test/*.acceptance.c`（3 件）/ `server/tests/test_points_*_units.py`（4 件） | 交 triage/dev-loop | 机械枚举见 3.2；处置方向见 3.3 清单第 2 项；改已 merged 包的冻结验收属需授权动作，不得由实现批静默改判据 |
| 实现面·部署 prompt / skill | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` / `server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md` / `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` | 交 triage/dev-loop | write skill 加改值子命令与一次性报错口径（现 §9 仍写「游乐场 40 分（出厂默认激活）」）；answer skill 的兜底读源规则必须改成「种子 + 覆盖」同一合并解释（现 `:22`/`:26` 写死「缺键 = 游乐场 40 分」，`:30` 示例话术写死 40，覆盖上线后会报旧值）；AGENTS.md `:66` 的 redeem 薄意图示例分值刷新。按 ADR-001 三面相等与代码同批落 |
| 证据 / 队列面 | `delivery/intake/261124-preset-points-config.md`（anchors.arch / anchors.contract 回填、status 推进）、`delivery/review/INDEX.md`、`docs/debt/requirement/INDEX.md` 与 `docs/debt/tech/INDEX.md`（生成件） | 主线程记账（非本批 manifest） | 由主线程跑 `node .claude/scripts/changes-index.mjs --upsert 261125-arch-review-preset-points-config` 与 spine anchors 回填；architect 不改 spine 历史字段。**两条 debt 条目已由主线程于 2026-11-26 登记完成**（`docs/debt/requirement/REQ-261126-custom-target-points-edit.md` / `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`，均 `status: deferred`）——账本条目登记归主线程、architect 只引用不写；各域 `INDEX.md` 是 `debt-render.mjs` 生成件、随条目重渲染，本批不手改 |
| live 数据面 | ECS `/opt/kidpal/points/state.json` | 未触（本批零 live 动作） | 收口三步写进 §5.3.3 作部署约束，执行归实现批与运维面；本批不连 ECS、不跑迁移、不删线上自定义目标 |

UNCLASSIFIED = 0：本批触点面（架构 / 决策 / 契约）与全部牵连面（需求 / 术语 / 治理 / UI / 实现四类 / 证据 / live）均已在上表分类，无「待定」。

### 3.2 出厂默认值换代的机械 census（sweep 透镜义务）

**枚举命令**（起草期 2026-11-25 实跑；正则两族取并集，逐行去重计数）：

```text
P1 = "points"\s*:\s*40\b | \\"points\\":\s*40\b | delta\\?"?\s*[:=]\s*-40\b | -40\b
     | redeem_points\([^)]*\b40\b | "--points",\s*"40" | redeem\s+--points\s+40\b
     | \b40\s*分 | 游乐场\s*40 | \b40,\s*f\.target_points | DEFAULT_TARGET\["points"\],\s*40
P2 = 兑\s*40 | 目标\s*40 | 分值\s*40 | assertIn\("40" | "40" | 50\+5−40 | 要\s*40
范围 = 17 个文件（points.py + 5 件 server 冻结验收 + 4 件 server units + 3 件固件 host 验收
       + 契约 + 两个积分 SKILL.md + workspace-kidpal AGENTS.md）
结果 = 106 行命中 / 17 文件（逐文件行号清单已由脚本输出留痕，见 §5 基线 G）
```

**完备性论证**（复扫模式完备性先验）：本 census 扫的是「预置游乐场分值 40 的字面残留」，形态集 = ① JSON 键值形（`"points": 40`，含 C 字符串转义形 `\"points\": 40`）② 负分录形（`-40` / `"delta": -40` / `delta=-40`）③ 执行器调用形（`redeem_points(..., 40`）④ CLI 旗标形（`"--points", "40"` / `redeem --points 40`）⑤ 中文散文形（`40 分` / `游乐场 40` / `兑 40` / `目标 40` / `分值 40` / `要 40`）⑥ C 断言形（`40, f.target_points`）⑦ 常量断言形（`DEFAULT_TARGET["points"], 40`）⑧ 字符串断言形（`assertIn("40"` / `"40"`）。**已知上界性质**：正则含裸 `-40\b` 与 `"40"`，会捞进与预置分值无关的同数字面，故 106 行是**上界**；下表按耦合性质分类时已逐行人读定性（含 G 类假命中的逐行归置），不把上界当命中数报。**已知漏网形态与人读补入**：断言消息里带括号的形态（`目标(40)`、`按旧 40 兑换`）不被上述正则覆盖，起草期人读补入 2 行（`test_qq_points_channel.acceptance.py:501`、`test_reward_goal_config.acceptance.py:477`），故处置面总行数 = 机检 106 + 人读补 2 = **108**，与下表分类合计逐行对账相等（A18 + B50 + C21 + D7 + E4 + F4 + G4 = 108）。**未覆盖形态申报**：若某处把 40 写成表达式（如 `20 * 2`）或以变量间接承载，本 census 抓不到——起草期另以 `grep -rn "preset-playground"` 交叉核对预置 id 出现处（17 文件内），未发现表达式形态的分值承载。

| 分类 | 文件（行数：行号） | 耦合性质 | 处置方向（归实现批，本批不动） |
|---|---|---|---|
| A · 冻结字面常量与冻结文本（18 行） | `test_points_e2e_spike.acceptance.py`（7：37/38/276/699/715/722/1255）、`test_points_ledger_core.acceptance.py`（9：32/57/148/264/272/1196/1214/1223/1227）、`test_reward_goal_config.acceptance.py`（1：70）、`test_points_spike_units.py`（1：288） | K0/K1L 的 `DEFAULT_TARGET_FROZEN` / `PRESET_TARGETS_FROZEN` 字面与 FROZEN OFFLINE CONTRACT 文本、强度申报行、docstring 直接钉「游乐场 40」；`test_points_spike_units.py:288` 是 `assertEqual(points.DEFAULT_TARGET["points"], 40)` 硬断言 | 种子换代后**必红**（硬断言）或**语义失效**（冻结文本）。处置 = 重钉为 100，并在同批把冻结文本的权威引据从「arch §5.3.2『预置四场景为实现内不可删常量』」（该句已随 requirements v1.72 镜像撤除、节号亦已变为 §5.4）改指 arch §5.4 数据行与尾段 + ADR-020；改已 merged 包的冻结验收判据属需授权动作，须在 TaskPackage 内显式记录授权来源 |
| B · 行为耦合字面：兑换金额 / 目标分值断言 / 断言消息（50 行） | `test_points_ledger_core.acceptance.py`（25：683/724/736/740/741/752/782/791/800/826/829/831/832/837/855/858/860/941/942/1043/1044/1056/1274/1306/1307）、`test_points_device_ui.acceptance.py`（6：424/427/430/556/584/585）、`test_qq_points_channel.acceptance.py`（5：468/501/505/508/518）、`test_reward_goal_config.acceptance.py`（3：474/477/506）、`test_points_ledger_units.py`（4：262/265/271/325）、`test_points_cli_units.py`（6：138/144/183/194/326/475）、`test_points_goal_units.py`（1：271） | 以字面 40 作兑换金额调执行器 / CLI，或直接断言目标分值字面（`cli_units:183` 断 `active_target_points == "40"`、`:194` 断四预置列举 `["20","30","40","50"]`）；兑换门只认激活目标分值，种子改 100 后 `redeem 40` 被拒 | 种子换代后**必红**（兑换被拒 → 断言链整段失败；列举与 show 回执断言值不符）。处置 = 优先改为符号派生（`DEFAULT_TARGET["points"]` / `PRESET_TARGETS` 取值，K0 件的 `target_points = DEFAULT_TARGET_FROZEN["points"]` 已是此形态的正面先例），仅在断言可读性要求处保留字面并同步为 100；断言消息里的「40」随值同改（否则消息与判据自相矛盾）；**特别注意 `cli_units:326` / `qq_channel:518` 这类「余额不足」拒绝用例**——种子改 100 后 `redeem 40` 会改因「金额不等于目标分值」而被拒，用例仍绿但**测的已不是余额不足**（假绿），必须同步把金额改为 100 并把余额调到不足，才能保住原判别力 |
| C · 固件 host 自洽夹具（21 行） | `points_spike.acceptance.c`（9：607/608/612/613/623/633/776/782/857）、`points_device_ui.acceptance.c`（6：925/973/986/1153/1154/1316）、`reward_goal_config.acceptance.c`（6：32/77/446/450/459/469） | 字面帧 + 自洽断言（帧写 40、断言也断 40），测的是解析与换算，不与代码常量比对 | 种子换代后**不红但语义陈旧**：`reward_goal_config.acceptance.c:32` 自陈覆盖意图为「出厂态回归：默认游乐场 40」，不改就再也抓不住出厂默认漂移（验收断言强度低于契约的既有风险族）。处置 = 随契约示例同值换代为 100（帧与断言同步），并保持注释里「§1.3⑦ 示例」的逐字对应关系；纯负余额夹具（如 `points_device_ui.acceptance.c:925/973/986` 的 −40 余额）与出厂默认无关，可不动但须核注记 |
| D · prompt / skill 面分值字面（7 行） | `kidpal-points-write/SKILL.md`（3：36/105/160）、`kidpal-points-answer/SKILL.md`（3：22/26/30）、`workspace-kidpal/AGENTS.md`（1：66） | prompt 面硬编「游乐场 40 分」与兑换示例分值；answer skill 还把「缺 `active_target` 键 = 游乐场 40 分」写成兜底读源规则 | 种子换代 + 覆盖上线后**会报旧值**（模型无法 import 代码常量；覆盖在场时更是连种子值都不等于生效值）。处置 = write skill 加改值子命令行与两类一次性报错口径（越界 / 说不清改哪个），并把 §9 的预置清单刷成 100；answer skill 的兜底读源规则改为「按种子 + 覆盖同一合并规则解释、覆盖键在场优先」并刷新示例话术；AGENTS.md 的 redeem 薄意图示例刷成 100 或改为中性占位。三面与代码同批落（ADR-001）。既有静态守卫 `test_k4g_a9_skill_md_target_management` 只断言既有三动词与四类报错在场，新增改值动词不会使其变红；改值动词的新守卫归实现批 acceptance-author，不豁免 |
| E · 代码本体（4 行） | `server/gateway/points.py`（4：75/79/84/859） | 种子常量、常量注记、`get_active_target` docstring 的出厂态说明 | 本批改动的落点（种子 40→100 + 覆盖机制 + 改值命令）；`DEFAULT_TARGET`（`:81-86`）与 `PRESET_TARGETS`（`:72-77`）现存两份 40 字面，宜收口为「种子表单源 + 出厂激活项取其一项」的派生形态，消除双字面漂移（正是本批要修的缺陷类）；`:70` 的架构引据同 A 类处置改指新权威 |
| F · 本批 canonical（4 行） | `docs/contracts/interface-contract.md`（4：175/181/208/244） | 契约示例载荷取值 | 本批 T6 落地；落地后该文件这 4 行取值命中应为 0（`§四` 的 `24000` 属 `40` 子串假命中，不计入本类） |
| G · 假命中，不处置（4 行） | `test_points_ledger_units.py`（2：185/189）、`test_points_spike_units.py`（2：235/459） | 185/189 = 排序夹具里任意的 −40 余额（与预置分值无关）；235 = 类型拒绝用例的字符串输入 `"40"`；459 = 用法错误用例（多余位置参数）里的 `redeem 40`，判据是 exit 2 而非金额 | **不处置**，但登记在此以闭合 108 行的逐行对账（不把它们算进换代工作量，也不把它们当残留清掉）。实现批若顺手把 235/459 的 40 改成符号派生亦无妨，属可选整洁化、不是验收要求 |

### 3.3 交 `/triage-change` + dev-loop 的实现面清单（不计入本批 manifest）

1. **`server/gateway/points.py`**：游乐场种子 40→100；新增覆盖键的加载 / 校验（5–200 正整数、bool 排除、键须属预置 id 集、违约 fail-loud）/ 合并（唯一合并点，`list_targets` 与 `get_active_target` 与权威载荷生产共用）/ 落盘（additive 可选键、只在非空时写、与既有三族可选键同纪律）；新增改值函数与 CLI 子命令（只认预置 id、只改分值、revision +1、零分录、command_id 同族幂等、同值 no-op、回执禁带 `delta=` / `entry_id=`）；区间常量与自定义目标共用单一来源（宜正名）；`DEFAULT_TARGET` 与 `PRESET_TARGETS` 的双字面收口为派生；模块头 state 形状注记与 `:70` 架构引据刷新。
2. **冻结验收与夹具换代**：§3.2 A/B/C 三类共 12 个文件（去重后：5 件 server 冻结验收 + 4 件 server units + 3 件固件 host 验收）按处置方向重钉；建议新增的正反验收断言（acceptance-author 裁量）——旧 state（无覆盖键）读出全种子值、改值后覆盖键只含被改项、覆盖键 4/201/True/2.5/"25" 全拒且 state 字节不变、覆盖键含非预置 id 时 fail-loud 拒载、出厂态 state 断言覆盖键**不落盘**（与既有 `assertNotIn("targets", raw)` / `assertNotIn("active_target", raw)` 同族正向配对）、同值改值 no-op 且 revision 不变、改激活项后 balance 与 entries 长度不变而 revision +1、同 command_id 重放不二次 bump。
3. **设备端联动取证**：真机改激活目标分值后进度线刻度画到新分值、兑换只认新分值（旧分值被拒）、非激活项改值设备端画面不变、全程不抢前台（restore 语义）。
4. **部署 prompt / skill 三面**：§3.2 D 类三个文件按处置方向刷新，与代码同批落（ADR-001 三面相等）。**为何这三个文件不入本批 manifest**（预答 reviewer 可能的追问）：它们住在 `server/deploy/**`，按 `.claude/rules/repo-structure.md` 属实现/部署面、writer = dev-loop，不是架构面的声明制品；更实质的理由是 ADR-001 的三面相等要求 prompt 面与 points.py 的子命令字面**同批**相等——本批若先改 skill 文档，就会写下一个尚不存在的子命令名，制造新的渲染面↔被测面漂移。故本批只给处置方向，落地随实现批。
5. **线上收口三步**：按 §5.3.3 新条顺序执行并留只读证据（列举回执 + `show` 回执 + 设备端刻度可见），零手工编辑 state 文件。
6. **分档建议**（供 `/triage-change` 参考，不代裁）：本实现面同时触云端执行器、冻结验收换代、三面 prompt 与线上收口，且含一处状态形状新增——按 `.claude/references/change-triage.md` 判据不属档 0 nano（排除清单命中：迁移/状态形状面 + 跨端联动 + 验收语义净增），预计落在 ② 单包（Full，因触多面且需真机与真实 QQ 取证）或 ③ 拆包（状态模型 + 改值命令一包、换代与三面 prompt 刷新 + 线上收口一包）；spike 前置按本批 §2 申报结论 = 不需要（非新机制批），若 reviewer 改判命中则按 §2 兜底句在切片序最前加最小验证包。

---

## 4. human 取舍点（OQ）

**OQ-1 · 改值命令是否同时覆盖自定义目标？**（需求只覆盖预置；本批不擅自扩）

- (a) **只接受预置项**（推荐位）：命令对自定义目标 id 一律语义拒绝（exit 1，一次性普通文本报错）。
- (b) 同时支持自定义目标改值：一条命令吃两类 id，自定义项改值同样零分录、只 bump revision。
- (c) 只接受预置项，但把「自定义改值」登记为 debt 条目待需求面裁。
- **human 裁定（2026-11-26）= (c)**。(c) 与 (a) 的 canonical 处方**完全相同**（改值命令只接受预置目标 id），差别只在多一条账本记录，故本批 §2 的 ⑥E 句与 ADR-020 决策③ 一字不改。debt 已由主线程登记 = `docs/debt/requirement/REQ-261126-custom-target-points-edit.md`（`status: deferred` / `severity: SHOULD` / `owner: /requirement-change loop` / `trigger:` 家长提出「改自定义奖励分值」诉求时立项；或下一次需求面变更批顺带裁）。依据一句话：自定义改值既无需求 AC 也非当下诉求，但 human 要它**在账本上可见**、不靠 PROPOSAL 留根散文承载。
- **本稿已按推荐位 (a) 写死 canonical 处方（human 若改裁须同批回改）**：T3 的 §5.2 ⑥E 替换后文本含「改值命令**只接受预置目标 id**，对自定义目标 id 与未知 id 一律语义拒绝（自定义目标的分值不在可改面内，要改须先删除再新增，激活中的还要先切换）」，ADR-020 决策③ 同口径、备选⑦ 记放弃理由。若 human 裁 (b)，这两处须改写，但 **T1 的状态模型不受影响**——覆盖映射只服务预置项，自定义目标的分值本就住在 state 的自定义目标列表里，改它只需扩命令的 id 接受集与回执，不动存储形状；这也是 (a) 与 (b) 可以先后分批而不产生返工的原因。
- **推荐理由一句话**：requirements v1.72 的可配面只冻结在预置项（S-F6.5 AC5「预置分值可配置」+ S-F6.4 AC6「修改预置奖励分值」），自定义目标的可配面只有 AC2 的新增（5–200）与 AC4 的删除，**没有**「改自定义分值」这条 AC；选 (b) 等于在没有需求依据的情况下扩行为面，属架构面暗改需求。选 (a) 的代价是家长若想改自定义项分值，须先删后加（且激活中的自定义项还要先切目标），这条路径今天已可用、语义清晰；若 human 认为该代价不可接受，正确路径是先回 `/requirement-change` 补一条 AC，再由架构面接过来。(c) 与 (a) 行为完全相同、只多一条 debt 账本登记（登记动作归主线程，architect 不写账本）；本稿推荐 (a) 而非 (c)，因为「自定义改值」既无需求依据也无人提出诉求，登记一条无触发条件的账本条目只会变成噪声——真要留可见性，§6 留根已足够。〔2026-11-26 后记：human 裁 (c)，本句「不推荐 (c)」的判断被裁定取代；起草期原文按 append-only 精神保留不改写。账本条目带明确 trigger，故起草期担心的「无触发条件噪声」实际未发生。〕

**OQ-2 · 是否提供「恢复出厂默认分值」语义？**

- (a) **本批不做，登记留根**（推荐位）：家长要把某项改回默认，就再说一次目标数值（如「游乐场改回 100 分」）。
- (b) 同批设计一条 reset 语义（把某预置项的覆盖键删除、回到跟随种子）。
- **human 裁定（2026-11-26）= (a)**：本批不做恢复出厂默认，§6 留根保留、重评触发起草原文照旧（家长实际提出「恢复默认」诉求，或出厂种子第二次换代且需让在役设备重新跟随种子 → 先回 `/requirement-change` 补 AC）。本项**未另立 debt 条目**（裁定即「不做 + 留根」，可见性由 §6 承载；与 OQ-3 的 debt 条目相邻，届时一并评估）。
- **推荐理由一句话**：requirements v1.72 没有这条 AC，(b) 属新增行为面，必须先回需求面；且 (a) 的代价很小——覆盖机制下「说一个数值」与「说恢复默认」对家长是同一句话的成本，而 reset 的真正价值只在「出厂种子换代后想让该项重新跟随种子」这个罕见场景。**重评触发**（写入 §6 留根）：家长实际提出「恢复默认」诉求，或出厂种子第二次换代且需要批量让在役设备重新跟随 → 回 `/requirement-change` 补 AC 后再进架构面。

**OQ-3 · 显式改值恰等于当前出厂种子时，覆盖记录是保留还是归一化删键？**

- (a) **保留**（推荐位，本批 T1/ADR-020 已按此设计）：家长显式改过的值即成为该项持久事实，即使数值恰等于当时种子。
- (b) 归一化：覆盖值等于当前种子时删掉该键，state 恒最小。
- **human 裁定（2026-11-26）= 暂不定死、登记 debt、先让设备用起来观察**（human 原话见 debt 条目 `source` 字段：「先不搞了，记 debt，先让设备用起来观察」）。**临时实施口径 = (a) 保留显式覆盖**，即 v1.0 的 canonical 处方照旧落地、§5.4 尾段与 ADR-020 决策② 的语义不改；debt 已由主线程登记 = `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`（`status: deferred` / `severity: COULD` / `owner: architect / 下一次 /arch-change`（预置种子换代或积分架构批）/ `trigger:` 线上观测到家长改过预置分值后又遇出厂种子换代；或下一次预置默认值换代 / 积分目标配置架构批）。**唯一连带的 §2 改动** = ADR-020 决策②与备选③ 把「保留」从定案语气改为「本批实施口径 + 语义待观测 + debt 指针」，理由见 Status 行修订注记。
- **推荐理由一句话**：(a) 让「这是家长定的」这一事实在下一次出厂种子换代时存活——(b) 会在换代后把家长显式选择的值静默改成新种子（例如家长把游乐场设为 100，两年后出厂默认改成 120，(b) 下这台设备的游乐场会跟着变 120，而家长从未同意），这与「改值须由家长发起」的需求语义冲突；(a) 的代价只是 state 里可能多一个与种子等值的键，无功能影响。**这条影响的是长期数据语义而非本批落地形状**，故交 human 确认；若 human 选 (b)，T1 的 §5.4 尾段与 ADR-020 决策②须同步改写（「显式值跨换代存活」一句删除，并补一条换代风险提示）。

---

## 5. 验证集（landing 前机械前置 + landing 后核验）

> 撰写三规则遵守声明：① 本节所有预期值 = 起草期实跑输出回填（基线 A–H 全部 2026-11-25 实跑，输出摘要逐条在下），无一处推算；② 白名单与计数从处方正推（第 6/7 项的新文自带字面已计入命中集合，计数与 §3.2 census 表交叉对账）；③ 每条负向断言均配正向 happy-path（第 5/6/7/8/9 项成对出现）。**时点标注**：每项标 pre-commit / post-commit；双时点项逐子句注明归属（第 5 项的两次 hash 读取分属 landing 前与 commit 后）。**复跑分档**：改稿轮只复跑被改 T 的验证项并在修订记录列明范围；全量复跑义务保留在 FROZEN 标注前与落地后核验前两个时点，不得窄化。

### 起草期实跑基线（2026-11-25）

**基线 A · spec 锚与 UI-ready**（命令 `node .claude/scripts/spec-anchor-check.mjs`，实跑输出）：

```text
{
  "specAnchorCheck": "forward",
  "design": "kidpal-ui-design-v9.html",
  "designIdCount": 78,
  "archSectionCount": 48,
  "storyCount": 20,
  "anchorLines": 44,
  "errors": [],
  "ok": true
}
```

**基线 B · 需求文件保护哈希**（命令 `git hash-object docs/requirements.md`，实跑输出）：`2e285aeb6d2decb5d35776ad1d7d92eaf14350a4`。landing 前后必须一致，防借本批回改 frozen 需求。

**基线 C · ADR 编号 census**（命令 `grep -c "^## ADR-" docs/decisions/ADR.md` = `19`；`grep -o "^## ADR-0[0-9][0-9]" docs/decisions/ADR.md | tail -3` = `## ADR-017` / `## ADR-018` / `## ADR-019`；`grep -c "ADR-020"` 对 `docs/decisions/ADR.md` / `docs/architecture.md` / `docs/contracts/interface-contract.md` 三文件均 = `0`）：现行末条 ADR-019、ADR-020 零命中，故本批新号 = **ADR-020**，且落地前 `ADR-021` 必须零命中（无跳号、无抢号）。

**基线 D · 契约 JSON 示例严格解析与算术自洽**（命令 = 逐块 `json.loads` 提取 ```` ```json ```` 围栏并断言 `balance_before + delta == balance_after` 且 `balance_after == balance`，实跑输出摘要）：12 个 json 围栏；`points_home`（第 9 块）解析成功、`target.points=40`、`balance=23`、`recent[0].delta=-40`、`before=63`、`after=23`、`coherent=True`；`points_ledger`（第 10 块）解析成功、`balance=23`、`items[0].delta=-40`、`before=63`、`after=23`、`page.total=25`、`coherent=True`；解析失败集合恰为第 1、2 块（`"view": "<视图类型>"` 占位与 char 示例省略号，261103 基线 D 同口径，本批不扩改）。

**基线 E · 契约 lint**（命令 `node .claude/scripts/contract-lint.mjs`，实跑输出）：`{"ok": true, "gate": "contract-lint", "warnings": ["contract-link-broken:相对链接目标不存在 ../../delivery/changes/arch/260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md"]}`——1 条既有 warning（历史批归档路径漂移，非本批引入），落地后 warning 集合必须是本集合的子集（不新增）。

**基线 F · 三份目标文件行尾形态（两个独立信号源一致）**：信号 1 = `git ls-files --eol docs/architecture.md docs/decisions/ADR.md docs/contracts/interface-contract.md` → 三件均 `i/lf w/crlf attr/`；信号 2 = CR 字节计数 `tr -dc '\r' < <file> | wc -c` → architecture 576、ADR 168、contract 378（与 `wc -l` 行数一致，即全行 CRLF、无裸 LF）。**装配含义**：`assemble-edits.mjs` 不归一行尾（脚本语义 3），故编辑清单里的**多行** oldStr / newStr 必须按 CRLF 书写（本批多行锚 = T6 的三处 JSON 块；其余锚均为单行子串，无行尾问题）；插入型 newStr 的换行同样用 CRLF，避免工作树出现混合行尾。本 PROPOSAL 围栏块由 Write 落盘为 LF，`--cite-check` 双侧归一（脚本 `norm` 已实现 CRLF→LF），故 cite 对账不受影响。

**基线 G · 出厂默认值换代 census**（命令与正则见 §3.2，实跑输出摘要）：106 行命中 / 17 文件，逐文件行号清单 = `points.py` 4（75/79/84/859）、`test_points_e2e_spike` 7、`test_points_ledger_core` 34、`test_points_device_ui.acceptance.py` 6、`test_qq_points_channel` 4、`test_reward_goal_config` 3、`test_points_spike_units` 3、`test_points_ledger_units` 6、`test_points_cli_units` 6、`test_points_goal_units` 1、`points_spike.acceptance.c` 9、`points_device_ui.acceptance.c` 6、`reward_goal_config.acceptance.c` 6、`interface-contract.md` 4、`kidpal-points-write/SKILL.md` 3、`kidpal-points-answer/SKILL.md` 3、`workspace-kidpal/AGENTS.md` 1。该清单是 §3.2 分类表的数据来源（正则为上界，逐行人读定性后分类）。

**基线 H · 架构文件工作树状态**（命令 `git hash-object docs/architecture.md` = `113a4087e9e7af67b783685af754c636c86e6665`；`git diff --stat HEAD -- docs/architecture.md` = `1 file changed, 2 insertions(+), 2 deletions(-)`）：**起草期工作树含 requirements v1.72 批留下的两处未提交镜像改动**（§5.4 积分数据行 + §5.5.2 资产登记 `sc-wheel（游乐场 100）`）。本 PROPOSAL 的原文锚一律按**工作树现文**逐字提取（cite-check 对账的也是磁盘现文）；主线程落地前须确认该两处镜像改动已提交或同批落地，否则 §5.4 数据行锚会因基线不同而 0 命中（`assemble-edits` fail-loud 中止，不静默）。

### landing 前（pre-commit）

1. **PROPOSAL 结构门**（pre-commit）：`node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` → 预期 `ok:true`、`section2BodyFound:true`、`findings:[]`、`advisories:[]`（manifest 全为文件路径、无目录 token）、`anchorCount:3` 且 `anchorUnion` 恰为 [`docs/architecture.md`, `docs/contracts/interface-contract.md`, `docs/decisions/ADR.md`]（脚本 `anchorCount` = **去重后的锚并集成员数**，不是锚行数——本批 7 条锚行去重后为 3 个文件；判据是并集与 landing-manifest 集合相等）。**起草期 2026-11-25 已实跑，实际输出 = `ok:true`、`anchorCount:3`、`anchorUnion` 与上述三件逐字一致、`advisories:[]`、`findings:[]`**（逐字留痕见本节末）。
2. **承重引文对账**（pre-commit）：`node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md --phase draft` → 预期 `ok:true`、`phase:"draft"`、`missing:[]`、`unverified:[]`、`checkedCount = 13`（标「原文」的块逐块有自己的 cue 标签行：T1 三块 + T2 一块 + T3 两块 + T4 一块 + T6 五块 + T7 一块 = 13，全部落在 manifest 三文件内）。**如实申报两类不检块**：① `server/gateway/points.py:72-77` 的现状代码块与 T1 的 state 形状示意 JSON 块均无 cue 标签（前者是非 manifest 目标的证据引用、后者是交实现面的示意而非落地文本），draft 与 landing 两相位都列入 `notChecked`，这是刻意形态——不得为了让它们进对账而把实现文件塞进 manifest；② 标「替换后 / 追加」的 16 块属 landing 相位（T1 三块 + T2 一块 + T3 两块 + T4 一块 + T5 一块〔ADR-020 逐字文本〕+ T6 六块 + T7 两块），draft 期列入 `notChecked` 是正确形态，不得解释为已验（其字节对账在第 13 项的 `--phase landing` 复跑，届时 `missing:[]` 才算改后文本真落盘）。起草期实跑输出见本节末「起草期自检留痕」。
3. **共享锚文装配器**（pre-commit，FROZEN 前必跑）：主线程按 §2 各 T 的原文/替换后块生成编辑清单（多行锚按基线 F 用 CRLF），运行 `node .claude/scripts/assemble-edits.mjs <编辑清单.json> <仓外输出根>` → 预期每条 oldStr **恰命中 1 次**（0 次 = 上游漂移或多行锚行尾不符，多次 = 锚串太短，两者都中止且不写盘）、输出副本仅含 manifest 三文件、回报 sha256。起草期实跑结果见本节末「起草期自检留痕」。
4. **spec 锚全量复跑**（pre-commit）：重跑基线 A → 预期逐字段等于基线 A（`designIdCount=78`、`archSectionCount=48`、`storyCount=20`、`anchorLines=44`、`errors=[]`、`ok=true`）。判据说明：本批在 §5.3.3 追加的是 bullet、在 §12 追加的是表行，**均不新增小节**，故 `archSectionCount` 必须仍为 48；若变为 49 说明误加了小节标题（会把 requirements 的支撑锚编号面搅动），即 RED。
5. **需求面零触**（双时点，逐子句归属）：landing 前（pre-commit）运行 `git hash-object docs/requirements.md` 须等于基线 B `2e285aeb6d2decb5d35776ad1d7d92eaf14350a4`；commit 后（post-commit）再运行一次须仍等于同一值。正向落点由第 3 项装配副本恰含三文件证明（避免只查禁改面形成真空绿）。
6. **架构面新旧句正反配对**（pre-commit 跑装配副本 / post-commit 跑落地文件，两次同判据；预期值 = 起草期在装配副本上实跑回填，见本节末留痕 ④）：
   - 正向（计数从处方新文正推，逐串给出预期与出处）：在 `docs/architecture.md` 上 `grep -cF` —— `预置分值覆盖` = **4**（§5.3.3 新条「预置分值覆盖是 `points/state.json` 的 additive 可选键」+ §5.4 数据行「保存…自定义目标、预置分值覆盖、revision」+ §5.4 尾段「预置分值覆盖（预置 id → 分值的稀疏映射）」+ §12 本批行改动面列「预置分值覆盖登记为逻辑事实」）；`ADR-020` = **4**（§5.1.2 points.py 行 + §5.4 数据行「决策本体 = ADR-020」+ §5.4 尾段末「（ADR-020）」+ §12 依据列「ADR-020 同批落」；§5.2 ⑥E 与 §5.3.3 新条刻意不引 ADR 号，避免指针冗余）；`合并点唯一在 points.py` = 1（§5.4 尾段）；`只接受预置目标 id` = 1（§5.2 ⑥E，承载 OQ-1 推荐位 (a) 的处方句）；`代码内出厂种子 + state 内稀疏覆盖` = 1（§5.4 数据行配置形态句）；`261125-arch-review-preset-points-config` = 2（§5.3.3 新条标题括注 + §12 行首 changeId）；`（需求 = requirements.md，v1.72 frozen，2026-11-24）` = 1（头部定名行）。
   - 负向：`grep -cF "预置四场景为实现内不可删常量" docs/architecture.md` = 0（该旧句已随 requirements v1.72 镜像撤除，本批不得回植）；`grep -cF "出厂激活游乐场 40" docs/architecture.md` = 0；`grep -cF "ADR-021" docs/architecture.md` = 0（无抢号）；`sed -n '7p' docs/architecture.md | grep -c "v1.71"` = 0（头部指针已刷新）。
   - **白名单（三规则第 2 条，从处方正推）**：全文 `grep -cF "v1.71 frozen" docs/architecture.md` 预期 = **1**，唯一合法残留 = §12 的 `261103-star-points-story-cover` 历史行依据列（「requirements v1.71 frozen 为行为权威」）——变更记录 append-only，历史行不得改写，故该命中是白名单成员而非残留；除此一处外任何 `v1.71 frozen` 命中即 RED。
7. **契约面新旧值正反配对**（pre-commit 跑装配副本 / post-commit 跑落地文件）：
   - 负向：`grep -nE '"points": 40|"delta": -40|"balance_before": 63|points":40' docs/contracts/interface-contract.md` → 0 行命中。
   - 正向（计数从处方新文正推）：`grep -c '"points": 100,' docs/contracts/interface-contract.md` = 1（§1.3⑦）；`grep -c '"delta": -100,'` = 2（⑦ `recent[0]` + ⑧ `items[0]`）；`grep -c '"balance_before": 123,'` = 2；`grep -c '"balance_after": 23'` = 2（未改动，作为「只改必要处」的守恒断言）；`grep -c 'points":100}'` = 1（§1.4 行内示例）；`grep -c "（契约变更记录：2026-11-25" ` = 1。
   - 白名单说明（三规则第 2 条）：本 PROPOSAL 的处方新文自带 `"points": 100` 等字面，但它们住在 `delivery/review/**` 不在契约文件里，故不计入上述命中集合；契约文件内的命中集合 = 上列六项，无额外白名单成员。
### landing 后、commit 前与 post-commit

8. **ADR append 形态**（post-commit）：`git diff --numstat -- docs/decisions/ADR.md` → 删除列 = 0、新增列 > 0（append-only，既有 19 条零改）；`grep -c "^## ADR-020 ·" docs/decisions/ADR.md` = 1；`grep -c "^## ADR-" docs/decisions/ADR.md` = 20（基线 C 的 19 + 1）；`grep -c "^## ADR-021" docs/decisions/ADR.md` = 0（负向：无抢号）；正向配对 = ADR-020 五小节各恰一次（以 `sed -n '/^## ADR-020/,$p'` 切片后 `grep -c` 数 `^- \*\*日期\*\*：` / `^- \*\*决策\*\*：` / `^- \*\*理由\*\*：` / `^- \*\*备选与放弃原因\*\*：` / `^- \*\*关联\*\*：` 各 = 1）。
9. **真实 diff 范围**（post-commit）：`git diff --name-only <落地前 base>..HEAD` → 非证据改动恰为 manifest 三文件（`docs/architecture.md` / `docs/decisions/ADR.md` / `docs/contracts/interface-contract.md`），`delivery/review/261125-arch-review-preset-points-config/**` 与 `delivery/intake/**`、`delivery/*/INDEX.md` 属证据与记账面、不计入范围违例；正向配对 = 三文件各自的 `--numstat` 新增列均 > 0（证明三件都真落了，不是只落两件）。
10. **契约示例严格解析与自洽复跑**（post-commit）：重跑基线 D 脚本 → 预期解析失败集合仍恰为第 1、2 块（不扩大）；`points_home` 块 `target.points=100`、`recent[0].delta=-100`、`before=123`、`after=23`、`coherent=True`；`points_ledger` 块 `items[0].delta=-100`、`before=123`、`after=23`、`page.total=25`、`coherent=True`。正向断言 = 两块仍严格可解析且自洽；负向断言 = 不出现「示例改值后算术不自洽」（`before + delta != after`）这一形态。
11. **契约 lint 与需求哈希复跑**（post-commit）：`node .claude/scripts/contract-lint.mjs` → `ok:true` 且 `warnings` ⊆ 基线 E 的单条集合（负向：不新增 warning；正向：`ok:true` 本身即 happy-path）；`git hash-object docs/requirements.md` 仍 = 基线 B（第 5 项 post-commit 子句）。
12. **契约机械凭据闸**（pre-merge，主线程）：`node .claude/scripts/pre-merge-escalation-gate.mjs` → 本批契约 diff 须三件联立：FROZEN PROPOSAL 在场 + PASS landing-verdict 在场 + landing-manifest 覆盖 `docs/contracts/interface-contract.md`；缺一即 BLOCK。预期本批 manifest 已含该路径（正向），故闸放行条件取决于 FROZEN 与 verdict 两件是否齐备；不以文本评审替代该闸。
13. **落地后全量复跑**（post-commit，不得窄化）：第 1、2（改 `--phase landing` 复跑，此时 16 个「替换后 / 追加」块须全部命中、`missing:[]`；13 个「原文」块转入 `notChecked` 属正确形态——原文块落地后本应消失）、4、5、6、7 项全量重跑；再由 landing-verifier 逐文件人读 diff，核对 §2 各 T（含 T5 的 ADR-020 追加块）与本 §5，确认无夹带（尤其确认零 requirements / glossary / UI 设计面 / `.claude/**` / 实现面改动）。

### 下游实现契约 validationPlan（不是本文档批的假绿灯）

14. **状态模型**：旧 state（无覆盖键）读取 → 预置四项 = 当前种子（游乐场 100）；改值一次后 → 覆盖键在场且只含被改项、其余三项仍取种子；`list_targets` / `get_active_target` / `build_points_home` 三处对同一项报同一分值（合并点唯一的可判证据）；覆盖值 4 / 201 / 0 / -5 / True / 2.5 / "25" 全拒且 state 字节不变；覆盖键含非预置 id → fail-loud 拒绝加载（不静默退种子、不静默删键）；出厂态写入后覆盖键**不落盘**（与 `targets` / `active_target` 同族负向断言，配正向 = 改值后该键在场）。
15. **改值命令**：5 与 200 接受、4 与 201 拒（exit 1、stdout 无成功回执、state 字节不变）；缺旗标 / 未知旗标 exit 2；对自定义目标 id 与未知 id 一律 exit 1（OQ-1 human 2026-11-26 裁 (c) = 预置-only、canonical 不变，故本判据无条件生效；自定义改值诉求挂 `REQ-261126-custom-target-points-edit`，不属本项验收范围）；同 command_id 重放返回首次结果且 revision 不再 +1；同值改值 = no-op（revision 不变、回执标未变更）；改激活项后 `balance` 与 `entries` 长度不变、revision +1、回执不含 `delta=` / `entry_id=`；front 观察缝推恰一帧 `restore:true` 的 points_home 且 `target.points` = 新值。
16. **设备端联动（真机取证）**：改激活目标分值后进度线刻度画到新分值、场景标落在新分值位、兑换只认新分值（旧分值被拒且不写账）、非激活项改值设备端画面不变、全程不抢前台（其他页只更新数据）。文件写入或 pytest 读回不得单独作为本项通过依据。
17. **换代与收口**：§3.2 A/B/C 三类重钉后，5 件 server 冻结验收 + 3 件固件 host 验收 + 4 件 server units（合计 12 件，与 §3.3 第 2 项同一去重口径）全绿（含 K0 冻结件的 must-stay-green 义务）；线上收口按 §5.3.3 三步顺序执行，证据 = 只读列举回执 + `show` 回执（激活目标 id = `preset-playground`）+ 设备端刻度可见 100，零手工编辑 state 文件。
18. **prompt / skill 三面相等（ADR-001）**：QQ write skill 含改值子命令行与两类一次性报错口径（越界 / 说不清改哪个），且预置清单已刷为 100；板侧 answer skill 的兜底读源规则改为「种子 + 覆盖同一合并解释、覆盖在场优先」且不再出现「缺键 = 游乐场 40 分」这类硬编推断；workspace-kidpal `AGENTS.md` 的 redeem 薄意图示例分值已刷新；三面与代码同批落地（渲染面 == 声明面 == 被测面），既有静态守卫 `test_k4g_a9_skill_md_target_management` 保持绿，改值动词的新守卫由实现批 acceptance-author 补（不豁免）。

### 起草期自检留痕（2026-11-25 实跑输出；预期值一律由此回填，落地前复跑不得窄化）

**① PROPOSAL 结构门 `--preflight`（只读干跑）**——命令 `node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md`，实跑输出逐字：

```text
{
  "ok": true,
  "gate": "landing-preflight",
  "proposal": "delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md",
  "section2BodyFound": true,
  "anchorCount": 3,
  "anchorUnion": [
    "docs/architecture.md",
    "docs/contracts/interface-contract.md",
    "docs/decisions/ADR.md"
  ],
  "advisories": [],
  "findings": [],
  "note": "只读干跑：只保证 §2 锚清单「形态可解析」，不做 §2↔manifest 对账；不参与任何门判定。"
}
```

读法：`anchorUnion` 三件与 landing-manifest 三行**集合相等**（逐 token 核过，锚行括注里零路径 token 夹带）；`findings:[]` = 无加粗锚行、无缺锚清单；`advisories:[]` = manifest 无目录 token。`anchorCount` 是去重后的并集成员数（3），不是锚行数（7 条锚行分属 T1–T7）。

**② 承重引文对账 `--cite-check --phase draft`**——命令 `node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md --phase draft`，实跑关键字段：`ok:true`、`phase:"draft"`、`frozen:false`、`targetCount:3`、`checkedCount:13`、`missing:[]`、`unverified:[]`、`notChecked` 18 块、`coverage:{fenced:true, inline:true, blockquote:false}`。13 块原文逐块 matched 落点 = `docs/architecture.md` 8 块（T1 三块 + T2 一块 + T3 两块 + T4 一块 + T7 一块）+ `docs/contracts/interface-contract.md` 5 块（T6 五块）。`notChecked` 18 块 = 16 块 role=result（「替换后 / 追加」族，属 landing 相位）+ 2 块 role=unlabeled（`server/gateway/points.py:72-77` 现状代码证据块、交实现面的 state 形状示意 JSON 块）——两类均为刻意形态，不是漏检。**如实申报一处 cite-check 不覆盖面**：T5 的 ADR append 锚（ADR-019 末行尾部子串）写在「追加」标签行内而非独立围栏块，故不经 cite-check 对账，改以 `grep -cF` 单点核实（起草期实测命中 = 1）；T7 的 §12 行首子串锚与 T6 的 §1.3⑧ 生产纪律条锚同此处置（分别实测命中 = 1）。

**③ 装配沙盘 `assemble-edits.mjs`（packet-bound lane 义务件）**——编辑清单 16 条 = §2 的 13 个「替换后」块（oldStr 取对应「原文」块）+ 3 个「追加」块（oldStr 取标签行内点名的锚：ADR-019 尾句子串 / 契约 §1.3⑧ 生产纪律条全文 / §12 的 261115 行首子串）；多行串一律按基线 F 写成 CRLF；输出根 = 仓外临时目录（脚本对仓内输出根 exit 2）。命令 `node .claude/scripts/assemble-edits.mjs <编辑清单.json> <仓外输出根>`，实跑输出 `ok:true`，**16 条 oldStr 全部恰命中 1 次**（0 命中与多命中都会中止且不写盘），三文件 before/after sha256 与行数：

```text
docs/architecture.md                 9 edits  before 71a0c1b4…5a1c  after 47c6ed1d…ca48  wc -l 576 → 578
docs/decisions/ADR.md                1 edit   before b7b99eaf…7273  after 1b63ed7a…4edd  wc -l 168 → 176
docs/contracts/interface-contract.md 6 edits  before 966cfc3f…dbc1  after 395f822a…4793  wc -l 378 → 380
```

（脚本回报的 `afterLines` 字段为 579 / 177 / 381，比 `wc -l` 各多 1——该字段按换行切分计元素数、把文件末尾换行后的空元素也计入，非口径冲突；本 PROPOSAL 一律以 `wc -l` 为行数口径。）

行数增量核对：architecture +2（§5.3.3 新条 1 行 + §12 新行 1 行）、ADR +8（两个空行 + ADR-020 的标题行与五小节共 6 行）、contract +2（空行 + 契约变更记录段 1 行）——与各 T 处方一致，无夹带。三件 after 文件的 CR 字节计数 == `wc -l`（578 / 176 / 380），即**零混合行尾**（多行锚与多行 newStr 按 CRLF 写清单这条纪律生效的正向证据；改前三件同为纯 CRLF，见基线 F）。

**④ 在装配副本上预跑第 4/6/7/8/10 项**（这就是本节各预期值的实跑来源）：

- 第 6 项正向（装配副本 `docs/architecture.md`，`grep -cF`）：`预置分值覆盖` = 4、`ADR-020` = 4、`合并点唯一在 points.py` = 1、`只接受预置目标 id` = 1、`代码内出厂种子 + state 内稀疏覆盖` = 1、`261125-arch-review-preset-points-config` = 2。负向：`预置四场景为实现内不可删常量` = 0、`出厂激活游乐场 40` = 0、`ADR-021` = 0。白名单核实：`v1.71 frozen` = 1，定点确认该唯一命中在 §12 的 261103 历史行（`grep -n` 定位到该行行首 changeId），头部第 7 行已刷为 v1.72/2026-11-24。
- 第 7 项（装配副本 `docs/contracts/interface-contract.md`）：负向 `grep -nE '"points": 40|"delta": -40|"balance_before": 63|points":40'` = **0 行**；正向 `"points": 100,` = 1、`"delta": -100,` = 2、`"balance_before": 123,` = 2、`"balance_after": 23` = 2（未改动，守恒断言）、`points":100}` = 1、`（契约变更记录：2026-11-25` = 1。
- 第 8 项（装配副本 `docs/decisions/ADR.md`）：`^## ADR-` = 20（基线 C 的 19 + 1）、`^## ADR-020 ·` = 1、`^## ADR-021` = 0。
- 第 10 项（装配副本契约，逐块 `json.loads` + 算术自洽断言）：12 个 json 围栏；解析失败集合仍恰为第 1、2 块（与基线 D 同口径、未扩大）；`points_home` 块 `target.id=preset-playground`、`target.points=100`、`balance=23`、`recent[0]` = `delta −100 / before 123 / after 23`、`coherent=True`、`restore=True`；`points_ledger` 块 `balance=23`、`items[0]` = `delta −100 / before 123 / after 23`、`page.total=25`、`coherent=True`。
- 第 4 项代理量：`grep -cE '^#{2,4} ' docs/architecture.md` 改前 = 48、装配副本 = 48（本批只加 bullet 与表行、不新增小节，故 `spec-anchor-check` 的 `archSectionCount` 预期仍为 48）。**申报**：`spec-anchor-check.mjs` 只读仓内路径，装配副本不在其读取路径上，故第 4 项的真跑只能落在落地后（post-commit）；起草期以标题行计数作代理量，不冒充该项已跑。

**⑤ FROZEN 标注前仍须补跑的两件（DRAFT 阶段未完成，不得当作已验）**：(a) 若评审期 §2 文本有任何改动，③ 的编辑清单、锚命中数与三对 sha256 全部作废，须按 FROZEN 版重新生成清单并重跑；(b) 第 1、2、4、5、6、7 项须在 FROZEN 版上全量复跑（复跑分档规则：FROZEN 标注前与落地后核验前两个时点不得窄化）。

**⑥ v1.1 改稿轮窄化复跑（2026-11-26，human OQ 裁定回灌后）**——按复跑分档规则只复跑被改 T 的验证项，复跑范围与结果如下：

- **复跑范围**：T5（ADR-020 追加块文本变更）→ 重跑 ③ 装配沙盘 + 第 8 项 ADR 形态；T1/T2/T3/T4/T6/T7 文本未改 → 只跑**同一性证明**，不重跑其逐项计数。§4/§6/§3.1/§5/§7/Status 属非 §2 散文面，不经装配器，只重跑第 1、2 项形态门。
- **③ 装配复跑**：`assemble-edits.mjs` 仍 `ok:true`，16 条 oldStr 逐条恰命中 1 次（锚全部未动，证明 v1.1 的散文改动没有碰任何承重锚）。三件 after sha256 = architecture `47c6ed1d…ca48`（**与 v1.0 逐字相同**）、contract `395f822a…4793`（**与 v1.0 逐字相同**）、ADR `db0843e8…bb65` → **`1b63ed7a…4edd`**（T5 块变更所致，预期内）。前两件 sha 不变即「§2 只有 T5 改动」这句声明的机械证据，不靠人读 diff 自证。行数与行尾同 v1.0：578 / 176 / 380，CR 计数 == `wc -l`，零混合行尾。
- **第 8 项复跑（装配副本 ADR.md）**：`^## ADR-` = 20、`^## ADR-020 ·` = 1、`^## ADR-021` = 0；ADR-020 五小节（日期 / 决策 / 理由 / 备选与放弃原因 / 关联）各恰 1；debt 指针在场（`REQ-261126-custom-target-points-edit` 2 处、`TECH-261126-preset-override-seed-equal-semantics` 3 处）；**负向新增断言**：ADR-020 段内 `交 human 确认为 OQ` = 0（待定语气已全数清出决策档，这是本次 §2 改动的唯一目的）。
- **第 6/7 项同一性复跑**：architecture 的 `预置分值覆盖` = 4、`ADR-020` = 4、changeId = 2、负向两项 = 0；contract 的旧值命中 = 0、`"points": 100,` = 1、`"delta": -100,` = 2、`"balance_before": 123,` = 2、契约变更记录 = 1——全部与 v1.0 预期逐字相同（因两文件 after sha 未变，此项实为冗余复核，仍照跑以留痕）。
- **第 1/2 项复跑**：`--preflight` → `ok:true`、`anchorCount:3`、`anchorUnion` 三件不变、`findings:[]`、`advisories:[]`；`--cite-check --phase draft` → `ok:true`、`checkedCount:13`、`missing:[]`、`unverified:[]`、`notChecked` 18（16 result + 2 unlabeled）。两次实跑输出见下方 ⑦。
- **未复跑项（如实申报）**：第 4 项 `spec-anchor-check` 与第 10 项契约 JSON 严格解析未在 v1.1 重跑——前者只读仓内路径、装配副本不在其读取路径上（v1.0 已以标题行计数 48/48 作代理量，v1.1 未新增或删除任何标题行，代理量不变）；后者的输入（契约 after sha）与 v1.0 逐字相同，结论必然不变。两项仍须在 FROZEN 前与落地后按 ⑤(b) 全量复跑。

**⑦ v1.1 形态门实跑输出（2026-11-26）**：

```text
$ node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md
ok:true  gate:landing-preflight  section2BodyFound:true  anchorCount:3
anchorUnion:["docs/architecture.md","docs/contracts/interface-contract.md","docs/decisions/ADR.md"]
advisories:[]  findings:[]

$ node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md --phase draft
ok:true  gate:landing-cite-check  phase:"draft"  frozen:false  targetCount:3
checkedCount:13  missing:[]  unverified:[]  notChecked:18（16 role=result + 2 role=unlabeled）
coverage:{fenced:true, inline:true, blockquote:false}
```

**⑧ v1.2 改稿轮窄化复跑（2026-11-26，收口 architect-reviewer R1 的 F1/F2 后）**——复跑范围 = ③ 装配沙盘（作同一性证明）+ 第 1、2 项形态门 + F1 计数取证；**未复跑第 4–13 项**，理由 = 本轮 §2 的落地围栏块零字节变动、canonical 处方零变，各项判据的输入未变（F3 亦明确不改）。结果：

- **装配同一性**：`assemble-edits.mjs` → `ok:true`，16 条 oldStr 仍逐条恰命中 1 次；三件 after sha256 **与 v1.1 逐字相同**——architecture `47c6ed1d…ca48`、ADR `1b63ed7a…4edd`、contract `395f822a…4793`（以 `afterSha256.startswith(<v1.1 值>)` 脚本化核对，三件均 `True`），`afterLines` 579 / 177 / 381 亦不变。这是「F1/F2 只改散文与 cue 行、未动任何落地围栏块字节」的机械证据，不靠人读 diff 自证。
- **形态门**：`--preflight` → `ok:true`、`section2BodyFound:true`、`anchorCount:3`、`anchorUnion` 三件不变、`advisories:[]`、`findings:[]`；`--cite-check --phase draft` → `ok:true`、`phase:"draft"`、`frozen:false`、`targetCount:3`、`checkedCount:13`、`missing:[]`、`unverified:[]`、`notChecked:18`（16 role=result + 2 role=unlabeled）、`coverage:{fenced:true, inline:true, blockquote:false}`。与 ⑦ 的 v1.1 输出逐字段相同。
- **F1 计数订正的取证**（本轮实跑，命令 + 输出）：`grep -cF "（契约变更记录" docs/contracts/interface-contract.md` = **13**；`grep -nF` 逐条行号 = `89`/`90`/`111`/`112`/`113`/`131`/`163`（§1.3 内 7 条）+ `248`/`250`（§1.4 末 2 条）+ `360`/`362`/`364`/`366`（§四 末 4 条）；§1.3 的节域边界由 `grep -n "^## \|^### "` 定为 `:44`（`### 1.3 各 view 类型定义`）至 `:231`（`### 1.4`）之前。
- **残留计数核对**：`grep -c "既有四条"` 全文 = **5 处**，逐处定性 = ① `:5` Status 修订注记（引用被订正的说法以留根因）② `:270` T6 改法段（同前，记根因）③ `:631` **本条自检句自身**（自指伪影：本句为报数而引用该字符串，遂把自己计入命中集——正是 §5 三规则第 2 条「白名单须从处方新文正推、处方文本自带字面也计入命中集合」所指形态，故此处按实报 5 而非 4）④⑤ `:683`/`:691` 属 §7 reviewer R1 段（判官 append-only 区，作者不改）。结论：**全文无任何一处仍以「四条」作有效量化声明**，有效声明只有订正后的「全文 13 条 / §1.3 内 7 条」。
- **本轮未做的事（如实申报）**：未跑第 4 项 `spec-anchor-check`（本轮不增删任何 canonical 标题行，且该脚本只读仓内路径、装配副本不在其读取路径上；v1.0 代理量 48/48 仍有效）、未跑第 10 项契约 JSON 解析（输入 after sha 与 v1.1 逐字相同，结论必然不变）。两项仍按 ⑤(b) 在 FROZEN 前与落地后全量复跑。

**⑨ 装配清单固化为 packet 制品（2026-11-26，主线程请求；R2 靶向复核 PASS 之后追加，纯证据面）**——v1.2 沙盘用的那份 16 条编辑清单已原样落盘为 `delivery/review/261125-arch-review-preset-points-config/landing-edits.json`（99 行 / 22,389 字节 / sha256 `1c1d11642ad3dd4bb0ddb8e2810b5ecb98596f47b05dad809d58e81d14f0c2a9`，与临时沙盘件 sha256 逐字相同，即**同一份清单**、非重生成件）。性质 = **§2 围栏块的纯机械翻译件**：`oldStr` 逐字取自各 T 的「原文」块（或「追加」块标签行内点名的锚），`newStr` 逐字取自对应「替换后 / 追加」块（追加型 = 锚 + CRLF + 新内容，按各标签行写明的公式组装），多行串一律按基线 F 写 CRLF（清单内 `\r\n` 转义 36 处）；**零新增设计判断、零文本改写**，故不构成对 R1 GREEN / R2 PASS 复审面的改动（§2 与三对 sha256 均未变）。结构 = 顶层单键 `edits`，每条四键 `file` / `label` / `oldStr` / `newStr`（`assemble-edits.mjs` 直接消费形态，无 `copy` 键——本批无伴随复制件）。分组 = architecture 9 条 / ADR 1 条 / contract 6 条。实跑复核两件：① 以该落盘件跑 `assemble-edits.mjs`（输出根在仓外）→ `ok:true`、输出恰为 manifest 三文件、三件 after sha256 = `47c6ed1d…ca48` / `1b63ed7a…4edd` / `395f822a…4793`（与 v1.2 值逐字相同）、afterLines 579 / 177 / 381；② **独立第二信号**——不依赖装配器自证，逐条以 `content.count(oldStr)` 对现行磁盘文件重数命中，16 条**全部恰为 1**（0 次 = 上游漂移、>1 次 = 锚串太短，两者都会被装配器 fail-loud 拦下；两个信号一致方可成文）。主线程可直接以该件落地，无需再生成清单；若 FROZEN 前 §2 任何围栏块被改动，本件即作废、须按 ⑤(a) 重生成并重跑（届时三对 sha256 全部失效）。

---

## 6. 留根清单

- **「恢复出厂默认分值」语义未建**：OQ-2 选 (a) 时成立。重评触发 = 家长实际提出「恢复默认」诉求，或出厂种子第二次换代且需要让在役设备重新跟随种子 → 先回 `/requirement-change` 补 AC，再进架构面。本批不预留命令位、不在 canonical 写「以后再加」。
- **debt 引用 ①（OQ-1 裁定衍生，requirement 域）**：`docs/debt/requirement/REQ-261126-custom-target-points-edit.md`——自定义奖励目标分值不可编辑（只有新增 / 删除）。`status: deferred` / `severity: SHOULD` / `owner: /requirement-change loop` / `trigger:` 家长提出「改自定义奖励分值」诉求时立项；或下一次需求面变更批顺带裁。与本批的关系 = human 2026-11-26 裁 OQ-1=(c) 的账本载体；本批 canonical 按预置-only 落地，若该条目将来立项，状态模型与命令形态可直接承接（ADR-020 备选⑦ 已记），不需二次建模。
- **debt 引用 ②（OQ-3 裁定衍生，tech 域）**：`docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`——显式覆盖恰等于出厂种子时「保留」还是「归一化删键」。`status: deferred` / `severity: COULD` / `owner: architect / 下一次 /arch-change`（预置种子换代或积分架构批）/ `trigger:` 线上观测到家长改过预置分值后又遇出厂种子换代；或下一次预置默认值换代 / 积分目标配置架构批。与本批的关系 = 本批按「保留」实施（ADR-020 决策② 已标为实施口径而非定案语义），观测窗自上线起算；两种写法在下一代种子到来前行为等价，故不构成不可逆承诺。与本节「恢复出厂默认分值」留根（OQ-2 裁定 = 本批不做）相邻，届时一并评估。
- **同值 no-op 与「显式值保留」的未覆盖交集（R1 F2 并入，紧邻上一条 debt）**：本批定了两条各自合理的规则，它们的交集有一处**没有被任何一条显式覆盖**——① 决策③：新分值 == 当前生效分值 = 幂等 no-op（不写盘、不 bump revision）；② 决策②：家长显式改过的值即使恰等于当时种子也保留、跨换代存活。交集情形 = **该项从未被改过（无覆盖键、生效值 = 种子）时，家长把它显式设为这个种子值**：按 ① 判为 no-op → 覆盖键不物化 → 下一次出厂种子换代时该项**跟随新种子**，即 ② 承诺的「显式表达过的值存活」在这条路径上不成立。对照路径 = 先改成别的值再设回种子值：第一步已物化覆盖键，第二步是真实写入（生效值 ≠ 新值），覆盖留下 → 换代时保住家长定的值。**两条路径的差别只在「下一次种子换代」这个未来时点显现**，且**均不违 requirements S-F6.5 AC5**：AC5 约束的是改值后的可见结果（该预置项分值更新为新值、名称/美术/数量不变、不产分录、不改余额、激活项联动刻度与门槛），no-op 路径的可见结果与要求逐项一致（分值本就是该值、零分录、余额不变、刻度无需变化），AC5 没有要求「显式改值必须留下一条配置痕迹」。**本批处置 = 保持 no-op（不改 §2 处方）**，理由三条：写穿（write-through）会让每次同值命令都 bump revision 并推一帧内容不变的 restore 帧，与「revision = 每次真实写入 +1」这条被 SKILL.md 与 §6.5 当作对账锚的既有不变量相冲；影响窗口窄（需种子第二次换代 + 该设备仍在役 + 家长恰好设过与种子等值的值三者同时成立）；**它与 `TECH-261126-preset-override-seed-equal-semantics` 是同一决策的两面**——若该条目最终裁为「归一化删键」，本交集自动消失（两条路径都不留覆盖，行为一致）；只有裁为「保留」时才需要接着决定 no-op 要不要改成 write-through。故**建议与该 debt 条目同批裁断、不另立条目**（第三条路「写覆盖但不 bump revision」不建议：它会破上述 revision 不变量，代价大于收益）。

  可直接追加到 `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`「影响面」段末的散文（**交主线程落笔，architect 不改 debt 文件**；逐字复制下方围栏内容，不含围栏）：

```text
另有一处与本条目同源的交集（261125 批 PROPOSAL §6 留根提出，architect-reviewer R1 F2 并入本条）：改值命令对「新分值 == 当前生效分值」按幂等 no-op 处理（不写盘、不 bump revision），因此从未被改过的预置项（无覆盖键、生效值 = 出厂种子）被家长显式设为该种子值时不会物化覆盖键，下一次种子换代时该项会跟随新种子；而「先改成别的值、再设回种子值」的路径会留下覆盖键，换代时保住家长定的值。两条路径的差别只在「下一次种子换代」这个未来时点显现，且都不违 requirements S-F6.5 AC5——AC5 约束的是改值后的可见结果（分值生效、名称/美术/数量不变、零分录、不改余额、激活项联动刻度与兑换门槛），no-op 路径的可见结果与之逐项一致，AC5 并未要求「显式改值必须留下配置痕迹」。与本条目的耦合关系：若本条目最终裁为「归一化删键」，该交集自动消失（两条路径都不留覆盖、行为一致）；只有裁为「保留」时，才需接着决定同值命令是否改为 write-through（代价 = 每次同值命令都 bump revision 并推一帧内容不变的 restore 帧，与「revision = 每次真实写入 +1」这条被 QQ skill 与 arch §6.5 当作对账锚的既有不变量相冲）。故建议与本条目同批裁断，不另立条目；261125 批的实施口径为保持 no-op。
```

- **预置项增删时的孤儿覆盖键**：本批把「覆盖键不在预置 id 集合内」定为状态损坏、fail-loud 拒载。这在预置数量固定（requirements S-F6.5 AC1/AC5）的前提下是正确姿态；若日后需求面开放增删预置项，必须同批设计孤儿覆盖的处置（保留 / 丢弃 / 迁移），不得让 fail-loud 变成升级事故。登记为交日落复盘项，不硬治。
- **实现面的架构引据漂移（起草期新发现，登记交实现批 + 主线程）**：`server/gateway/points.py:70` 与 `server/acceptance/test_points_ledger_core.acceptance.py:53`、`:1316` 均引「arch §5.3.2『预置四场景为实现内不可删常量』」——该句已随 requirements v1.72 的镜像改动被替换（现行 §5.4 数据行写「预置四场景不可删除、分值可经家长通道配置」），且节号也已从 §5.3.2 变为 §5.4（起草期 `grep -rn "不可删常量" docs/` = 0 命中，仅存于实现面与 261103 批历史 PROPOSAL）。实现批重钉冻结验收时须把引据改指 arch §5.4 数据行与尾段 + ADR-020；这条漂移不是本批 canonical 改动造成的（本批之前已存在），故不构成本批 RED，但必须在实现批收口，否则引据会二次漂移。
- **设计稿 40 分示例**：spine q4 human 2026-11-24 裁「设计稿暂不动」，本批遵守（§3.1 UI 设计面 = 未触）。重评触发 = 设计母版下次迭代（届时 WF-F6-01 进度线刻度示例与 WF-F6-02 分录示例应一并核对是否要跟 100 分制）。
- **覆盖键的容量与审计**：覆盖映射最多四项、每项一个整数，无容量问题；但「谁在什么时候把哪项改成了多少」本批只落在命令回执与结构化日志里（回执按既有 `target:` 命名空间持久于 state），没有独立的配置变更历史。若家长日后需要「改值历史可回溯」，那是新需求，另立项。
- **自律件（不进 canonical）**：本批 §2 的锚全部以机械提取取得、未凭目视转录：13 个「原文」围栏块由 `--cite-check --phase draft` 逐块对账磁盘现文（`missing:[]`），另 3 个写在标签行内的锚（ADR-019 尾句子串 / 契约 §1.3⑧ 生产纪律条全文 / §12 的 261115 行首子串）与 13 块一起经 `assemble-edits` 实跑，16 条编辑**逐条恰命中 1 次**（0 次即中止）；落地期若上游漂移导致 0 命中，按 `assemble-edits` fail-loud 中止并重排清单，不以「差不多那句」代锚。
- **ADR-020 逐字文本的唯一副本 = T5 的追加块**（§6 不再附副本，防两份逐字文本漂移）；landing 时主线程以该块为唯一装配来源，`--cite-check --phase landing` 对账同一块。

---

## 7. 评审记录

（判官 append-only 区；待 architect-reviewer 四查、轻/主判档与契约四分类正式裁定。主线程不预判结论，作者不自评、不预填 verdict。**§4 三个 OQ 已由 human 2026-11-26 裁定并经主线程派发回灌本稿（v1.1）**：OQ-1=(c)、OQ-2=(a)、OQ-3=暂不定死 + debt + 暂按 (a) 实施。回灌触及 Status 行与修订注记、§4 三条裁定行、§6 两条 debt 引用、§3.1 证据/队列面行、§5 第 15 项判据口径与本节；§2 仅 T5 的 ADR-020 追加块改动（决策② 与备选③⑦⑧ 的待定语气改为已裁口径 + debt 指针 + 关联段补两条 debt），T1/T2/T3/T4/T6/T7 的 canonical 处方零改动。故 reviewer 对 §2 的四查可窄化复审至 T5 块（其余六 T 文本与 v1.0 逐字相同），但轻/主判档与契约四分类仍须全量裁定。）


---

### 审稿记录 · architect-reviewer · R1 · 2026-11-26

verdict: GREEN

**评审对象** = PROPOSAL DRAFT v1.1（§2 T1–T7 + T6 契约包三节 + §5 验证集），本轮 = R1 全面审（§7 原为空，四查全量，不因 v1.1 自称只改 T5 而窄化）。**canonical 未触**：本批 packet-bound，起草只写本 PROPOSAL；工作树里 `docs/architecture.md`（2 处）与 `docs/requirements.md`（v1.72）的未提交改动是需求面批的镜像改动，非本起草产物（`git diff HEAD` 核实）。因尚无实现 diff，无 reviewedCommit / reviewedTree；本记录只对设计稿裁决。

**判档 = 主路径**。轻路径判据①③④均不满足：①非零语义变化（新增「代码内出厂种子 + state 稀疏覆盖」状态模型与一条改值命令行为）；③触 `docs/contracts/interface-contract.md`；④触 §5.1.2 / §5.2 / §5.3.3 / §5.4 视图结构。只升不降，主路径成立。**Track A 段不触发**：方向已由 human 逐条裁定（改什么 / 出厂默认 100 / 只改分值 / 5–200 同尺 / 线上收口方式），OQ-1/2/3 全 resolved，无根本方案分叉、无人声明红队。

**契约四分类（正式裁定）= `ACCOMPANIES_SPEC_CHANGE`**。依据：requirements v1.72（已 frozen，`docs/requirements.md:751/755/739`）把出厂默认 40→100 并冻结「预置分值可配置」语义；契约 §1.3⑦⑧ 示例载荷（`interface-contract.md:175` `"points": 40`、`:181/:208` `"delta": -40` + `:184/:211` `"balance_before": 63`）与 §1.4 `redeem_points` 示例（`:244` `points":40`）是该 spec 取值的投影，须随 spec 同批携带改 40→100（123−100=23 自洽）；另 §1.3⑦ 字段约束新增「消费方不得硬编目标分值」一句，属承载可配性的消费方约束。**wire 形状零改动**（无新字段 / view / 控制动作 / 私有消息，`target` 四键、分录六键、`asset` 闭集、restore 语义、keyset 分页全不变）。契约包三节（proposedContractDiff / impact / validationPlan）已在 T6 齐备。非 `NO_CONTRACT_CHANGE`：示例取值与新约束句是契约文件内容真实改动，且漂移会经固件 host 夹具（`reward_goal_config.acceptance.c:32` 自陈「出厂态回归：默认游乐场 40」）传导；非独立 `CONTRACT_CHANGE_REQUIRED`：无新增 wire 表达，全部随 spec 携带。故契约文件正确留在 landing-manifest、T6 保留。

**spike 结论 = 认可「本批不引入新机制」**。`preset_points` 是 `points/state.json` 的 additive 可选键，沿用同模块 `targets`/`active_target`/`receipts`「缺席 = 出厂态、旧文件可读」先例；不接新外部服务、不新增存储/消息/检索组件、不新建端到端通路、不灌存量数据、不跑一次性迁移（`points.py:72-79` 亲核四预置仍为模块级元组，覆盖键为纯增量）。兜底句（若改判命中则按 ② 最小验证包 + 真机观测 + 首尾 canary）成立。

**四查结论**：

1. **意图保真 PASS**。human 三条原话全部落地：①「游乐场40分这个不对，把他取消掉」→ 出厂种子 40→100（T4）+ 契约示例换代（T6）+ requirements v1.72；②「这些预制的奖项分支后面可以改，不能像这次还要走需求变更」→ T1 种子+覆盖模型 + T2 读侧合并单源 + T3 改值命令 + ADR-020；③「就是那几个要预出的图片，我们把它预制了，它的分支应该是可配置的呀」→ 名称/美术固定、仅分值可配（T1/T3）。human 拍板（默认 100 / 只改分值 / 名称美术数量固定不可删 / 改值零分录不改余额 / 激活项改值联动进度线与门槛）逐条命中（T3/T4/ADR-020 决策①③⑤）。三条 OQ 裁定精确回灌：OQ-1=(c) 预置-only + debt `REQ-261126-custom-target-points-edit`（ADR-020 备选⑦ + §6 debt ①，条目读核 `status: deferred`/`severity: SHOULD` 与裁定一致）；OQ-2=(a) 不做恢复默认（§6 留根 + ADR-020 备选⑧，未另立 debt，与裁定「不做 + 留根」一致）；OQ-3=暂不定死 + debt `TECH-261126-preset-override-seed-equal-semantics` + 暂按保留（ADR-020 决策② + 备选③ 已把「保留」降为实施口径并挂 debt，条目读核 `status: deferred`/`severity: COULD`/`owner: architect` 一致）。**无夹带未授权语义**：自定义改值（OQ-1 排除，备选⑦）、恢复出厂（OQ-2 排除，备选⑧）、改名称/美术/增删预置（T1/T3 明确固定）均未越界；§2 未暗改 requirements 已冻结行为。

2. **纪律合规 PASS**（附 F1 计数订正）。arc42 骨架与锚稳定：T1 数据行/尾段落在 §5.4 小节内（`architecture.md:283` 节首、`:307` 尾段），T4 在 §5.3.3（`:281` 后）、T7 在头部行与 §12 表首，**均不新增小节**（archSectionCount 须仍 48，spec-anchor-check 亲跑 `ok:true`/`archSectionCount:48` 核验）。三份分工句：决策本体归 ADR.md（T5，架构只在 §5.4 数据行标「决策本体 = ADR-020」、尾段末标「(ADR-020)」）；数据格式归 contracts（覆盖映射形状刻意标 `spec-silent`、不进 canonical，§0「spec 关系总说明」与 §3.1 双处声明）；需求与阈值归 requirements（5–200 值与预置清单权威在 requirements，架构只承载行为绑定——见 F3 指针化建议）。五段固定式：T1–T7 各含 问题/证据/根因/改法 + 「目标文件：」行，7 条目标文件行亲计 = 7。**landing-manifest ≡ 各 T 目标文件并集**：T1/T2/T3/T4/T7→`docs/architecture.md`、T5→`docs/decisions/ADR.md`、T6→`docs/contracts/interface-contract.md`，并集 = manifest 三行，`--preflight` 亲跑 `anchorCount:3` + `anchorUnion` 三件集合相等、`findings:[]`/`advisories:[]`。硬项：起草期实证齐（§5 基线 A–H 实跑回填；我亲跑 A `spec-anchor-check` = 78/48/20/44/errors[] 逐字同基线 A、preflight、cite-check 三项均绿）；目标文件锚清单在场；spike 申报在场。§5 三规则：①预期值现跑——契约 40 值命中亲核 = 恰 4 行（`:175/:181/:208/:244`），与处方一致；②白名单正推——item 6 的 `v1.71 frozen` 现树亲计 = 2（头部第 7 行 + §12 的 261103 历史行），T7 刷头部后 = 1，whitelist 定义正确；③负向配正向——第 5/6/7/8/9 项成对。

**F1（须订正，散文级）**：T6 两处「既有四条契约变更记录」（改法与追加块 cue）与实测不符——契约全文（契约变更记录…）恰 **13 条**、其中 §1.3（`:44`–`:230`）内 **7 条**（`:89/90/111/112/113/131/163`），「四条」无任何口径成立；此句不进落地字节，建议改「既有契约变更记录」去数字或写实数。订正属 §2 散文，按 §5⑤(a) 须复跑 item 1/2（不触碰落地块），建议并入其它 FROZEN 前修订一并跑。

3. **撞车复核 PASS**。architecture 既有节：T1 改 §5.4 数据行与尾段，**需求面镜像句「预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100」逐字保留**（仅前后增列事实），符合 arch-change「逐字镜像随需求面审、超镜像的机制描述升格本 loop」——本批正是该升格路径。ADR：现行末条 ADR-019（`grep -c "^## ADR-"` = 19 亲核、`ADR-020` 三 canonical 零命中亲核），ADR-020 新号不跳号、ADR-001~019 零改。§10「决策记录」为 MVP 时代冻结历史档（`architecture.md:521` 明示新决策一律只登记 ADR.md），**故新增 ADR-020 不需要同步 §10**——PROPOSAL 未触 §10 正确。既有回执命名空间/CLI 子命令：T3 推荐 `target-set-points` 与既有 `target-add`/`target-switch`/`target-delete` 同族、回执沿用 `target:` 前缀命名空间，是其上新动词、不撞名（契约全文零处提这三个动词，亲核一致）。state 键族：`preset_points` additive，与 `targets`/`active_target`/`receipts` 同纪律，不撞。同批 requirements v1.72 镜像与本 PROPOSAL 接口一致：T1 §5.4 锚取自工作树现文（含 v1.72 镜像 100），baseline H 已申报工作树含未提交镜像改动，`git hash-object docs/architecture.md` 亲核 = `113a4087e9e7af67b783685af754c636c86e6665`（= 基线 H）。

4. **牵连面完整 PASS**（附 F2/F3 advisory）。反向锚：requirements S-F6.5/S-F6.4 锚「arch §5.1」（`:743/:759`），本批改 §5.1.2（§5.1 子节）不破锚，spec-anchor-check 绿。§5.5.2 资产登记（现树 `sc-wheel（游乐场 100）`）已由需求面批镜像升级、本批不触（manifest 覆盖整个 architecture.md，无遗漏）。契约指针刷新：T6 改 §1.3⑦字段约束 + ⑦⑧ 示例 + §1.4 redeem 行 + §1.3 末追加记录段，落点（§1.3⑧「生产纪律」条 `:229` 全文之后、`### 1.4` `:231` 之前）亲核为 §1.3 末尾，与既有「记录段紧邻所触小节」惯例一致。镜像句边界：T1/T3/T4 均「原句逐字保留 + 接续」，无覆盖式改写。ADR / QQ write skill 与板侧 answer skill 实现面交接：§3.1 三行 + §3.2 D 类 7 行 + §3.3 第 4 项（含「为何不入 manifest」预答）+ T6 impact 均已清单化；板侧 answer skill `:22/:26/:30` 硬编「缺键 = 游乐场 40」经我实读核实（`server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md`），points.py `:70` 引「arch §5.3.2 不可删常量」经实读核实，§6 漂移留根成立。

**F2（advisory）**：T3/ADR-020「同值改值 = 幂等 no-op（不写盘）」与决策②「显式改过的值即使恰等于种子也保留」存在一处未显式覆盖的交集——当无覆盖键、生效值 = 种子（如 100），家长又把该预置设为 100 时，按 no-op 不写覆盖，此后再遇种子换代该项会跟随新种子（而非「保留家长显式 100」）。这不违 requirements AC5（值未变、诚实行为、回执标未变更合法），但在「保留」哲学下属边界，建议在 §6 留根或 TECH-261126 影响面补一句说明该形态归 debt 观察，避免实现批/后续架构批各自解读。**F3（advisory，可选整洁化）**：`5–200` 阈值在架构 §5.2 ⑥E（旧有）与本批 §5.4 尾段各出现一次、同档内第二份；建议 §5.4 尾段改「与自定义目标同一把尺（见 §5.2 ⑥E）」，减少同文件第二份常量（不影响落地语义）。

**Findings 汇总**：F1 = 「既有四条契约变更记录」计数错误（须订正，散文级，触 §2 T6 但不动落地字节）；F2 = no-op/保留语义交集建议并入 §6 或 TECH-261126（advisory）；F3 = 5–200 指针化建议（advisory，可选）。**三项均不构成设计实质缺口、不影响 canonical 落地字节与语义，故不 BLOCK**；F1 建议 FROZEN 前订正。

**FROZEN 前置清单（主线程 + architect 执行）**：

- **F1 订正**（§2 T6 散文去数字或改实数）后按 §5⑤(a) 复跑 §5 第 1/2 项（`--preflight` / `--cite-check --phase draft`）；若同时采纳 F3 且改的是 §5.4 尾段落地块，须重跑 §5 第 3/6/7 与装配 sha256。
- **§5 全量复跑**（§5⑤(b) 硬约束，不得窄化）：第 1（preflight）、2（cite-check draft + landing）、3（assemble-edits 沙盘，16 条 oldStr 各恰命中 1 次，输出仅 manifest 三文件）、4（spec-anchor-check 仍须 48/78/20/44/errors[]）、5（requirements hash 双时点 = 基线 B `2e285aeb6d2decb5d35776ad1d7d92eaf14350a4`）、6（architecture 新旧句正反配对 + `v1.71 frozen` 白名单 = 1）、7（contract 新旧值正反配对）在 FROZEN 版全量重跑。
- **未提交镜像改动落地顺序（baseline H 硬约束）**：落本批前须确认 requirements v1.72 批在 `docs/architecture.md` 的两处镜像（§5.4 数据行 `:292` + §5.5.2 资产登记）**已提交 main 或与本批同批落地**——否则 §5.4 数据行锚按现树提取、基准不同会 0 命中致 assemble-edits fail-loud。建议镜像先由需求面批落 main，本批再独立落。

- **manifest 再核**：landing-manifest 三行 = {`docs/architecture.md`, `docs/decisions/ADR.md`, `docs/contracts/interface-contract.md`}；契约在 manifest 内 → 合并必经 `pre-merge-escalation-gate.mjs` 三件联立（FROZEN PROPOSAL + PASS landing-verdict + manifest 覆盖契约路径）。
- **落地后核验**（§5 第 8–13 项，post-commit）：ADR append 形态（删除列 0 / `^## ADR-`=20 / `^## ADR-021`=0 / 五小节各 1）、真实 diff 范围 = manifest 三文件（证据/记账面不计）、契约 JSON 严格解析自洽复跑（失败块仍恰 1、2；`target.points=100`/`delta −100`/`before 123`/`after 23` coherent）、contract-lint warnings ⊆ 基线 E 单条、需求 hash 仍 = 基线 B、落地后全量复跑第 1/2(landing)/4/5/6/7 且 landing-verifier 逐文件人读核对无夹带（尤其零 requirements v1.72 回改、零 glossary / UI / `.claude/**` / 实现面改动）。架构+契约面旧核验义务不变：**PASS landing-verdict 须由 landing-verifier 出**（合并闸机械凭据）。

**记录边界**：本记录 append-only，只写评审结论与 FROZEN 前置；不改 §2 处方、不落 canonical、不自评降级。评审对象为设计稿，实现 diff 评审留待 packet-bound 落地后另轮（届时补 reviewedCommit / reviewedTree）。


### 审稿记录 · architect-reviewer · R2 靶向复核 · 2026-11-26

verdict: PASS（R1 GREEN 维持）

**范围** = 只核 R1 F1/F2 收口 + 无新问题（不重跑全量四查）。评审对象 = PROPOSAL DRAFT v1.2；无实现 diff，无 reviewedCommit / reviewedTree。

**F1 收口 PASS**：`grep -cF "（契约变更记录" docs/contracts/interface-contract.md` 亲核 = **13**；§1.3（`:44`–`:230`）内亲核 7 条 = `:89/90/111/112/113/131/163`，§1.4 末 2 条 = `:248/250`、§四 末 4 条 = `:360/362/364/366`，与 v1.2 :270 订正枚举逐条一致；改法段已把「四条」改实测「全文 13 条 / §1.3 内 7 条 / 本批新条为 §1.3 内第 8 条」并记根因（未全文件枚举），:361 cue 去数字并附计数指针、cue 定性仍「追加」。全文已无有效「四条」量化声明——`既有四条` 亲核 5 处，逐处 = :5 Status 留根 / :270 根因 / :631 自指伪影（作者已如实申报）/ :683、:691 属本人 R1 append-only 段，均非有效声明。

**F2 收口 PASS**：:641 §6 新留根准确复述 R1 F2 交集（无覆盖键、生效值 = 种子时显式设回种子值 → no-op 不物化覆盖 → 下次种子换代跟随新种子），对照了「先改他值再设回」路径（第一步物化覆盖键、换代保住），正确定性差异只在未来换代时点、且不违 requirements S-F6.5 AC5（AC5 只管可见结果，未要求配置痕迹）；保持 no-op 的三条理由（revision = 真实写入 +1 不变量 / 影响窗口窄 / 与 TECH-261126 同一决策两面）成立；与 ADR-020 决策②/③ 自洽（② 是既有覆盖等种子时保留、③ 是 no-op 不写盘，二者交集正是本条所述，非矛盾）；与 TECH-261126 同批裁、不另立条目的处置正确。:643-647 供主线程并入 debt 的散文与留根一致。

**§2 落地字节零变 PASS**：独立复核 T1 §5.4 块（:98）、T5 ADR-020 块（:240-247）、T6 五块（:259/:265/:352/:358/:364）与本人 R1 读数逐字相同；v1.2 相对 v1.1 的 §2 差异只在 :270 改法段散文与 :361 cue 行（均在围栏块之外），落地块集合未变。作者报三对 after sha256 与 v1.1 相同、assemble-edits 16 条各恰命中 1 次、preflight/cite-check 逐字段同 v1.1——与我的独立复核一致（sha 为作者机跑；本例以「围栏块逐字比对 + 结构论证」独立佐证）。

**F3**：明确不改，理由成立（改 §5.4 尾段会使装配 sha 作废、复跑成本不抵收益；F3 原为可选建议）。接受。

**新问题扫描**：v1.2 新增内容（Status 修订注记 / :270 / :361 / §5 ⑧ 窄化复跑留痕 / §6 F2 留根 + debt 散文）均属证据与留根，未改 §2 处方、未引入新语义或新撞车；§5 ⑧ 如实申报未复跑第 4–13 项，FROZEN 前全量复跑义务仍在（沿用 R1 FROZEN 前置）。**无新 finding**。

**结论**：R1 GREEN 维持。R2 记录 append-only，不改 §2。评审对象为设计稿；实现 diff 评审留待 packet-bound 落地后另轮（届时补 reviewedCommit / reviewedTree）。


verdict: GREEN

（上行为合并闸归一 token：R2 靶向复核结论 = PASS，按 `pre-merge-escalation-gate.mjs` 的 `isGreenVerdict` 约定（取 §7 逐行 `VERDICT_STATUS_RE` 命中的最后一个 token、要求 = `GREEN`）归一为最终 `GREEN`；R1 GREEN〔:650〕与 R2 PASS〔:709〕原文保留不改，本行只补末 token，不改任何既有行与结论。）


（行号订正（append-only，无 verdict token）：本批 §7 内三条 `verdict:` 行实际位置 = **:669** `verdict: GREEN`（R1，v1.2 因 §2/§5/§6 增行已从 v1.1 的 :650 下移）+ **:709** `verdict: PASS（R1 GREEN 维持）`（R2）+ **:726** `verdict: GREEN`（本条归一）；合并闸取逐行命中末 token = :726 `GREEN`。上一段括注里的「:650」为 v1.1 旧位置，以本行为准，结论不变。）
