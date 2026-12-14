# delivery/workstreams Index

> 自动生成（hook：编辑 delivery/workstreams/ 即重建；标记 done 即归档）。**勿手改**。最后更新 2026-12-14。

## Active (10)

| slug | status | area | owner | opened | summary |
|---|---|---|---|---|---|
| [m3-schedule](m3-schedule/task_plan.md) | active | delivery | portfolio-planner | 2026-09-21 | M3-schedule 里程碑拆包——P2 一周总览网格（S-F1.2）+ 语音问课表问答框口径（S-F1.3）+ 家长录入即时链路（S-F1.5/B4）+ 课表数据接首页「接下来」合流（决策 26 三触发 producer 链路） |
| [m4-star-notebook](m4-star-notebook/task_plan.md) | active | delivery | main-thread | 2026-09-24 | M4-star-notebook 里程碑拆包——P3 列表（S-F2.1，含删除确认覆盖层）+ 记录会话双入口链路（S-F2.2）+ 星星徽章盖章（S-F2.4）+ 阅读态（S-F2.3）+ F2 改名对账四项；契约三触点（story_list 语义拆分 / story_text seq 承载 / 删除载体新增）合一走契约门、随 K1 同 PR |
| [device-memory-overhaul](device-memory-overhaul/task_plan.md) | active | systems | main-thread | 2026-10-22 | 设备语音链路「越用越聪明」整体重构——持久会话 + Honcho 记忆画像 + prompt 迁 AGENTS.md + 工具收窄 + 课表机械注入（P1–P5 单 Pod 串行） |
| [gov-debt-reduction](gov-debt-reduction/task_plan.md) | active | governance | main-thread | 2026-10-26 | docs/debt/gov/ 未结条目的分簇清偿计划——按收益/成本比排 P1–P4 四波，P1 / P1.5 / P2 / P3（搭载） / P4 五波均已合 main；2026-10-27 human 指示残留 20 条重排 P5–P9 继续清偿，仅 4 条保持条件锁 |
| [261028-font-typography-scaleup](261028-font-typography-scaleup/task_plan.md) | active | systems | main-thread | 2026-10-28 | 字体体系升级——正文/列表 16px、阅读标题 20px 居中省略、课表 pitch 19 容量 4/4/3、临时标记下划线化；字体落 assets 分区 .bin + cbin 运行时装载 + 编译内 14px 兜底（P0 spike 阻塞三个页面包） |
| [261103-star-points-story-cover](261103-star-points-story-cover/task_plan.md) | active | systems | main-thread | 2026-11-03 | 星星积分本（金币账本：单页进行中、设备语音 + QQ 双通道记账、可配置奖励目标）+ 故事封皮与四页导航（主页面 3→4、故事模块下沉 P4 封皮子页）；契约 9 view / 薄意图 / 删除与 keyset 分页私有帧随批已落 |
| [261115-session-channel-resident](261115-session-channel-resident/task_plan.md) | active | systems | main-thread | 2026-11-16 | 语音会话生命周期与 WS 通道生命周期解耦——会话结束改发 listen stop 且通道保持常驻；front 心跳保活 + 设备自愈巡检；60s 无语音超时接线；云端结束意图三段补链；自动重连封顶长跑与人工意向位 |
| [261128-points-freeform-deduct](261128-points-freeform-deduct/task_plan.md) | active | systems | main-thread | 2026-11-28 | 积分任意扣分与扣分确认环——目标与兑换门禁解绑（任意金额、任意名目，兑换塌缩为扣分）+ 云端发起·设备确认·front 持 pending 的写前确认环 + 拒绝沿对孩子可见（不再静默）+ 模型不预宣结果；QQ 家长通道同开且不设确认弹窗、家长被动可查审计 |
| [tech-debt-reduction](tech-debt-reduction/task_plan.md) | active | systems | main-thread | 2026-12-05 | docs/debt/tech/ 未结条目的程序级清偿计划——按「用户可见性 > 生命周期完整性 > 可靠性 > 降本收权 > 卫生」排 W0–W4；W0 三件止血（故事 display 块 / 提醒弹窗驻留 / 固件小修批）与 60s 超时包并行点火；主题包仍归 261115 / m3-schedule / device-memory-overhaul / m4-star-notebook |
| [261213-electronic-pet](261213-electronic-pet/task_plan.md) | active | systems | main-thread | 2026-12-13 | 首页小伴电子宠物——三项状态与冬眠、五件商品购买、故事每篇加 1 分、七表情与气泡、购买分录三通道不可删除 |

## Archived (3)

| slug | status | area | closed | summary |
|---|---|---|---|---|
| [260911-display-interaction-sovereignty](_archive/2026/260911-display-interaction-sovereignty/task_plan.md) | done | systems | 2026-09-13 | 落地 PROGRESS-SUMMARY §七.1 遗留 #4/#5/#6/#7 四项——三屏归一屏（OQ1=纯B）、显示先行 M1（OQ2）、回答驻留随归一屏自然成立（OQ3=c）、KEY 键位路线 A A1 全局层先行（OQ4） |
| [kidpal-mvp](_archive/2026/kidpal-mvp/task_plan.md) | done | systems | 2026-09-13 | 把 spec §4 全部 story 拆成排序带依赖的 TaskPackage，模拟优先硬件殿后，先烧板证明板↔shim↔OpenClaw 可行再做主体开发 |
| [kidpal-validation](_archive/2026/kidpal-validation/task_plan.md) | done | systems | 2026-09-01 | 把 spec/UI 设计稿里待验证项逐个跑出可机判/可目测结论，产 V3 设计输入与云端 MVP 链路打通证明 |
