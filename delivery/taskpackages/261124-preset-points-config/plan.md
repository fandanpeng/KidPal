---
changeId: 261124-preset-points-config
title: 预置奖励分值可配置——points.py 出厂种子 + state 稀疏覆盖合并单源、target-set-points 改值子命令、游乐场种子 40→100 的 12 件冻结验收换代、四份部署声明面同批刷新与线上收口三步
rigor: full
riskTier: high
sourceType: proposal
origin:
  ref: delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md
  upstreamFrozen: sha1:c8762107dd140f2a
taskpackageRef: delivery/taskpackages/261124-preset-points-config/taskpackage.json
reviewed-by: architect（/triage-change ②单包 Full 分流 2026-11-28；裁决载体 = 本 frontmatter，不单独成件——change-triage.md §3「②单包」列）
date: 2026-11-28
gateProfile: ["docs-sync", "test-quality", "evidence-integrity", "ai-cost-audit"]
dependsOn: []
---

# 0. 包 id 与上游指针

**包 id = `261124-preset-points-config`（与 spine changeId 同名）**。理由四条：① 本仓 ②单包 + spine 源的两个直接先例都让 taskpackage changeId 与 spine changeId 同名——`delivery/intake/261016-p3-story-body-sd-cache.md` ↔ `delivery/taskpackages/261016-p3-story-body-sd-cache/`、`delivery/intake/261019-p3-record-dialogue-guide.md` ↔ `delivery/taskpackages/261019-p3-record-dialogue-guide/`；② 下游 `delivery/taskpackages/261128-pfd-cloud-deduct/taskpackage.json` 的 `dependsOn` 已预填 `["261124-preset-points-config"]`，同名即零改动解析成功，改名则要回改一个**已过门 1、已 commit（`44d3041f`）**的兄弟包的 `dependsOn` 与 `launchPreconditions[0].evidence` 并重跑 `render-roadmap.mjs`；③ `changes-index.mjs` 的 intake lane 与 dev lane 各自按 changeId 扫描（脚本 `:167-189` dev 段、`:422-440` intake 段），同名让 `delivery/intake/INDEX.md` 与 `delivery/taskpackages/INDEX.md` 两行天然对齐，跨面批读作一个单元；④ changeId 日期前缀只有字面合法性被机检（`taskpackage-required-check.mjs:102` `validDatePrefix` 只校验月 01–12 / 日 01–31，`task-intake-and-slicing.md:34` 明写「脚本只校验字面合法」），`261124` 合法且等于 spine 立项日，不是伪造的建包日。**如主线程在触点① 改判用 `261128-preset-points-config-impl`，则必须同批回改 261128-pfd-cloud-deduct 的 `dependsOn` 与 `launchPreconditions[0]`，并通知门 1 判官该包已变动。**

**载荷权威** = `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md`（FROZEN v1.2）§3.3 实现面清单 + §3.2 的 17 文件 census + §5 第 14–18 项下游实现 validationPlan。该批 R1 GREEN / R2 PASS / landing-verdict PASS，canonical 已 landed `ec195ec5`（tree `31845120`）。

**spine** = `delivery/intake/261124-preset-points-config.md`（`status: in-flight`，anchors 3/4，`anchors.imp` 待主线程回填为本包 id）。

**行为权威与版本关系（务必读清，防 builder 混淆）**：

- 本包功能范围按 **requirements v1.72 立的 S-F6.5 AC1 / AC5 与 S-F6.4 AC6**——预置四项出厂种子 巧克力 20 / 看电影 30 / 游乐场 100（出厂默认激活）/ 礼物 50，且预置分值可经 QQ 家长通道配置（只改分值、5–200 正整数、名称与场景美术与数量固定、预置不可删、改值零分录不改余额）。
- **requirements 现文已是 v1.73**（`docs/requirements.md:8`，commit `780f8973`，261128 批）。v1.73 对本包的**唯一**影响 = 删掉「兑换门槛」这半句联动语义：现文 `:774` S-F6.5 AC5 的联动句是「When 它是当前激活目标，Then 设备端**进度线刻度**随新分值更新（沿用 AC3 刻度伸缩语义）」（v1.72 原文为「进度线刻度**与兑换门槛**随新分值更新」）；现文 `:777` 补充规则同样只写「改值后激活目标的进度线刻度随新分值更新」，并把「三条既有规则」收敛为两条（预置不可删 AC4 + 唯一激活 AC3）。**改值功能本身一字未动、S-F6.5 整条 story 未退役**（v1.73 §9 行⑤ 逐字：「S-F6.5 半句删除（特别裁定）——AC5 与补充规则删「与兑换门槛」联动、三条既有规则收敛为两条（预置不可删 + 唯一激活）；S-F6.5 整条 story 不退役、不进已砍清单」）。
- 因此本包一切断言与 prompt 文本**按 v1.73 现文引**（引「进度线刻度」，不引「兑换门槛」），但**实现的功能范围仍是 v1.72 立的 AC5/AC6**。
- **不得把 v1.73 的扣分语义当本包范围**：v1.73 的 S-F6.3 AC3 三条护栏、AC4 扣分确认环、`deduct_points` 全部归 `261128-pfd-cloud-deduct`（W1）。本包**不新建 `deduct_points`、不退役 `redeem_points`、不改 `front_app.py`、不改 `display_schema.py`**。详见 §5.1 的行级交错边界。

# 1. 判档 rationale（复核主线程 triage 已裁档位：确认维持，无改判）

我实读上游与现状代码后**确认维持 ②单包 Full / riskTier high / rigor full / sourceType proposal**，五条 rationale 逐条复核如下（原裁见 `delivery/intake/261128-points-freeform-deduct.design.md` §10）：

1. **判 ② 不判 ③**：单切片（积分目标配置面）。文件面 = `server/gateway/points.py` + 5 件 server 冻结验收 + 4 件 server units + 3 件固件 host 验收 + 4 份部署声明面（3 份 prompt/skill + `manifest.yaml`）。拆两包会让 `points.py` 同文件被两包认领（状态模型与 40→100 换代都在该文件），违 `task-intake-and-slicing.md:211`「包间文件所有权不相交」；且机制与换代必须同批相等（ADR-001 渲染面 == 声明面 == 被测面），拆开制造漂移窗口。
2. **判 Full 不判 Lite**：Lite 五判据（`task-intake-and-slicing.md:221-227`）中「expected to close in one verifier/fixer loop」不成立——本包要在一个 Pod 内完成状态模型新增、12 件冻结验收的**耦合算术换代**（§4.2 实读出 17 个算术簇，不是简单的 40→100 字面替换）、四份声明面刷新、live 部署与线上收口三步、真机看刻度、真实 QQ 改值取证。「no migration or data deletion」成立但不抵其余。
3. **riskTier high 不 critical**：critical 判据（`:171`）= `docs/contracts/**` / migrations / data deletion / irreversible data movement，**四条全部不命中**——契约 diff 已随 `ec195ec5` 落地、本包不写 `docs/contracts/**`；覆盖键是 additive 可选键、**不跑一次性迁移**（PROPOSAL §2 spike 申报 + architect-reviewer R1 逐字认定，PROPOSAL `:677`）；零删数。high 判据（`:172`）命中三条：cross-system behavior（points.py ↔ front 摘要注入 ↔ QQ skill ↔ 板侧问答 skill ↔ 固件渲染）、AI cost/audit correctness（模型判据边界 + 家长可配对账）、state machine with user impact（state 新增可选键 + 改值 bump revision 驱动恢复推送）。
4. **spike-first 未命中**：architect-reviewer R1 已逐字认定（PROPOSAL `:677`「spike 结论 = 认可「本批不引入新机制」」）——`preset_points` 沿用同模块 `targets` / `active_target` / `receipts` 三族可选键的「缺席 = 出厂态、旧文件可读」先例，不接新外部服务、不新增存储/消息组件、不新建端到端通路、不灌存量数据、不跑迁移。**非新机制批。**
5. **lite 快路径不适用**：需 live 部署 + 真机看进度线刻度到 100 + 真实 QQ 改值取证。

# 2. changeManifest 种子（17 文件 census 实读核对；正式 manifest 由 planner Step 1g 定稿）

> **性质声明**：本节是 triage 期给的 **manifest 种子**。正式 `changeManifest` 由 planner Step 1g 派 architect 做前置技术评估时定稿；实现期范围不够的**唯一扩单通道** = builder/fixer 经 planner 带根因假设回评 architect，由 architect 扩 manifest 并留痕（清单 append + 评估依据一句）。**不得在 Pod 内自扩。**

**上游 17 文件 census 中，本包 manifest = 16 文件 + 1 份新增声明面**。契约 `docs/contracts/interface-contract.md` **退出** manifest：其 4 行取值命中已随 `ec195ec5` 落地为 100，本包不得再写 `docs/contracts/**`。`server/deploy/manifest.yaml` **进入** manifest：它是 PROPOSAL §3.2 census 未列入的第四份声明面（261128 批查出）。

