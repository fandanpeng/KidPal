# 电子宠物（首页小伴成为可以用星星积分照顾的宠物）· roadmap

> workstream：`261213-electronic-pet` ｜ 设计权威：`PROPOSAL.md`（FROZEN v0.2，pin `sha1:914bb2f110b1ceca`）｜ 分流评审：`review.md` ｜ 本件 ② 节与达成状态列由 `render-roadmap.mjs` 投影渲染、人工禁改；包集与达成状态权威 = board + 两包 `taskpackage.json`。
>
> 拆包四件套 = 两包 `taskpackage.json` + 两包 `plan.md` + 本 roadmap + `decision-coverage.json`。须经门 1 GREEN 与 human 过目切法后才可 commit-before-launch 和 launch。PROPOSAL §4 只是拆包预判，本件与两包是最终拆包权威。

## ① 效果目标投影

**投影自 PROPOSAL §1 八项业务目的，只回指 story 与 AC，不改写需求语义。**

| 目的# | 判据摘要 | workType | 权威指针 | 承载包 |
|---|---|---|---|---|
| 1 | 存一篇故事，盖章出现金币与「积分 +1」，积分本多一条 +1 讲了个故事 | new-capability | S-F7.3 AC1–AC5 + S-F2.4 AC1 | W1 真实加分与 points_award + W2 盖章可见 |
| 2 | 首页按三项状态显示表情与最要紧的一条气泡 | new-capability | S-F7.1 AC1–AC7 + S-F1.1 AC1 | W1 状态派生 + W2 首页渲染 |
| 3 | 状态随时间下降，断食三天冬眠，喂食唤醒且既有功能不受影响 | new-capability | S-F7.1 AC2–AC4 | W1 时间语义 + W2 冬眠/唤醒真机 |
| 4 | 语音购买经确认后扣分、演出并停首页 | new-capability | S-F7.2 AC1–AC7 | W1 确认环与原子购买 + W2 确认窗与演出 |
| 5 | 已饱、冬眠限制、余额不足等拒绝都说出真实原因且零扣账 | new-capability | S-F7.2 AC2、AC3 | W1 拒绝原因与零写入 + W2 真机复证 |
| 6 | 问小伴状态时回答与首页一致 | new-capability | S-F7.4 AC1–AC4 | W1 摘要注入 + W2 真机一致性 |
| 7 | 详细账本每条购买显示「给小伴买某物」 | new-capability | S-F6.2 AC2 | W1 分录生产 + W2 账本可见 |
| 8 | 设备与 QQ 删除购买分录均被拒，故事 +1 分录仍可删 | new-capability | S-F7.2 AC8 + S-F6.2 AC3 + S-F6.3 补充规则 + S-F6.4 AC3 | W1 三通道拒绝 + W2 删除提示与真机 |

> 分型锚点：本 workstream 为新建型，plan.md 背景统一取 PROPOSAL `### 现状与差距`。story 语义唯一权威 = `docs/requirements.md` v1.79。

## ② 列车图（依赖 + 批次）

<!-- render-roadmap:begin -->
<!-- 本区块由 .claude/scripts/render-roadmap.mjs 机械渲染（workstream=261213-electronic-pet，渲染时刻 2026-12-14T14:32:42.526Z）。
     人工禁改；渲染源唯一 = board + taskpackage JSON。全量重算、幂等。 -->
<!-- 编号读法：<WS>-<K|N><波次><并行字母?>（如 M1-K2a）——K=承重（被下游依赖或主干终点）、N=游离（无人等待的侧线）；
     波次=依赖深度+1（跨 workstream 外部前置不占波次）；同波次字母=并行占位序、非合并序。编号随依赖重渲染自动重算，确切依赖边以本图为准。 -->
```mermaid
graph LR
  261214_pet_k1a_cloud["PET-K1a｜261214-pet-k1a-cloud (mo81)"]
  261214_pet_k1b_firmware["PET-K1b｜261214-pet-k1b-firmware (mo82)"]
  classDef achieved fill:#e6f4ea,stroke:#34a853
  classDef deviation fill:#fce8e6,stroke:#ea4335
  classDef external stroke-dasharray: 4 3,color:#5f6368
```
| 编号 | changeId | mergeOrder | 达成状态 | deviation 裁定锚 |
|---|---|---|---|---|
| PET-K1a | 261214-pet-k1a-cloud | 81 | pending（board: queued） | — |
| PET-K1b | 261214-pet-k1b-firmware | 82 | pending（board: queued） | — |
<!-- render-roadmap:end -->

## ③ 每包条目

