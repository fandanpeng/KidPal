"""Frozen acceptance tests — TaskPackage 261214-pet-k1a-cloud（电子宠物云端闭环 · server 面）。

承载 story = S-F7.1（看小伴状态与冬眠）AC1–AC7 的**云端状态半**、S-F7.2（给小伴买东西）
AC1–AC8 的**云端确认/购买/账本/删除半**、S-F7.3（讲故事挣积分）AC1–AC5 的**记账半**、
S-F7.4（问小伴状态）AC1–AC4 的**摘要与提示词半**，并保持 S-F2.4 / S-F6.2 / S-F6.3 / S-F6.4
的既有边界（QQ 不为宠物商品做专门处理、购买分录不可删、普通扣分不改宠物状态）。

上游冻结 = delivery/workstreams/261213-electronic-pet/PROPOSAL.md（FROZEN v0.2，D-1..D-15）
+ delivery/review/261213-arch-review-electronic-pet/PROPOSAL.md §5.10（交给实现包的断言）
+ 契约 docs/contracts/interface-contract.md §1.3⑥ data.pet / §1.3⑧ delete_refused /
§1.3⑨ item_name / §1.4 buy_pet_item（五类网关决定类）/ §1.5 第 3、7 条 / §四（均 2026-12-13
frozen landed）+ docs/requirements.md v1.79 F7 引言（状态阶梯初值 + 商品与固定价格表）+
docs/architecture.md §5.4（写入约定）+ ADR-022（amend）/ ADR-023 + 本包 plan.md
（验收方向 A1–A7 / B1–B3 / C1–C6 / D1–D4 / E1–E5）。

Scope of record（acceptanceRef EP-*；对应 plan 验收方向 A/B/C/D/E 与 exitCriteria
PET-CLOUD-E1..E7 的逐条映射见文末 Coverage map）:
  EP-A1 pet 同时进 _load_full 读取白名单与 _write_state 落盘白名单；首次读取/升级
        三项全满确定初值；任意既有 add/deduct/delete/target 写入后 pet 仍保留（PET-CLOUD-E1）。
  EP-A2 derive_pet_state 纯函数按注入时钟现算：吃饱/开心/干净各档、face 闭集与
        优先级（冬眠>好饿>脏兮兮>好无聊>有点饿>有点无聊>都没问题）、时钟回拨按零
        （负流逝不变差）（PET-CLOUD-E1；S-F7.1-AC1/AC2；§5.10 O-a/O-c）。
  EP-A3 冬眠冻结：开心/干净停在进入冬眠时刻的水平不随等待下降；买小鱼干唤醒回满、
        两项从冻结水平继续计时（唤醒前移睡眠时长）（PET-CLOUD-E1；§5.10 v0.2 F3）。
  EP-A4 旧状态文件/初始化失败后首次单件购买补齐三个时间基准（不存在恒当「当下」的
        缺席时间戳）；冬眠中买罐头开心基准=当下不落未来（PET-CLOUD-E1；§5.10 O4/O-a）。
  EP-A5 五件固定价商品目录单源；连买两次牛奶两笔分录；好无聊+牛奶→有点无聊；
        开心已满+牛奶只补吃饱（PET-CLOUD-E2；§5.10 v0.2 R1-F3/R2 复核）。
  EP-A6 全部业务拒绝（已饱/已开心/已干净/冬眠买玩具洗澡/余额不足/牛奶罐头双满）
        结构化说出原因、零扣分、零宠物状态变化、零中间态；判据顺序
        可改善→冬眠限制→余额（PET-CLOUD-E2；D-8；S-F7.2-AC2/AC3）。
  EP-A7 购买执行器抛异常账本与宠物状态原子不变；同一 command_id 重放只生效一次
        （PET-CLOUD-E3；D-12）。
  EP-B1 故事专用加分入口豁免十分钟短窗去重：两篇各 +1；同一 saved_id 重放不重复加
        （同名覆盖重存幂等）（PET-CLOUD-E3；D-1；S-F7.3-AC1/AC3 与补充规则）。
  EP-B3 加分失败不回滚已入册故事且 story_text 不带 points_award；只有实际加分的
        正文帧带正整数 points_award（PET-CLOUD-E3；D-3；S-F7.3-AC5/S-F2.4-AC1）。
  EP-C1 buy_pet_item 薄意图截获 → 只读预览构造确认帧（item_name/固定价/事由/买后余额），
        模型不产价格与事由（载荷塞错价被忽略）；拒绝沿说出原因零写账
        （PET-CLOUD-E4；D-7/D-14；S-F7.2-AC1/AC4）。
  EP-C2 取消/超时/跨连接/迟到回执不写账；pending 不落盘不跨连接恢复
        （PET-CLOUD-E4；S-F7.2-AC4；ADR-022 ⑤）。
  EP-C3 成交推送帧序恒为 points_home(restore) → 空 data home → 演出 home(act)，
        从任何页发起都先回首页；act 闭集与商品映射正确
        （PET-CLOUD-E4；§5.10 v0.3 F2；ADR-023 ⑦）。
  EP-C4 巡检比较基准在推演出帧之前更新（成交后巡检零帧）；状态变化时推恰一帧
        home data.pet 状态帧且不携带任何催促语音（PET-CLOUD-E4；§5.10 F2(c)；
        S-F7.1-AC6 不主动催促的机械半）。
  EP-C5 来源门禁：引擎来源携带 buy_pet_item（命中决定类而非 unknown 兜底）、
        home.data.pet、story_text.points_award、points_ledger.delete_refused、
        完整 points_confirm 一律拒转；self_push 放行三件 front 专属键并校验形状
        闭集；VALID_VIEWS 恒 10；SELF_PUSH_EXEMPT 零改动（PET-CLOUD-E4；D-14）。
  EP-C6 普通语音 deduct 与 QQ CLI deduct 均不改宠物状态；pending 按种类分派
        （购买与扣分互不串味）（PET-CLOUD-E4；D-6/D-9；S-F6.4 补充规则）。
  EP-D1 front 从权威状态派生独立 kidpal_pet_summary 帧注入所有合法来源页会话、
        成交后重注；摘要含三项状态与冬眠事实、不含价格（PET-CLOUD-E5；D-10）。
  EP-D2 connection.py 认领 kidpal_pet_summary 帧并填充 {{pet_summary}} 占位，
        schedule→points→pet 三占位串联互不清除；prompt.txt 三占位齐备
        （PET-CLOUD-E5；ADR-023 ⑧）。
  EP-D3 工作区 AGENTS.md 宠物回合纪律、QQ skill 删除拒绝与无宠物命令、
        manifest 部署登记一致（PET-CLOUD-E5；D-3/D-4）。
  EP-E1 执行器删除入口对 purchase_ids 命中 fail-closed：deleted=false + undeletable
        标记、余额/宠物状态/分录列表/revision 不变；CLI delete 子命令同步拒绝；
        故事 +1 分录仍删且余额减 1；本批前「给小伴买」旧扣分与未登记普通分录仍可删
        （PET-CLOUD-E6；D-15；S-F7.2-AC8）。
  EP-E2 设备删除被拒后 front 重推的 points_ledger 帧恰带 delete_refused=<待删 id>，
        其他账本帧不带（PET-CLOUD-E6；§5.10 v0.4）。

===========================================================================
FROZEN OFFLINE CONTRACT（builder MUST implement；纯 python / 离线可跑 / 导入期零网络 I/O）

  A) server/gateway/points.py（宠物状态、商品目录、购买与故事加分单源）
     - `pet` 同时进 _load_full 读取白名单与 _write_state 落盘白名单（只加一侧 = 普通积分
       写入丢宠物状态，EP-A1 双向钉死）。pet 内含 purchase_ids（购买分录登记表，ADR-023 ⑩）。
     - `PET_ITEMS` 商品目录常量：五件，id 闭集 fish/milk/yarn/can/bath，展示名
       小鱼干/牛奶/毛线球/罐头/洗澡，固定价 1/2/3/5/5（需求 F7「商品与固定价格」表冻结初值）。
     - `derive_pet_state(pet, now)` 纯函数（零 IO）：入参 pet = 存储形状
       {last_fed_at, last_played_at, last_bathed_at: ISO 带时区字符串, play_count: int,
        purchase_ids: list}；时间戳缺席/None = 按当下解释（三项全满）；返回 dict 至少含
       {"face": 闭集 {happy, wilted, dirty, sleeping}, "bubble": 非空 str}；「当下−时间戳」
       为负（时钟回拨）一律按零处理。分档口径 = 需求 F7 状态阶梯（初值）：
       吃饱 <1 天饱 / 1–2 天有点饿 / 2–3 天好饿 / 满 3 天冬眠；开心 玩后 <2 天满 /
       2–4 天有点无聊 / ≥4 天好无聊；干净 玩满 2 次（自上次洗澡）或距上次洗澡满 3 天 = 脏兮兮。
       有点饿/有点无聊 face = happy（与三项都好共用，靠气泡区分）；好饿/好无聊 = wilted；
       脏兮兮 = dirty；冬眠 = sleeping。优先级 冬眠>好饿>脏兮兮>好无聊>有点饿>有点无聊>都没问题。
       气泡文案 = 需求阶梯表逐字：开心「我今天很开心！」/ 有点饿「肚子有点咕咕叫」/
       好饿「我好饿呀，想吃小鱼干」/ 有点无聊「陪我玩一会儿嘛」/ 好无聊「好无聊，陪我玩嘛」/
       脏兮兮「我想洗澡澡」/ 冬眠「Zzz… 我在冬眠，买点吃的叫醒我」（文案调优须走
       tighten-only 修订窗口，非静默放宽）。
     - `read_pet_state(path, *, now=None)` 只读接口：pet 缺席（旧状态文件/新设备）=
       返回确定初值 {last_fed_at=now, last_played_at=now, last_bathed_at=now,
       play_count=0, purchase_ids=[]} 的存储形状（普通只读不落盘）；pet 在场 = 原样返回；
       畸形 pet fail-loud（不静默重置）。
     - `ensure_pet_bootstrap(path, *, now=None)` 幂等初始化：pet 缺席 → 一次原子写补
       三时间戳=now + play_count=0 + purchase_ids=[]；pet 在场 = 原样返回不重写
       （升级/新设备三项全满，S-F7.1 补充规则）。
     - `preview_pet_purchase(path, item_id, *, now=None)` 只读预览（state 字节不变）：
       复核判据顺序 = 商品能否改善状态（含牛奶/罐头「两项都满才拒」human 裁定）→
       冬眠限制（冬眠中买 yarn/bath 拒、买 fish/milk/can 唤醒放行）→ 积分是否够；
       拒绝以结构化异常（PointsReject 家族，code + 可播报真实数值/原因）上抛；
       通过 → dict 至少含 {item_id, item_name, price, reason=f"给小伴买<展示名>",
       balance, balance_after}。
     - `buy_pet_item(path, item_id, *, now=None, command_id=None)` 专用写入入口
       （与 preview 同判据、临界区内重读重判）：拒绝同 preview；成交 = 追加 delta=−price
       六键分录（reason=f"给小伴买<展示名>"）+ 按架构 §5.4 写入约定改写宠物时间基准
       （fish/milk/can: last_fed=now，milk 另把开心基准向现在拨回一档封顶当下，
       can/yarn: last_played=now，bath: last_bathed=now 且 play_count=0，yarn 另
       play_count+1）+ 冬眠唤醒时先把开心/干净基准前移睡眠时长再由商品效果覆盖 +
       分录 id 登记进 pet.purchase_ids + 存 command_id 回执，**一次 _write_state 原子替换**
       ——执行器内任何异常不得留下单边写入。传输幂等检查先于业务判据与短窗去重
       （**跳过短窗语义去重**，连买两次牛奶是真实意愿）；同 command_id 重放返回首次结果。
       返回 dict 至少含 {item_id, item_name, price, entry(六键), pet(成交后存储形状),
       balance_after}。
     - `award_story_points(path, saved_id, *, now=None)` 故事专用加分入口：加分 1 分、
       reason = "讲了个故事"、command_id 以 saved_id 派生（前缀形态归实现）、**豁免
       十分钟短窗去重**；返回 dict 至少含 {"awarded": bool}——首次写入 awarded=True，
       同 saved_id 重放（同名覆盖重存）awarded=False 且不重复加分（S-F7.3 补充规则）。
     - 删除入口 `_delete_entry_locked`：在存在性确认之后查 pet.purchase_ids，命中即
       **deleted=false + undeletable 标记（值含 pet_purchase 语义）**、零写入、不 bump
       revision；未登记分录照常可删。CLI `delete` 子命令的回执行在该分支追加
       `undeletable=` 键（值同语义），exit 0（幂等 no-op 族，非语义拒绝）。

  B) server/gateway/front/front_app.py（薄意图确认环、成交帧序、摘要注入、删除拒绝帧）
     - `_POINTS_CONTROL_ACTIONS` 增 buy_pet_item（保留 add/deduct/redeem 既有成员）。
     - `_consume_points_intent` 对 buy_pet_item：`item` 不在五件闭集 → 不产生购买动作
       （返回 True 已消费，零帧零写）；在闭集 → preview_pet_purchase 只读预览，拒绝沿
       注入恰一次结构化语音（不建 pending、不推帧、不写账），通过 → 建本连接 pending
       （条目须携带商品 id 与种类标记，供回执分派）、**载荷里的 points/reason 数值一律
       忽略**（价格取目录、事由 front 生成）、经 _push_display_payload(self_push=True)
       下发恰一帧 points_confirm（五键 + item_name，无 restore）+ 同刻注入确认提示语；
       **零落账**（state 字节不变）。
     - `_handle_points_confirm`（经 _consume_kidpal_control）：按 pending 条目种类分派
       ——购买条目 decision=ok → 交 buy_pet_item 执行 → 依次推送
       **points_home(data.restore=True) → 空 data home → home(data.pet 带 act)**
       三帧（act 闭集 eat/play/bath，映射 fish/milk/can→eat、yarn→play、bath→bath），
       并在推演出帧**之前**把本连接的积分观察基线与宠物 (face,bubble) 基线都更新为
       成交后状态（演出期间巡检零帧）；取消/超时/不在 pending 集合 → 零落账 + 一句
       轻回应；pending 不落盘、跨连接不恢复（ADR-022 ⑤）。
     - 巡检：run_points_observe_once / _observe_points_revision 在既有 (revision, entry_count)
       观察之外并列现算宠物 (face,bubble) 独立 per-connection 基线，变化时经
       _push_display_payload(self_push=True) 推恰一帧 home data.pet 状态帧（不带 act、
       不携带任何催促语音——S-F7.1-AC6 机械半）；无变化零帧。
     - 摘要：_consume_kidpal_control 的 kidpal_session_ctx 分支对**全部合法 source_page**
       （home/schedule/story/story_cover/points_home/points_ledger）向引擎腿注入内部帧
       {"type": "kidpal_pet_summary", "summary": <str>}（独立第三占位管道，不借课表或
       积分摘要承载——ADR-019/023 ⑧）；摘要由 points.py 权威状态经 derive_pet_state
       派生，含吃饱/开心/干净三项状态与冬眠事实（不只含最高优先级气泡）、不含价格；
       购买成交后向 pending 保存的本连接引擎腿重注一次。
     - 删除拒绝帧：_consume_kidpal_control 的 kidpal_points_delete 分支在回执带拒绝
       标记时照常重推两帧对账（points_home restore + points_ledger restore），且
       **仅该 points_ledger 帧附 data.delete_refused = <待删分录 id>**；其余任何账本帧
       不带该键。front 的连接期初始化在恢复推送前经 points.py bootstrap 补齐 pet。

  C) server/gateway/display_schema.py（来源门禁与形状 floor）
     - GATEWAY_DECISION_CONTROL_ACTIONS 增 buy_pet_item（四→五；SELF_PUSH_EXEMPT_
       CONTROL_ACTIONS 零改动 {start_organizing, end_session}）；VALID_VIEWS 恒 10。
     - home 完整形状 floor 增认可选 data.pet：dict，face ∈ 闭集
       {happy,wilted,dirty,sleeping}，bubble 为 str，act 可选 ∈ {eat,play,bath}；
       畸形（face 出闭集 / pet 非 dict）拒绝。
     - story_text 增认可选 points_award：正整数（bool 排除）；非正/非整数拒绝。
     - points_ledger 增认可选 delete_refused：非空字符串；非字符串拒绝。
     - **front 专属键来源门禁**：home 带 data.pet / story_text 带 points_award /
       points_ledger 带 delete_refused 的帧在 relay（self_push=False）路径一律拒转，
       self_push=True 放行（floor 照跑）——拒绝理由须体现 front 专属键/来源门禁语义，
       不得落 unknown view 兜底。

  D) 部署声明面
     - server/deploy/engine-patch/connection.py：新增 "kidpal_pet_summary" 认领缝
       （存会话态 + 占位回填，kidpal_schedule_summary/kidpal_points_context 同型管道，
       零宠物业务解析）；"{{pet_summary}}" 占位字面在位；change_system_prompt 按
       schedule → points → pet 串联填充（三占位互不清除）。
     - server/deploy/kidpal-agent-prompt.txt：动态 context 块增「宠物摘要：{{pet_summary}}」
       行（{{schedule_summary}} / {{points_summary}} 原样保留）。
     - server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md：宠物回合纪律在位
       （购买只产 buy_pet_item 薄意图不产价格事由、按宠物摘要如实回答、不主动提醒
       或催促、讲故事不发 add_points、不得宣称已删除购买分录并说明
       「买东西的记录不能删哦」）。
     - server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md：
       undeletable 标记处理 + 固定文案「买东西的记录不能删哦」在位；不新增宠物购买
       命令（buy_pet_item 不入 QQ 命令面）。
     - server/deploy/manifest.yaml：changeManifest 六件部署文件的登记条目在位。

Shape authority = 契约 §1.3⑥/⑧/⑨ + §1.4 buy_pet_item 行 + §1.5 第 3、7 条 + §四 +
需求 v1.79 F7 引言（状态阶梯与商品表初值）+ arch §5.4 写入约定 + ADR-022 amend / ADR-023 +
PROPOSAL §5.10。本件不新增 view、不新增上行消息、不扩白名单基数（10 恒定）——全部 additive。

===========================================================================
契约条目 ↔ 验收断言 的强度申报（acceptance-evidence「契约条目 ↔ 齿 的强度申报」节）：

| 契约 / 决策条目 | 承载断言 | 性质档 |
|---|---|---|
| 契约 §1.3⑥ data.pet 字段约束（face 闭集 / bubble / act 闭集 / 两种帧不抢前台） | test_ep_a2*（闭集真跑）+ test_ep_c3（act 真帧）+ test_ep_c5b（floor 真门） | 行为级 + 机制级 |
| 契约 §1.3⑥ 生产纪律（pet 只由 front 依 points.py 产生、引擎来源拒转） | test_ep_c5（relay 恒拒真门） | 机制级 |
| 契约 §1.3⑨ item_name（购买确认帧、复用同一确认环） | test_ep_c1（五键+item_name 真帧）+ test_ep_c2（取消/超时/跨连接） | 行为级 |
| 契约 §1.3⑧ delete_refused（可选键、仅被拒删除的对账帧携带） | test_ep_e2（真帧恰带 + 其余帧不带） | 行为级 |
| 契约 §1.3④ story_text.points_award（确有新增分录才带） | test_ep_b3（真帧带/不带两向） | 行为级 |
| 契约 §1.4 buy_pet_item（薄意图、front 截获、判据在执行器复核、拒绝必须语音可见） | test_ep_c1*（截获+预览+拒绝语音）+ test_ep_a6（判据单源） | 行为级 |
| 契约 §1.4 表后段五个网关决定类 / §1.5-3 来源门禁 | test_ep_c5（决定类命中判别 + 双路径真门） | 机制级 |
| ADR-023 ① 状态同文件同 writer、读取时现算、写入约定 | test_ep_a1/a2/a3/a5（含时间基准改写逐项） | 行为级 |
| ADR-023 ② 购买一笔原子写 | test_ep_a7（异常零单边写入） | 行为级 |
| ADR-023 ⑤ 幂等豁免短窗（购买 command_id / 故事 saved_id） | test_ep_a7b + test_ep_b1 | 行为级 |
| ADR-023 ⑥ points_award 只在真实加分时携带、失败不回滚 | test_ep_b3 | 行为级 |
| ADR-023 ⑦ 成交帧序 + 演出不抢前台（基准先更新） | test_ep_c3 + test_ep_c4 | 行为级 |
| ADR-023 ⑧ 独立宠物摘要占位 | test_ep_d1（真帧）+ test_ep_d2（源锚代理） | 行为级 + 源锚代理 |
| ADR-023 ⑨ QQ 不为宠物商品专门处理 / ⑩ 购买分录不可删 | test_ep_c6 + test_ep_e1/e2 | 行为级 |
| D-8 任何拒绝必须说出来 | test_ep_a6（结构化原因）+ test_ep_c1b（语音可见） | 行为级 |
| S-F7.1-AC6 / S-F7.4-AC2 不主动催促（机械半） | test_ep_c4（状态帧零催促语音）+ test_ep_d3（prompt 纪律源锚） | 行为级 + 源锚代理 |
| NFR-OFF-1 宠物购买断网边界（不暂存补记） | test_ep_c1c（执行器硬失败安抚零写） | 行为级（host 近似） |

弱于契约处（显式缺口，不得当已兑现）:
  GAP-EP-1 孩子可见结果（七表情渲染、确认窗样式、成交演出动画、盖章金币、删除固定
        提示条上屏）= 261214-pet-k1b-firmware 真机十条统一承接；本件只钉云端帧列与
        执行器语义，不得用 host 结果宣称任何设备可见效果（deviceOutcomeGate.required=false）。
  GAP-EP-2 S-F7.4-AC3 答复文字同步上屏（共享底座播报态）与 AC4 断网问答可见安抚 =
        固件半 + 真机轮；本件以「摘要注入（AC1 数据源）+ prompt 纪律（如实回答、
        缺席诚实）」承载云端半，模型实际应答行为 offline 不可机判。
  GAP-EP-3 首页表情随时间变化的连接期合并 home upcoming+pet 帧与 front self_push
        通路选择 = 技术方案 advisory；本件钉「状态变化推恰一帧 home data.pet 状态帧」
        的行为本体，不钉连接期帧的合并形状（无课表模型环境无该帧可驱）。
  GAP-EP-4 巡检 tick 的真实接线周期 = 部署面；本件只钉单拍行为（run_points_observe_once
        既有先例同型）。
  GAP-EP-5 气泡文案逐字 = 需求 v1.79 状态阶梯表初值；话术调优属需求面变更，须走
        tighten-only 修订窗口更新本件，不得静默放宽。
  GAP-EP-6 时长阈值（1/2/3 天、2/4 天、玩 2 次）= 需求冻结初值；真机调优回填由
        固件收口包统一登记（taskpackage docsSyncReason），届时本件数值断言走
        tighten-only 窗口同步，非静默改判据。

行为等价假设（显式；不写即默认不成立）:
  EQ-1 「_consume_points_intent / _consume_kidpal_control 直调 = 泵上行/下行真实消费
        路径」（PDC EQ-1 / K5 同款驱动形态；购买另走 intent→ok 两拍直调验证确认环，
        relay 路径真实性由既有 pump 类冻结件与 EP-C5 门禁共同守）。
  EQ-2 「_push_display_payload 下发帧 = 设备实际收帧形状」（PDC EQ-2：kidpal/display
        mcp 信封 + view/data 双 String wire；对端解析器核过——points_page.c
        kidpal_points_confirm_parse 五键必带 + 未知键跳过（item_name additive 兼容）、
        mcp_server.cc DoToolCall 把对象 data 整体字符串化、protocol.cc
        SendKidpalPointsConfirm 上行只回 command_id+decision 字符串）。
  EQ-3 「测试直写 state 文件构造宠物存储形状 = points.py 白名单读写闭环后的同一文件
        语义」（仅用于构造非购买可达的状态组合；购买路径本身一律走执行器 API）。
  EQ-4 「注入 now=datetime = 读取时现算的真实时钟推进」（derive/pet 接口全部支持
        now 注入；禁 wall-clock 依赖验收）。
  EQ-5 「tmp 目录 state.json = /opt/kidpal/points/state.json 同一文件语义」。
  EQ-6 「monkeypatch pts._write_state 抛异常 = 持久化层硬失败」（购买临界区内的写盘
        失败形态；真实磁盘故障归 live-manual 云端可观察项）。
  EQ-7 「源码含 token/调用点在场 ≈ 运行时注入送达」（EP-D2/D3 源锚代理；运行时引擎
        渲染链 offline 不可证，K5 同款缺口申报，live 复证归固件包真机轮）。

fixture 自含性声明：全部断言自含 fixture（临时目录 state/story 文件、注入时钟 datetime、
  假设备 socket、假引擎腿、内嵌静态制品断言）；日期/时间真值 = 测试内显式构造的
  datetime（timezone.utc），零真实三天等待、零外部资产、零网络 I/O；front 离线装载走
  fastapi stub（PDC/K5 同款先例）。

Run protocol（offline；-m "not live" 可跑；文件名两点须 importlib 模式）:
  cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance/test_electronic_pet.acceptance.py
  （全量基线：cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance）

REVISION LOG
  2026-12-15 初版冻结（acceptance-author；EP-A1..A7 / EP-B1/B3 / EP-C1..C6 / EP-D1..D3 /
             EP-E1/E2 server 离线层）。授权载体三处并存：契约 §1.3⑥⑧⑨/§1.4/§1.5/§四
             （答为什么）+ workstream PROPOSAL D-1..D-15 与 arch-review §5.10（答授权哪个包）
             + 本包 plan.md「验收方向」A1–A7/B1–B3/C1–C6/D1–D4/E1–E5（答本包怎么钉）。
             红基线（冻结时点树，builder 未动工，2026-12-15 实跑）：
               命令 = cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance
               全量 = 29 failed（全为本件设计态红）/ 605 passed（既有 604 基线 + 本件
               must-stay-green 1 条 = EP-D3c manifest 部署登记在位）/ 9 deselected /
               45 subtests，零 error（§3 冻结即冒烟：执行通道 error 为零；§4 C 类实编：
               收集零错误、本件可编译）。
               单件 = python -m pytest -q --import-mode=importlib -m "not live"
               acceptance/test_electronic_pet.acceptance.py → 29 failed / 1 passed。
               成因单一（同因红映射）：宠物执行器缝缺席 —— points.py 无
               read_pet_state / ensure_pet_bootstrap / derive_pet_state / PET_ITEMS /
               preview_pet_purchase / buy_pet_item / award_story_points（23 条主红），加上
               前端与静态面缺席（buy_pet_item 未入 GATEWAY_DECISION_CONTROL_ACTIONS、
               front 无购买/摘要/删除拒绝接线、connection.py 与 prompt.txt 无
               {{pet_summary}} 占位、AGENTS/QQ skill 无宠物纪律 token）；
               逐字样例①："AssertionError: EP RED: points.py 无 read_pet_state —— 宠物
               执行器面该缝未落地（设计态红；FROZEN OFFLINE CONTRACT A 段）。"
               逐字样例②："AssertionError: 'buy_pet_item' not found in frozenset(
               {'start_organizing', 'deduct_points', 'add_points', 'end_session'}) :
               EP-C5 RED: buy_pet_item 未入网关决定类 —— 引擎来源同名 action 将落 unknown
               兜底被拒而非决定类门禁（拒绝理由错位，来源语义不可归因）。"
             敏感变异点预指名：① 短窗豁免（award/buy 绕过 _find_duplicate 豁免）；
             ② 重放幂等（buy/award 回执不记或不查）；③ 单边写入（分录与 pet 分两次落盘）；
             ④ 冬眠时钟（唤醒不前移睡眠时长 / 负流逝不钳零）；⑤ 演出帧序（三帧乱序或缺帧）；
             ⑥ 删除拒绝（_delete_entry_locked 不查 purchase_ids）；⑦ 摘要占位
             （prompt.txt/connection.py 占位或认领缝缺失）；⑧ 基线先更新（成交后巡检
             重推状态帧）；⑨ 决定类门禁（buy_pet_item 落 unknown 兜底）。
  2026-12-15 fixture 修复修订（acceptance-author 修订窗口；builder 动工前报告五对自相矛盾
             断言 escalation eventId d14f0972-44d6-4369-8b12-b975aba06c8b，planner 抽查
             矛盾 1/4 属实，本轮逐条复核矛盾 2/3/5 亦全部属实后修订。零断言放宽：只修
             fixture 与断言载体形态，断言语义方向不变，红因保持执行器/接线面缺席）：
             - 矛盾1/2：EP-A7b/A7a/A5b-case1/E1/E2 期望成交用例的「bootstrap 全满初值」
               fixture 与 EP-A6a 同形状拒绝期望自相矛盾（全满下判据层必拒，成交用例在
               实现落地后必失败或空过）—— 成交用例 buy 前改 _write_raw_state 饿档宠物
               （fed=T0−30h 有点饿可改善；A5b 另 played=T0−5d 好无聊，使两笔牛奶之间
               开心升一档后仍不满、第二笔照常成交）；A6a 拒绝面全满 fixture 不动。
             - 矛盾3：front 预览/巡检无注时钟口走 wall-clock，EP_T0 绝对时间戳 fixture
               使行为随运行日滑动（bootstrap 全满在任意运行日都使 fish 预览被拒）——
               C1a/C2/C3 三拍/C4 两拍/C6 购买拍/D1 摘要与成交拍 fixture 全部
               wall-relative 化（新增 _wall_now / _seed_hungry_pet 缝）；C1b 拒绝沿改
               bootstrap(now=None) wall 全满，拒绝期望任意运行日成立。
             - 矛盾4：EP-C4 巡检后 _speech_texts(up) 恒空断言与同 up 腿 intent 拍确认
               提示语（EP-C1a 钉的真值）冲突 —— 改增量式：巡检调用前快照 len，断言
               巡检后不增长；「状态帧零催促」本体保留、判巡检拍不新增语音。
             - 矛盾5：EP-A3 fixture last_bathed=T0−0.5d 使冻结水位=脏档，醒后前移睡眠
               时长（1d）仍脏，与 face==happy 及原注释自相矛盾 —— last_bathed 改
               T0+1d（晚于上次喂食、早于冬眠进入），冻结水位=干净（2d），醒后前移后
               2d 仍干净，「前移睡眠时长」口径原样成立且有点无聊气泡断言不变。
             - 矛盾6（本轮自查新发现，同族）：EP-A4a pet 键整体缺席 + 买罐头期望成交，
               与 derive「缺席时间戳按当下解释=三项全满」的判据面矛盾（全满下任何商品
               必拒，O4「下一次成交时补齐」永不触发）—— fixture 改「喂食基准在场且已
               饿、开心/干净两基准缺席」的部分缺席形态；§5.10 O4 补齐断言本体（缺席
               基准成交时被补成确定值、不落未来、登记 purchase_ids）逐字保留。
             修订后红基线（2026-12-15 实跑）：单件 29 failed / 1 passed / 零 error；
             全量 29 failed / 605 passed / 9 deselected / 45 subtests / 零 error ——
             计数与冻结时点逐字一致，红因结构不变（23 条执行器缝缺席 + 6 条 front/
             静态面缺席），无因 fixture 修订产生的语义性绿。
  2026-12-15 修订窗口第二轮（acceptance-author；builder 第 3 轮升级后，升级事件
             id b857e64d-de1a-488e-9552-0e399b7bf0ef：剩余红全部为验收夹具自身缺陷，
             实现侧无法在不改验收、不破坏冻结回归的前提下满足；planner 抽查属实后
             派本窗口。全部为 fixture 形态与断言载体修订 + 两处明确加强，零期望方向 /
             判别词 / 闭集变化）：
             - EP-A6：a6c/a6d 两处 `_seed_points(pts, state, 0, ...)` 建档调用删除 ——
               add_points 对 points=0 按冻结契约必须拒绝（同 changeManifest 回归件
               test_points_e2e_spike 780-782 行「points=0 未拒绝即红」），两处期望不可
               同时满足；紧接的 _write_raw_state 已直接构造零余额状态，语义不变。
             - EP-B1：`award(..., now=EP_T0 + 60)` 与重放拍 `EP_T0 + 120` 为 datetime
               + int，调用即 TypeError（实现侧无法拦截）—— 改 timedelta(seconds=60/120)，
               短窗内豁免语义期望不变。
             - EP-C4：① phase 2 状态变化段原先落在假腿注销（with 块结束）之后，巡检
               按冻结语义只遍历已登记在线腿恒 0 帧、状态帧断言空过 —— phase 2 前重新
               登记假腿并回 with 块；② 判别力加强（变异证据 8）：成交回执拍内加机制级
               顺序锚 —— 包装真实缝 `_points_observed_set` / `_push_display_payload`
               只记序不改行为，断言「观察基线更新先于演出帧推送」（§5.10 F2(c)「基准
               在推演出帧之前更新」本体）。过程留痕：planner 建议的「成交前先跑一次
               巡检建立基线」单独施加不具判别力（第一轮变异实跑 30 passed 证实 ——
               处理函数返回前基线总会被置为成交后状态，事后帧观察对处理函数内部的
               更新时序天然不敏感），成交前巡检拍保留（钉冷启动零帧在位 + 建基线），
               实际判别载体 = 顺序锚（第二轮变异实跑转红，见回执）。
             - EP-C6：宠物种子 purchase_ids ["pt_legacy"] → []（倾向方案）—— 原种子
               与末段「确认扣分后 len(_purchase_entry_ids)==0」自相矛盾；pt_legacy
               识别口径（事由写「给小伴买」的旧扣分仍可删）由 EP-E1 同族承载，本测试
               钉「普通扣分零宠物面 + pending 种类分派」本体不变。
             - EP-E1：种子余额 10 → 20 —— 原算术不可满足：10 −5（罐头）+1（故事）−1
               （删故事）= 5，legacy 扣 5 清零后第二笔 legacy 扣 2 被冻结余额护栏拒绝
               （实现拒绝正确、夹具却期望成交）；20 分使 20 −5 +1 −1 −5 −2 = 8 恒在
               余额以内，删除拒绝/可删本体的断言方向不变。
             - 判别力加强（变异证据 1）：EP-A5b 两笔牛奶间隔 1 小时 → 60 秒（落 600s
               短窗内）——「购买分支被并入 _find_duplicate（去短窗豁免）」变异转红；
               「成交」期望不变，判别的是短窗去重豁免。
             - 判别力加强（变异证据 4b）：EP-A2b 增「时间戳远在未来 +5 天」样例（断言
               不冬眠/face 不跳变/不脏/满档 = 状态不被推到荒谬值）+ 负流逝钳零锚：
               derive 分档全为「负流逝 vs 正向阈值」比较，钳零与否在 derive 输出上同形
               （行为面数学不可判别），唯一判别载体 = 流逝缝 `_pet_elapsed` 对远未来
               时间基准返回恰零（EQ-7 源锚代理先例；锚漂移时以 RED(infra) 提示复核，
               不伪装行为红）。变异实跑转红，见回执。
             - 相邻件（builder 写权外，planner 派本窗口）：test_story_cover_nav C8
               `len(up.sent)==0` 宽断言收窄为「无 kidpal_record_context 帧」（EP-D1
               按设计对 story_cover 注入 kidpal_pet_summary 摘要腿帧，原宽断言假红；
               原意图 = 封皮不塞记录语境，保留）+ `_front_with_stories` 把
               POINTS_STATE_PATH 钉到临时目录（EP-D1 后故事链路读写积分状态，防跨
               测试串档）。
             修订后实跑（builder 实现已在工作区，2026-12-15）：单件 30 passed / 0
             failed / 零 error；story_cover_nav 单件全绿；全量 acceptance 计数见回执。
             变异复验（判别力加强三点均真实转红后还原）：变异 1（购买并入
             _find_duplicate）→ EP-A5b 红；变异 4b（_pet_elapsed 去钳零）→ EP-A2b 红
             （钳零锚行）；变异 8（基线更新移到三帧推送之后）→ EP-C4 红（顺序锚行，
             首轮「仅成交前建基线」方案实跑不转红、换顺序锚后转红）；均 cmp 还原
             确认无残留。
"""

