# PROPOSAL · 261212-arch-review-contract-wording-calibration

> **状态：FROZEN v1.1 · 2026-12-12 · 主路径 Track B，R1 GREEN → 修订 → R2 GREEN，由主线程凭判官 GREEN 标冻**（起草 = architect，主线程派发；作者≠判官，§7 由 architect-reviewer 自写，作者全程未自标 FROZEN。**FROZEN 留痕**：human 立项 ack = 2026-12-12 原话「启动 W4」（tech-debt-reduction W4 项 14）；architect-reviewer R1 GREEN，唯一待办为落地前订正分类字面，已随 v1.1 落实；R2 复核 GREEN、无必改项，判档主路径、不进 Track A。契约面自 261015 批起无人类签字门，合并过机械凭据闸。落地恒归主线程 packet-bound。）
> **修订注记（v1.0 → v1.1，2026-12-12，按 §7 R1 裁定与主线程 2026-12-12 修订指令回灌，§7 原文不动）**：**其一，分类字面订正**——三条契约变更记录块（T1-d、T2-e、T3-d）的分类字面逐条改为 §7 的正式裁定（T1 = `SPEC_CONTRACT_DRIFT`、T2 = `CONTRACT_CHANGE_REQUIRED`、T3 = `ACCOMPANIES_SPEC_CHANGE`）。**其二，T3 与 T4 的协议帧文字改为机制中立**——原新文字里「由设备侧配置决定」「仅在设备侧协议版本配置为 2 / 3 时使用」在并行的固件包 `261212-ws-protocol-version-pin`（把协议版本钉为固件常量）合并后会变成不实表述，而契约改动不能走实现追平通道，故在本次落地前改为只陈述帧格式与协议版本号的对应关系、不写版本值的来源；T4 协议层行新文字与 §12 新行同型订正。受牵连的散文（T3 / T4 改法段、§3.3、OQ-0）与 §5 预期值同步更新，`landing-edits.json` 已重新生成并在仓外副本上重新装配实跑（留痕见 §5 ⑥）。T1-a、T3-a 等全部原文块零改动。
> **承载 ARQ**：`ARQ-260907-contract-1-5-strip-wording`（`docs/debt/tech/`，本批 T1 的直接来源；条目写明的校准口径即 T1 处方。条目的结项动作〔状态改 closed、`closedBy` 回填〕归主线程，architect 不改账本）。同批顺带闭合两项无独立账本条目的契约文字陈旧问题（§2.2 学校课程表示例、§四 Opus 二进制帧行），来源 = `delivery/workstreams/tech-debt-reduction/task_plan.md` 项 14 的 W4 启动记录。
> **review 轨**：Track B 常驻入口，architect 自评**主路径**——轻路径判据③（不触 `docs/contracts/**`）不满足，本批三处改法直接修改契约文件；判据①④ 的逐条核对见 §0 判档自评表。Track A 段不触发：条目已给出校准口径、收益与影响明确，方向清晰，无根本方案分叉，无人声明红队。最终判档归 architect-reviewer，只升不降。
> **packet-binding（FROZEN 生效）**：packet-id = 本 `PROPOSAL.md` §2 改法集（T1–T4，契约包三节并入 T3）+ §5 验证集。packet = FROZEN PROPOSAL + landing-manifest + architect-landing-summary（review id = `arch-review-261212-contract-wording-calibration`）。
> **landing-lane**：`packet-bound`。canonical 落地恒归主线程；本起草只写本 PROPOSAL，不直改 `docs/contracts/interface-contract.md`、`docs/architecture.md`，不碰任何实现面文件。
> **riskTier**：low（改动面只有两份文档、零代码、零部署、零线上数据；wire 形状、解析规则与职责语义均不变；唯一需要留神的是契约文字被下游当事实源引用，故每处改动都配了正反断言）。
> **review profile**：架构面 + 契约面（触契约分支，显式标注）；G1 指令根 / G2 角色流程定义 / G3 强制执行层 = 零触。
> **触契约四分类初判（authoritative 枚举 = `.claude/rules/contracts.md`）**：主 `SPEC_CONTRACT_DRIFT` + 次 `ACCOMPANIES_SPEC_CHANGE`。理由见 T3 末尾「契约包三节」的 impact 节；最终分类归 architect-reviewer，若正式裁定与初判不同，主线程落地前把三条契约变更记录行里的分类字面同改为正式值。**〔v1.1 追记〕正式裁定见 §7**（T1 = `SPEC_CONTRACT_DRIFT`、T2 = `CONTRACT_CHANGE_REQUIRED`、T3 = `ACCOMPANIES_SPEC_CHANGE`；批次 = `SPEC_CONTRACT_DRIFT`（主，T1）+ `ACCOMPANIES_SPEC_CHANGE`（T3）+ `CONTRACT_CHANGE_REQUIRED`（T2）），记录行已按正式裁定订正；本句之前的初判原文保留不改。
>
> **结构字段硬条款**：landing-manifest 围栏块与 packet-id 行是 PROPOSAL 结构字段：**GREEN 结论前必须在场**（最终期限 FROZEN；围栏块置 Status 头部块下方固定位，一行一个目标路径）；判官随 GREEN 结论核对、缺项打回，主线程标 FROZEN 前再人工复核。

```landing-manifest
docs/contracts/interface-contract.md
docs/architecture.md
```

---

## 0. 想实现的效果与差距

**目标效果一句话**：把契约文件里三处与已经上线、并且经过批准的实现不一致的文字，改成与实况一致，让以后按契约字面做评审或做重实现的会话不再把正确部署误判为越权，也不再按过时示例理解课表与音频帧格式。

**现状差距**（三处，均为「文字滞后于实现」，不是实现缺陷）：

1. 契约 §1.5 第 3 条开头写网关「拿到回复文本用正则切出 display 块」。实况是：display 块的物理剥离由引擎部署副本的流式状态机完成，网关是机械校验与下发的唯一权威，并保留一层纵深防御。架构文档 §2.3 早已登记了这个分工，两份文档互相矛盾。
2. 契约 §2.2 的学校课程表示例只列到第 6 节。实况是课表为 7 节，板侧技能文本与冻结验收件已按 7 节写。
3. 契约 §四的「Opus 二进制帧」行写上行使用 BinaryProtocol v2/v3。实况是设备协议版本取 1，上下行都是不带二进制头的裸 Opus 帧；架构文档 §5.1.1 协议层那一行也有同一处不准确。

**非目标（本批不做）**：

- 不改任何代码：`server/**`、`firmware/**`、`server/acceptance/**`、`server/tests/**`、`server/deploy/**` 全部零改动。
- 不部署、不连线上环境、不动线上数据。
- 不改 `docs/requirements.md`（现行 v1.76 frozen，本批与它无交集；§5 以文件哈希双时点核对防误改）。
- 不改 wire 形状、不改 B1 课表 MD 的表体结构与解析规则、不新增字段 / view / 控制动作 / 私有消息。
- 不顺带修改架构文档里其它提到协议版本的位置（范围外清单与去向见 §3.3）。

**判档自评表（轻路径判据，`.claude/references/arch-change.md`「轻路径判据」节）**：

| 判据 | 是否满足 | 依据 |
|---|---|---|
| ① 零语义变化 | 满足 | 本批不改变任何机制、行为、拓扑、边界或阈值的含义，只让文字与既有事实一致 |
| ② 改动性质限于错字 / 表述澄清 / 指针刷新等 | 满足 | 三处均为表述澄清与示例刷新 |
| ③ 不触 `docs/contracts/**` | **不满足** | landing-manifest 含 `docs/contracts/interface-contract.md` |
| ④ 不触 §1.2 / §2.2 / §2.3 / §5.x / §9 | 不满足（保守计入） | 架构文档的改动落在 §5.1.1 协议层一行与 §12 变更记录表 |

结论：判据③确定不满足，走主路径 Track B。

---

## 2. 问题、根因与改法（T1…T4）

**【新机制 spike 申报】**：本批不引入新机制——不接新外部依赖、不新增子系统、不做数据迁移，改动对象只有两份文档的文字。

