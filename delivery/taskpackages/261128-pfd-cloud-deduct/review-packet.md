# Review Packet — 261128-pfd-cloud-deduct（W1）

> 产物方 = integrator（Step 4 范围圈定 + final r2 终验 + Step 8 closeout）。合并门 = `supervisor-verdict-gate.mjs`（planner invoke），riskTier = **high**（预期升级 human，属单向守卫正常行为）。本 Pod **未执行 merge、未 push、未跑 supervisor 门、未部署 ECS**。
> 承重人类判断 prose = 本文件；docs-sync 面结论见同目录 `docs-delta.md`；承重机器件 = `verifier-evidence/rounds/r2.json`（`ok:true`）；merge gate 读 `supervisor-verdict.json`（Step 12，由 supervisor 闸写，不在本文件）。

## Change Size

- **包级 base ref = `c4a21d50`**（launch 卡记录；`base/261128-points-freeform-deduct` 同指）。以下全部用此 ref，不用 main。
- **实现面 diff（`git diff --name-only c4a21d50..HEAD -- server/`）= 20 件**，与正式 `changeManifest`（20 件，含 1g 扩单 `workspace-main/AGENTS.md`）**逐件完全相等、零新增零删除 —— 差集 = ∅**。
- `git diff --name-only c4a21d50..HEAD -- firmware/` = **空**（固件生产面零改动，不进设备镜像、不烧板）；`-- docs/` = **空**。
- Net diff（实现面，server）：**+2198 / −416**（20 files）。大头 = 新冻结验收件 `test_points_deduct_confirm.acceptance.py` +1136，`front_app.py` +316/−40，`points.py` +107/−49，`display_schema.py` +51/−15；冻结验收换代分散在 e2e_spike/ledger_core/qq/reward_goal/session_end/device_ui/record_dialogue；units 四件改动小。
- Scope：纯 `server/**` 单面（生产面 3 件 = points.py / front/front_app.py / display_schema.py；prompt/部署声明面 5 件；测试面 11 件 + 新验收件 1 件）。`firmware/**` 零 diff。
- **test-scope 圈定清单落盘路径**（final 相位范围锚）：`delivery/taskpackages/261128-pfd-cloud-deduct/test-scope-final.txt`（**51 条 = 38 件 server 验收 + 13 件 server units**）。合成源 = `detect_changes(project=C-AI-KidPal-pod-m2, since=c4a21d50, direction=both, depth=2)` = 41 changed_files / 250 seed_symbols / impacted_total 197（impacted_modules server/gateway 120 / server/acceptance 45 / server/tests 19 / firmware/main 4）∪ acceptanceTestsFile(8) ∪ impactedTestsSeed(17) ∪ 共享 seam（front_app 是 WS 中枢，被 25+ 验收件与 6 件 unit import/加载）∪ 安全余量（5 份 prompt 载体的 6+ 静态语义/冻结锚验收件）。**per-Pod 图索引可用，正常圈定（未降级）**；firmware 面零 diff 故不入清单（可编译性由 firmware-build 闸真编译单独证）。

## Verification Evidence

- **final round r2（integrator 实跑，bearing）**：`VERIFY_FW_BUILD_REQUIRED=1 node .claude/hooks/verify.mjs --evidence-mode=round --phase=final --scope-file …test-scope-final.txt --change-id 261128-pfd-cloud-deduct --round 2 --invocation-id b1617597-3867-41d2-af44-41933c5627b1` → **`observedGateExit=0`，末行 `{"ok":true,"phase":"final","round":2,"evidenceRef":"…/verifier-evidence/rounds/r2.json","observedGateExit":0}`**。10 闸全 PASS：
  - 结构/治理/安全闸（8）：taskpackage-required（ok）/ change-manifest（manifestSize 20，reconciledFaceCount 0）/ firmware-build（真编译 build-pass，xiaozhi.bin 生成）/ contract-lint（仅一条既有断链 warning，非本包）/ acceptance-coverage（16 个 acceptance 全覆盖，suiteGates=PDC-C1..C7）/ mutation-check（functional 9 = PDC-A1、B1–B8，suiteGates 7，零 warnings）/ docs-sync（docsSyncRequired=false）/ security（securityReviewRequired=false）。
  - 功能闸（2，scope 圈定）：**unit = 834 passed / 9 deselected / 137 subtests passed / 0 failed**（scope 交集 51 文件，66.5s）；**acceptance = 527 passed / 9 deselected / 43 subtests passed / 0 failed**（38 验收件，60.6s）。
