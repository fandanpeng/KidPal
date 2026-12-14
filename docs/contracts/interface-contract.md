# KidPal 端云接口契约（E1 统一响应格式 + B1 课表 MD 结构）

> 与 OpenClaw 对齐用。定义 OpenClaw 如何返回"语音 + 屏幕显示指令"，以及课表 MD 的存储结构。
> 配合 [docs/requirements.md](../requirements.md) F3（查字窗·笔顺演示需求）使用；笔顺 JSON 格式（D3）以本契约为权威。
> **方向 B 修订（2026-09-03 生效）**：端云通信转 WebSocket + Opus 流式（小智协议剖面，见 §四）；提醒由轮询改推送（§三重写）；本修订经契约门四题 human 批准（CDQ-260902，2026-09-03）+ spec v0.2 首次对抗审（260902-arch-review-kidpal-spec-v0.2）同 PR 原子落地。修订前 HTTP 形态信封草案存档：`delivery/changes/arch/260902-arch-review-shim-api-field-envelope/CONTRACT-CHANGE-PACKET.v1-http-field-envelope.superseded.md`。

---

## 一、E1 统一响应格式

### 1.1 核心思路

OpenClaw 的 `POST /v1/chat/completions` 返回纯文本。为让板子同时获得"要念的话"和"要显示的内容"，约定：
**OpenClaw 在回复文本末尾，用一个特殊 fenced block 嵌入结构化显示指令**，流式网关负责切分成两路：

```
OpenClaw 回复文本（示例）
─────────────────────────────
"勇"字这样写，一共 9 笔，跟着我一笔一画写哦！    ← 语音部分（送 TTS）

```display                                          ← 显示指令（网关提取，不念出来）
{ ...结构化JSON... }
```
─────────────────────────────
```

- **语音部分**（` ```display ` 之前的正文）→ 网关送 TTS（edge-tts）→ 句级流水线（LLM token 流→句切分→TTS）→ 下行 Opus 帧 → 设备播放
- **显示指令**（` ```display ` 块内 JSON）→ 网关提取并机械校验 → 经 `mcp` kidpal/display 工具调用下发 → 板子渲染

> 为什么用 ` ```display ` 而不是别的： fenced code block 是 Markdown 标准，DeepSeek 生成稳定；`display` 作为语言标记，网关用正则即可可靠切分，且不会误伤正文里的其他内容。

### 1.2 display 指令顶层结构

```json
{
  "view": "<视图类型>",
  "data": { ... },
  "speech_hint": "可选，覆盖TTS用的文本（默认用正文）"
}
```

`view` 决定板子切到哪个页面/怎么渲染。取值如下。

### 1.3 各 view 类型定义

#### ① `char` —— 查生字（接 D3 已定稿格式）
```json
{
  "view": "char",
  "data": {
    "char": "勇",
    "pinyin": "yǒng",
    "radical": "力",
    "strokeCount": 9,
    "strokes": ["M 547 677 Q ...", "..."],
    "medians": [[[547, 677], [547, 500], ...], "..."],
    "structure": "⿱甬力",
    "meaning": "勇敢；有胆量",
    "words": ["勇敢", "勇气"]
  }
}
```
板子行为：在当前宿主页上弹出会话内查字覆盖窗，显示静态完整示范字、拼音、笔画与释义；KEY 短按起播/重播笔顺动画（沿 medians），长按或 BOOT 关窗回原页且不翻页。查字窗不占主页面页位，也不显示页点；详细交互权威 = requirements §2.2/§2.3 与 F3。

#### ② `schedule` —— 课表页「一周总览」网格
完整网格载荷（front 计算后下发设备）：
```json
{
  "view": "schedule",
  "data": {
    "week": {
      "courses": [
        { "day": 0, "slot": 0, "name": "语文", "flags": 0 },
        { "day": 0, "slot": 2, "name": "口语", "flags": 1 }
      ]
    }
  }
}
```

- `day` = 0..6、`slot` = 0 上午 / 1 下午 / 2 晚上。**day 为 0 基：`day=0` 对应 B1「星期」列「周一」（数组下标自然序）**；一格多门 = 同 (day, slot) 多条，逐门列出。
- `flags` 位掩码：bit0 = ※ 临时安排（来自 B1「一次性安排」区块）、bit1 = 星标呼应（该课为 group_upcoming 判定的当前「接下来」标记项）。**备注不进网格载荷**（网格/首页只放课程名；备注露面处 = 语音答复 S-F1.3 AC4 + 提醒 speech S-F1.4）。
- **生产纪律（2026-09-21 契约门裁定）**：网格由 front 机械计算（schedule.py 唯一解析器，B1 三区块），**不由 LLM 生成**；「帮我显示课表」时 LLM 只发意图薄载荷 `{ "view": "schedule", "data": {} }`，front 截获后展开成完整网格再下发。旧「不进反白/星标等 UI 语义态」理念就此修订——※/星标判定信息（一次性安排区块归属、当前接下来标记项）只有云端可知、spec S-F1.2 AC3/AC4 要求板上呈现，故以 `flags` 位承载。
- **「今天」列不在载荷内**：板端按设备本地日期零点切换自行推导高亮列（spec S-F1.2 补充规则）。
- **`data.restore`**（可选布尔，additive——缺省（absent）或显式 `false` 时设备行为完全不变）：`true` = 恢复性载荷，只填网格缓存、不接管前台（P2 在屏时仅重绘本页）。降级双面注记：restore 载荷**板端入板后**解析失败 = 板端静默降级（记日志、缓存零变化、不弹提示、不动前台）；**front 校验面 V27**（脏块拒绝/降级提示、不入板盲渲染）在入板前独立生效——两层降级互不替代。
- **生产纪律（谁可置 `data.restore`）**：仅 front 后台附带推送路径可置 `restore`（触发时机属行为策略，权威承载 = arch §5.2 / ADR-005，不进契约）；意图薄载荷 `{view:schedule,data:{}}` 的展开（`expand_schedule_intent_payload`）恒不置——展开产物 = 主动展示、接管前台（M3-K3 冻结行为）。
- 板子行为：切到 P2 课表页渲染一周总览网格（学校课逐节、课外课逐门小字竖排、※/星标按 flags 渲染、今天列整列高亮）；`data.restore: true` 时除外——只填网格缓存、不接管前台，P2 在屏时仅重绘本页；薄载荷不直达设备（front 截获展开）；畸形/旧形状 data 由 front 机械校验拒绝并降级提示，不入板盲渲染（V27）。

- （契约变更记录：2026-09-21 经契约门批准重定义本 view data 形状——旧 `{title, items:[{time,name,location}]}` 列表形即废；定稿 = 周网格扁平形 + flags 位掩码 + 意图薄载荷，随 M3-K1 同 PR 落地，见 [CONTRACT-CHANGE-PACKET.md](../../delivery/taskpackages/260921-m3-k1-cloud-schedule-producer/CONTRACT-CHANGE-PACKET.md)。）
- （契约变更记录：2026-09-23 经契约门批准新增可选 `data.restore` 恢复性推送语义——additive 字段 + 既有板子行为条款 modifying；随 260923-m3-k7-schedule-grid-restore 同 PR 落地，见 [CONTRACT-CHANGE-PACKET.md](../../delivery/changes/arch/260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md)。）

#### ③ `story_list` —— 星星记录本列表
```json
{
  "view": "story_list",
  "data": {
    "total": 3,
    "items": [
      { "id": "2026-08-20-xiaotuzi", "title": "小兔子找朋友", "date": "08-20" },
      { "id": "2026-08-25-yonggan", "title": "勇敢的小明", "date": "08-25" }
    ]
  }
}
```
板子行为：本 view 是 **P4 故事模块共享数据帧**，同时服务封皮计数与故事列表，不再等同“切到故事列表”。`data.restore:true` 时只更新封皮/列表共用 RAM 缓存、不接管前台；封皮或列表在屏时各自原地重绘。不带 restore 的完整帧只用于 front 展开「打开故事」导航薄载荷，设备据此进入 **P4 故事封皮**，不得跳过封皮直进列表（手势族权威 = requirements §2.3 矩阵——契约不复制交互细节，只钉数据消费与降级：畸形/缺字段拒绝并友好降级、不盲渲染（V27））。

- **`total`**（可选，整数）：**现存篇数 = 星星计数**，由云端计算下发；P4 封皮和 P4 故事列表共用此值，禁止另造封皮计数源。缺省时板子保留向后兼容的 `items.length` 回退，front 机械推送恒带 total。
- **`items` = 最新 ≤16 条窗口**（日期倒序；2026-09-24 契约门 Q2 丙案口径不变）。若 `items` 分页/截断，不得以 `items.length` 顶替 `total` 作正式数据源。窗口外旧条目云端仍在（`total` 计入）；此 16 条窗口只属 story_list，不得复用为积分“完整账本”的边界。
- **`data.restore`**（可选布尔，additive——缺省/false 时既有消费不变）：`true` = 后台数据更新，只填缓存不抢前台；缺省/false = 显式打开故事模块，进入 P4 封皮。降级双面注记沿 §1.3②：restore 载荷**板端入板后**解析失败 = 板端静默降级；**front 校验面 V27** 在入板前独立生效——两层降级互不替代。
- **生产纪律（2026-11-04 本批改写，`261103-star-points-story-cover`）**：完整 story_list 只能由 front 产生。所有后台恢复/对账推送（含 WS 建连、记录语境建立、归档成功后、删除执行后）恒带 `restore:true`；只有 front 展开「打开故事」的 `{view:"story_list",data:{}}` 薄载荷时不带 restore。OpenClaw 仅可为该显式导航发送空 data 薄载荷，禁止生成 total/items/restore 或任何完整故事列表。归档后的盖章与返回列表由 story_text 和本地模块状态承接，不靠 story_list 抢前台。§1.5 的 relay 规则同步收窄：空 data story_list 由 front 截获展开，非空 story_list 与任意 story_text 的引擎来源仍拒绝。
- （契约变更记录：2026-08-29 经契约门批准新增 `total`，additive 可选字段，见 delivery/changes/arch/260829-arch-review-kidpal-spec-stories。）
- （契约变更记录：2026-09-24 经契约门批准——`total` 语义收窄 = 现存篇数（盖章 N 迁出至 §1.3④ `data.seq`）+ `items` 最新 ≤16 条窗口口径（Q2 丙案）+ 板子行为句按 v1.27 交互改写（旧「KEY 选择」句废，手势权威引 requirements §2.3）+ 节标题术语对账（故事列表→星星记录本列表，v1.26）；随 260924-m4-k1-story-cloud-link 同 PR 落地，见 [CONTRACT-CHANGE-PACKET.md](../../delivery/taskpackages/260924-m4-k1-story-cloud-link/CONTRACT-CHANGE-PACKET.md) §5。）
- （契约变更记录：2026-10-12 经契约门批准新增可选 `data.restore` 恢复性推送语义（additive——缺省/false 设备行为完全不变）+ 板子行为句随批 modifying——复刻 §1.3② data.restore / ADR-005 先例；requirements v1.63 S-F2.1 补充规则冷启动恢复赎回 260928-story-connect-push-defer 挂起的时点①重裁；随 261010-p3-storylist-cold-start-restore 同 PR 落地，见 CONTRACT-CHANGE-PACKET.md〔delivery/taskpackages/261010-p3-storylist-cold-start-restore/contract-gate/CONTRACT-CHANGE-PACKET.md〕。）

#### ④ `story_text` —— 故事正文（刚存好/阅读态）
```json
{
  "view": "story_text",
  "data": {
    "id": "2026-08-27-maoxian",
    "title": "我的大冒险",
    "text": "从前有一只小猫……（正文）",
    "seq": 6
  }
}
```
板子行为：在 P4 故事模块内进阅读态显示标题+正文（分屏翻页，手势权威 = requirements §2.3 矩阵——朗读 v1.52 已砍、无 TTS 朗读面）；`fresh_save` 场景（刚存好）触发盖章演出：文案「星星徽章·第 N 颗已入册！」、N = `data.seq`（seq 缺省时降级演出形态板端自定、常态不可达——2026-09-24 契约门 Q4）。

- **`seq`**（可选，整数，additive——缺省时设备行为不变）：**入册流水号，只增不减**（S-F2.4 AC2 v1.47——「第 N 颗已入册」是历史成就、不被删除改写）；producer = front（story.py 持久账本、删除不回退、重启存活）；板端盖章帧 N 的唯一权威源（板端易失计数退役）。
- **`points_award`**（可选，正整数，additive——缺省时设备行为完全不变；2026-12-13 新增，`261213-electronic-pet`）：本篇故事入册时系统实际写入积分本的加分数值（现行每篇 1 分）。producer = front，**只在这一次确有新增分录时携带**；板端消费 = `fresh_save` 盖章画面加显「积分 +N」。故事保存成功但加分没有写成时不带该键，设备不显示「积分 +N」——宁可少一句提示，不伪造一次没有发生的加分。加分由系统在归档成功时写入，模型不产该键，也不为讲故事发 `add_points`。
- **消费语义扩展（2026-10-17，`261016-p3-story-body-sd-cache`）**：本帧新增第二个消费触发——作为 `kidpal_story_fetch`（§四）的**应答帧**逐篇下发（设备主动索取、网关按 id 回）；**帧形状零改动**（仍 `view:"story_text"` + `data:{id,title,text,seq}`）。板端消费：fetch 应答帧入板后写 SD 本地副本（§6.2 只读镜像；**卡不在位 / 坏卡时不留存、当场显示**）+ 若当前正等待该篇则进阅读态；**盖章演出不随 fetch 应答触发**（盖章只随 `fresh_save` 归档路径触发）。这是本帧第一次被「设备主动要」触发——此前仅云端主动推送（归档成功后 / WS 建连恢复）。
- （契约变更记录：2026-09-24 经契约门批准新增可选 `data.seq` 承载入册流水号（additive，独立契约变更——spec 只钉 N 语义不钉载体）+ 朗读行为句清理（v1.52 砍朗读，旧「或仅靠 TTS 朗读」废）+ 节标题「回放」术语对账；随 260924-m4-k1-story-cloud-link 同 PR 落地，同上 CONTRACT-CHANGE-PACKET §5。）

#### ⑤ `text` —— 纯文本回答（无特殊视图）
```json
{
  "view": "text",
  "data": { "text": "现在是上午10点24分，今天天气不错。" }
}
```
板子行为：在当前页/首页临时显示这段文字（全文上屏滚动，见 spec S-F4.1），主要信息靠 TTS。

#### ⑥ `home` —— 回首页（无显示内容或结束）
```json
{ "view": "home" }
```
板子行为：回 P1 首页常显。

**可选 `data.upcoming` 承载「接下来」（2026-09-21 新增，additive——缺 `data` 时设备行为完全不变）**：
```json
{ "view": "home", "data": {
    "upcoming": {
      "day_key": "今天",
      "items": [ { "time": "14:00", "name": "钢琴课" } ],
      "preview": [ { "time": "08:00", "name": "上学" }, { "time": "19:00", "name": "编程" } ]
    }
  } }
