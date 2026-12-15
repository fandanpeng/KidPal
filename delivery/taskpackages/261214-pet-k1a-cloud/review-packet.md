# Review Packet · 261214-pet-k1a-cloud（integrator，2026-12-15）

> 等待 supervisor 裁断。本包未 push、未合并；合并门由 supervisor 复核，高/critical 升级人类。

## Change Size
- Files changed: 20（changeManifest 对账全绿；工作树另含任务包目录制品与 `delivery/taskpackages/current/` 投影）
- Net diff: 实现面约 +2837 / −207 行（9 生产文件 + 3 单测 + 3 相邻验收注释/夹具刷新 + 1 新冻结验收件）；制品面另计
- Scope: server/gateway（points.py 执行器、display_schema 门禁、front_app 前端）、server/deploy（引擎补丁 connection.py、提示词、工作区 AGENTS、QQ skill、manifest）、server/tests + server/acceptance
- Split recommendation: 无需拆分——单包内聚（宠物云端闭环一个语义单元），文件面与固件包零交集

## 范围圈定（final 相位）
- test-scope 清单落盘路径：`delivery/taskpackages/261214-pet-k1a-cloud/test-scope-final.txt`（18 件 = 本包 acceptanceTestsFile 3 ∪ impactedTestsSeed 13 ∪ 共享 seam 相关 5 ∪ 单测余量 1，部分交集）
- 圈定方法与降级留痕：detect_changes 对 committed diff（base=main，merge_base 9df45f65）返回 0 条——本包改动全部在工作树未提交，committed diff 不含实现面，detect_changes 不适用；按三分法降级路径执行：per-Pod 图索引可用（trace_path 抽查 `points.read_state` inbound 17 callers = front 七函数 + points 十二函数，与共享面圈定一致）+ 全仓 grep「读共享面的验收件与单测」实证合成。降级如实留痕，未虚报机械核对，未默认全量、未缩到只剩本包档。

## Verification Evidence
- Structural gates: final 第 3 轮（`--evidence-mode=round --phase=final --round 3 --invocation-id 77d1e487-decf-4232-bf04-1ebace7034ac`）十闸全绿——taskpackage-required / change-manifest / firmware-build（真编译 build-pass，41s）/ contract-lint（仅既有存量 warning：归档合同包相对链接断链，与本包无关）/ acceptance-coverage（EP-A1..E2 20 条全覆盖）/ mutation-check（20 条敏感全登记）/ docs-sync（not required PASS）/ security（not required PASS）
- Acceptance/unit/api/ui/e2e: unit 闸 434 passed / 3 deselected / 15 subtests（126s）；acceptance 闸 scope 18 件 255 passed / 3 deselected / 15 subtests（90s）；离线基线 620 passed / 0 failed 保持
- Security gate: securityReviewRequired=false（闸 PASS）
- Mutation check: 20/20 验收条目有真实实跑变异证据（builder 第 3 轮 9 点 + 修订窗口加强点 A5b/A2b/C4 + planner 补充变异 10 点），全部逐字节复原、无残留；EP-C4 修订前变异事后等价（30 passed 未转红）如实留痕并改用机制级顺序锚重证
- Docs sync: not required（需求 v1.79 / 架构与契约 / ADR-023 先于实现 frozen/landed）；`docs-delta.md` = none，附六点锚点核查表（架构文档 §5.1.2 / §5.4 / §5.5.5 / §6.5-F 已含全部设计描述，无追平项）
- 证据路径：`delivery/taskpackages/261214-pet-k1a-cloud/verifier-evidence/rounds/r3.json`（bearing fact，factOk=true，verifier-evidence-check PASS）；`verdict.json` + `verification.json` 为 advisory 投影

## 演示证据与本包目的的对账（承重要求①）
- 本包的演示证据形态 = 离线验收对临时目录积分状态副本与替身链路（假设备 WebSocket + 假引擎腿 + 注入时钟）真跑，断言账本字节、宠物状态、帧序列与退出码。**该证据与本包目的（云端执行器行为、原子性、帧序、注入与删除拒绝的云端半）一致**。
- **真机 / 真实 QQ / 真实模型遵循度未验证**，如实写为未覆盖：设备端 points_confirm 解析与确认窗渲染、QQ 真实链路、模型在提示词纪律下的实际行为均不在本包演示证据内。去向 = 固件包 `261214-pet-k1b-firmware` 的真机联合轮（其相位前置 = 本包 merged 且云端 live）与 live-manual 相位。

## 未被验收断言覆盖的设计面（承重要求②）
1. 与真实设备端 `points_confirm` 解析器的字节级互通（离线件只对 schema floor 与假设备腿断言；解析器对端在 PET-K1b）。
2. 模型在提示词纪律下的实际行为遵循度——实际不调用 ask_user、不编造价格/事由、不预宣买到（静态提示词 + 文本断言只证明纪律面在位，不证明模型遵循）。
3. 线上部署铺放后的一致性（manifest 锚集为离线核验；未连接服务器、未做任何线上操作）。
4. 设备端收到 `delete_refused` 后按精确匹配退出删除确认态的实机行为（离线只断言帧携带该键且恰一帧）。
5. 冬眠/状态阶梯时长与话术的真实体感（注入时钟现算；真实三天等待与调优数值归固件收口包登记）。
6. 宠物摘要注入在真实引擎（OpenClaw 部署副本 connection.py 落地后）的填充与缓存边界行为（离线用引擎替身腿验证协议形状）。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| server/gateway/front/front_app.py:3800 | 巡检固定间隔常量、无抖动/自适应（存量标记，本包仅在相邻函数并列加宠物观察拍，未改该常量语义） | 接线周期由部署面 GAP-EP-4 定值时一并定频 | no-trigger |
| server/deploy/engine-patch/connection.py:1606 | few-shot 段悬空 tool_calls 补位（存量标记，本包未触碰该段） | 出现第二个动态 few-shot 源时抽象 | no-trigger |

