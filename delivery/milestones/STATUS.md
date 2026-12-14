# 交付完工度 · STATUS（自动生成，勿手改）

> 由 [.claude/scripts/delivery-status.mjs](../.claude/scripts/delivery-status.mjs) 从 [milestones.jsonl](milestones.jsonl) 生成。
> 单一事实源是 `milestones.jsonl`（里程碑基线，镜像 `core.Milestone` + `delivery.MilestoneDeliveryState`）；改状态去改它再重跑：`node .claude/scripts/delivery-status.mjs`。
> 里程碑度量**交付（实现验收）**、非设计；完工比例只读派生、不手填、不数 `delivery/workstreams/` todo。

## 完工比例

- **已验收**：0%（0 / 10 里程碑 accepted 及以后）
- **在途预计**：28%（按 state 阶段加权：planning 0 · in_delivery .4 · qa .7 · ready .9 · accepted 1）

## 里程碑基线

### M1

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段一·首页 + 百科问答（对话主路径体验） | `in_delivery` | green | 全局 UI 基建先行（键帽条三槽/覆盖层 BOOT 隔离/KEY 长按返回上一层，§2.3 键位对账）；P1 新版式「接下来」+ 电量 ADC（S-F1.1）；百科问答演出补齐（思考页/聆听回显/问答框滚动/打断手感，S-F1.3）+ happy-flow-host-capture 收尾；提醒弹窗四态统一（S-F1.4） | [ref](../docs/requirements.md) |

### M10

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段六·电子宠物（首页三项状态与冬眠 + 积分购买 + 故事每篇加 1 分 + 七表情与气泡 + 购买分录不可删除） | `planning` | green | workstream 261213-electronic-pet 已拆成 PET-K1a 云端（261214-pet-k1a-cloud，mo81）与 PET-K1b 固件资产（261214-pet-k1b-firmware，mo82）；两包可并行开发，W2 真机联合轮需 W1 merged 且云端 live。待办 = 门 1 GREEN + human 过目切法 → 四件套 commit 专用 base ref → launch；261128 批远程发布先于本批。 | [ref](../docs/requirements.md) |

### M2

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段二·查字窗（live 链路修复 + 页→窗改造） | `in_delivery` | green | live 查字链路修复（NFR-PERF-2 黄灯转绿前提，host 面已验、live 端到端待实证）；撤 P4 常驻页、页循环 4→3、锚 canvas-p4→char-window 对账改名（F3 全节） | [ref](../docs/requirements.md) |

### M3

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段三·课表（一周网格 + 家长录入 + 数据接首页） | `in_delivery` | green | K5 设备时间进行中（SNTP 校时 + PCF85063 写回 + P1 周期 re-inject，260922-m3-k5-sntp-time-sync）；P2 一周总览网格 + 语音问课表口径（S-F1.2/S-F1.3）；家长录入 B4 课表数据源头（S-F1.5）；与阶段一合流——课表数据接首页「接下来」（决策 26 链路） | [ref](../docs/requirements.md) |

### M4

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段四·星星记录本（P3 四态 + F2 改名对账） | `in_delivery` | green | 重拆已落（2026-09-29，human 指示按新拆包规覆盖重拆剩余包；首拆 2026-09-24 三包 mergeOrder 38–40，workstream m4-star-notebook）：K1 story-cloud-link 已 merged 本地 main（契约三触点 story_list 语义拆分/story_text seq/kidpal_story_delete 随落地批进现文；建连即推时点经止血包 260928-story-connect-push-defer 摘除）→ K2 p3-star-notebook-ui 重拆版（acceptance 空骨架/plan 五件骨架/uiux L2 挂图 docs/ui/V5 P3 五面 PNG/changeManifest；UI-ready 前置 LP7 verified）→ K3 record-session-live 重拆版（板端 session_ctx 发送 + 引导/录音态演出 + prompt v7 双指令 + story_list 推送①重裁 + C4 arch 收口随 docs-sync + live 真机轮一次性收口含 K1/K2 deferred 半）；待办：重拆批门 1 重审 + human 过目切法 → commit → K2/K3 依序 launch；milestones state 翻账（planning→in_delivery）与 remote push 归 human | [ref](../docs/requirements.md) |

### M5

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段五·小伴的记忆（持久会话 + Honcho 画像 + prompt 迁 AGENTS.md + 课表机械注入） | `planning` | green | workstream device-memory-overhaul 拆包 P1–P5（P1 prompt 迁移与上下文装配 / P2 持久会话 / P3 Honcho 生产化+守则 v12 / P4 历史 backfill / P5 课表机械注入；单 Pod 串行 merge order P1→P2→P3→P4、P5 插 P1 后）。上游已齐：requirements v1.67 frozen（F5 + NFR-SEC-2 ⑤ + NFR-PRIV-1）+ 架构面 FROZEN v1.1 landing（PROPOSAL delivery/review/261022-arch-review-device-memory-prompt-overhaul/）+ 契约 §四:283 定案改写随批原子落 + 契约四分类闭合。下一步 = 拆包四件套（portfolio-planner 停等中）→ 门 1 → human 过目切法 → 逐包 launch。待 human 裁：OQ-10 记忆库备份已裁「不备份靠重建」（2026-10-22，重建源 = session-corpus 源语料 + OpenClaw 会话存储） | [ref](../docs/requirements.md) |