from __future__ import annotations

import asyncio
import contextlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone as dt_timezone
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

try:
    import pytest  # noqa: F401  (markers only; standalone runner also works)
except ImportError:  # pragma: no cover
    pytest = None

REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER = REPO_ROOT / "server"
GATEWAY_DIR = SERVER / "gateway"
FRONT_APP = GATEWAY_DIR / "front" / "front_app.py"
POINTS_PY = GATEWAY_DIR / "points.py"
CONNECTION_PY = SERVER / "deploy" / "engine-patch" / "connection.py"
AGENT_PROMPT_TXT = SERVER / "deploy" / "kidpal-agent-prompt.txt"
WORKSPACE_AGENTS_MD = SERVER / "deploy" / "openclaw-agents" / "workspace-kidpal" / "AGENTS.md"
QQ_SKILL_MD = (SERVER / "deploy" / "openclaw-skills" / "workspace-main"
               / "kidpal-points-write" / "SKILL.md")
MANIFEST_YAML = SERVER / "deploy" / "manifest.yaml"

SIDE_CHANNEL_TYPE = "kidpal_display_blocks"
SPEECH_TYPE = "kidpal_speak"
PET_SUMMARY_TYPE = "kidpal_pet_summary"
POINTS_STATE_ENV = "KIDPAL_POINTS_STATE"

# 冻结闭集与目录（契约 §1.3⑥ / §1.4 buy_pet_item / 需求 F7 商品表初值）。
PET_FACE_CLOSED = {"happy", "wilted", "dirty", "sleeping"}
PET_ACT_CLOSED = {"eat", "play", "bath"}
PET_ITEM_CATALOG = {
    "fish": {"name": "小鱼干", "price": 1},
    "milk": {"name": "牛奶", "price": 2},
    "yarn": {"name": "毛线球", "price": 3},
    "can": {"name": "罐头", "price": 5},
    "bath": {"name": "洗澡", "price": 5},
}
PET_ACT_BY_ITEM = {"fish": "eat", "milk": "eat", "can": "eat",
                   "yarn": "play", "bath": "bath"}
# 需求 v1.79 状态阶梯气泡（GAP-EP-5：逐字初值）。
PET_BUBBLES = {
    "happy": "我今天很开心！",
    "hungry_soon": "肚子有点咕咕叫",
    "hungry": "我好饿呀，想吃小鱼干",
    "bored_soon": "陪我玩一会儿嘛",
    "bored": "好无聊，陪我玩嘛",
    "dirty": "我想洗澡澡",
    "sleeping": "Zzz… 我在冬眠，买点吃的叫醒我",
}
STORY_AWARD_REASON = "讲了个故事"
STORY_AWARD_POINTS = 1
DELETE_REFUSED_COPY = "买东西的记录不能删哦"