### T1 · §1.5 第 3 条：把「切分」职责的执行位写成实况

**问题**：契约 §1.5 第 3 条开头把 display 块的切分写成网关的职责，并且指明做法是「正则切出」。实况是物理剥离在引擎侧完成，网关只做校验与下发。按契约字面阅读的会话会把引擎侧剥离判成越权部署，债务条目 `ARQ-260907-contract-1-5-strip-wording` 正是为此登记的，其触发条件是「下次契约门顺带校准」，自 2026-09-07 登记以来只在 2026-10-12 触发过一次且当时未扩批。

**证据**（起草期实读，逐字片段见 §3.2）：

- 引擎侧剥离：`server/deploy/engine-patch/connection.py:50-58` 引入流式状态机 `DisplayFenceStateMachine`，`chat()` 内对大模型增量文本逐片剥离后才送语音合成，剥离出的块经类型为 `kidpal_display_blocks` 的旁路消息发出（同文件 `:1640-1645`、`:1763`）。该文件 `:57` 的注释自陈「front 是 display_schema 校验与 kidpal/display 中继的权威」。
- 网关侧校验与下发：`server/gateway/front/front_app.py:2479-2493` 截获旁路消息（不透传给设备），把原始块送进统一中继链；`:2299-2363` 的 `build_display_tool_calls` 对每个块先过 `display_schema.validate_display`，不合法的降级为友好提示。
- 网关侧纵深防御：`front_app.py:2269-2283` 的 `strip_display_fences` 是一个正则切分函数，`:2494-2512` 在「携带 text 字段的文本帧」这条路径上仍然调用它——若围栏块经由文本载体漏到网关，网关会再剥一次并把剥出的块送进同一条中继链。起草期核实它是全仓唯一的调用点：自推路径不经过这个函数（自推帧由网关直接构造并过 schema，不涉及文本剥离）。
- 设计侧已登记的分工：`docs/architecture.md:98`（§2.3）写「引擎侧剥离、front 侧机械校验后下发（「引擎为主剥离、front 为校验/relay 权威」分工）」；`docs/glossary.md:30` 对「fence 剥离」的定义也是引擎部署副本状态机。契约与架构两份文档当前互相矛盾。

**根因**：2026-09-07 的 260907-g-relay-fix 包按 human 批准的方案 A 把物理剥离前移到引擎部署副本，但该包遵守契约门纪律没有改契约；契约文字停在更早的形态，之后几次契约批都没有触到这一句。

**改法**：只替换第 3 条的开头子句，把「网关用正则切出」改写为「引擎部署副本剥离、网关是校验与下发的唯一权威、网关另留一层正则剥离作纵深防御」；第 3 条其余内容（schema 白名单、schedule 薄载荷、story floor、积分门禁、控制类分流）逐字不动。按本文件既有惯例在 §1.5 末尾追加一条契约变更记录。

原文（`docs/contracts/interface-contract.md:272` 行首子串，逐字；块 T1-a）：

```text
3. 切分与校验：拿到回复文本用正则切出 ` ```display ` 块，**机械 schema 校验**（
```

替换后（§1.5 第 3 条行首子串，逐字；其后内容不动；块 T1-b）：

```text
3. 切分与校验：回复文本流里 ` ```display ` 块的**物理剥离**由引擎部署副本的流式状态机完成（经批准的部署形态，arch §2.3 与 §5.1.2；剥离出的块经引擎内部旁路消息送到网关，该消息属引擎内部传输、形状不入契约）；**机械校验与下发的唯一权威在网关**，网关在文本流路径上另保留一层正则剥离作纵深防御，对送到的每个块做**机械 schema 校验**（
```

原文（`docs/contracts/interface-contract.md:276` 行尾子串，逐字；作记录行落点的锚；块 T1-c）：

```text
不在 pending 集合内 / 跨连接 / 超时后迟到的回执一律拒绝且不落账）。
```

追加（oldStr = 块 T1-c，newStr = 该锚 + CRLF + CRLF + 本块；即记录段落在 §1.5 第 7 条之后、`### 1.6` 标题之前；块 T1-d）：

```text
（契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `SPEC_CONTRACT_DRIFT`）：§1.5 第 3 条开头的切分职责表述校准为实况——display 块的物理剥离由引擎部署副本的流式状态机完成（经批准的部署形态；剥离出的块经引擎内部旁路消息送到网关），**机械校验与下发的唯一权威在网关**，网关在文本流路径上另保留一层正则剥离作纵深防御。第 3 条其余内容逐字不动；职责语义与 wire 形状零改动（引擎旁路消息属引擎内部传输、不入契约）。依据 = arch §2.3「引擎为主剥离、front 为校验/relay 权威」分工行与 debt `ARQ-260907-contract-1-5-strip-wording` 写明的校准口径。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）
```

目标文件：`docs/contracts/interface-contract.md`（改）

### T2 · §2.2 学校课程表示例补到第 7 节，并在 §2.3 写明节数不固定

**问题**：契约 §2.2 的学校课程表示例只列到第 6 节。真实课表是 7 节，板侧技能文本与冻结验收件自 2026-09-21 起已按 7 节写，契约示例成了唯一还停在 6 节的地方。家长或实现者照契约示例录入，会把第 7 节当成表外内容。

**证据**：

- `server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md:19`（板侧技能文本，workspace-main 同名文件同行同文）写「表列是 `第1节…第7节`…第7节 = 下午第三节课 = 兴趣课」。
- 冻结验收件 `server/acceptance/test_schedule_skill_period_align.acceptance.py:19-28` 钉的是两份技能文本的取数范围行；起草期核实它只读三份技能与代理规则文本，不读契约文件，本批改动不会使它变红。
- 解析器对列数不敏感：`server/gateway/schedule.py:202-208` 的 `_parse_school_row` 把第一列之后的全部单元格原样收进 `periods` 列表；`:399-405` 的周网格生成按节次序号落格，第 5 节起落下午格，第 7 节自然落在下午格。

**根因**：示例写于课表定为 7 节之前；7 节口径当年只更新了技能文本与验收件，没有回到契约示例。

**改法**：示例表三行（表头、分隔行、示例行）同步补第 7 节；§2.3「学校课程表」条在原句之后补一句节数说明。这是示例刷新，不是格式规则变化：B1 表体结构与解析规则零改动。§二 目前没有契约变更记录行，新记录条以列表项形态落在 §2.3 列表末尾（最后一条「备注列」之后）。

原文（`docs/contracts/interface-contract.md:321-323` 示例表三行，逐字；多行锚，装配须按 CRLF；块 T2-a）：

```text
| 星期 | 第1节 | 第2节 | 第3节 | 第4节 | 第5节 | 第6节 |
|------|-------|-------|-------|-------|-------|-------|
| 周一 | 语文 | 数学 | 英语 | 体育 | 美术 | 自习 |
```

替换后（§2.2 学校课程表示例表三行，逐字；块 T2-b）：

```text
| 星期 | 第1节 | 第2节 | 第3节 | 第4节 | 第5节 | 第6节 | 第7节 |
|------|-------|-------|-------|-------|-------|-------|-------|
| 周一 | 语文 | 数学 | 英语 | 体育 | 美术 | 自习 | 兴趣课 |
```

原文（`docs/contracts/interface-contract.md:330` §2.3「学校课程表」条全行，逐字；块 T2-c）：

```text
- **学校课程表**：可选区块，孩子问"今天第几节什么课"时用。
```

替换后（§2.3「学校课程表」条，逐字；原句逐字保留并在其后接节数说明；块 T2-d）：

```text
- **学校课程表**：可选区块，孩子问"今天第几节什么课"时用。列为「星期 + 第 1 节起逐节」，**节数不固定**——解析按表头实际列数逐格取值、对列数不敏感；现行课表为 7 节（第 7 节 = 下午第三节课 = 兴趣课）。
```

原文（`docs/contracts/interface-contract.md:333` §2.3 最后一条「备注列」全行，逐字；作记录条落点的锚；块 T2-f）：

