---
id: REQ-261126-custom-target-points-edit
title: 自定义奖励目标分值不可编辑（只有新增/删除，无改值）——human 2026-11-26 裁「只预置 + 登记 debt」
domain: requirement
status: deferred
severity: SHOULD
owner: /requirement-change loop（若裁要做：S-F6.5 AC2/AC5 补自定义改值语义 + S-F6.4 命令面）
trigger: 家长提出「改自定义奖励分值」诉求时立项；或下一次需求面变更批顺带裁
opened: 2026-11-26
closed: ""
closedBy: ""
paths:
  - docs/requirements.md
affects: S-F6.5-AC2 / S-F6.5-AC5
decision: human 2026-11-26 裁「只预置 + 登记 debt」——本批 v1.72 的改值命令只接受预置项，自定义目标维持既有「新增 / 删除」
source: delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md §4 OQ-1；delivery/intake/261124-preset-points-config.md
---

**证据**：`server/gateway/points.py` 的自定义目标面只有 `add_custom_target` / `delete_target` / `set_active_target`（CLI 子命令 `target-add` / `target-delete` / `target-switch`），无任何改自定义分值的入口；改值能力本批只按 requirements v1.72 S-F6.5 AC5 对预置项开放。

**影响面**：家长若给自定义奖励定错分值，只能删除后重建（且删除受「非激活」限制，需先切换目标）；发生频率低（自定义奖励本就可随时新增），不修的代价 = 一次删建操作，账本无历史污染（目标配置不产分录）。

**建议改动**：若将来要开，需求面在 S-F6.5 AC2/AC5 补「自定义目标分值可改」语义并回写 S-F6.4 命令面；实现面复用本批预置改值的命令形态与 `target:` 回执幂等，状态模型（覆盖表）本批已按可扩展到自定义设计，无需二次建模。

**风险**：low——边界清晰、当前有可用绕行路径（删建），不阻塞任何在途包。