| # | 文件 | 类 | 实读核对结论（行号以 2026-11-28 现盘为准） |
|---|---|---|---|
| 1 | `server/gateway/points.py` | E·代码本体 | **零漂移**：`PRESET_TARGETS` = `:72-77`（游乐场 40 在 `:75`）、`DEFAULT_TARGET` = `:81-86`（40 在 `:84`）、`CUSTOM_TARGET_MIN/MAX_POINTS` = `:89-90`、`CUSTOM_TARGET_ASSET` = `:91`、出厂态注记 `:79`、`get_active_target` docstring `:859`、陈旧架构引据 `:70`。PROPOSAL §3.2 E 类给的 75/79/84/859 逐字准确。 |
| 2 | `server/acceptance/test_points_e2e_spike.acceptance.py` | A+B | 7 行字面（37/38/276/699/715/722/1255）逐字准确；**另有耦合算术簇 C1/C2（§4.2）** |
| 3 | `server/acceptance/test_points_ledger_core.acceptance.py` | A+B | 34 行字面准确；**另有耦合簇 C3/C4/C5 + census 漏网 10 行** |
| 4 | `server/acceptance/test_points_device_ui.acceptance.py` | B | 6 行（424/427/430/556/584/585）准确；**另有耦合簇 C6/C7 + 漏网 1 行（:86）** |
| 5 | `server/acceptance/test_qq_points_channel.acceptance.py` | B | 5 行（468/501/505/508/518）准确；**另有耦合簇 C8 + 漏网 1 行（:504）** |
| 6 | `server/acceptance/test_reward_goal_config.acceptance.py` | A+B | 4 行（70/474/477/506）准确 |
| 7 | `server/tests/test_points_spike_units.py` | A+B | 3 行（235/288/459）准确，其中 235/459 = 假命中不处置；**另有耦合簇 C12** |
| 8 | `server/tests/test_points_ledger_units.py` | B | 6 行（185/189/262/265/271/325）准确，其中 185/189 = 假命中不处置 |
| 9 | `server/tests/test_points_cli_units.py` | B | 6 行（138/144/183/194/326/475）准确；**另有耦合簇 C9/C10/C11** |
| 10 | `server/tests/test_points_goal_units.py` | B | 1 行（271）准确；**另有耦合簇 C13** |
| 11 | `firmware/main/test/points_spike.acceptance.c` | C | 9 行（607/608/612/613/623/633/776/782/857）准确；**耦合簇 C14** |
| 12 | `firmware/main/test/points_device_ui.acceptance.c` | C | 6 行（925/973/986/1153/1154/1316）准确；**但本文件另有 10 行 PROPOSAL census 漏计的自洽几何夹具（C16），是本包最大的误改陷阱** |
| 13 | `firmware/main/test/reward_goal_config.acceptance.c` | C | 6 行（32/77/446/450/459/469）准确；**漏 1 行断言消息 `:460`（C17）** |
| 14 | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` | D | 3 行（36/105/160）准确 |
| 15 | `server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md` | D | 3 行（22/26/30）准确 |
| 16 | `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` | D | 1 行（66）准确 |
| 17 | `server/deploy/manifest.yaml` | D′·第四处声明面 | `:240` 的 note 字段子命令枚举，现文写「六子命令 add/redeem/delete/show/recent/targets」，而 `points.py:1456-1466` 的 `_CLI_COMMANDS` 实为**九个**（另有 target-add/target-switch/target-delete）——这是**先于本批存在的存量漂移**，本包加 `target-set-points` 后成十个，顺手勘误为准确枚举。`verify-deploy.sh` 只做行尾归一 md5（`:68-71`、`:98-100`），抓不到这类语义漂移，故必须人工核。 |

**明确不在 manifest 内（负向 scope，发现必须改 → 停，走 §7 逃生门）**：`docs/requirements.md`、`docs/architecture.md`、`docs/contracts/**`、`docs/decisions/ADR.md`、`docs/glossary.md`、`docs/ui/**`、`server/gateway/front/front_app.py`、`server/gateway/display_schema.py`、`firmware/main/display/**`、`firmware/main/mcp_server.cc`、`firmware/main/protocols/**`、`.claude/**`。

**负向 scope 的实读依据**（三处零改动已由我实读确认）：

- `server/gateway/front/front_app.py:917-945` `_build_points_ctx_summary` 逐字含「刻意不 hard-code 任何权威值：全部取 points.py 当前状态」，其 `target['points']` 取自 `gw_points.get_active_target(POINTS_STATE_PATH)`（`:929`）→ 合并结果自动跟随，**front 零改动**。
- `firmware/main/display/points_page.c:1203-1214` `kidpal_points_scale_x(int target_points, int points, int track_w, int *x_out)` 以入参 `target_points` 为分母整数换算；`:941` `kidpal_points_progress` 把帧内值传出去（`:948` `out->target_points = frame->target_points`、`:959` overshoot 判据）；`firmware/main/display/kidpal_render_node.cc:1108/1122/1151` 的四等分刻度 `t = pg->target_points * i / 4` 与实线/小伴落位全部以帧内值为分母。**固件生产面零处硬编预置分值**——`points_page.c` 与 `points_page.h` 内唯一的字面 40 是 `points_page.h:31` 的 `KPTS_ENTRY_AT_CAP 40`（分录条数上限，与分值无关）。故**固件生产面零改动、UI 设计稿零改动**。
- `server/gateway/display_schema.py` 的 points 形状 floor 只校验 `target` 四键在场与整数性、不校验取值，**零改动**。

# 3. 方案要点（`points.py`：种子 + 稀疏覆盖 + 合并单源 + 改值子命令）

**3.1 双字面收口为派生（消除本批要修的缺陷类本体）**。现状 `PRESET_TARGETS:72-77` 与 `DEFAULT_TARGET:81-86` 各写一份「游乐场 40」，两份字面必然漂移。收口为**种子表单源 + 出厂激活项取其一项**的派生形态。**硬约束：`PRESET_TARGETS` 与 `DEFAULT_TARGET` 两个模块级符号的名字、类型（tuple / dict）与四键形状必须保留**——实读确认它们被外部消费共 20 处：`points.py` 内 `:298`/`:303`/`:318`/`:339`/`:400`/`:991`，`test_points_spike_units.py:89/213/219/222/226/231/235/246/277/288/427/439`，`test_points_ledger_units.py:296/297/303/321/328/337/368/402`，`test_points_goal_units.py:286/291`。删名或改形状 = 打破 20 处消费点，属超范围重构。

**3.2 覆盖键的加载 / 校验 / 合并 / 落盘**。推荐键名 `preset_points`（PROPOSAL T1 交实现面的示意，属 spec-silent），稀疏映射「预置 id → 分值」，与 `targets` / `active_target` / `receipts` 三族可选键同纪律：

- **加载与校验**：新增 `_load_preset_points(raw)`，形态照 `_load_custom_targets:332-350` 与 `_load_receipts:353-365`（缺省空表、类型违约 raise ValueError）。取值与自定义分值同一把尺（5–200 正整数，`_is_int:126` 已排除 bool）；**键不在 `PRESET_TARGETS` 的 id 集合内 = 状态损坏，fail-loud 拒绝加载**（arch §5.4 尾段 `:309` 逐字：「键不在预置 id 集合内 = 状态损坏，fail-loud 拒绝加载、不静默退回种子」）。**不静默退回种子、不静默删键。**
- **合并点唯一**：唯一合并位 = `_all_targets(full):306-308`（把 `_preset_targets()` 的种子逐项被 `full` 里的覆盖替换），`_resolve_active:311-318` 经 `_all_targets` 取值 → `get_active_target:858`、`list_targets:864`、`build_points_home:1024-1038`（`:1035` `_resolve_active`）**三处自动共用同一合并结果**，这就是 arch §5.4「合并点唯一在 points.py」的可判证据。**不得**在 `front_app.py`、任何 skill 或 prompt 里复制第二份合并逻辑。
  - 注：`_resolve_active:318` 的 `return dict(DEFAULT_TARGET)  # pragma: no cover` 是 `_load_full` 已拒未知 id 后的不可能分支保守回退，返回的是**种子**而非合并值；因不可达故可保留，但 builder 须在 review-packet 里注一句，不得让任何真实路径走到它。
  - `_load_custom_targets:339`、`_load_full:400`、`delete_target:991` 三处只用 `PRESET_TARGETS` 取 **id 集合**（保留字校验 / known_ids / 预置不可删），与分值无关，**可继续直读种子常量**。
- **落盘**：`_write_state:436-467` 的可选键段（`:444-450`）追加一条「只在非空时写」的分支，与 `targets`（`:445-446`）、`active_target`（`:447-448`）、`receipts`（`:449-450`）同款。**出厂态（覆盖为空）绝不落该键**——这是向后兼容的落点，与既有 `assertNotIn("targets", raw)` / `assertNotIn("active_target", raw)` 同族的正向配对断言。
- **零迁移**：`_empty_full:321-329` 加 `"preset_points": {}`；`_load_full:368-413` 的返回 dict 加同一键。**不写任何一次性迁移脚本、不改写既有分录 / 回执 / 自定义目标**（arch §5.3.3 `:282` 逐字：「部署不跑一次性数据迁移、不改写既有分录 / 回执 / 自定义目标」）。旧 state（无该键）读进来行为完全不变。

**3.3 改值函数与 CLI 子命令**。推荐子命令 `target-set-points --target-id ID --points N --command-id ID`（PROPOSAL T3 交实现面的设计载荷，字面归本包）。**不推荐 `target-edit`**——edit 会暗示名称与美术也可改，而需求只开放分值。

- 执行器函数形态照 `set_active_target:923-966`：`_coerce_now` + `_coerce_command_id` 前置、`with _critical(path):`（`:285`）临界区内 `_load_full` → `_replay_target_receipt(full, command_id, kind)` 重放 → 校验 → 写 → `_store_target_receipt` → `_write_state`。
- **只接受预置目标 id**：对自定义目标 id 与未知 id 一律语义拒绝（arch §5.2 ⑥E `:242` 逐字：「改值命令**只接受预置目标 id**，对自定义目标 id 与未知 id 一律语义拒绝」；ADR-020 决策③；OQ-1 human 2026-11-26 裁 (c) = 预置-only + debt `REQ-261126-custom-target-points-edit`）。**执行器只认 id、不做模糊匹配、不按名称猜目标**——奖励名到 id 的解析由 QQ skill 先读只读 `targets` 列举取得。
- **零分录、不改余额、只 bump revision**（`full["revision"] = int(full["revision"]) + 1`），不产 entries、不动 balance。这是 requirements S-F6.5 AC5 的硬约束。
- **同族幂等**：同一 `command_id` 重放返回首次结果、不重复 bump（复用 `_replay_target_receipt:809-825` 的 kind 守卫，kind 取同一 token）。
- **同值 no-op**：新分值 == 当前**生效**分值（合并后的值，不是种子）→ 不写盘、不 bump revision、回执如实标未变更（推荐 `unchanged=true`），与 `deleted=false`（`delete_target:989`）/ `duplicate=true`（`_duplicate_receipt:530`）同属诚实 no-op 回执族。**不得为了让家长「看到成功」而伪造一次写入。**（PROPOSAL §6 留根已记「同值 no-op 与显式值保留的未覆盖交集」归 debt `TECH-261126-preset-override-seed-equal-semantics`，本包按 no-op 实施，不在 Pod 内改判。）
- **回执禁带 `delta=` / `entry_id=`**（K4 冻结纪律，`points.py:1385-1388` 注释逐字：「回执恒单行 key=value，且**禁带 delta= / entry_id=**（防模型误读为记账）」）。推荐形态 `points target-set-points ok target_id= name= points= balance= revision= command_id=`，其中 `balance=` 是「改值没扣分」的可对账事实（与 `target-switch:1436` 回显 balance 同理）；同值 no-op 追加 `unchanged=true`。
- **退出码三分**（沿 `main:1469-1478` docstring）：0 成功（含 no-op）、1 语义拒绝（非预置 id / 越界 / 非整数——零写入、说明走 stderr、stdout 无成功回执）、2 用法错误（缺旗标 / 未知旗标，由 `_parse_flags:1204-1221` 与 `_require:1224-1227` 产 `_UsageError`）。
- **区间常量单一来源**：`CUSTOM_TARGET_MIN_POINTS:89` / `CUSTOM_TARGET_MAX_POINTS:90` 必须与自定义目标共用同一把尺，**不得复制第二份 5/200 字面**；PROPOSAL T3 建议一并正名为目标级共用常量（属实现面重命名、不进 canonical）。若正名，须同步 `add_custom_target:883-886` 的引用与该文件内全部消费点。
- **CLI 接线三处**：`_CLI_COMMANDS:1456-1466` 加一条；`_cli_usage:1185-1201` 加一行 usage（与既有 `target-*` 三行同形）；新增 `_cmd_target_set_points` 放在 `:1383-1389` 的「目标配置子命令（K4）」注释块之后、与 `_cmd_target_add:1400` / `_cmd_target_switch:1421` / `_cmd_target_delete:1442` 同族，revision 取 `_receipt_revision:1392-1397`。

**3.4 直读 state 的路径按同一「种子 + 覆盖」规则解释**。`kidpal-points-answer/SKILL.md` 是模型直读 `/opt/kidpal/points/state.json` 的兜底读源（`:18-24`），arch §5.4 尾段 `:309` 逐字要求「任何直读 state 文件的路径（如板侧问答的兜底读源）必须按同一「种子 + 覆盖」规则解释预置分值」。**这意味着覆盖键名会成为 prompt 可见事实**——键名一旦定为 `preset_points`，answer skill 必须写同名键，二者同批相等（ADR-001）。它仍**不进端云契约**（ADR-020 决策⑥：wire 上只有 `points_home.data.target.points` 一个「当前生效分值」正整数）。

**3.5 陈旧架构引据同批刷新（3 处，实读确认全仓恰 3 处）**。`grep -rn "不可删常量" docs/` = **0 命中**（该句已随 requirements v1.72 镜像撤除），而实现面仍引它：`server/gateway/points.py:70`、`server/acceptance/test_points_ledger_core.acceptance.py:53`、同文件 `:1316`。三处改指 **arch §5.4 数据行（`:294`）与尾段（`:309`）+ ADR-020**。**注意不要顺手改同文件其余 §5.3.2 引用**——`points.py:242`、`ledger_core:6/109/137/546/571` 引 §5.3.2 指的是「积分状态位置」，现行 §5.3.2 云端拓扑表 `:270`「交接目录」行确实列了 `/opt/kidpal/points/`（state.json + .lock），这些引用**仍然有效**，改它们属超范围。

# 4. 冻结验收换代的显式申报（**改已 merged 包的冻结验收 = 需授权动作**）

**授权载体（两件联立，缺一即不得动冻结件）**：① `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` FROZEN v1.2（human 2026-11-24/25 立项 ack + architect-reviewer R1 GREEN / R2 PASS），其 §3.2 A 类处置栏逐字写明「改已 merged 包的冻结验收判据属需授权动作，须在 TaskPackage 内显式记录授权来源」；② **本 plan.md 本节逐条列名**（即该「显式记录」的落点）。

**性质判定**：本包的换代**不是** `docs/DEV-GOVERNANCE.md:304-314` 的「tighten-only 修订窗口」——该窗口只允许「不新建文件、不改动既有断言语义」的纯 additive 补强，而本包要**改既有断言的期望值**（40→100 及其耦合算术）。按 `:314` 逐字「**超窗即改验收**：不满足以上五件任一条的修订 = **非** tighten-only，须走正常返工 / 改验收通道」，故走本节授权通道，且**在 6 件带 REVISION LOG 的冻结件里 append 一条带 Reason 与三载体指针的记录**（三载体 = 契约 `ec195ec5` / PROPOSAL §3.2 / 本 plan.md），既有条目零改写。

**REVISION LOG 在场性实读**：6 件有 → `test_points_e2e_spike.acceptance.py:226`、`test_points_ledger_core.acceptance.py:207`、`test_points_device_ui.acceptance.py:132`、`test_qq_points_channel.acceptance.py:147`、`test_reward_goal_config.acceptance.py:109`、`firmware/main/test/points_spike.acceptance.c:982`。2 件无（`firmware/main/test/points_device_ui.acceptance.c`、`firmware/main/test/reward_goal_config.acceptance.c`，实读 grep `REVISION` / `修订记录` / `变更记录` 均 0 命中）→ 这两件**不新造 REVISION LOG 节**，改在包内 review-packet 记换代依据。

## 4.1 必须重钉的断言（按 PROPOSAL §3.2 分类 + 本次实读补正）

**A 类·冻结字面常量与冻结文本（18 行）**——种子换代后必红（硬断言）或语义失效（冻结文本）：

| 文件 | 行 | 现文（实读摘录） | 处置 |
|---|---|---|---|
| `test_points_e2e_spike.acceptance.py` | 37/38 | docstring「当前唯一激活目标（出厂默认 = 游乐场 40，requirements S-F6.5 AC1）」+ 四键字面 points 40 | 刷 100 |
| 同上 | 276 | `DEFAULT_TARGET_FROZEN` 的 points 值 40 | 刷 100（**触发耦合簇 C1/C2**） |
| 同上 | 699/715/722/1255 | 注释「目标 40 说兑 20」/「目标 40、余额 0」/「加 50 → 兑 40 → …余额 10」/「加 50 后兑 40 成功」 | 随 C1/C2 改算后同步刷新 |
| `test_points_ledger_core.acceptance.py` | 32/57/148/264/272/1196/1214/1223/1227 | FROZEN OFFLINE CONTRACT 文本 + `DEFAULT_TARGET_FROZEN`/`PRESET_TARGETS_FROZEN` 字面 + coverage 映射行 | 刷 100；`:53` 的陈旧 arch 引据同批改指 §5.4 + ADR-020 |
| `test_reward_goal_config.acceptance.py` | 70 | coverage 行「四预置清单/分值/默认游乐场 40」 | 刷 100 |
| `test_points_spike_units.py` | 288 | `self.assertEqual(points.DEFAULT_TARGET["points"], 40)` | **硬断言，刷 100 即本包红基线的一条** |

**B 类·行为耦合字面（50 行）**——种子换代后必红（`redeem 40` 被目标门拒 → 断言链整段失败）：行号清单 = `ledger_core` 683/724/736/740/741/752/782/791/800/826/829/831/832/837/855/858/860/941/942/1043/1044/1056/1274/1306/1307（25 行）、`device_ui.acceptance.py` 424/427/430/556/584/585（6）、`qq_points_channel` 468/501/505/508/518（5）、`reward_goal_config.acceptance.py` 474/477/506（3）、`ledger_units` 262/265/271/325（4）、`cli_units` 138/144/183/194/326/475（6）、`goal_units` 271（1）。

处置优先级（PROPOSAL §3.2 B 类原文）：**优先改为符号派生**（`DEFAULT_TARGET["points"]` / `PRESET_TARGETS` 取值；正面先例 = `test_points_e2e_spike.acceptance.py:696` `target_points = DEFAULT_TARGET_FROZEN["points"]` 与 `:1258` `str(DEFAULT_TARGET_FROZEN["points"])`），仅在断言可读性要求处保留字面并同步为 100；断言消息里的「40」随值同改。

**三条假绿陷阱（PROPOSAL 已点名两条，我实读补入第三条；逐条给机理）**——种子改 100 后，`redeem 40` 会被 `points.py:625` 的**目标门**（`int(points) != target_points`）先拒，而这些用例原本要测的是**余额门**（`:638`）。用例仍绿，但**测的已不是余额不足**：

1. `test_points_cli_units.py:326`（`test_redeem_gate_rejects_zero_write`，`seed(10)` 后 `redeem --points 40` 标 note=「余额不足」）→ 必须改 `redeem --points 100`，余额 10 < 100，余额门才真触发。
2. `test_qq_points_channel.acceptance.py:518`（`state2` 只 `add 10` 后 `redeem --points 40`）→ 同改 100。
3. `test_points_ledger_core.acceptance.py:826`（空账 `redeem_points(state, 40)` 标「空账兑换未拒绝」）→ 同改 100。**这一条 PROPOSAL 未点名，是我实读补入的第三条同型假绿。**

**C 类·固件 host 自洽夹具（21 行）**——种子换代后**不红但语义陈旧**：`points_spike.acceptance.c` 607/608/612/613/623/633/776/782/857、`points_device_ui.acceptance.c` 925/973/986/1153/1154/1316、`reward_goal_config.acceptance.c` 32/77/446/450/459/469。处置 = 随**已 landed 的契约新示例**同值换代（`target.points` 100、示例分录 `delta` −100、`balance_before` 123、`balance_after` 23 不变，123 − 100 = 23 自洽），并保持注释里「§1.3⑦ 示例」的逐字对应。`reward_goal_config.acceptance.c:32` 自陈覆盖意图为「出厂态回归：默认游乐场 40」——不改就再也抓不住出厂默认漂移。

**D 类·prompt/skill 面（7 行）** 与 **D′·manifest 注记（1 处）** 见 §5。

**E 类·代码本体（4 行）** = `points.py` 75/79/84/859，见 §3。

## 4.2 耦合算术簇（**本次实读的最大新发现：PROPOSAL census 结构性漏计**）

PROPOSAL §3.2 的 census 是**字面 40 的正则扫描**，因此结构性地看不见每个 40 周围的**硬编算术**（余额 50 / 63 / 23 / 10 / 15 / 39 / 55 / −35 / −40 等）。这些行不含 40，census 抓不到，但种子改 100 后它们**必红或变成假绿**。我实读逐簇列出（**这是本包 fixBudget 的主要消耗面，planner 与 acceptance-author 必须按簇而非按行组织换代**）：

| 簇 | 文件 | 簇内行 | 现状算术（实读） | 换代后必须同步 |
|---|---|---|---|---|
| C1 | `test_points_e2e_spike.acceptance.py` | 696/705/709/715-718/723/724/725/730/731 | `target_points` 已符号派生；`:705` `add_points(charged, 50)` 后 `:709` `redeem(target-20)`；`:723` `add 50` → `:724` `redeem(target)` → `:730` before 50 / `:731` after 10 | ① `:723` 的 50 必须提到 > 100（如 150），否则 `redeem(100)` 撞 `points.py:638` 余额门直接抛错；`:730/731` 随之改算。② **`:705` 的充值额 50 必须提到 ≥ 80**（= target−20），否则「拒绝只能来自目标门」的变异判别力丢失——`:700-703` 注释逐字记录了 2026-11-05 变异实放 A2-2 后为此做的锐化（「空账下调 mismatch 会被余额门先拒、遮蔽「只认激活目标分值」门（删门变异仍 6 passed）」），充值额掉回目标值以下等于把那次锐化退回原病灶。 |
| C2 | 同上 | 1255/1256/1258/1263 | `add 50`（账上已有 3）→ `redeem(target)` → `:1263` `balance == 13` | `add` 提到 ≥ 100（如 150）→ `:1263` 期望值改算 |
| C3 | `test_points_ledger_core.acceptance.py` | 723/724/726/727/736/737/740/741/752/753/757/758 + 146 | `add 50` + `redeem 40` → 余额 10；删那笔 +50 → −40；再 `add 5` → −35 | `add` 提到 150 → 余额 50；删 +150 → −100；再 +5 → −95；`:146` coverage 行的「删除重算链 −40 真跑」同改。**注意 `:676/679` 属另一个用例（`test_k1l_a2` 负和不钳位），它直接构造 −40 分录字面、不经 redeem，与出厂默认无关 → 不动。** |
| C4 | 同上 | 826/829/830/831/832/835/836/837/841/845 | 空账 `redeem 40` 拒；`add 63` → `redeem 40` → before 63 / after 23（注释自陈「契约 §1.3⑦ 示例 63−40=23」） | 空账改 `redeem 100`（见 §4.1 假绿第 3 条）；`add 123` → `redeem 100` → before 123 / after 23。**已 landed 的契约新示例逐字给了这组数**（`docs/contracts/interface-contract.md` §1.3⑦ balance_before 123 / delta −100 / balance_after 23），照抄即与契约母版重新对齐。 |
| C5 | 同上 | 855/858/860/861/865-868 | 切激活到 `preset-gift`(50) 后 `redeem 40` 拒、`redeem 50` 成（83→33） | `:860` 的 `redeem 40` 改 `redeem 100`（保住「旧激活目标分值被拒」的意图；40 已不是任何预置项的分值）；50 / 83 / 33 三个值不变 |
| C6 | `test_points_device_ui.acceptance.py` | 424/425/426/427/429/430 + 该用例后续删除重算全链 | `add 50` + `add 5` + `redeem 40` → 余额 15（注释「50+5−40」），随后删除重算与两帧权威重推 | `redeem 100` 需余额 ≥ 100 → 提高 add 额，并把该用例**后续所有删除重算断言逐条改算**（这是本包最大的单簇工作量） |
| C7 | 同上 | 556/584/585/589 | 种子 5+2+3+29 = 39；`assertIn("40", summary)` 取激活目标分值；注释「余额 39 与目标 40 不撞值，断言各自可辨」 | `assertIn("100", summary)`；39 与 100 仍不撞值，判别力保持 |
| C8 | `test_qq_points_channel.acceptance.py` | 495/498/501/504/505/508/509/516/518 | `add 50` → `redeem 20` 拒（目标门）→ `redeem 40` 成 → delta −40 / balance 10 / revision 2；另一账本 `add 10` → `redeem 40` 拒（余额门） | `add` 提到 150 → `redeem 100` → delta −100 / balance 50；`:501` 消息「不符激活目标(40)」改 (100)；`:518` 必须改 `redeem 100`（假绿）。`:498` 的 `redeem 20` 仍不等于 100 且余额 150 ≥ 20，**拒绝仍只来自目标门 → 判别力保持，不改**。 |
| C9 | `test_points_cli_units.py` | 136/138/144/145/146 | `seed(50)` → `redeem 40` → delta −40 / balance 10 / revision 2 / reason 兑换游乐场 | `seed(150)` → `redeem 100` → delta −100 / balance 50 |
| C10 | 同上 | 323/326/328/330 | `seed(10)` → `redeem 40` 拒「余额不足」；`seed(30)`（余额 40）→ `redeem 20` 拒「金额不符」 | `:326` 改 `redeem 100`（假绿）；`:330` 的 `redeem 20` 仍不等于 100 → 不改 |
| C11 | 同上 | 473/474/478/479 | `seed(50)` → `redeem 40` 两次（command_id 重放）→ 余额 10 | `seed(150)` → `redeem 100` → 余额 50 |
| C12 | `test_points_spike_units.py` | 206/213/219/222/226/235/246/288/426/427/428/429/442 | `_fund(amount=100)`；`:213` 错额集 (1, 39, 41, target*2)；`:426` `_main(["add","50","fund"])` → `:427` `redeem(target)` → `:428`/`:442` 余额 10 | ① `:288` 40→100（A 类硬断言）。② `:213` 的 39/41 建议改符号派生（target−1 / target+1），否则失去「差一分」判别意图。③ `:426` 的 `add 50` 必须提到 ≥ 100，`:428`/`:442` 改算。④ **`_fund` 缺省额恰为 100 = 新种子值**，逐个用例复核「余额门与目标门谁先触发」，别让边界重合掩盖判别力。 |
| C13 | `test_points_goal_units.py` | 271 及其前置充值 | `self.cli(["redeem","--points","40",...])` | 改 100（或符号派生），并核该用例前置充值额 ≥ 100 |
| C14 | `firmware/main/test/points_spike.acceptance.c` | 607/608/612/613/623/633/776/782/857 | 契约 §1.3⑦⑧ 示例的 C 字符串镜像（points 40、delta −40、注释「余额 23、目标游乐场 40」「-40，63 -> 23」）+ 配对断言 `40, f.target_points` / `-40, f.recent[0].delta` / `-40, lg.items[0].delta` | 帧与断言**同步**改 100 / −100 / 123→23，注释同改 |
| C15 | `firmware/main/test/points_device_ui.acceptance.c` | 1316 | `k2p_ledger_add_item(&lg, "pt_a", -40, "兑换游乐场", 63, 23)` = §1.3⑧ 示例镜像 | 改 `-100, "兑换游乐场", 123, 23` |
| C16 | 同上 | **903/910/916/919/925/932/936/946/959/991**（PROPOSAL census 漏计） | `k2p_make_home(int balance, int target_points, int recent)`（签名在 `:814`）的 10 处调用，第二参恒 40；`:946` 配对断言 `TEST_ASSERT_EQUAL_INT_MESSAGE(40, pg.target_points, ...)`。**`:919` 与 `:959` 是 `k2p_make_home(55, 40, 1)` 的 overshoot 用例**（断言 `pg.overshoot == 1`、`pg.pos == 55`、`pg.solid_len == 55`） | **默认全部不动**——它们是任意自洽的几何夹具，不是出厂默认镜像，`kidpal_points_scale_x` 只按比例换算，40 与 100 同样合法。**若为了对齐出厂默认而把 `:936`+`:946` 这一对改成 100，则必须同时把 `:919`/`:959` 的 balance 从 55 提到 > 100（如 155），否则 55 < 100 → overshoot 断言翻红、AC2「超目标只是线上位置关系」的判据被自己改掉。** 建议处置 = 全部不动，并在包内 review-packet 显式记「C16 十处为自洽几何夹具、刻意不随出厂种子换代」，防止后续读者误判为残留。 |
| C17 | `firmware/main/test/reward_goal_config.acceptance.c` | 32/77/446/450/459/**460**/469 | K4G-H4「出厂态回归：默认游乐场 40」；`:450` 帧内 points 40、`:459` `TEST_ASSERT_EQUAL_INT_MESSAGE(40, f.target_points,`、**`:460` 断言消息「K4G-H4 RED: 出厂默认目标分值漂移（须 40）」**、`:469` asset 闭集循环里的 points 40 | 七处同改 100。**`:460` 是 PROPOSAL census 漏计的一行**（其正则未覆盖「须 40」这一断言消息形态）；不改就会出现「断言值 100、消息说须 40」的自相矛盾——PROPOSAL §3.2 B 类已就同型形态写过原则（「断言消息里的「40」随值同改（否则消息与判据自相矛盾）」），本节把它落到 C 类。 |