```text
- **备注列**：携带内容（如"带画具"）复用备注列承载，"备注里哪部分算要带的"由 OpenClaw system prompt 约定（2026-09-02 定，表格主体零变更）。
```

追加（oldStr = 块 T2-f，newStr = 该锚 + CRLF + 本块；即记录条落在 §2.3 列表末尾、`### 2.4` 标题之前；块 T2-e）：

```text
- （契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `CONTRACT_CHANGE_REQUIRED`）：§2.2 学校课程表示例由 6 节补到 7 节（表头、分隔行与示例行同步），§2.3「学校课程表」条补一句节数说明（节数不固定、按表头实际列数逐格取值；现行课表为 7 节，第 7 节 = 下午第三节课 = 兴趣课）。B1 表体结构与解析规则零改动（解析器对列数不敏感，6 节与 7 节课表同为合法输入）。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）
```

目标文件：`docs/contracts/interface-contract.md`（改）

### T3 · §四「Opus 二进制帧」行校准为协议版本 1 的现行形态（含契约包三节）

**问题**：契约 §四写上行音频「BinaryProtocol v2/v3」。设备固件现行协议版本取 1，该版本下上行与下行都是不带二进制头的裸 Opus 帧，二进制头只在版本为 2 或 3 时才出现。契约这句话自 2026-09-03 写入起就与实现不符，是既有漂移，不是最近引入的。

**证据**（`firmware/main/protocols/websocket_protocol.cc`，起草期实读）：

- 版本缺省值：`firmware/main/protocols/websocket_protocol.h:27` 声明 `int version_ = 1;`；`websocket_protocol.cc:103-106` 在 NVS（设备的非易失配置存储）里存有非零 version 时才覆盖缺省值。这条读存储的覆写路径现读仍在，将由固件包 `261212-ws-protocol-version-pin` 移除；本条只陈述现读代码，T3 的新文字不依赖它。
- 版本的对外表达：`:124` 把同一值写进 `Protocol-Version` 请求头，`:264` 把同一值写进 hello 消息的 `version` 字段。
- 上行封装：`:36-60` 的 `SendAudio` 只在版本为 2 或 3 时加 BinaryProtocol2 / BinaryProtocol3 头，其余情况（含版本 1）直接发送裸负载。
- 下行解析：`:131-193` 只在版本为 2 或 3 时按带头的结构解析，其余情况把整帧当作裸 Opus 负载。
- 线上佐证：设备串口日志累计 50 行（分布在 28 个文件）均为 `Connecting to websocket server: … with version: 1`，例如 `delivery/taskpackages/260829-hardware-validation/boot7.log:133`；版本为 2 或 3 的日志行计数为 0。引擎侧收到的 hello 亦为 `"version":1`（`delivery/taskpackages/260829-voice-roundtrip/roundtrip-live-evidence.md:11`）。

**根因**：契约这一行起草时照抄了小智协议的能力清单（支持 v2/v3），没有区分「协议族能力」与「本仓现行取值」。

**改法**：把这一行改为如实描述——音频参数不变，只陈述帧格式与协议版本号的对应关系：现行协议版本为 1，该版本下上下行都是不带二进制头的裸 Opus 帧；BinaryProtocol v2 / v3 的二进制头对应协议版本 2 / 3，现行固件不使用。**措辞刻意机制中立**：不写协议版本值「由设备侧配置决定」还是「由固件常量决定」。理由是并行的固件包 `261212-ws-protocol-version-pin`（任务包计划 `delivery/taskpackages/261212-ws-protocol-version-pin/plan.md`）会把版本钉为固件常量、不再从设备存储读取，若本行写成依赖设备配置的表述，两个包都合并后这句契约就成了假话，而契约改动不能走实现追平通道再回来修；现在的写法对该固件包合并前后两种状态都成立。架构文档 §5.1.1 协议层那一行的同步归 T4。

原文（`docs/contracts/interface-contract.md:364` 全行，逐字；块 T3-a）：

```text
- **Opus 二进制帧**：上行 16kHz/60ms 单声道（BinaryProtocol v2/v3）；下行 24kHz 协商。
```

替换后（§四「Opus 二进制帧」行，逐字；机制中立措辞，不写版本值来源；块 T3-b）：

```text
- **Opus 二进制帧**：上行 16kHz/60ms 单声道；下行 24kHz 协商。帧格式与协议版本号（hello 的 `version` 字段与 `Protocol-Version` 请求头所载的值）的对应关系：**现行协议版本为 1**，该版本下上行与下行都是**不带二进制头的裸 Opus 帧**；BinaryProtocol v2 / v3 的二进制头分别对应协议版本 2 / 3，现行固件不使用。
```

原文（`docs/contracts/interface-contract.md:385` 行尾子串，逐字；作记录行落点的锚；块 T3-c）：

```text
反转 §1.5 第 3 条既有「白名单仍 9 个 view、零扩」句。随 `261128-arch-review-points-freeform-deduct` 同批原子落地，见 delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md。）
```

追加（oldStr = 块 T3-c，newStr = 该锚 + CRLF + CRLF + 本块；即记录段落在 §四最后一条既有记录之后；块 T3-d）：

```text
（契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§四「Opus 二进制帧」行校准为实况，只陈述帧格式与协议版本号的对应关系——现行协议版本为 1，该版本下上行与下行都是不带二进制头的裸 Opus 帧；BinaryProtocol v2 / v3 的二进制头分别对应协议版本 2 / 3，现行固件不使用。本行不涉及协议版本值的来源，固件侧如何确定协议版本不影响本行。音频参数（上行 16kHz/60ms 单声道、下行 24kHz 协商）零改动。依据 = `firmware/main/protocols/websocket_protocol.cc`；架构文档协议层行同批同步。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）
```

**契约包三节**（字段名沿 architect-reviewer 输出格式；覆盖 T1–T3 的全部契约改动）：

- **proposedContractDiff**：
  - displayBlock（§1.5 第 3 条开头子句）：「拿到回复文本用正则切出 display 块」改为「引擎部署副本流式状态机做物理剥离、网关是机械校验与下发的唯一权威、网关文本流路径另留一层正则剥离作纵深防御」；第 3 条其余内容不动。
  - scheduleMD（§2.2 示例与 §2.3 说明）：示例表补第 7 节；「学校课程表」条补「节数不固定、按表头实际列数逐格取值」一句。表体结构与解析规则不变。
  - 端云协议剖面（§四「Opus 二进制帧」行）：按上述改法校准，措辞机制中立——只陈述帧格式与协议版本号的对应关系，不写版本值的来源，对协议版本钉常量的固件包合并前后两种状态都成立。
  - 记录：§1.5 末、§2.3 末、§四末各加一条契约变更记录。
  - strokeFormat（D3 笔顺 JSON）、shim API：未触，不携 diff。
- **impact**：对设备、网关、引擎、模型的行为影响为零——没有任何一方按契约文件运行，契约是给人读的事实源。受影响的是把契约当事实源的读者与下游文档：实现代码里有五处注释引用「契约 §1.5 step 3」这个节号（`server/gateway/display_schema.py:221`、`:241`，`server/gateway/front/front_app.py:73`、`:2260`、`:2273`），本批不改节号，这些引用仍然有效；其中 `front_app.py:2273` 的文档字符串写「contract §1.5 step 3 is the gateway's job」，在新文字下仍然成立（网关确实在文本流路径上剥离并负责校验），只是不再是对网关职责的完整描述，属于可选的后续注释整理，记入 §6。冻结验收件方面：起草期复核 `server/acceptance/**` 与 `firmware/main/test/**`，没有任何测试断言钉住本批修改的三段文字（检索串与结果见 §3.2 末）；四个测试文件自带 6 节课表样例作为解析输入，它们测的是「6 节输入同样可解析」，与契约示例无关，不需随本批改动；运行时读取契约文件的测试有四件（`test_m4k1_story_cloud_link`、`test_session_end_intent`、`test_story_fetch` 与归档件 `test_schedule_reminder`），起草期检索确认它们断言的是各自批次的字段与消息文本，不涉及本批三处。
- **validationPlan**：落地侧 = 承重引文对账（起草期对原文、落地后对新文）、每条旧串恰命中一次的装配沙盘、三处新文字的正反断言、契约结构检查与锚引用检查复跑、需求文件哈希守恒、真实 diff 范围核对；合并侧 = 机械凭据闸三件联立。详细命令与预期见 §5。

