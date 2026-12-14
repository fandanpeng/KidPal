---
changeId: 261214-pet-k1a-cloud
workstream: 261213-electronic-pet
workType: [new-capability]
status: draft
riskTier: high
rigor: full
sourceType: proposal
---

# PET-K1a · 电子宠物云端闭环

> 本件是拆包侧计划骨架，不是冻结验收。`taskpackage.json` 的 `acceptance` 保持 `[]`；正式验收、验收文件清单、红基线实跑结果与变异建议的唯一写点是 Pod 内 acceptance-author。下文的「验收方向」只用于核对覆盖面，不得当成已冻结断言。

## 背景摘录

### 现状与差距

- 积分账本已有唯一写入者 `server/gateway/points.py`，扣分确认环已经落地，front 的薄意图消费、故事归档收口点 `_story_finish_session`、课表与积分摘要注入也都已有同类接缝。
- 宠物状态、五件商品、购买、故事自动加 1 分、宠物摘要注入和购买分录删除保护尚未实现。状态从空起步，不迁移旧宠物数据。
- `points.py` 当前以 `_critical`、`_load_full`、`_write_state`、`_find_duplicate` 等接缝维持单 writer、同锁和原子替换。`pet` 必须同时进入读取与落盘白名单；只加其中一侧会让普通积分写入把宠物状态丢掉。
- 动态内容源实读为 `server/deploy/kidpal-agent-prompt.txt`，其中已有 `{{schedule_summary}}` 与 `{{points_summary}}`；`kidpal-dynamic-context.v1.txt` 是装配壳，不应误当成动态内容源。新宠物摘要沿 `server/deploy/engine-patch/connection.py` 的既有独立占位管道接入。
- 冻结输入：workstream PROPOSAL FROZEN v0.2（pin `sha1:914bb2f110b1ceca`）、需求 v1.79 frozen、架构与契约已随 `b4d8a826` 落地、ADR-023 在位。架构方案 §5.10 是本包云端行为覆盖的直接核对表。

## 跨包事实与共享冻结面约束

1. 本包只拥有 `server/**`；对端 `261214-pet-k1b-firmware` 拥有 `firmware/**`、`tools/asset-pipeline/**`，以及资产管线实际读写的 `tools/simulator/LvglWindowsSimulator/assets/assets.c`、`assets.h` 与窄目录 `png/`。两包文件面交集为空，不得为了联调去改对端文件。
2. 两包同属第一波，无 in-scope `dependsOn`，可并行开发。mergeOrder 为本包 81、固件包 82；合并仍由 merge-driver 串行消费 token。
3. 冻结 wire 形状不得再设计：白名单恒为 10，不新增 view，不新增上行消息；购买复用 `points_confirm` 的可选 `item_name` 与既有 `kidpal_points_confirm`，`buy_pet_item` 是网关决定类薄意图。
4. `home` 帧可选 `data.pet={face,bubble,act}`，状态帧不抢前台；成交推送顺序恒为 `points_home(restore)` → 空 data `home` → 演出 `home`。front 的巡检比较基准必须在推演出帧前更新，演出期间不得被状态帧覆盖。
5. `story_text.points_award` 只在本次确实加 1 分时携带；加分失败不回滚故事，也不得伪显加分。故事封皮 `★×N` 仍只数现存篇数。
6. 宠物与账本同文件、同锁、同一次原子写。购买与故事加分的专用幂等入口都豁免十分钟短窗去重；购买键为 `command_id`，故事键为实际保存的 `saved_id`。
7. 购买分录以 `purchase_ids` 登记。设备、QQ、CLI 三条删除通道均拒绝购买分录；设备删除重推帧携带匹配的 `delete_refused`，其他账本帧不带。旧「给小伴买」普通扣分、未登记的普通分录与故事 +1 分录不在新拒绝面内。
8. QQ 不为宠物购买新增专门处理；普通 QQ `deduct` 不改变宠物状态。设备侧 `buy_pet_item` 不得成为可本地执行动作。
9. 本包可独立证明云端状态机、原子性、帧序、注入与 QQ/CLI 行为，但不能据此宣称首页表情、购买确认窗、成交演出、盖章或删除提示已经可见。
10. 若实现期发现需要修改 `docs/contracts/**`、改变冻结帧序或推翻上述不变量，立即停止该方向并走 `/arch-change`，不在包内自行扩契约。

## 可行性判据

- 状态持久化、原子写、确认环、故事归档、摘要注入和 QQ 记账均有仓内先例；本批不引入新外部服务、新后台调度器或旧数据迁移。
- 状态下降由读取时按时间戳现算完成，测试可注入时钟；不依赖真实等待三天。
- 购买预览只读、确认后才写，pending 继续按连接易失持有；取消、超时、断网和异常都可以在不写状态文件的条件下验证。
- 需求、架构、契约与 ADR 锚点齐备，没有待裁的产品方向。若真机调优需要改时长，只改冻结方案已授权的初值，最终数值由固件收口包登记回填需求与架构。

## 验收方向（非冻结，供 acceptance-author 反查）

### A. 状态、时间与商品效果