```

- 形状与板端 `home_p1.h` 冻结注入 seam（`hp1_item_t {time,name}` / `kidpal_home_p1_schedule_inject(day_key, items, count, next_day_items, next_day_count)`）对齐——payload 即 seam 注入参数的 JSON 化。
- **`preview` 三态语义（2026-10-11 契约门改多项数组）**：明日「接下来」全量逐项 `{time,name}` 数组、按开始时间升序（requirements S-F1.1 AC2——明日日程全量进区：学校课合并「XX:XX 上学」与课外班、临时事件同列）。三态：**非空数组** = 明日项列表；**`[]`（空数组）= 云端确认明日无项**，板端据此显示「明天没有什么课喽」空态话术（AC6——上学日明天区必然非空，话术仅非上学日可达）；**`null` 或缺省 = 未推送/未提供**，板端显示数据未达提示、不显示无安排话术（AC7，与空态话术显式分叉）。`time` 钉 HH:MM 字面（K1 裁决：自然语言标签不入 wire，板端解析拒绝非 HH:MM 值）。
- 分组口径 = 决策 26「接下来」分组（学校课合并「上学」、培训班/一次性逐项、最近项最醒目、再下可带明日预告——`preview` 形状与明日分组口径见上条，2026-10-11 改多项全量）；**producer = front 机械计算**（schedule.py `group_upcoming` 单源），OpenClaw（LLM）专注话术、不产此载荷（2026-09-21 契约门裁定）。推送时机（WS 建连 / 每日零点 / 新建日程即时）属行为策略，权威承载 = arch §5.2 场景① + §10 决策 26，不进契约。

**可选 `data.pet` 承载首页小伴的宠物状态（2026-12-13 新增，additive——缺该键时设备行为完全不变；`261213-electronic-pet`）**：
示例载荷：`{"view":"home","data":{"upcoming":{…},"pet":{"face":"wilted","bubble":"我好饿呀，想吃小鱼干"}}}`

- **字段约束**：`face` 闭集 `happy`（开心的表情：三项都好、有点饿、有点无聊三种情形共用，靠气泡文字区分）/ `wilted`（蔫蔫：好饿或好无聊，靠气泡区分）/ `dirty`（脏兮兮）/ `sleeping`（冬眠）；各档的判定口径以需求的状态阶梯为准，设备只按云端给定的表情显示；`bubble` 为字符串，是头顶气泡的文案（三项都好时也有，如「我今天很开心！」）；`act` 可选，闭集 `eat` / `play` / `bath`，只在购买成交的那一帧出现。
- **板子行为**：两种帧都不抢前台，区别只在是否演出。不带 `act` 的帧是状态帧——只填 RAM 缓存，首页在屏时原地重绘小伴区，不在屏时等首页下次落屏再带出。带 `act` 的帧是成交演出帧——同样不抢前台，只更新首页小伴的缓存，首页在屏时随即演出该表情（吃、玩或洗澡）并显示气泡，演出结束后回到 `face` 对应的状态表情（演出时长属行为策略，由板端本地计时，不进契约）。
- **生产纪律**：`pet` 只能由 front 依据 points.py 当前状态产生——三项状态随时间的下降由云端按时间戳在读取时现算，设备不计算，模型不得生成 `pet` 的任何字段；引擎 display 流来源的带 `data.pet` 的 home 帧拒转（§1.5 第 3 条）。front 只在一帧不带数据的 `home` 帧（既有「回首页」语义）之后才发送成交演出帧，保证演出时首页已经在屏——孩子无论从哪一页发起购买，都先回到首页再看到小伴的反应。
- **兼容**：旧固件只消费 `data.upcoming`、忽略其余顶层键，带上 `pet` 的状态帧不影响既有日程注入，只是不显示宠物表情。

- （契约变更记录：2026-10-11 经契约门批准 `data.upcoming.preview` 由单 `{time,name}` 对象改多项数组 + 三态语义（非空数组 = 明日全量升序列表 / `[]` = 确认明日无项承载 AC6 空态话术 / `null`·缺省 = 未推送承载 AC7 未达态）——requirements v1.61 S-F1.1 AC2/AC6/AC7；示例值 `"time": "明早"` 旧漂移顺修，K1 裁决载荷钉 HH:MM、自然语言标签不入 wire；板端 seam 同形改（`home_p1.h`），板端对旧单对象形状保留一个过渡版的解析容忍（部署缓冲防御，不入契约形状定义）；随 261011-p1-home-v5-rework 同 PR 落地，见 [CONTRACT-CHANGE-PACKET.md](../../delivery/taskpackages/261011-p1-home-v5-rework/CONTRACT-CHANGE-PACKET.md)。）

#### ⑦ `points_home` —— P3 星星积分本主页（2026-11-04 新增，`261103-star-points-story-cover`）
```json
{
  "view": "points_home",
  "data": {
    "revision": 12,
    "balance": 23,
    "target": {
      "id": "preset-playground",
      "name": "游乐场",
      "points": 100,
      "asset": "sc-wheel"
    },
    "recent": [
      {
        "id": "pt_01J...",
        "delta": -100,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 123,
        "balance_after": 23
      }
    ],
    "restore": true
  }
}
```
字段约束：`revision` 为单调递增整数；`balance`、`balance_before`、`balance_after` 为可正可负整数；`delta` 正数表示加分、负数表示扣分（含孩子说的兑换名目——名目住 `reason` 位）；`target` 恒为当前唯一激活目标，`points` 为正整数且为该项**当前生效分值**（预置目标的分值可由家长通道配置，示例值不是固定出厂默认；消费方不得硬编任何目标分值——设备端进度线刻度一律按本字段伸缩（**该字段自 261128 起不再是任何写入门禁**，只作进度线分母与家长可配的储蓄目标），云端目标解析一律按 points.py 当前合并结果），`asset` 只能取 `sc-choco/sc-movie/sc-wheel/sc-gift/sc-flag`；`recent` 为时间倒序最多三条、复用统一分录形状，`occurred_at` 为带时区 ISO8601，设备按本地日期生成“今天/昨天/MM-DD”。

- **空账与未达**：已收到权威帧且 `balance=0,recent=[]` 是确认空账，设备显示 0 与空账话术并照常画目标；“数据未达”不是载荷枚举值，而是设备尚未收到任何权威 points_home 帧，此时不得显示余额数字或进度线。不得用 `balance:null` 或伪造 0 表示未达。
- **restore**：缺省/false = 主动展示 P3 积分主页；true = 只填 RAM 缓存不抢前台，P3 主页在屏时原地重绘。设备主动语音记账/兑换成功或短窗去重命中由 front 发不带 restore 的帧；WS 建连、QQ 写入、删除与目标切换均发 restore:true。
- **生产纪律**：完整载荷只能由 front 依据 points.py 当前状态产生。OpenClaw 只在「打开积分本」时发 `{"view":"points_home","data":{}}` 导航薄载荷，front 展开为完整帧且不带 restore；模型不得生成上述任何权威字段。负余额只能来自删除重算后的 points.py 状态，front 不另做钳位（扣分「单笔 ≤ 当前余额」护栏使扣分路径永不产生负余额，负余额仍只出现在删除重算路径）。§1.3⑨ `points_confirm` 的 `balance_after` 是 front 依 points.py 只读状态算出的**预览值、不落账**——只有设备确认回执到达、执行器真写入后，权威余额才由 `points_home` 帧承载。

#### ⑧ `points_ledger` —— P3 详细账本分页（2026-11-04 新增，`261103-star-points-story-cover`）
```json
{
  "view": "points_ledger",
  "data": {
    "revision": 12,
    "balance": 23,
    "items": [
      {
        "id": "pt_01J...",
        "delta": -100,
        "reason": "兑换游乐场",
        "occurred_at": "2026-11-03T20:00:00+08:00",
        "balance_before": 123,
        "balance_after": 23
      }
    ],
    "page": {
      "total": 25,
      "next_cursor": "opaque-cursor-or-null",
      "has_more": true,
      "reset": true
    },
    "restore": true
  }
}
```
`items` 使用与 points_home.recent 相同的分录形状、时间倒序；`page.total` 是当前全量分录数，不能用 items.length 代替。`next_cursor` 为 front 生成的不透明 keyset 游标，结束时空且 `has_more=false`；`reset=true` 表示设备先丢弃已缓存分页再装入本页，首页与版本重置响应均为 true，正常续页为 false。

- **空账与未达**：权威空账帧为 `items:[],page.total=0,balance=0`；数据未达仍是没有收到任何权威 points_ledger 帧，不发 `balance:null`。
- **restore**：首次显式打开详细账本的应答不带 restore，设备进入 P3 详细账本；续页、WS 建连恢复、删除后重推均带 restore:true，只更新缓存/当前账本页、不抢其他页面前台。设备主动语音「打开详细账本」由 OpenClaw 发 `{"view":"points_ledger","data":{}}`，front 以首页完整帧展开。
- **`delete_refused`**（可选，字符串，additive——缺省时设备行为完全不变；2026-12-14 新增，`261213-electronic-pet`）：值是被拒绝删除的分录 id，只在设备请求删除一条购买分录之后 front 重推对账的那一帧上出现。设备比对它与待删除的 id 相符时，退出删除确认、保留该分录、在积分页显示需求 S-F6.2 AC3 规定的固定提示（「买东西的记录不能删哦」），不重发、不本地假删。它只能由 front 产生，引擎来源携带即拒转（§1.5 第 3 条）；零新增 view、零新增上行消息。
- **生产纪律**：完整载荷只能由 front 产生，模型不得生成 items/balance/revision/page/restore。分页请求—应答、游标失效与版本重置的 wire 规则见 §四 `kidpal_points_page`；本 view 不继承 story_list 的 16 条窗口。

#### ⑨ `points_confirm` —— P3 扣分确认覆盖层（2026-11-28 新增，`261128-points-freeform-deduct`）

示例载荷（单行形态，与 §四 私有消息条、§1.4 动作行同型）：`{"view":"points_confirm","data":{"command_id":"ptc_01J...","points":5,"reason":"兑换铅笔","balance_after":65,"timeout_sec":10}}`

板子行为：整屏覆盖弹窗压在**孩子当前所在页**之上（不先跳页），显示扣几分、事由与扣后余额；KEY 短按 = 确认扣分（上行 §四 `kidpal_points_confirm`；落账后由 front 推 `points_home`，设备跳积分本页展示新余额）；BOOT 任一手势 = 取消回原页；`timeout_sec` 秒无操作 = 静默取消回原页；其余手势不响应。覆盖层内页点消失、BOOT 不翻页（与提醒弹窗、删除确认同族）。取消与超时都不落账、不跳页，并给一句轻回应。带 `item_name` 的帧是宠物购买确认，板子行为只在两处不同：确认窗显示「买给小伴？」、商品名、价格与买完剩余（键帽左「买下」右「算了」，屏上不提示倒计时），确认后不跳积分本页——成交后的落点由 front 推送的帧序定为首页（§1.3⑥ `data.pet`）；手势、静默取消、上行回执消息与扣分确认完全相同。旧固件不认识 `item_name`、按未知扩展键跳过，于是把宠物购买确认当普通扣分确认弹出，确认回执照常生效——账本与宠物状态都正确，成交后的落点同样是首页：确认后设备只关闭确认窗、回到原来所在的页，之后落在哪一页完全由 front 推送的帧序决定，而新 front 对新旧固件推的是同一串帧。旧固件上只是确认窗是扣分的样式、首页小伴仍是旧的静态图、没有成交演出。

- **字段约束**：`command_id` 为 front 建立的唯一键（字符串），设备**原样回传**、不解析不改造；`points` 为正整数 = 扣分绝对值（执行器写 `delta = -points`）；`reason` 为非空事由（孩子说的名目原文，简短不含分值）；`balance_after` 为整数预览值 = 当前余额 − `points`（护栏保证 ≥ 0，**不为负**）；`timeout_sec` 为正整数缺省示意——超时值属**行为策略**，权威承载 = arch §6.5 第 4 条，契约不钉数值（与 §1.3② `data.restore` 的「触发时机属行为策略」同型处理）。本 view 另有一个**可选键 `item_name`**（2026-12-13 新增，additive；`261213-electronic-pet`）：在场时本帧是**宠物购买确认帧**，`item_name` 为非空字符串，是商品的展示名（front 取自 points.py 商品目录）；此时 `points` 是该商品的固定价格、`reason` 是入账事由「给小伴买<商品名>」。设备不解析商品 id、不持有商品目录——它只需要知道这是一次购买以及商品叫什么。
- **生产纪律**：完整载荷**只能由 front 依据 points.py 只读状态计算产生，模型不得生成任何字段**（沿 §1.3⑦ 生产纪律）。`balance_after` 是 front 只读预览值、**不落账**；权威余额只在设备确认回执到达、执行器真写入后由 `points_home` 帧承载。
- **restore 不适用**：本 view 是**前台覆盖层演出帧**，不属恢复性数据更新——`data.restore` 键在本 view 无意义、不得出现（arch §5.1.1 MCP 工具面行同此口径）。
- **来源门禁**：完整 `points_confirm` 帧仅 front 自推（`self_push`）可下发；引擎 display 流来源一律拒转（§1.5 第 3 条）。它**不是 control 动作**（§1.4 表后段）。
- **省略整帧 = 无确认环，向后兼容**：旧固件收到它按 `view_router` UNKNOWN 拒绝（不渲染、不崩溃），front 侧 pending 超时丢弃、不落账（fail-safe，账本安全）；新固件配旧云端时该帧永不下发，积分页与进度线**零回归**（`points_home` 形状未变）。不带 `item_name` 的帧行为逐字不变；新固件配旧云端时购买确认永不出现，孩子说买宠物商品只得到普通答复。

（契约变更记录：2026-11-25 经 `/arch-change` 批准（`261125-arch-review-preset-points-config`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§1.3⑦⑧ 示例载荷与 §1.4 `redeem_points` 行示例随预置游乐场出厂分值 40→100 同批改值（`target.points` 40→100、示例兑换分录 `delta` −40→−100、`balance_before` 63→123；示例内部算术保持自洽 = 123 − 100 = 23 = `balance`），并在 §1.3⑦ 字段约束补「`points` 为当前生效分值、预置分值可由家长通道配置、消费方不得硬编目标分值」一句。**wire 形状零改动**：无新增字段 / view / 控制动作 / 私有消息，`target` 四键与分录六键形状、`asset` 闭集、restore 语义、keyset 分页规则全部不变；预置分值的「代码内出厂种子 + state 内覆盖」存储形态属 points.py 内部结构，按 §1.3⑦ 生产纪律与 arch §5.4 尾段不入契约；改预置分值的命令面是云端内部 CLI（QQ skill → points.py），与既有 `target-add` / `target-switch` / `target-delete` 同样不入 wire 契约。行为权威 = requirements v1.72 S-F6.5 AC1/AC5 + S-F6.4 AC6；架构同批 = arch §5.1.2 / §5.2 场景⑥E / §5.3.3 / §5.4；ADR-020 同批落；随 `261125-arch-review-preset-points-config` 同批原子落地，见 delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md。）

（契约变更记录：2026-11-28 经 `/arch-change` 批准（`261128-arch-review-points-freeform-deduct`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：**目标与兑换门禁解绑**——§1.3 新增 ⑨ `points_confirm` 扣分确认覆盖层帧（五键载荷、全部由 front 依 points.py 只读状态产生、模型不得生成任何字段、不属 restore、仅 front 自推可下发、省略整帧 = 无确认环向后兼容）+ §1.4 **删 `redeem_points` 行、新增 `deduct_points` 行**（金额任意名目任意；front 截获 → 建 command_id → 持 pending → 下发确认帧 → **收到设备回执后**才交 points.py 执行；缺事由 / 超当前余额 / 非正整数一律拒绝且不写账，**拒绝必须以语音可见**）+ §1.4 表后段截获执行类成员换代（**「四个网关决定类动作分两型」的计数与分类学不动**）并补「`points_confirm` 不是 control 动作」+ §1.5 第 3 条白名单 **9→10**（`points_confirm`；反转本节既有「白名单仍 9 个 view、零扩」句）+ 第 7 条动作枚举换代并补两句（**拒绝以结构化回执返回、由执行器单源产生、front 只装配话术不另算数值**；front 持 pending 扣分意图并 10 秒超时丢弃、**设备只回传 command_id 与决定、不回传数值**以防伪造）+ §1.6 view 枚举 10、完整扣分句只发 `control/deduct_points（points, reason）`、禁令句扩为「不得生成 `points_confirm` 任何字段」与「不得宣称已经记账 / 扣分 / 兑换成功，也不得代替设备宣布确认结果」+ §四 新增 `kidpal_points_confirm`（端→网关单向；command_id 只能取 front 下发过的值、设备不造 id；按本连接权威校验 pending；落账结果由既有 `points_home` 帧承载 = 隐式 ack 对账；省略整条 = 无确认、pending 超时丢弃、向后兼容）。**wire 变更性质 = 纯加法 + 一处云端动作退役，零 breaking 减法**：`points_home` / `points_ledger` 帧形状零改动（`target` 四键与分录六键、`asset` 闭集、restore 语义、keyset 分页规则全部不变），`points/state.json` 形状零变化（无新键、无退役键，历史兑换分录原样保留可读可渲染），故**不需要兼容窗口声明**、不需要过渡容忍代码、不需要 state 备份或迁移。`redeem_points` 退役对**固件零 breaking**——固件从不消费 points 类 control 帧（arch §5.1.2 display_schema 行「引擎来源的同名列举不进入设备控制路由」+ `view_router.c` 负锚「设备侧不可路由、不登记 `VRT_CTRL_*` 数值码」+ `display_schema.py` 双路径恒拒），对模型的 breaking 由 prompt 三面同批刷新 + front 保留一个版本显式拒绝承接。**冻结验收断言反转 2 条显式申报（非静默改判据）**：`server/acceptance/test_points_e2e_spike.acceptance.py:798` 的 `assertEqual(len(set(views)), 9)` 与 `server/tests/test_points_spike_units.py:526` 的 `assertEqual(len(ds.VALID_VIEWS), 9)` 均须由 9 改 10（白名单基数随本批 additive 扩容）；同处三条 additive 守卫（既有 7 view 逐个 `assertIn`、`{"points_home","points_ledger"} <= VALID_VIEWS` 子集断言、`assertNotIn("story_cover", VALID_VIEWS)` 负锚）**必须保持绿、不得动**；授权载体三处并存（本记录段答「为什么反转」+ workstream PROPOSAL §3.1 裁定表答「授权哪个包改」+ W1 `plan.md` 答「本包怎么改」），先例形态 = 261115 批本文件 §1.4 末记录段。**与宽读探测结论的差别（如实记账）**：起草前的宽读轮曾判本批含 breaking 减法与兼容窗口、并误称 §1.3⑦ 载荷含进度线几何字段；human 2026-11-27 以「为啥移走进度线…为什么要移走进度线」推翻宽读后，全部结论按窄读终态重出——实读核实 §1.3⑦ 现行字段清单为 `revision` / `balance` / `target` 四键 / `recent` 分录六键 / `restore`，**无任何进度线字段**（进度线几何是固件按帧内 `balance` 与 `target.points` 自行换算的派生量，从来不是 wire 字段）。行为权威 = requirements v1.73（S-F6.3 AC1/AC3/AC4/AC5、S-F6.4 AC1/AC4、§2.3 矩阵「P3 · 扣分确认子态」行、WF-F6-03、NFR-PERF-4、NFR-OFF-1、§8 规则级砍除行）；架构同批 = arch §2.4 原则 3 / §4 两条 NFR / §5.1.1 / §5.1.2 / §5.2 场景⑥ / §5.3.3 / §5.4 / §5.5.4 / §5.5.5 / §6.5 / §7 / §12；ADR-021 与 ADR-022 同批落、ADR-020 补 append-only amend 注记；随 `261128-arch-review-points-freeform-deduct` 同批原子落地，见 delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md。）

（契约变更记录：2026-12-13 经 `/arch-change` 批准（`261213-arch-review-electronic-pet`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：**电子宠物**——§1.3⑥ `home` 新增可选键 `data.pet`（首页小伴的宠物状态：表情与气泡由云端按时间戳现算、front 单源产生，成交演出帧带 `act`；旧固件忽略该键）+ §1.3⑨ `points_confirm` 新增可选键 `item_name`（在场即宠物购买确认帧；复用同一确认环与同一上行回执，旧固件按普通扣分确认弹出）+ §1.3④ `story_text` 新增可选键 `points_award`（这一次确有新增分录时才携带，驱动盖章画面的「积分 +N」）+ §1.4 新增 `buy_pet_item` 薄意图行（模型只说买哪一件、不产价格与事由；front 截获 → 判据 → 确认环 → 设备确认后交执行器，扣分与宠物状态同一临界区生效），表后段「四个网关决定类动作分两型」随成员增加改写为「五个」（截获执行类增 `buy_pet_item`）+ §1.5 第 3 条补来源门禁与基数说明、第 7 条补宠物面机械职责 + §1.6 新增宠物回合纪律 + §四 `kidpal_points_confirm` 条追加复用句 + §1.3⑧ `points_ledger` 新增可选键 `delete_refused`、§四 `kidpal_points_delete` 条追加「购买分录拒绝删除」（human 2026-12-14 裁定 oq-12：购买分录不允许删除；旧固件忽略该键、不假删）。**wire 变更性质 = 纯加法**：零新增 view、零新增上行消息，display 白名单基数维持 10（既有冻结断言反转 0 条）；既有帧形状零改动，`points/state.json` 只多一个可选键、旧文件缺键即可读，不需要兼容窗口声明、迁移或过渡容忍代码。宠物状态与购买均以旧固件已经认识的帧承载，新旧固件与新旧云端的四种搭配都不会错写账本（部署序见 arch §5.3.3）。行为权威 = requirements v1.78（F7 引言、S-F7.1–S-F7.4、S-F6.3 AC1 与补充规则、S-F6.4 补充规则、S-F2.4 AC1/AC2、NFR-OFF-1、NFR-PERF-4）；架构同批 = arch §2.4 原则 3 / §4 / §5.1.1 / §5.1.2 / §5.2 场景②、④与⑥F / §5.3.3 / §5.4 / §5.5.2 / §5.5.4 / §5.5.5 / §6.5 / §7 / §9；ADR-023 同批落、ADR-022 补 amend 注记；随 `261213-arch-review-electronic-pet` 同批原子落地，见 delivery/review/261213-arch-review-electronic-pet/PROPOSAL.md。）

### 1.4 控制类指令（OpenClaw 判意图或 front 检出后下发）

控制指令也走 display 块，`view: "control"`：
```json
{ "view": "control", "data": { "action": "end_session" } }
```
| action | 含义 | 板子行为 |
|---|---|---|
| `end_session` | 孩子说"拜拜/不用了/先到这儿"（模型产薄意图，front 截获后机械自推单源下发） | 结束本次语音会话：设备收口到统一会话结束处理器（上行 `listen stop` + 回 Idle + 前台按 arch OQ3=c 回答页驻留规则回落）；**WS 通道保持常驻**（ADR-019） |
| `stop_speaking` | 孩子说"别讲了"（云端确认） | （MVP 主要靠本地喊停，此为云端补充确认） |
| `start_recording` | 孩子说"我要讲故事"（云端判意图） | 网关切该会话为记录语境对话态（stt 只喂累积缓冲与回显、不逐句进对话；卡壳轻引导与收尾忠实整理机制权威 = arch §5.2 场景④）、设备切 REC 录音演出；误判回退路径见 spec S-F2.2（2026-09-03 新增，方向 B 故事录入流式；2026-10-19 措辞对账——「累积态 / manual 聆听模式」随 v1.65 对话式引导记录改写，`261019-p3-record-dialogue-guide`） |
| `start_organizing` | 记录会话收尾检出（语音收尾词 / 再按 KEY / 连续 2 轮引导无回应自动收尾——front 检出） | 设备离开录音聆听演出、切整理过渡演出（v7 `state-organizing` 帧、思考态复用）；整理中 KEY/BOOT 均不响应（非交互过渡态，requirements v1.65 §2.3 录音态子态按键口径）；收到 `story_text`（正常）或降级安抚帧（失败）即离态；三式收尾 front 统一下发、重复幂等。**网关决定类动作**（与 `end_session` 同型）：front 机械下发、不经引擎 display 流，引擎侧同名 action 拒转（2026-10-19 新增，`261019-p3-record-dialogue-guide`） |
| `add_points` | 完整加分句的薄意图：`data={"action":"add_points","points":5,"reason":"今天扫地"}`；points 为正整数，reason 为非空事由 | **不直接下发设备**。front 截获、建立 command_id 并交 points.py 执行；按真实结果播报并推送 points_home。缺事由/分值、points 非正整数或句式不完整时拒绝执行，引擎 display 流中的完整 points_home 不得替代此执行链。 |
| `deduct_points` | 完整扣分句的薄意图：`data={"action":"deduct_points","points":5,"reason":"兑换铅笔"}`；points 为正整数 = 扣分绝对值（执行器写 `delta = -points`），reason 为非空事由（孩子说的名目原文，简短不含分值）；**金额任意、名目任意**——不存在「必须等于激活目标分值」这条判据（261128 起 `redeem_points` 退役，ADR-021） | **不直接下发设备**。front 截获、建立 command_id、按本连接持有 pending 意图并下发 §1.3⑨ `points_confirm` 确认帧，**收到设备 §四 `kidpal_points_confirm` 确认回执后**才交 points.py 执行，再按真实结果播报并推送 points_home。缺事由、超当前余额、points 非正整数或句式不完整时一律拒绝且不写账，**拒绝必须以语音可见**（front 依执行器结构化回执注入一句如实说明，不静默、不推 points_home 伪造成功回执）。模型不提供 target id，不直接提供负 delta，不生成 `points_confirm` 任何字段，不宣称已扣分，不代替设备宣布确认结果。 |
| `buy_pet_item` | 给小伴买宠物商品的薄意图：`data={"action":"buy_pet_item","item":"fish"}`；`item` 取商品闭集 `fish` / `milk` / `yarn` / `can` / `bath` 之一（小鱼干 / 牛奶 / 毛线球 / 罐头 / 洗澡）；模型只说买哪一件，**不产价格、不产事由**——价格取自 points.py 商品目录的固定值，事由由 front 按「给小伴买<商品名>」生成 | **不直接下发设备**。front 截获后从商品目录取价，交 points.py 只读预览依序判三道（商品能改善的状态已全满 / 冬眠中买玩具或洗澡 / 积分不够），通过后沿用扣分确认环：建立 command_id、按本连接持有 pending 意图、下发带 `item_name` 的 §1.3⑨ `points_confirm`，**收到设备 §四 `kidpal_points_confirm` 确认回执后**才交 points.py 购买入口——扣分分录与宠物状态在同一临界区、同一次原子写内生效。任一判据不通过时拒绝且不写账、不改变宠物状态，**拒绝必须以语音可见**。商品不在闭集内或句式不完整时不产生购买动作。模型不把购买写成 `deduct_points`，不宣称已买到或已喂饱，不代替设备宣布确认结果。 |

五个网关决定类动作分两型，relay 直转对五者恒拒（防伪造/注入）：**截获执行类**（`add_points` / `deduct_points` / `buy_pet_item`）——引擎 display 流可携带其薄意图供 front 截获执行，控制帧不下发任何一端，设备只消费执行后的权威积分视图；**截获转发类**（`end_session` / `start_organizing`）——`end_session` 由 front 从引擎 display 流截获模型薄意图、`start_organizing` 由 front 自行检出收尾，二者均以 front 机械自推单源恰一帧下发设备（`self_push=True` 豁免口），引擎侧同名 action 拒转。**`points_confirm` 不是 control 动作**，它是 front 自推的覆盖层演出帧（§1.3⑨）：self_push 路径放行、relay 路径恒拒；它不参与本节「五个网关决定类动作分两型」的计数与分类学。`redeem_points` 已于 2026-11-28 退役（`261128-points-freeform-deduct`）：契约表行删除，front 保留**一个版本**的显式拒绝 + 语音说明（不静默、不当 `deduct_points` 执行），一个版本后移除。

（契约变更记录：2026-10-19 经 `/arch-change` 批准新增 `start_organizing` 控制动作（记录会话收尾 → 整理过渡态；网关决定类、引擎 display 流拒转）+ §1.4 节标题括注对账（「OpenClaw 判意图后下发」→「OpenClaw 判意图或 front 检出后下发」）+ `start_recording` 行措辞对账（「累积态 / manual 聆听模式」→ 记录语境对话态）+ §四 `kidpal_session_ctx` 条措辞对账（「切累积态 / manual 聆听 / 引擎不感知本信号」→ 记录语境对话态 + 引擎侧抑制由 front 内部注入等价信号承载）——requirements v1.65 S-F2.2 对话式引导记录 + ADR-013；随 `261019-p3-record-dialogue-guide` 同批原子落地，见 delivery/review/261019-arch-review-p3-record-dialogue-guide/PROPOSAL.md。）

（契约变更记录：2026-11-16 经 `/arch-change` 批准（`261115-arch-review-session-channel-resident`；四分类 = 主 `ACCOMPANIES_SPEC_CHANGE` + 次 `SPEC_CONTRACT_DRIFT`）：§1.4 `end_session` 行改写（截获转发类、front 截获后机械自推单源下发；页面落点按 arch OQ3=c 回答页驻留规则回落、WS 通道保持常驻）+ 表后网关决定类段落拆为「截获执行类 / 截获转发类」两型（消解原「两类动作一律不下发设备」表述与表行自相矛盾）+ §1.5 第 3 条补控制类分流规则 + §1.6 新增告别回合 prompt 纪律；requirements 语义零改动（§2.1 结束三通道与 60 秒阈值照现行文本实现）；冻结验收齿反转 1 条显式申报（`test_record_dialogue_guide.acceptance.py` 的 `self_push=True` + `end_session` 由 `assertFalse` 改 `assertTrue`，非静默改齿）。随 `261115-arch-review-session-channel-resident` 同批原子落地，见 delivery/review/261115-arch-review-session-channel-resident/PROPOSAL.md。）

### 1.5 网关的职责（薄，零自研业务逻辑红线不变）

1. 承接设备会话：wss 常驻连接，握手 `Authorization: Bearer <device-token>` 强制鉴权（**token 未设 = 拒绝服务**，不留 validation-mode 后门）。
2. 上行：Opus 帧 → 服务端 VAD 切句 → 云 ASR → 文字 → 转发 OpenClaw（OpenAI 兼容端点，流式）。
3. 切分与校验：回复文本流里 ` ```display ` 块的**物理剥离**由引擎部署副本的流式状态机完成（经批准的部署形态，arch §2.3 与 §5.1.2；剥离出的块经引擎内部旁路消息送到网关，该消息属引擎内部传输、形状不入契约）；**机械校验与下发的唯一权威在网关**，网关在文本流路径上另保留一层正则剥离作纵深防御，对送到的每个块做**机械 schema 校验**（view ∈ 白名单 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger/points_confirm、data shape/大小上限（白名单 7→9，2026-11-04 `261103-star-points-story-cover`；9→10，2026-11-28 `261128-points-freeform-deduct`；基数维持 10，2026-12-13 `261213-electronic-pet` 不扩白名单）、脏 JSON 拒绝并降级友好提示）；schedule 薄载荷（`data:{}`）由 front 截获展开成完整周网格再下发（§1.3②），旧列表形状 schedule data 拒绝并降级提示；story_list/story_text 轻量形状 floor（total 整数 ≥0 / items 三键 {id,title,date} / seq 可选整数 / story_list 另认 data.restore 可选布尔——2026-09-24 契约门 Q8 + 2026-10-12 契约门 restore additive；2026-11-04 增认 `data:{}` 导航薄载荷）+ relay 拒绝引擎侧来源的 story_list/story_text display 块（story 数据只走 front 机械推送单源，Q7——front 自推不经 relay、天然豁免；2026-11-04 收窄：空 data story_list 可由 front 截获展开，非空 story_list 与任意 story_text 的引擎来源仍拒转）。积分来源门禁（2026-11-04）：points_home/points_ledger 完整形状 floor（整数余额与变动前后余额、target 四键、分录六键、page 四键、restore 可选布尔）——完整 points 帧仅 front 自推可下发，引擎侧完整 points 帧拒转，`{"view":"points_home","data":{}}` / `{"view":"points_ledger","data":{}}` 空 data 导航薄载荷由 front 展开为完整帧；`add_points`/`deduct_points`/`buy_pet_item` 由 front 截获执行、不走板端 relay；`points_confirm` 完整帧**仅 front 自推可下发、引擎侧来源恒拒转**（模型不得生成其任何字段，§1.3⑨ 生产纪律）；`home` 帧的 `data.pet`、`story_text` 的 `points_award` 与 `points_ledger` 的 `delete_refused` 同为 front 专属键，引擎来源携带即拒转；`redeem_points` 已退役、不再是网关决定类成员，引擎来源同名 action 恒拒。课表解析/网格计算仍由 schedule.py 唯一解析器单源承载（arch §5.1.2 明列课表解析组件归 front）——此为机械计算与校验，非自研业务逻辑，**零自研业务逻辑红线不变**。display 门禁的控制类分流按 §1.4 的两型执行：relay 路径对全部五个网关决定类恒拒；self_push 路径对 `start_organizing` 与 `end_session` 放行、对 `add_points`/`deduct_points`/`buy_pet_item` 恒拒、**对 `points_confirm` 放行**（它是 front 自推的覆盖层演出帧，不是 control 动作）。白名单 **9→10**（2026-11-28 `261128-points-freeform-deduct` + `points_confirm`；既有 9 个 view 零偏移、零退役）。
4. 正文送 TTS（edge-tts）→ 句级流水线 → 下行 Opus 帧；display JSON 经 `mcp` kidpal/display 工具调用下发（小智原生 alert/custom 通道弃用）。
5. 提醒定时推送：`mcp` kidpal/alert，送达/出队语义见 §三。
6. 故事面机械职责（2026-09-24 契约门新增）：`story_list` 三时点推送 producer（WS 建连 / 归档成功后 / 删除执行后——触发时机属行为策略，权威承载 = arch §5.2 场景④，不进契约）+ `kidpal_story_delete` 机械执行（哨兵头校验 + MD 硬删 + 审计日志 + story_list 重推对账，§四）+ 入册流水号账本（story.py 单源，只增不减）——此为机械计算与校验，非自研业务逻辑，**零自研业务逻辑红线不变**。
7. 积分面机械职责（2026-11-04 新增，`261103-star-points-story-cover`；2026-11-28 动作换代，`261128-points-freeform-deduct`）：front 把 add_points / deduct_points / buy_pet_item 薄意图交给 points.py 同一确定性执行器；QQ skill 也仅调该执行器 CLI。front 不直接编辑状态文件、不另算余额，负责 command_id 接线、结果答复、权威 points_home/points_ledger 推送、删除重算后的重推对账，以及 WS 建连恢复。命令校验、余额重算、目标配置不变量和原子写是机械执行，不是 LLM 业务生成，零自研第二套业务逻辑红线不变。**拒绝同样是执行器单源产出**：护栏命中（缺事由 / 超当前余额 / 分值非正整数）以**结构化回执**返回（reason code + 可播报数值：当前余额 / 还差多少），由执行器单源产生，front 只做话术装配、不另算数值，**不返回裸异常字符串**——拒绝必须对孩子可见，静默拒绝即违约。**扣分确认环的 pending 意图由 front 按连接持有**（command_id → {points, reason}，超时 10 秒丢弃；超时值属行为策略、权威承载 = arch §6.5 第 4 条），**设备只回传 command_id 与决定、不回传数值**（防伪造：金额与事由一律以 front 持有的 pending 为准，不在 pending 集合内 / 跨连接 / 超时后迟到的回执一律拒绝且不落账）。
**宠物面的机械职责（2026-12-13 新增，`261213-electronic-pet`）**：商品目录（五件的 id、展示名与固定价格）与宠物状态（上次喂食、玩、洗澡三个时间戳与自上次洗澡以来的玩耍次数）由 points.py 单源拥有，同住积分状态文件；三项状态的高低在读取时按时间戳现算，不落盘派生值、不设后台任务推进下降。购买入口在同一临界区内复核判据、追加负向分录、更新宠物状态并保存命令回执，一次原子替换——不存在「扣了分、小伴没吃到」的中间态；它在传输幂等检查之后跳过短窗语义去重，同一 command_id 重放返回首次结果、不重复生效。每件商品对状态字段的改写、冬眠期间开心与干净的冻结换算、唤醒时把这两项的时间基准前移，都由同一执行器的购买入口按架构文档 §5.4 的写入约定完成。讲故事的加 1 分走同一执行器的专用入口，以故事 id 加前缀作 command_id，同样在传输幂等之后跳过短窗去重；这两个豁免面只开给购买与故事加分两个入口，语音记账不得使用。front 另承担三件机械职责：设备发起语音会话时与每次成交后把现算的有界宠物摘要注入引擎（只含状态、不含价格）；成交后推送落点为首页的帧序列；在既有每分钟巡检里发现首页表情或气泡变化时重推 `home` 状态帧。**购买分录不允许删除（2026-12-14 新增，`261213-electronic-pet`；human 对变更记录 oq-12 裁定「购买分录不允许删除」）**：执行器在宠物状态里登记每一笔购买产生的分录 id，删除入口据此拒绝——账本、余额与宠物状态都不变；没有登记的分录（本批之前的旧分录、语音与 QQ 的普通加减分、讲故事的加 1 分）照常可以删除。QQ skill 不为宠物商品做任何专门处理：家长提到宠物商品时按普通扣分落账，宠物状态不变；唯一有关的动作是删除——家长要求删除购买分录时被拒，用普通文字说明「买东西的记录不能删哦」（固定文案，权威 = 需求 S-F6.4 AC3）。

