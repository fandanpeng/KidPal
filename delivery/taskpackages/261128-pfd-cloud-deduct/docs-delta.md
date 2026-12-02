# docs-delta.md — 261128-pfd-cloud-deduct（W1）

> 收口结论：**`docsSyncRequired = false` 成立，`docs/**` 零 diff（机械核见下），零 spec 语义漂移**。本包只兑现实现与 prompt 承载，不改 spec / 契约 / ADR。本文件记 docs-sync 面核实、三面锚对账结论、PDC-E1 部署面对账结论与部署窗口待办。承重人类判断 prose 见同目录 `review-packet.md`。

## 1. `docsSyncRequired = false` 核实

- **机械核**：`git diff --name-only c4a21d50..HEAD -- docs/` = 空（本包 base ref = `c4a21d50`，非 main——本树领先 main 多个未合并批次）。
- 本包从不写 `docs/requirements.md` / `docs/architecture.md` / `docs/contracts/**` / `docs/decisions/ADR.md` / `docs/ui/**` / `docs/glossary.md`。
- **三面 canonical 均已冻结 landed、本包只兑现实现**：requirements v1.73 frozen（`780f8973`）；architecture + 契约随架构批 landed（`7e27fc63` / tree `982ee968`，landing-verifier PASS，pre-merge-escalation-gate 实测 PASS，收口 `51fa7c57`）；ADR-021（目标与门禁解绑、`redeem_points` 退役）+ ADR-022（扣分确认环）已入档。契约 §1.3⑨（points_confirm 下行）、§1.4（redeem 行删、deduct 行增）、§1.5.3（白名单 9→10）+ §1.5 第 7 条（结构化拒绝回执）、§四（kidpal_points_confirm 上行）均已 frozen。
- **本包唯一 docs 侧动作 = 冻结验收件的 REVISION LOG append**（`server/acceptance/test_points_e2e_spike.acceptance.py` 的 REVISION LOG 节 append D-14 授权反转记录，带 Reason 与三载体指针），属**包内冻结验收证据**、不是 spec 同步。

## 2. 三面 spec 锚 ↔ 本包实现对账

| spec 锚 | 内容 | 本包实现兑现 | 结论 |
|---|---|---|---|
| `docs/requirements.md` v1.73 · S-F6.3 AC1/AC3/AC4/AC5/AC6 | 设备语音记账与扣分、三护栏、确认环、拒绝沿可见、短窗去重、断网边界 | `points.py` 三护栏（单笔 ≤ 余额 / 事由必填 / 永不扣成负）+ front 确认环云端半 + 四条拒绝沿语音注入 + 短窗语义去重 + 无腿/注入失败降级留痕 | 一致（PDC-A1/B1–B8、C1–C3） |
| S-F6.2 AC4 | 负余额只出现在删除重算路径半 | `deduct_points` 单笔 ≤ 当前余额护栏保证扣分路径恒 ≥ 0；删除重算路径零改动 | 一致（PDC-C4） |
| S-F6.4 AC1/AC2/AC4 | QQ 侧记账同构、被动可查、一次性可判 | QQ 侧 deduct 同开、单行 key=value 回执、歧义/越界/缺事由一次性文本报错不追问、不调 ask_user、不走确认环 | 一致（PDC-C5/C6/C7、D-11） |
| `docs/requirements.md` NFR-PERF-4 / NFR-OFF-1 | 记账反馈时延第一段软时延 / 离线边界 | wire 帧与 pending 超时记数为 W2 可消费交付物；离线无腿降级留痕不阻断拦截消费 | 一致（PDC-B5；软时延定数归 W2 真机轮） |
| `docs/architecture.md` §5.1.2 | points.py 执行器 + 结构化拒绝回执 | `deduct_points` 三护栏、结构化拒绝（reason code + 可播报数值，执行器单源，front 只装配话术） | 一致（PDC-A1/B8） |
| `docs/architecture.md` §5.2 | front 确认环 / per-connection pending | pending 按连接持有、不落盘、跨连接不恢复、timeout_sec 超时丢弃不落账 | 一致（PDC-B1/B2/B3、D-12） |
| `docs/architecture.md` §6.5 第 4 条 | timeout_sec 行为策略（缺省示意 10 秒） | front pending 巡检按该值丢弃；本包只提供 pending 侧可观测记数，真机定数归 W2 | 一致（D-08/D-09） |
| `docs/contracts/interface-contract.md` §1.3⑨ · §1.4 · §1.5 · §四 | points_confirm 下行 / deduct 行 / 白名单 9→10 与来源门禁 / kidpal_points_confirm 上行 | `display_schema` VALID_VIEWS 9→10 + POINTS_SOURCE_GATED_VIEWS 加 points_confirm + _points_floor 第三分支；`deduct_points` 执行器；front pending/下发/回执消费；redeem_points 移出 GATEWAY_DECISION 并显式拒绝一版 | 一致（PDC-B6/B7、D-04/D-14） |
| `docs/decisions/ADR.md` ADR-020 / ADR-021 / ADR-022 | 预置目标保留 / 目标与门禁解绑 + redeem 退役 / 确认环 | target 全族零改动（D-16 负向 scope 零命中）；redeem 退役 + deduct 建；确认环云端半 | 一致（负向 scope 见 review-packet §负向 scope） |