- A1：首次或升级后读取从三项全满开始；普通读取、加分、扣分和删除均保留 `pet`。
- A2：吃饱、开心、干净按各自时间基准与玩耍计数现算，状态优先级与冻结需求一致；时钟回拨时三项均不因负流逝变差。
- A3：冬眠读取时开心与干净停在进入冬眠时的水平；冬眠三天后买小鱼干，吃饱回满，开心与干净从冻结水平继续计时。
- A4：初始化失败后只发生单件商品购买时，三个时间戳都补成确定值；冬眠中买罐头时开心时间基准等于当下，不进入未来。
- A5：同一连接连买两次牛奶，第二笔照常成交且账本有两条分录；好无聊时买牛奶使开心回到有点无聊，开心已满时买牛奶只让吃饱回满。
- A6：五件商品价格与效果逐项核对；已饱、已开心、已干净、冬眠中买玩具或洗澡、余额不足、断网等拒绝均有如实语音且账本与宠物状态不变。
- A7：购买入口抛异常时账本与宠物状态均不变，没有中间态；同一 `command_id` 重放只生效一次。

### B. 故事加分与盖章数据源

- B1：十分钟内实际入册两篇故事各加 1 分，不被普通语义去重吞掉；同一 `saved_id` 重放不重复加。
- B2：故事删除不减积分，星星篇数语义不变；故事 +1 分录本身仍可删除，删除后余额减 1。
- B3：加分失败时故事仍入册，`story_text` 不带 `points_award`；只有实际加分的正文帧才带该键，供固件包显示「积分 +1」。

### C. 购买确认、成交帧序与来源门禁

- C1：front 收到 `buy_pet_item` 后只按目录与只读状态构造确认帧，显示所需商品名、固定价与买后余额；模型不产这些数值。
- C2：取消、超时、畸形意图和迟到回执均不写账；pending 不落盘、不跨连接恢复。
- C3：成交推送恒为 `points_home(restore)`、空 data `home`、演出 `home`；从任何页面发起的购买都先收到回首页帧。
- C4：巡检比较基准在推演出帧前更新，演出期间不被状态帧覆盖；状态帧本身不抢前台。
- C5：引擎来源携带 `buy_pet_item`、`data.pet`、`points_award` 或其他 front 专属写入键时被拒转；设备/引擎不能自行执行购买或伪造演出。
- C6：普通语音 `deduct` 与 QQ `deduct` 均不改宠物状态；普通扣分成交后的既有积分页落点不变。

### D. 宠物摘要与提示词

- D1：front 从权威状态派生独立 `kidpal_pet_summary` 帧，对所有页面发起的会话注入，成交后重新注入。
- D2：`connection.py` 将摘要填入 `server/deploy/kidpal-agent-prompt.txt` 的 `{{pet_summary}}`，课表与积分摘要原行为保持绿，不混用语义。
- D3：提示词只让模型产商品薄意图、按摘要回答状态、如实转述拒绝；不得生成价格、预宣买到或删除成功。
- D4：工作区 AGENTS、QQ 写入技能和 `manifest.yaml` 的内容源与部署登记一致；QQ 不新增宠物购买命令。

### E. 删除拒绝与兼容面

- E1：设备、QQ、CLI 删除购买分录均被拒；余额、宠物状态、分录列表、revision 不变，回执带拒绝标记或普通文字说明。
- E2：设备删除被拒后，front 重推的 `points_ledger` 恰带 `delete_refused=<待删 id>`，其他账本帧不带。
- E3：本批之前事由写「给小伴买」的旧扣分、语音或 QQ 普通扣分产生的未登记同事由分录仍可删除；故事 +1 分录仍可删除。
- E4：`server/acceptance/test_points_deduct_confirm.acceptance.py` 第 30、1011 行与 `server/acceptance/test_session_end_intent.acceptance.py` 第 337、347 行的四类旧注释随本包刷新为五类；这属于文字同步，不替代任何行为断言。
- E5：既有 view 白名单基数 10、普通 add/deduct、确认重发与对账、删除重算、QQ 查账和课表/积分摘要注入保持绿。

## demo 证据形态

- 新增云端验收与单元测试：以临时状态文件、注入时钟、假设备 WebSocket 与假引擎腿驱动，不依赖真实三天等待。
- 原子性证据需同时观察分录、余额、revision 与完整 `pet` 状态，不能只查一个返回值。
- 帧序证据需记录设备腿实际收到的帧列；来源门禁要证明 `buy_pet_item` 是因命中决定类而被拒，不因未知动作的兜底偶然变绿。
- 变异证据由 acceptance-author 选点、builder 实跑；重点覆盖短窗豁免、重放幂等、单边写入、冬眠时钟、演出帧序、删除拒绝和摘要占位。
- live-manual 只证明云端部署、QQ/CLI 与重启持久化等云端可观察项。孩子可见的十条真机结果统一由固件包承接，不用本包 host 结果替代。

## 交付与启动边界

- exitCriteria 的权威列表见 `taskpackage.json`；正式 acceptance 冻结后须能逐条反查上述方向与架构 §5.10。acceptance-author 还须覆盖需求 S-F7.4 的答复文字上屏与断网安抚、S-F7.1 的不主动催促、S-F7.3 补充规则的同名覆盖重存幂等，不得只核架构 §5.10。
- 本包 `docsSyncRequired=false`；不得写 `docs/contracts/**`。真机调优数值的文档同步由固件收口包统一承担。
- 启动前置、门 1、专用 base ref 与 261128 批远程发布顺序见 `launchPreconditions`。本拆包不启动开发循环、不建 worktree、不部署 live。