（契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `SPEC_CONTRACT_DRIFT`）：§1.5 第 3 条开头的切分职责表述校准为实况——display 块的物理剥离由引擎部署副本的流式状态机完成（经批准的部署形态；剥离出的块经引擎内部旁路消息送到网关），**机械校验与下发的唯一权威在网关**，网关在文本流路径上另保留一层正则剥离作纵深防御。第 3 条其余内容逐字不动；职责语义与 wire 形状零改动（引擎旁路消息属引擎内部传输、不入契约）。依据 = arch §2.3「引擎为主剥离、front 为校验/relay 权威」分工行与 debt `ARQ-260907-contract-1-5-strip-wording` 写明的校准口径。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）

### 1.6 对 OpenClaw 的要求（system prompt 约束）

在调 `/v1/chat/completions` 时，通过 system prompt 让 DeepSeek **始终**按此格式回复：
> "你是儿童学习伙伴。每次回复先用口语化、适合 8–12 岁孩子的话回答，再在末尾附一个 ` ```display ` 代码块。view 取 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger/points_confirm 之一。涉及课表时只发 schedule 空 data 导航薄载荷，完整网格由网关展开。涉及星星记录本时不得生成完整 story_list/story_text；只有孩子明确说「打开故事」时才可发 story_list 空 data 薄载荷，由网关展开并进入 P4 封皮。涉及积分时，「打开积分本/打开详细账本」只发 points_home/points_ledger 空 data 薄载荷；完整加分句只发 control/add_points {points,reason}，**完整扣分句（含任意兑换名目）只发 control/deduct_points {points,reason}**——reason 取孩子说的名目原文、简短不含分值；「兑换 X 扣 N 分」一律映射为扣分（points=N、reason=名目），**不存在「金额必须等于目标分值」这条判据**，`redeem_points` 已退役、不得再发。缺少事由、动作词或分值时不产记账动作，只说普通答复。不得生成余额、激活目标、最近记录、分录 id、前后余额、revision、游标、资产或 restore，**不得生成 `points_confirm` 的任何字段**，不得宣称已经记账 / 扣分 / 兑换成功，**也不得代替设备宣布确认结果**（确认 / 取消 / 超时一律由设备的处置决定，结果由 front 依 points.py 真实回执播报）；这些权威数据与执行结果只由 front 依据 points.py 推送和播报。"