目标文件：`docs/contracts/interface-contract.md`（改）

### T4 · 架构文档协议层行同步，并在 §12 变更记录表首记账

**问题**：架构文档 §5.1.1 协议层那一行结尾写「BinaryProtocol3 二进制帧」，与 T3 核实的实现事实同样不符；契约行校准后若架构行不动，两份文档会出现新的不一致。另外，架构内容变更的定稿标记是 §12 变更记录里的本批行，缺行等于本批没有定稿凭据。

**证据**：原文见下方两个块。起草期核实「BinaryProtocol3 二进制帧」在架构文档全文恰出现 1 次。

**根因**：与 T3 同源——照抄协议族能力，未写现行取值。

**改法**：协议层行只替换结尾「BinaryProtocol3 二进制帧」这半句；该行里「NVS namespace "websocket"（url/token/version）读用」的表述不动（固件目前确实仍从设备配置存储读版本，主线程 2026-12-12 明确指示本批不改；它在该固件包合并后才过时，去向见 §3.3）。新写入的半句与 T3 同为机制中立措辞，不含「从设备存储读取版本」或「设备侧配置为 2 / 3」一类依赖，固件包合并后仍然成立。§12 变更记录表首插入本批一行。

原文（`docs/architecture.md:187` 行尾子串，逐字；块 T4-a）：

```text
audio_params opus/16k/60ms）；BinaryProtocol3 二进制帧 |
```

替换后（§5.1.1 协议层行行尾子串，逐字；该行其余部分不动；机制中立措辞；块 T4-b）：

```text
audio_params opus/16k/60ms）；Opus 二进制帧按协议版本封装——现行 version=1，上行与下行均为不带二进制头的裸 Opus 帧；BinaryProtocol2 / 3 二进制头对应协议版本 2 / 3，现行固件不使用（契约 §四） |
```

原文（`docs/architecture.md:572` 行首子串，逐字；作表首新行的落点锚；块 T4-c）：

```text
| 261212-changelog-row-repair（变更记录表勘误） | 2026-12-12 | §12 本表：
```

追加（oldStr = 块 T4-c，newStr = 本块 + CRLF + 该锚；即新行插在现行首行之上、成为 §12 表首数据行；块 T4-d）：

```text
| 261212-arch-review-contract-wording-calibration | 2026-12-12 | §5.1.1 协议层行（二进制帧封装描述校准为按协议版本如实表述：现行 version=1 为不带二进制头的裸 Opus 帧，v2 / v3 二进制头对应协议版本 2 / 3、现行固件不使用；该行关于设备配置存储读用的表述不动）/ §12 本行 | delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md（契约 §1.5 第 3 条剥离职责措辞、§2.2 学校课程表示例 6→7 节、§四 Opus 二进制帧行三处措辞校准同批原子落，wire 形状、解析规则与职责语义零改动；debt 依据 = `ARQ-260907-contract-1-5-strip-wording`，随批闭；立项依据 = human 2026-12-12「启动 W4」与 delivery/workstreams/tech-debt-reduction/task_plan.md 项 14） |
```

**插入位置与核对方法**（本仓 2026-12-12 刚出过两次「表首插入新行时把原首行的行首单元格挤掉」的事故，故写明）：新行是一整行，以 `| 261212-arch-review-contract-wording-calibration |` 开头、以 ` |` 结尾并带行尾换行；原首行（`261212-changelog-row-repair` 一行）必须在新行之后**逐字不变**。落地后核对三件：§12 表中以 `| 26` 开头的数据行由 16 行变 17 行；紧邻新行之下那一行的行首仍是块 T4-c 的子串；该文件的 `git diff --numstat` 新增 2 行、删除 1 行。

目标文件：`docs/architecture.md`（改）

---

## 3. 影响面 sweep 分类（ARQ-096 义务，UNCLASSIFIED=0）

### 3.1 面级分类

| 面 | 文件 / 范围 | 类别 | 说明（消费方写清） |
|---|---|---|---|
| 契约面 | `docs/contracts/interface-contract.md`（§1.5 第 3 条开头、§1.5 末记录、§2.2 示例表、§2.3 一条与其后记录、§四 Opus 行与其后记录） | 本批落地（manifest，触契约分支） | 消费方 = 读契约的评审与实现会话、以契约为母版的夹具作者；合并过 `pre-merge-escalation-gate.mjs` 三件联立凭据 |
| 架构面 | `docs/architecture.md`（§5.1.1 协议层行尾半句、§12 表首新行） | 本批落地（manifest） | 消费方 = 规划与实现会话；该行关于设备配置存储读用的表述不动 |
| 需求面 | `docs/requirements.md` | 未触（零改，哈希保护） | 现行 v1.76 frozen；§5 以文件哈希双时点核对 |
| 决策面 | `docs/decisions/ADR.md` | 未触 | 本批不产生新决策，不新增条目 |
| 术语面 | `docs/glossary.md` | 未触 | 「fence 剥离」定义已与 T1 新文字一致 |
| 治理面 G1/G2/G3 | `AGENTS.md` / `CLAUDE.md` / `docs/DEV-GOVERNANCE.md` / `.claude/**` | 未触（零触） | 不新增门、不改判档判据、不改脚本 |
| 实现面·云端 | `server/gateway/**`、`server/deploy/**` | 未触 | 行为零影响；五处代码注释引用的节号不变 |
| 实现面·固件 | `firmware/**` | 未触 | 行为零影响 |
| 实现面·冻结验收与测试 | `server/acceptance/**`、`server/tests/**`、`firmware/main/test/**` | 未触（起草期复核无钉点） | 复核结果见 T3 的 impact 节与 §3.2 末 |
| 账本面 | `docs/debt/tech/ARQ-260907-contract-1-5-strip-wording.md`、`docs/debt/contract/` 是否登记跨时间条目、各域 `INDEX.md` | 主线程记账（非本批 manifest） | 条目结项与契约账本登记归主线程，architect 只引用不写 |
| 线上环境 | 设备与 ECS | 未触 | 零部署、零线上动作 |

UNCLASSIFIED = 0。

### 3.2 起草期取证（代码事实与检索留痕）

T1 的两处关键代码片段（证据引用，不参与本批落地）：

```text
server/deploy/engine-patch/connection.py:57
# transport; the front is the display_schema validation / kidpal/display relay authority).

server/gateway/front/front_app.py:2495-2496
            if isinstance(text_field, str):
                speech, blocks = strip_display_fences(text_field)
```

起草期检索（2026-12-12，均在 `C:/AI/KidPal-gov-w4` 实跑）：

- 本批修改的三段旧文字在测试与验收目录中的残留：对 `server/acceptance`、`server/tests`、`server/gateway`、`firmware/main/test`、`firmware/main/protocols` 检索「正则切出」「BinaryProtocol v2/v3」「BinaryProtocol3 二进制帧」「拿到回复文本」，命中 0；检索「第5节 | 第6节」命中 4 处，全部是测试自带的 6 节课表样例（解析输入，不是对契约文字的断言）。
- 运行时读取契约文件的测试共四件（三件在役、一件归档），均不断言本批三处文字。
- 债务条目原文的校准口径：「机械校验与下发唯一权威在网关；物理剥离执行位可为引擎侧（经批准的部署形态），front 保留纵深防御」，与 T1 处方一致。

### 3.3 范围外 / 后续去向