**结论：spec 母版与本包实现零漂移、无回写义务。** 本包实现全部落在已 frozen 的 spec/契约语义之内，是「spec 超前于 code」漂移窗口（261128 架构批先落地）的闭合侧，不产生新的 spec 变更。

## 3. PDC-E1 部署面对账结论（exitCriteria 第一条）

- **结论 = (b) 镜像一致 → 模型遵循度不足**。采集时点 `763890e4`（严格早于任何仓内 prompt 编辑，HEAD prompt 文件仍为 261124 收口后形态）。三份 prompt 面 live 对应件行尾归一 md5「仓内 vs live」**逐字节全等**（AGENTS.md `9f284ca9…` / workspace-main AGENTS.md `74493c1e…` / write SKILL `3c7cd6f8…` / answer SKILL `2cf4cb13…` 四件全等）+ live 实读摘录在案（详见 `deploy-evidence.md` §1）。
- 故缺陷2（模型预宣结果 / 通道口径错话）的根因**不在部署漂移**，而在 prompt 措辞与判据边界——本包的 prompt 五面语义换向 + 禁令句强化（AGENTS.md「也不得代替设备宣布确认结果」+ answer skill 删「兑换键」错话）是正解。**md5 相等只证部署保真、不证语义正确**（F-02/F-03 实证），故 md5 核验、token 清零、语义断言三者并列、不互相替代。

## 4. 部署窗口待办（出 Pod，归主线程 / 发布通道，本 Pod 不部署）

- 部署动作、ECS 铺放、`points.py` + 五份声明面（AGENTS.md / workspace-main AGENTS.md / write SKILL / answer SKILL + manifest.yaml 自体为核验清单不部署）全量 md5 复核，**归主线程在 W2 收口前安排**（`launch-card.md` 合并与发布边界；本 Pod 不得自行部署 ECS）。
- 部署序 = **先烧固件（W2）→ 后部署云端（W1）→ prompt 五面与云端同窗铺放并 md5 核验**（D-13 / arch §5.3.3 `:283`，强推荐）；F_old+S_new（云端先部署）中间态是缺陷1 翻版，由部署序排除。
- live 行为取证与真实 QQ 四条 PASS 归 W2 收口轮与发布通道；本包 `deviceOutcome` 声明 false（纯云端包、固件生产面零 diff、不烧板）。

## 5. ADR

- `adrRequired = false`：ADR-021 / ADR-022 已随架构批 landed，ADR-020 按先例补注记；本包不产新架构决策，无需归档新 ADR。

## 6. 结论

`docsSyncRequired=false` 成立：零 spec / 契约 / ADR 文件 diff；三面 canonical 已冻结 landed；本包实现全部兑现已 frozen 语义。pod 内 docs-sync 义务 = 本文件；其余（live 部署窗口 md5 复核、spine status 推进）出 Pod 后由主线程落。