## 4.3 must-stay-green 清单（逐条列名，本包不得动；verifier 的零回归复核清单）

1. `test_reward_goal_config.acceptance.py:669-716` `test_k4g_a9_skill_md_target_management`——三动词（target-add/target-switch/target-delete）、5–200 出界模式、四类目标错误一次性话术、`targets` 只读列举、「切目标前先用 targets 拿 id、不得自编 target id」纪律。**实读确认它不断言预置清单的分值**，故本包刷 `SKILL.md:160` 安全；新增 `target-set-points` 行不会使其变红（PROPOSAL §3.2 D 类同结论）。**改值动词的新守卫由本包 acceptance-author 补，不豁免。**
2. `test_qq_points_channel.acceptance.py:945-960` `test_k3q_a7_manifest_registers_points_skill` + `test_k3q_a7_deploy_verify_manifest_driven`——实读确认只钉 `dst` 与 `owner: deploy.sh` / `verify: md5` / `restart: none` 三字段，**不钉 note 文本**，故本包改 `manifest.yaml:240` 的 note 安全。
3. `test_points_e2e_spike.acceptance.py:899-910`——`workspace-kidpal/AGENTS.md` 必须含 `add_points` 与 `redeem_points` 两个薄意图正锚，以及「余额」「revision」两条禁令锚。**本包只改 `:66` 的分值字面，`redeem_points` 这个 token 必须原样留在文里**（它的退役归 261128 W1，其授权缺口 C-1 已在该包 `launchPreconditions[2]` 挂账）。
4. `test_points_e2e_spike.acceptance.py:762-764`（畸形薄意图零落账 + 拒绝路径零 `points_home` 帧）、`:789-797`（白名单逐个 assertIn）、**`:798` `len(set(views)) == 9`**、`:842-843`（target 缺四键必拒）。**`:798` 的 9 由 261128 W1 反转为 10（其 D-14 授权），本包绝不动 `display_schema.py`、绝不动该基数断言。**
5. `test_points_ledger_units.py:432-437` `test_unknown_active_target_rejected`（`active_target="ghost"` → ValueError）——本包新增覆盖键校验后必须继续绿；并**建议 acceptance-author 追加同族正向断言**：覆盖键含非预置 id → fail-loud 拒载（arch §5.4 尾段要求），与这条负锚配对。
6. 符号派生的正面先例（改种子后自动跟随，是本包「优先符号派生」处置的活证据）：`test_points_ledger_units.py:296/297/303/321/328/337/368/402`、`test_points_goal_units.py:286/291`。
7. `test_261017_openclaw_kidpal_skills.acceptance.py:144` `EXPECTED_SKILLS`（只钉 skill 名集合，本包不改名）。
8. `test_261022_m5_k1_prompt_carrier_migration.acceptance.py:384` `test_k1_e1_agents_md_static_semantics_migration`（内容驱动并集锚、容换写）与 `test_261022_honcho_memory.acceptance.py:566` `test_k3_e3_agents_md_v12_memory_section`——本包改 `AGENTS.md:66` 后须复跑确认并集锚未被打断。
9. `test_261023_agents_md_static_semantics_alignment.acceptance.py`——`workspace-kidpal/AGENTS.md` 与 `kidpal-schedule-answer/SKILL.md` 的静态语义对齐，同上须复跑。
10. `test_perf_k1_roundtrip_latency.acceptance.py:410` `K1_STATIC_CARRIER_REL` 指向 `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`（静态承载面在场性）——改写后须保持在场非空。
11. `test_session_end_intent.acceptance.py:90` `POINTS_ACTIONS = ("add_points", "redeem_points")`——**本包不动 `redeem_points`，故该锚天然继续绿**；它的重指归 261128 W1（该包 `launchPreconditions[2]` 的 C-4）。
12. `test_story_cover_nav.acceptance.py:381-384` `assertNotIn("story_cover", ds.VALID_VIEWS)`——本包不触 `display_schema.py`，列此只为 verifier 的零回归复核。
13. `firmware/main/test/reward_goal_config.acceptance.c:322-330` `kidpal_points_scale_x` 刻度伸缩断言（用 5 / 200 等任意值，与出厂默认无关）——C16「不动」处置的正确性依据。
14. `firmware/main/test/host_app/main/CMakeLists.txt:368/378/387` 三件 host 验收的 `HOST_ACCEPTANCE_SRCS` 登记——**已登记，本包只改文件内容、不摘除不新增登记项**。