> 宠物回合纪律（`261213-arch-review-electronic-pet`，2026-12-13 新增）：孩子说「给小伴买小鱼干、牛奶、毛线球、罐头或洗澡」这类买宠物商品的话时，只发薄意图 `{"view":"control","data":{"action":"buy_pet_item","item":"<商品 id>"}}`，`item` 取 `fish` / `milk` / `yarn` / `can` / `bath` 之一；**不产价格、不产事由，不把购买写成 `deduct_points`**；商品不在五件之内或听不清时不产生购买动作，只说一句普通答复。孩子要求删掉某条积分记录时，**不得宣称已删除**——模型没有删除积分记录的动作，删除只在详细账本里由按键完成；其中给小伴买东西的记录不能删除，被问到时用一句话说明「买东西的记录不能删哦」（固定文案，权威 = 需求 S-F6.3 补充规则）。孩子问「小伴你饿不饿、开心吗、该洗澡了吗」时，按动态 context 的「宠物摘要」行如实回答，与首页上的表情和气泡一致——不夸大、不编造状态，摘要缺席时如实说现在不知道；不主动提醒或催孩子照顾小伴；商品价格不主动报。讲故事的 1 分由系统在归档成功时写入，**不为讲故事发 `add_points`**。不宣称已经买到或已经喂饱，成交结果以确认窗和设备播报为准。物理承载同上 = workspace `AGENTS.md`。