（本包新增代码无 `minimal:` 标记；无新增简化债务。）

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | server/gateway/front/front_app.py（`_consume_buy_pet_intent` 推送失败分支 ~L1470；`_handle_points_confirm` 正常确认/取消路径） | 购买 pending 消费/丢弃的常规路径不摘平行登记 `_PENDING_UPSTREAM` 里的 cid 条目（仅 sweep 超时路径 `_pending_upstream_pop` 摘除）；推送失败分支也只弹 pending 本体 | changed-code hunk + deletion test：条目随连接生命周期有界（WeakKeyDictionary 按连接回收），无行为影响（确认环消费按 pending 闭集，不读平行登记）；复杂度随连接消失，不值得为摘除加同步点 | 不修；登记为已知有界残留，连接回收即消失 |
| FYI | judgement-call | server/gateway/points.py（`ensure_pet_bootstrap` / `buy_pet_item` / `award_story_points` 等新增日志） | 新增日志沿用文件既有惯例以 `uuid.uuid4().hex` 现生成 corr_id 占位（与 add/deduct/delete 既有函数一致）；front↔points 的关联靠 front 侧日志（含真实 corr_id）承载，points 侧不透传 | changed-code hunk + 既有文件约定（全文件同一形态）；非本包引入的新缺口 | 无动作；若日后做跨层 correlationId 透传，属全文件统一改造，另立条目 |

无 BLOCKING、无 SHOULD finding；结构闸 PASS/FAIL 不复述为 finding。

## Five-Axis Review
1. **Correctness**：状态阶梯与优先级（冬眠>好饿>脏兮兮>好无聊>有点饿>有点无聊）逐档对照需求 F7 冻结初值实现（`derive_pet_state` 纯函数、负流逝钳零、冬眠冻结参考点 = 进入时刻、唤醒先冻结换算再商品效果、部分初始化基准不落未来）；购买判据顺序「可改善 → 冬眠限制 → 余额」在 preview 与真写共用 `_pet_purchase_judge` 单源；原子性 = 分录+pet+purchase_ids+回执一次 `_write_state`；传输幂等（command_id / saved_id 回执）先于业务判据且豁免短窗去重——与 EP-A1..E2、PET-CLOUD-E1..E6 逐条对得上。时钟回拨、畸形宠物状态 fail-loud、旧状态文件兼容均有断言。
2. **Test quality**：新冻结验收 30 条 + 三件单测扩展断言真实行为（账本字节、分录链重算、pet 状态、帧序列、退出码、pending 形状 dumps 校验），非只查返回值；20 条变异证据全部真实转红且逐字节复原；EP-C4 修订前的「事后等价变异」如实留痕并改机制级顺序锚重证——测试判别力可信。
3. **Contract/boundary safety**：契约面零改动（白名单恒 10、零新增 view、零新增上行消息；`buy_pet_item` 进决定类、`points_confirm.item_name` / `story_text.points_award` / `points_ledger.delete_refused` / `home.data.pet` 均为契约已登记的 additive 可选键）；来源门禁 front 专属键拒绝理由落在具体键语义、非 unknown 兜底；SELF_PUSH_EXEMPT 零改动；`buy_pet_item` 决定类恒拒透传（含 self_push）。无绕过 contracts 的本地类型、无循环依赖、无跨层调用（connection.py 纯管道零 gateway import）。
4. **Operability/security**：无新增外部依赖；文件锁与原子替换复用既有 `_critical`；引擎腿摘要帧「已消费即 return True」绝不送 LLM（与课表/积分同层同纪律）；front 专属写入键来源门禁防设备/引擎伪造演出与购买；拒绝路径零写入；删除拒绝 fail-closed 不 bump revision；日志无敏感信息；pending 不落盘、不跨连接。
5. **Maintainability/simplicity**：复用既有接缝（单 writer、确认环、摘要占位管道、删除执行器锁内收口），无重复实现（`PET_ACT_BY_ITEM` front 只读引用 points.py 同表，不另立第二份）；新增代码局部、注释充分；唯一抽象新增（`_PENDING_UPSTREAM` 平行登记）有明确动机（pending 条目保持纯 JSON 形状供 dumps 校验）；无过早抽象。

## UI design-review 证据
不适用：TaskPackage `uiuxRequired=false`（纯云端与部署声明面切片，不产视觉制品；正式 V10 图由固件包消费）。

## 设备轮证据
未触发：`deviceOutcomeGate.required=false`（本包是 L0 云端切片，真机消费端十条由固件包统一承接）。none。

## Residual Risk
- Known limitation：演示证据全部离线（见上方对账节六条未覆盖设计面）；真机可见结果（七表情、确认窗、盖章、删除提示）本包不宣称。
- Follow-up recommended：固件包 PET-K1b 真机联合轮承接对端互通与可见行为验证；部署时按「先烧固件后部署云端」顺序（F_old+S_new 缺陷翻版由部署序排除——本包 manifest 锚与提示词已就位，引擎副本 connection.py 随部署铺放）。
- Human decision needed：无本包级事项；远程发布与真机轮授权按既有 workstream 节奏另行发起。
- decisionCoverage 检查：D-1..D-15 全部 landsIn = exitCriteria 或 `package:261214-pet-k1b-firmware`，无 `landsIn: dropped` / `risk-accepted` 条目，无遗留风险接受清单。