## 4.4 假命中（不处置，但登记以闭合逐行对账）

- `test_points_ledger_units.py:185/189`（排序夹具里任意的 −40 余额）、`test_points_spike_units.py:235`（类型拒绝用例的字符串输入 "40"）、`:459`（用法错误用例里的多余位置参数 `redeem 40`，判据是 exit 2 而非金额）——PROPOSAL G 类 4 行，实读确认判定成立。
- `test_points_ledger_core.acceptance.py:841`（`redeem_points(state, 20, now=_t(4000))` 里 4000 含子串 40）——**本次宽扫新查出的一行假命中**，PROPOSAL 未列（其正则带词边界故未捞到；我用无边界宽扫时捞到）。不处置。
- `test_qq_points_channel.acceptance.py:807/810/869`、`test_reward_goal_config.acceptance.py:694/706`——正则量词 `{0,40}` 里的 40，纯假命中。
- `firmware/main/test/points_spike.acceptance.c:53/289`、`points_device_ui.acceptance.c:414`——`KPTS_ENTRY_AT_CAP` / `K0_ENTRY_AT_CAP` / `K2P_ENTRY_AT_CAP` 均为 40，是**分录条数上限**，与分值无关（PROPOSAL §3.1 已就 `points_page.h:31` 记过同型判定）。
- `docs/contracts/interface-contract.md:243`——261125 批新落的契约变更记录段，正文含「40→100」「−40→−100」的历史叙述。**append-only 历史账，不得改写。**
- `server/tests/test_archive_guard_units.py:81`（「我去了游乐场，然后吃了冰淇淋」故事文本夹具）——与积分无关，且该文件不在 manifest 内。

# 5. prompt 三面（实为四份声明面）相等的交付义务（ADR-001）

**义务本体** = `docs/decisions/ADR.md:11` ADR-001「渲染面 == 声明面 == 被测面」+ arch §5.4 尾段 `:309` 逐字「prompt / skill 面出现的出厂分值字面属该种子的渲染副本，随种子换代同批刷新（ADR-001 三面相等）」。**四份声明面必须与 `points.py` 的 CLI 子命令字面同批相等**，md5 相等只证明部署保真、不证明语义正确，故 md5 核验与语义断言并列、不互相替代。

| 面 | 文件与行 | 现状（实读逐字） | 本包处置 |
|---|---|---|---|
| ① CLI 本体 | `points.py:1456-1466` `_CLI_COMMANDS`、`:1185-1201` `_cli_usage` | 九个子命令 | 加 `target-set-points` → 十个 |
| ② QQ 写 skill | `kidpal-points-write/SKILL.md:36` | 表格 redeem 行：`redeem --points 40 --command-id <ID>` 与回执 `delta=-40` | 分值字面刷 100（**动作名与该行存废不动**） |
| | 同文件 `:105` | 报错表行「兑换金额不等于当前激活目标分值 →「现在激活的奖励要 40 分才能兑，说别的数兑不了。这条我没记。」」 | 40 → 100（**该行存废不动**） |
| | 同文件 `:160` | §9「出厂预置四项恒在、不可删：巧克力 20 分、看电影 30 分、**游乐场 40 分（出厂默认激活）**、礼物 50 分。」 | 刷「游乐场 100 分（出厂默认激活）」 |
| | 同文件 §2（`:29-43`）、§5 报错表（`:97-111`）、§9（`:158-174`） | — | **新增**：`target-set-points` 子命令行（含「先用 `targets` 拿 id、不得自编 target id」同族纪律）+ 两类一次性报错口径（分值越界 / 说不清改哪个奖励），措辞守 S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」与 AC6「歧义与越界均一次性普通文本报错、不追问」 |
| ③ 板侧问答 skill | `kidpal-points-answer/SKILL.md:22` | 「…可另有 `targets`（自定义目标，四键 id/name/points/asset）与 `active_target`（激活目标 id；**缺这个键 = 出厂默认目标「游乐场」40 分**）。」 | **兜底读源规则改为「种子 + 覆盖」同一合并解释**：补写覆盖键（推荐名 `preset_points`，须与 `points.py` 实现同名）、写明「覆盖键在场优先、缺席按代码内出厂种子解释」，并把出厂默认刷为游乐场 100 |
| | 同文件 `:26` | 「目标分值取摘要或 `active_target` 指向的目标（缺键 = 游乐场 40 分）」 | 同上：改为合并规则解释 + 100 |
| | 同文件 `:30` | 示例话术「你有 20 分啦，游乐场要 40 分，还差 20 分」 | 刷为与 100 分制自洽的话术（如「你有 20 分啦，游乐场要 100 分，还差 80 分」） |
| ④ 板侧 agent 静态纪律 | `workspace-kidpal/AGENTS.md:66` | 「**兑换**：孩子说出一句完整的兑换句（例如「我要兑换游乐场」）→ display 下发薄意图 `{"view":"control","data":{"action":"redeem_points","points":40}}`；`points` 必须等于当前激活目标的分值…」 | points 值 40 → 100。**`redeem_points` 这个 token 必须原样保留**（must-stay-green 第 3 条 + §5.1 边界句）；后半句「`points` 必须等于当前激活目标的分值」逐字不动（它本就是动态口径，是本次改值的依据） |
| ⑤ 第四处声明面 | `server/deploy/manifest.yaml:240` | note「QQ 家长积分通道 skill（**六子命令 add/redeem/delete/show/recent/targets**；钉死解释器 …）」 | 顺手勘误为准确枚举（十个子命令，含 `target-set-points`）。**「六子命令」是先于本批存在的存量漂移**（现盘实为九个），本包既然要动这一行就一并订正，比照 261128 批对 requirements `:246` 存量漂移「随批勘误而非另记 debt」的处置先例。同条目 `owner: deploy.sh` / `verify: md5` / `restart: none` / `dst` 四件**零改动**（must-stay-green 第 2 条） |

## 5.1 与 261128 批的行级交错边界（**写不清会让 builder 越界，本节是硬边界**）

两批同改 `server/gateway/points.py` 与同四份部署声明面，且是**同文件内的行级交错**。已裁顺序 = **本包先合并、先部署**（`delivery/intake/261128-points-freeform-deduct.design.md` §10 逐字：「顺序颠倒会让 261124 去刷一个即将被删的动作」；下游 `261128-pfd-cloud-deduct/taskpackage.json` 的 `dependsOn` 与 `launchPreconditions[0]` 已把该边登记为 BLOCKING）。

**本包不得触碰 `redeem` 动作本身的存废**——那是 261128 批 W1 的事，本包只刷分值字面。逐条边界：

| 文件 | 本包只改这些行 | 261128 W1 独占这些行（本包**不得**碰） |
|---|---|---|
| `kidpal-points-write/SKILL.md` | `:36`（redeem 行的**分值字面**）、`:105`（报错行的**分值字面**）、`:160`（预置清单）、§2/§5/§9 的**新增** `target-set-points` 内容 | `:36` 整行退役、`:105` 整行退役、`:132-139`（§6 兑换纪律整节）、`:153`（「不提供惩罚性扣分入口」）、`:172`（「之后兑换只认新的激活目标分值」） |
| `kidpal-points-answer/SKILL.md` | `:22`/`:26`/`:30`（40 分字面与兜底读源规则） | `:32`（「能不能兑换 XX → 只报够/不够」门禁式口径 +「孩子按板子上的兑换键」存量事实错误）、`:43`、`:49`（add / redeem 禁令枚举） |
| `workspace-kidpal/AGENTS.md` | `:66` 的 points 值 40 → 100 | `:66` 的 `redeem_points` 动作名与整条兑换薄意图的换向、`:15`、`:68` |
| `manifest.yaml` | `:240` note 的子命令枚举（含把 `redeem` 原样列出） | `:240` note 里 `redeem` → `deduct` 的成员换代 |
| `points.py` | `PRESET_TARGETS`/`DEFAULT_TARGET` 种子与派生、覆盖键全链、`target-set-points` 全链、`_CLI_COMMANDS`/`_cli_usage` 追加、`:70` 引据 | `redeem_points:600-667`、`_cmd_redeem:1276-1291`、`_CLI_COMMANDS` 里 `redeem` 条目的摘除、`deduct_points` 新建、扣分护栏与结构化拒绝回执 |
| 冻结验收 | §4.1 的 A/B/C 三类分值换代 + §4.2 的 17 个耦合算术簇 | `test_points_e2e_spike.acceptance.py:798`/`:903-906`、`test_points_spike_units.py:525-527`、`test_qq_points_channel.acceptance.py:782`、`test_session_end_intent.acceptance.py:90`、以及全部 redeem→deduct 的 A/B/C 三类处置 |

**由此产生一处必须如实申报的过渡态**：`docs/contracts/interface-contract.md` §1.4 与 `docs/architecture.md` §5.2 ⑥A/⑥E、§5.1.2 points.py 行、ADR-021/ADR-022 **已经**（随 `7e27fc63` landed）把 `redeem_points` 退役、把 `deduct_points` 与扣分确认环写成规范，而**代码还没有**。所以本包在途期间存在一段 **spec 超前于 code 的漂移窗口**，且这段窗口是 261128 的架构批先落地造成的，**不是本包造成的、也不是本包能修的**。三条硬约束：