### 261214-pet-k1a-cloud（W1 · PET-K1a）

- **mergeOrder**：81
- **owning 面**：`server/**`，与 W2 文件面零交集。
- **完成后人能看到什么**：云端具备三项宠物状态与冬眠、五件固定价商品、原子购买、故事每篇真实加 1 分、独立宠物摘要与购买分录删除拒绝。QQ 普通扣分仍不改宠物状态，购买分录在 QQ 删除时被拒。此包单独不交付孩子可见的首页表情、确认窗或盖章画面。
- **回指**：S-F7.1 AC1–AC7 的云端状态半；S-F7.2 AC1–AC8 的确认、购买、账本与删除半；S-F7.3 AC1–AC5 的真实记账半；S-F7.4 AC1–AC4 的摘要半；S-F2.4 AC1/AC2、S-F6.2 AC2/AC3/AC4、S-F6.3 AC1/AC3/AC4/AC6、S-F6.4 AC1/AC3/AC4。
- **demo 证据形态**：临时状态文件与注入时钟、假设备 WebSocket、假引擎腿、真实帧列与 QQ/CLI 回执；覆盖原子性、幂等、冬眠时钟、成交帧序、来源门禁、摘要占位和删除拒绝。L0 云端切片不得用 host 结果宣称真机可见效果。
- **达成状态**：pending（board / taskpackage 为准）

### 261214-pet-k1b-firmware（W2 · PET-K1b · 真机收口 owner）

- **mergeOrder**：82
- **owning 面**：`firmware/**` + `tools/asset-pipeline/**` + 两个模拟器生成文件 `tools/simulator/LvglWindowsSimulator/assets/assets.c`、`assets.h` 与窄目录 `png/`；不得写 `server/**`。
- **完成后人能看到什么**：首页七表情与气泡、冬眠、购买确认窗、成交吃/玩/洗澡演出、盖章金币与真实「积分 +N」、购买分录删除被拒固定提示；普通扣分与普通故事阅读行为不变。真机十条在本包统一收口。
- **回指**：S-F7.1 AC1–AC7 的可见半；S-F7.2 AC1–AC8 的设备半；S-F7.3 AC1–AC5 的盖章半；S-F7.4 真机一致性；S-F1.1 AC1、S-F2.4 AC1/AC2、S-F6.2 AC2/AC3/AC4、S-F6.3 AC4。正式图 = `docs/ui/V10/` 十三张 PNG，设计声明 = `docs/ui/UI-DESIGN-VERSIONS.md` current=v10。
- **demo 证据形态**：host 注入帧 + V10 资产实际字节与不超过 512KB 的美术分区镜像证据 + 设备构建 + 逐图设计评审 + 真机照片/录像 + `device-round-evidence.md` 十条逐项记录。真机轮同时更新固件与美术分区并记录两个版本，另记 NFR-PERF-4 的购买两段时程与阈值回填。云端 merged + live 是联合真相位前置；注入预演不冒充真实账本、QQ 或重启证据。
- **达成状态**：pending（board / taskpackage 为准）

## ④ 非目标、依赖与发布边界

### 非目标

不新增专属宠物页、成长等级、换装、多只宠物、小伴主动催促、讲故事直接改开心、QQ 宠物购买命令或家长代照顾；不新增 view、上行消息或第二套积分。加分侧既有无上限残余不在本批处理。

### 调度与相位

- WIP limit=2；PET-K1a 与 PET-K1b 同波并行，`dependsOn` 均为空。
- mergeOrder 81→82，merge token 串行；portfolio-planner 不 merge、不推 main。
- W2 的真机十条要求 W1 merged 且云端 live。离线相位可并行，联合收口不可提前。
- 任一例外或冻结面冲突都停止并升级，不在包内改契约或改判据。

### 部署与远程发布

本批复用既有 view 和上行消息，推荐固件与云端同窗部署。旧固件配新云端可能把购买确认当普通扣分、成交落积分页，账本仍须正确；新固件配旧云端不出现购买能力。设备不在手边时可先部署云端，但最终真机十条仍需联合窗口。261128 批远程发布先于本批。

### 当前停等点

门 1 首轮 BLOCK 的两项元数据问题已修正，两个包 dry-run 均已产出且无 symbol-not-found，待 architect 复审与 human 过目切法。M10、spine `anchors.imp` 与原始四件套已由主线程落到 `base/electronic-pet`（07c7afb5）；本轮修正尚未提交。主线程按 `kidpal-pod-launch-prep` 继续 launch 面准备，本拆包不启动开发循环。
