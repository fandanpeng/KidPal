---
workstream: 261213-electronic-pet
slug: 261213-electronic-pet
status: active
opened: 2026-12-13
closed:
summary: 首页小伴电子宠物——三项状态与冬眠、五件商品购买、故事每篇加 1 分、七表情与气泡、购买分录三通道不可删除
owner: main-thread
area: systems
changes:
  - 261214-pet-k1a-cloud
  - 261214-pet-k1b-firmware
---

# task_plan · 261213-electronic-pet（workstream 级分波交付计划）

> 设计权威 = [PROPOSAL.md](PROPOSAL.md)（FROZEN v0.2，pin `sha1:914bb2f110b1ceca`）；分流评审 = [review.md](review.md)；决策覆盖与启动前置 = [decision-coverage.json](decision-coverage.json)；需求权威 = `docs/requirements.md` v1.79 frozen；架构与契约已随 `b4d8a826` 落地，ADR-023 在位。里程碑 `M10-electronic-pet` 与 spine `anchors.imp` 已由主线程补齐，原始四件套已随 `07c7afb5` 进入 `base/electronic-pet`；门 1 首轮 BLOCK 后的本轮修正尚未提交。

```yaml
workstream: 261213-electronic-pet
phases:
  - id: P1
    displayId: PET-K1a
    changeId: 261214-pet-k1a-cloud
    name: 云端宠物状态、购买、故事加分、摘要注入与删除拒绝
    scope: server/gateway/points.py 单 writer 承载 pet 与 purchase_ids、读取时现算、五件固定价商品、购买与故事专用幂等入口；front 复用确认环、成交帧序、独立宠物摘要与删除重推；引擎补丁和 kidpal-agent-prompt.txt 增加独立宠物摘要占位；workspace 与 QQ 提示词、manifest 和 server 测试面同步。
    owning: server/**
    riskTier: high
    rigor: full
    sourceType: proposal
    mergeOrder: 81
    dependsOn: []
    gateProfile: [contract-drift, state-machine, security, ai-cost-audit, test-quality, evidence-integrity, docs-sync]
  - id: P2
    displayId: PET-K1b
    changeId: 261214-pet-k1b-firmware
    name: 固件七表情与气泡、购买确认和成交演出、盖章提示、删除拒绝提示与真机十条
    scope: firmware 首页 data.pet 缓存与渲染、语音优先、points_confirm 的 item_name 分支、story_text.points_award 盖章显示、points_ledger.delete_refused 对账；V10 七枚 114 像素表情经 tools/asset-pipeline 进入 art 512KB 分区；承接 workstream §5 十条真机收口与时长初值调优记录。
    owning: firmware/** + tools/asset-pipeline/** + tools/simulator/LvglWindowsSimulator/assets/{assets.c,assets.h,png/}
    riskTier: high
    rigor: full
    sourceType: proposal
    mergeOrder: 82
    dependsOn: []
    gateProfile: [contract-drift, state-machine, security, ai-cost-audit, test-quality, evidence-integrity, docs-sync]
```

## 分波、依赖与调度

- **WIP limit=2，两包同属第一波，可并行开发。** `PET-K1a` 只写 `server/**`，`PET-K1b` 只写 `firmware/**`、`tools/asset-pipeline/**` 与资产管线实际读写的两个模拟器生成文件及窄目录 `png/`，文件面交集为空，无共享构建清单。
- **两包 `dependsOn` 均为空。** 真机联合轮要求云端包 merged 且部署 live，这是固件包的相位前置，不是开发 launch 前置；把它写成包间 `dependsOn` 会错误地把可并行的两包改成串行波次。
- **mergeOrder=81→82。** 云端先合，固件后合；merge token 由 merge-driver 一次一个串行消费。固件包只有在真实云端 live 后完成十条真机证据才可宣告收口。
- 可注入帧可先验证固件解析、表情、确认、盖章和删除提示；真实故事幂等、购买原子写、真实账本、QQ 删除与云端重启持久化不能用假数据替代。
- 批次与 worktree 的实际建立由主线程 launch 面准备决定；本拆包只把两包标为 queued，不 launch、不 merge、不推送。

## 部署序与远程发布

- 本批复用既有 `points_confirm` 与上行回执，零新增 view、零新增上行消息；四种新旧固件/云端搭配均不得错写账本。推荐固件与云端在同一部署窗口完成，避免旧固件把购买当普通扣分确认、成交后落积分页而不是首页。
- 设备不在手边时可先部署云端，固件包等待联合真机窗口；但固件包的十条最终证据仍需云端 live。
- **261128 批的远程发布先于本批远程发布。** 这是冻结 PROPOSAL §6 的发布顺序约束，不阻塞两包开发。
- 合并不等于部署，live 结果只认 live 证据。本拆包不执行部署。

## workstream 收口 owner

`261214-pet-k1b-firmware` 承接 PROPOSAL §5 十条：故事单次与连续加分、购买确认/成交/取消/超时、余额不足与已饱拒绝、冬眠与唤醒、问状态一致、语音姿态优先、普通扣分落点与语音回落、设备与 QQ 删除拒绝及故事分录可删、断网恢复与云端重启持久化。

真机调优只改变已标为初值的时长数值；最终数值由固件包 integrator 登记并回填需求与架构。真机还须记录宠物购买「说完到确认窗」「确认到首页演出」两段时程并按 NFR-PERF-4 回填阈值，同时更新固件与美术分区、分别记录版本。若触及冻结规则本身，停止并走对应变更 loop。

## 当前未满足的 launch 前置

1. 门 1 首轮 BLOCK 的两项元数据问题已修正，待主线程交 architect 复审并取得 GREEN；human 仍须过目切法，最终裁决追加 `review.md` 的「门 1」节。
2. 原始四件套、M10 与 spine `anchors.imp` 已由主线程落到 `base/electronic-pet`（07c7afb5）；本轮修正须在复审 GREEN 与 human 过目后追加到该专用 base ref，禁止 commit-on-main，board 文件不入 commit。
3. 主线程继续既有 `kidpal-pod-launch-prep` 准备并起两个 planner Pod；261128 批远程发布先于本批发布。