- **契约 §四「Opus 二进制帧」行：契约侧已在本批以机制中立措辞收口**。新文字只陈述帧格式与协议版本号的对应关系，不写版本值的来源，所以固件包 `261212-ws-protocol-version-pin` 合并后**契约侧无需再改**；该固件包对契约面的净影响为零。契约改动不能走实现追平通道，这一行不能留到以后再校准。
- **架构文档里另外三处把 version 列为设备凭证的表述**（`docs/architecture.md:301` 数据表「设备凭证（url/token/version）」、`:373` 介质禁令白名单、`:552` 决策 24）：固件目前仍从设备配置存储读协议版本，这些表述现在仍然成立；待「协议版本钉为常量」的固件包 `261212-ws-protocol-version-pin` 合并后才会过时。**本批不动**，去向 = 该固件包收口时在任务包文档同步方案里写明的逐条改法（规则见 `.claude/references/arch-change.md`「实现追平通道」节）。
- **同一行里「NVS namespace "websocket"（url/token/version）读用」**（`docs/architecture.md:187`）：同样属于上述固件包合并后才过时的内容，本批只改该行的结尾半句。**小结**：该固件包合并后过时的只有架构文档这四处（连同协议层行前半句），全部走文档追平通道；契约与架构文档本批新写入的协议帧文字均为机制中立措辞，不在过时集合内。
- **`server/gateway/front/front_app.py:2273` 的文档字符串**（称网关剥离「is the gateway's job」）：新契约文字下仍成立但不再完整，属可选的注释整理，不在本批（本批不改代码）。

---

## 4. human 取舍点（OQ）

本批没有必须由 human 裁定的取舍点：三处改法都是把文字对齐到已经批准或已经上线的事实，没有方案分叉。以下一点请 reviewer 特别留意，不构成 human 议题：

- **OQ-0（告知项）· 协议版本「现行为 1」的证据强度与措辞取向**：依据是固件缺省值为 1、仓内没有会写入非零版本的调用链（唯一的写入函数 `WsProvision::Provision` 在仓内没有调用方），以及历史设备日志 50 行全为 1。v1.1 起 T3 的新文字不再写版本值的来源（既不说「由设备侧配置决定」，也不说「恒为 1」），只陈述「现行协议版本为 1」与帧格式的对应关系——这一事实对协议版本钉常量的固件包合并前后都成立。(a) 认可现有证据与机制中立措辞、按现文落地（推荐）；(b) 要求补一份近期真机日志再落地。推荐 (a) 的理由：文字只陈述不依赖版本来源的对应关系，不依赖某一次抓取的日志。

---

## 5. 验证集（landing 前机械前置 + landing 后核验）

> 撰写三规则遵守声明：① 预期值来自起草期实跑（基线在现文件上实跑；落地后断言在仓外装配副本上实跑后回填，无法在副本上跑的两项如实申报）；② 计数从处方新文正推；③ 每条负向断言都配正向断言。时点标注：各项均注明 pre-commit 或 post-commit。

### 起草期基线（2026-12-12 实跑）

**基线 A · 契约结构检查**（命令 `node .claude/scripts/contract-lint.mjs`，逐字输出）：

```text
{
  "ok": true,
  "gate": "contract-lint",
  "warnings": [
    "contract-link-broken:相对链接目标不存在 ../../delivery/changes/arch/260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md"
  ]
}
```

**基线 B · 设计文档锚引用检查**（命令 `node .claude/scripts/spec-anchor-check.mjs`，逐字输出）：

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

**基线 C · 文件哈希与行数**（命令 `git hash-object`、`wc -l`；HEAD = `eab42e049c2a19a87abae4b14c6d7fc6a0860e00`）：

```text
docs/contracts/interface-contract.md  3bbbfb2df7e6cf746ec02073a91a987fbc4cf5d5  397 行
docs/architecture.md                  4fce3de1fc27d77a20b8008561ae675d31167068  587 行
docs/requirements.md                  d7dbdb1b96bdcb14b9d04befc74d37302e4201a3  1026 行
```

**基线 D · 行尾形态**（两个独立信号源一致）：`git ls-files --eol` 三件均 `i/lf w/crlf attr/`；回车字节计数与 `wc -l` 相等（587 / 397 / 1026），即工作树为纯 CRLF。装配含义：多行锚（块 T2-a、T2-b）须按 CRLF 书写，追加型换行同样用 CRLF。

**基线 E · 旧串唯一性**（`grep -cF`，逐串在目标文件中的命中数）：契约侧块 T1-a = 1、T1-c = 1、T2-a（首行）= 1、T2-c = 1、T2-f = 1、T3-a = 1、T3-c = 1；架构侧块 T4-a = 1、T4-c = 1。共 9 个原文块，对应 9 条编辑。

**基线 F · 计数**：契约全文「（契约变更记录」= 16 条，其中 §二 内 0 条；契约顶层编号节 = 5、行首代码围栏 = 30（成对）；架构文档 §12 表中以 `| 26` 开头的数据行 = 16；架构文档 `url/token/version` = 4 处。

### landing 前（pre-commit）

1. **PROPOSAL 结构门**：`node .claude/scripts/landing-fidelity-check.mjs --preflight <本文件>` → 预期 `ok:true`、`section2BodyFound:true`、`anchorCount:2`、`anchorUnion` 恰为 landing-manifest 两件、`findings:[]`、`advisories:[]`。起草期实跑结果见留痕 ①。
2. **承重引文对账**：`node .claude/scripts/landing-fidelity-check.mjs --cite-check <本文件> --phase draft` → 预期 `ok:true`、`checkedCount:9`、`missing:[]`、`unverified:[]`；9 个原文块（T1-a、T1-c、T2-a、T2-c、T2-f、T3-a、T3-c、T4-a、T4-c）全部命中各自的落地文件；9 个改后块（T1-b、T1-d、T2-b、T2-d、T2-e、T3-b、T3-d、T4-b、T4-d）在起草期进入不检清单，属正确形态——它们的字节对账归落地后复跑（第 14 项）。起草期实跑结果见留痕 ②。
3. **装配沙盘**（主线程落地时的机械演练）：编辑清单已固化为同目录的 `landing-edits.json`（9 条，是本节各围栏块的纯机械翻译件：旧串逐字取自原文块，新串逐字取自对应的改后块，多行串按 CRLF 书写）。`node .claude/scripts/assemble-edits.mjs delivery/review/261212-arch-review-contract-wording-calibration/landing-edits.json <仓外输出根>` → 预期 `ok:true`、9 条旧串各恰命中 1 次。若 FROZEN 前 §2 任何围栏块有改动，该清单作废、须重新生成并重跑本项。起草期实跑结果见留痕 ③。

### landing 后（post-commit）

以下第 4–10 项的预期值来自起草期在仓外装配副本上的实跑（v1.1 定稿后的重跑结果见留痕 ⑥，v1.0 的首跑留痕 ④ 保留作沿革）；第 11、12 两项无法在副本上如实运行，只给出预期，落地后必须真跑。计数说明：新文字里的关键短语在「条文正文」与「对应的契约变更记录行」各出现一次，所以多条正向计数为 2。

4. **契约 T1 新旧句正反配对**（post-commit，`grep -cF`，目标文件为契约）：
   - 负向：`拿到回复文本用正则切出` = 0。
   - 正向：`3. 切分与校验：回复文本流里` = 1；`机械校验与下发的唯一权威在网关` = 2；`正则剥离作纵深防御` = 2。
5. **契约 T2 新旧句正反配对**（post-commit）。旧表头是新表头的前缀子串，不能用作负向断言，故表头断言按行尾锚定（先去掉回车再匹配行尾）：
   - 负向：`tr -d '\r' < 契约 | grep -cE '\| 第5节 \| 第6节 \|$'` = 0。
   - 正向：把上式换成 `'\| 第6节 \| 第7节 \|$'` = 1；`| 美术 | 自习 | 兴趣课 |` = 1；`节数不固定` = 2；新分隔行 `|------|-------|-------|-------|-------|-------|-------|-------|` = 1。