### M6

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 阶段六·字体体系升级（正文 16px / 标题 20px / assets 运行时装载） | `in_delivery` | green | workstream 261028-font-typography-scaleup P0+P1 已 merged 本地 main（2026-10-29，human 合并门随批批准：P0 字体资产运行时装载 + host LARGE 修复轮，P1 首页 16px + 临时下划线；真机轮核心观测通过=看屏确认 16px 运行时字形正确；缺 assets 降级真机观测 human 裁定豁免）。剩：P2 p2-schedule-16px / P3 p3-story-typography 未 launch（P3=终端收口轮，P3 launch 前 P1 已 merged ✓）；ARQ-261029 上游 ※ 写入侧任务 2026-12-10 裁 accepted-risk（首页临时事件下划线不修，M6 P3 观测按「受限」记录）；远程发布（release-pr --publish + PR 合并）待 human。 | [ref](../docs/requirements.md) |

### M7

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 星星积分本 + 故事封皮导航（金币账本 + 四页循环，requirements §6 阶段五） | `in_delivery` | green | workstream 261103-star-points-story-cover 七包 launch 期（K0a 四页骨架 ∥ K0 e2e spike 并行在跑，mergeOrder 70/71，K0a 先合；之后 K1→K2→K3→K4→K5 WIP=1 串行）。K0a 实现+验收全绿（host 273/3 存量、final verify r4 全绿、变异 20 条敏感回填），integrator 收口期；K0 等本包 merged 后重取基线追加共享 CMakeLists 登记。剩：K0a merge → K1..K5 逐包 launch；K0A-E3 真机轮与 K0A-E4 V9 帧 design review 待真机/人工相位 | [ref](../docs/requirements.md) |

### M8

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 语音会话与 WS 通道生命周期解耦（通道常驻 + 会话带内边界 listen start/stop + front 心跳保活与设备自愈巡检 + 云端结束意图 + 断线封顶长跑） | `planning` | green | workstream 261115-session-channel-resident：架构+契约面 FROZEN PROPOSAL v1.2（R1 BLOCK→R2 GREEN→门 1 F-01 回修待 R3）packet-bound landed（reviewedCommit 87dbf775 / merged main 7e4c44d8）；实现面 2 包 serial WIP=1——P1 261116-channel-resident-core（high，mo77，通道常驻核心+60s 超时+心跳+自愈）→ 真机轮 A → P2 261117-session-end-intent-longretry（medium，mo78，云端结束意图+长重连）→ 真机轮 B；门 1 首轮 BLOCK(F-01..F-04) 修正中，human 过目后 launch。四条 debt（TECH-261114 / TECH-261012 / TECH-261014×2）以真机凭据结项。 | [ref](../docs/requirements.md) |

### M9

| 里程碑 | 状态 | 健康 | 下一步 | 验收依据 |
|---|---|---|---|---|
| 积分任意扣分与扣分确认环（目标与兑换门禁解绑 + 云端发起·设备确认·front 持 pending 的写确认环 + 拒绝沿对孩子可见） | `in_delivery` | green | workstream 261128-points-freeform-deduct：需求面 v1.73 frozen（780f8973，requirement-reviewer 五查 PASS）；架构+契约面 FROZEN PROPOSAL v1.1（R1 BLOCK(F1)→R2 GREEN）packet-bound landed（reviewedCommit 7e27fc63 / tree 982ee968，landing-verifier PASS，pre-merge-escalation-gate 实测 PASS，收口 51fa7c57），新增 ADR-021（目标与门禁解绑、redeem_points 退役）+ ADR-022（扣分确认环），契约纯加法（白名单 9→10 + §1.3⑨ points_confirm + §四 kidpal_points_confirm）零 breaking 减法；workstream PROPOSAL FROZEN v1.0（触点② 由主线程据 human 2026-11-28 预授权代盖、已如实记账）。实现面 ③拆包 N=2、WIP=2 可并行（文件面 server/** 与 firmware/** 零交集）——W1 261128-pfd-cloud-deduct（high/full，mo79，points.py deduct_points + 结构化拒绝回执 + front 确认环与拒绝沿语音注入 + prompt 四面语义换向 + redeem census A/B/C 三类 321 行/24 文件）→ W2 261128-pfd-device-confirm（high/full，mo80，固件 points_confirm 解析 + 确认覆盖层子态 + 上行回执 + R2 回归 canary，兼收口轮 owner）。W1 硬前置 = 在途 261124-preset-points-config 实现包先合并（同改 points.py 与同四份 deploy 声明面、行级交错；human 2026-11-28 裁「现在起」）。待办：门 1 派发 + 拆包期查出的三条冻结断言对撞 C-1/C-2/C-4 授权裁定（不在 D-14 两条授权反转内，其中 C-4 不报红但静默失效、比红更危险）+ human 过目切法 + 四件套 commit 到专用 base ref。部署序 = 先烧固件后部署云端（F_old+S_new 是缺陷1 翻版，由部署序排除）；合并 ≠ 部署，live 门只认 live 证据。【进度 2026-12-02】W1 261128-pfd-cloud-deduct 已入交付：实现+冻结验收全绿（final r2 unit 834 passed / acceptance 527 passed，0 failed），收口制品齐备，待 supervisor 合并门；W2 261128-pfd-device-confirm 待起。 | [ref](../docs/requirements.md) |