HOUR = timedelta(hours=1)
DAY = timedelta(days=1)
EP_T0 = datetime(2026, 12, 15, 9, 0, 0, tzinfo=dt_timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _pet_storage(last_fed, last_played, last_bathed, play_count, purchase_ids=None) -> dict:
    """按 FROZEN CONTRACT A 段的 pet 存储形状构造 fixture（EQ-3 同族）。"""
    return {
        "last_fed_at": _iso(last_fed),
        "last_played_at": _iso(last_played),
        "last_bathed_at": _iso(last_bathed),
        "play_count": int(play_count),
        "purchase_ids": list(purchase_ids or []),
    }


# --------------------------------------------------------------------------- #
# Module loading（缺缝 / 不可装载 = 设计态红，不 crash collection）               #
# --------------------------------------------------------------------------- #

_points_module_cache = None
_front_module_cache = None


def _points_module():
    """server/gateway/points.py 纯模块。购买/宠物接缝缺席 = 设计态红（逐测试守门）。"""
    global _points_module_cache
    if _points_module_cache is not None:
        return _points_module_cache
    if not POINTS_PY.is_file():
        raise AssertionError(
            "EP RED: server/gateway/points.py 不在世 —— 宠物状态单源执行器未实现。")
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.points as pts  # noqa: PLC0415 — offline import, cached
    _points_module_cache = pts
    return pts


def _require_pts_seam(name):
    pts = _points_module()
    fn = getattr(pts, name, None)
    if fn is None:
        raise AssertionError(
            f"EP RED: points.py 无 {name} —— 宠物执行器面该缝未落地（设计态红；"
            "FROZEN OFFLINE CONTRACT A 段）。")
    return fn


def _ensure_fastapi_stub() -> None:
    try:
        import fastapi  # noqa: F401
        if isinstance(getattr(fastapi, "FastAPI", None), type):
            return
    except ImportError:
        pass

    class _PermissiveModule(ModuleType):
        def __getattr__(self, name):  # noqa: D105
            return Mock()

    class _StubFastAPI:
        def __init__(self, *args, **kwargs):  # noqa: D107
            pass

        def _identity(self, *args, **kwargs):
            def deco(fn):
                return fn

            return deco

        get = post = websocket = _identity

    stub = _PermissiveModule("fastapi")
    stub.WebSocketDisconnect = type("WebSocketDisconnect", (Exception,), {})
    stub.HTTPException = type("HTTPException", (Exception,), {})
    stub.FastAPI = _StubFastAPI
    sys.modules["fastapi"] = stub
    if "fastapi.responses" not in sys.modules:
        sys.modules["fastapi.responses"] = _PermissiveModule("fastapi.responses")


def _load_front_app():
    global _front_module_cache
    if _front_module_cache is not None:
        return _front_module_cache
    if not FRONT_APP.is_file():
        return None, "server/gateway/front/front_app.py missing —— 网关接线面不在世。"
    _ensure_fastapi_stub()
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    try:
        spec = importlib.util.spec_from_file_location("kidpal_front_app_ep", FRONT_APP)
        if spec is None or spec.loader is None:
            return None, "front_app.py not loadable"
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _front_module_cache = (mod, None)
        return mod, None
    except Exception as e:  # noqa: BLE001 — import error = RED, not a crash
        return None, (f"front_app.py failed to import: {e!r}. 冻结口径：离线可装载"
                      "（import 期零网络 I/O；fastapi 缺席走本地 stub）。")


def _front():
    mod, err = _load_front_app()
    if mod is None:
        raise AssertionError("EP RED: " + err)
    return mod


def _display_schema():
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.display_schema as ds  # noqa: PLC0415
    return ds


@contextlib.contextmanager
def _front_with_state(points_dir, stories_dir=None):
    """front 模块级 POINTS_STATE_PATH / STORIES_DIR 钉到临时目录（同一单源 env 语义）。"""
    front = _front()
    old_path = getattr(front, "POINTS_STATE_PATH", None)
    old_stories = getattr(front, "STORIES_DIR", None)
    old_acc = getattr(front, "_story_acc", None)
    front.POINTS_STATE_PATH = str(Path(points_dir) / "state.json")
    if stories_dir is not None:
        front.STORIES_DIR = str(stories_dir)
        front._story_acc = None
    try:
        yield front
    finally:
        if old_path is None:
            front.__dict__.pop("POINTS_STATE_PATH", None)
        else:
            front.POINTS_STATE_PATH = old_path
        if stories_dir is not None:
            if old_stories is None:
                front.__dict__.pop("STORIES_DIR", None)
            else:
                front.STORIES_DIR = old_stories
            if old_acc is None:
                front.__dict__.pop("_story_acc", None)
            else:
                front._story_acc = old_acc


@contextlib.contextmanager
def _registered_alert_legs(front, dev, up):
    front._register_alert_legs(dev, up)
    try:
        yield
    finally:
        front._unregister_alert_legs(dev)


# --------------------------------------------------------------------------- #
# I/O doubles（PDC / K5 冻结 seam 同款形态；自含复制不 import 既有冻结件）        #
# --------------------------------------------------------------------------- #


class _FakeUpstream:
    """Engine ws leg double: async-iterable of preloaded frames, records .send()."""

    def __init__(self, frames=()):
        self._frames = list(frames)
        self._pos = 0
        self.sent = []

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self._pos >= len(self._frames):
            raise StopAsyncIteration
        frame = self._frames[self._pos]
        self._pos += 1
        return frame

    async def send(self, message):
        self.sent.append(message)


class _FakeDeviceSocket:
    """Device ws leg double: starlette-style receive dicts + send_text/send_bytes."""

    def __init__(self, incoming=(), disconnect_exc=None):
        self._incoming = list(incoming)
        self._pos = 0
        self._disconnect_exc = disconnect_exc or RuntimeError
        self.sent_text = []
        self.sent_bytes = []

    async def receive(self):
        if self._pos >= len(self._incoming):
            raise self._disconnect_exc()
        msg = self._incoming[self._pos]
        self._pos += 1
        return msg

    async def send_text(self, text):
        self.sent_text.append(text)

    async def send_bytes(self, data):
        self.sent_bytes.append(data)


# --------------------------------------------------------------------------- #
# Parsers（设备 wire = {"type":"mcp","payload":<envelope>}；view/data 双 String）#
# --------------------------------------------------------------------------- #


def _mcp_envelopes(sent_text):
    out = []
    for text in sent_text:
        try:
            frame = json.loads(text)
        except (TypeError, ValueError):
            continue
        if isinstance(frame, dict) and frame.get("type") == "mcp":
            out.append(frame.get("payload") or {})
    return out


def _display_payloads(sent_text):
    out = []
    for env in _mcp_envelopes(sent_text):
        args = (env.get("params") or {}).get("arguments") or {}
        data = args.get("data")
        try:
            decoded = json.loads(data) if isinstance(data, str) else None
        except (TypeError, ValueError):
            decoded = None
        out.append({"view": args.get("view"), "data": decoded})
    return out


def _view_frames(sent_text, view):
    return [p for p in _display_payloads(sent_text) if p.get("view") == view]


def _engine_frames(leg):
    out = []
    for text in leg.sent:
        try:
            frame = json.loads(text)
        except (TypeError, ValueError):
            continue
        if isinstance(frame, dict):
            out.append(frame)
    return out


def _speech_frames(leg):
    return [f for f in _engine_frames(leg) if f.get("type") == SPEECH_TYPE]


def _pet_summary_frames(leg):
    return [f for f in _engine_frames(leg) if f.get("type") == PET_SUMMARY_TYPE]


def _speech_texts(leg):
    texts = []
    for frame in _speech_frames(leg):
        text = frame.get("text")
        if isinstance(text, str):
            texts.append(text)
    return texts


def _entry_keys_ok(entry) -> bool:
    return (isinstance(entry, dict)
            and set(entry.keys()) == {"id", "delta", "reason", "occurred_at",
                                      "balance_before", "balance_after"}
            and isinstance(entry["id"], str) and entry["id"]
            and isinstance(entry["delta"], int) and not isinstance(entry["delta"], bool)
            and isinstance(entry["reason"], str)
            and isinstance(entry["occurred_at"], str) and entry["occurred_at"]
            and isinstance(entry["balance_before"], int)
            and not isinstance(entry["balance_before"], bool)
            and isinstance(entry["balance_after"], int)
            and not isinstance(entry["balance_after"], bool))


def _raw_state(path) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_raw_state(path, payload: dict) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)


def _seed_points(pts, path, points, reason="攒分", now=None):
    return pts.add_points(path, points, reason, now=now)


def _seed_pet_via_bootstrap(path, now):
    """经 FROZEN CONTRACT 的 bootstrap 缝写入三项全满初值（EQ-5）。"""
    pts = _points_module()
    ensure = getattr(pts, "ensure_pet_bootstrap", None)
    if not callable(ensure):
        raise AssertionError(
            "EP RED: points.py 无 ensure_pet_bootstrap —— 连接期初始化缝缺席"
            "（设计态红；升级/新设备三项全满初值无写入通道）。")
    return ensure(path, now=now)


def _wall_now() -> datetime:
    """front 预览/巡检无注时钟口（wall-clock）——front 组 fixture 的共同时间真值。"""
    return datetime.now(dt_timezone.utc)


def _seed_hungry_pet(path):
    """wall-relative 可改善（有点饿）宠物 fixture（REVISION LOG 矛盾 3 修订）。

    front 预览走 wall-clock、无注时钟口：绝对时间戳 fixture 会随运行日滑动
    （bootstrap 全满初值在任意运行日都使 fish 预览被判据层拒绝）。本缝写入
    fed = wall−30h（任意运行日都落在 1–2 天「有点饿」可改善档且不冬眠）、
    开心/干净满档的宠物；需要自定义档位（play_count/purchase_ids/更老水位）的
    测试自行 _write_raw_state 构造。要求 state 文件已存在（_seed_points 之后）。"""
    wnow = _wall_now()
    _write_raw_state(path, {
        "revision": _raw_state(path)["revision"],
        "balance": _raw_state(path)["balance"],
        "entries": _raw_state(path)["entries"],
        "pet": _pet_storage(wnow - 30 * HOUR, wnow - 12 * HOUR,
                            wnow - 12 * HOUR, 0),
    })


def _parse_ts(value) -> datetime:
    dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=dt_timezone.utc)
    return dt


def _purchase_entry_ids(path) -> list:
    return list((_raw_state(path).get("pet") or {}).get("purchase_ids") or [])


def _buy_intent_payload(item, **extra) -> dict:
    data = {"action": "buy_pet_item", "item": item}
    data.update(extra)
    return {"view": "control", "data": data}


def _consume_intent(front, dev, payload, upstream):
    return asyncio.run(front._consume_points_intent(dev, payload, upstream=upstream))


def _confirm_uplink(sid, command_id, decision) -> dict:
    return {"session_id": sid, "type": "kidpal_points_confirm",
            "command_id": command_id, "decision": decision}


def _send_uplink(front, sid, obj, dev, upstream):
    return asyncio.run(front._consume_kidpal_control(sid, obj, dev, upstream=upstream))


def _deal_roundtrip(front, sid, dev, up, item, *, extra_intent=None):
    """两拍购买往返（EQ-1）：intent（建 pending + 确认帧）→ ok 回执（成交三帧）。

    返回 (command_id, ok 前设备帧数)。要求当前状态与余额允许购买该商品。"""
    payload = _buy_intent_payload(item, **(extra_intent or {}))
    consumed = _consume_intent(front, dev, payload, up)
    if consumed is not True:
        raise AssertionError(
            f"EP RED: buy_pet_item 薄意图未被 front 截获消费（返回 {consumed!r}）—— "
            "buy_pet_item 未入 _POINTS_CONTROL_ACTIONS（设计态红）。")
    confirms = _view_frames(dev.sent_text, "points_confirm")
    if not confirms:
        raise AssertionError(
            "EP RED: 购买薄意图通过预览后未下发 points_confirm 确认帧（设计态红）。")
    command_id = (confirms[-1].get("data") or {}).get("command_id")
    frames_before_ok = len(dev.sent_text)
    _send_uplink(front, sid, _confirm_uplink(sid, command_id, "ok"), dev, up)
    return command_id, frames_before_ok


def _ctx_uplink(source_page) -> dict:
    return {"type": "kidpal_session_ctx", "source_page": source_page}


# =========================================================================== #
# EP-A1 — pet 白名单双向 + 确定初值 + 任意既有写入保留 pet                        #
# =========================================================================== #


class EpA1PetWhitelistAndInit(unittest.TestCase):
    """coverage: EP-A1 / PET-CLOUD-E1 / S-F7.1（升级或新设备三项全满）/ §5.10 v0.4 白名单条。"""

    maxDiff = None

    def test_ep_a1_pet_survives_every_write_and_initial_full(self):
        pts = _points_module()
        read_pet = _require_pts_seam("read_pet_state")
        with tempfile.TemporaryDirectory(prefix="ep_a1_") as tmp:
            state = str(Path(tmp) / "state.json")
            # ---- 初值：状态文件缺席 = 三项全满确定初值（普通只读不落盘）------
            pet0 = read_pet(state, now=EP_T0)
            for key in ("last_fed_at", "last_played_at", "last_bathed_at"):
                self.assertIn(key, pet0,
                              f"EP-A1 RED: read_pet_state 初值缺 {key}（三项时间基准）。")
                self.assertEqual(
                    _parse_ts(pet0[key]), EP_T0,
                    f"EP-A1 RED: {key} 初值非「当下」——升级/新设备三项必须全满"
                    "（S-F7.1 补充规则），缺席时间戳不得被读成旧日期。")
            self.assertEqual(pet0.get("play_count"), 0,
                             "EP-A1 RED: play_count 初值非 0。")
            self.assertEqual(pet0.get("purchase_ids"), [],
                             "EP-A1 RED: purchase_ids 初值非空表。")
            self.assertFalse(
                Path(state).exists(),
                "EP-A1 RED: 只读初值路径落了盘 —— 普通只读不得写状态文件。")
            # ---- bootstrap 写入 + 幂等 ----
            _seed_pet_via_bootstrap(state, EP_T0)
            seeded = _raw_state(state).get("pet")
            self.assertIsInstance(seeded, dict,
                                  "EP-A1 RED: bootstrap 后 state 文件无 pet 键 —— "
                                  "读取白名单在而落盘白名单不在（单向接入，PET-CLOUD-E1 破）。")
            self.assertEqual(_parse_ts(seeded["last_fed_at"]), EP_T0,
                             "EP-A1 RED: bootstrap 时间基准非注入 now。")
            _seed_pet_via_bootstrap(state, EP_T0 + DAY)  # 幂等：不得重写
            again = _raw_state(state).get("pet") or {}
            self.assertEqual(_parse_ts(again["last_fed_at"]), EP_T0,
                             "EP-A1 RED: bootstrap 非幂等 —— 已有 pet 被重置为当下。")
            # ---- 任意既有写入保留 pet（含 purchase_ids 与玩耍计数）------
            _seed_points(pts, state, 10, now=EP_T0)
            pts.add_custom_target(state, "夏令营", 50, now=EP_T0)
            entry = pts.deduct_points(state, 3, "兑换铅笔", now=EP_T0 + HOUR)
            pts.delete_entry(state, entry["id"], now=EP_T0 + 2 * HOUR)
            target_id = pts.list_targets(state)[-1]["id"]
            pts.set_active_target(state, target_id, now=EP_T0 + 3 * HOUR)
            pts.set_preset_target_points(state, "preset-choco", 25, now=EP_T0 + 4 * HOUR)
            pet_after = _raw_state(state).get("pet")
            self.assertIsInstance(
                pet_after, dict,
                "EP-A1 RED: 既有 add/target/deduct/delete 写入后 pet 从状态文件消失 —— "
                "_write_state 落盘白名单未纳入 pet（单向接入，PET-CLOUD-E1 破）。")
            self.assertEqual(_parse_ts(pet_after["last_fed_at"]), EP_T0,
                             "EP-A1 RED: 既有写入改写了宠物时间基准。")
            self.assertEqual(pet_after.get("purchase_ids"), [],
                             "EP-A1 RED: 既有写入丢了 purchase_ids。")
            self.assertEqual(pet_after.get("play_count"), 0,
                             "EP-A1 RED: 既有写入丢了玩耍计数。")
            # ---- read_pet_state 对在场 pet 原样返回 ----
            pet_read = read_pet(state, now=EP_T0 + 5 * HOUR)
            self.assertEqual(_parse_ts(pet_read["last_fed_at"]), EP_T0,
                             "EP-A1 RED: read_pet_state 未返回在盘时间基准。")


# =========================================================================== #
# EP-A2 — 现算分档 / face 闭集 / 优先级 / 时钟回拨                                #
# =========================================================================== #