6. **契约 T3 新旧句正反配对**（post-commit）：
   - 负向：`BinaryProtocol v2/v3` = 0；`由设备侧配置决定` = 0、`设备侧协议版本配置` = 0（后两条守「机制中立」——契约新文字不得出现依赖设备配置的表述）。
   - 正向：`现行协议版本为 1` = 2；`不带二进制头的裸 Opus 帧` = 2；`现行固件不使用` = 2；`上行 16kHz/60ms 单声道` = 2（音频参数守恒）。
7. **契约记录行与总量**（post-commit）：`261212-arch-review-contract-wording-calibration` = 3（三条记录行各 1）；`（契约变更记录` = 19（基线 16 + 3）；`wc -l` = 402（基线 397，净增 5：T1 记录段 2 行、T2 记录条 1 行、T3 记录段 2 行）。
8. **架构文档正反配对**（post-commit，目标文件为架构文档）：
   - 负向：`BinaryProtocol3 二进制帧` = 0；`设备侧协议版本配置` = 0（协议层行新写入的半句同为机制中立措辞）。
   - 正向：`不带二进制头的裸 Opus 帧` = 2（协议层行与 §12 新行各 1）；`现行固件不使用` = 2；`261212-arch-review-contract-wording-calibration` = 1；`NVS namespace "websocket"（url/token/version）读用` = 1（该行前半句守恒）；`url/token/version` = 4（协议层行前半句与三处范围外表述守恒，未被顺手改动）。
9. **§12 表首插入完整性**（post-commit，三件核对）：§12 表中以 `| 26` 开头的数据行 = 17（基线 16 + 1）；`sed -n '573p'` 的行首等于块 T4-c 的子串（原首行在新行之下逐字保留）；`wc -l` = 588（基线 587 + 1）。
10. **真实 diff 范围**（post-commit）：`git diff --numstat <落地前基线>..HEAD` 中非证据改动恰为两件——契约新增 11 行、删除 6 行（6 行被替换，另增 3 条记录与 2 个分隔空行），架构新增 2 行、删除 1 行；`server/**`、`firmware/**`、`docs/requirements.md`、`.claude/**` 零改动。
11. **契约结构检查复跑**（post-commit；未在副本上真跑，落地后必须真跑）：`node .claude/scripts/contract-lint.mjs` → 预期 `ok:true` 且 `warnings` 不多于基线 A 的那一条（本批新增文字不含 Markdown 相对链接，不应新增链接告警）。支持证据：对装配副本按该脚本的结构判据单独计数，顶层编号节 5、行首代码围栏 30 且成对、三个关键标记俱在，与基线 F 相同。
12. **锚引用检查复跑**（post-commit；未在副本上真跑，落地后必须真跑）：`node .claude/scripts/spec-anchor-check.mjs` → 预期逐字段等于基线 B（本批不新增小节标题，`archSectionCount` 仍为 48）。
13. **需求面零触**（双时点）：`git hash-object docs/requirements.md` 在 landing 前与 commit 后都等于基线 C 的 `d7dbdb1b96bdcb14b9d04befc74d37302e4201a3`。
14. **落地后引文对账复跑**（post-commit）：`node .claude/scripts/landing-fidelity-check.mjs --cite-check <本文件> --phase landing` → 预期 `ok:true`、`missing:[]`，9 个改后块全部在落地文件中命中；9 个原文块进入不检清单属正确形态（被替换的旧文落地后应已消失，落点锚仍在盘上，两者都不作落地判据）。
15. **全量复跑**（post-commit，不得窄化）：第 1、4–14 项全量重跑。
16. **合并机械凭据闸**（pre-merge，主线程）：`node .claude/scripts/pre-merge-escalation-gate.mjs` → 契约 diff 须三件联立：FROZEN PROPOSAL、PASS landing-verdict、landing-manifest 覆盖契约路径；缺一即拦。架构加契约面的 landing-summary 与 landing-verdict 由主线程与 landing-verifier 照既有义务出具。

### 起草期自检留痕（2026-12-12 实跑）

**① 结构门**（命令 `node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md`，关键字段）：`ok:true`、`section2BodyFound:true`、`anchorCount:2`、`anchorUnion` = `docs/architecture.md` 与 `docs/contracts/interface-contract.md`、`advisories:[]`、`findings:[]`。

**② 承重引文对账**（命令同第 2 项，`--phase draft`，关键字段）：`ok:true`、`checkedCount:9`、`missing:[]`、`unverified:[]`；9 块原文的命中文件 = 契约 7 块、架构 2 块。

**③ 装配沙盘**（命令 `node .claude/scripts/assemble-edits.mjs delivery/review/261212-arch-review-contract-wording-calibration/landing-edits.json <仓外临时目录>`，逐字输出里的文件行）：

```text
{"ok":true,"gate":"assemble-edits", … "files":[{"path":"docs/contracts/interface-contract.md", … "beforeSha256":"ce13e13a33794770af3d273901358ed2655c35ae6da929fd096acd8d40291367","afterSha256":"b1b94ed1369ee0d372de40581f6317dc0d0e700cc06a16e4e3388839c5bbfe86","afterLines":403},{"path":"docs/architecture.md", … "beforeSha256":"0d3a9158631ddccd8e33bd2cab0cb558fb96ec5719a19ea087b9b5b7304c31e4","afterSha256":"82f1ab2bce2f449024c8d02d69ed92031c196d0260cc84874960eaa77a5a837b","afterLines":589}]}
```

读法：9 条旧串各恰命中 1 次（0 次或多次时脚本中止且不写盘）。第二个独立信号：另以逐条计数方式直接对现行磁盘文件数每条旧串的出现次数，9 条均为 1。装配后两件副本的 `wc -l` = 402 / 588，回车字节计数与之相等（零混合行尾）；脚本回报的 `afterLines` 各比 `wc -l` 多 1，是它把文件末尾换行后的空元素也计入，口径差异、不是冲突。上列两件 `afterSha256` 是 v1.1 定稿后重跑的值（v1.0 首跑时的值已被本轮文字改动取代）。

**④ 装配副本上的第 4–10 项实跑结果**（这就是各项预期值的来源）：第 4 项 = 0 / 1 / 2 / 2；第 5 项 = 0 / 1 / 1 / 2 / 1；第 6 项 = 0 / 2 / 2；第 7 项 = 3 / 19 / 402；第 8 项 = 0 / 2 / 1 / 1 / 4；第 9 项 = 17 行、第 573 行行首为 `| 261212-changelog-row-repair（变更记录表勘误） | 2026-12-12`、588 行；第 10 项 = 契约 `11	6`、架构 `2	1`（以 `git diff --no-index --numstat` 对现行文件与副本比对得出）。记录条落位核对：T1 记录段落在 §1.5 第 7 条之后、`### 1.6` 之前；T2 记录条落在 §2.3 列表末尾「备注列」之后、`### 2.4` 之前；T3 记录段落在 §四最后一条既有记录之后。

**⑤ 起草期的一次自查更正（如实留痕）**：首版稿把 T2 的记录条接在「学校课程表」条之后，装配演练发现该条位于 §2.3 列表中段，记录条会插在列表中间；同时首版的两条新文字逐字引用了被替换的旧措辞，使对应的负向断言不成立。三处均已改写（记录条改以列表末条为锚；新文字不再逐字引用旧措辞），上列数值全部来自改写后的重新装配。

**⑥ v1.1 修订轮复跑（2026-12-12，分类字面订正与 T3 / T4 机制中立措辞之后）**：复跑范围 = 第 3 项装配沙盘（清单重新生成后重跑）与第 4–10 项全部断言；本轮没有增删任何小节标题，第 1、2 项形态门也在定稿稿上重跑通过。`landing-edits.json` 已按 v1.1 的 §2 围栏块重新生成，仍为 9 条，9 条旧串各恰命中 1 次，装配 `ok:true`，两件副本的 `afterSha256` 见留痕 ③。断言结果：第 4 项 = 0 / 1 / 2 / 2（与 v1.0 相同）；第 5 项 = 0 / 1 / 1 / 2 / 1（相同）；第 6 项 = 负向 0 / 0 / 0、正向 2 / 2 / 2 / 2；第 7 项 = 3 / 19 / 402（相同）；第 8 项 = 负向 0 / 0、正向 2 / 2 / 1 / 1 / 4；第 9 项 = 17 行、第 573 行行首为 `| 261212-changelog-row-repair（变更记录表勘误） | 2026-12-12`、588 行（相同）；第 10 项 = 契约 `11	6`、架构 `2	1`（相同——本轮只改了既有新行的文字长度，行数不变）。三条记录行的分类字面逐条核对为：T1 记录段 = `SPEC_CONTRACT_DRIFT`、T2 记录条 = `CONTRACT_CHANGE_REQUIRED`、T3 记录段 = `ACCOMPANIES_SPEC_CHANGE`，旧的主次合写法在新文字里出现 0 次。未复跑项与第 11、12 项的申报相同（落地后必须真跑）。