1. **本包不得「顺手」把代码对齐到新 spec**（不建 `deduct_points`、不拆 `redeem_points` 的目标门、不加扣分护栏、不动 `front_app.py` / `display_schema.py`）——那是 261128 W1 的已授权范围，在 Pod 内做等于无授权实现一个已过 FROZEN 的契约变更。
2. **本包的冻结验收换代必须保持 redeem 目标门语义完整**：`redeem_points:625` 的「金额必须等于当前激活目标分值」在本包落地后仍然为真，且**门禁值随覆盖自动跟随**（因为 `:623` `_resolve_active(full)` 取的是合并结果）。§4.1 B 类与 §4.2 各簇的换代正是为了保住这条门的判别力，**不是为了拆它**。
3. **本包不得改写指向已退役契约行的引用**。实读发现一处：`test_points_e2e_spike.acceptance.py:729` 的断言消息写「（契约 §1.4 redeem_points 行）」，而该行已从契约删除。**留着不改**，由 261128 W1 随 redeem 退役一并处置；本包若改它就是越界。

# 6. live 部署与线上收口三步

## 6.1 部署面

四份声明面**全部已在 `server/deploy/manifest.yaml` 登记**（实读确认：`points.py` = `:76-79`、`workspace-kidpal/AGENTS.md` = `:206`、`kidpal-points-write/SKILL.md` = `:237-240`、`kidpal-points-answer/SKILL.md` = `:249-252`），**本包不新增 manifest 条目**，故不触发 `--first-run` 语义（manifest `:83-85` 注记的「新登记条目在 live 缺席时部署前置漂移核验会 REFUSE」不适用）。

重启面：`points.py` = `restart: front`（`manifest.yaml:78`）→ 需重启 `kidpal-front.service`；三份 prompt/skill = `restart: none`。核验面 = `verify-deploy.sh` 的 manifest 驱动行尾归一 md5（`:68-71` `norm_md5`、`:98-100` 比对），**它只证部署保真、不证语义正确**，故 §5 的语义断言与它并列、不互替。

## 6.2 线上收口三步（arch §5.3.3 `:282` 逐字，顺序不可换）

引 `docs/architecture.md:282` 逐字：「线上收口三步（顺序不可换，全部经 points.py CLI、**零手工编辑 state 文件**）：① 部署后先只读列举核对预置游乐场已为 100；② 把激活目标切回 `preset-playground`（切目标零分录、不改余额）；③ 删除此前为凑 100 分目标而临时新增的自定义「游乐场」项——必须②在③前，因为激活中的目标删除被执行器拒绝。收口证据 = 只读列举里预置游乐场 100 在场且该自定义项不再出现、`show` 回执的激活目标 id 为 `preset-playground`、设备端积分页进度线刻度显示到 100（恢复推送、不抢前台）；**三项齐备才算收口，「已经改过文件」不是证据**。」

②在③前的机制依据 = `points.py:994-997`（实读确认行号未漂移）：`delete_target refuses active target ... (switch to another target first / 先切换到其他目标再删)`。

**部署前置（本包追加的运维动作，arch §5.3.3 未明写但本包必须做）**：部署前备份 live `/opt/kidpal/points/state.json` 并记 md5，落进包内证据。**理由**：本批是**零迁移**（覆盖键缺席即按种子解释，不跑迁移脚本、不改写既有分录/回执/自定义目标），所以理论上无需备份；但本包要把 live 的**激活目标从自定义「游乐场 100 分」切回 `preset-playground`** 并**删除该自定义项**——这是本批唯一一次对 live 账本配置的写动作，且删除不可逆（`delete_target:998-1002` 直接从 `custom_targets` 摘除）。备份 + md5 是这次写动作唯一的回滚凭据。

**收口三步的具体命令形**（全部经 CLI，`kidpal-points-write/SKILL.md:16-19` 钉死的执行形态：`cd /opt/kidpal/front` + `KIDPAL_POINTS_STATE=/opt/kidpal/points/state.json /opt/kidpal/venv/bin/python3 -m gateway.points <子命令>`）：

1. 只读列举 `targets` → 核对四预置为 巧克力 20 / 看电影 30 / **游乐场 100** / 礼物 50，且临时自定义「游乐场」项此时**仍在**（尚未删）。再 `show` 取一次基线回执（记下 `active_target_id` 应为该自定义项的 id、`balance`、`revision`、`entries_total`）。
2. `target-switch --target-id preset-playground --command-id <新建 ID>` → 回执 `active_target_id=preset-playground`、`balance=` 与切换前**逐字相同**（切目标零分录、不改余额）、`revision` +1。
3. `target-delete --target-id <该自定义项 id> --command-id <新建 ID>` → 回执 `deleted=true`。**id 必须取自第 1 步 `targets` 的真实回执，不得凭记忆或推断**（`SKILL.md:165-170` 同族纪律）。
4. 复跑 `targets` 与 `show` 取收口证据：`targets` 里预置游乐场 100 在场**且该自定义项不再出现**；`show` 的 `active_target_id=preset-playground`、`active_target_points=100`、`balance` 与第 1 步基线**相同**（三步全程零分录）。

**真实 QQ 改值取证（收口后做，验证可配面本身）**：家长通道真实发一句「把游乐场改成 120 分」→ 单行 key=value 回执含 `target_id=preset-playground`、`points=120`、`balance=`（与改值前相同）、`revision` +1、`command_id`；**回执不含 `delta=` 与 `entry_id=`**。再发一句歧义（「把那个改一下」）与一句越界（「改成 300 分」）→ 各得一次性普通文本报错、零追问、零 `ask_user`、state 字节不变。取证后把值改回 100（同值 no-op 路径顺便取证：回执标未变更、`revision` 不变）。

**spine q5 ruling 的兑现**（`delivery/intake/261124-preset-points-config.md:48` 逐字）：「实现上线并确认预置游乐场为 100 后，删除该自定义项并把激活目标切回 preset-playground；在此之前保留以维持设备端 100 分目标。」→ 上述第 2、3 步即兑现；**在此之前不得提前删**（提前删会让设备端目标从 100 掉回 40）。

## 6.3 与 261128 批的部署序关系（**不共享部署窗口**）

引 `delivery/intake/261128-points-freeform-deduct.design.md` §10 逐字四条：「① 261124 **零固件改动**（PROPOSAL §3.1 已核实生产面零处硬编预置分值），独立部署只需云端重启，**风险最低且能立即清掉线上脏状态**（临时自定义目标「游乐场 100 分」）；本批需**烧板**，节奏受设备在手时间约束，不应让低风险的 261124 等它。② 261124 的 live 收口是 `architecture.md:282` 明定的「**三项齐备才算收口**」…拆窗口会让收口证据悬置。③ 若合并部署，烧板失败会连带阻塞 261124 的云端改动。④ 两次部署的成本仅一次 front 重启（设备自动重连，ADR-019 通道常驻 + 封顶长跑重连），可接受。」

我实读复核**四条全部成立**：本包 changeManifest 内 `firmware/**` 只有 3 件 host 验收文件（`firmware/main/test/**`，只在 host 测试构建里编译，**不进设备固件镜像**），生产面 `firmware/main/display/**` 零改动 → 无需烧板。故**本包独立部署，只重启 `kidpal-front.service`，不与 261128 批共享部署窗口**。**合并序亦独立**：本包必须先合并（下游 blocking edge），但两批的 live 部署与真机轮各自成窗。

# 7. 铁律约束（Pod 内全程有效）

- **单 writer 不破**：`points/state.json` 的内部结构只由 `points.py` 拥有（arch §5.4 尾段 `:309` 首句 + ADR-018 / ADR-020）；front API 与 QQ CLI 都进同一执行器；**线上收口三步零手工编辑 state 文件**（arch §5.3.3 `:282` 逐字）。任何入口不得接收模型提交的权威余额、目标 id、分录 id、revision 或游标作为写入事实。
- **合并点唯一**：目标列举、激活目标解析与 `points_home` / `points_ledger` 权威载荷生产共用同一合并结果；front、QQ skill 与板侧问答**不得各自硬编一份预置默认分值**（arch §5.1.2 `:207` 逐字）。
- **覆盖只承载分值**：名称与场景美术恒由代码内种子拥有、**不落 state**（arch §5.4 尾段：「避免同一事实两处存储，也堵住「改预置名/换预置图」这条需求未开放的路」）。
- **改值零分录、不改余额、只 bump revision**（requirements S-F6.5 AC5 + arch §5.2 ⑥E `:242` + ADR-020 决策③）。不 bump revision 会让 front 的推送缝不触发、设备端停在旧刻度。
- **fail-loud，不静默退回种子**（arch §5.4 尾段：「静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**」）。
- **诚实 no-op**：同值改值不写盘、不 bump、回执如实标未变更；不得伪造一次写入让家长「看到成功」。
- **revision = 每次真实写入 +1** 这条既有对账锚（`kidpal-points-write/SKILL.md:57` 逐字：「`revision` 是权威版本号，每次真实写入 +1」）不得被 write-through 一类改法破坏（PROPOSAL §6 留根已裁保持 no-op）。
- **不改 spec、不改契约**：不得修改 `docs/requirements.md`、`docs/architecture.md`、`docs/contracts/**`、`docs/decisions/ADR.md`、`docs/glossary.md`、`docs/ui/**`。
- **不越界做 261128 W1 的工作**：见 §5.1 三条硬约束。
- **不扩面**（PROPOSAL §0 非目标逐条有效）：不扩预置项的可配面（名称、场景美术、数量、增删预置项一律不开放）、不新增端云消息 / view / 控制动作 / display 字段、不改 `asset` 闭集、不改分页与去重语义、不引入多设备/多孩子身份、不把目标配置开放给设备端、不做「恢复出厂默认分值」命令（OQ-2 human 裁 (a) 本批不做）、不结项任何既有 ARQ / TECH / CDQ 条目。
- **逃生门（reviewer-first，`change-triage.md` §6）**：发现覆盖键形状或改值语义与 arch §5.4 / ADR-020 冲突 → 停，走 `/arch-change` + architect-reviewer 四分类；发现必须改 `front_app.py` / `display_schema.py` / `firmware/main/display/**` 才能完成 → 停（那是 261128 W1 或新批的范围）；发现必须改 `.claude/**` 或新增机械闸 → 停，走 `/gov-change`；发现 §4.2 某个耦合簇无法在保持断言语义等价的前提下换代 → 停，回主线程；发现需求语义缺口 → 停，走 `/requirement-change`；**changeManifest 不够（普通情形）→ planner 带根因假设回评 architect 的 Step 1g 扩单通道，这是唯一扩单通道**。

# 8. 验收方向（acceptance-author 细化，**非冻结**）

> 本节是 triage 期给出的**断言方向与承重判据**，不是冻结验收。`acceptance` / `acceptanceTestsFile` / `redBaselineResult` 在 `taskpackage.json` 中保持空骨架，由 Pod 内 acceptance-author 唯一产出并冻结（261115 批门 1 F-04 先例：拆包/triage 侧预写这三面 = 越过唯一写点）。planner 在 Step 8b 核对忠实度。

## PPC-A 组 · 状态模型（种子 + 稀疏覆盖 + 合并单源）

- **PPC-A1 旧 state 零迁移可读**：无覆盖键的既有 state（含 live 形状：带显式非默认 `active_target`、带 `targets`、带 `receipts`）读进来 → 预置四项 = 当前种子（游乐场 **100**），余额与分录逐条可读、`known_ids` 校验未被打断。配正向 = 覆盖键在场时按覆盖取值。
- **PPC-A2 合并点唯一的可判证据**：同一项在 `list_targets` / `get_active_target` / `build_points_home` 三处报**同一分值**；改值一次后三处同步为新值。
- **PPC-A3 稀疏性**：改值一次后覆盖键在场且**只含被改项**，其余三项仍取种子；出厂态写入后覆盖键**不落盘**（与既有 `assertNotIn("targets", raw)` / `assertNotIn("active_target", raw)` 同族的正向配对断言）。
- **PPC-A4 校验同尺与 fail-loud**：覆盖值 4 / 201 / 0 / -5 / True / 2.5 / "25" 全拒且 **state 字节不变**；覆盖键含非预置 id → 拒绝加载（不静默退种子、不静默删键）。与 must-stay-green 第 5 条（`active_target="ghost"` 被拒）同族配对。
- **PPC-A5 显式值跨换代存活**：显式改过的值即使恰等于当时种子也保留（ADR-020 决策②的实施口径；语义长期口径归 debt `TECH-261126-preset-override-seed-equal-semantics`，**本包不裁、不改成归一化删键**）。

## PPC-B 组 · 改值命令

