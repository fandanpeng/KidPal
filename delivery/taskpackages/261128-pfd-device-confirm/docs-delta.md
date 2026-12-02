# docs-delta.md — 261128-pfd-device-confirm（W2）

> 收口结论：**`docsSyncRequired = false` 成立，`docs/`、`server/`、`docs/contracts/` 三面零 diff（机械核见下），零 spec 语义漂移**。本包只兑现固件实现与冻结验收，不改 spec / 契约 / ADR。本文件记 docs-sync 面核实与三面锚对账结论；承重人类判断 prose 见同目录 `review-packet.md`。本包 changeId = `261128-pfd-device-confirm`。

## 1. `docsSyncRequired = false` 核实

- **机械核（包级 base ref = `b4112a68`，非 main）**：
  - `git diff --name-only b4112a68..HEAD -- docs/` = 空。
  - `git diff --name-only b4112a68..HEAD -- docs/contracts/` = 空（契约面恒只读，本包零写权）。
  - `git diff --name-only b4112a68..HEAD -- server/` = 空（F-09：本包不写 `server/**` 任何文件）。
- 本包从不写 `docs/requirements.md` / `docs/architecture.md` / `docs/contracts/**` / `docs/decisions/ADR.md` / `docs/ui/**` / `docs/glossary.md`。
- `docs-sync` 闸实测：`docsSyncRequired=false`，理由 = 确认环的 wire（契约 §1.3⑨ / §四）、键位矩阵（requirements :144）、线框（:647 / :681 WF-F6-03）、覆盖层同族口径（arch §5.5.4 :339）与 pending 易失性（arch §5.4 :300）均已 frozen/landed；本包只兑现固件实现与验收。V9 指针不升版、不出图（human q11=(b) 豁免，依据列已载入 requirements §9 v1.73 行）。

## 2. 三面 spec 锚 ↔ 本包实现对账

| spec 锚 | 内容 | 本包实现兑现 | 结论 |
|---|---|---|---|
| `docs/contracts/interface-contract.md` §1.3⑨ | points_confirm 下行五键（command_id 字符串 / points 正整数 / reason 非空 / balance_after 整数且非负 / timeout_sec 正整数），restore 键出现即拒 | `kidpal_points_confirm_parse` fail-closed（五键 + 类型 + 非正/负值/空串/restore 全拒）；view_router 第 10 view additive | 一致（PFD-A1/A2） |
| `docs/contracts/interface-contract.md` §1.4 | deduct_points / redeem_points / add_points 网关决定类，设备不可路由 | `kidpal_display_control_action` 三动作恒 `VRT_CTRL_UNKNOWN`，既有 0..3 零偏移；追加 deduct_points 平行负锚 | 一致（PFD-A3） |
| `docs/contracts/interface-contract.md` §四 | kidpal_points_confirm 上行（command_id 原样回传、decision ∈ {ok,cancel}、不回传数值、可重发同一 command_id、points_home 为隐式 ack） | `SendKidpalPointsConfirm` 逐字拼串（escape 原样、无 stoi/atoi/sscanf、不回传数值）；有界重发 + points_home 隐式 ack 对账 | 一致（PFD-B6/B7） |
| `docs/contracts/interface-contract.md` §1.5.3 | 白名单 9→10（points_confirm） | `VRT_ROUTE_POINTS_CONFIRM=9`，既有 0..8 零偏移 | 一致（PFD-A1） |
| `docs/requirements.md` §2.3 矩阵「P3·扣分确认子态」/ :647 / :681 WF-F6-03 | 整屏覆盖压当前页之上、KEY 确认 / BOOT 取消 / timeout_sec 静默取消、取消与超时不落账不跳页 | 覆盖层复用 STORY_DELETE 层（页点消失 + 键路由同源）；三手势 decide；帧值 timeout 静默取消；timeout 恒取消 | 一致（PFD-B2/B3/B4/B5） |
| `docs/requirements.md` S-F6.3 AC4 / 补充规则 | 确认后跳积分本页展示新余额；扣分覆盖层前台语音轮不丢积分语境 | `application.cc` 语境判定纳入 DEDUCT_CONFIRM；points_home 权威帧重画 | 一致（PFD-B8/B6） |
| `docs/architecture.md` §5.4 / §5.5.4 / §6.5 第 4 条 | pending 易失不落盘 / 覆盖层同族口径 / timeout_sec 行为策略（不硬编 10000） | 覆盖层帧只存 RAM 副本（掉电即失）、不落 NVS/SD、不本地预扣；idle 步进取帧内 timeout_sec | 一致（PFD-B3、decisionCoverage） |
| `docs/decisions/ADR.md` ADR-021 / ADR-022 | redeem 退役 / 扣分确认环 | 固件侧两处 C 类注释换向（delta=扣分含兑换名目；view_router 负锚指 §1.4 deduct 并保留 redeem 退役守卫）；确认环设备半 | 一致（PFD-C4） |

**结论：spec 母版与本包实现零漂移、无回写义务。** 本包是「spec 超前于 code」漂移窗口（261128 架构+契约批先落地 `7e27fc63`）的闭合侧，不产生新的 spec 变更。

## 3. 与 W1 的 docs 面分工

- 契约 §1.3⑨ / §四 / §1.5.3 的落地由上游架构+契约批一次性 frozen landed，W1（`261128-pfd-cloud-deduct`）兑现云端半、本包（W2）兑现固件半，两包都只读消费、都不得改 `docs/**`。
- 本包 `deviceOutcome=true`，但真机收口轮（PDD-E7）相位前置 = W1 已 merged 且 live，当前未满足；真机证据（`device-round-evidence.md`）待相位前置闭合后由 planner 安排真机轮产出。本文件不涉及该面。

## 4. ADR

- `adrRequired = false`：ADR-021 / ADR-022 已随架构批 landed；本包不产新架构决策，无需归档新 ADR。

## 5. 结论

`docsSyncRequired=false` 成立：零 spec / 契约 / ADR 文件 diff；三面 canonical 已冻结 landed；本包实现全部兑现已 frozen 语义。pod 内 docs-sync 义务 = 本文件；live 部署窗口、真机轮与 spine status 推进出 Pod 后由主线程落。