> 告别回合纪律（`261115-arch-review-session-channel-resident`，2026-11-16 新增）：孩子明确告别（「拜拜 / 不用了 / 先到这儿 / 我不聊了」同族）时，回复 = 口语告别一句 + `{"view":"control","data":{"action":"end_session"}}`；**不得**用 `home` view 承载告别（`home` 收窄为「无需显示内容的普通答复」）。模型不宣称已关闭会话、不生成任何会话状态字段。物理承载仍是 workspace `AGENTS.md`（§5.5.5 静态单源不变，本条只把纪律内容写进契约的约束段）。

> 承载对账（2026-10-22）：本行格式约束语义的物理承载 = workspace `AGENTS.md`（OpenClaw 组装时并入 system prompt，arch §5.5.5）；「通过 system prompt 约束」语义不变——本节未钉承载归属，display 线格式零改动。

---

## 二、B1 课表 MD 结构

### 2.1 设计原则
- 人和 AI 都好读好写（家长可能直接改，DeepSeek 要解析查询）
- 用 Markdown 表格承载结构化数据，YAML frontmatter 存元信息
- 支持"每周固定课表"和"一次性培训班/活动"两类

### 2.2 `schedule.md` 结构定稿

````markdown
---
child: 小明
timezone: Asia/Shanghai
remind_before_min: 15        # ⚠️ 已废止（legacy，不再消费）——提前量提醒被三档阶梯取代（2026-09-03 契约门裁定标废止，见 §三）
---