- **PPC-B1 区间与类型**：5 与 200 接受；4 与 201 拒（exit 1、stdout 无成功回执、**state 字节不变**）；bool / float / 字符串拒；缺旗标 / 未知旗标 exit 2。
- **PPC-B2 只认预置 id**：对自定义目标 id 与未知 id 一律 exit 1（OQ-1 human 裁 (c) = 预置-only，本判据无条件生效；自定义改值诉求挂 `REQ-261126-custom-target-points-edit`，不属本包验收范围）。执行器不做模糊匹配、不按名称猜目标。
- **PPC-B3 零分录只 bump**：改**激活项**后 `balance` 与 `entries` 长度不变、`revision` +1、回执**不含** `delta=` / `entry_id=`；改**非激活项**后同样零分录、`revision` +1。
- **PPC-B4 同族幂等**：同一 `command_id` 重放返回首次结果且 `revision` 不再 +1。
- **PPC-B5 同值 no-op**：新分值 == 当前生效分值 → `revision` 不变、不写盘、回执如实标未变更。
- **PPC-B6 推送联动（离线可验半）**：front 既有 revision 观察缝推**恰一帧** `restore:true` 的 `points_home`，其 `target.points` = 新值。**不得声称任何孩子可见结果**（真机半归 PPC-D）。

## PPC-C 组 · 换代、声明面与耦合簇

- **PPC-C1 12 件冻结验收全绿**：5 件 server 冻结验收 + 4 件 server units + 3 件固件 host 验收，按 §4.1 分类与 §4.2 的 17 个耦合算术簇重钉后全绿（含 K0 冻结件的 must-stay-green 义务）。
- **PPC-C2 授权凭据在场**：§4 的两件授权载体（FROZEN PROPOSAL + 本 plan.md 逐条列名）在包内 review-packet 有指针；6 件带 REVISION LOG 的冻结件各 append 一条带 Reason 与三载体指针的记录、**既有条目零改写**。
- **PPC-C3 三条假绿陷阱已消解**：`cli_units:326`、`qq_points_channel:518`、`ledger_core:826` 三处改后仍测**余额门**而非目标门（判别力断言，不是「用例绿了」就算）。
- **PPC-C4 四份声明面相等**：`points.py` CLI 子命令字面、`kidpal-points-write/SKILL.md`、`kidpal-points-answer/SKILL.md`、`workspace-kidpal/AGENTS.md`、`manifest.yaml:240` note 五处一致；出厂分值字面 40 在这四份声明面**零残留**；answer skill 不再出现「缺键 = 游乐场 40 分」这类硬编推断，改为「种子 + 覆盖」合并解释。
- **PPC-C5 新增改值动词的静态守卫**（PROPOSAL §3.2 D 类逐字：「改值动词的新守卫归实现批 acceptance-author，不豁免」）：仿 `test_k4g_a9_skill_md_target_management` 的形态，钉 `target-set-points` 在 write skill 的子命令表在场 + 两类一次性报错话术在场。
- **PPC-C6 负向 scope 机械表达**：本包实际 diff 内 `front_app.py` / `display_schema.py` / `firmware/main/display/**` / `firmware/main/mcp_server.cc` / `docs/**` / `.claude/**` **命中 0**；`redeem_points` 与 `_cmd_redeem` 的函数体**零改动**；`test_points_e2e_spike.acceptance.py:798` 的白名单基数断言仍为 9。
- **PPC-C7 实际 diff 是正式 changeManifest 的子集**（1g 定稿后）。

## PPC-D 组 · live 与真机（`live-manual` 层，文件写入或 pytest 读回不得单独作为通过依据）

- **PPC-D1 收口三步三项齐备**（arch §5.3.3 `:282`）：① 只读列举里预置游乐场 **100 在场**且临时自定义项**不再出现**；② `show` 回执的 `active_target_id` 为 **`preset-playground`**；③ **设备端积分页进度线刻度显示到 100**（恢复推送、不抢前台）。三项齐备才算收口。
- **PPC-D2 部署前备份与 md5**：live `/opt/kidpal/points/state.json` 的备份件与 md5 在证据里；四份声明面的仓内 vs live 行尾归一 md5 一致。
- **PPC-D3 真机改值联动**：真机改**激活**目标分值后进度线刻度画到新分值、场景标落在新分值位、全程不抢前台（其他页只更新数据）；改**非激活**项后设备端画面不变、只有 revision 变化。
- **PPC-D4 真实 QQ 改值取证**：§6.2 的三条（成功 / 歧义 / 越界）+ 同值 no-op 各一次，回执与报错话术原文入证据。
- **PPC-D5 余额守恒**：收口三步与改值取证全程 `balance` 不变、`entries` 条数不变（改值与切目标与删自定义目标都是配置写，零分录）。

# 9. exitCriteria（与 taskpackage.json 的 `exitCriteria[]` 一一对应）

- **PPC-E1**：状态模型落地——种子 + 稀疏覆盖、合并点唯一在 `_all_targets`/`_resolve_active`、旧 state 零迁移可读、覆盖键只在非空时落盘、5–200 同尺与 bool/float/字符串全拒、非预置 id fail-loud 拒载、显式值跨换代存活（不按归一化删键实施）。红基线与变异证据齐全。
- **PPC-E2**：`target-set-points` 改值子命令落地——只认预置 id、只改分值、零分录不改余额、`revision` +1、`command_id` 同族幂等、同值 no-op、回执禁带 `delta=`/`entry_id=`、退出码三分、区间常量与自定义目标共用单一来源；`_CLI_COMMANDS` 与 `_cli_usage` 同批接线。
- **PPC-E3**：`PRESET_TARGETS:72-77` 与 `DEFAULT_TARGET:81-86` 的双字面收口为派生形态，且**两个模块级符号的名字、类型与四键形状保留**（20 处外部消费点零打破）；`points.py:70` 与 `test_points_ledger_core.acceptance.py:53`/`:1316` 的陈旧架构引据改指 arch §5.4 + ADR-020（全仓「不可删常量」残留归零）。
- **PPC-E4**：12 件冻结验收换代齐备——§4.1 的 A(18)/B(50)/C(21) 三类逐行有处置 + §4.2 的 17 个耦合算术簇逐簇有改算记录 + 三条假绿陷阱（`cli_units:326` / `qq_points_channel:518` / `ledger_core:826`）判别力已复证 + C16 十处自洽几何夹具的「刻意不动」决定已显式记录 + 6 件 REVISION LOG append（带 Reason 与三载体指针、既有条目零改写）+ §4.3 的 14 条 must-stay-green 全绿 + 授权凭据两件在 review-packet 有指针。
- **PPC-E5**：四份声明面（write skill / answer skill / workspace-kidpal AGENTS.md / `manifest.yaml:240` note）与 `points.py` CLI 面同批相等，出厂分值字面 40 在这四面零残留；answer skill 的兜底读源规则改为「种子 + 覆盖」同一合并解释；新增改值动词的静态守卫已补（不豁免）；**`redeem` 动作名与 §5.1 表右列的 261128 W1 独占行零改动**。
- **PPC-E6**：live 部署与线上收口三步完成——部署前 live state 备份 + md5 在证据里、四份声明面仓内 vs live md5 一致、`kidpal-front.service` 重启后核验；收口三项齐备（只读列举预置游乐场 100 在场且临时自定义项不再出现 + `show` 回执 `active_target_id=preset-playground` + 设备端进度线刻度显示到 100）；全程零手工编辑 state 文件；`balance` 与 `entries` 条数守恒。spine `openQ.q5` ruling 兑现。
- **PPC-E7**：真机与真实 QQ 取证——真机改激活目标分值后进度线刻度画到新分值、场景标落新分值位、不抢前台；改非激活项设备端画面不变；真实 QQ 四条（成功 / 歧义 / 越界 / 同值 no-op）回执与报错话术原文入证据。文件写入或 pytest 读回不得单独作为本条通过依据。
- **PPC-E8**：实际 diff 是正式 changeManifest 的子集（1g 定稿），负向 scope 机械核为零命中（`front_app.py` / `display_schema.py` / `firmware/main/display/**` / `firmware/main/mcp_server.cc` / `docs/**` / `.claude/**` / `redeem_points` 函数体 / `test_points_e2e_spike.acceptance.py:798` 基数断言）；closeout 制品齐（docs-delta.md / review-packet.md / pod-retro.md / pod-events），spine `anchors.imp` 由主线程回填、`changes-index.mjs --upsert` 已跑。

# 10. launchPreconditions（包面键名 = `predicate`；`status` / `evidence` 由 launch 执行者回写）

1. **三面 anchors 已齐（spine 源判据，`task-intake-and-slicing.md:331`）** — `scope: package:261124-preset-points-config`，`status: verified`（triage 期实查）。evidence：`delivery/intake/261124-preset-points-config.md` 的 `anchors.req`（requirements §9 v1.72 行，2026-11-24 frozen；现文已升 v1.73，本包按 v1.73 现文引、功能范围仍为 v1.72 立的 AC5/AC6，见 §0）、`anchors.arch`（architecture §12 changeId 行 `261125-arch-review-preset-points-config`，2026-11-26 landed，提交 `ec195ec5` / tree `31845120`）、`anchors.contract`（`ACCOMPANIES_SPEC_CHANGE`，同批随架构原子落，提交 `ec195ec5`）三面**均已回填**；`anchors.imp` 待本包 launch 后由主线程回填。制品在场性实查：`delivery/review/261125-arch-review-preset-points-config/` 含 FROZEN v1.2 PROPOSAL（§7 末 token = `GREEN`，`:726`）+ architect-reviewer R1 GREEN（`:669`）/ R2 PASS（`:709`）+ `architect-landing-summary.md` + `landing-edits.json` + `landing-verdict.md`（`verdict: PASS`，`reviewedCommit: ec195ec500cc41141ff0b64681d62309ba06104b`）。
2. **上游 PROPOSAL 的工作树未提交追加已 commit，且 `origin.upstreamFrozen` pin 与之相符** — `scope: package:261124-preset-points-config`，`status: verified`（主线程 2026-11-28 已提交该 3 行 reviewer append，commit `fa8963df`；工作树 == HEAD，pin `sha1:c8762107dd140f2a` 收敛为单值、不触发 `closeout-check.mjs:141-142` 的 `UPSTREAM_DRIFT` advisory。提交前已实证合并闸 token 未被污染：用闸内同一 `VERDICT_STATUS_RE` 逐行实跑，命中序列仍为 `[GREEN@669, PASS@709, GREEN@726]`、末 token = `GREEN`、`isGreenVerdict = true`——新增行的 `verdict:` 字面在行中而非行首，`^` 锚不匹配）。evidence：2026-11-28 实查 `git status --porcelain` 显 `M delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md`，`git diff` = **3 行纯 append**（`:729-731`，reviewer 区的行号订正注记，无 verdict token）。`computeFrozenPin` 两值：工作树现文（731 行）= `sha1:c8762107dd140f2a`；`git show HEAD:` 的 blob（728 行）= `sha1:e44bc3858fa63ad1`。本包 `origin.upstreamFrozen` 填 **`sha1:c8762107dd140f2a`**（= 工作树现文，即该 3 行 append 提交后的内容）。**主线程须先把这 3 行 reviewer append 提交**（architect 不得改 reviewer 段），否则 `closeout-check.mjs:141-142` 会在收口期报 `UPSTREAM_DRIFT` advisory（warn 通道、不阻断，但属可避免的噪声）。若主线程选择不提交该 append，则须把本字段改为 `sha1:e44bc3858fa63ad1`。
3. **本包是 `261128-pfd-cloud-deduct` 的硬前置，须先合并先部署** — `scope: package:261124-preset-points-config`，`status: verified`（该边已在下游登记，本包自身无前置）。evidence：`delivery/taskpackages/261128-pfd-cloud-deduct/taskpackage.json` 的 `dependsOn: ["261124-preset-points-config"]` 与 `launchPreconditions[0]`（`predicate` 逐字：「261124（预置分值可配）的实现包已建立并已合并本地 main——同改 server/gateway/points.py 与同四份 deploy 声明面，且是同文件内的行级交错；顺序颠倒会让 261124 去刷一个即将被删的 redeem 动作」，`status: unverified`）；其 `evidence` 明写「若该实现包最终 changeId 不同，主线程须同步改本字段与 dependsOn，并重跑 render-roadmap.mjs」——本包采用同名 id，故该回改**不需要**。设计依据 = `delivery/intake/261128-points-freeform-deduct.design.md` §10「与本批的关系 = merge order 约束，不是设计依赖」+「261124 实现包必须先合并、先部署」。
4. **人类触点① 确认五档裁决（② 单包 Full / high / full / proposal）与本 plan.md 的 §4 授权申报** — `scope: package:261124-preset-points-config`，`status: verified`（human 2026-11-28 裁定）。evidence：human 于 AskUserQuestion「261124 实现包的人类触点①：确认档位并授权改 12 件已 merged 冻结验收吗？」选 **「确认档位与授权，起（推荐）」**——逐字选项内容为「确认 ② 单包 Full / high / full / proposal 档位，并授权按 plan.md §4 逐条列名的范围改 12 件已 merged 冻结验收（A 18 行 + B 50 行 + C 21 行 + 17 个耦合算术簇），包 id 用 `261124-preset-points-config`」，即 §0 的包 id 结论一并确认、未改判。呈报时已向 human 明示两件事：① 本包换代**不适用** `DEV-GOVERNANCE.md` §6 的 tighten-only 修订窗口（该窗口要求 `git diff -U0` 删除行数 = 0，而本包须改既有断言的期望值，必然产生删除行），按 `:314`「超窗即改验收」走正常通道，授权载体 = 261125 FROZEN PROPOSAL §3.2 + 本 plan.md §4 逐条列名两件联立；② §4.3 的三条假绿陷阱（`test_points_cli_units.py:326` / `test_qq_points_channel.acceptance.py:518` / `test_points_ledger_core.acceptance.py:826`——出厂种子改 100 后 `redeem 40` 会被目标门先拒，原本测余额门的用例仍绿但判别力已失）须按 PPC-C3 复证判别力，不以「用例绿了」为完成凭据。原始判据：`change-triage.md` §5 触点①（「Lite/Full 是安全相关判断，architect 误判需人类 backstop」）；**承重理由 = §4 是「改已 merged 包的冻结验收」这一需授权动作的显式列名载体**（PROPOSAL §3.2 A 类逐字要求「须在 TaskPackage 内显式记录授权来源」），human 过目即该授权的第二个载体。