- **scoped round r1（verifier，承重前轮）**：`observedGateExit=0`，`verifier-evidence/rounds/r1.json` `ok:true`（8 闸，scoped 相位）。
- **verifier-evidence-check（机械复核 final r2）**：`node .claude/scripts/verifier-evidence-check.mjs --change-id 261128-pfd-cloud-deduct --phase final --round 2 --invocation-id b1617597-…` → `{"ok":true,…, "factOk":true,"observedGateExit":0}`，exit 0。**factOk=true → 进入 closeout。**
- **taskpackage-required**：final r2 闸 PASS（ok:true，无 missing/coverageErrors）；closeout-check 内程序化调同一承重闸单源，PASS。
- **mutation-check**：`ok:true` / functional 9（PDC-A1、B1–B8，每条 turnedRed=True / restoredGreen=True，见 `mutation-evidence.md`）/ suiteGates 7（PDC-C1..C7，按 M-4「套件级条目 mutation 语义不适用」豁免）/ structural=[] / warnings=[]。
- **closeout-check（integrator 授权写路径）**：`node .claude/scripts/closeout-check.mjs --update-index` **exit 0**（本文与 docs-delta.md 落盘后运行；`ok:true`，requiredFiles = docs-delta.md / review-packet.md 齐，pod-retro.md 缺为 warn advisory〔planner 门前写〕，pod-events 在场）。
- **全量 server 对照（reference，非 final 闸）**：unit 闸 scope 圈定为全 server 面，故 834 passed 即全量 `server/acceptance + server/tests` 的实测（与 builder 复原后全量 834 passed 逐字一致）→ **零新增红**。

## demo 对账行（roadmap ③ 定证据形态逐类）

| roadmap ③ 证据形态 | 证据路径 | 与效果段一致性结论 |
|---|---|---|
| server pytest：三护栏 / 两类幂等 / 四条拒绝沿 / live-shape 读取冒烟 / QQ CLI 回执 | `server/acceptance/test_points_deduct_confirm.acceptance.py`（PDC-A1、B4、B8 + PDC-A4 live-shape）+ `server/tests/test_points_{spike,cli,ledger,goal}_units.py` | 一致：final r2 unit 834 passed / acceptance 527 passed，0 failed；三护栏、幂等（command_id 重放 + 短窗去重）、四条拒绝沿（缺事由/超余额/畸形意图/超时）逐条有断言 |
| 假设备 WS 夹具驱动确认环云端半（`_engine_to_device` 先例） | `server/acceptance/test_points_deduct_confirm.acceptance.py`（PDC-B1/B2/B3）+ `test_points_e2e_spike.acceptance.py` 假设备夹具 | 一致：pending 建→下发 points_confirm→消费 kidpal_points_confirm→落账+推 points_home；跨连接不恢复、超时丢弃不落账，均有断言。**L0 backend slice，不声称任何孩子可见结果**（F-08） |
| 缺陷2 部署面对账证据（三面 md5 仓内 vs live + 实读摘录 + 二择一结论） | `deploy-evidence.md` §1（四件 md5 全等 + live 实读 + 结论 (b) 镜像一致/遵循度不足） | 一致：对账采集严格早于 prompt 编辑，根因定性为措辞/判据边界，支撑本包 prompt 语义换向正解 |
| 逐行 A/B/C census 产物（两轴并集、排除假阳性轴「兑现」） | `census-redeem.md`（330/24 文件，W1 312/18；A≈124 / B≈67 / C≈102 / 留≈19；含补盲轴与 manifest 扩单归因） | 一致：census 是**引用面规模**不是退役/改动规模；历史名目（兑换游乐场/兑换铅笔）与 append-only 记录为合法保留项 |
| 冻结验收处置证据（两条授权反转 diff + REVISION LOG append + 五条 additive 守卫全绿） | `test_points_e2e_spike.acceptance.py` REVISION LOG `2026-12-02` append（白名单 9→10 + 换代，含 Reason 与三载体指针）+ `test_points_spike_units.py::test_whitelist_is_additive_ten`（`len(ds.VALID_VIEWS)==10`） | 一致：D-14 v1.1 两条 + C-1/C-2/C-4 + D-14 v1.2 C-5 全部落地；final r2 全绿 |
| prompt 五面机械清零与语义断言实跑 | `grep -rn "redeem" server/deploy/` = **0**；补盲轴 `兑(?!换/现)` = **0**（6 行「兑换」均为合法名目例）；answer skill 门禁式口径（够不够兑换/攒够才换/兑换键）**0 命中**；语义断言 `test_pdc_e7_answer_skill_semantic_reversal` | 一致：token 清零 + 语义换向并列验证；`manifest.yaml` note 子命令枚举与 `_CLI_COMMANDS` 对齐（仓内一致性核，非 md5） |

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| —— | （无 `minimal:` 简化标记） | —— | no-trigger |