# 小明的课表

## 每周固定课表
| 星期 | 时间 | 课程 | 地点 | 备注 |
|------|------|------|------|------|
| 周一 | 16:30-17:30 | 钢琴课 | 琴行 | 带琴谱 |
| 周三 | 19:00-20:00 | 英语培训 | 新东方 | |
| 周六 | 10:00-11:30 | 美术班 | 少年宫 | 带画笔 |

## 一次性安排
| 日期 | 时间 | 事项 | 地点 | 备注 |
|------|------|------|------|------|
| 2026-08-30 | 14:00-15:00 | 牙医复诊 | 口腔医院 | |
| 2026-09-05 | 09:00 | 开学报到 | 学校 | 带暑假作业 |

## 学校课程表（可选，平时在校）
| 星期 | 第1节 | 第2节 | 第3节 | 第4节 | 第5节 | 第6节 | 第7节 |
|------|-------|-------|-------|-------|-------|-------|-------|
| 周一 | 语文 | 数学 | 英语 | 体育 | 美术 | 自习 | 兴趣课 |
````

### 2.3 字段说明与解析规则
- **frontmatter**：`child/timezone` 元信息；`remind_before_min` **已废止、不再消费**（2026-09-03 契约门裁定，保留字段为历史可读）。
- **每周固定课表**：`星期` 取 周一~周日；`时间` 用 `HH:MM-HH:MM` 或 `HH:MM`。查询"今天/明天有什么课"时按星期匹配。
- **一次性安排**：`日期` 用 `YYYY-MM-DD`，过期自动忽略（查询按当前时间过滤；MVP 不归档，增长治理留后续）。
- **学校课程表**：可选区块，孩子问"今天第几节什么课"时用。列为「星期 + 第 1 节起逐节」，**节数不固定**——解析按表头实际列数逐格取值、对列数不敏感；现行课表为 7 节（第 7 节 = 下午第三节课 = 兴趣课）。
- **DeepSeek/OpenClaw 课表职责（2026-09-21 契约门改写）**：读 MD 生成自然语言答复（查询按"今天星期几/当前时间"筛选；备注在话术里读回）；**不再产 `schedule` 显示指令 JSON**——需要切课表页时只发意图薄载荷 `{"view":"schedule","data":{}}`（§1.3②），完整周网格与首页「接下来」载荷均由 front 机械计算（schedule.py 单源，§1.3②/§1.3⑥）。
- **提醒（2026-09-03 更新）**：见 §三——OpenClaw cron 算三档时刻写 `alerts/pending.json`，网关到点经 `mcp` kidpal/alert 推送、渲染回执出队；提前量模型（`remind_before_min`）废止。
- **备注列**：携带内容（如"带画具"）复用备注列承载，"备注里哪部分算要带的"由 OpenClaw system prompt 约定（2026-09-02 定，表格主体零变更）。
- （契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `CONTRACT_CHANGE_REQUIRED`）：§2.2 学校课程表示例由 6 节补到 7 节（表头、分隔行与示例行同步），§2.3「学校课程表」条补一句节数说明（节数不固定、按表头实际列数逐格取值；现行课表为 7 节，第 7 节 = 下午第三节课 = 兴趣课）。B1 表体结构与解析规则零改动（解析器对列数不敏感，6 节与 7 节课表同为合法输入）。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）

### 2.4 录入方式
- 家长通过 QQ 对 OpenClaw 说"每周六上午10点加一节美术班"→ OpenClaw 解析并改写此 MD（主通道，自知改写、即时触发三档重算与推送）。
- 或家长直接编辑此文件（副通道，无即时推，靠下次连接/每日跨天兜底刷新）。

---

## 三、提醒推送与出队语义（配套 B3，2026-09-03 方向 B 重写，取代原「提醒文件 + 轮询读到即清」）

OpenClaw cron 按课表算三档时刻并写 `alerts/pending.json`（同机共享文件，交网关）；网关 push helper 轮询到点、经 **mcp 工具调用 `kidpal/alert`**（JSON-RPC tools/call）推送，载荷形状：

```json
{ "id": "<reminder-instance-id>", "fire_at": "ISO8601+08:00",
  "title": "明日美术课", "speech": "明天美术课，别忘了带画具！",
  "view": { "view": "text", "data": { "text": "…" } } }
```

- **`id`** = 确定性散列（schedule 条目 + 档位 + 事件日期），OpenClaw cron 首次生成、**跨重推/重算不变**（重算复用、不重生成）。
- **`speech`** = 排程时预合成的 TTS 文案，音频随推送下发（走下行 Opus/tts 通道）；合成失败/超时 → 降级「仅弹窗+提示音」、不阻塞投递。
- 设备收到 → id 记入易失 known-id 集（幂等去重、屏蔽重复入队）→ 排队 → 渲染 `state-reminder` 富弹窗（**新固件面**，小智原生 alert 处理器不适用、通道弃用）→ **渲染完成回 JSON-RPC 回执**（渲染即确认、即出队）。
- **重试到确认**：网关 60 秒超时未收回执即重推，单档上限 3 次，不做重连即重推；过期仍未送达 = 静默作废不补发（儿童产品不追催）。
- 原「设备轮询 `/v1/alerts` → shim 读到并清除已下发项」形态**废止**（HTTP 轮询端点随 Pod S 台阶退役，见 spec §3.0.0「迁移与既有资产」）。

---

## 四、端云协议剖面（小智协议消息子集，2026-09-03 新增，方向 B）

> 传输层：wss 常驻连接（自签证书 ≥10 年有效期，见 spec 决策 22）；设备鉴权强制（握手 `Authorization: Bearer <device-token>`，token 未设 = 拒绝服务）。本节为格式事实源，spec §6.1 是通道概览。