---

## 6. 留根清单

- **债务条目结项**：`ARQ-260907-contract-1-5-strip-wording` 随本批闭合；状态字段改写与索引更新归主线程，不在本批 manifest。
- **契约跨时间账本**：是否在 `docs/debt/contract/` 登记条目，由主线程按 `.claude/references/contract-change-evidence.md` 依 reviewer 的正式四分类决定；起草 agent 不写账本。
- **架构文档中协议版本相关的另外四处表述**（§5.1.1 协议层行的前半句〔`:187`〕、§5.4 数据表的设备凭证行〔`:301`〕、§6.2 介质禁令白名单〔`:373`〕、§10 决策 24〔`:552`〕）：去向见 §3.3，由协议版本钉常量的固件包在文档同步方案里接手。
- **代码注释的后续整理（可选，不立项）**：`server/gateway/front/front_app.py:2273` 等处引用契约 §1.5 的注释，在下次因别的原因触碰这些文件时可顺手对齐新文字。

---

## 7. 评审记录

（判官 append-only 区；主线程不预判结论，作者不自评、不预填 verdict。）

---

### R1 · 2026-12-12 · architect-reviewer 全面审

**审查基线**：工作树 `C:/AI/KidPal-gov-w4`，HEAD `0b90a559`（起草提交，父 `eab42e04`）。三个文件哈希与 §5 基线 C 一致：契约 `3bbbfb2d…`、架构 `4fce3de1…`、需求 `d7dbdb1b…`；行数 397 / 587 / 1026 一致；`landing-edits.json` 已对照 §2 逐条核。

**逐字核对原文块（对磁盘实读）**：9 个原文块全部与磁盘逐字一致（含全角标点、反引号、ASCII 直引号），每条 `grep -cF` 唯一命中恰 1 次——T1-a（契约 `:272`）、T1-c（`:276`）、T2-a（`:321-323`，首行唯一）、T2-c（`:330`）、T2-f（`:333`）、T3-a（`:364`）、T3-c（`:385`）、T4-a（架构 `:187`）、T4-c（`:572`）。T2-c／T2-f 的 `"…"` 为 ASCII 直引号（`grep -cF` 逐字命中即证），与 `landing-edits.json` 的 `\"` 一致，装配不会因引号形态失配；多行锚（T2-a／T2-b）以 CRLF 书写与基线 D 一致。

**抽查新文字里的代码事实（全部成立）**：T1——`connection.py:53-58` 引入 `DisplayFenceStateMachine` 与旁路类型 `kidpal_display_blocks`、`:57` 注释自陈 front 为校验/relay 权威、`:1640-1645`／`:1763` 闭块经单一剥离点 `strip_machine.feed` 后经旁路发出；`front_app.py:2479-2493` 截获旁路帧不透传、`:2299-2363` 走 `display_schema` 校验降级、`:2494-2512` 文本帧路径 `strip_display_fences` 纵深防御，全仓该函数生产调用点仅 `:2496` 一处（其余为定义、文档串与归档验收），自推路径确不经它。新文字引用的「arch §2.3 与 §5.1.2」核实为 `:98`（§2.3 分工行）、§5.1.2 的 front 行 `:199` 与引擎补丁行 `:210` 同载该分工，节号无误。T2——`schedule.py:202-208` 列数不敏感、`_SCHOOL_AM_PERIODS=4`（`:356`）使 `:403` 第 5 节起落下午格，故「第 7 节 = 下午第三节课」成立，`SKILL.md:19` 逐字含该映射，SPA 验收件只读技能文本不读契约。T3——`websocket_protocol.h:27` `version_ = 1`；`.cc:103-106` 仅 NVS 非零才覆盖、`:124` 与 `:264` 同值写头与 hello、`:36-60` 上行仅 v2/v3 加头、`:131-193` 下行仅 v2/v3 带头解析；日志 `with version: 1` 命中 28 文件、`with version: [23]` 计数 0，与 §T3 证据一致。T4——架构全文「BinaryProtocol3 二进制帧」恰 1 处（`:187` 行尾），改法只动尾半句、保留「NVS namespace …读用」前半句，符合主线程范围约束。

**四查**

1. **意图保真 — PASS**。human「启动 W4」立项；task_plan 项 14 后半句与债务条目 `ARQ-260907-contract-1-5-strip-wording` 的校准口径（「机械校验与下发唯一权威在网关；物理剥离执行位可为引擎侧…front 保留纵深防御」）与 T1 改法逐条对应，无夹带。范围约束遵守：架构协议层行只动二进制帧半句、NVS 读用半句不动；另外三处版本凭证表述（`:301`／`:373`／`:552`）本批未触，仅在 §3.3 记去向。
2. **纪律合规 — PASS**。改动均在既有小节内，不新增/重排小节标题、锚稳定（`archSectionCount` 预期仍 48）。三份分工句：契约以指针指向 arch §2.3 与 §5.1.2 而非抄机制细节，wire 形状归契约、阈值与需求归 requirements（零新增阈值）、决策本体无新增（不触 ADR）。
3. **撞车复核 — PASS**。T1 与 arch §2.3（`:98`）由矛盾转为一致；§1.5 第 3 条其余条款逐字不动、无内部冲突；§四新增记录与既有记录并存相容；§12 表首插入已按 261212-changelog-row-repair 事故写明落点与三件核对；ADR.md 仅 `:33` 提及 `kidpal_display_strip` 先例与另一条 `ARQ-260907-engine-deploy-patch-drift`（与本批 `…-contract-1-5-strip-wording` 为不同条目），语义相容无冲突。
4. **牵连面完整 — PASS**。五处「契约 §1.5 step 3」注释按节号引用仍有效（`front_app.py:73`／`:2260`／`:2273`、`display_schema.py:221`／`:241`；`:2273` 的「is the gateway's job」不再完整，已在 §6 记为可选后续，非本批缺陷）；`glossary.md:30` 已与 T1 新文字一致、无需联动；requirements.md 静默且零改（哈希保护）；架构头部定名行指向需求版本、需求未变故不动。

**四分类正式裁定（权威 = `.claude/rules/contracts.md`）**——逐条独立判定，与起草初判部分不同：

- **T1 = `SPEC_CONTRACT_DRIFT`**。已批准设计文档 arch §2.3（`:98`）「引擎为主剥离、front 为校验/relay 权威」与契约 §1.5「网关用正则切出」正面冲突；裁定改契约、保留架构（架构反映已批准方案 A 部署形态）。与初判一致。
- **T3 = `ACCOMPANIES_SPEC_CHANGE`**。改前架构 §5.1.1 与契约 §四同陈旧；本批 T4 把架构协议层行改为如实表述属架构/spec 面变更，T3 使契约 §四随之同批原子对齐。这是初判「次」所指项，应作为 T3 本项的分类字面。
- **T2 = `CONTRACT_CHANGE_REQUIRED`（与初判不同）**。需求与架构两份设计文档均未钉节数（requirements／architecture 检索节数表述零命中），故无「已批准 spec 与契约冲突」、不成立 `SPEC_CONTRACT_DRIFT`；本批架构侧无与课表节数相关的变更、T2 不随任何 spec/架构变更，亦不成立 `ACCOMPANIES_SPEC_CHANGE`。而契约 §2.2 示例仅到 6 节、§2.3 未述「节数不固定」，现有契约文档未能表达已批准并冻结的 7 节 / 列数不敏感结构（冻结验收 SPA-A1..A3 + 板侧技能文本为已批准行为、解析器列数不敏感）；这是无设计文档配套的独立契约变更，归 `CONTRACT_CHANGE_REQUIRED`。