> 本包无 `minimal:` 标记。`redeem_points` 的「一个版本显式拒绝」是**契约/ADR 要求的过渡态**（下行注册表仍含 redeem_points、消费时显式拒绝），不是简化债务；登记为跨包残留（见下 Residual Risk）。

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | maintainability / lifecycle | `front_app.py:1315-1324` 保留对 `control/redeem_points` 的「一个版本显式拒绝」分支（`_POINTS_CONTROL_ACTIONS` 仍含 `redeem_points`）。这是 ADR-021 决策② / 契约 §1.4 表后段要求的过渡态（不静默、不当 deduct 执行、不进确认环），但若无移除时点会永久残留。本包已把移除条件登记进 `taskpackage.crossPackageBehaviors`「一个版本显式拒绝的移除时点」。 | changed-code hunk `front_app.py:1315-1324` + 生命周期/死代码透镜（该分支由 PDC-B7 断言看守，非无主代码，故不能就地删）。 | 无（document-only）。下一个固件批顺带摘除该分支与 `_POINTS_CONTROL_ACTIONS` 的 `redeem_points` 成员；摘除前须同步更新 PDC-B7 与契约 §1.4 表后段。 |

> **无 BLOCKING / 无 SHOULD finding；无 hard-violation finding**（无契约/spec 漂移、无负向 scope 越界、无越界实现 W2 工作）。结构闸 PASS/FAIL 不复述为 finding（归 verifier evidence）。

## Five-Axis Review