class EpA2DeriveLevelsPriorityRollback(unittest.TestCase):
    """coverage: EP-A2 / PET-CLOUD-E1 / S-F7.1-AC1/AC2 / §5.10 O-a/O-c / D-5/D-13。"""

    maxDiff = None

    def _derive(self, pet, now):
        derive = _require_pts_seam("derive_pet_state")
        out = derive(pet, now)
        self.assertIsInstance(out, dict, "EP-A2 RED: derive_pet_state 未返回 dict。")
        self.assertIn(out.get("face"), PET_FACE_CLOSED,
                      f"EP-A2 RED: face={out.get('face')!r} 出闭集（契约 §1.3⑥）。")
        bubble = out.get("bubble")
        self.assertIsInstance(
            bubble, str, "EP-A2 RED: bubble 非字符串（契约 §1.3⑥）。")
        self.assertTrue(bubble.strip(), "EP-A2 RED: bubble 非非空字符串（契约 §1.3⑥）。")
        return out

    def test_ep_a2_levels_faces_and_priority(self):
        # ---- 吃饱四档 ----
        full = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR,
                            EP_T0 - 12 * HOUR, 0)
        out = self._derive(full, EP_T0)
        self.assertEqual(out["face"], "happy", "EP-A2 RED: 饱档 face 非 happy。")
        self.assertEqual(out["bubble"], PET_BUBBLES["happy"],
                         "EP-A2 RED: 三项都好气泡非「我今天很开心！」（阶梯表初值）。")
        hungry_soon = _pet_storage(EP_T0 - 36 * HOUR, EP_T0 - 12 * HOUR,
                                   EP_T0 - 12 * HOUR, 0)
        out = self._derive(hungry_soon, EP_T0)
        self.assertEqual(out["face"], "happy",
                         "EP-A2 RED: 有点饿 face 应与三项都好共用 happy（F5 修正口径）。")
        self.assertEqual(out["bubble"], PET_BUBBLES["hungry_soon"],
                         "EP-A2 RED: 有点饿气泡非阶梯表文案（表情不变只换气泡）。")
        hungry = _pet_storage(EP_T0 - 60 * HOUR, EP_T0 - 12 * HOUR,
                              EP_T0 - 12 * HOUR, 0)
        out = self._derive(hungry, EP_T0)
        self.assertEqual(out["face"], "wilted", "EP-A2 RED: 好饿 face 非 wilted。")
        self.assertEqual(out["bubble"], PET_BUBBLES["hungry"],
                         "EP-A2 RED: 好饿气泡非阶梯表文案。")
        sleeping = _pet_storage(EP_T0 - 80 * HOUR, EP_T0 - 12 * HOUR,
                                EP_T0 - 12 * HOUR, 0)
        out = self._derive(sleeping, EP_T0)
        self.assertEqual(out["face"], "sleeping", "EP-A2 RED: 满 3 天未喂食未进冬眠。")
        self.assertEqual(out["bubble"], PET_BUBBLES["sleeping"],
                         "EP-A2 RED: 冬眠气泡非阶梯表文案。")
        # ---- 开心三档（有点无聊与好无聊）----
        bored_soon = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 3 * DAY,
                                  EP_T0 - 12 * HOUR, 0)
        out = self._derive(bored_soon, EP_T0)
        self.assertEqual(out["face"], "happy",
                         "EP-A2 RED: 有点无聊 face 应共用 happy。")
        self.assertEqual(out["bubble"], PET_BUBBLES["bored_soon"],
                         "EP-A2 RED: 有点无聊气泡非阶梯表文案。")
        bored = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 5 * DAY,
                             EP_T0 - 12 * HOUR, 0)
        out = self._derive(bored, EP_T0)
        self.assertEqual(out["face"], "wilted", "EP-A2 RED: 好无聊 face 非 wilted。")
        self.assertEqual(out["bubble"], PET_BUBBLES["bored"],
                         "EP-A2 RED: 好无聊气泡非阶梯表文案。")
        # ---- 干净两档（玩满 2 次 / 距上次洗澡满 3 天）----
        dirty_plays = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR,
                                   EP_T0 - 12 * HOUR, 2)
        out = self._derive(dirty_plays, EP_T0)
        self.assertEqual(out["face"], "dirty",
                         "EP-A2 RED: 自上次洗澡玩满 2 次未判脏兮兮。")
        self.assertEqual(out["bubble"], PET_BUBBLES["dirty"],
                         "EP-A2 RED: 脏兮兮气泡非阶梯表文案。")
        dirty_days = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR,
                                  EP_T0 - 3 * DAY - HOUR, 1)
        out = self._derive(dirty_days, EP_T0)
        self.assertEqual(out["face"], "dirty",
                         "EP-A2 RED: 距上次洗澡满 3 天未判脏兮兮。")
        one_play = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR,
                                EP_T0 - 12 * HOUR, 1)
        out = self._derive(one_play, EP_T0)
        self.assertNotEqual(out["face"], "dirty",
                            "EP-A2 RED: 只玩 1 次就判脏兮兮（阶梯口径=玩两次后）。")
        # ---- 优先级（同一时刻只说最要紧的一件）----
        sleep_top = _pet_storage(EP_T0 - 4 * DAY, EP_T0 - 5 * DAY,
                                 EP_T0 - 4 * DAY, 2)
        self.assertEqual(self._derive(sleep_top, EP_T0)["face"], "sleeping",
                         "EP-A2 RED: 冬眠未压过好饿/脏兮兮/好无聊（优先级最高）。")
        hungry_top = _pet_storage(EP_T0 - 60 * HOUR, EP_T0 - 5 * DAY,
                                  EP_T0 - 12 * HOUR, 2)
        out = self._derive(hungry_top, EP_T0)
        self.assertEqual(out["bubble"], PET_BUBBLES["hungry"],
                         "EP-A2 RED: 好饿未压过脏兮兮与好无聊（气泡应为饿档）。")
        dirty_top = _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 5 * DAY,
                                 EP_T0 - 12 * HOUR, 2)
        out = self._derive(dirty_top, EP_T0)
        self.assertEqual(out["face"], "dirty",
                         "EP-A2 RED: 脏兮兮未压过好无聊（优先级表）。")
        hungry_soon_top = _pet_storage(EP_T0 - 36 * HOUR, EP_T0 - 3 * DAY,
                                       EP_T0 - 12 * HOUR, 0)
        out = self._derive(hungry_soon_top, EP_T0)
        self.assertEqual(out["bubble"], PET_BUBBLES["hungry_soon"],
                         "EP-A2 RED: 有点饿未压过有点无聊（优先级表）。")

    def test_ep_a2b_clock_rollback_no_negative_decay(self):
        # 时间戳在未来（时钟回拨）= 负流逝按零处理，状态不得因负流逝变差（§5.10 O-c）。
        future = _pet_storage(EP_T0 + 2 * HOUR, EP_T0 + 3 * HOUR, EP_T0 + HOUR, 0)
        out = self._derive(future, EP_T0)
        self.assertEqual(out["face"], "happy",
                         "EP-A2 RED: 时间戳在未来被读成更差状态 —— 负流逝未按零钳。")
        self.assertEqual(out["bubble"], PET_BUBBLES["happy"],
                         "EP-A2 RED: 回拨后气泡非满档 —— 负流逝按零处理被破。")
        # 判别力加强（变异证据 4b）：时间戳远在未来（+5 天）样例 —— 状态不得被推到
        # 荒谬值：不冬眠、不脏、三档不因负流逝跳变（负流逝与零流逝在判据层同形）。
        far_future = _pet_storage(EP_T0 + 5 * DAY, EP_T0 + 5 * DAY, EP_T0 + 5 * DAY, 0)
        out_far = self._derive(far_future, EP_T0)
        self.assertFalse(
            out_far.get("hibernating"),
            "EP-A2 RED: 时间戳远在未来被读成冬眠荒谬态 —— 负流逝未被钳零（§5.10 O-c）。")
        self.assertEqual(
            out_far["face"], "happy",
            "EP-A2 RED: 时间戳远在未来 face 跳变 —— 负流逝未被钳零、判据被荒谬值穿透。")
        self.assertEqual(
            out_far["bubble"], PET_BUBBLES["happy"],
            "EP-A2 RED: 时间戳远在未来气泡非满档 —— 负流逝未被钳零。")
        self.assertEqual(
            out_far.get("clean"), "正常",
            "EP-A2 RED: 时间戳远在未来被读成脏兮兮荒谬态 —— 负流逝未被钳零。")
        # 钳零锚（源锚代理，判别变异证据 4b「_pet_elapsed 去 max(0.0, raw)」）：derive
        # 分档全为「负流逝 vs 正向阈值」的比较，钳零与不钳零在 derive 输出上同形（行为
        # 面不可判别），唯一判别载体 = 流逝缝本体对负流逝返回恰零（EQ-7 源锚代理先例）。
        pts = _points_module()
        elapsed = getattr(pts, "_pet_elapsed", None)
        self.assertTrue(
            callable(elapsed),
            "EP-A2 RED(infra): points.py 无 _pet_elapsed —— 流逝缝锚漂移，须复核本断言。")
        for key in ("last_fed_at", "last_played_at", "last_bathed_at"):
            self.assertEqual(
                elapsed(far_future, key, EP_T0), timedelta(0),
                f"EP-A2 RED: {key} 时间戳远在未来时流逝未被钳成恰零 —— 负流逝按原值"
                "参与判据（§5.10 O-c「负流逝一律按零处理」被破；变异证据 4b 判别锚）。")


# =========================================================================== #
# EP-A3 — 冬眠冻结与唤醒续时                                                      #
# =========================================================================== #


class EpA3HibernationFreezeAndWake(unittest.TestCase):
    """coverage: EP-A3 / PET-CLOUD-E1 / S-F7.1-AC3 / §5.10 v0.2 F3 / ADR-023 ①。"""

    maxDiff = None

    def test_ep_a3_freeze_levels_then_wake_resume_from_frozen(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        derive = _require_pts_seam("derive_pet_state")
        with tempfile.TemporaryDirectory(prefix="ep_a3_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            # last_played = T0-0.5d：进冬眠时刻（T0+3d）已玩 3.5d = 有点无聊（冻结水位）；
            # last_bathed = T0+1d（矛盾 5 修订：晚于上次喂食、早于冬眠进入）：进冬眠
            # 时刻已洗 2d = 干净（冻结水位）——若取 T0-0.5d 则冻结水位为脏档，醒后前移
            # 睡眠时长仍脏，与「醒后 face==happy」断言自相矛盾。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 10,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0, EP_T0 - 12 * HOUR, EP_T0 + 1 * DAY, 1),
            })
            now_hib = EP_T0 + 4 * DAY
            out = derive(_raw_state(state)["pet"], now_hib)
            self.assertEqual(out["face"], "sleeping",
                             "EP-A3 RED: 满 3 天未喂食未进冬眠（冻结前提不成立）。")
            # 冻结：再等 6 天冬眠表现不变（开心/干净不再下降）。
            out_later = derive(_raw_state(state)["pet"], EP_T0 + 10 * DAY)
            self.assertEqual(out_later["face"], "sleeping",
                             "EP-A3 RED: 冬眠中表情漂移。")
            # 唤醒：买小鱼干（吃饱回满），开心与干净从冻结水平继续而不是更差。
            buy(state, "fish", now=now_hib)
            pet = _raw_state(state)["pet"]
            self.assertEqual(_parse_ts(pet["last_fed_at"]), now_hib,
                             "EP-A3 RED: 唤醒购买未把喂食基准记为当下。")
            # 睡眠时长 1d 前移后：last_played 流逝 = 3.5d（有点无聊）；last_bathed 流逝
            # = 2d（干净，矛盾 5 修订后的冻结水位原样保持）。
            out_wake = derive(pet, now_hib)
            self.assertEqual(out_wake["face"], "happy",
                             f"EP-A3 RED: 唤醒后开心/干净比冻结时更差（face={out_wake['face']!r}）"
                             "—— 唤醒未把两项基准前移睡眠时长（ADR-023 ①）。")
            self.assertEqual(out_wake["bubble"], PET_BUBBLES["bored_soon"],
                             "EP-A3 RED: 唤醒后开心水位非冻结档（有点无聊）—— 前移量错误"
                             "（不前移=好无聊、多前移=满）。")
            self.assertNotEqual(out_wake["face"], "dirty",
                                "EP-A3 RED: 唤醒后干净水位比冻结时更差 —— 干净基准未前移。")
            self.assertEqual(pet.get("play_count"), 1,
                             "EP-A3 RED: 喂食唤醒不应重置玩耍计数。")


# =========================================================================== #
# EP-A4 — 缺席时间基准补齐 + 冬眠中买罐头不落未来                                   #
# =========================================================================== #


class EpA4InitRepair(unittest.TestCase):
    """coverage: EP-A4 / PET-CLOUD-E1 / §5.10 O4 与 v0.3 O-a。"""

    maxDiff = None

    def test_ep_a4_single_purchase_repairs_missing_timestamps(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_a4a_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            # 旧状态文件（本批前）：初始化失败形态（矛盾 6 修订）。pet 键整体缺席时
            # 缺席时间戳按「当下」解释 = 三项全满，全满下任何商品都在判据层被拒，
            # O4「下一次成交时补齐」永不触发、与期望成交自相矛盾 —— 改为喂食基准
            # 在场且已饿（可改善）、开心/干净两基准缺席的部分缺席形态：缺席基准照旧
            # 被读作当下（全满），成交时必须被补成确定值（§5.10 O4 断言本体不变）。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 10,
                "entries": _raw_state(state)["entries"],
                "pet": {"last_fed_at": _iso(EP_T0 - 30 * HOUR),
                        "play_count": 0, "purchase_ids": []},
            })
            buy(state, "can", now=EP_T0 + HOUR)
            pet = _raw_state(state).get("pet") or {}
            for key in ("last_fed_at", "last_played_at", "last_bathed_at"):
                self.assertIn(
                    key, pet,
                    f"EP-A4 RED: 初始化失败后单件购买未补齐 {key} —— 缺席时间戳被恒当"
                    "「当下」（§5.10 O4 断言：三个时间戳都被写成确定值）。")
                self.assertLessEqual(
                    _parse_ts(pet[key]), EP_T0 + HOUR,
                    f"EP-A4 RED: {key} 补到了未来 —— 不存在恒被当作「当下」的缺席时间戳。")
            self.assertIn("purchase_ids", pet, "EP-A4 RED: 补齐时未建 purchase_ids 登记表。")
            self.assertEqual(len(pet["purchase_ids"]), 1,
                             "EP-A4 RED: 购买分录未登记进 purchase_ids（删除拒绝依据）。")

    def test_ep_a4b_can_during_hibernation_happy_base_not_future(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        derive = _require_pts_seam("derive_pet_state")
        with tempfile.TemporaryDirectory(prefix="ep_a4b_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 10,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0, EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR, 1),
            })
            now_hib = EP_T0 + 4 * DAY
            self.assertEqual(
                derive(_raw_state(state)["pet"], now_hib)["face"], "sleeping",
                "EP-A4 RED(前提): 冬眠前提不成立。")
            buy(state, "can", now=now_hib)
            pet = _raw_state(state)["pet"]
            self.assertLessEqual(
                _parse_ts(pet["last_played_at"]), now_hib,
                "EP-A4 RED: 冬眠中买罐头把开心时间基准落到未来 —— 叠加顺序必须为"
                "「先前移睡眠时长、再由商品效果覆盖」（§5.10 v0.3 O-a；未来基准会延迟自然下降）。")
            self.assertGreaterEqual(
                _parse_ts(pet["last_played_at"]),
                now_hib - (now_hib - (EP_T0 - 12 * HOUR)),
                "EP-A4 RED: 冬眠中买罐头的开心基准倒退到睡眠前 —— 冻结换算与覆盖顺序错误。")


# =========================================================================== #
# EP-A5 — 商品目录 / 连买两次牛奶 / 牛奶分档效果                                    #
# =========================================================================== #


class EpA5CatalogAndEffects(unittest.TestCase):
    """coverage: EP-A5 / PET-CLOUD-E2 / §5.10 v0.2 R1-F3 复核行 / D-6。"""

    maxDiff = None

    def test_ep_a5_catalog_five_fixed_prices(self):
        pts = _points_module()
        catalog = getattr(pts, "PET_ITEMS", None)
        if catalog is None:
            raise AssertionError(
                "EP RED: points.py 无 PET_ITEMS —— 五件固定价商品目录未在 points.py 单源"
                "（设计态红；front 不持目录、设备不持价格表）。")
        items = catalog if isinstance(catalog, (list, tuple)) else list(catalog)
        by_id = {}
        for item in items:
            self.assertIsInstance(item, dict, "EP-A5 RED: 目录项非对象。")
            by_id[item.get("id")] = item
        self.assertEqual(
            set(by_id), set(PET_ITEM_CATALOG),
            f"EP-A5 RED: 商品 id 闭集不符（契约 §1.4：fish/milk/yarn/can/bath），实得 "
            f"{sorted(k for k in by_id if k)}。")
        for item_id, expect in PET_ITEM_CATALOG.items():
            item = by_id[item_id]
            self.assertEqual(item.get("name"), expect["name"],
                             f"EP-A5 RED: {item_id} 展示名非「{expect['name']}」。")
            self.assertEqual(item.get("price"), expect["price"],
                             f"EP-A5 RED: {item_id} 固定价非 {expect['price']} 分"
                             "（需求 F7 商品表初值）。")

    def test_ep_a5b_milk_twice_two_entries_and_mood_bands(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        derive = _require_pts_seam("derive_pet_state")
        with tempfile.TemporaryDirectory(prefix="ep_a5b_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 20, now=EP_T0)
            # 矛盾 2 修订：bootstrap 全满初值下牛奶「两项都满才拒」，与期望成交矛盾 ——
            # 改饿档（fed=T0−30h 有点饿）+ 好无聊（played=T0−5d）：第一笔牛奶改善吃饱、
            # 开心升一档到有点无聊，第二笔牛奶靠开心仍未满继续成交（豁免短窗去重）。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 20,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0 - 30 * HOUR, EP_T0 - 5 * DAY,
                                    EP_T0 - 12 * HOUR, 0),
            })
            # ---- 连买两次牛奶：第二笔照常成交、账本两条分录 ----
            # 判别力加强（变异证据 1）：两笔间隔 60 秒，落在 600 秒短窗语义去重窗口
            # 内 —— 「购买分支被并入 _find_duplicate（去短窗豁免）」的变异在此转红；
            # 原 1 小时间隔落在窗口外，对去重短路变异无判别力。
            buy(state, "milk", now=EP_T0 + HOUR)
            buy(state, "milk", now=EP_T0 + HOUR + timedelta(seconds=60))
            entries = pts.read_state(state)["entries"]
            milk_entries = [e for e in entries if e["reason"] == "给小伴买牛奶"]
            self.assertEqual(
                len(milk_entries), 2,
                "EP-A5 RED: 连买两次牛奶未产生两笔分录 —— 购买入口被短窗语义去重吞掉"
                "（豁免面缺失，PET-CLOUD-E2 破；短窗去重只服务孩子重复表达，连买是真实意愿）。")
            self.assertEqual(
                [e["delta"] for e in milk_entries], [-2, -2],
                "EP-A5 RED: 牛奶分录 delta 非固定价 −2。")
            # ---- 好无聊 + 牛奶 → 开心升一档到有点无聊（E2 复核行）----
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 20,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0, EP_T0 - 5 * DAY, EP_T0 - 12 * HOUR, 0),
            })
            buy(state, "milk", now=EP_T0 + 3 * HOUR)
            out = derive(_raw_state(state)["pet"], EP_T0 + 3 * HOUR)
            self.assertEqual(
                out["bubble"], PET_BUBBLES["bored_soon"],
                "EP-A5 RED: 好无聊买牛奶未升一档到有点无聊 —— 开心基准未按档回拨"
                "（§5.10 v0.2 R1-F3 补条）。")
            self.assertEqual(out["face"], "happy",
                             "EP-A5 RED: 有点无聊档 face 应共用 happy。")
            # ---- 开心已满 + 牛奶 → 只补吃饱，开心不动 ----
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 20,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0 - 60 * HOUR, EP_T0 - HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            buy(state, "milk", now=EP_T0 + 4 * HOUR)
            out = derive(_raw_state(state)["pet"], EP_T0 + 4 * HOUR)
            self.assertEqual(
                out["bubble"], PET_BUBBLES["happy"],
                "EP-A5 RED: 开心已满买牛奶把开心档打乱 —— 满档不再前进（封顶当下）。")
            self.assertEqual(_parse_ts(_raw_state(state)["pet"]["last_fed_at"]),
                             EP_T0 + 4 * HOUR,
                             "EP-A5 RED: 开心已满时牛奶未把吃饱回满（只补吃饱半被丢）。")
            # ---- 有点无聊 + 牛奶 → 回满（一档封顶）----
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 20,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0, EP_T0 - 3 * DAY, EP_T0 - 12 * HOUR, 0),
            })
            buy(state, "milk", now=EP_T0 + 5 * HOUR)
            out = derive(_raw_state(state)["pet"], EP_T0 + 5 * HOUR)
            self.assertEqual(out["bubble"], PET_BUBBLES["happy"],
                             "EP-A5 RED: 有点无聊买牛奶未升到满（一档回拨）。")


# =========================================================================== #
# EP-A6 — 拒绝面：结构化原因、零写入、判据顺序                                     #
# =========================================================================== #