# 11. 落盘后主线程应跑的三道门与预期结果

1. `node .claude/scripts/taskpackage-required-check.mjs delivery/taskpackages/261124-preset-points-config/taskpackage.json`
   → 预期 `missing` **恰为三件**：`acceptance`、`acceptanceTestsFile`、`redBaselineResult`（Draft 态空骨架的唯一合法缺口——`acceptance`/`acceptanceTestsFile` 在 `:366` 的 `requiredArrayFields` 非空必填行、`redBaselineResult` 在 `:360` 的 `requiredStringFields`）。`coverageErrors` 应为空：`decisionCoverage` 全部 `landsIn` 取 `exitCriteria:PPC-E*`（Draft 态 `acceptance: []`，故**不得使用 `landsIn: acceptance:*`**，否则 `:418` 的回查会报 not-found）；`origin.upstreamRef` 已同时出现在 `docRefs[]`（`:534-535` 的 back-check）；`changeManifest` 非空且全为仓根相对路径（`:152-158`）；`planningImpact: none` 且 `planningRefs: []`（`:441-443` 要求二者互斥）；`crossEnd.counterparts` 为非空数组（`:566`）。`input-brief.md` **不在 Draft 态的 missing 里**（`:588` 的 `isFinalizedState = nonEmptyArray(acceptanceTestsFile)`，Draft 态为 false）。`warnings` 应为空（`:215-235` `collectRefWarnings` 只对 `ANCHORABLE_TEST` 命中且不在盘上的路径报警——本包全部 `docs/**` 与 `delivery/**` 引用均在盘）。
2. `node .claude/scripts/devloop-artifact-check.mjs delivery/taskpackages/261124-preset-points-config/taskpackage.json`
   → 预期 `ok: true`、`errors: []`。`origin.type` = `proposal` 在值域内（`:63-75`）；`origin.upstreamRef` = `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` 是合法 proposal 路径（`:132-138`）；`origin.upstreamFrozen` 非空 → **不触发** `:145-146` 的 advisory；`origin.type == sourceType` → 不触发 `:124-125` 的一致性 advisory；`changeId` 有 `261124-` 前缀且月日字面合法。注意 `:203` 自陈「scope: origin/changeId shape only」，其 `ok:true` **不作字段完整性证据**（承重单源是上一道门）。
3. `node .claude/scripts/brief-inputs.mjs --change-id 261124-preset-points-config --dry-run`
   → 预期终端汇总 `brief-inputs: ADV summary — info=N warning=0`，退出 0。为达成 `warning=0`，本包的 ref 形态已按先例（`261128-pfd-cloud-deduct` 实跑 `info=12 warning=0`）设计：`docRefs` 全为裸 Markdown 整文件引用（→ `info · whole-document`，`:252-253`）；`sourceRefs` 只用两类形态——裸 story/AC token（如 `S-F6.5-AC5`，走 ①b story 节投影，须在 `docs/requirements.md` 有 `S-F6.5 ·` 标题节，实读确认 `:765`）与带锚 Markdown（锚须能定位到标题节，`:226-232` 的 `locateSection` 先「标题以锚点文本开头」再「标题含锚点文本」）；**不得放非 Markdown 的裸路径**（会触发 `:255` `bare-non-markdown` warning）。`crossEnd.counterparts` 四条的 `path` 均以 `firmware/` 或 `server/` 开头（`:324` 的 out-of-scope warning）且 `symbol` 可在该文件解析（`:328-332`，否则是 **error** 而非 warning）——四个符号我已实读确认在世：`kidpal_points_scale_x`（`points_page.c:1203`）、`kidpal_points_progress`（`points_page.c:941`）、`rn_points_line_x`（`kidpal_render_node.cc:1073`）、`_build_points_ctx_summary`（`front_app.py:917`）。

**落盘后主线程另需两件记账**：① `node .claude/scripts/changes-index.mjs --upsert 261124-preset-points-config`（`delivery/taskpackages/INDEX.md` 现无本包行，实读确认）；② 回填 spine `delivery/intake/261124-preset-points-config.md` 的 `anchors.imp`（现文 `:28` 逐字 =「（待回填：/triage-change 分档与 taskpackage id；实现面清单见 PROPOSAL §3.3）」）。**`status: in-flight` 维持不动**，待本包 merged + live 收口三项齐备后再推 `closed`。

> **⚠ 本节末段与 §9 PPC-E8 的记账指令已被 2026-11-28 实跑推翻，订正见 §12.5**（`--upsert` 对本包 id 报 `ok:false`；INDEX 本包行与 spine `anchors.imp` 均已在 `a1856940` 完成）。plan.md 按「planner 只读消费」纪律不改既有节正文，故以本注记 + §12 承载订正。

# 12. 技术方案（planner + architect 预评）

> **留痕**：2026-11-28 ｜ 档标识 = `[ARCH-ADVISORY 技术预评档]`（`planner.md:60` Step 1g）｜ 派发通道 = `Agent(architect)` 只读 advisory，dispatchId `a5de7e65094ecbb81`，phase `planning`，64 次工具调用，未落盘未改任何文件 ｜ 本节写者 = planner（`planner.md` Step 1g 明定本节是「planner 只读消费 plan.md」规则的**唯一例外**，见 `task-intake-and-slicing.md:266` 例外条款）。
> **效力声明（原文钉死）**：「architect 意见为 advisory 输入：不豁免任何门、不改验收与 TaskPackage 事实、不构成通过判据；fixer 可拿证据反驳；意见与冻结验收冲突时以验收为准。」
> **完整订正明细的权威落点 = `taskpackage.json` 的 `notes` 第 13 节（24 条）**；本节只给读者需要的结论与承重指令，不复制全文。

## 12.1 Step 1g 三件产出

| 产出 | 结论 |
|---|---|
| ① 技术方案意见 | 见 §12.2–§12.4。对 §3 的方案**确认主干、修正五处**（§12.3）。 |
| ② **changeManifest 定稿** | **17 件全部保留，零新增零删除**。§2 的「种子」自此为**正式 manifest**，PPC-E8 的子集判定保持满判别力（manifest 内没有「实际不需要改」的文件）。architect 另跑三条**仓级**扫描专找「不含 40 字面、不含游乐场、不含 `preset-playground`」的第三类漏计（`sc-wheel` 轴 16 文件全落在 17 件内或已裁排除集；另三个预置 id 轴零命中；`20/30/40/50` 四值序列轴仅 `cli_units:194` + 两个 LVGL 第三方文件）→ **无漏计文件、无多计文件**。 |
| ③ **impactedTests 种子定稿** | **20 → 21 条**。§4.3 的 14 条 must-stay-green 原有 13 条在种子内、**第 14 条缺失** → 新增 `firmware/main/test/host_app/main/CMakeLists.txt`（`kind: regression`，**零 diff 要求**，不入 changeManifest）。三条既有种子 note 的行集精度已订正（见 §12.5）。 |

**`CMakeLists.txt` 为何单列为零 diff 守卫**：`HOST_ACCEPTANCE_SRCS` 定义在 `:25`，三件 host 验收已登记在 `:368`/`:378`/`:387`（planner 与 architect 双方独立实读确认在位）。要防的失败模式很具体——**fixer 面对一条红的 C 验收时，最省力的「修绿」是把它从 `HOST_ACCEPTANCE_SRCS` 摘掉**：host 构建随即变绿、整份冻结 C 文件静默退出 runner，而套件数字看不出异常。故 integrator 的 final scope 必须含 host 构建并核这三条登记原样在场（只追加不摘除）。把它放进 changeManifest 反而会让 PPC-E8 失去一档判别力，故只进种子。

## 12.2 给 builder 的承重结构指令（§3.2 未点明，本节为唯一落点）

> **校验住 `_load_full`，合并住 `_all_targets`，两者不得并到一处。**
>
> - **校验放 load 时**（新增 `_load_preset_points(raw)` 由 `_load_full` 调用）→ 覆盖键损坏时**每一条读路径**（`read_state` / `get_active_target` / `list_targets` / `build_points_home` / `build_points_ledger_page`）都 fail-loud，满足 arch §5.4「fail-loud 拒绝加载」。若把校验放进 `_all_targets`，则 `_load_full` 的 `known_ids` 校验与 `read_state` 会照常成功、只有部分路径报错——**那不是 fail-loud 而是 fail-somewhere**。
> - **合并放 `_all_targets`** → 单一合并位可判（PPC-A2 的三处同值断言就是它的机械表达）。若改在 load 时把合并值**物化**进 `full` 的预置列表，会产生两个后果：① 出现第二个合并位；② `_write_state` 的稀疏谓词失去「种子 vs 覆盖」的区分、出厂态开始落键——等于把 ADR-020 备选② 已放弃的「一次性迁移写盘」悄悄变成每次写入都迁移。**这是本包唯一会静默毁掉零迁移承诺的实现走法。**

**合并单源已穷尽核查，无第三条路径**：`_preset_targets():301-303` 全仓只有一个调用者（`_all_targets():308`）；`PRESET_TARGETS` 的四处直读中 `:339`/`:400`/`:991` **只消费 id 集合、与分值无关**，可继续直读种子常量；`DEFAULT_TARGET` 的直读只有 `:298`（取 id）与 `:318`（唯一的值路径旁路）；所有值消费方都经 `_all_targets`。`front_app.py` 零改动成立（`_build_points_ctx_summary` 实为 **`:918-946`**，§3/§11 写 `:917-945` 差一行、无实质影响；`:926` 逐字「刻意不 hard-code 任何权威值：全部取 points.py 当前状态」，front 对 `gw_points` 的 14 处引用无一触及预置常量）。

**`:318` 的 `return dict(DEFAULT_TARGET)  # pragma: no cover`**：保留，但 review-packet 的注要写成**可复用的警告**而非形式化交差——「该回退返回的是**种子**而非合并值；它的不可达性完全依赖 `_load_full:400-402` 对未知 `active_target` 的拒绝。若日后任何变更弱化那条校验，这里立刻变成一条静默报旧值的路径。」

**覆盖键定稿** = `preset_points`，形状 = **扁平稀疏对象（预置 id → int 分值）**；明确拒绝更富的形状（`id → {points,…}`），那会重新打开 arch §5.4 逐字封死的「改预置名 / 换预置图」这条需求未开放的路。七条校验口径、落盘形态、以及「**`read_state()` 不加这个键**」的理由与 PPC-A3 稀疏性断言的既有落点（`ledger_units:397-402`）见 `notes` 第 13 节 (7)。

**`target-set-points` 的四个实现陷阱**（按「最容易绿灯出货」排序，完整条文见 `notes` 第 13 节 (8)）：① **🔴 回执必须带 `target` dict**——`_replay_target_receipt:823-824` 逐字 `if not isinstance(stored.get("target"), dict): return None`，省掉该键则重放查询永远返回 `None`、同 `command_id` 重试会**再执行一次再 bump 一次 revision 而所有测试仍绿**；故 **PPC-B4 必须以「同 `command_id` 重放 → `revision` 不再 +1」为判据**，不能只断「返回首次结果」。② no-op 不得持久化回执（照 `delete_entry:732-741` 先例）。③ **no-op 的比较对象是「该 id 的合并生效值」不是种子**（否则对非激活项改值会判错方向）。④ `name=` 必须过 `_cli_value(...)`。

## 12.3 对 §3 的五处修正