- **hello 握手**：设备自报 `{format:"opus", sample_rate:16000, channels:1, frame_duration:60}`；服务端回 `session_id` + `audio_params`（下行采样率/帧长，默认 24000/60，设备按需重采样）。
- **Opus 二进制帧**：上行 16kHz/60ms 单声道；下行 24kHz 协商。帧格式与协议版本号（hello 的 `version` 字段与 `Protocol-Version` 请求头所载的值）的对应关系：**现行协议版本为 1**，该版本下上行与下行都是**不带二进制头的裸 Opus 帧**；BinaryProtocol v2 / v3 的二进制头分别对应协议版本 2 / 3，现行固件不使用。
- **`stt`/`tts` 状态消息**（云→端）：`stt` 识别文字上屏；`tts` start/sentence_start（带同步文字）/stop 播报状态机。
- **`abort` 消息**（端→云）：喊停/打断 → 云端取消生成（本地 AEC+VAD 即时停播仍是主地位）。
- **`listen` 状态消息**（端→云，小智原生控制帧；2026-11-16 补入契约）：`{"session_id":"<sid>","type":"listen","state":"start","mode":"realtime|auto|manual"}` / `{"session_id":"<sid>","type":"listen","state":"stop"}` / `{"session_id":"<sid>","type":"listen","state":"detect","text":"<唤醒词>"}`。`state` 闭集 `start` / `stop` / `detect`；`detect` 由设备在 AFE / 自定义唤醒词启用时经 `Protocol::SendWakeWordDetected`（`firmware/main/protocols/protocol.cc:68-72`；调用点 `application.cc:1217` 与 `:1500`）确发，**不参与会话边界语义**（引擎侧 detect 分支走唤醒词识别并开始对话，与 start/stop 的采音起止是两件事）。**会话边界语义（2026-11-16 新钉）**：`listen start` = 一次语音会话的采音开始；`listen stop` = 该语音会话的结束信号，与触发源无关（KEY 手动关闭 / 覆盖层关层 / 云端 `end_session` / 60 秒无语音超时 / 记录会话收尾一律同帧）；**通道不因它关闭**——WS 通道生命周期与语音会话生命周期解耦，独立承载 = ADR-019。两层含义的分辨权在网关：记录语境下 `listen stop` 仍触发归档（S-F2.2 AC4 三式收尾之一），判据 = 网关侧该连接的累积器路由态（`accumulate` 才归档），问答会话恒不命中。**顺序约束（承重）**：`kidpal_story_discard` 必须先于同一会话的 `listen stop` 发出（同一 TCP 有序，网关泵先消费 discard 再消费 stop；次序颠倒 = 已丢弃素材被归档，不可逆）。
- **`kidpal_keepalive` 消息**（云→端，KidPal 私有扩展消息；2026-11-16 新增）：`{"type":"kidpal_keepalive"}`——单键、无载荷、无 `session_id`（连接级而非会话级信号）。发送方 = front，周期 30 秒（间隔属行为策略，权威承载 = arch §6.4，不进契约，与 §1.5 第 6 条推送触发时机同型处理）；设备侧 = 显式 no-op 消费（只作保活活性刷新，不渲染、不进状态机、不回执、不下透引擎）。省略该消息 = 设备侧「120 秒无下行判据」按既有逻辑把通道判死并自愈重连，**向后兼容**；旧固件收到它会落一条 `Unknown message type` 警告，功能不受损——该降级形态支撑「front 先部署、固件后烧板」的部署序。
- **`kidpal_session_ctx` 消息**（端→网关，KidPal 私有扩展消息）：设备在每次发起会话时、首帧音频前发送 `{"type":"kidpal_session_ctx","source_page":"home"}`；wss 常驻连接复用时同样发送，重复发送安全。`source_page` 闭集扩为 `home / schedule / points_home / points_ledger / story_cover / story`。P4 故事列表产生 `story` 并切记录语境；P4 封皮产生 `story_cover`，P3 积分主页/详细账本分别产生 `points_home/points_ledger`，三者均为普通问答语境，不得误切记录语境。详细账本可附加 `"selected_id":"<points-entry-id>"`，其值只能来自最近收到的 points_ledger items，供 front 注入被问分录摘要；它不是删除或写入指令。无论取值，整条消息一律由 front 消费并拦截、不下透引擎。`story` 的记录语境抑制沿 ADR-013 既有内部注入；points 两值由 front 从 points.py 取余额、激活目标、最近记录及可选 selected_id 分录，经既有内部通道注入有界摘要，模型不直接读状态文件。story_cover/home/schedule 保持普通会话。省略整条消息 = 普通会话，向后兼容；未知值拒绝并记日志，不得回退成 story。本行在常驻连接下同时是**每次语音会话的开始信号**（原文「wss 常驻连接复用时同样发送，重复发送安全」自 2026-11-16 起由兼容性说明升格为会话开始边界承载，ADR-019）；网关按 `source_page` 边沿完整化处置：进入 `story` = 入记录语境，离开 `story` 且记录语境仍活 = 释放（覆盖 `listen stop` 丢失的兜底）。
- **`kidpal_story_delete` 消息**（端→网关，KidPal 私有扩展消息；2026-09-24 新增）：设备在删除确认子态 KEY 确认（S-F2.1 AC4）后发送 `{"type":"kidpal_story_delete","id":"<story-id>"}`——`id` 取值 = story_list items 下发过的 id（闭集来源，设备不造 id）。**网关消费并拦截、不下透引擎**：front 机械执行（哨兵头校验 + `<stories_dir>/<id>.md` 硬删 + 审计日志；边界 = 仅 story MD，不触 OpenClaw 侧对话记忆/日志——家长知情权兜底面保留；家长侧删除通道本期不建、挂账登记，2026-09-24 契约门 Q6）→ 删除后重推 `story_list` 对账（`total` −1 可见；流水号账本不回退）。**单向通知、无应答消息**——可靠性 = 隐式 ack：设备发出 delete 后未收到「不含该 id 的 story_list 重推」即超时重发，front 幂等承接（不存在 id = 幂等 no-op、仍重推列表；不新增请求-应答消息对，ADR-005 边界保持，Q5）。非法 id（路径穿越/无哨兵头）拒绝 + 审计留痕。省略整条消息 = 无删除，向后兼容。
- **`kidpal_story_fetch` 消息**（端→网关，KidPal 私有扩展消息；2026-10-17 新增，`261016-p3-story-body-sd-cache`）：设备请求取回 story 正文时发送 `{"session_id":"...","type":"kidpal_story_fetch","ids":["<story-id>", ...]}`——`ids` = story_list items 下发过的 id 数组（闭集来源，设备不造 id）；触发 = 进 P4 故事列表 / 翻屏时的当屏批量预取 + 双击兜底插队单篇（human 2026-10-16 裁载荷 = ids 批量，触发场景天然「当前屏这一批」，一帧一往返优于逐篇发帧）。**网关消费并拦截、不下透引擎**：front 机械执行（逐 id 校验存在于 story 账本〔哨兵头 + `<stories_dir>/<id>.md` 存在〕→ 读 MD → 以既有 **`story_text` 帧（§1.3④）逐篇应答**，每篇一次）；非法 / 不存在 id 拒绝 + 审计留痕、不回帧；空 ids 数组 = no-op。**这是契约面首个「设备发起 request → 网关 response」的请求-应答环**——此前 §四私有消息（`kidpal_story_delete` / `kidpal_session_ctx`）均单向通知、无应答（ADR-005 边界保持）；本帧 + `story_text` 应答**首次跨过 ADR-005 立下的「现无 device RPC 先例」边界**（据实裁定、不沿用「delete 是首例请求-应答」类不精确引据，见 spine OQ-9 / ADR-011）。下行**零新形状**——应答复用既有 `story_text` 帧。省略整条消息 = 不取回，向后兼容。
- **`kidpal_story_discard` 消息**（端→网关，KidPal 私有扩展消息；2026-10-21 新增，`261021-p3-record-cancel-lifecycle`）：设备在记录会话中用户主动丢弃（BOOT 丢弃手势，requirements S-F2.2 AC4「取消、已录内容丢弃退回列表」）时发送 `{"session_id":"...","type":"kidpal_story_discard"}`——发送时机 = 设备发出本会话的 `listen stop` 结束信号**之前**同连接先行发送（同一 TCP 有序，网关泵先消费 discard 再消费 stop；次序颠倒 = 已丢弃素材被归档，不可逆）。**网关消费并拦截、不下透引擎**：front 按**本连接的 session_id 权威**取消该记录会话（**不信载荷中的 session_id 值**——会话绑定以连接为准）：累积缓冲销毁、素材不入册（不触发归档、不触发 `story_list` 重推）、在途引导/整理 LLM 回合产出丢弃；会话已释放后重复/迟到的 discard = 幂等 no-op；审计日志一行。**单向通知、无应答消息**（与 `kidpal_story_delete` 先例同型同构）。省略整条消息 = 无显式丢弃，断连隐式取消（cancel-on-disconnect）兜底语义维持不变，向后兼容。
- **`kidpal_points_delete` 消息**（端→网关，KidPal 私有扩展消息；2026-11-04 新增，`261103-star-points-story-cover`）：设备在账本删除确认子态 KEY 确认后发送 `{"session_id":"...","type":"kidpal_points_delete","id":"<points-entry-id>"}`；id 只能取 points_ledger items 下发过的值，设备不造 id。front 整条消费并拦截、不下透引擎，交 points.py 删除该分录并按剩余分录重算余额及所有后续前后余额。删除后重推 points_home 与 points_ledger 首页，二者均带 `restore:true` 且 ledger `page.reset=true`，作为隐式 ack 对账。重复/已不存在 id = 幂等 no-op 仍重推；非法 id 拒绝并审计。单向通知、无独立应答消息；设备超时未收到不含该 id 的对账帧可重发。省略整条消息 = 无删除，向后兼容。
**购买分录拒绝删除（2026-12-14 新增，`261213-electronic-pet`；human 对变更记录 oq-12 裁定：购买分录不允许删除）**：目标分录是宠物购买产生的记录时，执行器拒绝——账本、余额与宠物状态都不变。front 仍重推带 `restore:true` 的 points_home 与 points_ledger（ledger `page.reset=true`），并在该 ledger 帧上带 §1.3⑧ 的可选键 `delete_refused`（值为被拒的分录 id）。新固件据此退出删除确认、保留该分录、在积分页显示需求 S-F6.2 AC3 规定的固定提示（「买东西的记录不能删哦」），不重发、不本地假删。旧固件不认识该键，按上一段的做法处理——分录仍在就不冲销待发、重发到上限后停发，不假删。讲故事的自动加分记录与普通加减分记录不受影响，照常可删。零新增上行消息、无独立应答消息。
- **`kidpal_points_page` 消息**（端→网关，KidPal 私有扩展消息；2026-11-04 新增，`261103-star-points-story-cover`）：设备请求详细账本分页时发送 `{"session_id":"...","type":"kidpal_points_page","cursor":null,"known_revision":12,"limit":6}`。`cursor` 缺省/null = 请求最新首页；续页时原样回传上一帧 `page.next_cursor`；`known_revision` 与 `limit` 可选，limit 缺省 6、允许 1–50，超出即拒绝并记日志。front 整条消费并拦截、不下透引擎，以 points.py 当前状态生成 §1.3⑧ points_ledger 应答。首页显式打开应答不带 restore 且 `page.reset=true`；续页应答带 `restore:true`、正常时 `reset=false`。游标按 `(occurred_at,id)` 时间倒序 keyset 定位，不用 offset。游标非法、过期或 known_revision 与当前 revision 不一致时，front 返回最新首页、`page.reset=true`；续页触发的重置仍带 restore:true，设备必须丢弃旧分页缓存再装入，不得跨版本追加。`next_cursor=null` 且 `has_more=false` 表示已到最早一页。front 对每一请求至多回一帧；空结果以权威 `items=[]` 返回，不伪造分录。省略整条消息 = 不取页，向后兼容。
- **`kidpal_points_confirm` 消息**（端→网关，KidPal 私有扩展消息；2026-11-28 新增，`261128-points-freeform-deduct`）：设备在扣分确认覆盖层处置后发送 `{"session_id":"...","type":"kidpal_points_confirm","command_id":"<front 下发过的值>","decision":"ok"}`——`command_id` **只能取 front 经 §1.3⑨ `points_confirm` 下发过的值，设备不造 id**（闭集来源，逐字沿 `kidpal_points_delete` 的「id 只能取 points_ledger items 下发过的值，设备不造 id」纪律）；`decision` 闭集 `ok`（KEY 短按确认）/ `cancel`（BOOT 任一手势取消、10 秒无操作静默取消）。**front 整条消费并拦截、不下透引擎**：按**本连接的权威**校验 pending 存在且未超时（**不信载荷中的 `session_id` 值**——会话绑定以连接为准，沿 `kidpal_story_discard` 纪律）；`decision=ok` 才交 points.py 执行、推 `points_home`（不带 restore，主动展示积分本页）并播报真实结果，`decision=cancel` 或超时 = 不落账、不跳页、注入一句轻回应。**设备不回传 points / reason / balance_after 任何数值**——金额与事由一律以 front 持有的 pending 为准，故设备侧无法伪造一笔金额或事由不同的扣分；不在 pending 集合内、跨连接伪造或超时后迟到的回执一律拒绝且不落账。**单向通知、无独立应答消息**——可靠性 = 隐式 ack：落账结果由既有 `points_home` 帧承载（沿 `kidpal_points_delete` 的「重推对账 = 隐式 ack」先例），设备未收到该帧可重发同一 `command_id`，front 幂等承接（pending 已消费 = 幂等 no-op，不重复落账）。**省略整条消息 = 无确认，pending 超时丢弃、不落账、向后兼容**；旧固件不发它，新 front 的 pending 一律超时丢弃（fail-safe，账本安全）。
**宠物购买确认复用本消息（2026-12-13，`261213-electronic-pet`）**：设备对带 `item_name` 的 §1.3⑨ 帧处置后发送的仍是本消息，形状与闭集完全相同；front 按 pending 里记录的种类分派——普通扣分交扣分入口并主动展示积分本页，宠物购买交购买入口（扣分与宠物状态同一临界区生效），`points_home` 以 restore 推送只填缓存，落点由续推的 `home` 帧定为首页。隐式 ack 对账对两者同样成立。