1. **Correctness**：兑现 S-F6.3 AC1/AC3/AC4/AC5/AC6、S-F6.2 AC4、S-F6.4 AC1/AC2/AC4、NFR-PERF-4、NFR-OFF-1 的云端半。三护栏（单笔 ≤ 余额 / 事由必填 / 永不扣成负）在执行器单源；确认环 per-connection pending、不落盘、跨连接不恢复、超时丢弃不落账；四条拒绝沿各有独立断言（含真实余额可播报数值、执行器单源、front 只装配话术）。9 条 A/B 组 id 各有一条真实变异证据（见 `mutation-evidence.md`，全 turnedRed/restored）。
2. **Test quality**：断言验真实行为（state.json 字节不变、零 points_home/points_confirm 帧、分录条数、回执键集/形状、注入次数），非「没报错就算过」。变异证据 9 条敏感回填（删余额护栏、不下发确认帧、跨连接共享 pending、超时当确认、拒绝静默、无腿外抛、floor 死路、redeem 落账、裸异常串），逐条转红后复原绿。
3. **Contract/boundary safety**：零 `docs/contracts/**` diff、零 spec diff（docs/** 空）。wire 形状严格照 frozen 契约（points_confirm 五键、kidpal_points_confirm 上行、白名单 9→10、来源门禁）。`SELF_PUSH_EXEMPT_CONTROL_ACTIONS` 零改动（截获执行类仍恒拒）；`GATEWAY_DECISION_CONTROL_ACTIONS` 换成员（redeem_points→deduct_points）。**D-16 负向 scope 零命中**：target 全族（`PRESET_TARGETS` / `DEFAULT_TARGET` / `CUSTOM_TARGET_*` / `_load_full` known_ids 校验 / `_write_state` 稀疏写入 / get/list/set_active_target / points_home target 键）零改动。
4. **Operability/security**：负向写权开放给孩子语音，但事前唯一刹车 = 确认弹窗 + command_id 闭集防伪造 + relay 双路径恒拒防注入 + 模型零写权（front 执行器单 writer，points.py 进程间锁 + tmp+os.replace 原子写 + 回执重放）。无腿/注入失败降级留痕、绝不因说不了话而放行落账或外抛炸连接（PDC-B5）。`securityReviewRequired=false`（security 轴由 frozen 契约 + 既有冻结断言看守）。live 部署与真机/真实 QQ 取证不在本 Pod。
5. **Maintainability/simplicity**：改动局部（points.py / front_app.py / display_schema.py + 声明面 + 验收换代）；`deduct_points` 复用既有单 writer / 幂等 / 原子写机制，未造新机制（ADR-022 明写不凭空造机制）；prompt 语义换向而非 token 删（F-02/F-03：md5 相等不证语义正确，故并列语义断言）。无 yagni/delete/native/shrink 命中。

## Residual Risk

- **accepted residual（ADR-021 决策⑤ / F-12，不得被当缺陷「修掉」）**：孩子可自行把余额扣到 0，且加分侧仍任意金额自报即到账（S-F6.3 AC2 本批不动）；账本完整性依赖事后审计（家长被动可查 + 既有删除更正通道），事前唯一刹车 = 确认弹窗。**不得顺手给加分侧加上限**（那是架构面暗改需求）。
- **Known limitation（L0 backend slice，F-08）**：本包可独立验证但**不可独立交付 / 不得单独 live 部署**。确认环是跨端往返，本包单独 live 时旧固件按 UNKNOWN 拒收 points_confirm、弹窗不出现、front pending 超时不扣分（账本安全 fail-safe）；孩子可见效果由 W2 收口轮一次性呈现。
- **Known limitation（保留过渡态）**：front 对 `redeem_points` 的「一个版本显式拒绝」分支保留（见 Findings NIT），移除时点 = 下一个固件批（登记于 crossPackageBehaviors，防永久残留）。
- **Known limitation（F-07 已机械兜底）**：(a) live-shape 读取冒烟（显式非默认 active_target 的自定义 id + preset-playground 各一份，`_load_full` 仍成功可读，PDC-A4 覆盖）；(b) 缺事由→拒绝+零分录+零 points_home+有语音（PDC-B4 覆盖）。
- **Follow-up recommended**：① 部署窗口（主线程 / 发布通道）：`points.py` + 五份声明面全量 md5 复核，按部署序先烧固件后部署云端；② W2 收口轮：确认环真机 WS 时序第一取证、模型判据边界遵循度取证、超时定数回填 arch §6.5；③ 下一固件批：摘除 redeem_points 显式拒绝分支。
- **Human decision needed**：合并门（riskTier=high → 预期升级 human）；live 部署窗口与 W2 烧板时序安排。
- **decisionCoverage `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**无**（本包 38 条决策的 `landsIn` 全部为 `exitCriteria:*` 或 `package:261128-pfd-device-confirm`，无 `dropped` 条目）。

---

## 本包特有条目（申报义务逐条）

### 1. 未覆盖面申报（对照 acceptance[] 16 条 + contractRefs + roadmap §3 效果段）

acceptance[] 16 条（A/B 组 9 条各有变异证据 + C 组 7 条 suiteGate 映射既有套件回归）**全部有验收断言覆盖，本包实现面无沉默缺口**。以下为「无验收断言 / 未跑的设计性质 + 现状 + 去向」（均为跨端或 live 面，结构性归 W2 / 主线程）：

| # | 未覆盖项 | 现状 | 去向 |
|---|---|---|---|
| ① | 确认环**真机 WS 时序**（设备腿实机型往返：弹窗出现→三手势→落账/超时的端到端时序） | 🟡 未做（本包以假设备 WS 夹具覆盖云端半，不声称孩子可见结果） | 归 **W2 261128-pfd-device-confirm 真机轮第一取证项**（消费端可观测、不接受生产者自证） |
| ② | 模型**判据边界遵循度**（模型真按薄意图纪律产 deduct、不预宣结果、口头不报「兑换键」） | 🟡 无机械闸（只能静态断言 prompt 文本；运行时行为无断言） | prompt 纪律承载（AGENTS.md 禁令句 + answer/write SKILL 语义换向）；**W2 真机轮取证**三句式实际 action |
| ③ | 真实 **QQ** 扣分取证 + **live 部署**面 | 未做（本 Pod 不部署 ECS、不接真实 QQ） | 归**主线程 / 发布通道**收口（W1 部署窗口 + W2 收口轮） |
| ④ | front 对 `redeem_points` 的**显式拒绝保留一个版本** | 已落地（PDC-B7 看守）；**移除时点未到** | 移除时点 = **下一个固件批**顺带摘除（crossPackageBehaviors 登记） |

- 除上述四条（均为跨端/live 面、owner 明确）外，**无其他设计面缺口 = none**。

### 2. 回滚路径

- 合并走 merge-driver `--no-ff`（可回滚：revert 本包 merge commit 即整体回退），**无 state 迁移**（`points/state.json` 形状零变化：无新键、无退役键、`deduct` 分录与既有分录同六键 `ENTRY_KEYS`），无数据删除（删的是 `redeem_points` 代码路径，非数据；历史 `reason="兑换"` 分录原样保留可读可渲染）。
- 回滚不涉及 live：本包合并 ≠ 部署；未部署前回滚只回代码。

### 3. 冻结验收授权链指针

- **D-14 v1.1 两条基数反转（9→10）**：① `test_points_e2e_spike.acceptance.py` 的 `len(set(views))==9→10`（`test_k0pts_a3`）；② `test_points_spike_units.py::test_whitelist_is_additive_nine→ten`（`len(ds.VALID_VIEWS)==10`）。
- **C-1 / C-2 / C-4（拆包期交叉扫描同型对撞，经 D-14 同型授权）**：C-1 `test_points_e2e_spike.acceptance.py` AGENTS.md 正锚 `redeem_points→deduct_points`；C-2 `test_qq_points_channel.acceptance.py:782` `redeem 子命令→deduct 子命令`；C-4 `test_session_end_intent.acceptance.py:90` `POINTS_ACTIONS = (add_points, deduct_points)`。
- **D-14 v1.2 C-5（1g 新查，human 2026-12-02 同型授权，pod-events `8bf5d4be-…`）**：`test_points_spike_units.py:531-535` GATEWAY_DECISION 集合成员换 `(add_points, deduct_points)`。
- **D-15 census 处置**：`census-redeem.md`（A/B/C/留四类逐行，两轴 + 补盲轴，排除假阳性轴「兑现」）。
- **REVISION LOG append 位置**：`server/acceptance/test_points_e2e_spike.acceptance.py` REVISION LOG 节 `2026-12-02` 条目（append，不改写既有条目；含 Reason + 三载体指针 = 契约 + PROPOSAL D-14 + 本包）。

### UI design-review 证据

`none`——`uiuxRequired=false` / `uiuxLevel=0` / `designRefs=[]` / `sharedUiRefs=[]`（纯云端包，无 UI 面）。不产出 viewport/a11y/design-drift 证据。

### 设备轮证据（deviceOutcome）

`none`——`deviceOutcome` 申报 `userVisible:false`（纯云端包，changeManifest 全在 `server/**`，`firmware/**` 零 diff，不产固件 binary、不烧板）。真机取证归 W2 261128-pfd-device-confirm 收口轮。

### ADR

`adrRequired=false`，本包不产新架构决策（ADR-021/ADR-022 已随架构批 landed）。

### 集成执行回报（merge-chain）

`none`——本 Pod 未触发 merge-driver 冲突消解（Merge-Chain Execution 条件未命中）；integrator 未 rebase/merge、未 push、未合并主干、未跑 supervisor 门。

### 里程碑

见 `delivery/milestones/milestones.jsonl` M9-state 变更与 `delivery/milestones/STATUS.md` 重生成结论（本包 = M9 首刀，`state: planning → in_delivery`）。