**批次正式分类**：`SPEC_CONTRACT_DRIFT`（主，T1）+ `ACCOMPANIES_SPEC_CHANGE`（次，T3）+ `CONTRACT_CHANGE_REQUIRED`（T2）。初判两条合称漏掉了 T2 的 `CONTRACT_CHANGE_REQUIRED`。

**落地前须订正的分类字面**（依 PROPOSAL 状态行自声明机制「正式裁定与初判不同则主线程落地前改正记录行分类字面」执行，非方案内容问题）：三条记录块与 `landing-edits.json` 对应 newStr 现均为「主 `SPEC_CONTRACT_DRIFT` + 次 `ACCOMPANIES_SPEC_CHANGE`」，须按本裁定订正——推荐逐行按本项写：T1-d 行 = `SPEC_CONTRACT_DRIFT`、T3-d 行 = `ACCOMPANIES_SPEC_CHANGE`、T2-e 行 = `CONTRACT_CHANGE_REQUIRED`；若坚持保留批次复合语，至少须补入 `CONTRACT_CHANGE_REQUIRED`（不得只列前两条）。字面订正后按 §5 第 3 项重生成 `landing-edits.json` 并重跑自检。

**判档：主路径 Track B（只升不降）**。判据③（不触 `docs/contracts/**`）确定不满足——本批直接改契约；判据④亦不满足（触架构 §5.1.1）。轻路径需四条全满足、本批不成立，故主路径；与起草自评一致。riskTier low 与「零代码、零部署、文字对齐已批准事实」相符，除上列字面订正外不追加条件加强（评审争议不在方向）。

**Track A 段：不触发**。方向清晰、收益与影响可从方案判定（无 cover 不全）、无根本方案分叉、无人声明红队，不命中 Track A 三判据之一。

**钉点**：本轮为设计评审（PROPOSAL 模式、架构文件评审期不被触碰），不落实现钉点；实现落地点由主线程 packet-bound 落地后另按实现评审写 `reviewedCommit`／`reviewedTree`。

verdict: GREEN

---

### R2 · 2026-12-12 · architect-reviewer 复核（v1.1 delta）

**复核范围**：按「后续设计轮次只核未闭合 findings 及修订引入的新矛盾」，只核 v1.1 的两类 delta（分类字面订正、T3/T4 机制中立改写）与 R1 列出的唯一未闭合项；R1 已 PASS 的四查与原文块除 v1.1 触及处外结论沿用。工作树 `C:/AI/KidPal-gov-w4`，PROPOSAL 已升 DRAFT v1.1。

**① R1 订正项落实（分类字面）— 已全部落实，与裁定一致**。三处均对磁盘实核：PROPOSAL §2 的 T1-d（`四分类 = \`SPEC_CONTRACT_DRIFT\``）、T2-e（`= \`CONTRACT_CHANGE_REQUIRED\``）、T3-d（`= \`ACCOMPANIES_SPEC_CHANGE\``），与 `landing-edits.json` 三条对应 newStr 逐字一致；头部「触契约四分类初判」行保留初判原文并追加 v1.1 追记，append 不改旧文。装配副本独立复核：三条记录行按项分列成立——T1 的 `SPEC_CONTRACT_DRIFT` 全契约 1 处（新增）、T2 的 `CONTRACT_CHANGE_REQUIRED` 1 处（新增）、T3 的 `ACCOMPANIES_SPEC_CHANGE` 在基线 3 处之上新增 1 处、旧的主次合写 `主 \`SPEC_CONTRACT_DRIFT\` + 次 \`ACCOMPANIES_SPEC_CHANGE\`` 在装配后契约 0 处。R1 唯一未闭合项关闭。

**② T3 / T4 机制中立 — 成立，两态都对，无证据支撑不了的结论**。对照 `firmware/main/protocols/websocket_protocol.cc` 版本分支：`:36-60` `SendAudio` 仅 `version_==2`／`==3` 加 BinaryProtocol2／3 头、否则裸负载；`:131-193` 下行同构；`:124`／`:264` 把同一个 `version_` 写进 `Protocol-Version` 头与 hello `version`。新文字只陈述「协议版本号（hello 的 version 字段与 Protocol-Version 请求头所载的值）」与「帧格式」的对应关系，不写版本值来源。两种状态均成立：(a) 现在——版本缺省 1、读存储覆写路径 `:103-106` 仍在但仓内无写入调用方、日志 28 文件全为 1，故「现行协议版本为 1」「现行固件不使用 v2/v3」成立；(b) 将来——并行固件包 `261212-ws-protocol-version-pin` 钉常量 1，`version_` 恒为 1，同一组结论仍成立。因新文字不援引「由设备侧配置决定」「仅在设备侧协议版本配置为 2/3 时使用」，钉常量后不会变假。「hello 的 version 字段与 Protocol-Version 请求头」是版本号的对外表达位置（`:124`／`:264` 同值）而非来源，钉常量只改来源不改发射，故该引用两态都真。「现行固件不使用」由无写入调用方 + 50 行日志 `version:1` + 引擎 hello `version:1` 支撑，OQ-0 已如实标注证据强度，未越证据写结论。

**③ 与既有条文的新冲突 — 无**。T3 新行只增补「帧格式↔协议版本号」对应与 `Protocol-Version` 头引用，不改 §四 hello 行（其 `{format,sample_rate,channels,frame_duration}` 为 audio_params 子集，hello 顶层另有 version，二者不矛盾）；T4 协议层行尾半句与契约 §四同型，前半句「NVS …（url/token/version）读用」按主线程范围约束保留、其在该固件包合并后的过时已在 §3.3 与 §6 记为转文档追平通道的四项之一，不构成本批新增矛盾。架构与契约两处协议帧表述互相一致（v1=裸帧 / v2、v3=带头）。

**④ §5 预期值按新文重算且与实跑一致；9 条旧串仍与磁盘逐字一致**。独立重跑 `assemble-edits.mjs`（v1.1 清单，9 条）到仓外临时目录：`ok:true`，两件 `afterSha256` 恰为留痕 ③ 的 `b1b94ed1…`（契约）／`82f1ab2b…`（架构），`beforeSha256` 与基线一致，装配后 `wc -l` = 402／588。在装配副本上复核：第 6 项负向 `BinaryProtocol v2/v3`／`由设备侧配置决定`／`设备侧协议版本配置` 各 0、正向 `现行协议版本为 1`／`不带二进制头的裸 Opus 帧`／`现行固件不使用`／`上行 16kHz/60ms 单声道` 各 2；第 8 项负向 `BinaryProtocol3 二进制帧`／`设备侧协议版本配置` 各 0、正向 `不带二进制头的裸 Opus 帧` 2／`现行固件不使用` 2／changeId 1／`NVS … 读用` 1／`url/token/version` 4；第 7 项契约 changeId 3、`（契约变更记录` 19——全部与 §5 预期逐项相等。9 条旧串经装配恰各命中 1 次、与磁盘逐字一致（T3、T4 的 oldStr 与 R1 核过的一致，未改）。

**判档与 Track A**：判档不变——主路径 Track B（判据③④不满足，只升不降）；Track A 不触发（v1.1 仅订正字面与措辞中立化，方向与收敛度未变）。

**一处非阻断观察（非必改）**：§四 hello 行未枚举 hello 顶层 `version` 字段（既有不完整、非本批引入）；新 T3 行引用「hello 的 version 字段」不与之矛盾，可在后续触碰该行时顺手补全。

**钉点**：本轮仍为设计评审（PROPOSAL 模式、架构文件评审期不被触碰），不落实现钉点；实现落地点由主线程 packet-bound 落地后另按实现评审写 `reviewedCommit`／`reviewedTree`。

verdict: GREEN
