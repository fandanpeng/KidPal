---
id: ARQ-260907-contract-1-5-strip-wording
title: 契约 §1.5「display 切分」职责措辞与实况存在精度差：物理摘取在引擎部署副本，契约只写了网关职责
domain: tech
status: closed
severity: COULD
owner: 主线程（已随契约批结项）
trigger: 下次契约门（触及 interface-contract.md 的任何批次顺带校准）
opened: 2026-09-07
closed: 2026-12-12
closedBy: "261212-arch-review-contract-wording-calibration（tech-debt-reduction W4 项 14）"
paths: []
source: "260907-g-relay-fix（review-packet Findings #4 + taskpackage decisionCoverage contract-§1.5 注记，2026-09-07）"
---

**证据**（260907-g-relay-fix 收口，2026-09-07）：契约 §1.5 写「display 切分与机械校验是网关（front）职责」；human 批准的方案 A（pod-events `engine-patch-approval`）落地后，fence 的**物理摘取**（流式状态机剥离）实际落在引擎部署副本（`server/deploy/engine-patch/connection.py` + `kidpal_display_strip.py`），front 是**校验/下发唯一权威**（display_schema V27 + kidpal/display relay + 回执消费）且保留单帧纵深防御 strip——职责语义不冲突（front 职责履行未被削弱），但「切分」一词的执行位与契约字面不符。**影响面**：仅措辞精度，无行为漂移；将来按契约字面重实现或评审的会话会误判「引擎侧剥离属越权」。**处理**：本包不改契约（契约门纪律），下次契约门把 §1.5 措辞校准为「机械校验与下发唯一权威在网关；物理剥离执行位可为引擎侧（经批准的部署形态），front 保留纵深防御」。**riskTier: low**。owner=architect（契约门）。

**trigger 触发留痕（2026-10-12 integrator）**：契约批 261011-p1-home-v5-rework（CDQ-261011-p1-home-v5-rework）触及 interface-contract.md，本条 trigger 字面触发；但该批 CCP 四触点（preview 数组化 + 示例值 + seam 签名 + 变更记录行）**不含 §1.5 校准**，human 契约门批准范围不含本条处置内容——不扩批、不就地改契约，本条维持 deferred，校准顺延至下次含 §1.5 触点的契约门。

**闭账（2026-12-12，主线程，tech-debt-reduction W4 项 14）**：human 2026-12-12「启动 W4」立项后单独起了契约批 `261212-arch-review-contract-wording-calibration`（`/arch-change` 主路径，自 2026-10-15 批起契约变更无人类签字门）。契约 §1.5 第 3 条开头的切分职责表述已按本条写明的校准口径改写：display 块的物理剥离由引擎部署副本的流式状态机完成，剥离出的块经引擎内部旁路消息送到网关；机械校验与下发的唯一权威在网关，网关在文本流路径上另保留一层正则剥离作纵深防御。第 3 条其余内容逐字未动。architect-reviewer 两轮评审均 GREEN（本条改动的四分类 = `SPEC_CONTRACT_DRIFT`），landing-verifier 独立核验 PASS，前置升级闸 PASS，合并本地 main 提交 `172e956b`。同批顺带校准了两处没有独立账本条目的契约文字：§2.2 学校课程表示例由 6 节补到 7 节（四分类 = `CONTRACT_CHANGE_REQUIRED`），§四 Opus 二进制帧行按协议版本 1 的现行形态改写（四分类 = `ACCOMPANIES_SPEC_CHANGE`，措辞不涉及版本值的来源，与并行的固件包 `261212-ws-protocol-version-pin` 不冲突）。