（契约变更记录：2026-10-21 经 `/arch-change` 批准新增 §四 `kidpal_story_discard`（端→网关私有扩展消息：用户主动丢弃记录会话、素材销毁不入册；网关按本连接 session_id 权威取消、不信载荷值，幂等 + 审计，单向无应答；与 `kidpal_story_delete` 先例同构）——requirements S-F2.2 AC4 丢弃语义的端→云载体补齐 + arch §5.2 场景④ 取消链显式化；§1.4 `start_organizing` 行包络核对结论 = 既有行文已在包络内、零改（见同批 PROPOSAL T2）；随 `261021-p3-record-cancel-lifecycle` 同批原子落地，见 delivery/review/261021-arch-review-p3-record-cancel-lifecycle/PROPOSAL.md。）

（契约变更记录：2026-10-22 经 `/arch-change` 批准改写 §四「会话连续性承载」为定案记载（`user=<device_id>` 标识 + OpenClaw 服务端持久会话 + 引擎只发新回合；省略 `user` 回落旧行为；原「部署期首验」与两条降级路径随定案撤销）+ §1.6 承载对账注记（静态语义物理承载 = workspace `AGENTS.md`，格式约束语义不变、display 线格式零改动）——requirements v1.67 F5 / NFR-PRIV-1 / NFR-SEC-2 ⑤ + ADR-014 / ADR-015；随 `261022-device-memory-prompt-overhaul` 同批原子落地，见 delivery/review/261022-arch-review-device-memory-prompt-overhaul/PROPOSAL.md。）

（契约变更记录：2026-11-04 经 `/arch-change` 批准（`261103-arch-review-star-points-story-cover`；四分类 = ACCOMPANIES_SPEC_CHANGE）：§1.3 新增 `points_home` / `points_ledger` 两 view（可负余额、唯一激活目标、keyset 分页、空账/未达两态）+ §1.4 新增 `add_points` / `redeem_points` 网关决定类薄意图 + §1.5 白名单 7→9 与积分来源门禁 + 第 7 条积分面机械职责 + §1.6 system prompt 积分纪律改写 + §四 `kidpal_session_ctx` 闭集扩六值（points_ledger 可带只读 selected_id）+ 新增 `kidpal_points_delete`（单向幂等删除、重算重推对账、隐式 ack 沿 `kidpal_story_delete` 先例）+ 新增 `kidpal_points_page`（keyset 分页请求—应答，沿 `kidpal_story_fetch`/ADR-011 先例）+ §1.3③ story_list 改 P4 模块共享数据帧（封皮计数复用 total、后台推送统一 restore:true、显式「打开故事」= 空 data 薄载荷进 P4 封皮）+ §1.3①④ 页位句对账——requirements v1.71 F6 / S-F2.6；架构同批 = arch §5.1/§5.2 场景⑥/§5.4/§6.5；ADR-018 同批落；随 `261103-arch-review-star-points-story-cover` 同批原子落地，见 delivery/review/261103-arch-review-star-points-story-cover/PROPOSAL.md。）

（契约变更记录：2026-11-16 经 `/arch-change` 批准（`261115-arch-review-session-channel-resident`；四分类 = 主 `ACCOMPANIES_SPEC_CHANGE` + 次 `SPEC_CONTRACT_DRIFT`）：§四新增 `listen` 状态消息条（`start`/`stop`/`detect` 三值形状照实现原文钉；会话边界语义 = `listen start` 开始、`listen stop` 结束、通道不因它关闭；记录语境归档语义与通用结束语义的分辨判据在网关累积器路由态；`kidpal_story_discard` 先于 `listen stop` 的有序约束）+ 新增下行 `kidpal_keepalive` 保活消息条（连接级单键无载荷，front 周期发送、设备侧显式 no-op 消费；省略时按 120 秒无下行判据自愈重连，旧固件降级为一条警告）+ `kidpal_story_discard` 发送时机改以本会话 `listen stop` 为锚 + `kidpal_session_ctx` 升格为每次语音会话的开始边界并加「离开 story 且记录语境仍活 = 释放」的边沿完整化兜底。既有帧形状零改动、display 白名单仍 9 个、`kidpal_*` 上行帧字段零改动；引擎侧零 diff。随 `261115-arch-review-session-channel-resident` 同批原子落地，见 delivery/review/261115-arch-review-session-channel-resident/PROPOSAL.md。）

（契约变更记录：2026-11-28 经 `/arch-change` 批准（`261128-arch-review-points-freeform-deduct`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§四新增 `kidpal_points_confirm`（端→网关私有扩展消息：扣分确认覆盖层的处置回执；`command_id` 只能取 front 下发过的值、设备不造 id，沿 `kidpal_points_delete` 纪律；front 整条消费并拦截、按**本连接**权威校验 pending、不信载荷 `session_id`，沿 `kidpal_story_discard` 纪律；**设备只回传 command_id 与决定、不回传数值**以防伪造；单向通知无应答，落账结果由既有 `points_home` 帧承载 = 隐式 ack 对账；省略整条 = 无确认、pending 超时丢弃、向后兼容）+ §1.3 新增 ⑨ `points_confirm` 下行覆盖层帧（与该上行消息构成**本仓首个「云端发起、设备确认、front 持有 pending」的写确认环**，决策本体 = ADR-022）。既有帧形状零改动、`kidpal_*` 既有上行帧字段零改动、引擎侧零 diff；display 白名单 **9→10**（additive，既有 9 个零偏移），反转 §1.5 第 3 条既有「白名单仍 9 个 view、零扩」句。随 `261128-arch-review-points-freeform-deduct` 同批原子落地，见 delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md。）

（契约变更记录：2026-12-12 经 `/arch-change` 批准（`261212-arch-review-contract-wording-calibration`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§四「Opus 二进制帧」行校准为实况，只陈述帧格式与协议版本号的对应关系——现行协议版本为 1，该版本下上行与下行都是不带二进制头的裸 Opus 帧；BinaryProtocol v2 / v3 的二进制头分别对应协议版本 2 / 3，现行固件不使用。本行不涉及协议版本值的来源，固件侧如何确定协议版本不影响本行。音频参数（上行 16kHz/60ms 单声道、下行 24kHz 协商）零改动。依据 = `firmware/main/protocols/websocket_protocol.cc`；架构文档协议层行同批同步。随 `261212-arch-review-contract-wording-calibration` 同批原子落地，见 delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md。）

（契约变更记录：2026-12-13 经 `/arch-change` 批准（`261213-arch-review-electronic-pet`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§四 `kidpal_points_confirm` 条追加「宠物购买确认复用本消息」一句——购买确认与扣分确认共用同一上行回执、同一 pending 机制，front 按 pending 的种类分派执行与落点；§四 `kidpal_points_delete` 条同时追加「购买分录拒绝删除」一段——购买分录不允许删除（human 2026-12-14 裁定 oq-12），拒绝后对账重推不变、账本帧带可选键 `delete_refused`；**零新增上行消息、既有帧字段零改动**。配套下行变更见 §1.3 末同日记录段（`home` 的 `data.pet`、`points_confirm` 的 `item_name`、`story_text` 的 `points_award`）与 §1.4 的 `buy_pet_item`。随 `261213-arch-review-electronic-pet` 同批原子落地，见 delivery/review/261213-arch-review-electronic-pet/PROPOSAL.md。）

- **`mcp` 工具调用**（云→端）：两种载荷——`kidpal/display`（载 E1 display JSON，view 白名单见 §1.3；网关下发前机械 schema 校验）与 `kidpal/alert`（载 §三 提醒条目）；设备 JSON-RPC 回执 = 送达确认（提醒出队 ack）。小智原生 alert/custom 通道**弃用**。
- **`llm`/`system` 消息**：小智原生——`llm`（emotion）本项目 UI 重做不消费（弃用）；`system`（reboot）留二期 OTA。
- **会话连续性承载**：`type:openai` 接入默认无状态；多轮连续性**已定案（2026-10-22，`261022-device-memory-prompt-overhaul`，决策本体 = ADR-015）**：引擎请求携带 `user=<device_id>`、只发本回合新内容，OpenClaw 按该标识维护**服务端持久会话**（跨 UI 会话保留对话历史）；省略 `user` 时回落旧行为（每请求随机 session、连续性由调用方自携带历史负责），向后兼容。`device_id` 与记忆子系统 peer 的映射细节归架构与 ADR，本契约不钉（原「以部署期首验定案」及两条降级路径随定案撤销；ARQ-260902-multiturn-continuity 已于 2026-10-12 关闭，本行只清字面残留）。
- **provider 配置硬约束**：对 OpenClaw 的流式请求**禁带 `max_tokens`**（实测触发 agent incomplete-turn 报错）。

---

## 待 OpenClaw 确认点
1. 能否稳定按 system prompt 输出 ` ```display ` 块（DeepSeek 格式遵循度，需实测；方向 B 网关切分路径不复用 v0.1 HTTP 期的 12/12 旧结论，须复验）。
2. 课表 MD 结构是否满足它的解析/改写（尤其"每周固定 + 一次性"两类）。
3. 提醒 cron 的可行性：✅ 已实证（2026-09-02，OpenClaw 原生 cron 在跑、`cron --message` 可定时触发 agent 回合；已有 class-reminder 类任务运行记录）。