class EpA6RefusalsZeroWrite(unittest.TestCase):
    """coverage: EP-A6 / PET-CLOUD-E2 / D-8 / S-F7.2-AC2/AC3 / S-F6.3-AC3 同族。"""

    maxDiff = None

    def _snapshot(self, pts, state):
        state_now = pts.read_state(state)
        return {
            "entries": [dict(e) for e in state_now["entries"]],
            "balance": state_now["balance"],
            "revision": state_now["revision"],
            "pet": json.dumps((_raw_state(state).get("pet") or {}), sort_keys=True),
        }

    def _assert_refused(self, pts, state, item, now, expect_tokens, forbid_tokens):
        buy = getattr(pts, "buy_pet_item", None)
        if not callable(buy):
            raise AssertionError(
                "EP-A6 RED: points.py 无 buy_pet_item —— 购买执行器未落地（设计态红）。")
        if isinstance(expect_tokens, str):
            expect_tokens = (expect_tokens,)
        before = self._snapshot(pts, state)
        with self.assertRaises(
                ValueError,
                msg=f"EP-A6 RED: {item} 在应拒绝的场景未被拒绝 —— 拒绝判据缺失（"
                    "不能买就必须说出来且零扣分，S-F7.2-AC2/AC3）。"):
            buy(state, item, now=now)
        after = self._snapshot(pts, state)
        self.assertEqual(
            after, before,
            f"EP-A6 RED: {item} 拒绝路径动了账本或宠物状态 —— 拒绝不扣积分、不改变"
            "小伴状态、不留下中间态（S-F7.2-AC3 零写入面）。")
        # 结构化可播报原因：拒绝消息须含场景判别词、不得是裸异常串。
        with self.assertRaises(ValueError) as caught:
            buy(state, item, now=now)
        message = str(caught.exception)
        self.assertTrue(
            message.strip() and message.strip() != repr((state, item)),
            "EP-A6 RED: 拒绝消息为空/裸参数回显 —— 任何拒绝都必须说出来（D-8 结构化回执）。")
        self.assertTrue(
            any(token in message for token in expect_tokens),
            f"EP-A6 RED: 拒绝原因未命中判别词 {expect_tokens}（一句话只给一个原因，"
            "且判据顺序可改善→冬眠→余额）。")
        for forbidden in forbid_tokens:
            self.assertNotIn(
                forbidden, message,
                f"EP-A6 RED: 拒绝原因混入「{forbidden}」—— 判据顺序错误或一次说了多个原因。")

    def test_ep_a6_refusals_ordered_zero_write(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_a6a_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            # 已饱买鱼干 / 已开心买毛线球 / 已干净买洗澡 / 牛奶罐头双满。
            _seed_pet_via_bootstrap(state, EP_T0)
            self._assert_refused(pts, state, "fish", EP_T0 + HOUR, "饱", ("冬眠",))
            self._assert_refused(pts, state, "yarn", EP_T0 + HOUR, "开心", ("冬眠",))
            self._assert_refused(pts, state, "bath", EP_T0 + HOUR, "干净", ("冬眠",))
            self._assert_refused(pts, state, "milk", EP_T0 + HOUR, ("饱", "开心"),
                                 ("冬眠",))
            self._assert_refused(pts, state, "can", EP_T0 + HOUR, ("饱", "开心"),
                                 ("冬眠",))
        with tempfile.TemporaryDirectory(prefix="ep_a6b_") as tmp:
            # 冬眠限制：买玩具/洗澡被拒（买食物唤醒归 EP-A3/A4）。
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            _write_raw_state(state, {
                "revision": 0, "balance": 10, "entries": [],
                "pet": _pet_storage(EP_T0 - 4 * DAY, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            self._assert_refused(pts, state, "yarn", EP_T0, "冬眠", ("积分", "余额"))
            self._assert_refused(pts, state, "bath", EP_T0, "冬眠", ("积分", "余额"))
        with tempfile.TemporaryDirectory(prefix="ep_a6c_") as tmp:
            # 余额不足（有需求、不冬眠、积分不够）。修订（第二轮）：原 fixture 先
            # _seed_points(pts, state, 0, ...) 建档 —— 但 add_points 对 points=0 按冻结
            # 契约必须拒绝（同 changeManifest 回归件 test_points_e2e_spike 780-782 行钉死
            # 「points=0 未拒绝即红」），两处期望不可同时满足；直接 _write_raw_state
            # 构造零余额状态，语义不变、去掉自相矛盾的建档调用。
            state = str(Path(tmp) / "state.json")
            _write_raw_state(state, {
                "revision": 0, "balance": 0, "entries": [],
                "pet": _pet_storage(EP_T0 - 60 * HOUR, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            self._assert_refused(pts, state, "fish", EP_T0, "分", ())
        with tempfile.TemporaryDirectory(prefix="ep_a6d_") as tmp:
            # 判据顺序：冬眠限制先于余额；可改善判据先于余额。（同 a6c：原
            # _seed_points(0) 建档与「points=0 必拒」回归期望自相矛盾，删除。）
            state = str(Path(tmp) / "state.json")
            _write_raw_state(state, {
                "revision": 0, "balance": 0, "entries": [],
                "pet": _pet_storage(EP_T0 - 4 * DAY, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            self._assert_refused(pts, state, "yarn", EP_T0, "冬眠", ("积分", "余额"))
            _write_raw_state(state, {
                "revision": 0, "balance": 0, "entries": [],
                "pet": _pet_storage(EP_T0 - 12 * HOUR, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            self._assert_refused(pts, state, "yarn", EP_T0, "开心", ("积分", "余额"))


# =========================================================================== #
# EP-A7 — 原子写与传输幂等                                                        #
# =========================================================================== #


class EpA7AtomicityAndReplay(unittest.TestCase):
    """coverage: EP-A7 / PET-CLOUD-E3 / D-12 / §6.5 / ADR-023 ②⑤。"""

    maxDiff = None

    def test_ep_a7_executor_exception_atomic_no_half_write(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        write_state = getattr(pts, "_write_state", None)
        self.assertTrue(
            callable(write_state),
            "EP RED(infra): points.py 无 _write_state —— 原子写锚漂移，须复核本断言。")
        with tempfile.TemporaryDirectory(prefix="ep_a7a_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            # 矛盾 1/2 修订：bootstrap 全满初值下 buy 会在判据层被拒（零写入），
            # 本测试的原子性断言会空过 —— 饿档宠物使购买真正进入临界区写盘路径。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 10,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0 - 30 * HOUR, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            before = _raw_state(state)
            # 写盘失败 = 购买整体不生效（分录与宠物状态同一次原子替换；EQ-6）。
            def _boom(path, full):
                raise RuntimeError("simulated persistence failure")

            original = pts._write_state
            pts._write_state = _boom
            try:
                with self.assertRaises(
                        Exception,
                        msg="EP-A7 RED: 写盘失败未上抛 —— 失败被静默吞掉会伪造成交。"):
                    buy(state, "can", now=EP_T0 + HOUR)
            finally:
                pts._write_state = original
            after = _raw_state(state)
            self.assertEqual(
                after, before,
                "EP-A7 RED: 购买入口抛异常后账本或宠物状态出现单边写入 —— 扣了分、"
                "小伴没吃到（或反向）的中间态（ADR-023 ② 破；PET-CLOUD-E3 破）。")

    def test_ep_a7b_command_id_replay_once(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_a7b_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 10, now=EP_T0)
            # 矛盾 1 修订：bootstrap 全满初值下 fish 必被拒，与 EP-A6a 同形状的拒绝
            # 期望自相矛盾 —— 饿档宠物（fed=T0−30h 有点饿）使首笔 fish 真实成交，
            # 同 command_id 重放幂等（先于业务判据）才有被钉的意义。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 10,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0 - 30 * HOUR, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            first = buy(state, "fish", now=EP_T0 + HOUR, command_id="cmd-ep-1")
            replay = buy(state, "fish", now=EP_T0 + 2 * HOUR, command_id="cmd-ep-1")
            self.assertEqual(
                replay.get("entry", replay).get("id", first["entry"]["id"]),
                first["entry"]["id"],
                "EP-A7 RED: 同 command_id 重放返回了不同分录 —— 传输幂等缺失。")
            state_now = pts.read_state(state)
            fish_entries = [e for e in state_now["entries"]
                            if e["reason"] == "给小伴买小鱼干"]
            self.assertEqual(
                len(fish_entries), 1,
                "EP-A7 RED: 同 command_id 重放重复生效 —— 落了两笔扣分。")
            self.assertEqual(
                len(_purchase_entry_ids(state)), 1,
                "EP-A7 RED: 重放把同一分录重复登记进 purchase_ids。")


# =========================================================================== #
# EP-B1 — 故事专用加分：短窗豁免 + saved_id 幂等（同名覆盖重存）                    #
# =========================================================================== #


class EpB1StoryAwardIdempotent(unittest.TestCase):
    """coverage: EP-B1 / PET-CLOUD-E3 / D-1 / S-F7.3-AC1/AC3 与补充规则。"""

    maxDiff = None

    def test_ep_b1_two_stories_each_plus_one_and_replay_idempotent(self):
        pts = _points_module()
        award = _require_pts_seam("award_story_points")
        with tempfile.TemporaryDirectory(prefix="ep_b1_") as tmp:
            state = str(Path(tmp) / "state.json")
            _seed_points(pts, state, 5, now=EP_T0)
            # ---- 两篇不同故事，十分钟内各 +1（豁免短窗去重）----
            first = award(state, "sv-aaa", now=EP_T0)
            # 修订（第二轮）：原字面 EP_T0 + 60 是 datetime + int，调用即 TypeError（实现
            # 侧无法拦截的夹具缺陷）；改 timedelta(seconds=60)，语义不变（60s 后、同分值
            # 同事由在 600s 去重窗口内，判别的是故事加分短窗豁免）。
            second = award(state, "sv-bbb", now=EP_T0 + timedelta(seconds=60))
            self.assertTrue(
                first.get("awarded"), "EP-B1 RED: 首篇故事未加分（awarded 非 True）。")
            self.assertTrue(
                second.get("awarded"),
                "EP-B1 RED: 十分钟内第二篇故事未加分 —— 短窗语义去重吞掉了真实独立事件"
                "（豁免面缺失，PET-CLOUD-E3 破；S-F7.3-AC3 存几篇加几分）。")
            state_now = pts.read_state(state)
            story_entries = [e for e in state_now["entries"]
                             if e["reason"] == STORY_AWARD_REASON]
            self.assertEqual(
                len(story_entries), 2,
                "EP-B1 RED: 故事加分分录数非 2（豁免面被去重或加分入口走错了普通 add 语义）。")
            self.assertEqual(
                [e["delta"] for e in story_entries], [1, 1],
                "EP-B1 RED: 故事加分分值非每篇 +1。")
            self.assertEqual(
                state_now["balance"], 7,
                "EP-B1 RED: 余额未按两篇 +2 结算。")
            # ---- 同 saved_id 重放（同名覆盖重存）= awarded=False 不重复加 ----
            # （同上：原字面 EP_T0 + 120 为 datetime + int，同型夹具缺陷一并修正。）
            replay = award(state, "sv-aaa", now=EP_T0 + timedelta(seconds=120))
            self.assertFalse(
                replay.get("awarded"),
                "EP-B1 RED: 同 saved_id 重放被判为本次加分 —— 同名覆盖重存不重复加 1 分"
                "（S-F7.3 补充规则；幂等回执必须能区分新写入与重放）。")
            self.assertEqual(
                len([e for e in pts.read_state(state)["entries"]
                     if e["reason"] == STORY_AWARD_REASON]), 2,
                "EP-B1 RED: 同 saved_id 重放重复落了加分分录。")


# =========================================================================== #
# EP-B3 — story_text.points_award 只在真实加分时携带；失败不回滚                    #
# =========================================================================== #


class EpB3StoryAwardFrontWiring(unittest.TestCase):
    """coverage: EP-B3 / PET-CLOUD-E3 / D-3 / S-F7.3-AC5 / S-F2.4-AC1。"""

    maxDiff = None

    def test_ep_b3_story_text_points_award_only_on_fresh_award(self):
        pts = _points_module()
        _require_pts_seam("award_story_points")  # 设计态红守门
        front = _front()
        _require_pts_seam("read_pet_state")
        story_mod = _story_module()
        with tempfile.TemporaryDirectory(prefix="ep_b3_") as tmp:
            state = str(Path(tmp) / "state.json")
            stories = Path(tmp) / "stories"
            with _front_with_state(tmp, stories_dir=stories):
                _seed_points(pts, state, 5, now=EP_T0)
                sid = "sess-ep-b3"
                acc = front._get_story_acc()
                acc.start(sid)
                front._story_feed_from_stt(
                    sid, {"type": "stt", "text": "从前有一只小猫，它去公园玩了一会儿。"})
                dev = _FakeDeviceSocket()
                up = _FakeUpstream()
                # ---- 加分成功：本次正文帧带正整数 points_award ----
                with _organize_stub(front, "小猫去公园\n从前有一只小猫，它去公园玩了一会儿。"):
                    asyncio.run(front._story_finish_session(sid, acc, [(dev, up)]))
                text_frames = _view_frames(dev.sent_text, "story_text")
                self.assertTrue(
                    text_frames,
                    "EP-B3 RED(前提): 归档成功未下发 story_text —— fixture 或链路偏移。")
                self.assertEqual(
                    text_frames[0]["data"].get("points_award"), STORY_AWARD_POINTS,
                    "EP-B3 RED: 实际加了分的正文帧未携带 points_award=1 —— 盖章画面"
                    "「积分 +1」失去数据源（S-F7.3-AC2 / D-3；PET-CLOUD-E3 破）。")
                self.assertEqual(
                    len([e for e in pts.read_state(state)["entries"]
                         if e["reason"] == STORY_AWARD_REASON]), 1,
                    "EP-B3 RED: 归档成功路径未落一条故事加分分录 —— front 未接专用加分入口。")
                # ---- 加分失败：故事已入册不回滚，正文帧不带 points_award ----
                sid2 = "sess-ep-b3-fail"
                acc.start(sid2)
                front._story_feed_from_stt(
                    sid2, {"type": "stt", "text": "从前有一条小狗，它追着蝴蝶跑。"})
                dev2 = _FakeDeviceSocket()
                up2 = _FakeUpstream()
                award_name = "award_story_points"
                original_award = getattr(front.gw_points, award_name, None)

                def _award_boom(*args, **kwargs):
                    raise RuntimeError("simulated award failure")

                setattr(front.gw_points, award_name, _award_boom)
                try:
                    with _organize_stub(front, "小狗追蝴蝶\n从前有一条小狗，它追着蝴蝶跑。"):
                        asyncio.run(
                            front._story_finish_session(sid2, acc, [(dev2, up2)]))
                finally:
                    if original_award is None:
                        try:
                            delattr(front.gw_points, award_name)
                        except AttributeError:
                            pass
                    else:
                        setattr(front.gw_points, award_name, original_award)
                text_frames2 = _view_frames(dev2.sent_text, "story_text")
                self.assertTrue(
                    text_frames2,
                    "EP-B3 RED(前提): 加分失败路径未下发 story_text —— 故事应照常入册。")
                self.assertNotIn(
                    "points_award", text_frames2[0]["data"],
                    "EP-B3 RED: 加分失败的正文帧仍带 points_award —— 画面会说假话"
                    "「积分 +1」（ADR-023 ⑥：不伪造一次没有发生的记账）。")
                self.assertEqual(
                    len([e for e in pts.read_state(state)["entries"]
                         if e["reason"] == STORY_AWARD_REASON]), 1,
                    "EP-B3 RED: 加分失败仍落了分录（失败面未诚实失败）。")
                story_files = list(stories.glob("*.md"))
                self.assertTrue(
                    story_files,
                    "EP-B3 RED: 加分失败把已归档故事一并回滚 —— 加分失败不回滚已入册故事"
                    "（ADR-023 ⑥）。")


def _story_module():
    if str(SERVER) not in sys.path:
        sys.path.insert(0, str(SERVER))
    import gateway.story as st  # noqa: PLC0415 — offline import, cached
    return st


@contextlib.contextmanager
def _organize_stub(front, reply):
    """整理回合桩（front 冻结 seam `_openclaw_chat_once`）返回 reply；None = 归档失败路径。"""
    def _fake(system_text, user_text, timeout_s=10.0, **kwargs):  # noqa: ANN001
        return reply

    old = getattr(front, "_openclaw_chat_once", None)
    front._openclaw_chat_once = _fake
    try:
        yield
    finally:
        if old is None:
            front.__dict__.pop("_openclaw_chat_once", None)
        else:
            front._openclaw_chat_once = old


# =========================================================================== #
# EP-C1 — buy_pet_item 薄意图：只读预览确认帧 + 模型不产价格 + 拒绝语音               #
# =========================================================================== #


class EpC1BuyIntentConfirm(unittest.TestCase):
    """coverage: EP-C1 / PET-CLOUD-E4 / D-7/D-14 / S-F7.2-AC1/AC4 / 契约 §1.3⑨ item_name。"""

    maxDiff = None

    def test_ep_c1_buy_intent_preview_confirm_no_write(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("preview_pet_purchase")
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_c1a_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 3 修订：front 预览走 wall-clock，bootstrap(EP_T0) 绝对全满初值
                # 在任意运行日都使 fish 预览被判据层拒绝 —— 改 wall-relative 饿档。
                _seed_hungry_pet(state)
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                before = Path(state).read_bytes()
                # 载荷塞了 points=999 / reason=伪造 —— front 必须忽略（模型不产价格事由）。
                consumed = _consume_intent(
                    front, dev, _buy_intent_payload("fish", points=999,
                                                    reason="我自己编的"), up)
                self.assertTrue(
                    consumed,
                    "EP-C1 RED: buy_pet_item 薄意图未被 front 截获消费（设计态红）。")
                confirms = _view_frames(dev.sent_text, "points_confirm")
                self.assertEqual(
                    len(confirms), 1,
                    f"EP-C1 RED: 购买预览通过后确认帧 {len(confirms)} 帧（应恰一帧）。")
                data = confirms[0]["data"]
                self.assertEqual(data.get("item_name"), "小鱼干",
                                 "EP-C1 RED: 确认帧 item_name 非目录展示名。")
                self.assertEqual(
                    data.get("points"), 1,
                    "EP-C1 RED: 确认帧 points 非固定价 1 —— 载荷伪造的 999 被采信"
                    "（模型不产价格，价格取目录单源，契约 §1.4）。")
                self.assertEqual(
                    data.get("reason"), "给小伴买小鱼干",
                    "EP-C1 RED: 确认帧事由非 front 生成的「给小伴买<名>」—— 载荷伪造事由"
                    "被采信或事由未按契约生成。")
                self.assertEqual(
                    data.get("balance_after"), 9,
                    "EP-C1 RED: balance_after 预览值非 当前余额−价。")
                self.assertTrue(
                    isinstance(data.get("timeout_sec"), (int, float))
                    and not isinstance(data.get("timeout_sec"), bool)
                    and data["timeout_sec"] > 0,
                    "EP-C1 RED: timeout_sec 非正数（确认窗键帽族）。")
                self.assertNotIn(
                    "restore", data,
                    "EP-C1 RED: points_confirm 出现 restore 键 —— 契约 §1.3⑨ restore"
                    "不适用（PDC-B1 既有钉条被破）。")
                self.assertEqual(
                    Path(state).read_bytes(), before,
                    "EP-C1 RED: 预览确认阶段写了状态文件 —— 确认环只在设备 ok 回执后落账"
                    "（ADR-022 ⑨ 写前授权；pending 意图零落账）。")
                self.assertFalse(
                    _view_frames(dev.sent_text, "points_home"),
                    "EP-C1 RED: 预览阶段推了 points_home —— 预览不落账不推权威视图。")
                self.assertTrue(
                    _speech_texts(up),
                    "EP-C1 RED: 确认窗出现时未注入确认提示语（需求 WF-F7-01：小伴口头报"
                    "确认提示语，不由模型回复文字承载）。")
                pending = front._points_pending_get(dev) or {}
                command_id = data.get("command_id")
                self.assertIn(
                    command_id, pending,
                    "EP-C1 RED: 购买意图未建本连接 pending —— 确认环闭集校验失去依据。")
                self.assertIn(
                    "fish", json.dumps(pending.get(command_id), ensure_ascii=False),
                    "EP-C1 RED: pending 条目未携带商品 id —— 回执无法按种类分派购买/扣分。")

    def test_ep_c1b_refusal_speaks_no_frames(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("preview_pet_purchase")
        with tempfile.TemporaryDirectory(prefix="ep_c1b_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 3 修订：bootstrap(now=None) = wall 全满（任意运行日成立）→
                # 鱼干在判据层被拒；拒绝期望不再依赖 EP_T0 绝对时间戳。
                _seed_pet_via_bootstrap(state, None)  # 全满 → 鱼干拒绝
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                before = Path(state).read_bytes()
                _consume_intent(front, dev, _buy_intent_payload("fish"), up)
                self.assertFalse(
                    _view_frames(dev.sent_text, "points_confirm"),
                    "EP-C1 RED: 拒绝沿仍下发确认帧 —— 判据在执行器复核、拒绝不进确认环。")
                self.assertFalse(
                    _view_frames(dev.sent_text, "points_home"),
                    "EP-C1 RED: 拒绝沿推了 points_home 伪造成功。")
                speeches = _speech_texts(up)
                self.assertTrue(
                    speeches,
                    "EP-C1 RED: 拒绝未注入任何语音 —— 不能买就一定说出来、不得静默"
                    "（S-F7.2-AC3 / D-8）。")
                self.assertTrue(
                    any(t.strip() for t in speeches),
                    "EP-C1 RED: 拒绝语音为空串 —— 说出来必须是可播报的如实原因。")
                self.assertEqual(
                    Path(state).read_bytes(), before,
                    "EP-C1 RED: 拒绝沿写了状态文件 —— 拒绝不扣分不改状态。")

    def test_ep_c1c_executor_hard_failure_soothes_zero_write(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("preview_pet_purchase")
        with tempfile.TemporaryDirectory(prefix="ep_c1c_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                _seed_pet_via_bootstrap(state, EP_T0)
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                before = Path(state).read_bytes()
                original_preview = getattr(front.gw_points, "preview_pet_purchase", None)

                def _preview_boom(*args, **kwargs):
                    raise OSError("simulated offline persistence failure")

                setattr(front.gw_points, "preview_pet_purchase", _preview_boom)
                try:
                    _consume_intent(front, dev, _buy_intent_payload("fish"), up)
                finally:
                    if original_preview is None:
                        try:
                            delattr(front.gw_points, "preview_pet_purchase")
                        except AttributeError:
                            pass
                    else:
                        setattr(front.gw_points, "preview_pet_purchase",
                                original_preview)
                speeches = _speech_texts(up)
                self.assertTrue(
                    any(t.strip() for t in speeches),
                    "EP-C1 RED: 执行器硬失败（断网近似，EQ-6）零语音 —— 失败安抚缺失"
                    "（NFR-OFF-1 / S-F7.2-AC7 可见安抚）。")
                self.assertFalse(
                    _view_frames(dev.sent_text, "points_confirm"),
                    "EP-C1 RED: 硬失败仍下发确认帧。")
                self.assertEqual(
                    Path(state).read_bytes(), before,
                    "EP-C1 RED: 硬失败写了状态文件 —— 不暂存补记、不本地假成交。")


# =========================================================================== #
# EP-C2 — 取消 / 超时 / 跨连接 / 迟到回执零落账                                    #
# =========================================================================== #


class EpC2CancelTimeoutEphemeral(unittest.TestCase):
    """coverage: EP-C2 / PET-CLOUD-E4 / S-F7.2-AC4 / ADR-022 ⑤（购买沿用同族）。"""

    maxDiff = None

    def test_ep_c2_cancel_timeout_and_cross_connection_no_write(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_c2_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 3 修订：wall-relative 饿档 —— 三次 fish 意图的预览通过不随运行日滑动。
                _seed_hungry_pet(state)
                baseline = pts.read_state(state)
                # ---- 取消沿 ----
                up1 = _FakeUpstream()
                dev1 = _FakeDeviceSocket()
                _consume_intent(front, dev1, _buy_intent_payload("fish"), up1)
                cid1 = (_view_frames(dev1.sent_text, "points_confirm")[-1]["data"]
                        or {}).get("command_id")
                _send_uplink(front, "sess-ep-c2a", _confirm_uplink(
                    "sess-ep-c2a", cid1, "cancel"), dev1, up1)
                self.assertEqual(
                    len([e for e in pts.read_state(state)["entries"]
                         if str(e["reason"]).startswith("给小伴买")]), 0,
                    "EP-C2 RED: 取消决策落了账 —— 取消不扣任何东西（S-F7.2-AC4）。")
                self.assertTrue(
                    _speech_texts(up1), "EP-C2 RED: 取消沿未给轻回应。")
                # ---- 超时沿 + 迟到 ok 不当确认 ----
                up2 = _FakeUpstream()
                dev2 = _FakeDeviceSocket()
                _consume_intent(front, dev2, _buy_intent_payload("fish"), up2)
                cid2 = (_view_frames(dev2.sent_text, "points_confirm")[-1]["data"]
                        or {}).get("command_id")
                sweep = getattr(front, "_points_confirm_sweep", None)
                if not callable(sweep):
                    raise AssertionError(
                        "EP RED: front_app.py 无 _points_confirm_sweep —— 购买 pending "
                        "超时巡检缝缺席（设计态红；ADR-022 ⑤ 静默取消沿）。")
                asyncio.run(sweep(
                    now=datetime.now(dt_timezone.utc) + timedelta(seconds=60)))
                _send_uplink(front, "sess-ep-c2b", _confirm_uplink(
                    "sess-ep-c2b", cid2, "ok"), dev2, up2)
                self.assertEqual(
                    len([e for e in pts.read_state(state)["entries"]
                         if str(e["reason"]).startswith("给小伴买")]), 0,
                    "EP-C2 RED: 超时后的迟到 ok 回执落了账 —— 超时即丢弃，绝不转为默认确认。")
                # ---- 跨连接回执拒绝 ----
                up3 = _FakeUpstream()
                dev3 = _FakeDeviceSocket()
                _consume_intent(front, dev3, _buy_intent_payload("fish"), up3)
                cid3 = (_view_frames(dev3.sent_text, "points_confirm")[-1]["data"]
                        or {}).get("command_id")
                up_other = _FakeUpstream()
                dev_other = _FakeDeviceSocket()
                _send_uplink(front, "sess-ep-c2c", _confirm_uplink(
                    "sess-ep-c2c", cid3, "ok"), dev_other, up_other)
                self.assertEqual(
                    len([e for e in pts.read_state(state)["entries"]
                         if str(e["reason"]).startswith("给小伴买")]), 0,
                    "EP-C2 RED: 跨连接回执落了账 —— pending 按连接权威，防伪造确认唯一机制被破。")
                after = pts.read_state(state)
                self.assertEqual(after["balance"], baseline["balance"],
                                 "EP-C2 RED: 取消/超时/跨连接沿动了余额。")
                self.assertEqual(after["revision"], baseline["revision"],
                                 "EP-C2 RED: 拒收沿递增了 revision。")


# =========================================================================== #
# EP-C3 — 成交帧序恒序 + act 闭集映射                                              #
# =========================================================================== #


class EpC3DealFrameSequence(unittest.TestCase):
    """coverage: EP-C3 / PET-CLOUD-E4 / §5.10 v0.3 F2 / ADR-023 ⑦ / S-F7.2-AC5。"""

    maxDiff = None

    def _assert_deal_frames(self, dev, up, sid, front, item, expect_act,
                            frames_before):
        new_frames = _display_payloads(dev.sent_text[frames_before:])
        self.assertEqual(
            len(new_frames), 3,
            f"EP-C3 RED: 成交后设备收到 {len(new_frames)} 帧（应恰三帧："
            "points_home → 空 data home → 演出 home）—— 缺帧或演出后被巡检状态帧覆盖。")
        home_frame, empty_frame, act_frame = new_frames
        self.assertEqual(home_frame["view"], "points_home",
                         f"EP-C3 RED: 成交第一帧非 points_home（实得 {home_frame['view']}）"
                         "—— 恒序为 points_home(restore) → 空 data home → 演出 home。")
        self.assertIs(
            home_frame["data"].get("restore"), True,
            "EP-C3 RED: 成交 points_home 未带 restore:true —— 只填缓存不接管前台"
            "（ADR-023 ⑦）。")
        self.assertEqual(empty_frame["view"], "home",
                         "EP-C3 RED: 成交第二帧非 home（回首页帧）—— 无论从哪页发起"
                         "购买都必须先收到回首页帧（§5.10 v0.3 F2）。")
        self.assertFalse(
            (empty_frame["data"] or {}).get("pet") or
            (empty_frame["data"] or {}).get("upcoming"),
            "EP-C3 RED: 回首页帧带了数据 —— 回首页帧必须为空 data（带数据只注入不导航）。")
        self.assertEqual(act_frame["view"], "home",
                         "EP-C3 RED: 成交第三帧非 home 演出帧。")
        pet = (act_frame["data"] or {}).get("pet") or {}
        self.assertEqual(
            pet.get("act"), expect_act,
            f"EP-C3 RED: 演出 act={pet.get('act')!r} 非 {expect_act}（商品映射"
            "fish/milk/can→eat、yarn→play、bath→bath）。")
        self.assertIn(pet.get("face"), PET_FACE_CLOSED,
                      "EP-C3 RED: 演出帧 face 出闭集。")
        self.assertTrue(
            isinstance(pet.get("bubble"), str) and pet["bubble"].strip(),
            "EP-C3 RED: 演出帧缺气泡（成交后小伴说一句话，S-F7.2-AC5）。")

    def test_ep_c3_deal_push_order_three_frames_from_any_page(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_c3_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 3 修订：wall-relative 饿档 —— 第一拍 fish 成交不随运行日滑动。
                _seed_hungry_pet(state)
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                sid = "sess-ep-c3"
                # 从「积分详细账本页」语境发起（非首页）—— 帧序恒同，先回首页。
                _send_uplink(front, sid, _ctx_uplink("points_ledger"), dev, up)
                _, frames_before = _deal_roundtrip(front, sid, dev, up, "fish")
                self._assert_deal_frames(dev, up, sid, front, "fish", "eat",
                                         frames_before)
                # 第二件：直接改状态构造可买组合（EQ-3），验证帧序恒定 + act=play。
                # 矛盾 3 修订：二三拍 fixture 同步 wall-relative 化（EP_T0 绝对时间戳
                # 使行为随运行日滑动：喂食基准滑过 3 天即冬眠，yarn/bath 会被拒）。
                now2 = _wall_now()
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 6,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(now2 - 12 * HOUR, now2 - 5 * DAY,
                                        now2 - 12 * HOUR, 0),
                })
                _, frames_before2 = _deal_roundtrip(front, sid, dev, up, "yarn")
                self._assert_deal_frames(dev, up, sid, front, "yarn", "play",
                                         frames_before2)
                # 第三件：洗澡（干净可改善）。
                now3 = _wall_now()
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 3,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(now3 - 12 * HOUR, now3 - 12 * HOUR,
                                        now3 - 12 * HOUR, 2),
                })
                _, frames_before3 = _deal_roundtrip(front, sid, dev, up, "bath")
                self._assert_deal_frames(dev, up, sid, front, "bath", "bath",
                                         frames_before3)


# =========================================================================== #
# EP-C4 — 巡检基准先更新（成交后静默）+ 状态变化推恰一帧且不催促                      #
# =========================================================================== #


class EpC4ObserveBaselineQuiet(unittest.TestCase):
    """coverage: EP-C4 / PET-CLOUD-E4 / §5.10 F2(c) / S-F7.1-AC6 机械半 / D-13。"""

    maxDiff = None

    def test_ep_c4_observe_quiet_after_deal_and_pushes_state_change(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_c4_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 3 修订：wall-relative 饿档 —— 成交拍 fish 不随运行日滑动。
                _seed_hungry_pet(state)
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                with _registered_alert_legs(front, dev, up):
                    # 成交前先跑一次巡检：建立两族观察基线并顺带钉「冷启动巡检只建基线
                    # 零帧」（未观察过连接不推帧的既有语义在位）。注：单靠本拍对变异
                    # 证据 8 无判别力（第二轮变异实跑证实，判别载体见下方顺序锚）。
                    asyncio.run(front.run_points_observe_once())
                    # ---- 成交：推演出帧之后巡检必须静默（基准在演出帧前更新）----
                    sid = "sess-ep-c4"
                    _consume_intent(front, dev, _buy_intent_payload("fish"), up)
                    cid = (_view_frames(dev.sent_text, "points_confirm")[-1]["data"]
                           or {}).get("command_id")
                    # 机制级顺序锚（EP-C4 / §5.10 F2(c)「基准在推演出帧之前更新」；
                    # 判别变异证据 8）：「基线更新移到三帧推送之后」在事后帧观察上等价
                    # （处理函数返回前基线总被置为成交后状态，成交前建基线也救不了 ——
                    # 第二轮变异实跑证实），唯一判别载体 = 成交回执拍内基线更新与演出帧
                    # 推送的真实调用顺序（运行时源锚代理，包装真实缝只记序不改行为）。
                    # 只包 ok 回执拍：intent 拍的 points_confirm 预览帧不含基线更新、
                    # 混入会污染事件序。
                    order = []
                    orig_set = front._points_observed_set
                    orig_push = front._push_display_payload

                    def _rec_set(ws, snapshot):
                        order.append("baseline")
                        return orig_set(ws, snapshot)

                    async def _rec_push(ws, payload):
                        order.append("push")
                        return await orig_push(ws, payload)

                    front._points_observed_set = _rec_set
                    front._push_display_payload = _rec_push
                    try:
                        _send_uplink(front, sid, _confirm_uplink(sid, cid, "ok"), dev, up)
                    finally:
                        front._points_observed_set = orig_set
                        front._push_display_payload = orig_push
                    self.assertIn(
                        "push", order,
                        "EP-C4 RED(前提): 成交拍未推任何演出帧 —— fixture/链路偏移。")
                    self.assertIn(
                        "baseline", order,
                        "EP-C4 RED: 成交回执拍未更新观察基线 —— 两族基线换新缺失"
                        "（§5.10 F2(c)；巡检会把成交当外部变更再推帧）。")
                    self.assertLess(
                        order.index("baseline"), order.index("push"),
                        f"EP-C4 RED: 成交拍事件序 {order} —— 观察基线更新未先于演出帧"
                        "推送（§5.10 F2(c)「基准在推演出帧之前更新」被破；变异证据 8 "
                        "判别锚）。")
                    frames_after_deal = len(dev.sent_text)
                    asyncio.run(front.run_points_observe_once())
                    self.assertEqual(
                        len(dev.sent_text), frames_after_deal,
                        "EP-C4 RED: 成交后巡检又推了帧 —— 比较基准未在推演出帧之前更新，"
                        "状态帧/重复 points_home 会盖掉成交演出（§5.10 F2(c)；PET-CLOUD-E4 破）。")
                # ---- 状态变化：恰一帧 home data.pet 状态帧，零催促语音 ----
                # 修订（第二轮）：本段原先落在假腿注销（with 块结束）之后，巡检按既有
                # 冻结语义只遍历已登记在线腿，恒 0 帧、状态帧断言空过 —— 重新登记假腿
                # 后并回 with 块执行。
                # 矛盾 3 修订：phase2 fixture wall-relative 化（喂食基准滑过 3 天即
                # 冬眠，face 会从 wilted 滑成 sleeping）。
                with _registered_alert_legs(front, dev, up):
                    wnow = _wall_now()
                    _write_raw_state(state, {
                        "revision": _raw_state(state)["revision"],
                        "balance": _raw_state(state)["balance"],
                        "entries": _raw_state(state)["entries"],
                        "pet": _pet_storage(wnow - 12 * HOUR, wnow - 5 * DAY,
                                            wnow - 12 * HOUR, 0),
                    })
                    frames_before = len(dev.sent_text)
                    # 矛盾 4 修订：intent 拍的确认提示语已在本 up 腿累计（EP-C1a 钉的真值），
                    # 巡检后恒空断言与之矛盾 —— 改增量式：快照后断言巡检调用不新增语音，
                    # 「状态帧零催促」的本体保留。
                    speech_before_observe = len(_speech_texts(up))
                    asyncio.run(front.run_points_observe_once())
                    new_frames = _display_payloads(dev.sent_text[frames_before:])
                    pet_frames = [f for f in new_frames
                                  if f["view"] == "home" and (f["data"] or {}).get("pet")]
                    self.assertEqual(
                        len(pet_frames), 1,
                        f"EP-C4 RED: 状态变化后推了 {len(pet_frames)} 帧 home 宠物状态帧"
                        "（应恰一帧；重复推送会闪烁，漏推则首页表情卡死在旧状态）。")
                    pet = pet_frames[0]["data"]["pet"]
                    self.assertEqual(
                        pet.get("face"), "wilted",
                        "EP-C4 RED: 状态帧 face 未反映现算结果（好无聊应 wilted）。")
                    self.assertNotIn(
                        "act", pet,
                        "EP-C4 RED: 巡检状态帧携带 act —— act 只在购买成交的那一帧出现"
                        "（契约 §1.3⑥）。")
                    self.assertEqual(
                        len(_speech_texts(up)), speech_before_observe,
                        "EP-C4 RED: 状态推送伴随了语音 —— 小伴不主动提醒、不催孩子照顾"
                        "（S-F7.1-AC6 机械半；状态帧是纯数据面，巡检拍不得新增任何语音）。")
                    self.assertFalse(
                        [f for f in new_frames if f["view"] == "points_home"],
                        "EP-C4 RED: 宠物状态变化触发了 points_home —— revision 未变不得推。")
                    # ---- 无变化零帧 ----
                    frames_before2 = len(dev.sent_text)
                    asyncio.run(front.run_points_observe_once())
                    self.assertEqual(
                        len(dev.sent_text), frames_before2,
                        "EP-C4 RED: 状态无变化时巡检重复推帧 —— (face,bubble) 基线未生效。")


# =========================================================================== #
# EP-C5 — 来源门禁：front 专属键 relay 恒拒 / self_push 放行 / 决定类五值            #
# =========================================================================== #


class EpC5SourceGate(unittest.TestCase):
    """coverage: EP-C5 / PET-CLOUD-E4 / D-14 / 契约 §1.4 表后段 + §1.5 第 3 条。"""

    maxDiff = None

    def test_ep_c5_engine_source_front_exclusive_keys_rejected(self):
        ds = _display_schema()
        self.assertEqual(
            len(ds.VALID_VIEWS), 10,
            "EP-C5 RED: display 白名单基数非 10 —— 本批零新增 view（契约 §1.5 基数恒定）。")
        actions = getattr(ds, "GATEWAY_DECISION_CONTROL_ACTIONS", None)
        self.assertIsInstance(actions, (set, frozenset),
                              "EP-C5 RED(infra): GATEWAY_DECISION_CONTROL_ACTIONS 缺失。")
        self.assertIn(
            "buy_pet_item", actions,
            "EP-C5 RED: buy_pet_item 未入网关决定类 —— 引擎来源同名 action 将落 unknown "
            "兜底被拒而非决定类门禁（拒绝理由错位，来源语义不可归因）。")
        for legacy in ("end_session", "start_organizing", "add_points", "deduct_points"):
            self.assertIn(
                legacy, actions,
                f"EP-C5 RED: 既有决定类成员 {legacy} 被摘出集合（只许扩、不许摘）。")
        self.assertEqual(
            set(getattr(ds, "SELF_PUSH_EXEMPT_CONTROL_ACTIONS", set())),
            {"start_organizing", "end_session"},
            "EP-C5 RED: SELF_PUSH_EXEMPT_CONTROL_ACTIONS 被改动 —— 豁免口只许既有两员。")
        # ---- 引擎来源（relay, self_push=False）front 专属键一律拒转 ----
        ok_pet_frame = {"view": "home", "data": {"pet": {"face": "happy",
                                                         "bubble": "我今天很开心！"}}}
        ok, reason = ds.validate_display(ok_pet_frame, self_push=False)
        self.assertFalse(
            ok,
            f"EP-C5 RED: 引擎来源 home data.pet 被放行（{reason}）—— pet 只能由 front "
            "产生，引擎 display 流来源拒转（契约 §1.5 第 3 条）。")
        ok_award = {"view": "story_text", "data": {"id": "s1", "title": "t",
                                                   "date": "2026-12-15",
                                                   "text": "正文", "points_award": 1}}
        ok, reason = ds.validate_display(ok_award, self_push=False)
        self.assertFalse(
            ok,
            f"EP-C5 RED: 引擎来源 story_text points_award 被放行 —— front 专属键拒转缺失。")
        ok_refused = {"view": "points_ledger",
                      "data": {"revision": 1, "balance": 0, "items": [],
                               "page": {"total": 0, "next_cursor": None,
                                        "has_more": False, "reset": True},
                               "restore": True, "delete_refused": "pt_abc"}}
        ok, reason = ds.validate_display(ok_refused, self_push=False)
        self.assertFalse(
            ok,
            f"EP-C5 RED: 引擎来源 points_ledger delete_refused 被放行 —— 设备可见的拒绝"
            "标记只能由 front 产生。")
        ok, reason = ds.validate_display(
            {"view": "control", "data": {"action": "buy_pet_item", "item": "fish"}},
            self_push=False)
        self.assertFalse(
            ok, "EP-C5 RED: 引擎来源 buy_pet_item 薄意图经 relay 透传（决定类恒拒）。")
        self.assertNotIn(
            "unknown", reason,
            f"EP-C5 RED: buy_pet_item 被拒理由落 unknown 兜底（{reason}）—— 必须命中"
            "网关决定类分支，来源语义可归因（非 unknown 偶然变绿）。")
        # 负控制组：不带 pet 的普通 home 引擎来源照常放行（防门禁过宽 vacuous）。
        ok, reason = ds.validate_display({"view": "home", "data": {}}, self_push=False)
        self.assertTrue(
            ok, f"EP-C5 RED(前提): 普通 home 引擎来源被误拒（{reason}）—— 门禁过宽。")

    def test_ep_c5b_self_push_admits_and_floors_new_shapes(self):
        ds = _display_schema()
        # ---- self_push 放行三件 front 专属键 ----
        ok, reason = ds.validate_display(
            {"view": "home", "data": {"pet": {"face": "wilted",
                                              "bubble": "我好饿呀，想吃小鱼干"}}},
            self_push=True)
        self.assertTrue(ok, f"EP-C5 RED: self_push 合法 data.pet 帧被拒（{reason}）。")
        ok, reason = ds.validate_display(
            {"view": "home", "data": {"pet": {"face": "happy", "bubble": "真好吃",
                                              "act": "eat"}}},
            self_push=True)
        self.assertTrue(ok, f"EP-C5 RED: self_push 合法演出帧（带 act）被拒（{reason}）。")
        ok, reason = ds.validate_display(
            {"view": "story_text", "data": {"id": "s1", "title": "t",
                                            "date": "2026-12-15", "text": "正文",
                                            "points_award": 1}},
            self_push=True)
        self.assertTrue(ok, f"EP-C5 RED: self_push 合法 points_award 帧被拒（{reason}）。")
        # ---- 形状 floor：闭集与类型违约拒绝 ----
        bad = [
            ({"view": "home", "data": {"pet": {"face": "ecstatic", "bubble": "x"}}},
             "face 出闭集"),
            ({"view": "home", "data": {"pet": {"face": "happy"}}}, "bubble 缺失"),
            ({"view": "home", "data": {"pet": {"face": "happy", "bubble": "x",
                                               "act": "dance"}}}, "act 出闭集"),
            ({"view": "home", "data": {"pet": "happy"}}, "pet 非对象"),
            ({"view": "story_text", "data": {"id": "s", "title": "t",
                                             "date": "d", "text": "x",
                                             "points_award": 0}}, "points_award 非正"),
            ({"view": "story_text", "data": {"id": "s", "title": "t",
                                             "date": "d", "text": "x",
                                             "points_award": True}}, "points_award bool"),
            ({"view": "story_text", "data": {"id": "s", "title": "t",
                                             "date": "d", "text": "x",
                                             "points_award": "1"}}, "points_award 字符串"),
            ({"view": "points_ledger", "data": {"revision": 1, "balance": 0,
                                                "items": [],
                                                "page": {"total": 0, "next_cursor": None,
                                                         "has_more": False,
                                                         "reset": True},
                                                "delete_refused": 123}},
             "delete_refused 非字符串"),
        ]
        for payload, label in bad:
            ok, reason = ds.validate_display(payload, self_push=True)
            self.assertFalse(
                ok,
                f"EP-C5 RED: 形状违约帧未拒（{label}，reason={reason}）—— floor 缺失，"
                "畸形帧入板盲渲染。")


# =========================================================================== #
# EP-C6 — 普通/QQ 扣分不改宠物状态 + pending 按种类分派                              #
# =========================================================================== #


class EpC6OrdinaryDeductUntouched(unittest.TestCase):
    """coverage: EP-C6 / PET-CLOUD-E4 / D-6/D-9 / S-F6.4 补充规则 / ADR-023 ⑨。"""

    maxDiff = None

    def test_ep_c6_ordinary_and_qq_deduct_do_not_touch_pet(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_c6_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 50, now=EP_T0)
                # 矛盾 3 修订：购买拍（fish 意图）在 wall-clock 下判据 —— fixture
                # wall-relative 化（fed=wall−30h 有点饿），保留 play_count=1 钉玩耍计数
                # 不变面。修订（第二轮）：purchase_ids 空种子 —— 原 ["pt_legacy"] 与末段
                # 断言「确认扣分后 len(_purchase_entry_ids)==0」自相矛盾（pt_legacy 一进
                # 种子登记表就非空）；pt_legacy 识别口径（事由写「给小伴买」的旧扣分仍可
                # 删）由 EP-E1 同族承载，本测试只钉「普通扣分零宠物面 + pending 分派」。
                _wall_c6 = _wall_now()
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 50,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(_wall_c6 - 30 * HOUR, _wall_c6 - 12 * HOUR,
                                        _wall_c6 - 12 * HOUR, 1),
                })
                pet_before = json.dumps(_raw_state(state).get("pet"), sort_keys=True)
                # ---- 普通语音扣分往返：落账但宠物状态逐字不变 ----
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                sid = "sess-ep-c6"
                _consume_intent(front, dev, {
                    "view": "control",
                    "data": {"action": "deduct_points", "points": 5,
                             "reason": "兑换铅笔"}}, up)
                cid = (_view_frames(dev.sent_text, "points_confirm")[-1]["data"]
                       or {}).get("command_id")
                _send_uplink(front, sid, _confirm_uplink(sid, cid, "ok"), dev, up)
                self.assertEqual(
                    pts.read_state(state)["balance"], 45,
                    "EP-C6 RED(前提): 普通扣分未落账 —— fixture/链路偏移。")
                self.assertEqual(
                    json.dumps(_raw_state(state).get("pet"), sort_keys=True),
                    pet_before,
                    "EP-C6 RED: 普通语音扣分改写了宠物状态 —— 扣分与生效同临界区只属于"
                    "购买入口，普通 deduct 零宠物面（D-6 / S-F6.4 补充规则）。")
                # ---- QQ CLI 扣分：宠物状态不变 ----
                result = subprocess.run(
                    [sys.executable, "-m", "gateway.points", "deduct",
                     "--points", "2", "--reason", "兑换橡皮",
                     "--command-id", "qq-ep-c6"],
                    cwd=str(SERVER),
                    env={**os.environ, POINTS_STATE_ENV: state},
                    capture_output=True, text=True, timeout=60)
                self.assertEqual(
                    result.returncode, 0,
                    f"EP-C6 RED(前提): QQ CLI deduct 失败 rc={result.returncode} "
                    f"stderr={result.stderr.strip()[:200]}。")
                self.assertEqual(
                    json.dumps(_raw_state(state).get("pet"), sort_keys=True),
                    pet_before,
                    "EP-C6 RED: QQ 通道扣分改写了宠物状态 —— 家长提到宠物商品按普通扣分"
                    "落账、小伴状态不变（human 2026-12-13 裁「不用做这个功能」）。")
                # ---- pending 按种类分派：购买 pending 与扣分 pending 互不串味 ----
                _seed_points(pts, state, 20, now=EP_T0 + HOUR)
                up2 = _FakeUpstream()
                dev2 = _FakeDeviceSocket()
                _consume_intent(front, dev2, _buy_intent_payload("fish"), up2)
                buy_cid = (_view_frames(dev2.sent_text, "points_confirm")[-1]["data"]
                           or {}).get("command_id")
                _consume_intent(front, dev2, {
                    "view": "control",
                    "data": {"action": "deduct_points", "points": 1,
                             "reason": "兑换贴纸"}}, up2)
                deduct_cid = (_view_frames(dev2.sent_text, "points_confirm")[-1]["data"]
                              or {}).get("command_id")
                self.assertNotEqual(
                    buy_cid, deduct_cid,
                    "EP-C6 RED(前提): 两个意图共用了 command_id。")
                entries_before = len(pts.read_state(state)["entries"])
                balance_before = pts.read_state(state)["balance"]
                _send_uplink(front, "sess-ep-c6b", _confirm_uplink(
                    "sess-ep-c6b", deduct_cid, "ok"), dev2, up2)
                state_now = pts.read_state(state)
                self.assertEqual(
                    state_now["balance"], balance_before - 1,
                    "EP-C6 RED: 先确认扣分 pending 未按普通扣分落账（种类分派错乱）。")
                self.assertEqual(
                    len(state_now["entries"]), entries_before + 1,
                    "EP-C6 RED: 扣分确认落账笔数不符。")
                self.assertEqual(
                    len(_purchase_entry_ids(state)), 0,
                    "EP-C6 RED: 确认扣分 pending 触发了购买 —— pending 种类分派被串味。")
                _send_uplink(front, "sess-ep-c6b", _confirm_uplink(
                    "sess-ep-c6b", buy_cid, "ok"), dev2, up2)
                self.assertEqual(
                    len(_purchase_entry_ids(state)), 1,
                    "EP-C6 RED: 后确认购买 pending 未成交 —— 同一连接两种 pending 必须"
                    "各自独立生效。")
                fish_entries = [e for e in pts.read_state(state)["entries"]
                                if e["reason"] == "给小伴买小鱼干"]
                self.assertEqual(
                    len(fish_entries), 1,
                    "EP-C6 RED: 购买成交分录缺失或重复。")


# =========================================================================== #
# EP-D1 — 独立宠物摘要：全页面注入 + 成交重注 + 内容三态无价格                       #
# =========================================================================== #


class EpD1PetSummaryInjection(unittest.TestCase):
    """coverage: EP-D1 / PET-CLOUD-E5 / D-10 / S-F7.4-AC1（数据源半）/ ADR-023 ⑧。"""

    maxDiff = None

    def test_ep_d1_injected_for_all_pages_and_reinjected_after_deal(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        _require_pts_seam("derive_pet_state")
        with tempfile.TemporaryDirectory(prefix="ep_d1_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                _seed_pet_via_bootstrap(state, EP_T0)
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                sid = "sess-ep-d1"
                # ---- 所有合法来源页的会话都注入（不只 home / 不只积分语境）----
                count_before = 0
                for page in ("home", "schedule", "story", "story_cover",
                             "points_home", "points_ledger"):
                    _send_uplink(front, sid, _ctx_uplink(page), dev, up)
                    frames = _pet_summary_frames(up)
                    self.assertGreater(
                        len(frames), count_before,
                        f"EP-D1 RED: source_page={page} 的会话未注入 kidpal_pet_summary "
                        "—— 摘要必须覆盖全部合法来源页（S-F7.4 问状态在任何页面都该答得上）。")
                    count_before = len(frames)
                summaries = [f.get("summary") for f in _pet_summary_frames(up)]
                self.assertTrue(
                    all(isinstance(s, str) and s.strip() for s in summaries),
                    "EP-D1 RED: 摘要为空/非字符串 —— 缺席摘要让模型只能编造状态。")
                # 三项状态与冬眠事实都在（不只最高优先级气泡）；不含价格。
                # 矛盾 3 修订：摘要派生走 wall-clock —— fixture wall-relative 化，
                # 三项档位（饱/开心满/脏）在任意运行日成立。
                _wall_d1 = _wall_now()
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 10,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(_wall_d1 - 12 * HOUR, _wall_d1 - HOUR,
                                        _wall_d1 - HOUR, 2),
                })
                _send_uplink(front, sid, _ctx_uplink("home"), dev, up)
                latest = _pet_summary_frames(up)[-1].get("summary") or ""
                self.assertIn(
                    "洗澡", latest,
                    "EP-D1 RED: 摘要缺干净状态事实（脏兮兮要洗澡）—— 只含最高优先级气泡"
                    "答不了「你开心吗」（技术方案 9）。")
                self.assertIn(
                    "开心", latest,
                    "EP-D1 RED: 摘要缺开心状态事实（脏兮兮但开心已满必须并陈）。")
                self.assertTrue(
                    (any(tok in latest for tok in ("饱", "饿"))),
                    "EP-D1 RED: 摘要缺吃饱状态事实（三项状态须齐备）。")
                self.assertFalse(
                    re.search(r"\d\s*分", latest),
                    "EP-D1 RED: 摘要含价格/分值数字 —— 摘要只含状态、不含价格"
                    "（ADR-023 ⑧；商品价格只在购买确认窗出现，S-F7.4 补充规则）。")
                # 冬眠事实进摘要（矛盾 3 修订：wall-relative，恒为 4 天前喂食）。
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 10,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(_wall_d1 - 4 * DAY, _wall_d1 - 12 * HOUR,
                                        _wall_d1 - 12 * HOUR, 0),
                })
                _send_uplink(front, sid, _ctx_uplink("home"), dev, up)
                latest = _pet_summary_frames(up)[-1].get("summary") or ""
                self.assertIn(
                    "冬眠", latest,
                    "EP-D1 RED: 冬眠事实未进摘要 —— 问「你在睡觉吗」只能瞎答（S-F7.4-AC1）。")
                # ---- 成交后重注 ----
                count_before = len(_pet_summary_frames(up))
                # 矛盾 3 修订：成交拍 fixture wall-relative 化 —— 原喂食基准 EP_T0
                # 在运行当日即「全满」，fish 会被判据层拒（wall−30h 恒为有点饿）。
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 10,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(_wall_now() - 30 * HOUR,
                                        _wall_now() - 60 * HOUR,
                                        _wall_now() - 12 * HOUR, 0),
                })
                _, frames_before = _deal_roundtrip(front, sid, dev, up, "fish")
                self.assertGreater(
                    len(_pet_summary_frames(up)), count_before,
                    "EP-D1 RED: 购买成交后未重注宠物摘要 —— 成交后回答仍是饿着的旧状态"
                    "（S-F7.4-AC1 答复与首页一致会立刻失真）。")


# =========================================================================== #
# EP-D2 — connection.py 占位与认领缝 + prompt.txt 三占位（源锚代理）                 #
# =========================================================================== #


class EpD2PromptCarrier(unittest.TestCase):
    """coverage: EP-D2 / PET-CLOUD-E5 / ADR-023 ⑧ / EQ-7 源锚代理。"""

    maxDiff = None

    def test_ep_d2_connection_py_claim_and_placeholder_chain(self):
        self.assertTrue(
            CONNECTION_PY.is_file(),
            "EP RED(infra): engine-patch/connection.py 不在世。")
        src = CONNECTION_PY.read_text(encoding="utf-8")
        self.assertIn(
            "kidpal_pet_summary", src,
            "EP-D2 RED: connection.py 无 kidpal_pet_summary 认领 token —— 独立宠物摘要"
            "内部帧将被当未知类型丢弃，模型收不到状态（ADR-023 ⑧ 缺席）。")
        self.assertIn(
            "{{pet_summary}}", src,
            "EP-D2 RED: connection.py 无 {{pet_summary}} 占位字面 —— 填充缝缺席。")
        self.assertRegex(
            src, r"def\s+_?kidpal\w*pet\w*\(",
            "EP-D2 RED: connection.py 无 pet 摘要认领方法（schedule/points 同型管道缺席）。")
        # change_system_prompt 串联：先 schedule 后 points 后 pet（三占位互不清除）。
        tree = __import__("ast").parse(src)
        change_fn = None
        for node in __import__("ast").walk(tree):
            if isinstance(node, __import__("ast").FunctionDef) and \
                    node.name == "change_system_prompt":
                change_fn = node
                break
        self.assertIsNotNone(
            change_fn,
            "EP-D2 RED(infra): change_system_prompt 单收口漂移 —— 须复核本断言锚。")
        body_src = __import__("ast").get_source_segment(src, change_fn) or ""
        pos_schedule = body_src.find("_kidpal_apply_schedule_summary")
        pos_points = body_src.find("_kidpal_apply_points_summary")
        pet_apply = re.search(r"_kidpal_apply_\w*pet\w*", body_src)
        self.assertGreater(
            pos_schedule, -1,
            "EP-D2 RED(前提): change_system_prompt 缺 schedule 填充 —— 既有管道漂移。")
        self.assertGreater(
            pos_points, -1,
            "EP-D2 RED: change_system_prompt 缺 points 填充 —— 课表/积分摘要回归被破。")
        self.assertIsNotNone(
            pet_apply,
            "EP-D2 RED: change_system_prompt 未串联 pet 占位填充 —— 摘要永远缺席。")
        self.assertGreater(
            pet_apply.start(), pos_points,
            "EP-D2 RED: pet 填充须在 schedule → points 之后串联（三种摘要各自原形重填"
            "互不清除，技术方案 9）。")

    def test_ep_d2b_prompt_txt_three_placeholders(self):
        self.assertTrue(
            AGENT_PROMPT_TXT.is_file(),
            "EP RED(infra): server/deploy/kidpal-agent-prompt.txt 不在世 —— 动态内容源漂移。")
        text = AGENT_PROMPT_TXT.read_text(encoding="utf-8")
        for placeholder in ("{{schedule_summary}}", "{{points_summary}}",
                            "{{pet_summary}}"):
            self.assertIn(
                placeholder, text,
                f"EP-D2 RED: 动态内容源缺 {placeholder} 占位 —— "
                + ("宠物摘要占位缺席（ADR-023 ⑧）。" if "pet" in placeholder
                   else "既有摘要占位回归被破。"))
        self.assertNotIn(
            "{{pet_price_summary}}", text,
            "EP-D2 RED: 出现了未知宠物价格占位 —— 摘要不含价格（价格只在确认窗）。")


# =========================================================================== #
# EP-D3 — 工作区 AGENTS / QQ skill / manifest 静态纪律（源锚代理）                   #
# =========================================================================== #


class EpD3PromptDiscipline(unittest.TestCase):
    """coverage: EP-D3 / PET-CLOUD-E5 / D-3/D-4 / S-F7.1-AC6 / S-F7.4-AC2/AC4 / EQ-7。"""

    maxDiff = None

    def test_ep_d3_workspace_agents_pet_round_discipline(self):
        self.assertTrue(
            WORKSPACE_AGENTS_MD.is_file(),
            "EP RED(infra): workspace-kidpal/AGENTS.md 不在世。")
        text = WORKSPACE_AGENTS_MD.read_text(encoding="utf-8")
        self.assertIn(
            "buy_pet_item", text,
            "EP-D3 RED: 工作区提示词缺 buy_pet_item 薄意图纪律 —— 模型会把购买写成"
            "普通扣分或编造价格（契约 §1.6 宠物回合纪律）。")
        self.assertIn(
            DELETE_REFUSED_COPY, text,
            "EP-D3 RED: 工作区提示词缺固定文案「买东西的记录不能删哦」—— 被问删除时"
            "必须一句话说明（S-F6.3 补充规则固定文案）。")
        self.assertTrue(
            ("不主动" in text and "催" in text),
            "EP-D3 RED: 工作区提示词缺「不主动提醒或催促」纪律（S-F7.1-AC6 / S-F7.4-AC2）。")
        self.assertIn(
            "宠物摘要", text,
            "EP-D3 RED: 工作区提示词缺「按宠物摘要如实回答」纪律（S-F7.4-AC1；摘要缺席"
            "时诚实说不知道）。")
        self.assertTrue(
            ("讲故事" in text and "add_points" in text),
            "EP-D3 RED: 工作区提示词缺「讲故事不发 add_points」纪律 —— 讲故事的 1 分由"
            "系统在归档成功时写入（契约 §1.6）。")

    def test_ep_d3b_qq_skill_refusal_and_no_pet_command(self):
        self.assertTrue(
            QQ_SKILL_MD.is_file(),
            "EP RED(infra): kidpal-points-write/SKILL.md 不在世。")
        text = QQ_SKILL_MD.read_text(encoding="utf-8")
        self.assertIn(
            "undeletable", text,
            "EP-D3 RED: QQ skill 缺 undeletable 标记处理 —— 删除购买分录被拒时 skill "
            "会把「不生效」误说成「已经不在了」（回执未先判标记）。")
        self.assertIn(
            DELETE_REFUSED_COPY, text,
            "EP-D3 RED: QQ skill 缺固定文案「买东西的记录不能删哦」（S-F6.4-AC3）。")
        self.assertNotIn(
            "buy_pet_item", text,
            "EP-D3 RED: QQ skill 出现 buy_pet_item —— QQ 不新增宠物命令（human 2026-12-13 "
            "裁「不用做这个功能」；家长提到宠物商品按普通扣分落账）。")

    def test_ep_d3c_manifest_deploys_change_manifest_files(self):
        self.assertTrue(
            MANIFEST_YAML.is_file(), "EP RED(infra): server/deploy/manifest.yaml 不在世。")
        text = MANIFEST_YAML.read_text(encoding="utf-8")
        for rel in ("server/gateway/points.py",
                    "server/gateway/front/front_app.py",
                    "server/deploy/engine-patch/connection.py",
                    "server/deploy/kidpal-agent-prompt.txt",
                    "server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md",
                    "server/deploy/openclaw-skills/workspace-main/"
                    "kidpal-points-write/SKILL.md"):
            self.assertIn(
                rel, text,
                f"EP-D3 RED: manifest.yaml 缺 {rel} 部署条目 —— 提示词/管道改动不上机"
                "（D-4 部署登记与实际内容源一致）。")


# =========================================================================== #
# EP-E1 — 执行器删除拒绝 fail-closed + 三通道兼容面                                 #
# =========================================================================== #


class EpE1DeleteRefusalExecutor(unittest.TestCase):
    """coverage: EP-E1 / PET-CLOUD-E6 / D-15 / S-F7.2-AC8 / §5.10 v0.4 五条实现包断言。"""

    maxDiff = None

    def _full_snapshot(self, pts, state):
        raw = _raw_state(state)
        state_now = pts.read_state(state)
        return {
            "raw": json.dumps(raw, sort_keys=True, ensure_ascii=False),
            "balance": state_now["balance"],
            "revision": state_now["revision"],
            "entry_count": len(state_now["entries"]),
        }

    def test_ep_e1_purchase_entry_delete_refused_all_invariants(self):
        pts = _points_module()
        buy = _require_pts_seam("buy_pet_item")
        award = _require_pts_seam("award_story_points")
        with tempfile.TemporaryDirectory(prefix="ep_e1_") as tmp:
            state = str(Path(tmp) / "state.json")
            # ---- 执行器路径：购买分录删除被拒，四样全不变 ----
            # 修订（第二轮）：种子余额 10 → 20 —— 原算术不可满足：10 −5（买罐头）+1
            # （故事）−1（删故事）= 5，legacy 扣 5 清零后第二笔 legacy 扣 2 被冻结余额
            # 护栏拒绝（实现拒绝是正确行为，夹具却期望成交）；20 分使全链
            # 20 −5 +1 −1 −5 −2 = 8 恒在余额以内。
            _seed_points(pts, state, 20, now=EP_T0)
            # 矛盾 1/2 修订：全满初值下罐头「两项都满才拒」必被拒、删除拒绝无从钉起
            # —— 饿档宠物（fed=T0−30h 有点饿）使购买真实成交并登记 purchase_ids。
            _write_raw_state(state, {
                "revision": _raw_state(state)["revision"],
                "balance": 20,
                "entries": _raw_state(state)["entries"],
                "pet": _pet_storage(EP_T0 - 30 * HOUR, EP_T0 - 12 * HOUR,
                                    EP_T0 - 12 * HOUR, 0),
            })
            receipt = buy(state, "can", now=EP_T0 + HOUR)
            purchase_id = receipt["entry"]["id"]
            self.assertIn(
                purchase_id, _purchase_entry_ids(state),
                "EP-E1 RED(前提): 购买分录未登记进 purchase_ids。")
            before = self._full_snapshot(pts, state)
            refused = pts.delete_entry(state, purchase_id)
            self.assertIs(
                refused.get("deleted"), False,
                "EP-E1 RED: 购买分录被删除 —— 买东西的记录不能删（human 2026-12-14 裁定"
                "oq-12；孩子不能靠删记录把积分要回来）。")
            self.assertTrue(
                refused.get("undeletable"),
                f"EP-E1 RED: 拒绝回执缺 undeletable 标记（实得 {refused!r}）—— "
                "front/QQ/CLI 靠它区分「已不在」与「不能删」。")
            self.assertIn(
                "pet", str(refused.get("undeletable")),
                "EP-E1 RED: undeletable 标记值未含 pet_purchase 语义 —— 拒绝原因不可归因。")
            self.assertEqual(
                self._full_snapshot(pts, state), before,
                "EP-E1 RED: 删除被拒后余额/宠物状态/分录列表/revision 有一项变化 —— "
                "fail-closed 必须零写入。")
            # ---- CLI 路径（QQ 通道同一条 CLI）：exit 0 + deleted=false + 标记 ----
            result = subprocess.run(
                [sys.executable, "-m", "gateway.points", "delete",
                 "--entry-id", purchase_id, "--command-id", "cli-ep-e1"],
                cwd=str(SERVER),
                env={**os.environ, POINTS_STATE_ENV: state},
                capture_output=True, text=True, timeout=60)
            self.assertEqual(
                result.returncode, 0,
                f"EP-E1 RED: CLI 删除购买分录 rc={result.returncode} —— 幂等 no-op 族"
                f"应 exit 0（语义拒绝才 exit 1）；stderr={result.stderr.strip()[:200]}。")
            self.assertIn(
                "deleted=false", result.stdout,
                f"EP-E1 RED: CLI 回执未标 deleted=false（stdout={result.stdout.strip()[:200]}）。")
            self.assertIn(
                "undeletable", result.stdout,
                "EP-E1 RED: CLI 回执缺 undeletable 键 —— QQ skill 无法区分拒绝与已不在。")
            self.assertEqual(
                self._full_snapshot(pts, state), before,
                "EP-E1 RED: CLI 删除路径写了状态。")
            # ---- 故事 +1 分录仍可删，删除后余额减 1 ----
            award(state, "sv-ep-e1", now=EP_T0 + 2 * HOUR)
            story_entry = next(e for e in pts.read_state(state)["entries"]
                               if e["reason"] == STORY_AWARD_REASON)
            balance_before = pts.read_state(state)["balance"]
            deleted = pts.delete_entry(state, story_entry["id"])
            self.assertIs(
                deleted.get("deleted"), True,
                "EP-E1 RED: 讲故事 +1 分录不可删 —— 加分记录不受购买保护（S-F7.3-AC4）。")
            self.assertEqual(
                pts.read_state(state)["balance"], balance_before - 1,
                "EP-E1 RED: 删除故事 +1 分录后余额未减 1。")
            # ---- 本批前旧「给小伴买」普通扣分 / 未登记普通分录仍可删 ----
            legacy = pts.deduct_points(state, 5, "给小伴买罐头",
                                       now=EP_T0 + 3 * HOUR, command_id="legacy-old")
            legacy2 = pts.deduct_points(state, 2, "兑换贴纸", now=EP_T0 + 4 * HOUR)
            pet_before = json.dumps(_raw_state(state).get("pet"), sort_keys=True)
            self.assertIs(
                pts.delete_entry(state, legacy["id"]).get("deleted"), True,
                "EP-E1 RED: 本批之前事由写「给小伴买」的旧扣分被误拒 —— 保护面只认 "
                "purchase_ids 登记表，不按事由字面猜（识别口径知情项）。")
            self.assertIs(
                pts.delete_entry(state, legacy2["id"]).get("deleted"), True,
                "EP-E1 RED: 未登记的普通扣分分录被误拒。")
            self.assertEqual(
                json.dumps(_raw_state(state).get("pet"), sort_keys=True), pet_before,
                "EP-E1 RED: 删除普通分录改写了宠物状态 —— 任意既有写入不得触碰 pet。")


# =========================================================================== #
# EP-E2 — 设备删除被拒：对账帧恰带 delete_refused，其余帧不带                        #
# =========================================================================== #


class EpE2DeleteRefusedFrame(unittest.TestCase):
    """coverage: EP-E2 / PET-CLOUD-E6 / §5.10 v0.4 帧标记条 / S-F6.2-AC3 云端半。"""

    maxDiff = None

    def test_ep_e2_device_delete_refused_frame_carries_exact_marker(self):
        pts = _points_module()
        front = _front()
        _require_pts_seam("buy_pet_item")
        with tempfile.TemporaryDirectory(prefix="ep_e2_") as tmp:
            state = str(Path(tmp) / "state.json")
            with _front_with_state(tmp):
                _seed_points(pts, state, 10, now=EP_T0)
                # 矛盾 1/2 修订：同 E1 —— 饿档宠物使罐头成交、purchase_ids 登记在位。
                _write_raw_state(state, {
                    "revision": _raw_state(state)["revision"],
                    "balance": 10,
                    "entries": _raw_state(state)["entries"],
                    "pet": _pet_storage(EP_T0 - 30 * HOUR, EP_T0 - 12 * HOUR,
                                        EP_T0 - 12 * HOUR, 0),
                })
                receipt = pts.buy_pet_item(state, "can", now=EP_T0 + HOUR)
                purchase_id = receipt["entry"]["id"]
                up = _FakeUpstream()
                dev = _FakeDeviceSocket()
                # ---- 删除购买分录：重推对账帧行为照常，但账本帧恰带 delete_refused ----
                _send_uplink(front, "sess-ep-e2", {
                    "type": "kidpal_points_delete", "id": purchase_id}, dev, up)
                homes = _view_frames(dev.sent_text, "points_home")
                ledgers = _view_frames(dev.sent_text, "points_ledger")
                self.assertTrue(
                    homes and ledgers,
                    "EP-E2 RED: 删除购买分录后未照常重推两帧对账 —— 设备将困在删除确认态"
                    "（隐式 ack 对账断裂）。")
                refused_frames = [f for f in ledgers
                                  if (f["data"] or {}).get("delete_refused")]
                self.assertEqual(
                    len(refused_frames), 1,
                    f"EP-E2 RED: 带 delete_refused 的账本帧 {len(refused_frames)} 帧"
                    "（应恰一帧）。")
                self.assertEqual(
                    refused_frames[0]["data"]["delete_refused"], purchase_id,
                    "EP-E2 RED: delete_refused 值非被拒的分录 id —— 设备按精确匹配退出"
                    "确认（不按事由猜测，固件包对端语义）。")
                self.assertEqual(
                    sum(1 for f in homes if (f["data"] or {}).get("delete_refused")), 0,
                    "EP-E2 RED: points_home 帧带了 delete_refused —— 该键只在账本帧上出现。")
                # ---- 其余账本帧不带：普通删除的重推帧零 delete_refused ----
                ordinary = pts.add_points(state, 3, "老师表扬", now=EP_T0 + 2 * HOUR)
                frames_before = len(dev.sent_text)
                _send_uplink(front, "sess-ep-e2", {
                    "type": "kidpal_points_delete", "id": ordinary["id"]}, dev, up)
                new_ledgers = _view_frames(dev.sent_text[frames_before:], "points_ledger")
                self.assertTrue(
                    new_ledgers, "EP-E2 RED(前提): 普通删除未重推对账帧。")
                self.assertFalse(
                    [f for f in new_ledgers if (f["data"] or {}).get("delete_refused")],
                    "EP-E2 RED: 普通删除的对账帧也带了 delete_refused —— 其他账本帧不得带。")
                self.assertIs(
                    new_ledgers[0]["data"].get("restore"), True,
                    "EP-E2 RED(前提): 删除重推帧非 restore —— 既有对账语义漂移。")


# --------------------------------------------------------------------------- #
# Coverage map（acceptanceRef -> test；plan 方向 / §5.10 / exitCriteria 对齐）   #
# --------------------------------------------------------------------------- #
#   EP-A1 -> test_ep_a1_pet_survives_every_write_and_initial_full
#             （plan A1；§5.10 v0.4 白名单条；PET-CLOUD-E1 首句）
#   EP-A2 -> test_ep_a2_levels_faces_and_priority / test_ep_a2b_clock_rollback_no_negative_decay
#             （plan A2；S-F7.1-AC1/AC2 优先级与七表情口径的云端半；§5.10 O-c）
#   EP-A3 -> test_ep_a3_freeze_levels_then_wake_resume_from_frozen
#             （plan A3；§5.10 v0.2 F3；PET-CLOUD-E1 冬眠句）
#   EP-A4 -> test_ep_a4_single_purchase_repairs_missing_timestamps /
#             test_ep_a4b_can_during_hibernation_happy_base_not_future
#             （plan A4；§5.10 O4 + v0.3 O-a；PET-CLOUD-E1 末句）
#   EP-A5 -> test_ep_a5_catalog_five_fixed_prices / test_ep_a5b_milk_twice_two_entries_and_mood_bands
#             （plan A5/A6 价目半；§5.10 v0.2 R1-F3 复核行；PET-CLOUD-E2 前两句）
#   EP-A6 -> test_ep_a6_refusals_ordered_zero_write（plan A6 拒绝半；D-8；PET-CLOUD-E2 拒绝句）
#   EP-A7 -> test_ep_a7_executor_exception_atomic_no_half_write /
#             test_ep_a7b_command_id_replay_once（plan A7；§5.10 首段原子性/重放；E3）
#   EP-B1 -> test_ep_b1_two_stories_each_plus_one_and_replay_idempotent
#             （plan B1；S-F7.3-AC1/AC3 + 补充规则同名覆盖重存；D-1/D-2；E3）
#   EP-B3 -> test_ep_b3_story_text_points_award_only_on_fresh_award
#             （plan B3；D-3；S-F7.3-AC5/S-F2.4-AC1；E3）
#   EP-C1 -> test_ep_c1_buy_intent_preview_confirm_no_write /
#             test_ep_c1b_refusal_speaks_no_frames / test_ep_c1c_executor_hard_failure_soothes_zero_write
#             （plan C1；S-F7.2-AC1/AC4/AC7；NFR-OFF-1 宠物购买边界；E4）
#   EP-C2 -> test_ep_c2_cancel_timeout_and_cross_connection_no_write（plan C2；E4）
#   EP-C3 -> test_ep_c3_deal_push_order_three_frames_from_any_page（plan C3；§5.10 v0.3 F2；E4）
#   EP-C4 -> test_ep_c4_observe_quiet_after_deal_and_pushes_state_change
#             （plan C4；§5.10 F2(c)；S-F7.1-AC6 机械半；E4）
#   EP-C5 -> test_ep_c5_engine_source_front_exclusive_keys_rejected /
#             test_ep_c5b_self_push_admits_and_floors_new_shapes（plan C5；D-14；E4）
#   EP-C6 -> test_ep_c6_ordinary_and_qq_deduct_do_not_touch_pet
#             （plan C6 + E4 末句；S-F6.4 补充规则；pending 种类分派）
#   EP-D1 -> test_ep_d1_injected_for_all_pages_and_reinjected_after_deal
#             （plan D1；S-F7.4-AC1 数据源半；E5）
#   EP-D2 -> test_ep_d2_connection_py_claim_and_placeholder_chain /
#             test_ep_d2b_prompt_txt_three_placeholders（plan D2；E5）
#   EP-D3 -> test_ep_d3_workspace_agents_pet_round_discipline /
#             test_ep_d3b_qq_skill_refusal_and_no_pet_command /
#             test_ep_d3c_manifest_deploys_change_manifest_files（plan D3/D4；E5）
#   EP-E1 -> test_ep_e1_purchase_entry_delete_refused_all_invariants
#             （plan E1/E3；§5.10 v0.4 五条；S-F7.2-AC8；E6）
#   EP-E2 -> test_ep_e2_device_delete_refused_frame_carries_exact_marker（plan E2；E6）
#   plan E4（四类旧注释刷新）= 文字同步，随本批落在
#             test_points_deduct_confirm.acceptance.py / test_session_end_intent.acceptance.py
#             注释行（非行为断言；既有行为断言由原冻结件自守）。
#   plan E5（既有回归保绿）= 本文件负锚（VALID_VIEWS==10 / SELF_PUSH_EXEMPT 零改动）+
#             全量基线命令守（redBaselineCommand）。
#   story 补充规则落点：S-F7.4 答复上屏（云端半）= EP-D1 + EP-D3；S-F7.4 断网安抚（问答面）
#             = GAP-EP-2 live；S-F7.1 不主动催促 = EP-C4 + EP-D3；S-F7.3 同名覆盖重存幂等
#             = EP-B1 重放段；S-F7.2-AC7 断网安抚 = EP-C1c。
#   exitCriteria：PET-CLOUD-E1=EP-A1/A2/A3/A4；E2=EP-A5/A6；E3=EP-A7/EP-B1/EP-B3；
#             E4=EP-C1..C6；E5=EP-D1..D3；E6=EP-E1/E2；E7=全量基线 + mutationRequired
#             （builder 实跑 mutation-evidence.md，本文件 REVISION LOG 预指名九个变异点）。
#   D-11（七种表情资产）landsIn package:261214-pet-k1b-firmware —— 本件零断言（dropped 正确项，
#             非缺口）。D-3 盖章可见半 / D-4 首页渲染 / D-7 确认窗可见半同归固件包。

if __name__ == "__main__":  # pragma: no cover — standalone runner
    unittest.main(verbosity=2)