1. **消费点计数：§3.1 与 §9 PPC-E3 的「20 处」订正为「外部 22 处 / 合计 28 处」**。原文自身枚举了 29 项且把 `points.py` 内 6 处也算作「外部」、把 docstring `spike_units:8` 算作消费点。planner 独立 grep 复现：代码消费点 = `points.py` 6（`:298/:303/:318/:339/:400/:991`）+ `spike_units` 12 + `ledger_units` 8 + `goal_units` 2 = **28**；另有 4 处非消费提及（`points.py:72`/`:81` 是定义行、`points.py:1027` 与 `spike_units:8` 是 docstring）。**不订正则 verifier 逐条数会得到 22 或 28、与判据的 20 不符，产生一次假红或一次「判据不可核」的降级。**
2. **派生形态的硬约束**（由实际消费形态反推；repo-wide grep 确认无 `is` 身份比较、无 `copy.deepcopy` 消费，该轴安全）：必须保持 tuple（`len()` 消费）、int 下标可取且**冻结序不变**（`[0]` 巧克力 / `[3]` 礼物）、元素为四键 dict、`DEFAULT_TARGET` 保持 dict、`["points"]` 保持 int 且非 bool（有 `*2` / `-1` / `+0.0` 消费）。两个必须规避的陷阱：不得写 `DEFAULT_TARGET = next(...)` 而漏 `dict(...)`（会让两个模块常量共享同一可变对象）；不得用位置索引 `PRESET_TARGETS[2]`，改用 id 查找，使预置序被重排时在 **import 期 StopIteration 硬失败**。
3. **🔴 撤销 PROPOSAL T3 的「区间常量正名」建议——本包明确不做重命名**（§3.3 与 `notes[7]` 均转述了该建议）。理由不是风险而是**跨包锚稳定性**：261128 W1 的 `PDC-A3`（载体 = W1 `plan.md:189`）是一条机械判据，逐字要求 W1 的 `decisionCoverage` **D-16** 点名的 13 个符号在其 diff 内命中 0，清单含 `CUSTOM_TARGET_*:89-91` / `_default_active_id:297` / `_preset_targets:301` / `_all_targets:306` / `_resolve_active:311` / `PRESET_TARGETS:72` / `DEFAULT_TARGET:81` / `_write_state:447-448` / `points_home` 的 `target` 生产 `:1035`。本包若重命名，**W1 的具名符号锚就指向不存在的名字，那条机械判据从「可判」退化为「需人读猜」**——为零功能收益付一个下游锚破坏。硬要求（不得复制第二份 5/200 字面）由新校验**直接引用现有常量**即完全满足。同理 `_preset_targets` / `_all_targets` / `_resolve_active` / `_default_active_id` **四个符号名一律不改**（新增 `_load_preset_points` 与 `set_preset_target_points` 是新符号，不影响 W1 判据）——这也是「W1 全部 `points.py` **行锚**会漂移、但**符号锚**仍有效」这条下游手递成立的前提。
4. **第三类漏计：冻结文本里的「值冻结」措辞**（不含 40 字面，字面 census 与 17 簇都抓不到，本包之后会变成假陈述）——`test_points_e2e_spike.acceptance.py`**`:36`**「DEFAULT_TARGET（模块级 dict 常量，**形状与值冻结**）」（§4.1 A 类只列 `:37/:38`，**本节补入 `:36`**）；`points.py:79-80`「**形状与值冻结**（K0 冻结件依赖）」（已在 E 类 `:79`，但要把「值冻结」这半句一并改写、不只改 40）；`test_points_ledger_core.acceptance.py`**`:59`**「DEFAULT_TARGET **常量保留不变**（K0 冻结件依赖；出厂激活 = preset-playground 40）」。**三处统一改写口径**：「形状与符号冻结；值 = 代码内出厂种子（本批 = 游乐场 100），生效值 = 种子被 state 稀疏覆盖逐项替换后的结果（arch §5.4 / ADR-020）」。留着「值冻结」= 下一个读者/verifier 会把本包读成「违反了 K0 冻结契约」。
5. **`points.py:22-28` 模块头 state 形状注记须加第四族可选键**（PROPOSAL §3.3 第 1 项列了它，但 §2 第 1 行的枚举没有）。现文 `:22-28` 逐字列了 `targets` / `active_target` / `receipts` 三族及其落盘条件，本包必须追加 `preset_points`（「仅当存在预置分值覆盖时落盘」）。它是这个文件里**唯一**描述 state 形状的地方，漏改会让下一个人从模块头读不到覆盖键的存在。

## 12.4 §4.1 与 §4.2 的矛盾裁定：`points_device_ui.acceptance.c:925`

planner 在核 census 时发现 **`:925` 同时出现在 §4.1 C 类（改）与 §4.2 C16（不动）两表、处置相反**。裁定 = **C16 管辖，判「不动」**，且依据比「§4.2 优于 §4.1」更硬：

- **FROZEN 上游自己已点名 carve-out**。`delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` §3.2 C 类处置栏（pin `sha1:c8762107dd140f2a`）逐字：「纯负余额夹具（如 `points_device_ui.acceptance.c:925/973/986` 的 −40 余额）与出厂默认无关，**可不动但须核注记**」。即矛盾不是两个平级判断打架，而是 **§4.1 的表在转写时丢掉了冻结源自己的逐行 carve-out**——判「不动」= 把派生制品校正回冻结源，落在 `planner.md` Step 1f「发现漂移在 finalize 权内修正并记 notes」的正中，**裁量余地为零**。
- **逐行实读确认五行均非契约示例镜像**：`:925` 与 `:973` 是 `k2p_make_home(-40, 40, 1)`，`:926` 只断四态分类枚举 `K2P_HOME_STATE_NEGATIVE`（两个数值都不被断言），`:973` 段断 `pg.pos==0`/`pg.solid_len==0` 的钳位画法；`:986` 断的是 **frame 只读纪律**（钳位不得改写权威帧），`−40` 是任意负值、换任何负数判据等价；`:1153`/`:1154` 的事由是「今天扫地」**不是「兑换游乐场」**、`−45→−40` 是任意负余额链。**本文件唯一要改的行 = `:1316`**（`k2p_ledger_add_item(&lg,"pt_a",-40,"兑换游乐场",63,23)` 配 `:1315` 的 revision 12 / balance 23，与已 landed 的契约 §1.3⑧ 示例逐字同形 → 改 `-100, "兑换游乐场", 123, 23`）。
- **不动的技术依据三条**：① `kidpal_points_scale_x` 只按比例换算，40 与 100 同样合法；② `:919`/`:959` 是 `k2p_make_home(55,40,1)` 的 overshoot 用例（`:963` 断 `pg.pos==55`、`:966` 断 `pg.solid_len==55`、`:968` 断 `pg.overshoot==1`），target 改 100 后 `55 < 100` → `overshoot` 必为 0 → **断言翻红，等于本包自己改掉 S-F6.1 AC2「超目标只是线上位置关系、页面结构不变」的判据**；③ 出厂默认漂移由 `reward_goal_config.acceptance.c` 的 **K4G-H4（`:455-462`，同时断 `parse==0` / `target_name=="游乐场"` / `target_points==100` / `target_asset=="sc-wheel"`）专职承载**，是固件 host 面唯一的出厂默认镜像，覆盖无缺口。
- **故不需要、也不应该在 `points_device_ui` 加补偿性断言**：固件 host 面的镜像是自包含字符串常量（`:459` 断的 40 与 `:450` 写的 40 自洽 → 无论 `points.py` 怎么改都恒绿），其价值是**声明面同步**而非跨面一致性检查，再加一份覆盖度净增为零；且那会制造**固件面第二份出厂默认镜像** = 把 ADR-020 本要消除的「双字面必然漂移」缺陷类复制到固件面。**真正的机械锚在 server 面**（`spike_units:288` 的 `assertEqual(points.DEFAULT_TARGET["points"], 40)` → 100，是本包红基线最直接的单点红；加 `ledger_core:261-275` 的三个 `*_FROZEN` 常量）。
- **可选加分项（纯 additive、零断言改动）**：把「刻意不动」的理由写成 **in-file 注释**落在 `k2p_make_home` 定义处（`:814` 上方）或 TEST 1 头部，2–3 行即可。理由 = review-packet 是事后制品，而下一个困惑的读者站在 `.c` 文件里；该文件属 acceptance-author 可写面且无 REVISION LOG 节，故 in-file 注释是它唯一能落地的**就地**载体。**强制最低要求仍是 review-packet 记一节。**
- **不升级 `agent-escalation`**：① 裁定方向就是 FROZEN 上游自己的文本，human 触点① 授权的是「按 §4 逐条列名的范围改」，收缩到上游 carve-out 之内不触授权边界；② `ambiguous-acceptance` 的语义是「验收语义无法确定」，而读了 PROPOSAL §3.2 C 类就完全可确定，升级等于请 human 重裁一件冻结源已裁过的事；③ 净行数下降、文件集不变、契约不触、验收语义方向不改。

## 12.5 由本节产生的记账订正（`plan.md` 既有节正文不改，订正落此 + `taskpackage.json`）

| # | 原文位置 | 原述 | 订正（实跑取证） |
|---|---|---|---|
| 1 | §9 PPC-E8 + §11 末段 ① | `changes-index.mjs --upsert 261124-preset-points-config` | **不得用 `--upsert`**：该旗标走 `upsertArchRow(laneIndexPath('review'))` 且 `checkArchDirNaming` 要求 id 含 `gov-review`/`arch-review` token，对本包 id **实跑报 `ok:false`「naming: delivery/review/261124-preset-points-config 缺写槽 token」**。dev/intake lane 用**裸全量重建** `node .claude/scripts/changes-index.mjs`（一次写 dev/review/intake 三条 lane，脚本 `:620-622`），已实证**幂等**（重跑零 diff）。 |
| 2 | §9 PPC-E8 + §11 末段 ① | 「实读确认 `delivery/taskpackages/INDEX.md` 现无本包行」 | 已陈旧：triage 落盘期 `a1856940` 跑过全量重建，**`INDEX.md:15` 本包行在位**（status `open`）。 |
| 3 | §9 PPC-E8 + §11 末段 ② | spine `anchors.imp` 待主线程回填 | 已完成（`a1856940`）；`delivery/intake/INDEX.md:15` 显示 `req+arch+contract+imp \| in-flight \| 4/4`。**`status` 由 `in-flight` 推 `closed` 归 merged + live 收口三项齐备之后的主线程，不在本 Pod 内**（planner 的 scope-map allow 不覆盖 `delivery/intake/**`）。 |
| 4 | §9 PPC-E8 / PPC-E5 | 「`redeem_points` 与 `_cmd_redeem` 函数体零改动」（并按 `:600-667` / `:1276-1291` 行号列名） | 判据改按**函数体归属**判——「两个函数体内**无任何 diff hunk 的改动行**」。本包在其上方插入新函数后**行号必然漂移**，按行号判会产假红。 |
| 5 | §4.1 C 类 / §4.2 C14、C16、C17 | C 类 21 行（`points_spike` 9 / `points_device_ui` 6 / `reward_goal_config` 6）；C16 十处调用含 `:946` | **C 类实际改动面 20 行、逐文件双向变动**：`points_spike` 9→**12**（补漏计 `:616`/`:636`/`:787`，均 `balance_before` 63→123）、`points_device_ui` 6→**1**（仅 `:1316`）、`reward_goal_config` 6→**7**（补 C17 已点出的 `:460`），净 21→20。**C16 的调用集订正**为 `{903,910,916,919,925,932,936,959,973,991}`（grep 实跑）——原文把 `:946` 当成调用、漏了 `:973`；`:946` 是配对断言 `TEST_ASSERT_EQUAL_INT_MESSAGE(40, pg.target_points, …)`，同样不动。**「刻意不动」登记面共 15 行** = `{414,903,910,916,919,925,932,936,946,959,973,986,991,1153,1154}`。 |
| 6 | §9 PPC-E3 / §3.1 | 外部消费点 20 处 | 外部 **22** 处 / 合计 **28** 处（见 §12.3 第 1 条）。 |
| 7 | §11 第 3 条 | `_build_points_ctx_summary`（`front_app.py:917`） | 实为 **`:918-946`**（差一行）。`brief-inputs` 按 symbol 解析、不按行号，故 `warning=0` 不受影响（实跑确认）。 |

**申报口径（防被读成「实际改动超出 human 授权」）**：human 触点① 的 evidence 逐字引了「C 类 21 行」，故 divergence 记录必须**同时给出双向变动与净数**（21 → 20，组成 9→12 / 6→1 / 6→7）并写明两处校正各自的上游依据（收缩依据 = PROPOSAL §3.2 C 类处置栏原文；扩张依据 = C14 簇自陈处置「123→23」+ 契约 §1.3⑦⑧ 现文实测 `balance_before: 123` 在 `:184`/`:211`）。**授权是上界不是下界**；且 PPC-E4 的判据是「三类逐行有**处置**」，而「刻意不动 + 显式记录」正是 C16 自己确立的合法处置形态。落点 = `taskpackage.json` `notes` 第 13 节 + acceptance-author 派单 + integrator 的 review-packet / docs-delta。

## 12.6 本节未改变的东西（边界自守）

未建议本包实施 ADR-021/ADR-022 任何内容；未建议扩范围去「顺手对齐新 spec」；未裁验收语义方向（PPC-A/B/C/D 的细化仍归 acceptance-author + planner Step 8b）；未改 `origin` 字段；`changeManifest` 17 件与 §5.1 的行级交错边界**原样有效**（architect 逐条实读 W1 独占行现文，确认语义归属**无重叠**，并确认「`redeem_points` 函数体零改动」这条判据**可满足、不需要任何别扭写法**——合并位在 `_all_targets:306-308`、在 `redeem_points:600-661` 之外，门禁值经 `:623` 的 `_resolve_active(full)` 自动跟随覆盖，故 `:624-628` 的目标门语义完整保留且自动联动，正是 §4.2 的 17 簇换代要保住的东西）。
