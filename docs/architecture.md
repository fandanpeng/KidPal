# KidPal 架构（architecture）——「怎么造」的单一事实源

> 自 `docs/spec.md`（v0.2 FROZEN）拆分落地（2026-09-13，`260913-arch-review-spec-split`，Track B FROZEN v1.1）；spec 原件归档于 [archive/spec.md](archive/spec.md)，仅作溯源。
> 读者：architect / planner / dev-loop 各 Pod。需求面（产品是什么）见 [requirements.md](requirements.md)；数据格式权威见 [contracts/interface-contract.md](contracts/interface-contract.md)（契约门）。
> **文档分工（2026-09-14 重构定）**：本档 = 系统**结构与机制**的单一事实源；架构决策本体 = [ADR.md](decisions/ADR.md)（本章 §10 只留索引 + MVP 时代决策历史档）；数据格式 = contracts/；需求与阈值 = requirements.md；术语 = [glossary.md](glossary.md)。细节一旦在两处复制即开始腐烂——本档对上述各面只放指针。
> **锚稳定规则**：本文件小节编号发布后视为稳定标识——requirements.md 的 story/NFR 支撑锚按号引用；改编号 = 有意识地同步改锚（`node .claude/scripts/spec-anchor-check.mjs` 机检抓悬空）。
> **定名（2026-09-13）**：**MVP** = 已开发完成、经真机验证的交付基线；**Phase 1** = 即将开发的下一版（需求 = requirements.md，v1.78 frozen，2026-12-14）。「二期」= Phase 1 之后。
> **现状标注约定**：【已实证】= live/真机验证过的事实；【修复项】= 已登记的 Phase 1 dev 修复项；【二期】= 明确后置。

---

## 1. 背景与上下文（系统活在什么世界里）

> ← 收编自旧 §2.1/§2.5，按 C4-L1 重组；外部依赖清单与范围声明为本轮新增。

### 1.1 系统上下文图（C4-L1）

```
                    ┌──────────┐   QQ 语音/文字        ┌──────────────┐
                    │  家长     │ ───────────────────▶ │   OpenClaw    │◀──┐
                    └──────────┘  （录入课表/查日志）     │  （编排大脑）  │   │
                                                          └──────┬───────┘   │
 ┌──────────┐  按键/语音            ┌────────────┐ wss  │ OpenAI 兼容   │
 │  孩子     │ ──────────────────▶ │ ESP32 设备  │ ─────┼──▶（见 §2.2 端云四层链路）
 └──────────┘  看屏/听播报          │ （常显终端） │◀─────┘
                                    └────────────┘
 外部服务（设备/云端经其完成能力）：
   阿里云 ASR（Qwen3-ASR-Flash）· 阿里云 DashScope embedding（text-embedding-v4，记忆画像）· edge-tts（微软非官方接口；备份 = 阿里云 DashScope TTS，人工切换）· DeepSeek（OpenClaw 内；含 Honcho deriver 抽取）
   makemeahanzi 字库（静态数据）· 小智官方服务端镜像（xinnan-tech，容器运行时）· Tavily（OpenClaw 平台联网搜索，实时事实查询）· Honcho 自托管记忆子系统（ECS 本机五容器）
```

### 1.2 外部依赖清单

| 依赖 | 协议/形态 | 可用性假设 | 风险归属 |
|---|---|---|---|
| 小智官方服务端镜像 `ghcr.nju.edu.cn/xinnan-tech/xiaozhi-esp32-server:server_latest` | Docker 容器（引擎服务运行时） | 镜像由官方演进；**镜像升级 = engine-patch 漂移风险** | 部署副本机械核验 `engine_patch_check.py` + 告警闸（§5.3.3）；ARQ-260907 已闭环 |
| 阿里云 ASR（Qwen3-ASR-Flash，DashScope 流式） | 容器内 provider，凭据 env `DASHSCOPE_API_KEY` | 按量计费 + 免费额度；额度尽/流式不达标 → 切本地 SenseVoice（决策 19，配置级切换） | 出网路径①（NFR-SEC-2 记账） |
| DeepSeek（deepseek-v4-flash） | OpenClaw 内部 provider | OpenClaw 侧配置，公网可达 | 出网路径②（Honcho deriver 抽取复用同域，NFR-SEC-2 ⑤） |
| 阿里云 DashScope embedding（text-embedding-v4） | 记忆子系统容器内 provider，凭据沿用 `DASHSCOPE_API_KEY` | 按量计费；额度尽 / 不达标 → 画像管线降级（不阻塞对话） | 出网路径⑤（NFR-SEC-2 ⑤ 记账；与 ASR 同供应商同信任域） |
| Honcho 自托管记忆服务栈 | Docker 容器（五容器；api `127.0.0.1:18100` loopback；postgres + pgvector 持久卷） | 与 ECS 同机共生；故障 → 画像注入缺失、对话照常（§6.7 降级） | 部署面运维（§5.3.2）；数据本机不出网（NFR-PRIV-1） |
| edge-tts（zh-CN-XiaoxiaoNeural） | 引擎容器内 provider | **微软非官方接口，有被封运维风险**，不作唯一依赖；被封 → 每 6 小时探针判红并经告警闸推 QQ 家长，提醒降级「仅弹窗+提示音」仍必达（§6 降级），语音恢复靠人工切到备份 TTS | 出网路径③ |
| 阿里云 DashScope TTS 备份（`alibl_stream`，`qwen-audio-3.1-tts-flash`，音色 `longwan_v3.1`） | 引擎容器内 provider，与 EdgeTTS 块并存渲染为休眠态；凭据沿用 `DASHSCOPE_API_KEY` | 默认不启用；edge-tts 失效时人工切换（`KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → 重启引擎），不做自动故障转移；每 6 小时探针保活检测 | 出网路径⑥（NFR-SEC-2 ⑥ 记账；仅切换后回复文本才出网到该路径，与 ASR 同供应商同信任域） |
| Tavily（联网搜索） | OpenClaw 平台联网搜索 provider（平台承载，非自建搜索链路） | kidpal agent 实时事实查询回合（天气/新闻/今日热点类）消费 | 出网路径④（NFR-SEC-2 ④ 记账，v1.62 增） |
| makemeahanzi 字库 | 静态数据（9574 字 / 32MB），已在服务器 `chardata/` + 预热 `char_cache.json` | 静态、无在线依赖 | 无 |
| QQ（家长通道） | OpenClaw 对话通道 | 家长 QQ 在线 | 录入即时性（兜底 = 直改 MD 下次重算生效，S-F1.5） |
| 阿里云成都 ECS（8.137.91.16） | 全部云端面的宿主 | 单机；实测余量约 1GB 内存 / 19G 磁盘（2026-09-02；ASR 云优先后本机只扛 front+引擎+TTS） | 单点；扩容 human 裁（§5.3） |

### 1.3 范围声明（明确不在本系统内）

- 家长管控与小程序家长端——**不做**（2026-09-14 裁，家长知情权 = OpenClaw 侧完整日志）；
- 温湿度云端记录与家长侧视图——**不做**（仅本地直读上首页）；
- 语音喊停（一开口即停）——**二期**（依赖本地 AEC+VAD 阈值实测，不挡 Phase 1；KEY 单击打断为 Phase 1 唯一打断手段）；
- OTA——Phase 1 非目标（证书生命周期相位对账见 §8/决策 22）；
- 机械内容过滤层（policy-as-code）——留作日后合规选项（决策 28）；
- 多设备/多用户——MVP 单设备（全设备共享单 token，多设备时转每设备唯一并记账，决策 22）。
- 多设备 / 多孩子**记忆身份体系**——本批不做；已验证形态 = **设备级 session**（session key 家族 `agent:kidpal:openai-user:<device_id>`）+ **家庭单 owner 画像**（Honcho peer = `owner`，不按设备隔离）；换设备 = 新 session 家族（会话连续性重置），画像不变；身份体系另立（§6.7 / OQ-6 留根）。

---

## 2. 架构总览（一页读懂全貌）

> ← 收编自旧 §2.1/§2.5 + 决策 1/2/3/9/18/20/22/23/24 原则抽取。

### 2.1 顶层定位

**设备 = 哑终端（「会说话的显示器」），OpenClaw = 编排大脑。** 设备只负责收音/放音/显示/按键，不理解业务、不做智能、不承载业务真相源（story 正文仅作板端只读镜像缓存，见 §6.2）；所有数据、逻辑、记忆在云端。设备与云端之间用**约定的数据格式**（契约 E1 display 块）通信——课表存 MD、故事存 MD、笔顺由云端按格式输出，设备拿来就画。

### 2.2 容器级总图（C4-L2，端云四层链路）

```
【设备端】ESP32-S3（小智 V2.1.0 基座固件）
   │ wss://ECS:8000（TLS + 强制设备鉴权；小智协议：hello 协商 + Opus 帧 + JSON）
   ▼
【接入网关】server/gateway/front/front_app.py（唯一公网入口，TLS 终结 + 鉴权权威）
   │ ① 设备 ws 双泵代理（上行透传 / 下行截获 display 侧通道）
   │ ② plain ws ▶ loopback 127.0.0.1:8010
   ▼
【引擎服务】xiaozhi-esp32-server 官方容器（Docker host 网络 + engine-patch 部署副本补丁）
   │  ASR（阿里云）· VAD 切句 · TTS（edge-tts / 备份 DashScope）· Opus 下行
   │  display fence 剥离（补丁状态机）→ 侧通道帧回 front
   │  LLM type:openai ▼ loopback 127.0.0.1:18789（每轮：user=<device_id> + 本回合 + 动态 context 块）
【编排大脑】OpenClaw（持久会话 + 记忆画像 + 工具 + cron）
   │  意图/多轮对话（服务端持久会话，按 user 标识；引擎只发新回合）/ 业务 MD 读写 / QQ 录入
   │  记忆画像：Honcho 自托管侧车（loopback 127.0.0.1:18100）deriver / representation
   │  提醒：cron 重算（openclaw-patch 确定性脚本）写 alerts/pending.json
   ▼
 front 每分钟轮询 pending.json → mcp kidpal/alert 推送设备
```

### 2.3 端云职责划分（实时本地 · 语义云端）

| 能力 | 位置 | 说明 |
|---|---|---|
| AEC 回声消除 / VAD / 唤醒词（WakeNet） | **本地**（ESP-SR AFE，跑核 1、内存放 PSRAM） | 实时性要求；唤醒 = 「你好，小智」双入口之一（Phase 1，MVP 期间已实测） |
| 喊停/打断检测 | **本地**（AEC+VAD）【二期】 | Phase 1 打断 = KEY 单击 + `abort` 消息云端取消生成 |
| 会话管理 | 本地状态机 | 基于小智 ToggleChatState 改；60s 问答会话超时（§5.1 会话状态机；记录会话不适用 60s——v1.65 起其超时语义 = 网关侧卡壳引导 2 轮无回应自动收尾，原 120s 设备侧阈值作废，见 §5.2 场景④） |
| ASR / 意图理解 / TTS / 业务与存储 | **云端** | 阿里云 ASR → OpenClaw+DeepSeek → edge-tts（备份 DashScope TTS，人工切换）；课表/故事/查字全在脑 |
| display 校验权威 | **front** | 引擎侧剥离、front 侧机械校验后下发（「引擎为主剥离、front 为校验/relay 权威」分工） |

### 2.4 五条架构原则

1. **哑终端**：设备零业务、零智能、业务数据零真相源存储（story 正文只读镜像为窄例外，见原则 5）；
2. **唯一公网入口 = front**，引擎与 OpenClaw 不外露（18789 锁 loopback，决策 9/18/22）；
3. **网关恒薄**：front 只做终结/鉴权/校验/relay/投递，业务逻辑 100% 在脑（决策 20「脑算网推」）；**同型切分注记（`261019-p3-record-dialogue-guide`，2026-10-19）**：记录语境对话态的卡壳引导与收尾忠实整理 = front 承载计时/计数/触发与指令装配（机械层）+ 脑侧一次性 LLM 回合生成（语义层）——ADR-002「可机判性切分」混合分层同型，推理与生成 100% 在脑，本原则语义不变（决策本体 = ADR-013）。**积分同型切分注记（`261103-star-points-story-cover`，2026-11-04）**：积分语义理解在脑，命令校验、余额重算、目标配置不变量和原子持久化是 gateway 可机判执行层（points.py 单 writer），与 ADR-002/ADR-004 的混合分层同型，不解释为允许 front 或 QQ 各自发明业务规则。**扣分护栏同型注记（`261128-points-freeform-deduct`，2026-11-28）**：目标配置不变量保留（激活目标仍是唯一储蓄目标与进度线分母），扣分护栏（单笔 ≤ 当前余额、事由必填）与确认环 pending 意图管理（command_id 唯一键、按连接持有、超时丢弃）同属 gateway 可机判执行层，不是 LLM 业务生成——模型只产薄意图、不预判护栏结果、不持有 pending 状态、不生成确认帧任何字段（ADR-021 / ADR-022）。**宠物同型注记（`261213-electronic-pet`，2026-12-13）**：宠物状态、商品目录、购买判据与成交、讲故事的加分写入同属 gateway 可机判执行层（points.py 单 writer）——模型只说「买哪一件」，不产价格、不预判能不能买、不计算状态随时间的下降（下降按时间戳在读取时现算），也不为讲故事自发加分（ADR-023）。
4. **实时本地 · 语义云端**：音频信号处理（AEC/VAD/唤醒）必须本地，语义才上云（决策 3）；
5. **介质禁令**：板端非易失介质仅存设备凭证、预栅格化资产与字体、固件本体；业务/身份/事项状态只驻 RAM（决策 24）。**窄例外（`261016-p3-story-body-sd-cache`，2026-10-17）**：SD 卡可为 **story 正文**留**只读镜像**（云端 story 归档仍为唯一真相源、板端不承载任何写入，见决策 24 注记 / §6.2）；提醒 / 课表 / 日志等其余业务数据仍不落板——此例外**只给 story 正文**、不扩及任意业务数据。 **介质白名单增列（`261018-sd-log-persist`，2026-10-18）**：SD 卡可存**设备诊断日志**（设备自身运行日志，常开 + 有界轮转、目录总量 16MB 封顶、可删除，见 §6.6 / §6.2 / 决策 24）——属可观测性数据、非业务真相源、不提供离线功能；本句「日志」= **业务日志**（家长知情权），业务日志仍不落板、语义不变。

---

## 3. 架构目标与约束

> ← 收编自旧 §1.1 关键约束 + 决策 7/8/10/16/19/28；假设清单为本轮新增。

### 3.1 质量属性目标（可验证表述；阈值权威 = requirements.md §5）

- **不冷场**：孩子说完到设备开口，等待超 4 秒先播安抚句（NFR-PERF-1）；
- **查字延迟**：问「X 怎么写」到**查字窗弹出（完整示范字可见）**目标 5 秒档（NFR-PERF-2；【修复项】实测冷启动约 109 秒，见 §8）；
- **传输安全**：公网入口强制鉴权，不留 validation-mode 后门；wss + 自签长期证书（NFR-SEC-1）；
- **儿童数据出网**：六条路径（音频→阿里云 / 转写→DeepSeek / 回复→edge-tts / 实时事实查询→Tavily 联网搜索 / 记忆画像管线→deriver 复用 DeepSeek + embedding→DashScope / 回复文本→阿里云 DashScope TTS 备份）human 已记账接受（NFR-SEC-2；第④条 v1.62 增、第⑤条 v1.67 增、第⑥条 v1.74 增，仅人工切到备份 TTS 后生效）；
- **离线边界**：断网仅本地时间/温湿度/电量，不缓存任何事项（story 正文只读镜像为窄例外，NFR-OFF-1 注记）；
- **内容安全**：答案口语化、简洁不啰嗦、适合 8–12 岁（生成端 system prompt 约束 + 失效截断兜底，NFR-SAFE-1；不设硬性句数上限——human 2026-09-25 裁）；
- **1bpp CJK 可读性**：14px 真机可读性下限已于 2026-09-15 九档对照实测定案，并于 2026-10-28 复测；本批正文 / 列表上调 16px、阅读标题 20px，键帽条 / 辅助条 / 查字窗维持 14px（NFR-READ-1，ARQ-260831-small-cjk-1bpp-readability 已结项）。

### 3.2 硬约束

- 屏幕 400×300、1bpp 纯黑白无灰度、反射式无背光（暗处不可见）、刷新快（~45-70 FPS，可动画/滚动/笔顺演示）、ST7305 局部窗口更新可优化功耗；
- 可用功能键 = KEY（GPIO18）+ BOOT（GPIO0）两个；PWR 为硬件电源电路键、固件不可读；multi_button 支持单击/双击/长按；
- 18650 便携电池为主，唤醒待机功耗实测挂 Phase 1（决策 10）；
- 实时音频处理必须本地（ESP-SR），不等云端（§2.4 原则 4）；
- 模拟器与固件 LVGL 版本必须对齐（锁 9.3.x）。

### 3.3 假设清单（假设被打破时的后果）

| 假设 | 被打破时 |
|---|---|
| OpenClaw 输出遵循 display 契约格式 | 遵循度实测 12/12（validation-batch）；失效 → front `display_schema` 机械校验兜底：脏 JSON 丢弃/降级友好提示，不入板盲渲染（V27） |
| edge-tts 可用 | 被封 → 提醒降级「仅弹窗+提示音」必达不阻塞（V20 不对称性）；`kidpal-tts-probe.timer` 每 6 小时探针判红 → 告警闸推 QQ 家长 → 人工切到阿里云 DashScope TTS 备份（§5.3.3，配置级切换） |
| 云 ASR 配额充足且流式达标 | 额度尽/不达标 → 升级 ECS 切本地 SenseVoice（决策 19，无返工） |
| 设备常驻在线（提醒推送可达） | 引擎侧两道超时已修正为 24h 兜底（决策 21）；已裁：永不休眠（决策 29）；重连已落（261010 包）；**常驻由 front 周期心跳 + 设备自愈巡检承载，会话收尾不再拆通道亦不再重建**（本批，ADR-019——261010 的「会话收尾常驻重建」机制随本批退役，历史不删、只标取代） |
| 单设备单用户 | 多设备 → token 转每设备唯一并记账（决策 22 已预留） |
| 引擎镜像版本与部署副本兼容 | 镜像升级 → bind-mount 补丁语义漂移；`engine_patch_check.py` 机械核验挂载在位与字节一致，每日与部署时落状态件，异常经告警闸推 QQ（§5.3.3）；启动标记行降为补丁在位的运行时标记 |

---

## 4. 质量属性 → 架构对策映射（需求↔架构接缝）

> 本轮新增。每条 NFR 指到满足它的机制；机制详情在所指小节。

| NFR（requirements §5） | 架构对策 | 机制位置 |
|---|---|---|
| NFR-PERF-1 不冷场 ≤4s | front 安抚定时器 `SOOTHING_TIMEOUT_MS=4000`（LLM 首 token 超时先推固定安抚句）+ 设备状态机 `THINKING_TIMEOUT_4S`→SPEAKING（COMFORT 标记）【状态机接线 = 修复项】 | §5.1 front 组件 / §5.1 会话状态机 |
| NFR-PERF-2 查字 5 秒档 | OpenClaw 侧 `warm_char_cache.py` 预热 9574 字全量 `char_cache.json` + char_stroke hold-and-replace 缓存；【修复项】live 冷启动实测 ~109s，流式/异步优化待做 | §5.1 OpenClaw 补丁组件 |
| NFR-PERF-3 记录会话卡壳引导时机 | front 卡壳计时器族（每句讲完起计时、接着说重置、计时到或明示卡壳词命中触发引导 LLM 回合、连续 2 轮无回应自动收尾；阈值权威 = requirements NFR-PERF-3〔待定、真机调优后立项拍数〕）+ `StoryAccumulator` 卡壳计时与引导轮次纯决策 | §5.1.2 front/story.py 组件行 / §5.2 场景④ |
| NFR-PERF-4 记账/扣分/宠物购买到积分页与首页刷新（软时延，扣分与宠物购买拆两段） | 第一段「说完 → 确认弹窗出现」= front 截获 deduct 薄意图 → 建 command_id → 依 points.py 只读状态算扣后余额 → 下发 points_confirm 覆盖层帧（同刻注入确认提示语）；第二段「确认 → 积分页刷新出新余额」= 设备上行 kidpal_points_confirm → points.py 确定性执行 → 权威 points_home 推送（阈值权威 = requirements NFR-PERF-4〔两段软时延、真机调优定数〕，不在架构写数）。**宠物购买（requirements v1.78 S-F7.2）同此两段口径**：第一段「说完 → 购买确认窗出现」，第二段「确认 → 首页小伴换表情并说一句话」，第二段落点为首页而非积分页；购买确认复用扣分确认环（`points_confirm` 帧加一个可选键、同一上行回执，ADR-023），承载见 §5.2 场景⑥F | §5.1.2 points.py 与 front 组件行 / §5.2 场景⑥A / §5.2 场景⑥F / §6.5 第 4 条 / §6.6 |
| NFR-SEC-1 强制鉴权 + 传输安全 | front TLS 终结（自签 RSA-3072 20 年）+ `websocket.accept()` 之前强制 `gw_auth.authorize`（constant-time、token ≥22 字符、未设拒服务）+ OpenClaw 18789 锁 loopback + 引擎层 `auth: false`（鉴权唯一权威在 front，260911 裁） | §6.1 / §5.3.2 |
| NFR-SEC-2 出网记账 | 六条出网路径（§1.2 表；第④条 = 实时事实查询回合经 Tavily 联网搜索，v1.62 增；第⑤条 = 记忆画像管线 deriver→DeepSeek / embedding→DashScope，v1.67 增；第⑥条 = 回复文本经阿里云 DashScope TTS 备份，v1.74 增，仅切换后生效）+ 决策 19 记账 | §1.2 |
| NFR-PRIV-1 记忆边界与保留 | 记忆写入范围（类级规则：平台内部系统回合不入画像；设备流程回合与孩子真实聊天统一归属、按内容参与记忆；家长侧回合列在边界外——机制实况与残余见 §6.7 残余申报）+ 抽取三层纵深（来源门 / 抽取策略 / 注入过滤）+ 自托管不出网 + 删除 = 运维手工 | §6.7 / §5.1.2 记忆子系统 / §5.4 记忆行 |
| NFR-OFF-1 离线边界 | 设备不缓存事项/课表 + 介质禁令（白名单制）+ 断网仅本地时间/温湿度/电量 +RAM 渲染缓冲不禁（掉电即失，§6.2 澄清；story 正文只读镜像窄例外，§6.2）+ 积分只驻云端、设备无离线写队列（记账与**扣分**同此，points 行，§5.4 / §6.2）；扣分确认覆盖层由云端帧驱动，断网时无帧即不可达，扣分与记账同走一条可见失败路径、不本地排队补写；**宠物购买（requirements v1.78 S-F7.2）同此边界**——断网无购买确认窗、不暂存补记、小伴状态不变 | §6.2 / §5.4 |
| NFR-SAFE-1 内容安全 | system prompt 简洁不啰嗦纪律（回合路由表承载，不设硬性句数上限；现行版本以 §5.5.5 现状指针为准）+ front 兜底文案与 V32 截断（超限按有处理的失败模式） | §5.1 front 组件 / §5.5.5 prompt 版本化 |
| NFR-READ-1 1bpp CJK 下限 | `lv_font_conv` 生成 assets 分区 `.bin`，经 cbin 运行时装载；14px 下限已由九档真机对照实测，编译内 14px 字体兜底 | §5.5.3 字体管线 |

---

## 5. 架构视图

> 每视图回答一个问题：逻辑=分几块各管什么；运行=场景怎么流；部署=跑在哪；数据=长什么样谁拥有；开发=怎么造怎么验。

### 5.1 逻辑视图（组件与职责）

> ← 收编自旧 §2.4/§2.6/§2.7/§2.8/§2.9/§2.10，按组件归属重组；实现现状锚来自 dev 包与代码调研（2026-09-14）。

#### 5.1.1 设备端组件（firmware/main/）

| 组件 | 文件 | 职责与现状 |
|---|---|---|
| 应用主循环 | `application.cc` | WS 协议装载、OnIncomingJson 分发（tts/stt/llm/mcp/system）、主线程 Schedule 队列、OTA、abort 发送 |
| **会话状态机** | `session_state_machine.cc` | 6 态（IDLE/LISTENING/THINKING/SPEAKING/MANUAL_RECORDING/ENDED）×11 事件（KEY_SHORT_PRESS/BOOT_SHORT_PRESS/END_INTENT/SESSION_TIMEOUT_60S/UTT_START/REPLY_READY/SPEAK_DONE/ABORT_SPEECH/THINKING_TIMEOUT_4S/START_RECORDING/STOP_RECORDING），表驱动纯逻辑、头注释自证「绝无真实 timer」。⚠️【修复项】**60 秒超时 producer 已接线（本批，ADR-019）**：落点 = `application.cc` 主循环 1s tick + 既有 `clock_ticks_`（状态迁移归零）+ VAD 说话沿重置，判据 `Listening && clock_ticks_ >= 60 && !记录语境` → 统一会话结束处理器；**纯模型维持验收 oracle 身份、仍不接生产**（`ses_machine_dispatch` 生产调用点 0，本批复核为真）——活的会话状态权威是 `device_state_machine.cc`（requirements §2.1 对账；录音态例外 = 不适用 60s 会话超时；自动收尾 = 网关侧卡壳引导 2 轮无回应——requirements v1.65 取代 v1.46「120s 自动收尾归档」口径） |
| 设备状态机 | `device_state_machine.cc` | 小智原生态机（idle/connecting/listening/speaking…），`SetStatus` 仅映射三态——思考态不渲染【修复项，见 §5.5.4】；**语音会话边界权威承载**（本批，ADR-019）：Connecting/Listening/Speaking = 在会话，Idle = 不在会话 |
| **语音会话生命周期收口** | `application.cc`（`HandleEndVoiceSessionEvent`） | 会话边界唯一收口点（本批，ADR-019）：六个触发源——录音丢弃面 / KEY 单击结束 / 覆盖层关层 / 编程唤起 / 云端 `end_session`（`mcp_server` control case 0）/ 60 秒无语音超时（主循环 tick producer）。动作序 = ①（仅 Speaking）`ResetDecoder` 即时静音 + `AbortSpeaking`（261024 既有两步）② `SendStopListening()` 取代 `CloseAudioChannel()`（L2 结束的带内信号）③ `SetDeviceState(Idle)`（Idle 分支既有清位链全保留：`EnableVoiceProcessing(false)` = 麦克风口径不变，AFE gating 由设备态驱动、与 WS 无关；[R2] 页态复位 + `KidpalStorySessionEndSync` 镜像同步 + keybar 场景复位（REMINDER 在顶豁免）+ `kidpal_render_node_voice_end`（OQ3=c 回答页驻留）+ `kidpal_story_session_ctx_set(0)` + `RaiseReminderQueue()`）④ 省电剖面维持 PERFORMANCE（通道仍在世）⑤ 不再 `ScheduleResidentRebuild()`（helper 与 `kResidentRebuildDelayS` 随四个调用点退役）。录音丢弃面时序：`kidpal_story_discard` 先于 `listen stop`（同一 TCP 有序，front 先 cancel、随后见累积器路由态为 `chat`，不进归档）。 |
| **渲染节点层** | `display/kidpal_render_node.cc` | 归一屏收口（唯一顶层屏）；主页面枚举统一为 `KP_PAGE_HOME → KP_PAGE_SCHEDULE → KP_PAGE_POINTS → KP_PAGE_STORY_COVER`，`KP_PAGE_COUNT=4`，`cycle_next()` 仅在这四个主页面间循环。故事列表/阅读/记录与积分详细账本是模块子页，不进入主页面取模序列；查字窗仍为覆盖窗。 |
| **层栈** | `display/kidpal_layer.c` | 前台层栈单一权威：CHAT(1 常驻非栈)/LOCAL_PAGE(2)/VOICE(3)/SERVER_PAGE(4)/REMINDER(5)/PROVISION(6)，数值大者置前；push/pop/top 纯逻辑 host 可测。覆盖层 BOOT 隔离、提醒最高层、查字窗均落在本层栈语义上【BOOT 不翻页 dispatch 分流 = 修复项】 |
| 页面组件 | `home_p1.c` / `schedule_page.c` / `points_page.c` / `story_page.c` / `story_cover.c` / `char_page.cc` / `reminder_page.c` | `points_page` 承载 P3 积分主页、详细账本、删除确认、**扣分确认覆盖层子态**（`points-deduct-confirm`，复用删除确认同族布局与坐标；10 秒无操作静默取消；处置结果经 §四 `kidpal_points_confirm` 上行回执）、分页游标与 RAM 缓存，以及**宠物购买确认子态**（`pet-buy-confirm`，WF-F7-01）：它与扣分确认共用同一个覆盖层和同一份 `points_confirm` 帧——帧带商品键时显示「买给小伴？」、商品名、价格与买完剩余，键帽左「买下」右「算了」，屏上不提示倒计时，成交后不跳积分本页（落点见 §5.2 场景⑥F）；`story_cover` 承载 P4 封皮；`home_p1` 的小伴区整体改为宠物表情与头顶气泡（按 `home` 帧的可选键 `data.pet` 渲染，七种表情、同一时刻只显示最要紧的一件，成交演出后回到状态表情；状态未达时显示开心表情、不带气泡；原单张静态姿态图与云朵装饰退役，§5.5.4）；`story_page` 承载 P4 模块内列表/阅读/记录/整理/盖章及逐层返回；reminder 与 char 的覆盖层语义不变。 |
| view 路由 | `display/view_router.c` | 10 view 白名单路由（text/home/control/char/schedule/story_list/story_text/points_home/points_ledger/points_confirm），UNKNOWN 拒绝；`points_confirm` 为 261128 additive 追加（9→10），既有 9 个数值码零偏移、路由按 view 名逐条比对、无计数常量；`261213-electronic-pet` 零新增 view——宠物状态走 `home` 的可选键、购买确认走 `points_confirm` 的可选键，白名单基数维持 10；`story_list` 是 P4 模块共享数据帧，不再等同“切到列表”。 |
| 板级层 | `boards/waveshare-s3-rlcd-4.2/` | CustomBoard 初始化序（I2C→codec→传感器→按键→LCD→art→渲染节点）；`custom_lcd_display.cc` 私有 RLCD 1bpp 驱动（非 esp_lcd 组件）；ADC 电池死成员【修复项：三处未接线，恒显满电】 |
| 按键路由 | `key_gesture_parser.cc` + 板装配层 + `keybar.c` | 以统一 `kidpal_page_id_t` 和子页状态分流，不再另维护一组平行数值。P3 主页 KEY 短按开会话、双击进详细，详细账本 BOOT 浏览/长按删除；P4 封皮 KEY 进列表，列表/阅读逐层返回。keybar 中槽恒为 4 点，P3 子页保持第 3 实心、P4 子页保持第 4 实心，覆盖层不显示页点。 |
| 音频链路 | `audio/`（audio_service / codecs/box_audio_codec / processors/afe_audio_processor / wake_words/afe_wake_word / opus_*） | ES8311(出)+ES7210(入) 24kHz、AEC 参考信号、esp-sr ~2.2（AFE/WakeNet/VAD）、Opus 16k 上行 / 24k 下行 |
| 协议层 | `protocols/websocket_protocol.cc` | NVS namespace "websocket"（url/token）读用；`version` 键仅作告警判据、不再决定协议版本——协议版本为固件常量 `kProtocolVersion = 1`（存储值非 0 且非 1 时告警并忽略）；hello 协商（features: aec?/mcp:true，audio_params opus/16k/60ms）；Opus 二进制帧按协议版本封装——现行 version=1，上行与下行均为不带二进制头的裸 Opus 帧；BinaryProtocol2 / 3 二进制头对应协议版本 2 / 3，现行固件不使用（契约 §四） |
| MCP 工具面 | `mcp_server.cc` | `kidpal/display` 工具说明与路由扩至 10 view；积分权威帧只更新 RAM 缓存并按 `restore` 决定是否接管前台——**`points_confirm` 例外：它是前台覆盖层演出帧（与提醒弹窗同族），不属 restore 数据更新，「只更新 RAM 缓存」那半句对它不适用，`data.restore` 键不得出现**；`home` 帧的可选键 `data.pet` 只填首页小伴的渲染缓存、任何情况下都不抢前台——状态帧在首页在屏时原地重绘小伴区、不在屏时等首页下次落屏再带出；成交演出帧由 front 排在一帧不带数据的 `home` 帧之后到达，所以演出时首页已经在屏，演出后回到状态表情；`story_text` 的可选键 `points_award` 在场时盖章画面才显示「积分 +N」，缺席不显示；删除账本分录经 §四 `kidpal_points_delete` 上行，分页经 `kidpal_points_page` 上行，扣分确认回执经 §四 `kidpal_points_confirm` 上行，均不走 MCP display 反向调用。 |
| 资产 | `assets.cc` + `display/art_assets.c` | assets 分区 mmap + art SPIFFS 分区（`/art` VFS，KAP1 1bpp 美术），失败降级占位矩形 |

会话语境映射单点仍由 application.cc 会话发起入口消费，但改由 `KP_PAGE_*` 符号与当前子页状态计算：HOME→`home`，SCHEDULE→`schedule`，POINTS 主页→`points_home`，POINTS 详细账本→`points_ledger`，STORY_COVER 封皮→`story_cover`，P4 故事列表→`story`。落地时把 `story_page.c:2285-2297` 的 `kidpal_story_ctx_source_page(int page)` 改为中性的 `kidpal_session_ctx_source_page(page, substate)`（可迁入中性模块），application.cc 单点同步传入两个维度；禁止只把 `case 2` 改成 `case 3`，也禁止以其它数字字面映射。未知或越界输入回退 `home` 并记日志，绝不能误回 `story`。`story` 只从 P4 故事列表产生记录语境，`points_*` 与 `story_cover` 均为普通问答语境，其中 points 由 front 注入账本摘要。P4 阅读、删除确认、整理过渡等需求未开放会话入口的状态不得发送 `kidpal_session_ctx`，不能借新映射额外开入口。

`TECH-261022-p3-record-session-state-churn` 与本批共享 keybar/story_page 文件，K5 必须在其后串行对账，本批不重复承接该条目的会话状态改造。

#### 5.1.2 服务端组件（server/）

| 组件 | 文件 | 职责与现状 |
|---|---|---|
| **front 网关** | `server/gateway/front/front_app.py`（+ `server/gateway/` 冻结模块） | 唯一公网入口：TLS 终结（uvicorn ssl，自签 20 年证书）、HTTP upgrade 层强制鉴权（accept 之前，失败 403）、路由（GET /healthz、POST /command、POST /adaptation/dryrun、WS）、**ws 双泵**（上行透传；下行截获 `kidpal_display_blocks` 侧通道帧 → 机械校验 → 逐块 mcp 帧下发设备）、**故事面**（上行泵拦截 `kidpal_session_ctx`/`kidpal_story_delete`/`kidpal_story_discard` 整条消费不下透引擎；`source_page=story` 切记录语境对话态（v1.65 取代「累积态」）；stt 帧喂累积缓冲（只回显、不逐句进对话）+ 卡壳计时器族（每句讲完起计时〔阈值权威 = requirements NFR-PERF-3〕、接着说重置、计时到或明示卡壳词命中触发引导 LLM 回合 + `kidpal_speak` 注入播报〔ADR-003 同型〕，返回空/收声抑制 = 本轮不播报仍计轮，连续 2 轮无回应自动收尾）+ 记录语境等价信号注入引擎侧抑制 LLM（ADR-013）；收尾检出 → 下发 `start_organizing` → 一次性忠实整理 → 归档 + 下发 `story_text(seq)`；`story_list` 三时点自推〔① WS 建连恢复推送（`data.restore` 标记、只填缓存不抢前台——requirements v1.63 赎回，additive 字段已随契约门落（2026-10-12 human 批准，随 261010-p3-storylist-cold-start-restore 同批原子落），沿革与语义权威 = §5.2 场景④）② 归档后 ③ 删除后〕（沿革：建连即推曾于 260928-story-connect-push-defer 摘除）；relay 收紧引擎侧 `story_*` 块；卡壳计时 sweep（取代 120s 超时 sweep；pending-stop 挂起等转写窗口保留〔261001-m4-k3-story-archive-order〕）+ 引导/整理一次性 LLM 回合发起（机械触发归网关、语义生成在脑——ADR-002 混合分层同型，ADR-013））、提醒轮询循环；**引导 / 整理一次性 LLM 回合携 `user=<device_id>` 落同一设备 session 键族**（2026-10-24 R7/OQ-4；§6.7 按内容归属：孩子原话照常参与记忆，包装指令与模型回复的残余见该节残余申报）；**课表摘要注入**（会话建立时把 `schedule.py` 派生的课表文本经内部通道注入引擎，供动态 context 块消费——§5.2 场景②）；**积分面**：front 校验语音薄意图并为每次逻辑命令建立稳定 `command_id`，调用 points.py 执行后按真实结果答复与推送；QQ 侧由 front 观察 points.py 状态 `revision` 变化并推送同一权威视图。WS 建连、QQ 写入、删除与目标切换的积分推送均为恢复性数据更新，只填缓存不抢前台；设备主动语音记账/扣分成功或短窗去重命中时例外，主动展示积分主页（扣分**确认后**跳积分本页展示新余额，与加分行为对齐；**取消与超时停留原页、不跳页**——requirements S-F6.3 AC4 末句两支落点）。front 不做第二份余额算法，所有成功/拒绝均以 points.py 回执为准。**扣分确认环（`261128-points-freeform-deduct`，ADR-022）**：front 截获 `deduct_points` 薄意图后**不立即执行**，而是① 建立唯一 `command_id` ② 按**本连接**持有 pending 扣分意图（command_id → {points, reason}）③ 依 points.py 只读状态算出扣后余额、以 self_push 下发契约 §1.3⑨ `points_confirm` 覆盖层帧，并同刻经既有 `kidpal_speak` 引擎腿注入确认提示语（ADR-003 音频链；提示语不由模型回复文本承载，避免「回复已说扣好啦、弹窗还没确认」两层打架）④ 消费契约 §四 `kidpal_points_confirm` 上行回执（只认 command_id 与决定，**设备不回传数值**）⑤ 按本连接权威校验 pending 在场且未超时，决定为确认才交 points.py 执行、推 `points_home` 并播报真实结果。**拒绝沿与超时沿必须注入语音、不得静默**：缺事由 / 超当前余额 / 畸形意图 / pending 超时四类各注入一句如实说明（数值取执行器结构化回执，front 只装配话术），且**一律不推 `points_home`**——不伪造一次没有发生的记账。pending 10 秒超时丢弃；**连接期 bootstrap 不恢复 pending 确认帧**（确认环只在发起它的那个语音回合内有效、跨连接不恢复，避免重连后弹出过期确认）；无腿 / 注入失败 = 降级留痕，绝不阻断拦截消费。**宠物面（`261213-electronic-pet`，ADR-023）**：① 截获 `buy_pet_item` 薄意图后复用同一确认环——按 points.py 商品目录取固定价格，交执行器只读预览依序判三道（商品能改善的状态是否已全满、冬眠中是否买玩具或洗澡、积分是否够），通过后建 pending（记录种类与商品 id）并下发带商品键的 `points_confirm`；任一判据不通过即拒绝，不建 pending、不推确认帧，注入一句如实的说明，不扣任何东西。② 设备确认回执到达后交 points.py 的购买入口，扣分分录与宠物状态在同一临界区、同一次原子写内生效。③ 成交后依次推送 `points_home`（restore，只填缓存）、一帧不带数据的 `home`（既有「回首页」语义）和带成交演出键的 `home` 数据帧——演出帧排在回首页之后，所以孩子无论从哪一页发起购买，都先回到首页、再看到小伴吃、玩或洗澡的演出；成交话术经 `kidpal_speak` 注入（与演出帧的气泡同源）。④ 故事归档成功后系统自动加 1 分：归档函数确认故事已落盘后调用执行器的讲故事加分入口，以故事 id 加前缀作 command_id，跳过短窗去重；加分失败不回滚已入册的故事，记 error 日志，凭幂等键可安全重放补发；`story_text` 帧只在这一次确有新增分录时携带 `points_award`。⑤ 宠物摘要注入：凡设备发起语音会话（任何页面）都把 points.py 现算的有界状态摘要经引擎腿的专用内部信号注入，每次成交后再注入一次，摘要只含状态、不含价格。⑥ 在既有每分钟巡检里加一步只读现算：首页小伴的表情或气泡与上次推送不同时重推一帧 `home` 状态帧（成交演出之后以成交后的状态为比较基准，不会立刻用状态帧盖掉演出）；连接期 bootstrap 发现宠物计时尚未初始化时调执行器初始化。初始化若没有成功，执行器的购买入口在下一次成交时先把缺席的时间戳补成当下再写入，不让缺席的时间戳长期被当作「当下」——那会让开心与干净恒为满。⑦ 购买分录的删除拒绝沿：设备在详细账本请求删除、执行器查到它是购买分录时，front 不写账，照常重推带恢复标记的积分主页帧与账本首页帧，并在账本帧上带拒绝标记（值为被拒的分录 id），设备据此在积分页的瞬时提示条上显示提示；语音会话里要求删除购买分录没有对应的动作，模型只能如实说明不能删。**生命周期锚（本批，ADR-019）**：连接期一次性六件（story_list restore 推 / points_home 推 / alert 腿登记 / 会话腿登记 / schedule 摘要注入 / schedule 推）保持绑连接——它们是恢复性 bootstrap，每连接一次正是本批收益（bootstrap burst 从「每次会话收尾重建时付」降为「每连接一次」）；连接级 teardown 三件（腿双摘除 + `acc.cancel(reason="ws_disconnect")`）降为兜底。新增**每语音会话收尾**职责，触发源 = 旁路消费的 `listen stop`（既有缝，`pump_client_to_upstream` 内、转发不变），处置**按累积器路由态分层**：`chat` → 无动作（本连接记录语境标记为假时不注入任何帧）；`accumulate` 且 accum 非空 → 既有三式收尾单源 `_story_finish_session` 接管，本收尾不得再动该会话（释放由整理回合完成后的既有三个 `_release_record_context` 调用点承载，261022 语义零改动）；**`pending_stop` → 受保护态，禁止当刻 cancel 与当刻释放**，交既有 10 秒巡检（`PENDING_STOP_SECONDS`），且该巡检的 pending 分支须补 `_release_record_context`（今天只 `release_pending` + 日志、不解除引擎抑制；旧模型靠随后断连兜底，通道常驻后兜底消失 = 该连接后续问答永久哑火）；`accumulate` 且本帧未被归档路径消费（结构上不可达，防御性）→ 不 cancel，留既有卡壳引导/自动收尾 sweep（2 轮无回应 → 归档、不丢弃）。原「残余累积态取消」动作**撤销**。`kidpal_session_ctx` 边沿完整化改为**分态处置**：离开 `story` 且本连接记录语境标记为真时，`pending_stop` 不动作（保护在途转写，交 10 秒巡检）、`accumulate` 走 `cancel(reason="session_end_stale")` + 释放（= 常驻时代的 cancel-on-disconnect 同族兜底，沿 human 2026-10-21 裁定口径，不发明「弃录自动归档」新语义）、`chat` 但标记仍为真只释放。accepted residual = 空累积结束后 ≤10 秒的引擎抑制窗（不得用提前释放消除——会复发 261022 孤儿幻听缺陷；见 §8.1 风险 18 与 §6 留根）。 |
| 鉴权 | `gateway/auth.py` | `authorize` 纯函数 + `secrets.compare_digest` 常时比较 + `TOKEN_MIN_CHARS=22`；token 来自 env，未设 = 拒绝服务，无 validation-mode 后门 |
| display 校验 | `gateway/display_schema.py` | 10 view 白名单 + 积分 shape floor + 来源门禁（`261213-electronic-pet` 零新增 view：`buy_pet_item` 进网关决定类、relay 与 self_push 双路径恒拒；`points_confirm` 的形状校验增认一个可选商品键；`home` 的 `data.pet`、`story_text` 的 `points_award` 与 `points_ledger` 的 `delete_refused` 只有 front 自推可带，引擎来源携带即拒转）。points_home/points_ledger 的完整载荷仅 front 自推可下发；引擎 display 流只能携带 `{}` 导航薄载荷。`add_points` / `deduct_points` 由 front 截获执行，引擎来源的同名列举不进入设备控制路由；front 自推的权威 points 帧走既有 self_push 通路。`points_confirm` 的完整帧同样**仅 front 自推可下发、引擎侧来源恒拒转**（它是 front 依 points.py 只读状态装配的覆盖层演出帧，模型不得生成其任何字段）。`redeem_points` 已随 `261128-points-freeform-deduct` 退役、不再是网关决定类成员；front 对其保留一个版本的显式拒绝 + 语音说明（不静默、不当 deduct 执行），引擎来源同名 action 恒拒。 |
| mcp relay | `gateway/mcp_relay.py` | display/提醒统一 JSON-RPC `tools/call`（kidpal/display、kidpal/alert）；数字 id（时间戳+单调序号）；渲染回执消费 |
| 兜底 | `gateway/fallback.py` | 4s 安抚定时器、错误兜底文案、V32 截断 |
| provider 适配 | `gateway/provider.py` | OpenClaw/ASR/TTS 配置承载；`FEATURE_STREAMING_FORBIDS_MAX_TOKENS=true`（决策 18 硬约束） |
| 课表解析 | `gateway/schedule.py` | B1 三区块 MD 纯解析（`parse_schedule_md`/`items_for_date`/`group_upcoming` 分组）——**唯一解析器**，openclaw-patch 复用不自建第二套 |
| 故事归档 | `gateway/story.py` | `archive_story` 落盘 `<stories_dir>/<id>.md`（哨兵头 + kidpal-id/date/title）+ 持久流水号账本 `.seq.json`（`seq=max+1`、只增不减）；`list_stories` = 最新 ≤16 条窗口 + `total` 全量现存篇数；`story_text` = 三键 + 可选 `seq`（additive）；`delete_story` 硬删（哨兵头校验 + 越权/穿越拒绝 + 审计）；`is_finish_phrase` 收尾词检测 + 明示卡壳词表检测（同构子串扫描，词表 = 实现期可调常量）+ `StoryAccumulator` 卡壳计时与引导轮次纯决策（每句活动时刻重置计时、计时到 = 引导触发、连续 2 轮无回应 = 自动收尾、被抑制/返回空轮照常计轮——取代 `timed_out_sessions` 120s 纯静默决策；pending-stop 挂起窗口保留）+ 忠实整理输入装配（只取孩子的话；引导语与问答滤除） |
| 提醒投递 | `gateway/reminders.py` | AlertDispatcher：每分钟轮询 pending.json → 到点推送 → 60s 超时重推 ×3 → 过期作废；`MAX_PENDING=64/MAX_TRACKED=256` |
| **积分账本与目标配置** | `server/gateway/points.py` | 唯一确定性 writer。以进程间锁串行执行命令，在同一临界区内读取最新状态、校验、重算、原子替换并保存命令回执；余额与每条分录的变动前后余额全部由剩余分录派生。设备语音经 front API、QQ 经同模块 CLI 进入，两个入口共享全部不变量，不各写一套。预置目标分值的「代码内出厂种子 + state 内覆盖」合并单源也在本模块：目标列举、激活目标解析与权威载荷生产共用同一合并结果，front、QQ skill 与板侧问答等消费方只消费合并后的有效分值，不得各自硬编一份预置默认分值（ADR-020）。扣分护栏（单笔 ≤ 当前余额、事由必填、分值为正整数）是执行器单源校验，通道侧不得重复实现或预判；**拒绝以结构化回执返回（reason code + 可播报数值：当前余额 / 还差多少），不返回裸异常字符串**——数值只能由执行器产生，front 只做话术装配、不另算余额，模型不得生成任何权威值（ADR-021）。**宠物面（`261213-electronic-pet`，ADR-023）**：五件商品（id、展示名与固定价格）的目录与宠物状态（上次喂食、玩、洗澡三个时间戳，以及自上次洗澡以来的玩耍次数）同住积分状态文件的可选键、同归本模块单 writer。三项状态的高低在读取时按时间戳现算，文件里不存派生值，也没有后台任务推进下降；冬眠期间开心与干净两项冻结（每件商品对时间基准的改写、冻结与唤醒的换算约定见 §5.4）。购买入口在同一临界区内复核判据、追加负向分录、更新宠物状态并保存命令回执，一次原子替换——不存在「扣了分、小伴没吃到」的中间态；它在传输幂等检查之后跳过短窗语义去重，防重复扣钱靠确认环与各自的 command_id（小伴无聊时连买两次牛奶，第二笔必须照常成交）；既有加分与扣分函数的去重路径不动。讲故事的加 1 分走本模块的专用入口，以故事 id 加前缀作 command_id，同样在传输幂等之后跳过短窗去重（豁免面只开给购买与故事加分两个入口，语音记账不得使用）。**购买分录不允许删除**（human 2026-12-14 裁定，变更记录 oq-12）：购买入口在同一次原子写内把新分录的 id 登记进宠物状态的购买分录登记表；删除入口在临界区内先查登记表，命中即拒绝且零写入，返回与「分录不存在」相同形状的不生效回执，并多一个拒绝标记（`undeletable`，值为 `pet_purchase`），好让 QQ skill 把「不能删」与「已经不在了」分开如实说明；每次购买写入时顺手丢掉登记表里已不在账本中的 id。分录本身仍是六键冻结形状，不加第七个键。**落盘注意**：现行落盘函数只写固定的几个顶层键，`pet` 必须同时加进读取与落盘的键白名单，否则任何一次普通写入都会把它悄悄丢掉——列为云端实现包的验收断言。 |
| **QQ 积分 skill** | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` | main agent 把家长自然语言整理成一次性可判命令后只调 points.py CLI，使用真实执行结果回复；不得直接编辑 `/opt/kidpal/points/`，不得写 schedule.md 或 workspace-kidpal 数据，不调用 `ask_user`。歧义命令用普通 QQ 文本报错并给可重述格式，删除以稳定记录 id 或最近列表序号定位。扣分经 `deduct` 子命令进同一执行器、同一护栏（单笔 ≤ 当前余额、事由必填），**QQ 侧不走确认环**——家长消息本身即确认，且 requirements S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」是硬约束；拒绝以普通 QQ 文本一次性报错、不追问。目标配置三子命令（新增 / 切换 / 删除）与改预置分值子命令职责不变（ADR-020）。**宠物商品不专门处理（`261213-electronic-pet`）**：不新增宠物命令；家长在 QQ 里说「给小伴买罐头，扣 5 分」时按普通扣分规则落账、小伴状态不变（human 2026-12-13 裁「不用做这个功能」）。这在结构上天然成立——宠物状态只经设备确认环的购买入口改变，QQ 的 `deduct` 子命令直通扣分入口，触不到宠物状态。唯一的关联在删除：购买分录不允许删除，QQ 的删除子命令被拒时，skill 按执行器回执里的拒绝标记如实说明「买东西的记录不能删哦」，不说「已经不在了」，也不说「已删除」。 |
| **引擎部署副本补丁** | `server/deploy/engine-patch/`（connection.py 0.9.6 改 + kidpal_display_strip.py） | 官方镜像不动、bind-mount 原位覆盖容器内 `core/` 两文件：fence 状态机三态（normal/tag/fence，未闭合 fence 裸载荷进 blocks 绝不进 TTS「宁默不念 JSON」）；单一剥离点（TTS 流与全文共享状态机）；对话历史存剥离前原文；`kidpal_speak` 指令认领 → 复用引擎既有音频链出音（ADR-003）；**启动标记行 `kidpal display-strip patch active` = 补丁在位的运行时标记**（部署面另有 `engine_patch_check.py` 机械核验并接入告警闸，§5.3.3）；**动态 context 装配**（本回合时间 / 日期 + front 注入的课表摘要拼入每轮动态块，缓存边界之下、不含静态纪律；`261213-electronic-pet` 增设一个宠物摘要占位和与之配对的内部消息——沿积分摘要同款的填充缝，由 front 注入，不借课表或积分摘要承载别的语义，ADR-019） |
| **OpenClaw 侧补丁** | `server/deploy/openclaw-patch/` | 提醒生产侧混合分层（ADR-002）：`reminder_schedule_lib.py` 确定性脚本（三档算术 20:30/07:45/前 15min + 幂等 id 确定性散列 ≤40 字符 + `pending.json` 原子写 + 坏输入降级）；语义判断 = agent 回合产 `semantic.json`（缺/坏降级机械兜底文案）；`char_stroke_lib.py` + `warm_char_cache.py`（9574 字缓存）；`make_openclaw_patch.py`（OpenClaw dist hold-and-replace 补丁，drift-guard） |
| **记忆子系统（Honcho 自托管侧车）** | `server/deploy/honcho/**`（compose + 配置 + apply/rollback + 健康检查） | peer / session / message 存储、deriver 抽 observation、representation 生成、`before_prompt_build` 画像注入；五容器全部绑定 127.0.0.1（api 18100）；写入范围与残余见 §6.7；与引擎 / OpenClaw 同机共生、数据本机不出网 |
| OpenClaw 本体 | ECS 部署（2026.8.1） | 完整 agent（意图/多轮/工具/QQ 录入）；**对话历史 = 服务端持久会话**（按 `user` 标识，ADR-015）；**记忆画像经 Honcho 插件**（§6.7）；**静态语义承载 = workspace `AGENTS.md`**（§5.5.5）；原生 cron（提醒 15min 重算 + 录入即时触发） |
| shim（已退役） | `server/shim.py` | HTTP 四端点台阶，头部 ARCHIVED（2026-09-05 退役）；`kidpal-shim.service` 为历史单，ECS 侧停服 + 8080 安全组关闭待清【遗留待办】 |

#### 5.1.3 组件依赖方向

设备协议层 ⇄ front（唯一对外面）；front → 引擎（明文 ws；服务端内部注入：`kidpal_speak` / 记录语境等价信号 / 课表摘要）→ OpenClaw（OpenAI 兼容；每轮 `user` 标识 + 本回合 + 动态 context 块）；front ↔ 提醒交接目录（pending.json/semantic.json）；openclaw-patch 脚本 ← 复用 gateway/schedule.py 解析器（单源）；设备渲染层 ← MCP 工具面注入（view 路由单向）；front / QQ skill（kidpal-points-write）→ points.py（同一确定性执行器）→ /opt/kidpal/points/state.json 单向依赖，OpenClaw 主 agent 不直接持有状态写路径。

### 5.2 运行视图（关键场景端到端）

> ← 收编自旧 §2.6 一条扩为五条。证据状态（缺口详见 §8.1）：① 开机常显 live 实证；② 语音问答 live 全通；③ 查字 live 已复验恢复（2026-09-15 真机实证——板端两缺陷定位见 §8 风险债 5）；④ 记录归档 host 验收过、live 面部分在办；⑤ 提醒 live L3 投递绿、L4 渲染回执留红。

**① 开机与常显**：上电 → WiFi（NVS 凭据 / 配网）→ WS 建连（front TLS + 鉴权）→ hello 协商 → 常显 P1 首页。「接下来」刷新三触发 = WS 连接建立 + 每日 0:00 跨天 + 新建日程后即时推（决策 26；producer = QQ 录入路径 OpenClaw 自改写即时重算+推送，直改 MD 靠连接/跨天兜底）。P2 周网格缓存恢复 = 三触发（与「接下来」同源同机）的附带推送：WS 建连、每日 0:00 跨天与录入 marker 时，front 在推「接下来」后附带重推周网格**恢复性载荷**（契约 §1.3② `data.restore: true` 语义：设备只填 RAM 网格缓存、不接管前台，P2 在屏时仅重绘本页）。决策 26 三触发表述只覆盖 upcoming，网格恢复面由 ADR-005 补齐；语音「帮我显示课表」意图薄载荷展开仍为主动展示、无条件接管前台（M3-K3 冻结行为）。断网或推送未达期间翻到 P2 = 友好空态（决策 24 离线边界不变，网格缓存属 RAM 渲染缓冲、§5.4 板端状态行）。WS 建连恢复推送的触发频率自本批起从「每次会话收尾重建」降为「每连接一次」（本批，ADR-019）。

**② 语音问答**：KEY 单击或喊「你好，小智」→ hello → Opus 16k 帧流式上行 → 引擎 VAD 切句 → 云 ASR → `stt` 消息回发（聆听态逐句回显）→ OpenClaw（服务端持久会话：请求携 user=<device_id>、只发本回合，见 ADR-015）流式回复 → 引擎 TTS delta 流上 **fence 剥离状态机**：闭块瞬间同步发侧通道帧；正文送 TTS → Opus 24k 下行播报；front 截获侧通道帧 → `display_schema` 校验 → 逐块 mcp `kidpal/display` 下发 → 设备渲染。播报中 KEY 单击 = 停播 + `abort` 云端取消生成（Phase 1 唯一打断手段）。

**会话结束（本批，ADR-019）**：三通道——① 60 秒无语音超时（设备主循环 tick producer）② 云端结束意图（模型告别回合产 `control/end_session` 薄意图 → front 从引擎 display 流截获 → 以 self_push 机械自推单源恰一帧下发设备；relay 直转路径恒拒，防伪造/注入）③ 再按 KEY——统一收口到设备「语音会话生命周期收口」处理器：上行 `listen stop` → front 每语音会话收尾（**按累积器路由态分层释放**；`pending_stop` 受保护、交 10 秒巡检释放，不在 stop 当刻取消——保录音态 KEY 收尾的归档不丢，S-F2.2 AC4 v1.65）→ 设备 Idle、前台按 OQ3=c 回落 → **WS 通道保持常驻**，下一次按键/唤醒走温通道（零 TLS 重连、零 bootstrap burst）。

**动态 context 装配（`261022-device-memory-prompt-overhaul`）**：引擎每轮发往 OpenClaw 的系统侧内容分两层——静态语义在 workspace `AGENTS.md`（缓存边界之上，§5.5.5）、动态 context 块在缓存边界之下；动态块含本回合时间 / 日期与 front 经内部注入通道提供的**课表摘要**（front `schedule.py` 唯一解析器派生，会话建立时注入；引擎不解析 MD、不建第二解析器——契约 §1.5 单源红线）。课表回合因此无需工具调用即可作答；摘要窗口外日期仍走读文件或诚实说查不到。同一动态块还承载 front 注入的**积分摘要**（仅积分语境，注入时机与填充缝见 §5.1.2 与 §5.5.5）与 `261213-electronic-pet` 新增的**宠物摘要**（凡设备发起的会话都注入，ADR-023）；两者的占位、填充缝与注入时机以 §5.5.5 为单源，本段只登记它们同属动态块。

**③ 查字**：同 ② 前半；OpenClaw 判查字意图 → `char_stroke_lib` 从 9574 字 `char_cache.json` hold-and-replace 组 D3 笔顺 JSON（逐笔念笔名 = OpenClaw 回复文本自由承载，requirements v1.55 恢复——2026-09-15 真机实证「勇」9 笔笔名几何对照零错误，试点期持续核错误率；若走权威笔名数据源需 D3 契约扩展，届时契约门）→ `view=char` 覆盖窗（驻留到按键或 5 分钟无操作；**弹窗即静态显示整字、笔顺演示由 KEY 短按起播（再按 = 重播）**、长按关窗；BOOT 关窗回原页不翻页；播完会话即结束不回聆听态——requirements v1.36/v1.37/v1.43/v1.59 口径）。2026-09-15 真机复验：全链恢复可跑（语音应答→窗开 ~21.6s，5 秒档优化归 Phase 1）；板端两缺陷定位 = LVGL 任务栈溢出（已验证修复方向）+ SVG 解析器缺 C 命令（见 §8 风险债 5）。

**④ 记录归档**（对话式引导记录——requirements v1.65 / `261019-p3-record-dialogue-guide` 重写，取代旧「累积转写」链路；决策本体 = ADR-013）：触发词（「我要讲故事」/「帮我记下来」）或 P3 会话上下文信号（设备告知「会话发起自 P3」，网关会话建立即切**记录语境对话态**——requirements v1.65 取代 v1.32「累积态」；信号载体 = 契约 §四 `kidpal_session_ctx`——**front 上行泵整条拦截消费、无论取值、引擎不感知本消息**，TLS 之后不下透）→ 聆听产逐句 stt（D3-甲聆听形态，manual 模式作废——manual 模式 ASR 在 listen stop 才触发、录音期间产不出 stt，收尾词前置检测与卡壳引导物理不可能，261001 q8 真机复核）+ front 旁路累积（stt 帧喂入会话记录缓冲、右区回显照旧，AI 不逐句回复）+ **引擎侧抑制 LLM**（261001 Package B 定形：记录语境期间引擎不对 stt 跑 LLM 回合——human 261001 触点①裁读法乙「全程无 LLM 回合」；front 截不住引擎→OpenClaw 的 loopback 直达调用，抑制必须在引擎侧：front 经既有内部注入通道向引擎注入等价记录语境信号〔ADR-003 `kidpal_speak` 同型先例、引擎补丁认领〕使引擎侧跳过 LLM 派发；front↔引擎为服务端内部链路、信号形状不入契约）→ **卡壳轻引导**（每句讲完起卡壳计时——阈值权威 = requirements NFR-PERF-3〔待定、真机调优后立项拍数〕；孩子接着说即重置；计时到或明示卡壳词命中——检出器 = 关键词表子串扫描、`is_finish_phrase` 同构——→ front 把目前累积的孩子的话发一次性引导 LLM 回合〔引导指令：只基于已讲内容提问、不提供情节选项、不代编情节；**可返回空 = 本轮不引导但轮次照计**——孩子说「别说话听我讲」的收声抑制同此形态，收声不停摆〕→ 轻引导一句 → `kidpal_speak` 注入播报〔ADR-003 既有音频链〕→ 继续聆听；设备停留记录屏不跳页、引导播报中 KEY 短按 = 打断引导继续聆听）→ **收尾三式**（front 机械扫描 stt 文本命中收尾词「我说完了/讲完啦/说完了」（「说完了」v1.66 并入，与 requirements v1.66 同批）/ 再按 KEY（listen-stop）/ **连续 2 轮引导无回应自动收尾**〔取代 120s 无语音超时 sweep；轮次含被抑制与返回空的不播报轮——收声不停摆〕；三式皆走正常归档、不丢弃）→ 下发 `start_organizing`（契约 §1.4 新增控制动作：设备切整理过渡演出、整理中 KEY/BOOT 均不响应；三式统一下发、重复幂等）→ **忠实整理**（全程孩子的话一次性发 LLM〔忠实整理指令：只用孩子原话与事实，去口水词、断句、分段、起标题〔≤12 字口径不变、随整合同一回合产出〕，不换表达、不补情节；引导语、孩子中途提问与 AI 回答滤除不进素材〕；KEY 路径沿 pending-stop 挂起窗口等迟到转写〔261001-m4-k3-story-archive-order 既有机制保留〕）→ `story.py` 归档（**持久流水号账本 `<stories_dir>/.seq.json`** 分配 `seq=max+1`、只增不减——同 id 重写不变、删除不回退、重启存活、账本缺失/损坏重建不回退 + 告警）→ `story_text`（**携带 `data.seq`**）下发渲染（离整理过渡态）+ 盖章演出（N = 入册流水号只增不减）。引导/整理指令载体 = **front 侧版本化 prompt 制品**（独立一次性 LLM 回合、不走 OpenClaw 主 agent 共享 system prompt——**不触 §5.5.5**；接线不变式沿 ADR-001 三面相等，制品随实现包落）；整理/引导链路失败 = **当轮素材不归档**（孩子已讲内容不写成故事、不分配 seq——丢稿口径显式化；失败态素材保全取舍设计稿与 v1.65 均未覆盖，归 §6 留根、不发明新需求语义）+ §6.3 固定安抚句 + text 视图结束当轮（自然离整理过渡态）。卡壳引导与忠实整理 = front 承载计时/计数/触发与指令装配（机械层）+ 脑侧一次性 LLM 回合生成（语义层）——ADR-002 混合分层同型，§2.4 原则 3 注记。**讲故事的积分（`261213-electronic-pet`，ADR-023）**：归档函数确认故事已落盘后，front 调用 points.py 的讲故事加分入口写入「+1，讲了个故事」——以故事 id 加前缀作 command_id、豁免语音记账的短窗去重，十分钟内先后入册两篇各加各的；同一天被起了相同标题的后一篇覆盖前一篇，按实际保存下来的故事计、一篇加 1 分，覆盖重存不重复加。加分与归档不是同一笔原子写：加分失败不回滚已入册的故事（故事入册是事实），记 error 日志，凭幂等键可安全重放补发；盖章演出只在这一次确有新增分录时显示「积分 +1」（`story_text` 的可选键 `points_award` 承载）。**story_list = P4 模块共享数据帧**。front 的所有后台恢复/对账推送（含 WS 建连、记录语境建立、归档成功后和删除执行后）均以 `data.restore:true` 推送，只更新封皮与列表共用的 RAM 缓存、不接管前台；封皮与列表都以 `total` 渲染现存篇数，不另造故事计数源。孩子明确说「打开故事」时，OpenClaw 只发 `story_list` 空 data 导航薄载荷，front 展开完整载荷且不带 restore，设备据此进入 P4 封皮而非跳过封皮进列表。归档后的盖章与返回列表由 story_text/本地模块状态承接，不再靠 story_list 主动抢前台。`items` 仍是最新 ≤16 条窗口，`total` 仍是全量现存篇数；窗口外旧条目的既有边界不因本批扩张。front 原“relay 收紧 story_* 块”句相应收窄：story_list 仅空 data 导航薄载荷可由 front 截获展开，非空 story_list 与任意 story_text 的引擎来源仍拒转。推送触发属行为策略（不进契约）；**引擎侧来源的 `story_*` display 块经 front relay 收紧降级**（story 数据单源 = front 机械推送）。**丢弃** = 取消链显式化（2026-10-21，`261021-p3-record-cancel-lifecycle`）：记录会话中按 BOOT 丢弃（requirements S-F2.2 AC4「取消、已录内容丢弃退回列表——不设重录恢复」）→ 设备于发出本会话 `listen stop` 结束信号前同连接先行发送契约 §四 `kidpal_story_discard`（端→网关单向；网关按本连接 session_id 权威取消、不信载荷值；同一 TCP 有序，front 先消费 discard 再消费 stop，故已丢弃素材不被 `listen stop` 复活成归档）→ front 取消该记录会话（累积缓冲销毁、素材不入册、不触发归档与 `story_list` 重推、在途引导/整理产出丢弃，幂等 + 审计日志）；断连隐式取消（cancel-on-disconnect）维持为兜底通道（human 2026-10-21 裁维持，spine q2）。**删除** = 契约 §四 `kidpal_story_delete`（端→网关单向）→ front `story.py::delete_story` **硬删** MD（哨兵头校验 + 路径穿越/无哨兵头拒绝 + 审计日志留痕）→ 重推 `story_list` 对账（`total` −1 可见 = 隐式 ack 载体；seq 不回退）。误判兜底见 §10 决策 25 取代注记与 requirements v1.47/v1.49 修订；「刚才那段是故事」挽回口径在记录语境对话态内不再需要（闲聊语境、其他页保留——requirements v1.65 S-F2.2 补充规则）。

**⑤ 提醒推送**：OpenClaw cron 每 15 分钟跑 `reminder_schedule_lib.py` 重算三档（QQ 录入后即时再跑）→ `pending.json` 原子写 → front 每分钟轮询 → AlertDispatcher 到点推送 `mcp kidpal/alert`（载荷带 speech 字段）→ 设备四态入队 → 渲染即回执（出队依据；同 id 接收即入集去重）→ 语音出音 = front 注入 `{"type":"kidpal_speak"}` → 引擎认领转调既有 `speak_txt`（edge-tts + Opus 下行链，ADR-003；不自建合成/不注入二进制音频帧）。超时 60s 重推 ×3，过期作废；录音态期间提醒排队延后（requirements v1.46）。

**⑥ 积分记账、查账与更正**：
A. 设备语音：设备在积分主页/详细账本发起会话时先送 `kidpal_session_ctx`（points_home / points_ledger，详细账本可带 selected_id）→ front 从 points.py 取当前余额、激活目标与被选分录，经既有内部注入通道形成有界账本摘要 → ASR/OpenClaw 只产 add_points / deduct_points 薄意图（模型不产 target id、不产负 delta、**不产 `points_confirm` 的任何字段**）→ front 校验并生成稳定 command_id，此后**分两支**。**加分支**：front 直接交 points.py 串行执行 → 按真实回执播报结果并推送 points_home；成功或短窗去重命中时该主动语音路径展示 P3 积分主页。**扣分支（确认环，`261128-points-freeform-deduct`，ADR-022）**：front **不立即执行**——① 按本连接持有 pending 扣分意图（command_id → {points, reason}）② 依 points.py 只读状态算出扣后余额 ③ 以 self_push 同刻下发契约 §1.3⑨ `points_confirm` 覆盖层帧与确认提示语的 `kidpal_speak` 注入（ADR-003 音频链；提示语不由模型回复文本承载，避免「回复已说扣好啦、弹窗还没确认」两层打架）④ 设备整屏覆盖弹窗压在孩子**当前所在页**之上（不先跳页），KEY 短按 = 确认 / BOOT 任一手势 = 取消 / 10 秒无操作 = 静默取消 / 其余手势不响应，覆盖层内页点消失、BOOT 不翻页 ⑤ 设备上行契约 §四 `kidpal_points_confirm`（**只回传 command_id 与决定、不回传数值**）⑥ front 按本连接权威校验 pending 在场且未超时：确认 = 交 points.py 执行 + 推 points_home + 播报真实结果 + 设备跳积分本页；取消或超时 = 不落账、不跳页、注入一句轻回应。**拒绝与超时沿一律可见**：缺事由 / 超当前余额 / 畸形意图 / pending 超时四类各注入一句如实说明（数值取执行器结构化回执，front 只装配话术、不另算余额），且**一律不推 points_home**——不伪造一次没有发生的记账。确认 / 取消 / 超时后覆盖层关闭，语音轮按既有会话结束规则**回落原页**，不得强行恢复播报态、更不得回落首页。不完整句不产动作、只走普通对话。
B. QQ：main agent 经 kidpal-points-write 把每条家长消息整理为一次性可判命令并调 points.py CLI → 同一执行器返回成功或普通文本可转述的错误 → front 发现 revision 变化后推送 points_home（以及删除时的 points_ledger 首页）restore 载荷。设备在其他页不抢前台，积分页在屏时原地刷新。任何路径不得调用 ask_user。扣分命令（`deduct`）走同一执行器与同一护栏（单笔 ≤ 当前余额、事由必填），**QQ 侧不走确认环**——家长消息本身即确认，且 S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」是硬约束；拒绝以普通 QQ 文本一次性报错、不追问。
C. 冷启动与完整账本：WS 建连时 front 推送 points_home 和 points_ledger 首页 restore 载荷。KEY 双击或「打开详细账本」时设备发 kidpal_points_page 首页请求，front 回首页帧并进入 P3 详细账本；后续翻屏发 next_cursor，front 以 keyset 游标回下一页 restore 载荷。revision 不一致或游标失效时回最新首页并令设备清空旧分页缓存，不静默拼接不同版本。连接期 bootstrap 的恢复推送**不含 pending 扣分确认帧**——确认环只在发起它的那个语音回合内有效、跨连接不恢复，避免重连后弹出过期确认（孩子早已不在那个语境里）；断连即丢弃 pending，不落账、不补发。
D. 删除：设备整屏确认后发送 kidpal_points_delete(id) → points.py 删除该分录、重算全部余额与变动前后余额 → front 重推 points_home 与 points_ledger 首页 restore 对账。重复/已不存在 id 幂等 no-op 仍重推；非法 id 拒绝并审计。QQ 删除走同一执行器。
宠物购买分录不可删除（`261213-electronic-pet`，human 2026-12-14 裁定）：删除入口查到目标是购买分录即拒绝、零写入，front 照常重推对账并在账本帧上带拒绝标记，设备在积分页的瞬时提示条上显示固定提示；QQ 与积分页语音会话同口径（机制见 §5.4 宠物状态段，契约 §四 `kidpal_points_delete`）。
E. 目标配置：QQ 新增/切换/删除自定义目标与修改预置目标分值均走 points.py。预置场景不可删，激活中的自定义目标不可删，必须先切换；自定义分值只接受 5–200 正整数，预置分值改值同一把尺（5–200 正整数，bool / float / 字符串一律拒）且**只改分值**——名称、场景美术与预置数量固定不变、预置项仍不可删；改值命令**只接受预置目标 id**，对自定义目标 id 与未知 id 一律语义拒绝（自定义目标的分值不在可改面内，要改须先删除再新增，激活中的还要先切换）；执行器只认目标 id，奖励名到 id 的解析由 QQ skill 先读只读列举取得，执行器不做模糊匹配、不按名称猜目标。切目标只改激活配置，不自动产生兑换分录，历史兑换名目保持原快照；改预置分值同样**零分录、不改余额**，只 bump revision，由 front 既有 revision 观察缝推 points_home 恢复帧（restore 语义：只填缓存不抢前台）——激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021），非激活项改值只体现为 revision 变化、设备端画面不变。改值与既有目标命令同族幂等：同一 command_id 重放返回首次结果、不重复 bump revision；新分值与当前生效分值相同 = 幂等 no-op（不写盘、不 bump revision、回执如实标未变更），与「删除已不存在 id 回执 deleted=false」「短窗去重回执 duplicate=true」同属诚实 no-op 回执族，不得为了让家长「看到成功」而伪造一次写入。
F. 宠物购买与宠物状态（`261213-electronic-pet`，ADR-023）：孩子说「给小伴买条小鱼干」→ OpenClaw 只产薄意图 `control/buy_pet_item {item}`（商品 id 取五件闭集之一，不带价格、不带事由；购买不映射为普通扣分）→ front 从 points.py 商品目录取固定价格，交执行器只读预览依序判三道——商品能改善的状态是否已全满、冬眠中是否买玩具或洗澡、积分是否够；任一不通过即拒绝：不建 pending、不推确认帧，注入一句如实的说明，不扣积分、不改宠物状态 → 通过则沿用扣分确认环：建 pending（记录种类与商品 id），下发带商品键的 `points_confirm`（显示商品名、价格与买完剩余），并同刻注入确认提示语 → 设备 KEY 短按确认，上行 `kidpal_points_confirm` → front 交 points.py 购买入口，扣分分录与宠物状态在同一临界区、同一次原子写内生效，账本多一条「给小伴买<商品名>」的负向分录 → 成交后推 `points_home`（restore，只填缓存）、一帧不带数据的 `home`（回到首页）和带成交演出键的 `home` 数据帧，页面停在首页，小伴演吃、玩或洗澡的表情并说一句话，再回到当下状态的表情；取消与超时两沿与扣分确认相同（不落账、不改状态、一句轻回应）。宠物状态按时间戳在读取时现算，首页小伴的表情由 front 在既有每分钟巡检里只读现算、与上次推送不同时重推 `home` 状态帧，连接期 bootstrap 的首页推送同帧携带；孩子问「小伴你饿不饿」时，模型依据动态 context 里的宠物摘要如实回答。QQ 家长通道不为宠物商品做专门处理（§5.1.2 QQ skill 行）。在详细账本里选中一条购买分录请求删除时被拒绝：账本、余额与宠物状态都不变，设备在积分页的瞬时提示条上显示需求规定的固定提示「买东西的记录不能删哦」。
断网或云端不可达时设备写操作给可见失败且不本地排队；QQ 消息无法到达云端时同样失败，不由模型假报成功。句式不完整不执行；扣分超过当前余额、缺事由或分值非正整数时拒绝且不写账，且**拒绝必须对孩子可见**——front 依执行器结构化回执注入一句如实说明（含真实数值），绝不静默返回，也绝不推送 points_home 伪造一次没有发生的记账；同一 `command_id` 重放返回首次结果、不新增分录；短窗语义去重命中不新增分录但按 S-F6.3 AC5 回应并跳积分页；持久化失败不得推送“成功”视图。QQ 歧义只普通报错，绝不挂起等多轮澄清。

### 5.3 部署视图（跑在哪、怎么运维）

> ← 收编自旧 §1.1/§1.2 + server/deploy/README 与 260903-gateway-directionB / 260911-ecs-deploy-convergence 实证。

#### 5.3.1 设备节点（ESP32-S3-RLCD-4.2 硬件）

| 模块 | 型号/配置 | 说明 |
|---|---|---|
| 主控 | ESP32-S3-WROOM-1-N16R8（双核 240MHz） | Wi-Fi + BLE5，16MB Flash + 8MB PSRAM |
| 屏幕 | 4.2" RLCD 反射式，300×400 竖版（固件按 400×300 横用），1bpp | SPI 接口；无背光靠环境光；一帧 15KB；驱动 IC 口径 ST7305（官方 Demo 文档；固件为 custom 初始化序列、未硬编码型号），支持局部窗口更新 |
| 按键 ×3 | KEY=GPIO18、BOOT=GPIO0、PWR=硬件电源键 | KEY/BOOT 已接线（multi_button 三手势）；PWR 长按关机/单击开机、固件不可读 |
| 音频 | ES8311 codec（出）+ ES7210 ADC 双麦阵列（入） | AEC 用播放信号做参考；MX1.25 扬声器接口 |
| RTC | PCF85063（I2C）+ 独立备用电池座 | 备用电池座**仅支持 PH1.0 可充电电池**（不可装纽扣锂原电池） |
| 传感器 | SHTC3 温湿度（I2C） | 仅本地直读上首页（云端记录不做） |
| 存储 | 16MB Flash 分区（assets/art 分区）+ Micro SD 槽 | **SD 槽固件已接入**（SDMMC 1-bit 挂载 `/sdcard`，能力就绪 2026-10-16，261016-sd-card-mount；**story 正文可本地缓存 = 决策 24 的窄例外**〔261016-p3-story-body-sd-cache，2026-10-17，只读镜像、见 §6.2〕；**设备诊断日志可落 SD**（常开 + 有界轮转、目录总量 16MB 封顶、可删除，261018-sd-log-persist，见 §6.6）；提醒 / 课表 / 业务日志等其余业务数据仍不落板——原枚举的「日志」即业务日志（家长知情权），消歧见决策 24 注记）；资产走内部 Flash SPIFFS art 分区；I2C 四器件（ES8311/ES7210/RTC/SHTC3）共享总线 |
| 电池 | 18650 + 充放电管理（CHG/WRN 指示灯） | ADC 测电量；⚠️【修复项】固件三处未接线（板类 ADC 死成员、无 GetBatteryLevel override、渲染无注入缝），真机恒显满电 |

#### 5.3.2 云端拓扑（阿里云成都 ECS 8.137.91.16）

| 面 | 承载 | 端口/边界 |
|---|---|---|
| 设备接入（公网入口） | `kidpal-front.service`（uvicorn `front.front_app:app`） | **0.0.0.0:8000 TLS**（唯一公网入口；证书 `/opt/kidpal/xiaozhi-esp32-server/cert/server.{pem,key}`，自签 RSA-3072 notAfter 2046-08-30） |
| 引擎服务 | `xiaozhi-container.service` → docker compose（`xiaozhi-esp32-server`，官方镜像 6.9GB，`network_mode: host`） | 自绑 `127.0.0.1:8010` 明文 ws（不外露）；`data/.config.yaml` overlay + models 卷；engine-patch 两文件 bind-mount 覆盖 `core/` |
| 编排大脑 | OpenClaw（宿主进程） | `18789` 锁 loopback（gateway.bind=loopback，部署期断言）；容器经真 loopback 访问 |
| 记忆子系统 | Honcho 自托管栈（`server/deploy/honcho/**` 声明 → ECS `/opt/honcho` compose；五容器） | api `127.0.0.1:18100` 全 loopback（端口探针纳入 §5.3.3 部署后核验）；postgres + pgvector 落本机持久卷；资源基线 = ECS 2C/4G（2026-10-22 升级后基线；prep 税 / 内存压力 P3 后复测，TECH-261022-openclaw-prep-tax-memory-pressure） |
| 交接目录 | `/opt/kidpal/alerts/`（pending.json + semantic.json）、`/opt/kidpal/stories/`、`/opt/kidpal/points/`（state.json + .lock，points.py 单 writer） | 同机文件交接，front 与 OpenClaw 共享 |
| 配置与密钥 | `provider.config.yaml`（渲染源）→ `data/.config.yaml`（overlay 渲染产物）；`secrets.env` chmod 600（仓库只有 `.example`） | 引擎 `server.auth: false`（鉴权唯一权威在 front，260911 裁）；token ≥22 字符否则拒绝渲染 |
| 历史单 | `xiaozhi-gateway.service`（legacy）、`kidpal-shim.service`（已退役） | shim 8080 已停；公网探针实证 8080 不可达、8000 唯一入口（260903 实证） |

#### 5.3.3 运维面

- **overlay 渲染**：`apply-xiaozhi-overlay.sh` 以 `provider.config.yaml` 为源渲染 `data/.config.yaml`（LLM type:openai→OpenClaw、TTS edge、ASR qwen3_asr_flash、禁 max_tokens、`server.ip=127.0.0.1/port=8010`）+ prompt 版本接线（PROMPT_SRC/DST）；TTS 选中项由 `KIDPAL_TTS_SELECTED` 开关决定（默认 `EdgeTTS`，备份 `AliBL`），两块恒并存渲染为休眠态；
- **TTS 备份切换（`261211-dashscope-tts-backup`）**：edge-tts 失效时人工切换——改 ECS `server/deploy/secrets.env` 的 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 `apply-xiaozhi-overlay.sh` → `docker restart xiaozhi-esp32-server`；选中备份但缺 `DASHSCOPE_API_KEY` 时 overlay 拒绝渲染。不做自动故障转移；备份音色 `longwan_v3.1` 在 `provider.config.yaml` 与 `apply-xiaozhi-overlay.sh` 两处硬编码，改音色须同改；
- **部署后机械核验（`261211-deploy-observability-batch`，live 已实证）**：`verify-deploy.sh` 在部署前拦截、部署后自检与每日 04:17（`kidpal-deploy-drift.timer`）三个时机运行，尾部调 `engine_patch_check.py`，期望值以仓库内 compose 副本为准、挂载基准目录取 live 部署目录（可用 `KIDPAL_COMPOSE_FILE` / `KIDPAL_COMPOSE` / `KIDPAL_DEPLOY_DIR` 覆盖）；`kidpal-tts-probe.timer` 每 6 小时各合成一小段探测 edge-tts 与备份 TTS（主路径判红为紧急、备份判红为警告；探针不进 `verify-deploy.sh`，不改变选中项）。机械核验断言 = 挂载在位、宿主与容器内字节一致、edge-tts 遮蔽版本一致、启动标记行三态；手工核端口探针（8000 可达 / 8010·18789·8080 不可达）与记忆子系统 api 18100 仅本机可达仍保留；
- **告警闸（`261212-ops-alert-coverage`）**：`openclaw-patch/ops_alert_gate.py` 由 `kidpal-ops-alert` cron 每小时触发，读四个状态件（`deploy-drift.json` 铺放漂移、`tts-probe.json` edge-tts 探针、`engine-patch.json` 引擎补丁漂移、`tts-probe-alibl.json` 备份 TTS 探针）；`fire:true` 时由 OpenClaw main agent 经 QQ 告知家长，同一告警确认前按指纹去重不重复推送，全部转绿后去重状态清空；状态件缺失或非 JSON 按无告警处理；闸本身不发消息。状态件新鲜度（按刷新时间判陈旧）未做；
- **漂移告警语义**：镜像升级 → 部署副本（0.9.6 基线）可能与新引擎内部 API 不匹配；每日与部署时的机械核验发现挂载或字节漂移即告警，升级前先对上游 diff；
- **证书**：`cert-renew.sh`（VALID_DAYS=7300，auto/renew/force 三模式）+ `cert-warn-expiry.sh`（WARN_DAYS=30，exit 0/1/2 可机判）；
- **提醒 cron**：`openclaw cron`（kidpal-reminder-plan，venv 解释器载荷——系统 python 3.6.8 不兼容之坑已记录）；回滚 = live `.config.yaml` 时间戳备份 + `openclaw cron remove`；
- **已知怪癖**：容器 healthcheck 恒 unhealthy（镜像内无 ss/netstat）；引擎健康以标记行 + 设备可建连为准。
- **积分目标配置的出厂种子换代与线上收口（`261125-arch-review-preset-points-config`）**：预置分值覆盖是 `points/state.json` 的 additive 可选键，旧 state 无该键即按当前代码内出厂种子解释——**部署不跑一次性数据迁移、不改写既有分录 / 回执 / 自定义目标**，故出厂种子换代（本批 = 游乐场 40→100）对未显式改过该项的既有账本在下一次读取时即生效，对已显式改过的项以其覆盖值为准；这条口径对以后每一次改出厂默认值同样适用。线上收口三步（顺序不可换，全部经 points.py CLI、**零手工编辑 state 文件**）：① 部署后先只读列举核对预置游乐场已为 100；② 把激活目标切回 `preset-playground`（切目标零分录、不改余额）；③ 删除此前为凑 100 分目标而临时新增的自定义「游乐场」项——必须②在③前，因为激活中的目标删除被执行器拒绝。收口证据 = 只读列举里预置游乐场 100 在场且该自定义项不再出现、`show` 回执的激活目标 id 为 `preset-playground`、设备端积分页进度线刻度显示到 100（恢复推送、不抢前台）；三项齐备才算收口，「已经改过文件」不是证据。
- **扣分链路的部署序与四格中间态（`261128-points-freeform-deduct`）**：本批 wire 变更**全部 additive**（display 白名单 9→10 + 新增上行 `kidpal_points_confirm`），`points_home` 帧形状**零改动**（`target` 四键保留、分录六键保留），故**无需 state 备份、不跑迁移、不需要任何过渡容忍代码**——`points/state.json` 形状零变化（无新键、无退役键，历史兑换分录原样保留可读可渲染），固件侧 `points_page.c` 的「revision / balance / target 必带」校验原样保留即继续为真。部署序 = **先烧固件（W2）、后部署云端（W1）**，prompt 三面与云端同窗铺放并 md5 核验，两步压在同一窗口内完成。四格中间态：① 新固件 + 旧云端 = **零回归安全**（新固件认识 `points_confirm` 但旧 front 永不发它，弹窗永不出现；`points_home` 形状未变，积分页与进度线完全正常）；② 旧固件 + 新云端 = **账本安全但体验劣化**（旧固件 view_router 按 UNKNOWN 拒收 → 弹窗不出现 → front pending 10 秒超时 → 不扣分 fail-safe，但孩子「说了扣分却什么都没发生」，是缺陷1 的翻版），**由部署序排除**；③ 两端都新 = 目标态。两格中间态**都 fail-safe**（账本永不被错误写入），故本部署序是**强推荐而非硬约束**——序错了不坏数据、只造成一段功能空窗。**合并序与部署序无关**（云端与固件文件面不相交，谁先合并皆可）；**合并 ≠ 部署**，设备不在手边时云端可先合 main 但不部署 live，等设备在手时按「烧板 → 部署」一次完成，不采用云端先部署的方案（会落进第 ② 格）。
- **宠物面的部署序与四格中间态（`261213-electronic-pet`）**：本批的 wire 变更全部落在既有帧上——`home` 的可选键 `data.pet`、`points_confirm` 的可选商品键、`story_text` 的可选键 `points_award`，外加一个只在云端消费的薄意图动作；零新增 view、零新增上行消息、白名单基数不变，积分状态文件只多一个可选键，旧文件缺键即可读、不跑数据迁移。四格中间态：① 新固件 + 新云端 = 目标态；② 旧固件 + 新云端 = 账本与宠物状态都正确、观感降级——旧固件对确认帧里不认识的键逐个跳过，购买确认窗按扣分确认的样式弹出，键帽仍写「确认」，成交后落首页但小伴仍是旧的静态图；故事加分照常落账，盖章画面没有「积分 +1」；首页日程注入不受影响；③ 新固件 + 旧云端 = 零回归——旧云端不发宠物状态，首页小伴恒为状态未达的样子（开心表情、不带气泡），也不发带商品键的确认帧，购买确认永不出现，孩子说买东西只得到普通答复；④ 旧固件 + 旧云端 = 现状。四格都不会错写账本，所以部署顺序是推荐而不是硬约束：推荐云端与固件在同一个窗口内部署；设备不在手边时可以先部署云端。这条结论有一个前提：设备上已经装有 261128 批（`261128-points-freeform-deduct`）的扣分确认与积分主页缓存逻辑。如果云端先于那一批固件发布，旧固件不认识确认帧、把它整帧拒收，购买不会成交，账本与宠物状态都不变，只是这个功能要等固件更新之后才能用。这与 261128 批「须先烧板」的结论不同，原因是那一批新增了 view、旧固件整帧拒收，而本批复用的是旧固件已经认识的帧。云端部署后无需额外收口步骤：设备第一次连接时，连接期 bootstrap 发现宠物计时尚未初始化，即经 points.py 把三项时间戳记为当下，此后计时自然开始。

### 5.4 数据视图（谁拥有、存哪、活多久）

> ← 收编自决策 13/24/26 + ADR-002 + 路径常量调研；格式权威全部指向 contracts/。

| 数据 | 位置 | 写者（owner） | 生命周期 | 掉电语义 | 格式权威 |
|---|---|---|---|---|---|
| 课表 `schedule.md` | OpenClaw workspace `/root/.openclaw/workspace/kidpal/` | OpenClaw（QQ 录入改写）/ 家长直改 | 持久；过期一次性安排查询时过滤、不归档 | 云端持久 | 契约 B1 |
| 故事 `stories/<id>.md` | `/opt/kidpal/stories/` | front `story.py` 归档 | 持久；删除 = 云端同步**硬删** MD（requirements v1.47；**链路载体 = 契约 §四 `kidpal_story_delete`**，2026-09-24 已 LANDED） | 云端持久 | 契约 §1.3③ story_list / §1.3④ story_text |
| 入册流水号账本 `.seq.json` | `/opt/kidpal/stories/.seq.json` | front `story.py`（原子写、单写者） | 持久；**只增不减**（删除不回退、同 id 重写不变、重启存活；缺失/损坏则从现存文件重建 + 告警、不倒退） | 云端持久 | 契约 §1.3④（`seq` 语义）/ ADR-007 |
| 积分账本与目标配置 `points/state.json` | `/opt/kidpal/points/` | 仅 `points.py`（front API 与 QQ CLI 共用） | 云端持久；保存分录、激活目标、自定义目标、预置分值覆盖、revision 与命令回执；预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100；配置形态 = 代码内出厂种子 + state 内稀疏覆盖，覆盖键缺席即按当前种子解释、不写回（合并规则见本节尾段，决策本体 = ADR-020）；**宠物状态**（上次喂食、玩、洗澡三个时间戳与自上次洗澡以来的玩耍次数，`261213-electronic-pet`）住可选键 `pet`，与分录同文件、同锁、同一次原子写（规则见本节尾段，决策本体 = ADR-023） | 云端唯一真相源 | requirements F6；端云显示形状 = 契约 §1.3⑦⑧ |
| 积分写入互斥 `.lock` | `/opt/kidpal/points/` | `points.py` 进程间锁 | 仅执行期同步原语，不是业务事实源 | 不作为余额或配置来源 | §6.5 积分段 |
| 提醒 `alerts/pending.json` + `semantic.json` | `/opt/kidpal/alerts/` | 脚本（原子写）/ agent | 到点作废、过期不补发 | 云端可失（cron 重算再生） | §5.2 场景⑤ |
| 字库 `chardata/` + `char_cache.json` | OpenClaw workspace | `warm_char_cache.py` 生成 | 静态 | 云端持久 | 契约 D3 |
| 设备凭证（url/token） | 设备 NVS namespace "websocket" | 配网写入（token=24B CSPRNG；协议版本为固件常量 `kProtocolVersion = 1`、配网不写 version 键；存量 NVS 中残留的 `version` 键被忽略，仅作告警判据） | 持久 | 掉电保持 | 介质禁令白名单（决策 24） |
| 板端业务/状态（提醒 id 集合、渲染缓冲、层栈、会话态） | 设备 RAM | 固件 | 会话期 | **掉电即失、禁落非易失介质** | 决策 24 |
| 积分渲染缓存 | 设备 RAM | 固件 | 缓存 points_home、已取账本页、revision、游标与当前选中 id，首页小伴的宠物表情与气泡（`home` 帧的 `data.pet`，易失），以及 **pending 确认帧的 `command_id`（易失、掉电即失、不恢复）**；掉电即失，禁止写 NVS/SD | 重启后靠恢复推送和按需分页重建；pending `command_id` 不重建（确认环不跨连接恢复，§5.2 ⑥C） | 契约 §1.3⑥⑦⑧⑨ / §四 |
| story 正文本地副本（**只读镜像**） | 设备 SD 卡 `/sdcard/story/` | 固件（云端 story 归档为唯一真相源，板端不承载任何写入） | 持久（随卡；卡可换） | 掉电保持 | **决策 24 carve-out**（261016-p3-story-body-sd-cache，只读镜像例外，见 §6.2）／契约 §1.3④ story_text |
| 设备诊断日志 `logs/KPLOGnnn.TXT` | 设备 SD 卡 `/sdcard/logs/` | 固件诊断日志写盘任务（`esp_log_set_vprintf` 钩子 → PSRAM 环形缓冲 → 低优先级批量刷盘；单写者） | 常开；有界轮转（512KB × 32 个，目录总量 16MB 封顶、覆盖最旧） | 掉电保持（随卡；卡可拔可换、可删除） | 决策 24 白名单增列（261018-sd-log-persist，见 §6.6）／板端自定义明文行格式（非端云数据格式，无契约权威；含 STT / LLM 对话原文，见决策 24 注记） |
| 1bpp 美术/字体/提示音 | 设备 art+assets 分区 | 资产管线（构建期） | 静态 | 随固件面 | §5.5.2 |
| 对话历史（服务端持久会话） | OpenClaw 会话存储（按 `agent:kidpal:openai-user:<device_id>` 键） | OpenClaw（每轮追加本回合；压缩 = auto-compaction，默认开） | 持久；跨 UI 会话保留（ADR-015；增长 / 压缩成本 = §8.1 风险 14 观察项） | 云端持久 | 非契约（wire 无此形状） |
| 对话历史（剥离前原文，引擎本地副本） | 引擎容器内存 | 引擎 | 连接期；**本地非权威副本、不向 OpenClaw 重放**（ADR-015） | 掉电即失 | — |
| 记忆·会话消息（peer / session / message） | Honcho postgres（ECS 本机；pgvector 向量列） | OpenClaw Honcho 插件（每轮 persist；写入范围与残余见 §6.7） | 持久；删除 = 运维手工（NFR-PRIV-1） | 云端持久 | Honcho 内部 schema（非契约） |
| 记忆·画像（observation / representation） | 同上 | Honcho deriver（LLM 抽取）→ representation | 持久、随抽取滚动更新；删除同上 | 云端持久 | 语义权威 = requirements NFR-PRIV-1；形状非契约 |

`points/state.json` 的内部存储结构由 points.py 单源拥有，不在端云契约复制一份。逻辑事实包括：稳定分录 id、带正负号的 delta、事由、发生时间、变动前后余额、产生通道与 command_id；激活目标 id、自定义目标、预置分值覆盖（预置 id → 分值的稀疏映射）、revision 和命令回执。余额恒为剩余分录 delta 之和；每次删除后按时间顺序重算所有后续分录的 balance_before/balance_after。宠物购买分录不可删除，不参与删除重算（见本节尾段宠物状态）。预置目标删除拒绝，激活自定义目标删除拒绝，目标切换不改历史分录。**预置目标的有效分值 = 代码内出厂种子被覆盖映射逐项替换后的结果**：合并点唯一在 points.py——目标列举、激活目标解析与 points_home / points_ledger 权威载荷生产共用同一合并结果，front、QQ skill 与板侧问答不得各自硬编一份预置默认分值；覆盖只承载分值，名称与场景美术恒由代码内种子拥有、不落 state（避免同一事实两处存储，也堵住「改预置名/换预置图」这条需求未开放的路）；覆盖键缺席的旧 state 按当前种子解释，**不做一次性写盘迁移**，故出厂种子换代对未显式改过的项立即生效、对已显式改过的项以其覆盖值为准（家长显式改过的值即使恰等于当时种子也保留，跨种子换代存活）；覆盖取值与自定义分值同一把尺（5–200 正整数，bool / float / 字符串一律拒），键不在预置 id 集合内 = 状态损坏，fail-loud 拒绝加载、不静默退回种子（静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**）；任何直读 state 文件的路径（如板侧问答的兜底读源）必须按同一「种子 + 覆盖」规则解释预置分值，prompt / skill 面出现的出厂分值字面属该种子的渲染副本，随种子换代同批刷新（ADR-001 三面相等）。预置分值改值不产生分录、不改余额，只 bump revision 并触发既有恢复推送（ADR-020）。
**宠物状态（`261213-electronic-pet`，ADR-023）**：`pet` 是状态文件的可选键，保存上次喂食、玩、洗澡三个时间戳和自上次洗澡以来的玩耍次数，另有一张购买分录登记表（键 `purchase_ids`，本批起每笔购买产生的分录 id，供删除入口识别）；三项状态的高低一律由时间戳在读取时现算，文件里不存「饱」「饿」这类派生值，也没有后台任务推进状态下降。购买在同一临界区内同时追加负向分录并更新这些时间戳与计数，二者是同一次原子替换。**每件商品怎样改写这些字段**（效果表在需求 F7，这里只定写入约定）：小鱼干把喂食时间记为当下；牛奶把喂食时间记为当下，并把开心的时间基准按一档的宽度向现在拨回、最多拨到当下（好无聊升为有点无聊、有点无聊升为满）；毛线球把开心的时间记为当下、玩耍次数加一；罐头把喂食与开心的时间都记为当下；洗澡把洗澡时间记为当下、玩耍次数清零。一档的宽度与各档门槛取自同一处常量。**冬眠期间的冻结与唤醒**：不另设字段——进入冬眠的时刻等于上次喂食时间加冬眠门槛，可以现算。冬眠期间（喂食满三天）开心与干净按进入时刻计算流逝、不按当下，所以两项停在进入时的水平、不再下降；冬眠中买玩具或洗澡被拒，玩耍次数不会变。买食物唤醒时，购买入口在同一次原子写内把开心与干净的时间基准统一前移「睡眠时长」（当下减去进入时刻），两项于是从冻结时的水平各自继续计时。两步的叠加顺序固定为先前移、再由商品效果覆盖：商品对某一项的「记为当下」或「回满」是最终赋值，盖过前移的结果——冬眠中买罐头，开心的时间基准最终等于当下，而不是「当下再加睡眠时长」；反过来会把时间基准推到未来，让开心的下降被推迟一个睡眠时长。**时钟回拨的保护**：无论哪一步，只要「当下减去某个时间戳」为负（设备时钟或云端时间回拨），一律按零处理，即视为刚刚发生，不让状态凭空变差。键缺席表示计时尚未开始：读取时三个时间戳都按当下解释，所以三项全满；设备第一次连接时由连接期 bootstrap 经 points.py 把它们写成当下，不跑数据迁移，也不会出现「一上线就冬眠」。**删除分录与宠物状态（human 2026-12-14 裁定：购买分录不允许删除）**：宠物购买产生的分录不能从详细账本删除，孩子不能靠删记录把买东西花掉的积分要回来；讲故事的自动加 1 分记录不受影响，仍可删除。做法是登记而不是改分录的形状：购买入口在同一次原子写内把新分录的 id 记进 `pet` 下的购买分录登记表，删除入口在临界区内先查这张表，命中即拒绝且零写入，账本、余额与宠物状态都不变。登记表里没有的 id 一律按可删除对待，所以本批上线前的旧分录（包括事由里写着「给小伴买」的旧扣分）照常可删；每次购买写入时顺手丢掉登记表里已经不在账本中的 id，登记表的长度不会超过账本里现存的购买分录数。因为购买分录删不掉，「删除后是否回退宠物状态」不再出现，宠物状态永远只被购买入口改写。

### 5.5 开发视图（怎么造、怎么验）

#### 5.5.1 仓库结构与技术栈

- `firmware/`：小智 V2.1.0 整树基座 + 板级 overlay（ESP-IDF + C++；esp-sr ~2.2、esp-opus-encoder ~2.4.1、LVGL 锁 9.3.x）。注：官方 Demo 的 Arduino + U8g2 路线**未被采用**（旧文档 §1.1 的 U8g2 版本约束属该路线遗留）；
- `server/`：gateway（front 冻结模块）/ deploy（部署面）/ acceptance（~183 验收函数，offline+live 两面）/ shim.py（已退役）；
- `tools/`：LVGL 模拟器 + 资产管线（不入图索引，查询降级 Grep）；
- `docs/`（spec 面 + contracts + notes）、`delivery/review/` + `delivery/intake/` + `delivery/retro/` + `delivery/archive/`（治理/开发证据，261015 批六目录新树；旧 changes/ 伞归档）、`.claude/`（治理机制）。

#### 5.5.2 资产管线（预栅格化 1bpp）

设计稿 HTML 内嵌 SVG 为唯一母版 → 脚本抽取 symbol → 栅格化 → **RGB565 `.bin`**（I1 索引仅留真机 bin-decoder 优化项，可回收 16 倍空间）→ SPIFFS art 分区；模拟器同批资产双端渲染。管线三坑已修：透明 SVG 先 flatten(#ffffff) 再阈值化；libvips 不解析多层 `<use href>`；`<text>` 依赖运行环境字体（真机须以实际字体子集重烘）。⚠️ 预算口径 = 策略笔记实测于 art 切分前（47 资产 599,698B + P2–P4 估算 ≈3.85MB vs assets 8MB、余量 54.1%）；现分区为 art 512KB（KAP1 美术）+ assets 8MB 双分区（§5.5.6），47 项资产的实际落位与 P4 笔顺字盘（~3.1MB）装载目标须在 Phase 1 资产装载时复核。PSRAM 预算：LVGL draw buffer 240KB + RLCD 帧缓冲 15KB + 两张 LUT 360KB；ThorVG sdkconfig 默认关——预栅格化是复杂图形唯一低成本路径。详见 [notes/ui-implementation-strategy.md](notes/ui-implementation-strategy.md)。**字体预算注记（`261028-font-typography-scaleup`，2026-10-28）**：本批新增 16px 正文与 20px 阅读标题两枚全量 CJK `.bin` 计入 assets 8MB 分区预算，不占 ota_0 / ota_1；assets 起草期实测余量 5,597,745B（约 5.34MiB，见 ADR-017），两枚新字体的实际尺寸由 P0 资产生成后复测，分区表不因本批重排。**积分与封皮资产登记（261103-star-points-story-cover）**：书封与大星徽 `ic-coin`、四预置场景 `sc-choco`（巧克力 20）/ `sc-movie`（看电影 30）/ `sc-wheel`（游乐场 100）/ `sc-gift`（礼物 50）和自定义通用旗标 `sc-flag` 均复用 §5.5.2 预栅格化管线；`pt-cat` 复用母版头部资产，不另造吉祥物。目标配置只存上述稳定资产标识，设备不根据奖励名猜图。字体现有 16px 正文、20px 标题与 14px 键帽档足够，本批不新增字体或分区。**宠物表情资产登记（261213-electronic-pet）**：七种表情（开心、蔫蔫、脏兮兮、冬眠、吃、玩、洗澡）按 114 像素见方预栅格化进 art 512KB 分区，估算约 180KB，装载时须按本节预算口径复核余量（列为固件包的验收项）；气泡沿用语音状态现有的手绘圆角框样式，不新增字体，也不重排分区。

#### 5.5.3 字体管线

模拟器 FreeType 仅用于设计期快速迭代，不作为真机 1bpp 字形等价证据；host 验收与真机共用同一枚字体 `.bin`（host 编入 `cbin_font.c` 读同一文件，同源接线归 P0）。真机字体经 `lv_font_conv` 产出 `.bin` 并打入 **assets 8MB 分区**，运行时由 `Assets::GetAssetData` 取数据、经 `LvglCBinFont` / `cbin_font_create` 装载；缺资产或装载失败时回退编译内 `font_puhui_14_1`（14px），保证不黑屏。

资产字族在既有 `font_body.bin`（14px 正文）、`font_title_zcool.bin`（30px 标题静态子集）、`font_num_baloo.bin`（44px 数字）三枚之外，新增 **16px 正文全量 CJK** 与 **20px 阅读标题全量 CJK** 两枚；本批只接通新增两枚的生产消费，不把旧三枚追述为已完成运行时接线。正文与列表采用 16px，阅读标题采用 20px，标题缺字回退 16px；键帽条 / 辅助条 / 查字窗仍用 14px，九档实验页与测试字体维持编入、不退役。大号数字与图案化文字首选 imgfont 或预渲染位图（原生标签行距 / 基线对齐是高频痛点）。

NFR-READ-1 的 14px 下限已由 2026-09-15 九档真机对照实测定案，并于 2026-10-28 复测，不再挂「未实测」；字号、行数与页面容量的需求阈值归 requirements.md，本节只承载字体生产、落位、装载与降级机制。

#### 5.5.4 UI 演出与现状

- **语音轮四态**（聆听/思考/播报/提醒）版式骨架 = 左小伴（各态 pose）· 右内容区（requirements v1.24）；场景码与内容映射已冻结（`kidpal_voice_states`）；⚠️【修复项】活侧 `SetStatus` 仅映射三态、思考态零调用者——真机思考页不弹，Phase 1 接线（进入时机 = 孩子说完这一句，与现有 `UTT_START` 开口边对齐）；
- **首页小伴宠物状态**（requirements v1.78，S-F7.1 / S-F7.2）：首页左侧小伴展示区整体改为宠物表情与头顶气泡——七种表情（开心 / 蔫蔫 / 脏兮兮 / 冬眠 / 吃 / 玩 / 洗澡，同一时刻只显示最要紧的一件），原按时段与日程变化的姿态退役；显示区由 96 像素放大到 114 像素，原云朵装饰由气泡取代。购买确认覆盖层 `pet-buy-confirm`（WF-F7-01）与扣分确认同族（复用删除确认布局与坐标、手势同族），实现上与扣分确认共用同一个覆盖层——`points_confirm` 帧带商品键时显示「买给小伴？」、商品名、价格与买完剩余，键帽左「买下」右「算了」，屏上不提示倒计时，10 秒无操作静默取消，成交后停在首页看小伴；正式页图随需求面 v1.78 出齐。宠物状态的权威承载见 §5.2 场景⑥F 与 §5.4：云端按时间戳现算、经 `home` 帧的可选键 `data.pet` 下发、front 在每分钟巡检里发现变化时重推；状态未达时设备显示开心表情、不带气泡，收到权威状态后再按真实状态显示（S-F7.1 AC7）。本节只登记 UI 态；
- **记录会话演出**（`p3-recording`〔v7 修订〕/`p3-recording-guide`〔v7 新增·引导播报中〕/`state-organizing`〔v7 新增·整理中、思考态复用——下行触发 = 契约 §1.4 `start_organizing`〕/`p3-stamp-frame`+`comp-stamp`）：录音/盖章两态 MVP 已实现验收，引导播报中/整理中两帧随本批实现面包接线；⚠️ 改名对账四项【修复项】：盖章文案「故事徽章→星星徽章」/ 页名「我的故事」应删 / 提示缺「帮我记下来」/ 选中反白应改边框（冻结验收 needle 随文案一并更新）；
- **查字窗**（v1.36 改窗）：宿主常驻页改覆盖窗，渲染资产全复用；【修复项】`canvas-p4`→`char-window` 锚改名、进度珠死成员清理、当前笔白衬边已实现（小手占位删）、部首行装配未上屏须补；
- **底部键帽条**：条体已常驻（基座 screen 所有），内部仅单个居中 label——三槽布局/页点/键帽图形【修复项】；
- **首页辅助条**：联网图标链路已实现（断网 WiFi-slash + 强/中/弱三档）；电量【修复项】见 §5.3.1。
- **积分与封皮 UI 态**：`points-home` 含正常、空账、数据未达、负余额四态（**本批四态不动**）；`points-ledger` 为全量可及的分屏列表，`points-delete-confirm` 复用故事删除确认同族覆盖层；对宠物购买分录确认删除时不删除、账本不变，并在积分页的瞬时提示条上显示需求规定的固定提示「买东西的记录不能删哦」（`261213-electronic-pet`）——这是对一次操作的即时反馈，所以用瞬时提示条，不复用「数据未达」的空态提示，后者表示还没有收到账本数据；`story-cover` 为 P4 模块入口。**`points-deduct-confirm`（本批新增，`261128-points-freeform-deduct`）= 扣分确认覆盖层态**：复用 `points-delete-confirm` 同族布局与坐标（WF-F2-05 同族、**不另画新框**），信息项 = 扣几分 + 事由 + 扣后余额，键帽左「确认」右「取消」，另带「10 秒不动就取消」提示；KEY 短按 = 确认扣分、BOOT 任一手势 = 取消回原页、10 秒无操作 = 静默取消回原页、其余手势不响应；它压在语音轮演出之上（页点消失、BOOT 不翻页，与提醒弹窗同族），覆盖在孩子**当前所在页**之上、不先跳页。布局坐标与 1bpp 形态只指 UI-DESIGN-VERSIONS current 对应的 v9 / V9 帧（**本批不升版**——human 2026-11-27 明示「不出图、真机轮看实物」，新增覆盖层复用既有删除确认帧，故 builder 的布局坐标权威 = 既有 `points-delete-confirm` 帧 + uiux-author 出图规格单；观感终判延至实现包真机轮，真机看图后若需改版按 `/requirement-change` 档 2 否回循环重派），不在本文件复制像素。数据未达不是“空账”：前者没有权威帧、不得显示余额或进度线，后者已收到 `balance=0, recent=[]` 的权威帧并照常画目标。

#### 5.5.5 OpenClaw prompt 承载与版本化（静态 / 动态两件）

**静态语义（主承载）**：单一事实源 = `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`（仓内镜像 → live `/root/.openclaw/workspace-kidpal/AGENTS.md`；经 `server/deploy/manifest.yaml` 登记、`deploy.sh` 铺放、`verify-deploy.sh` 每日 md5 核验）。OpenClaw 把 workspace `AGENTS.md` 作为 stable project context 组装进 system prompt 的**缓存边界之上**（参考实现：context file 序 `agents.md` 居首、仅 `heartbeat.md` 归 dynamic，stable 段落置于 `SYSTEM_PROMPT_CACHE_BOUNDARY` 之前）——跨回合字节稳定、命中缓存前缀。v1–v11 历史 prompt 版本文件原地冻结、可 diff；演进史全量副本 = `server/deploy/OPENCLAW_SYSTEM_PROMPT_CARRIER`。

**动态 context（每轮，缓存边界之下）**：模板 = `server/deploy/openclaw-agents/kidpal-dynamic-context.v1.txt`（新增），经 `apply-xiaozhi-overlay.sh` 渲染进引擎 `.config.yaml` 的 `prompt:` 键；内容 = 有界的回合内动态信息（本回合时间 / 日期、front 注入的课表摘要、积分摘要，以及 `261213-electronic-pet` 新增的宠物摘要），**不含静态纪律**。它在 OpenClaw 侧落在缓存边界之下的 Conversation Context（参考实现 `extraSystemPrompt` 段），不污染稳定前缀。引擎既有 `prompt_template` 键与动态块的分工归 P1 实现，本节只钉「静态不进动态块、动态块有界且不含纪律」。

**承载不变式（ADR-001 重定义，`261022-device-memory-prompt-overhaul`）**：① **静态面**：渲染面（live workspace `AGENTS.md`）== 声明面（`OPENCLAW_SYSTEM_PROMPT_CARRIER` + `provider.config.yaml` 静态承载三键，键形归 P1 实现）== 被测面（探针直接读同一 `AGENTS.md`）；② **动态面**：渲染面（`.config.yaml` `prompt:` 值）== 声明面（`provider.config.yaml` 动态模板三键）== 被测面（探针请求同源）。守卫从结构化指向解析当前承载（版本无关），集合相等照 ADR-001 本体两原则执行；ADR-001 的「版本化部署制品」实例枚举由本批重定义收窄为上述两面（ADR-014 记载 amend，不覆盖其决策本体）。

**OQ-8 裁定（2026-10-22，本批）**：**否决「v12 双件」**——v12 与 `AGENTS.md` 同载静态语义 = 两处事实源，ADR-001 的三面相等会退化为「三面同指一版 + 一个影子副本」。**「单一事实源」原则采纳，落点 = 现有 prompt 资产家**：静态语义唯一件 = `openclaw-agents/workspace-kidpal/AGENTS.md`（原地）；动态模板与 carrier 留在 `server/deploy/` 现址（`kidpal-dynamic-context.v1.txt` / `OPENCLAW_SYSTEM_PROMPT_CARRIER`）。**不新建 `server/deploy/prompts/` 平行目录**——现成 `openclaw-agents/` 家仍在（`AGENTS.md`、README、历史版本文件），新造平行目录会产生「两个 prompt 家」的新歧义；搬家本身不产生单源语义收益，只增加 manifest / deploy / verify / README 四处路径改写与冻结验收测试 corpus 迁移的漂移面。目录归纳如确需，另立纯搬迁批，不阻塞本列车。

**积分静态语义**：workspace-kidpal/AGENTS.md 的 view 白名单由七选一改九选一、**本批改十选一**（+ `points_confirm`），积分回合与 points_home / points_ledger 导航薄载荷、**add_points / deduct_points 两类薄意图**（`redeem_points` 已随 `261128-points-freeform-deduct` 退役，不再出现在任何 prompt 面）。模型不得生成余额、目标分值权威值、分录 id、变动前后余额、revision、游标、资产标识或成功回执，**也不得生成 `points_confirm` 的任何字段、不得代替设备宣布确认结果**；只说中性承接语，实际结果由 front 播报。完整句式缺少事由/动作/分值时不产记账动作，只说普通答复；**判据边界（本批钉）**：孩子说「兑换 X 扣 N 分」一律映射为 `deduct_points`（`points` = N、`reason` = 孩子说的名目原文、简短不含分值），任意兑换名目都走扣分，**不存在「金额必须等于目标分值」这条判据**；「扣 N 分」在任何语境下都是扣分动作，兑换名目住事由位。main workspace 的新 QQ skill 同样只调确定性 CLI，并显式禁止 ask_user 与直接文件写入。上述内容仍由 §5.5.5 的静态单源和部署三面相等承载，不放入动态 context，不新建 prompt 家。**宠物静态语义（`261213-electronic-pet`）**：新增「给小伴买东西」的回合纪律——孩子说买小鱼干、牛奶、毛线球、罐头或洗澡时，只发薄意图 `{"view":"control","data":{"action":"buy_pet_item","item":"<商品 id>"}}`，商品 id 取 `fish` / `milk` / `yarn` / `can` / `bath` 之一；模型不产价格、不产事由，不把购买写成 `deduct_points`；商品不在五件之内或听不清时不产生购买动作，只说一句普通答复。孩子要求删掉某条积分记录时不得宣称已删除——模型没有删除积分记录的动作；给小伴买东西的记录不能删除，被问到时如实说明。新增「问小伴的状态」的回合纪律——按动态 context 的宠物摘要如实回答，与首页上的表情和气泡一致，不夸大、不编造，摘要缺席时如实说现在不知道；不主动提醒或催孩子照顾小伴；商品价格不主动报。讲故事的 1 分由系统在归档成功时写入，模型不为讲故事发 `add_points`。这部分同样由静态单源和部署三面相等承载。

#### 5.5.6 构建与测试基建

- 构建：ESP-IDF（`idf_run.py` 包装，WSL CRLF 坑见 kidpal-idf-env skill）；资产构建 `scripts/build_default_assets.py` → assets.bin；分区表 `partitions/v2/16m.csv`（**art SPIFFS 512KB @0x780000** 承载 KAP1 美术，包 9b ART-E2 从 ota_1 尾部切出；**assets SPIFFS 8MB @0x800000** 承载字体/音效，行冻结保 canary）；
- 开发拓扑：Pod 在本地 git worktree 树池中开发（复用 ∨ 按需扩容，一树一常驻分支）；固件环境等价三件套 = sdkconfig/dependencies.lock 镜像 + managed_components 软链共享主 checkout + worktree-bootstrap；host build 热缓存随树（`build/` gitignored），换包增量编译（launch 面准备操作协议见 `kidpal-pod-launch-prep` skill，= Dev Loop ② 阶段；见 `docs/DEV-GOVERNANCE.md` §4）；
- 测试四面：① 固件 host 验收（`test/*.acceptance.c`，含冻结 needle）；② server 验收 ~183 函数（docstring 内 frozen offline contract；live 面 `@pytest.mark.live` 默认 skip、`RUN_LIVE=1` 显式放行——G3 纪律）；③ 模拟器（LVGL 9.3 对齐 + 1bpp 阈值化快照自查 `kidpal_snapshot`，验收图一律阈值化 PNG）；④ live 冒烟（真机轮，捕获纪律见 kidpal-live-smoke-debug skill：wire capture 因 permessage-deflate 失败，用设备/引擎日志替代）；
- 结构化日志：front `gateway/log.py`（K6）+ correlationId 纪律；三日志源关联 = 设备串口 × front systemd × 引擎 docker logs。

---

## 6. 横切机制（贯穿所有模块的那几件事）

> ← 从决策 21/22/24/26/27/28 抽机制本体；决策条目本身在 §10。

### 6.1 鉴权与传输安全
**在哪侧：front（唯一权威）。** TLS 终结（自签 RSA-3072，≥10 年门槛、实配 20 年）+ HTTP upgrade 层 accept 之前强制 token（常时比较、≥22 字符、未设拒服务、无 validation-mode 后门）+ OpenClaw 18789 锁 loopback（部署期断言）。引擎层 `auth: false`——HMAC 与小智引擎不相容，260911 裁静态 token 强制点唯一钉在 front。设备 token = 全设备共享单 token（MVP 单设备；已知取舍：无每设备身份、单点泄露危及全部）。CA 嵌入固件实现面 = dev-loop handoff V10；轮换脚本 + 到期告警在位（§5.3.3）。

### 6.2 离线边界与介质禁令
**在哪侧：设备（禁令）+ 云（真相源）。** 断网仅本地时间/温湿度/电量；无提醒、课表/查字/问答不可用；不缓存任何事项。（「不缓存」禁的是落非易失介质的持久层；板端 RAM 渲染缓冲——P2 网格缓存、P1 seam——掉电即失，不在禁列，见 §5.4 板端状态行。）板端非易失介质白名单 = 设备凭证（url/token；协议版本为固件常量、不在其中）+ 预栅格化资产与字体 + 固件本体；一切业务/身份/事项状态只驻 RAM、掉电即失（决策 24）。**story 正文缓存例外（`261016-p3-story-body-sd-cache`，2026-10-17）**：板端 SD 卡可为 **story 正文**留**只读镜像**——云端 story 归档仍为唯一真相源，板端不承载任何写入；断网时**已留存的正文照常回看**（需求侧 = S-F2.1）。此为决策 24 介质禁令的**窄例外**（白名单增列「story 正文只读镜像」），提醒 / 课表 / 日志等其余业务事项仍不落板；**离线边界语义（断网无提醒）不变**。 **设备诊断日志例外（`261018-sd-log-persist`，2026-10-18）**：板端 SD 卡可存**设备诊断日志**（设备自身运行日志，常开 + 有界轮转、目录总量 16MB 封顶、可删除，见 §6.6）——纯可观测性数据，不承载任何离线功能、不是业务真相源；白名单增列「设备诊断日志」。本段与原则 5 所列「日志」= **业务日志**（家长知情权），业务日志仍不落板、语义不变；提醒 / 课表仍不落板；**离线边界语义（断网无提醒）不变**。隐私接受注记见决策 24 注记。**积分介质边界（`261103-star-points-story-cover`）**：积分账本、目标配置、分录副本和离线写队列均不得落设备非易失介质；RAM 中的权威帧渲染缓存不属于持久业务副本。设备写失败不本地暂存，恢复后只从云端重取，不做设备侧冲突合并。

### 6.3 错误处理与降级
**原则：有处理的失败模式，不静默重试、不曝技术错误。** 云端任一环节失败 → 固定安抚句「网络出小差了，等一会儿再试试吧」+ text 视图结束当轮（决策 26）；display 脏块 → front 机械校验拒绝（丢弃或降级提示，不入板盲渲染，V27）；答案超限 → 截断/分屏（V32）；speech 合成失败 → 弹窗+提示音仍必达（V20/ADR-003 不对称必达）；fence 未闭合 → 裸载荷进 display 侧通道、绝不进 TTS（宁默不念 JSON）；art 挂载失败 → 占位矩形降级。

### 6.4 断线重连与常驻连接
**在哪侧：设备（连接与保活）+ front（心跳与自愈）+ 引擎配置（不再主动断）。** 本节的模型自 2026-11-16（`261115-arch-review-session-channel-resident`，ADR-019）起把**通道生命周期与语音会话生命周期解耦**：通道常驻由自己的终止源闭集管，语音会话起止用带内信号表达，会话收尾不再拆通道。

**三层解耦**：

- **L1 通道层**：设备 ⇄ front ⇄ 引擎的双腿 WS 代理连接。生命周期 = 设备开机在线期；终止源闭集三条：① 服务端/网络侧断（`OnDisconnected` 非本地关分类 → A 路径 Idle + `TryStartAutoConnect`，261010 既有语义零改动）；② 引擎 24 小时兜底（决策 21 的 `close_connection_no_voice_time: 86400` + 二道 `+60`；形态 = 设备 Idle 期不上行音频 → 引擎 `last_activity_time` 不刷新 → `_check_timeout` 到点关连接，设备走 A 路径重连；副作用良性 = 引擎 RAM 对话与本地短记忆总结的天然日切点）；③ 重启 / OTA / AEC 模式切换 / `ResetProtocol`（四个真拆通道点，`local_close_pending_` 分类机制保留）。**语音会话结束不在闭集内**。
- **L2 会话层**：一次语音会话（KEY / 唤醒词 → 告别 / 超时 / 手动关闭）。权威 = 设备状态机（Connecting/Listening/Speaking = 在会话，Idle = 不在）；wire 表达 = 既有帧对：开始 `kidpal_session_ctx` + `listen start`，结束 `listen stop`。六个触发源统一收口到单一处理器（§5.1.1「语音会话生命周期收口」行）。
- **L3 语境层**：front 的每会话态（记录语境抑制标志、累积器、会话腿）。由 L2 的带内信号驱动收尾；连接级 teardown 降为兜底（§5.1.2）。

**常驻保活 = front 周期下行心跳**：front 每 30 秒下发 `kidpal_keepalive`（契约 §四；间隔属行为策略、可部署面 env 调），设备侧 `IsTimeout()` 的阈值与逻辑零改动（仍 120 秒、仍只看 `last_incoming_time_`、仍只在 `OnData` 刷新）——变的是语义：从「120 秒无下行 = 死链」升级为「120 秒无心跳 = 死链」，即从伪判据变为真端到端活性判据。活连接恒有 4 倍余量，死连接在 120–150 秒内被判出。**设备侧自愈巡检**：主循环 1 秒 tick（既有 `MAIN_EVENT_CLOCK_TICK` 消费区）在 `state == Idle && protocol_ && !protocol_->IsAudioChannelOpened() && !auto_connect_in_flight_` 时调既有 `TryStartAutoConnect()`——把「通道不可用」的发现时机从「孩子按键那一刻」提前到「心跳断了之后的第一个 tick」，同时是心跳保活的必要配套。巡检只调既有入口，不自建 task、不自己 `OpenAudioChannel`（守卫三条件与「零第二条重连路径」不变量保持）；`IsTimeout()` 命中日志改为跳变沿单次或降频（观测噪声约束）。

- 备选否决留档：设备侧把发送活动计入活性（会话间隙零上行，且判据降级为本地、失去端到端意义）；设备周期 `WebSocket::Ping()`（组件 Pong 分支空实现、`Ping()` 返回 void，既不刷新活性时间戳也不可观测失败，要靠它必须改第三方 `managed_components/`）；摘掉或调大 120 秒判据（半开连接要等下一次发送失败才暴露，而 Listening 分支 `SendStartListening` 不检查返回值 = 孩子对死通道讲完一整段，比冷启动严重得多）。

**自动重连 = 封顶递增 + 稳态长跑 + 人工意向不丢**：退避表 `{5,10,20}` + 3 次即止改为 `{5,10,20,40,60}` 后恒 60 秒长跑（单源命名常量）。长跑配套**人工意向位**——四个人工入口（KEY 切换 / 开始聆听 / 结束会话 / 唤醒词）见 in-flight 时不再静默 no-op，而是置意向位并留一条审计行；重连 task 每段退避前查该位，命中即把剩余退避截为 0 立刻重试；连上后经 `Schedule` 按入口来源补投对应事件位，孩子那一次动作不丢。离线期每 60 秒一次 TLS 握手尝试跑在后台 task，不阻塞主循环；网络断事件置退出请求位，避免 WiFi 已断仍空转重试。

**引擎侧**：两道超时维持 24 小时纯兜底 + 告别语关闭（`close_connection_no_voice_time: 86400` + `end_prompt.enable: false`，决策 21——此前 120s 无语音断连制造推送黑洞），引擎不因语音会话结束主动断连——`listen stop` 在引擎侧只置会话闭锁并触发尾音 ASR，不置 `close_after_chat`；引擎侧零代码改动。

**休眠残余闭账（2026-10-11）**：human 2026-10-10 触点①裁「永远不休眠」（决策 29）——设备 Idle 态恒持活 WS 常驻在线，`alert_skip reason=no_online_device` 离线驻留窗口消除。常驻连接 modem 省电档（LOW_POWER/BALANCED）以 WS keepalive 长稳为准取低档，结论待真机观测冻结（RC-B6；观测前提随本批改变——会话收尾后不再降 LOW_POWER，「收尾后 5s 的 LOW_POWER 窗口」消失，口径需在实现包真机轮重定）。

### 6.5 幂等与一致性
**在哪侧：提醒链路两端。** 幂等 id = 确定性散列（schedule 条目+档位+事件日期），脚本首次生成、跨重推/重算不变（ADR-002）；设备接收即入易失 known-id 集合（仅防重复入队）；回执出队 = 渲染即发（渲染即确认）；同 id 重推两态分处（已渲染→补回回执；排队未渲染→去重等渲染）；pending.json 临时文件原子写。重试 = 60s 超时重推、单档上限 3、不做重连即重推、过期静默作废。

**积分链路的两类去重分离**：
1. **传输幂等**针对同一逻辑命令的重试。channel adapter 为命令提供稳定 `command_id`；QQ 取平台消息 id 加命令序号，语音由 front 以连接/会话和相关回合序号建立。points.py 在同一锁临界区查询并保存命令回执，同 id 重放返回首次结果，不新增分录、不递增 revision。新的用户回合即使文案相同也必须使用新的 command_id，不能借传输幂等扩大去重窗口。
2. **短窗语义去重**针对 S-F6.3 AC5 的重复表达。points.py 以可注入时钟判断短窗（起步值与调优定数的权威 = requirements S-F6.3 AC5，调优后回填），以相同正负分值和保守归一化后的事由匹配；归一化只去空白/标点、统一全半角和不改变事由的时间前缀，不引入模型相似分或模糊阈值。命中后返回“已记过”回执和当前权威余额，不新增分录；它与 command_id 无关，窗口外同文案仍是合法新命令。**扣分同族适用**：短窗匹配按 signed delta（负值）与保守归一化后的事由，`deduct_points` 与既有 `add_points` 共用同一条去重路径、零新机制（历史 `redeem_points` 已传负值，形态不变）。若真机验收证明「事由相近」需要更宽的模糊语义，回 /arch-change 评估，不在 Pod 内自调相似度。
3. **分页一致性**采用 `(occurred_at, id)` 时间倒序 keyset 游标，不用 offset。游标携带最后一条排序键与 revision；插入或删除使 revision 变化时回最新首页并要求设备重置分页缓存，防止跨版本重复/漏项。每页 total 始终为当前全量分录数，items.length 不顶替 total。
4. **确认环 pending 意图（`261128-points-freeform-deduct`，ADR-022）**：扣分确认环的 pending 意图按**连接**持有——不落盘、不进 `points/state.json`、不跨连接恢复；`command_id` 是唯一键；超时（起步 10 秒，真机调优定数后回填本节）即丢弃并注入一句轻回应。它与第 1 条传输幂等是**双层、互不替代**：pending 管「孩子有没有确认这一次扣分」（**写前授权**，未确认则永不进执行器），command_id 回执管「同一次逻辑命令的重试不重复落账」（**写后幂等**，执行器内）。两层各失效一次即产生真实缺陷——只有 pending 无回执 = 网络重试重复扣分；只有回执无 pending = 未经孩子确认即落账。设备只回传 `command_id` 与决定、**不回传数值**（points / reason / balance_after 一律以 front 持有的 pending 为准），故设备侧无法伪造一笔金额或事由不同的扣分；不在 pending 集合内、跨连接伪造、或超时后迟到的回执一律拒绝且不落账。确认环只在发起它的那个语音回合内有效，断连即丢弃、不补发、不在下一次建连时重弹（§5.2 ⑥C）。
5. **宠物面两类写入的幂等（`261213-electronic-pet`，ADR-023）**：① 宠物购买与扣分共用同一套 pending 机制与 command_id 回执（第 4 条与第 1 条的双层照用）——购买入口在同一临界区内复核判据、追加分录、更新宠物状态并保存回执，同一 command_id 重放返回首次结果，既不重复扣分，也不重复改变状态（否则「玩两次变脏」的计数会被一次网络重试多加一次）。购买在传输幂等检查之后**跳过第 2 条的短窗语义去重**：小伴吃饱但无聊时连买两次牛奶，第二笔是孩子的真实意愿，不是重复表达；防重复扣钱靠确认环与各自的 command_id。pending 里多记一个种类与商品 id，金额仍以 front 持有的 pending 为准、设备不回传数值。② 讲故事加分以故事 id 加前缀作传输幂等键，同样在传输幂等之后跳过短窗去重——两篇故事十分钟内先后入册各加 1 分是需求（S-F7.3 AC3）。这两个豁免面只开给购买与故事加分两个入口，既有加分、扣分函数的去重路径一字不动，语音记账不得使用。

### 6.6 可观测性
三日志源：设备串口（COM5，被动 watch / 复位捕获纪律）、front systemd 日志（K6 结构化 + correlationId）、引擎 docker logs（补丁标记行；部署面异常现由 `engine_patch_check.py` 核验并经告警闸推 QQ）。

设备侧诊断日志**常开落板端 SD 卡**（`/sdcard/logs/KPLOGnnn.TXT`，8.3 名、512KB × 32 个、目录总量 16MB 封顶、循环覆盖最旧；采集 = `esp_log_set_vprintf` 钩子链式转调原 vprintf，串口输出不中断；含 STT / LLM 对话原文，human 2026-10-18 有意识接受，见决策 24 注记）——这是「设备串口」同一 `esp_log` 流的留存副本，**不新增第四个源**；用途 = 设备脱离串口独立运行时事后回看。它与**业务日志**（家长知情权 = OpenClaw 侧完整日志）是两个概念——业务日志不落板、语义不变。日志内容增强（`261022-diag-log-content`，2026-10-22）：每行落卡日志带墙上时间前缀（SNTP/RTC 已同步 → `YYYY-MM-DD HH:MM:SS`，未同步降级 `BOOT+<ms>ms` 标注；低频任务预格式化缓存 + 钩子只拼接），并覆盖五类语义记录面——页面跳转（PAGE_SWITCH from→to + trigger）、设备状态机跳转（含被拒转移 state_reject 补打）、按键事件语义名、SystemInfo 周期噪声降频（10s→60s）——落卡管线口径（8.3 名 / 512KB × 32 / 16MB 封顶轮转）不变，验收锚 `[DLG-A1]-[DLG-A6]`。

关联法与已知坑（wire capture 因 permessage-deflate 不可用）见 kidpal-live-smoke-debug / kidpal-serial-monitor skills。派发观测缺口（dispatch-stamp 无模型/token 分项）= ARQ-260909。

### 6.7 记忆写入范围与画像

**在哪侧：记忆子系统（§5.1.2）+ OpenClaw 侧插件接线（跨 front / 引擎 / OpenClaw 的部署面行为）。**

**记忆写入范围（类级规则，以已验证行为为准）**：生产记忆接线 = OpenClaw 上游插件 `@honcho-ai/openclaw-honcho`（经 OpenClaw 自有插件管理器安装、pin 版本），采集（落消息 / 抽 observation）与注入（`before_prompt_build` 画像）按回合钩子**全局生效**——插件没有「仅携 `user` 的回合才入库」这类逐回合判据（2026-10-23 实况；2026-10-22 初版按「请求是否携 `user` 即是否入库」的写法源于探针配置缩略式的误读，已废止）。写入边界按**内容归属**定义，分三类：

- **孩子的原话**——无论承载它的是孩子真实聊天，还是设备为孩子运行的流程回合（故事整理、卡壳引导等）：照常记入、照常参与记忆。一次性回合自 2026-10-24（R7/OQ-4）起统一携 `user=<device_id>` 落同一设备 session 键族，归属差异只体现在**内容**，不体现在会话归属；
- **小伴或系统生成的回复产物**——整理成篇的故事、引导语、叙事生成文本等：可以留存于记忆存储，但不视为孩子说的事实、不据以形成关于孩子的结论；
- **平台内部系统回合**——cron / 心跳 / 记忆巩固与叙事生成等由平台自身调度、孩子没有开口的回合：内容不进画像。**类级规则**（下表为实例枚举；新回合形态入册前须实测其写 / 读行为，按实测入表）。类级边界自记忆子系统上线（2026-10-22）起对新增回合生效；历史语料照记（见下「历史 backfill」）。**类别优先于内容**：平台内部系统回合即使正文夹带孩子旧原话片段（dreaming 的叙事素材即此类），整回合仍不入画像——那些片段在原始对话回合里已各自记过，不因被后台回合二次引用而计入。

「记忆巩固」一词在两类系统里指向不同对象，**不可按词面一刀切**：OpenClaw `memory-core` 的 **dreaming** 是「被当对话捕获的后台子回合」（每相位在素材满足时跑一次写梦境日记的 subagent turn，其 user 消息 = 叙事指令 + 真实对话片段），属本类排除对象；Honcho 自身的 **dream**（omni / `card_refresh`）是**服务端巩固机制**——不采集新回合，只对已入库消息做 deduction / induction、产 conclusions 与 peer card，属合法记忆机制，不在「内容不进画像」的排除范围。

**现行机制与界限（两把杠杆）**：① **采集侧的分类排除** = 插件 `isSystemRun` 三条件（`classifySession === "cron"` / `trigger ∈ {cron, heartbeat}` / `provenance === "internal_system"`）+ `captureSystemRuns=false`（默认）——它按会话分类工作、不是内容判据，只覆盖 cron / 心跳 / 显式 internal_system 三类；② **`noisePatterns` 已退役**（2026-10-24 R7/OQ-4：一次性回合不再整条丢消息；live 实读为 `[]`），不再是边界件。dreaming 是①的**已知实例**：其 session key `dreaming-narrative-memory-core-v2-<phase>-<hash>` 不命中三条件、落 chat 分支被当普通对话采集（2026-10-25 实测占 owner 最近 100 条结论窗口 13/100）；现行防线 = **生成器被全局关闭**（`plugins.entries.memory-core.config.dreaming.enabled=false`，`261025-openclaw-dreaming-disable` 部署 + 2026-10-26 数据清理，清理后窗口 0/100）——**关的是生成器、不是采集分类**；重开 dreaming 即复发（重评触发与整体重开口径见该部署声明 `_note`）。

下表是类级规则的**实例枚举与实测归属**（完整枚举由本节承载，S-F5.1 AC5 所引「完整枚举由架构文档定义」即此表；以实测为准、不按设计意图推定）：

| # | 回合 | 触发 / 承载 | 实际记忆行为与残余 |
|---|---|---|---|
| 1 | 卡壳引导回合 | front 一次性 LLM（`_openclaw_chat_once`；user 消息 = 恒定包装「孩子到目前为止讲的内容：…\n\n【设备自动指令，不是孩子说的话】孩子停顿了，请按指令给一句轻声引导。」；携 `user=<device_id>`） | **入库、照常参与记忆**（孩子原话照记；指令句前带机器标记，该部分的派生残余与处置状态见（四））；模型回复落库、只产 agent 侧结论（见（二））；读侧画像照常注入（见（一）） |
| 2 | 忠实整理回合 | 同上（恒定包装「孩子讲的内容：…\n\n【设备自动指令，不是孩子说的话】请按指令把这段话忠实整理成一篇。」；携 `user=<device_id>`） | **入库**：孩子原话照记；整理产物 = 小伴生成的回复产物，留存于记忆存储但不据以形成关于孩子的结论；读侧仍注入孩子画像——整理回合可能被画像「带跑」（忠实性质量风险，真机抽检 3–5 例）；同一段内容先进引导、再进整理 = 两遍入库（见（三）） |
| 3 | 提醒到点语义回合 | OpenClaw cron → **main** agent 产 `semantic.json` | **排除**（平台内部系统回合实例）：cron 会话分类 + `captureSystemRuns=false`（默认）；其 user 内容是机器生成的任务提示、不是孩子原话 |
| 4 | 提醒三档机械脚本 | `reminder_schedule_lib.py` | 不适用（无 LLM 回合） |
| 5 | 家长 QQ 录入 / 查日志回合 | QQ 通道 → main agent | **消息照常落库**（残余）；家长回合按 `senderId` 归独立通道 peer（插件默认 `per-sender` 策略，不污染家庭 owner 画像）——它既不属于「孩子的话」也不属于「平台内部系统回合」，是类级边界之外的**第三类（家长侧）**；家长内容可被 `honcho_*` 工具（如跨会话检索工具 `honcho_search_messages`）检索到的风险待部署轮实测，未闭合前按未闭合风险记账 |
| 6 | 故障 / 兜底固定文案 | front 固定安抚句 / 引擎 `system_error_response` | 不适用（无 LLM 回合） |
| 7 | 记忆巩固 / 叙事生成（`memory-core` dreaming） | OpenClaw `memory-core` 插件后台 subagent turn（session key `dreaming-narrative-memory-core-v2-<phase>-<hash>`） | **平台内部系统回合实例，但采集侧无排除机制**（key 落 chat 分支、`isSystemRun` 不命中）——现行处置 = 生成器全局关闭（2026-10-25 部署 + 2026-10-26 数据清理，owner 最近 100 条结论窗口 13/100 → 0/100）；重开 dreaming 即复发 |

（记录语境期间引擎侧本就无 LLM 回合〔ADR-013 读法乙〕，不在枚举内。表外的 Honcho 自身 dream（omni / `card_refresh`）不是回合、是服务端巩固机制，见上文「记忆巩固」两类区分。新回合形态入册前须实测其写 / 读行为，按实测入表——**以实测为准，不按设计意图推定**；front / QQ 两行的部署轮实测随验收包落盘，与本表不符时以实测为准回填。）

**残余与未闭合申报**（human 2026-10-26 裁「按现状记录、本批不修实现」；需求面同口径申报 = S-F5.1 补充规则「已知残余」，本条不重复展开）：

- （一）**读侧画像注入不区分回合**——`before_prompt_build` 对所有回合统一注入，写侧的内容归属不改变读侧行为；凡进入记忆库的内容都可能经 representation / 检索回到后续回合的上下文。
- （二）**入库 ≠ 归属**——模型回复（assistant 消息）照常落库并产 agent 侧结论（`agent-kidpal`），但观察者扇出按 role 判定，assistant 消息不进 owner（孩子）画像；「留存于记忆存储」与「据以形成关于孩子的事实结论」是两件事，设备流程回合的回复产物同此。
- （三）**引导 + 整理双回合重复喂同一段孩子内容**——消息库两遍、observation 可能重复膨胀（检索质量面；261024 批申报，部署轮看检索）。
- （四）**包装指令被抽成过程性结论（机制修复已部署，成效待线上验证）**——结构性成因未变：设备流程回合的 user 消息仍是孩子原话与机器写的整理 / 引导指令拼成的**一条**消息，以 user 角色入库（拼装在 `server/gateway/front/front_app.py` 的 `_organize_and_archive`〔整理回合〕与 `_story_guide_round`〔引导回合〕两个函数内；指令句仍在 user 消息末尾，消息仍携 `user=<device_id>`），而 deriver 按 role 而非 authorship 扇出——所以在下述修复经线上验证通过之前，指令部分**仍可能**被抽成「孩子要求整理成文」一类过程性结论（此前的 live 实证：2026-10-26 实测 owner 侧 6 条，2026-12-12 清理前增长到 37 条）。**已落地的机制修复**（实现包 `261212-oneshot-wrapper-machine-marker`，2026-12-12 合并并部署）：机器写的指令句之前加了显式标记「【设备自动指令，不是孩子说的话】」，标记紧贴指令句、与之同行，使机器指令与孩子原话在消息内可以机械区分；首行标签与孩子原话素材不动。配套的回复侧防护由同一文件的 `_strip_oneshot_machine_marker` 承担：模型若把标记字面抄进回复，front 在引导语播报之前、在整理产物切分标题与正文之前，先把标记字面去掉、保留其余内容——标记不进入面向孩子的输出，也不写进归档的故事。**成效尚未经线上验证**：deriver 是语言模型，标记只是提高它正确归因的概率，没有机械保证；验证通过之前，本条按未闭合的残余记录。观察窗约 7 天，自 2026-12-12 部署起算，至约 2026-12-19；判定归主线程部署轮，判据如下。样本取足：3–5 例真机记录会话，其中至少一次出现卡壳引导；带标记的一次性回合消息入库不少于 5 条，其中整理回合不少于 3 条。产出质量没有退化：故事仍是首行标题加正文分段，引导语与故事正文都不含标记字面；出现退化即回滚。正向对照成立：deriver 对这些消息产出了至少 1 条关于孩子内容的结论，用来排除「deriver 没有运行所以没有新增」造成的假通过。在以上前提都满足时，新增的过程性结论为 0 条才算通过；计数看全库，不限于来源为带标记消息的结论——消息库里还有不带标记的历史一次性回合消息（2026-12-12 实测 80 条，承载孩子原话、不作删除），仍可能派生同类结论。样本或正向对照不足则无法下结论，交 human 决定延长观察还是接受风险。**存量与兜底**：清理前存量的过程性结论 37 条已于 2026-12-12 删除，删除前已导出备份；观察期内若再现，按固化的运维清理流程 `.claude/skills/kidpal-honcho-memory-cleanup` 处置——这是兜底，不是根治。**后续动作**：验证通过后，本条才改写为已闭合，并结项 debt 条目 `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`；验证不通过则回滚该实现或改走其余修复路径，两份规格文档同步改写。
- （五）**缺席 `device_id` 时的降级**——一次性回合取不到设备身份时不携 `user`（`front_app.py` 的 `_organize_and_archive` 与 `_story_guide_round` 两处条件传参；日志 `oneshot_user=absent` 见 `_story_guide_round` 与 `_story_finish_session`），OpenClaw 回落「每请求随机 session + 调用方自携带历史」（ADR-015 ③）；插件采集与注入仍全局生效——**降级的是会话连续性，不是记忆排除**。
- （六）**多腿归属单设备 MVP 口径**——设备身份取第一条携 device-id 头的会话腿（`_legs_device_id`，函数文档逐字申报该残余）；单设备 MVP 成立；多设备时按第一条腿归属会出错，多设备身份体系立项时解。
- （七）**`subagent:*` 家族未闭合**——插件 `classifySession` 把 `subagent:` 前缀单独分类，但 `isSystemRun` 不排除，当前无机制保证其不入库（无命中数据，如实申报未闭合）。运维防线 = 部署 runbook §9 升级盘点（`dreaming-narrative-*` / `cron:*` / `heartbeat:*` / `subagent:*` 四家族必须为空）；命中即采集策略漂移，先盘点、机制修复另立实现批。
- （八）**类级边界在现有实现面无管线机械闸**——可判的只有两层：① 静态配置实读（`openclaw config get` 核 dreaming 叶与插件配置键）；② Honcho 会话家族盘点（运维轮）。Phase 1 只有运维观测、无管线机械闸（requirements v1.68 S-F5.1 可行性行 🟡）。

**记忆身份**：记忆库内 peer = 家庭单 `owner`（另有 agent 侧 `agent-kidpal`）；设备身份体现在 **session key 家族** `agent:kidpal:openai-user:<device_id>`——每设备一族会话，换设备 = 新 session 家族（会话连续性重置），**画像仍为家庭单 owner、不按设备隔离**（§1.3）。一次性回合（引导 / 整理）自 2026-10-24 起同样携该 device 身份落同一 session 键族；身份无法确定时的降级见残余（五）。

**画像边界（AC3 / AC4 抽取边界，三层纵深）**：① **来源门** = 上文的类级规则与内容归属（孩子的原话照记；机器产物留存但不据以形成关于孩子的结论；平台内部系统回合不入画像）——读侧注入不区分回合、模型回复落库为已申报残余（见（一）（二））；② **抽取策略** = deriver 只抽「孩子世界的事实」（喜好 / 宠物 / 同学 / 经历），家长隐私信息（姓名 / 联系方式 / 家庭安排）不产 observation——策略承载首选 Honcho deriver 侧的提示配置；若自托管版本不支持自定义 deriver 提示，退回「持久化前消息侧过滤」；③ **注入边界** = representation 注入前的类别过滤（低置信 / 敏感类不回注）。验收判据 = seeded 负向探针集 100% 零命中（NFR-PRIV-1）；三层任一失守即不达标。P3 实测成形后回填本小节。

**历史 backfill**：2026-09-30 前 `session-corpus` 全量照记（human 2026-10-22 裁：不分回合性质、含第三方姓名）；幂等可重跑、前后计数报告、清库回滚（实现归 P4）。

**删除语义**：NFR-PRIV-1 —— 运维面手工删除记忆画像与 observation / 消息存储；不删 OpenClaw 完整日志、历史补录源语料、设备诊断日志（各按既有接受口径保留）。

**降级**：记忆服务不可用 → 本轮无画像注入、对话与回复照常（不阻塞、不静默重试风暴）；记忆失败不进 §6.3 的用户可见兜底（用户无感知）。

---

## 7. 接口与契约（指针，不抄细节）

> ← 收编自旧 §4；CDQ-260902 已 CLOSED（2026-09-03 human 批四题，契约重写原子落地）。

数据格式与端云接口的单一事实源 = [docs/contracts/interface-contract.md](contracts/interface-contract.md)（契约变更走 /arch-change loop，合并过机械凭据闸 pre-merge-escalation-gate.mjs——261015 批起无人签门）：

- **笔顺 JSON（D3）**：已定稿——makemeahanzi，strokes SVG path + medians 骨架点；数据源与板端渲染要点见 §5.1.1 查字组件与 [notes/](notes/)；
- **display 统一响应块（E1）**：`{view, data, speech_hint?}`，**10 view 白名单**（`261103-star-points-story-cover` + points_home/points_ledger，`261128-points-freeform-deduct` + `points_confirm` 扣分确认覆盖层帧；完整载荷由 front 单源产生，add_points/**deduct_points**/**buy_pet_item** 为 front 截获执行的薄意图——`redeem_points` 已随 261128 退役；`261213-electronic-pet` 零新增 view，宠物状态走 `home` 的可选键 `data.pet`、购买确认走 `points_confirm` 的可选商品键）；引擎剥离 → front 校验（V27）→ mcp 下发；control 动作表已含 `start_recording`（CDQ-260902 落地）；
- **课表 MD（B1）**：YAML frontmatter + 三区块表格；`remind_before_min` 已随三档阶梯废止；
- **契约决策账**：契约相关未结项的状态唯一权威 = [docs/debt/contract/](debt/contract/)（一条目一文件 + 生成件 [INDEX.md](debt/contract/INDEX.md)）；本档不再内嵌逐条状态，防内嵌清单与账本再漂移。唯一例外 = 「音量调节」control 动作（requirements v1.44，§5.1.1 MCP 工具面）**仍在办**——debt 账本全域查无此条目（2026-10-19 grep 实测），本档保留此一行作可见性锚防丢账，随下次契约门处置后连本行一并删。

---

## 8. 风险·技术债·开放问题

### 8.1 架构风险与技术债记账（明知而暂欠的）

| # | 风险/债 | 影响 | 缓解/接受 | owner |
|---|---|---|---|---|
| 1 | 引擎部署副本补丁漂移（bind-mount 覆盖官方镜像 core/） | 镜像更新即丢补丁或语义不匹配 | 每日与部署时 `engine_patch_check.py` 机械核验（挂载在位 + 字节一致）+ 告警闸推 QQ + 升级前对上游 diff；ARQ-260907 已闭环，残余 = 核验只证字节与挂载、不证与新引擎内部 API 的语义兼容 | dev-loop 运维面 |
| 2 | live 五齿留红：L4 渲染回执未达（设备仅回 ack:false 受理帧，疑 `mcp_server.cc` 判定门未生效） | 提醒出队机制 live 不完整 | 已如案登记（260911 review-packet）；Phase 1 修复 | dev-loop |
| 3 | 设备闲置 ~3 分钟休眠断连 → `alert_skip` | 提醒不可达窗口 | **已闭账**：human 2026-10-10 触点①裁「永远不休眠」（决策 29）——服务端/网络侧断自动重连（261010 包）+ **会话收尾不再拆通道、常驻由 front 心跳与设备自愈巡检承载**（本批，ADR-019，2026-11-16）；261010 的「会话收尾常驻重建」补丁随本批退役（历史不删、只标取代）；电池续航代价随裁定接受 | 已闭（原 owner human） |
| 4 | 查字冷启动 ~109s（DeepSeek 侧生成慢） | NFR-PERF-2 黄灯 | char_cache 预热已缓解一部分；流式/异步优化 = Phase 1 修复优先项 | dev-loop |
| 5 | live 查字链路缺陷两件（2026-09-15 真机串口实证定位，原「链路不可跑」结案）：① taskLVGL 栈溢出——CustomLcdDisplay 自建 lvgl_port_init 用默认 7168 栈 < char_page 动画帧（pts/sc/toks 256 点局部数组 ≈6.5KB）需求，panic 实证两轮；16K 一次性补丁真机验证有效（烧在 `custom_lcd_display.cc:104`，跳过流程如实记录）。② 板端 SVG 解析器（`char_stroke.c`，U 冻结合约）缺 C 命令支持——makemeahanzi 数据含三次贝塞尔 `C`，勇 9 笔中 6 笔被 `default: return -1` 整笔丢弃、示范字残缺 | S-F3.1/3.2/3.3 示范字不完整；崩溃已消（补丁）、残缺未修 | 正式修复走 dev-loop：char_page 预解析去栈 + 栈定容（①）+ `case 'C'` 三次贝塞尔采样 + acceptance 补 C 用例（②）；补丁行随包收编 | dev-loop |
| 6 | F2 改名对账四项 + 键路由对账六项 + 电量 ADC 三处未接 + 思考态零调用（均【修复项】） | 文档与代码的漂移已成片 | requirements §2.3/F2 ⚠️ 对账清单 + §5.5.4；随 Phase 1 各阶段接线 | dev-loop |
| 7 | `server/deploy/README.md` prompt 现状曾写 v3、arch 曾写 v4（两处散文漂移） | 部署指引误导 | 已随 260925-prompt-v7-round-routing 收敛：README prompt 节改指针式（沿革归 carrier 唯一副本），arch §5.1/§5.5.5 刷新 v7【已闭合】 | dev-loop |
| 8 | 逐笔念笔名试点期笔名错误率未成批核验（requirements v1.55 恢复；「勇」单字零错误 = 唯一实测点，笔名由 LLM 自由生成、无权威数据源兜底） | LLM 猜错笔名 = 教学事故（孩子照错的学） | 试点期扩常用字样本人工核错误率；不达标 → 回退纯引导语或接权威笔名数据源 + D3 契约扩展 `stroke_names`（走契约门） | human（试跑采样）+ dev-loop（数据源方案） |
| 8 | OpenClaw live 恒 `Intent:nointent` 拒收 tools 数组，根因未查 | 引擎工具调用面退化 | ARQ-260907-openclaw-tools-rejection-rootcause | architect+dev-loop |
| 9 | 对话历史跨 UI 会话累积（决策 21 连带） | 上下文污染 or feature，未定 | human 拍板；结构级备选（方案二：接入网关对设备常驻连接、引擎按会话起停）留 Phase 1。**已闭账（2026-10-22，`261022-device-memory-prompt-overhaul`）**：定性 = feature（跨会话连续性 + 记忆画像的底座），决策本体 = ADR-015；上下文污染的重放双源风险由「引擎只发新回合 + 持久会话单一权威」结构性消除；残余 = 历史增长 / 压缩成本（见风险 14）。决策 21 所列结构级备选（方案二：网关设备腿常驻、引擎腿按会话起停）随 ADR-015 承载定案失效。 | human |
| 10 | 1bpp CJK 字号下限实测（原「16px 以下未实测」） | **已闭账**：14px 下限已实测定案，不再悬置 | 2026-09-15 九档真机对照 + 2026-10-28 复测在案；NFR-READ-1 的 14px 下限语义不变，ARQ-260831-small-cjk-1bpp-readability 已按 `261028-font-typography-scaleup` consumed-by 结项 | 已闭（原 owner 真机字体任务） |
| 13 | 记忆子系统单点（Honcho 五容器与 ECS 同机；画像 / 消息库在本机 postgres） | 故障 = 无记忆（对话不阻塞）；数据损坏 = 画像需自消息库 / backfill 重建；删除 = 运维手工 | 降级语义 §6.7；备份 / 恢复形态 = 不备份、靠消息库 / backfill 语料重建（human 2026-10-22 裁 OQ-10；重建源 = session-corpus 源语料 + OpenClaw 会话存储；重评触发 = 重建不可接受 / 家长提出恢复诉求）；数据不出网（NFR-PRIV-1） | 运维面 |
| 14 | 持久会话历史增长与 auto-compaction 成本 / 质量（ADR-015 连带） | 长会话 token 成本；压缩后早期细节可能丢失（长期事实另存于记忆画像，兜底） | P2 上线后观测；压缩默认 safeguard（参考实现 `docs/concepts/compaction.md`）；必要时调 `keepRecentTokens`；**共享短上下文的增长控制权威（本批，ADR-019）** = OpenClaw `session.maintenance`（live 已 enforce：pruneAfter 14d / preserveRecent 30d / maxEntries 300 / maxDiskBytes 40mb，见 `server/deploy/261114-openclaw-session-maintenance/`）+ 自动 compaction；引擎 RAM `Dialogue` 在长连接下无裁剪（`dialogue.py` 全文零窗口逻辑）但不进 LLM 请求（`_kidpal_turn_messages` 只发会话级前缀 + 本回合尾部），∴ 增长面是每连接数十 KB RAM 与日切时一次 `save_memory`，不是 token 成本 | dev-loop 运维面（观察项） |
| 15 | 离线期长重试功耗（本批，ADR-019） | 每 60 秒一次 TLS 握手尝试持续耗电 | 封顶 60 秒稳态 + 后台 task 不阻塞主循环 + 守卫三条件保证只在真离线时活跃；真机量一轮离线 30 分钟电量差回填 | dev-loop 运维面（观察项） |
| 16 | 心跳流量与日志噪声（本批，ADR-019） | 约 115 KB/日下行；设备侧若无 no-op 消费分支则每 30 秒一条 `Unknown message type` 警告冲 SD 日志 16MB 轮转预算 | 间隔可部署面 env 调；设备侧消费分支列为验收断言 | dev-loop |
| 17 | 引擎 24h 兜底断连成为唯一剩余重建窗口（本批，ADR-019） | 每日一次服务端侧断 + 一次 bootstrap burst（约 15 秒后台流量）+ 一次 `mem_local_short.save_memory` flush | 裁为接受（副作用良性：同时是引擎 RAM `Dialogue` 与本地记忆总结的天然日切点）；设备 A 路径自动重连已覆盖 | 运维面（观察项） |
| 18 | 记录会话空累积结束后 ≤10 秒的引擎抑制窗（本批，ADR-019，门 1 F-01 回修） | 该窗内孩子立刻换会话开口，首句可能被 `_kidpal_record_context` 抑制 | accepted residual：窗口上界 = 冻结常量 `PENDING_STOP_SECONDS=10.0`；触发需三件同时成立（空 accum 结束 + 10 秒内换会话 + 立刻开口）；后果 = 一次话语被抑制、再按一次即恢复、无数据损坏无错归档；**不得用提前释放消除**（会复发 261022 孤儿幻听缺陷）；重评触发 = 真机实测频繁命中 → 回 `/arch-change` 评估缩短常量，改值须回 planner 重冻结 | dev-loop（观察项） |
| 11 | shim 退役遗留：ECS 停服 + 8080 安全组未清 | 攻击面残留（探针已证不可达） | teardown 证据待补 | dev-loop |
| 12 | 验收齿可合法弱于契约（同族 ≥6 包）+ 跨包行为无显式 owner | 齿绿而契约未兑现 | ARQ-260911-tooth-strength-below-contract / cross-package-behavior-owner-gap | architect |

> 治理类未结项全景见 [docs/debt/gov/INDEX.md](debt/gov/INDEX.md)（debt 账本 gov 域；原 ARCH-REVIEW-QUEUE.md 已撤销，261019 批），本章只记架构相关面。

### 8.2 开放问题

1. ~~多轮会话连续性~~ **已定案（2026-09-11 V21 探针实证）→ 2026-10-22 再次定案（取代）**：2026-09-11 定「stateless 不续、**每轮透传历史**续」；2026-10-22 `261022-device-memory-prompt-overhaul` 起取代为「引擎请求携 `user=<device_id>`、只发本回合，OpenClaw 按标识维护**服务端持久会话**」（决策本体 = ADR-015）——旧路线承载方案关闭；契约 §四「会话连续性承载」同批改写为定案记载（ARQ-260902-multiturn-continuity 已于 2026-10-12 关闭，本批只清契约字面残留）。
2. **AEC 实测调优**【二期】：喊停误触发/漏触发阈值（机制侧 §5.1.1 音频组件；需求侧 requirements §2.1）——2026-09-13 定不纳入 Phase 1 后不再挡路。
3. **证书生命周期相位对账**：OTA vs 首期续证（ARQ-260902-cert-lifecycle-deadlock）——证书形态已定（≥10 年 + 轮换脚本 + 告警），human 已裁 accept-as-risk。

---

## 9. 演进路线（as-is → to-be）

> 架构侧演进视角；开发推进顺序权威 = requirements.md §6（Phase 1 六阶段：阶段五 = 星星积分本 + 故事封皮导航，`261103-star-points-story-cover`；阶段六 = 电子宠物，`261213-electronic-pet`）。

**as-is（MVP 已建基线，22 包 closed + happy-flow-host-capture 在办）**：方向 B 端云四层链路 live 全通（listen→ASR→TTS→音频下发 0 断链）；shim 退役、front 唯一公网入口落地；引擎 fence 剥离补丁 + front 校验 relay live；提醒 cron→pending.json→推送链路 live（L3 绿、L4 回执留红）；四页旧形态渲染（HOME→CHAR→SCHEDULE→STORY）；prompt v4 版本化接线；证书/overlay/secrets/cron 运维面就位。

**to-be（Phase 1 结构变更）**：① 键路由按 layer_top 与子页状态分流，KEY 长按逐层返回，单双击消歧覆盖 P4 故事列表与 P3 积分主页；② 60s 问答会话 timer 生产者接线，记录会话继续沿 §5.2 场景④；③ 思考态渲染接线；④ 查字保持会话内覆盖窗，不占主页面页位；⑤ display 周网格与首页数据保持 front 单源；⑥ 在既有故事控制与会话语境之上新增积分薄意图、points 两个 view、删除与分页私有帧；⑦ L4 渲染回执与查字 live 修复继续按既有登记推进；⑧ 主页面改为首页→课表→P3 积分本→P4 故事封皮四页循环，积分账本由 points.py 单 writer 承载，故事列表/阅读下沉 P4 子页并复用 story_list.total 作封皮计数。实现顺序以 requirements §6 阶段五和 K0→K5 串行切片为准。

**二期触发条件**：语音喊停（AEC 阈值实测就绪时）、品牌唤醒词「你好，小伴」（WakeNet 模型替换）、OTA（证书相位对账先行）、机械内容过滤层（合规需要时）、多设备（token 形态切换）。**重构触发**：引擎镜像升级 = 补丁漂移核对；需求重基线 = portfolio 重切（committed 条款）。

---

## 10. 决策记录

**2026-09-14 起，新架构决策一律登记 [ADR.md](decisions/ADR.md)（append-only，五件格式）；本节以下为 MVP 时代决策历史档，冻结不再新增。** 产品级休眠裁定（决策 29）经 human 触点①显式指示随 dev 包 261010-device-reconnect-on-server-close 落本表，为既定例外。决策 20 的实施级修正见 ADR-002（提醒生产侧混合分层）与 ADR-003（出音链路借引擎既有音频链）；版本化制品接线不变式见 ADR-001（历史档正文保持原文，本档不内嵌 ADR 注记）。历史档内「本文件 §x.y」「§2.9 / §2.10 / §3.1」等自引用均指**迁移前旧版编号**，非本档现行编号；历史档中的「设备腿 / 引擎腿 / 脑腿」为链路分层旧称谓，现行 = 设备端 / 接入网关 / 引擎服务 / 编排大脑（见 [glossary.md](glossary.md)）。映射表见 [notes/arch-restructure-skeleton.md](notes/arch-restructure-skeleton.md)。

1. **顶层定位**：**OpenClaw 作编排层+主 Agent（大脑/记忆/工具），板子只作"会说话的显示器"终端**。所有数据/逻辑/记忆在 OpenClaw（课表存MD、故事存MD、笔顺由OpenClaw按格式输出）；板子只收音/放音/显示/按键。
2. **技术路线**：**基于小智(XiaoZhi V2.1.0) 二次开发**（官方已移植本板，含 AFE唤醒+AEC+VAD、全双工音频、显示、Wi-Fi、Opus、LVGL）。换后端接 Aliyun+OpenClaw + 重做 UI + 加业务。
3. **端云划分**：本地做**实时音频处理**（AEC/VAD/唤醒/喊停检测/会话管理），云端做**语义理解**（ASR/意图/对话/TTS/业务）。
4. **服务端架构**：**薄桥 shim（FastAPI ~200行，唯一公网入口）+ OpenClaw 自带 OpenAI 兼容 API**。OpenClaw 网关有 `POST /v1/chat/completions`（默认关闭，开启即可），跑完整 agent（意图/会话/读课表MD/存故事/查字/记忆/工具全包）。**业务网关/CRUD/意图层零自研**。shim 只做 ASR/TTS HTTP 口子 + 设备鉴权 + 提醒轮询。⚠️ **已被决策 9/18 取代**：方向 B 转官方小智服务端网关，HTTP shim 退役为已验证台阶（本文件 §2.2「迁移与既有资产」）。
5. **OpenClaw 部署**：阿里云成都 ECS（公网 ws://8.137.91.16:18789 已验证通，内网 172.26.11.60）。shim 与 OpenClaw 同机，loopback 调用，真 token 不出内网。
6. **ASR/TTS**：放 OpenClaw 机器（faster-whisper + edge-tts，待装），经 shim `/v1/asr`、`/v1/tts` 暴露。⚠️ **已被决策 19 取代**：ASR 云优先（faster-whisper 弃选）；edge-tts 保留为网关 provider。
7. **语音交互**：**按一下 KEY 启动会话**（≈唤醒词体验），免提连续对话，60秒超时/说"拜拜"/再按键 结束。二期加 WakeNet 唤醒词。⚠️ **2026-09-13 需求修订**：唤醒词升入 Phase 1——双入口（按 KEY / 喊「你好，小智」，MVP 开发期间已实测），决策 10 的唤醒功耗实测相应提前至 Phase 1 阶段。
8. **语音喊停（MVP 必做）**：**本地** AEC+VAD 停播（不依赖云端取消生成）。KEY 单击打断兜底。方向 B 的 WS 通道下，`abort` 消息使云端取消生成成为补充能力（省算力，不改变本地即时停播的主地位）。⚠️ **2026-09-13 human 改判**：语音喊停不纳入 Phase 1（原 MVP 计划必做、未交付）——Phase 1 打断 = KEY 单击（100% 可靠）；本地 AEC+VAD 喊停与 abort 云端取消生成为二期，机制与端云划分不变（见 §2.4 表注、§6 风险点 2）。
9. **端云通信（2026-09-02 更新）**：**WebSocket + Opus 流式（方向 B）**——human 裁定。服务端借鉴官方开源小智服务端实现（xinnan-tech/xiaozhi-esp32-server，MIT，活跃），不逐行自研流式编排。Pod S 的同步 HTTP 链路为架构验证台阶（260829-smoke-e2e live 5/5），迁移后退役。
10. **使用形态**：**便携电池为主**（18650），唤醒待机功耗需实测（2026-09-13 唤醒词升入 Phase 1 后，此实测相应提前至 Phase 1 阶段）。
11. **语言大脑**：OpenClaw + DeepSeek，意图理解、对话、任务分发、纠正/结束判定。
12. **汉字笔顺**：✅ D3 格式定稿——makemeahanzi 数据源（已实测跑通），OpenClaw 组 JSON（strokes SVG path + medians 骨架点），板子只渲染（LVGL 绘制 + 逐笔动画）。
13. **课表/故事存储**：OpenClaw 存 MD 文件；课表录入主路径为家长端。
14. **页面结构**：**4 页循环**（首页/课表/故事/查字），BOOT 单击循环切换。⚠️ 2026-09-14 requirements v1.36：撤 P4 查字常驻页，页循环 4→3（首页/课表/星星记录本）——本条为历史口径，现状见 §5.1.1（渲染节点层）。
15. **首页内容**：时间+日期+温湿度+今日日程+电量（常显信息牌）。⚠️ 2026-09-13 requirements v1.4 重排：「接下来日程+提醒」为常显主体、环境信息退居辅助条——本条为历史口径，现状见 requirements.md S-F1.1。
16. **屏幕**：ST7305 / 400×300 / 1bpp / 45-70FPS / 无前光。按键 ×3（KEY/BOOT/PWR）。
17. **图形库**：**沿用小智自带 LVGL**（单色模式），笔顺用 `lv_canvas` 绘制。——美术元素（吉祥物/手绘框/涂鸦）不走运行时绘制，走预栅格化 1bpp 资产（本文件 §3.1）。
18. **服务端实现形态（2026-09-02 新增 + grilling 定）**：**官方 Python 版**小智服务端（xinnan-tech/xiaozhi-esp32-server；Go 社区版弃选——社区小、provider 覆盖未验证）+ 适配插件——LLM 经 OpenAI 兼容端点配置级接入 OpenClaw（`type:openai`，base_url/api_key/model 可配；**流式请求禁带 `max_tokens`**）；TTS=edge-tts（可替换 provider）；ASR=阿里云云端（云优先，见决策 19）；自写部分仅结构化下发 push helper 与提醒定时推送（各约几十行）。
19. **ASR 云优先（2026-09-02 新增）**：前期用阿里云云 ASR（Qwen3-ASR-Flash / Aliyun 流式，与 ECS 同区、按量计费+免费额度），避免前期订阅服务器扩容；兜底触发 = 额度用尽 / 隐私需求变化 / **云 ASR 流式不达标（与 VAD 切句语义不兼容）**（V23 补）→ 升级 ECS 切本地 SenseVoice（官方服务端 `fun_local`，配置级切换、无返工）。「ASR = 可替换 provider」写为架构前提。**儿童数据出网记账（human 2026-09-03 确认，V29 定）**：① 语音音频 → 阿里云 ASR（境内）；② 转写文本 → OpenClaw → DeepSeek 云（deepseek-v4-flash）；③ 回复文本 → edge-tts（微软非官方接口）——三条路径均出内网，human 已知晓并接受；原「仅 ASR 链路」措辞废止。**出网路径④ 联网搜索（human 2026-10-12 裁，v1.62 增补注记，原文①–③不动）**：kidpal agent 实时事实查询回合（天气/新闻/今日热点类）经 OpenClaw 平台联网搜索（Tavily）出网查询，human 已知晓并接受；行为口径与接受证据权威 = requirements NFR-SEC-2 ④（v1.62），本条为投影记账。**出网路径⑤ 记忆画像管线（human 2026-10-22 裁，v1.67 增补注记，原文①–④不动）**：Honcho deriver 抽 observation → DeepSeek 云（与 ② 同域，非新增暴露面）+ embedding 向量化 → DashScope（阿里云 text-embedding-v4，与 ① ASR 同供应商同信任域），human 已知晓并接受；权威 = requirements NFR-SEC-2 ⑤，本条为投影记账。
20. **提醒模型（2026-09-02 新增 + 三轮 grilling 定）**：**按区块判范围**——「学校课程表」区块不提醒（在校例行）；「每周固定课表」区块（培训班，不论周中周末，**每周重复生成**）+ 一次性安排走三段阶梯（前一天晚上 20:30 带物 / 当天早上 07:45 日程 / 事前 15 分钟——**时刻为 2026-09-02 human 修订值**，全局常量**配在 OpenClaw 侧**、不进契约）；携带内容复用课表备注列、解析规则由 system prompt 约定（契约 B1 表格主体零变更；frontmatter `remind_before_min` 字段废止、待契约门裁）；定时器 = **OpenClaw 原生 cron**（2026-09-02 ECS 实测：调度器在跑、已有 class-reminder 类任务运行记录、`cron --message` 可定时触发 agent 回合）；**脑算网关推**（OpenClaw 算三档写 pending.json、网关只到点推送）；载体走 mcp（见决策 23）；**重试到确认**（60 秒超时重推、单档上限 3 次、不做重连即重推、过期静默作废），**渲染即确认出队**（KEY/BOOT 关弹窗即出队；BOOT 同时照常翻页。⚠️ 2026-09-14 requirements v1.39 翻转：覆盖层内 BOOT = 关弹窗回原页、不翻页——本条为历史口径，现状见 requirements.md §2.3。弹窗无超时驻留、多提醒排队逐个弹（录音态例外 = 排队延后，见 §2.9）；设备易失 id 集合幂等去重）。机制细节见 §2.9。
21. **连接策略（2026-09-02 grilling 定）**：常驻连接（设备开机即连、断线重连），保提醒推送/打断可达；省电不预设优化，功耗实测后再看（决策 10 便携电池优先）。**2026-09-14 查证 + 配置级修正（PM review 驱动，human 裁方案一）**：引擎默认 120 秒无语音关闭与常驻连接直接冲突——上游 `receiveAudioHandle.no_voice_close_connect` 在 120 秒无语音时给 LLM 塞 `end_prompt` 煽情告别语、播完断连，engine-patch 另有二道 `120+60=180` 秒静默硬关兜底；而网关提醒推送（§2.9）推的是「当前在线设备腿」，设备腿与引擎腿同生共死（逐连接代理），引擎反复断连 = 推送黑洞 + 重连 churn + LLM 越权告别语（真机日志 `su-a8-keypress-02` 印证：告别播完即 WS disconnected）。修正 = ECS 引擎 `.config.yaml` 追加 `close_connection_no_voice_time: 86400` + `end_prompt.enable: false`（抄档 `.config.yaml.bak-20260914-session-timeout`，docker restart 生效）——两道超时退为 24h 纯兜底、告别语关闭，常驻连接自此真实成立。已知连带：引擎侧对话上下文将跨 UI 会话累积（当 feature 或当 bug 待 human 拍）；结构级备选（方案二）= 网关设备腿常驻、引擎腿按会话起停，留 Phase 1 评估。⚠️ **2026-10-22 取代注记（部分）**：「引擎侧对话上下文将跨 UI 会话累积（当 feature 或当 bug 待 human 拍）」已定案为 **feature**（跨会话连续性 + 记忆画像的底座），并由 `261022-device-memory-prompt-overhaul` 结构性落实——引擎请求携 `user=<device_id>`、只发本回合，上下文累积的家移到 OpenClaw 服务端持久会话（决策本体 = ADR-015）；引擎 RAM 副本降为非权威、不重放。决策 21 其余（常驻连接 / 24h 兜底 / 告别语关闭）不变。
22. **传输安全与鉴权（2026-09-02 grilling 定 + 2026-09-03 拍板回灌）**：wss + 自签长期证书——**有效期 ≥10 年**（把到期死局推出产品生命周期，V25 定）+ 轮换机械脚本 + 到期前告警（owner = 方向 B 落地包；部署期相位对账：证书有效期 vs OTA 建立，若 OTA 必晚于首期续证则 OTA 提前或显式记账死局，ARQ-260902-cert-lifecycle-deadlock）；CA 嵌入固件的证书加载实现面见 dev-loop handoff V10。**设备 token = 全设备共享单 token**（human 2026-09-03 裁，V26 定；MVP 单设备场景；已知取舍 = 无每设备身份、单点泄露危及全部、多设备时转每设备唯一并记账）；强度 ≥128-bit 随机、服务端 constant-time 比对、配网时生成写入。**强制设备鉴权**——token 未设 = 拒绝服务，公网入口不留 validation-mode 后门。**18789 收敛 = 方向 B 落地前硬前置**（V28 定）：OpenClaw 18789 锁 127.0.0.1（安全组/防火墙，部署期断言），与 ARQ-260901 复议触发合并。
23. **协议载体（2026-09-02 grilling 定）**：display 指令与提醒推送统一走 `mcp` 工具调用（kidpal/display、kidpal/alert），设备 JSON-RPC 回执 = 送达确认（提醒出队的 ack 通道）；小智原生 alert/custom 通道弃用。
24. **离线边界（2026-09-02 grilling 定）**：设备不缓存事项/课表——断网无提醒、P1「接下来」与 P2 课表不可用，仅时间/温湿度/电量；「哑终端不存数据」纯洁性保持，离线兜底验收撤回。**介质禁令（V4 定）**：板端非易失介质（16MB Flash / SD / NVS）仅允许设备凭证与服务器地址（url/token；协议版本为固件常量、不在其中）、预栅格化 1bpp 美术资产与字体、固件本体；一切业务/身份/事项状态（提醒易失 id 集合、P1 日程渲染缓冲、会话状态机）只能驻留 RAM、掉电即失、禁落任何非易失介质。**史实更正 + 窄例外（`261016-p3-story-body-sd-cache`，2026-10-17）**：「『哑终端不存数据』纯洁性保持」句的历史更正——介质禁令的原始动因是**当时的存储成本约束**（未用 TF 卡、RAM 存不下业务数据），并非产品原则；human 2026-10-16 原话逐字「业务数据不落盘 是因为之前没用TF卡，ram根本存不下 无奈之举」。TF 卡能力 2026-10-16 就绪（`261016-sd-card-mount`）后该约束解除：介质禁令**白名单增列「story 正文只读镜像」**（云端 story 归档仍为唯一真相源，板端不承载任何写入；断网时已留存正文照常回看）。**边界不变**：提醒 / 课表 / 日志等其余业务 / 身份 / 事项状态仍只驻 RAM、禁落非易失介质；「离线边界（断网无提醒）」部分语义不变。 **白名单增列 · 设备诊断日志（`261018-sd-log-persist`，2026-10-18）**：介质禁令白名单再增列**设备诊断日志**——设备自身运行日志（固件 `esp_log` 输出流），常开 + 有界轮转、目录总量 16MB 封顶（512KB × 32 个文件）、可删除；写者 = 固件低优先级写盘任务。它是**可观测性数据**：不承载任何业务状态、不供掉电恢复、不是业务真相源。**口径消歧**：本条目与原则 5 所列「提醒 / 课表 / 日志等其余业务数据」中的「日志」指**业务日志**（家长知情权 = OpenClaw 侧完整日志，§1.3 / requirements §7 开放问题 3）——业务日志仍不落板、语义不变；设备诊断日志属**架构 / 运维面**概念，不在该业务数据枚举内。**边界仍不变**：提醒 / 课表等其余业务 / 身份 / 事项状态仍只驻 RAM、禁落非易失介质；「离线边界（断网无提醒）」语义不变——诊断日志不提供任何离线功能。**隐私接受**：落卡内容含**对话原文（STT / LLM 转录与回复）**，human 2026-10-18 有意识接受；与 `TECH-261016-sd-story-confidentiality` 同族（儿童数据明文落可拔卡）、暴露面加宽（全部对话转录 vs 孩子主动录的故事），隐私记账见该 tech 条目。
25. **故事录入流式机制（2026-09-02 第三轮 grilling 定）**：manual 聆听模式 + 网关累积（开始信号 = E1 control 扩展 `start_recording`，停录整段转写归档）；闲聊（VAD 自动断句逐句进对话）与录故事（累积到停）两条聆听语义正式分流。机制细节见 §2.10。 ⚠️ **已被 ADR-013 取代（`261019-p3-record-dialogue-guide`，2026-10-19；261001-m4-k3-record-session-live-repair Package B 同批定形）**：「闲聊与录故事两条聆听语义正式分流」的分流本体保留；被取代的是第二条形态——「manual 聆听 + 网关累积（停录整段转写归档）」→「记录语境对话态 = 累积 + 卡壳轻引导 + 收尾一次性忠实整理」（requirements v1.65）。技术证成 = manual 模式 ASR 在 listen stop 才触发、录音期间产不出逐句 stt，收尾词前置检测物理不可能（261001 q8 真机复核）；产品证成 = 孩子对沉默设备讲完完整故事实际很难、对话态天然消解「提问被记录」代价（设计稿翻案说明，human 2026-10-19 逐段批准）。「机制细节见 §2.10」为迁移前旧编号悬空指针（本节头部已声明旧编号映射），实际承载 = §5.1.2 + §5.2 场景④（映射表 = notes/arch-restructure-skeleton.md）。
26. **日程数据刷新与故障兜底（2026-09-02 第三轮 grilling 定）**：P1「接下来」刷新三触发 = WS 连接建立 + 每日 0:00 跨天 + 新建日程后即时推（**producer 已名，V22 定**：QQ 录入路径 = OpenClaw 自改写即时触发重算+推送；直改 MD 路径显式不即时推、靠连接/跨天兜底）；「接下来」= **分组呈现**（周中白天学校课合并成一项「上学」取首节时刻，培训班/一次性安排逐项列出，分组由 OpenClaw 算，2026-09-02 human 定）；云端任一环节失败 = 固定安抚句「网络出小差了，等一会儿再试试吧」+ text 视图结束当轮，不静默重试、不曝技术错误。
27. **提醒主动播报（2026-09-02 human 定）**：提醒到达 = 提示音 + TTS 读出文案 + 弹窗驻留三件套；alert 载荷带 `speech` 字段，网关合成 TTS 随推送下发——孩子不看屏也能听到。
28. **通用问答（2026-09-02 human 定）**：新增 F4/S-F4.1——意图分类含闲聊/百科；答案纪律（口语化、3 句以内、儿童化）由 system prompt 钉死；显示 = **全文上屏滚动**（human 裁定，不走摘要方案）；字号下限待 1bpp 真机可读性实测（超限按可读字号、滚动承接）。「3 句以内」为生成端约束，**超限按有处理的失败模式**（网关截断/分屏）而非仅记遵循度缺陷（V32 定）。**内容安全姿态（human 2026-09-03 裁，V30 定）**：MVP 接受 system-prompt 级约束 + ACCEPT-AS-RISK 记账；明确排除「家长逐条审批」形态（第七人工门红线）；机械内容过滤层（policy-as-code）留作日后合规选项。

29. **设备永不休眠、常驻在线（2026-10-10 human 触点①裁定，原话「永远不休眠」）**：设备常驻在线、永不休眠——提醒推送可达性优先于闲置功耗；会话收尾本地关后短延迟（T=5s，kResidentRebuildDelayS，已冻结进齿）常驻重建，Idle 态恒持活 WS；服务端/网络侧断自动重连复用既有 TryStartAutoConnect 守卫与退避、本地关 8 调用点分流零误重连；板载 18650 电池续航代价随裁定一并接受（使用形态转随用随充）。落地 = dev 包 261010-device-reconnect-on-server-close；§3.3 / §6.4 / §8.1 残余同步闭账（本条）。⚠️ **2026-11-16 取代注记（部分）**（`261115-arch-review-session-channel-resident`，决策本体 = ADR-019）：① **决策本体全数保留并强化**——设备永不休眠、常驻在线、提醒推送可达性优先于闲置功耗、18650 续航代价随裁定接受，本批是该裁定的**兑现**（此前「常驻」被三处各自削弱：会话收尾即拆通道、设备侧 120 秒无下行判死、自动重连 3 次即止）。② **被取代的只是机制句**——「会话收尾本地关后短延迟（T=5s，`kResidentRebuildDelayS`，已冻结进齿）常驻重建」随本批退役：`ScheduleResidentRebuild` 与 `kResidentRebuildDelayS` 一并删除、对应冻结齿（`boot_auto_connect.acceptance.c` 的 RC-A3/RC-B2 族）按新裁定重写。③ **取代后的机制本体**——语音会话结束改发 `listen stop` 且通道保持，常驻由 front 周期下行 `kidpal_keepalive` + 设备主循环 tick 自愈巡检承载，自动重连改封顶长跑 + 人工意向位；详见 §6.4。④ 「本地关 8 调用点分流零误重连」对账：正文 8 为 261010 期计数（commit f9475599），现行非 test 面为 9，本批后收敛为 5（会话收尾 4 处退役、真拆通道 5 处保留），`local_close_pending_` 分类机制与「零误重连」不变量逐字保持。

---

## 11. 术语表

项目黑话的唯一权威定义 = [glossary.md](glossary.md)（哑终端 / 方向 A·B / 端云四层链路 / 三段阶梯 / 星星记录本 / fence 剥离 / overlay / 钉点 / Track A·B / 齿 …）。本档与 requirements.md 共用，不在本档重复定义。

## 12. 变更记录

> 纪律：本文件每次改动都在下表追加一行（新行在上，倒序）——changeId、日期、改了哪些节、依据。**changeId 即定稿标记**（不另设文档版本号）；走 `/arch-change` loop 的变更，跳过流程的须在依据列写明「跳过流程 + 授权方」。头部无状态行（评审期本文件不被触碰——PROPOSAL 模式）；「已冻结」的消费判据 = 本节对应 changeId 行在场（launchPreconditions 消费）。锚稳定规则（头部）不变：改小节编号 = 有意识地同步改锚，`spec-anchor-check.mjs` 机检抓悬空。

| changeId | 日期 | 改动面 | 依据 |
|---|---|---|---|
| 261213-arch-review-electronic-pet | 2026-12-13 | 头部定名行需求 frozen 指针 v1.77→v1.78 / §2.4 原则 3（宠物同型注记）/ §4 NFR-PERF-4（购买承载定形）/ §5.1.1（页面组件行首页宠物表情与购买确认子态、view 路由零新增 view、MCP 工具面）/ §5.1.2（front 行宠物面七条、display_schema 行、points.py 行、QQ skill 行、引擎部署副本补丁行）/ §5.2 场景② 动态 context、场景④ 讲故事加分、场景⑥D 删除句与新增场景⑥F / §5.3.3 新增宠物面部署序条 / §5.4 状态存储行、逻辑事实句、渲染缓存行与尾段宠物状态段 / §5.5.2 宠物表情资产登记 / §5.5.4 首页宠物状态条定形与积分界面态的删除提示 / §5.5.5 动态 context 与宠物静态语义 / §6.5 新增第 5 条 / §7 display 指针 / §9 阶段六 / §12 本行 | delivery/review/261213-arch-review-electronic-pet/PROPOSAL.md（requirements v1.78 frozen 为行为权威、逐字不回改；契约 §1.3④ story_text 可选键 points_award、§1.3⑥ home 可选键 data.pet、§1.3⑨ points_confirm 可选商品键、§1.4 新增 buy_pet_item 与表后段计数四改五、§1.5 第 3 与第 7 条、§1.6 宠物回合纪律、§四 kidpal_points_confirm 条复用句与 kidpal_points_delete 条拒绝段、两条变更记录段同批原子落；ADR-023 同批落、ADR-022 补 amend 注记；spine = delivery/intake/261213-electronic-pet.md，anchors.arch 与 anchors.contract 由主线程回填；实现面 = ③ 拆包 W1 云端 / W2 固件资产，冻结验收断言反转 0 条——白名单基数维持 10） |
| 261212-arch-review-ws-protocol-version-docs-sync | 2026-12-12 | §5.1.1 协议层行（NVS 读用描述改为 url/token 读用、`version` 键仅作告警判据；协议版本为固件常量 `kProtocolVersion = 1`，存储值非 0 且非 1 时告警并忽略）/ §5.4 设备凭证行（凭证枚举去掉 version；配网不写 version 键、存量残留键被忽略）/ §6.2 与 §10 决策 24 的介质禁令白名单凭证枚举同口径校准 / §12 本行 | 实现追平，来源包 = `261212-ws-protocol-version-pin`（合并提交 `21942068`；逐条同步依据 = 该包 `docs-delta.md` ④ 文档同步方案表与冻结验收件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c` WPV-A1..A4；批记录 = delivery/review/261212-arch-review-ws-protocol-version-docs-sync/PROPOSAL.md；契约面零动作〔NO_CONTRACT_CHANGE〕；该包未设真机轮，验证形态 = host 源码结构扫描） |
| 261212-arch-review-contract-wording-calibration | 2026-12-12 | §5.1.1 协议层行（二进制帧封装描述校准为按协议版本如实表述：现行 version=1 为不带二进制头的裸 Opus 帧，v2 / v3 二进制头对应协议版本 2 / 3、现行固件不使用；该行关于设备配置存储读用的表述不动）/ §12 本行 | delivery/review/261212-arch-review-contract-wording-calibration/PROPOSAL.md（契约 §1.5 第 3 条剥离职责措辞、§2.2 学校课程表示例 6→7 节、§四 Opus 二进制帧行三处措辞校准同批原子落，wire 形状、解析规则与职责语义零改动；debt 依据 = `ARQ-260907-contract-1-5-strip-wording`，随批闭；立项依据 = human 2026-12-12「启动 W4」与 delivery/workstreams/tech-debt-reduction/task_plan.md 项 14） |
| 261212-changelog-row-repair（变更记录表勘误） | 2026-12-12 | §12 本表：恢复 `261128-arch-review-points-freeform-deduct` 一行在提交 `880965ee` 中丢失的行首单元格与换行（恢复后的整行与该提交之前逐字一致，零语义变化）；同批修复 `docs/requirements.md` §9 中 v1.73 一行的同型缺陷（丢失行首三个单元格与换行） | **跳过流程 + 授权方**：human 2026-12-12 明示「两件小事你现在就处理了」——纯排版勘误，不改任何设计内容，未走 `/arch-change`；两处缺陷都是在表首插入新行时造成的，插入后须核对行数与原首行是否完整 |
| 261212-oneshot-marker-spec-sync | 2026-12-12 | 头部定名行需求 frozen 指针 v1.74→v1.75 / §6.7（实例枚举表第 1、2 行逐字引用的包装文字更新为带机器标记的现行形态；残余与未闭合申报第四条改写——机制修复已部署、成效待线上验证、观察窗与判据、存量清理与兜底、后续动作；第五、六条已漂移的代码行号引用改为函数名，语义不动）/ §12 本行 | delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md（需求面 v1.75 frozen〔2026-12-12〕为语义输入、逐字不回改；契约面零动作〔NO_CONTRACT_CHANGE〕；实现依据 = dev-loop 包 `261212-oneshot-wrapper-machine-marker` 的 plan.md §5 与 live-evidence.md；debt 依据 = `TECH-261026`〔观察期内不结项〕；spine = delivery/intake/261212-oneshot-marker-spec-sync.md）；**跳过的流程步骤与授权方**：走 `/arch-change`，经一次 architect-reviewer 独立评审；盖 FROZEN、landing-verifier、retro 三步经 human 2026-12-12 明示跳过，仅本次有效（human 裁「简化」，记录在 spine facePlan） |
| 261211-deploy-observability-batch（架构文档同步） | 2026-12-12 | 头部定名行需求 frozen 指针 v1.73→v1.74 / §1.2（镜像行风险归属改机械核验；edge-tts 行补探针与告警；新增阿里云 DashScope TTS 备份行 = 出网路径⑥）/ §1.1 依赖行与 §2 上下文图两处 TTS 标注补备份 / §3.1 儿童数据出网五条→六条 / §3.3（edge-tts 行与引擎镜像行改写）/ §4 NFR-SEC-2 六条 / §5.1 引擎部署副本补丁行标记行措辞 / §5.3.3（overlay 行补 TTS 开关；「部署后核验三件」改为机械核验条；新增 TTS 备份切换条与告警闸条；漂移告警语义去 ARQ 编号）/ §6.6 日志源行 / §8.1 风险 1 / §12 本行 | **跳过流程 + 授权方**：human 2026-12-12 明示「架构文档只是同步，不用走那个流程了，改吧」——本行只把已合 main 并部署 live 的实现同步进文档，不引入新设计。实现依据 = dev-loop 包 `261211-deploy-observability-batch`、`261211-dashscope-tts-backup`、`261212-deploy-observability-live-fix`、`261212-ops-alert-coverage`（各包 live-evidence）；需求依据 = requirements v1.74（NFR-SEC-2 第⑥条）；debt TECH-261012 / ARQ-260907 / TECH-261023 已结项；spine = delivery/intake/261211-deploy-observability-batch.md |
| 261128-arch-review-points-freeform-deduct | 2026-11-28 | 头部定名行需求 frozen 指针 v1.72→v1.73 / §2.4 原则 3（扣分护栏与确认环 pending 属 gateway 可机判执行层注记）/ §4 NFR-PERF-4 改两段软时延 + NFR-OFF-1 措辞含扣分 / §5.1.1（points_page 职责追加扣分确认覆盖层子态、view 路由 9→10、MCP 工具面 9→10 且 points_confirm 不属 restore）/ §5.1.2（front 行追加确认环六步职责 + 拒绝与超时沿必须注入语音 + bootstrap 不恢复 pending；display_schema 行 9→10 + points_confirm 来源门禁 + 动作枚举 redeem→deduct + redeem 退役处置；points.py 行追加护栏单源与结构化拒绝回执；QQ skill 行追加 deduct 子命令且不走确认环）/ §5.2 场景⑥A 重写为加分支与扣分支双出路 + 拒绝沿可见、⑥B QQ 扣分、⑥C bootstrap 不恢复 pending、⑥ 尾段拒绝口径、**⑥E「兑换门槛」残留最小半句对账（R1 F1）** / §5.3.3 新增部署序与四格中间态条 / §5.4 积分渲染缓存行追加 pending command_id + **尾段「兑换门槛」残留最小半句对账（R1 F1）** / §5.5.4 新增 points-deduct-confirm 覆盖层态（四态不动、V9 指针不升版）/ §5.5.5 积分静态语义十选一 + 判据边界 + 不预宣强化 / §6.5 第 2 条补扣分同族 + 新增第 4 条确认环 pending 意图 / §7 display 指针 10 view（并校正 261103 遗留的「本批」自指措辞）/ §12 本行 | delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md（requirements v1.73 frozen 为行为权威、逐字不回改；契约 §1.3⑦ 字段约束与生产纪律、§1.3 新增 ⑨ points_confirm、§1.4 redeem_points 退役 + deduct_points 新增、§1.4 表后段成员换代、§1.5.3 白名单 9→10、§1.5.7 结构化拒绝回执与设备不回传数值、§1.6 prompt 纪律、§四 新增 kidpal_points_confirm 同批原子落；ADR-021 / ADR-022 同批落 + ADR-020 append-only amend 注记；spine = delivery/intake/261128-points-freeform-deduct.md，anchors.arch 与 anchors.contract 由主线程回填；实现面 = ③ 拆包 W1 云端 / W2 固件，交 portfolio-planner + dev-loop，冻结验收断言反转 2 条显式申报见本 PROPOSAL §3.7） |
| 261125-arch-review-preset-points-config | 2026-11-25 | 头部定名行需求 frozen 指针 v1.71→v1.72 / §5.1.2 points.py 行（预置分值合并单源句）/ §5.2 场景⑥E（改预置分值行为句：只认 id、只改分值、零分录、只 bump revision、同值 no-op）/ §5.3.3 新增运维条（出厂种子换代语义 + 线上收口三步与证据形态）/ §5.4 积分数据行与尾段（预置分值覆盖登记为逻辑事实 + 合并点唯一 + 缺席即种子不迁移 + 显式值跨换代存活 + 校验同尺与 fail-loud + 直读路径同规则 + 改值零分录只 bump revision）/ §12 本行 | delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md（requirements v1.72 frozen 为语义输入、逐字不回改；契约 §1.3⑦⑧ 示例载荷、§1.3⑦ 字段约束句与 §1.4 `redeem_points` 示例同批原子落，wire 形状零改动；ADR-020 同批落；spine = delivery/intake/261124-preset-points-config.md，anchors.arch 由主线程回填；实现面 = points.py 状态模型与改值子命令、冻结验收与 host 夹具换代、两个积分 SKILL.md 与 workspace-kidpal AGENTS.md 分值字面刷新、线上收口三步，全交 /triage-change + dev-loop） |
| 261115-arch-review-session-channel-resident | 2026-11-16 | §3.3（假设清单「设备常驻在线」行加沿革注记）/ §5.1.1（会话状态机行 ⚠️ 对账改写 + 新增语音会话生命周期收口行 + 设备状态机行补边界承载句）/ §5.1.2（front 行生命周期锚改写 + 新增每语音会话收尾职责）/ §5.2 场景①②④（建连推送频率 + 会话结束段 + 云端结束意图链 + 取消链时序措辞）/ §6.4 整节重写 / §8.1（风险 3 缓解句改写 + 风险 14 补注记 + 新增 15/16/17/18 四行）/ §10 决策 29 取代注记（正文一字不改，形态仿决策 21/25 先例）/ §5.1.2 / §5.2 场景② 的会话收尾分层表述修正（门 1 F-01 回修，v1.2）/ §12 本行 | ADR-019；debt TECH-261114 / TECH-261014-autoconnect / TECH-261014-session-end / TECH-261012 四条 consumed-by；契约面同批原子落（§1.4 / §1.5 / §1.6 / §四）；human 2026-11-15 立项原话 + 三答（范围全家桶 / 共享短上下文 / 不改引擎补丁） |
| 261103-star-points-story-cover | 2026-11-04 | 头部需求 frozen 指针 / §2.4 原则 3 同型注记 / §4 NFR-OFF-1 与 NFR-PERF-4 映射 / §5.1.1 四页设备组件、枚举驱动语境与 9 view / §5.1.2 points.py 单 writer、QQ skill、front 积分职责 / §5.1.3 依赖 / §5.2 场景④ P4 化与新增场景⑥ / §5.3.2 积分状态位置 / §5.4 账本、目标与 RAM 缓存 / §5.5.2 资产、§5.5.4 UI 态、§5.5.5 prompt / §6.2 积分介质边界、§6.5 两类去重与分页一致性 / §7 display 指针 9 view / §9 五阶段与演进 / §12 本行 | delivery/review/261103-arch-review-star-points-story-cover/PROPOSAL.md（requirements v1.71 frozen 为行为权威；契约 §1.3/§1.4/§1.5/§1.6/§四同批原子落；ADR-018 同批落；ARQ-260918 随旧页叙述改写按 consumed-by 结项） |
| 261028-font-typography-scaleup | 2026-10-28 | §3.1 / §4 NFR-READ-1 映射 / §5.5.2 字体资产预算注记 / §5.5.3 字体管线换代（16px 正文 + 20px 标题、assets `.bin` + cbin 运行时装载 + 编译内 14px 兜底）/ §8.1 风险 10 闭账 / §12 本行 | delivery/review/261028-arch-review-font-typography-scaleup/PROPOSAL.md（需求面 v1.69 frozen 为语义输入、逐字不回改；契约面零动作；ADR-017 同批落） |
| 261025-spec-reconciliation-memory-writing-scope | 2026-10-26 | §4（NFR-PRIV-1 映射行：两把配置键口径 → 类级规则 + 内容归属）/ §5.1.2（front 行一次性回合携 `user` 落设备 session 键族；记忆子系统行指针核后不动）/ §6.7 改写（逐行枚举 → 类级规则 + 现行机制与界限 + 七行实例表 + 残余与未闭合申报八条 + 记忆身份补一次性回合归属 + 画像边界来源门换代） | delivery/review/261025-arch-review-spec-reconciliation-memory-writing-scope/PROPOSAL.md（需求面 v1.68 为语义输入、不回改；契约面零动作；依据 = requirements v1.68 + spine + TECH-261026 + 261025 部署包与 docs-delta + architect 2026-10-26 核实） |
| 261023-arch-review-memory-wiring-verified-behavior | 2026-10-23 | §1.3（记忆身份体系实测口径：设备级 session + 家庭单 owner 画像）/ §4（NFR-PRIV-1 映射行口径）/ §5.1.2（front 行括注、记忆子系统行）/ §5.4（记忆·会话消息行）/ §6.7 改写（逐回合判据 → 记忆写入范围 + 六行实况表 + 残余申报 + 记忆身份） | delivery/review/261023-arch-review-memory-wiring-verified-behavior/PROPOSAL.md（依据：human 2026-10-23 方案甲裁决 + 261022 批 advisory memory-wiring-advisory-20261023 §1/§5/§6；K3 冻结验收与生产接线换代归批 B） |
| 261022-device-memory-prompt-overhaul | 2026-10-22 | §1.1 / §1.2（+Honcho 自托管栈、+DashScope embedding、DeepSeek deriver 同域注记）/ §1.3（记忆身份体系范围声明）/ §2.2 总图（持久会话 + 记忆侧车）/ §3.1·§4（出网四条→五条、+NFR-PRIV-1 对策行）/ §5.1.2（+记忆子系统行；OpenClaw 本体行 / front 行 / 引擎补丁行）/ §5.1.3 / §5.2 场景②（动态 context 装配 + 课表摘要）/ §5.3.2（+Honcho 行）/ §5.3.3（Honcho 端口核验）/ §5.4（+记忆两行、对话历史两行）/ §5.5.5 整节重写（静态 / 动态承载 + ADR-001 重定义）/ §6.7 新增（记忆写入资格与画像）/ §8.1（风险 9 闭账、+13/14）/ §8.2（会话定案取代注记）/ §10 决策 19 ⑤、决策 21 取代注记 | delivery/review/261022-arch-review-device-memory-prompt-overhaul/PROPOSAL.md（契约面同批原子落：§四「会话连续性承载」定案改写 + §1.6 承载对账注记；ADR-014/015 + glossary 词条同批落） |
| 261021-p3-record-cancel-lifecycle | 2026-10-21 | §5.2 场景④ 补取消链显式化一句（设备丢弃 → 契约 §四 `kidpal_story_discard` → 网关按连接权威 cancel；断连 cancel 为兜底） | delivery/review/261021-arch-review-p3-record-cancel-lifecycle/PROPOSAL.md（契约面同批原子落：§四新增 `kidpal_story_discard` + 变更记录条；§1.4 `start_organizing` 行包络核对零改） |
| 261019-p3-record-dialogue-guide | 2026-10-19 | §10 决策 25 取代注记（悬空指针同修）+ ADR-013 新增（记录语境对话态 + 引擎侧抑制定形）+ §5.1.2 front/story.py 行与 §5.2 场景④ 链路重写（卡壳计时器族 / 引导注入 / 忠实整理 / `start_organizing`）+ §2.3 / §5.1.1 / §9 to-be② / §5.5.4 / §4 NFR 映射表 / §2.4 原则 3 联动对账 | delivery/review/261019-arch-review-p3-record-dialogue-guide/PROPOSAL.md（契约面同批原子落：§1.4 新增 `start_organizing` + §1.4/§四措辞对账） |
| 261018-sd-log-persist | 2026-10-18 | §2.4 原则 5 / §5.3.1 存储行 / §5.4 新增「设备诊断日志」数据行 / §6.2 / §6.6 / §10 决策 24——介质禁令白名单增列「设备诊断日志（常开 + 有界轮转、目录总量 16MB 封顶、可删除）」+ 「日志 = 业务日志」口径消歧（设备诊断日志属架构 / 运维面） | delivery/review/261018-arch-review-sd-log-persist/PROPOSAL.md（ADR-012 同批落） |
| 261016-p3-story-body-sd-cache | 2026-10-17 | §2.1 / §2.4 原则 1·5 / §3.1 / §4 禁令重述点收窄 + §10 决策 24 carve-out 史实更正注记（「哑终端纯洁性」降回「存储成本约束」）+ §5.3.1 / §5.4 / §6.2 需求批镜像 | delivery/review/261017-arch-review-p3-story-body-sd-cache/PROPOSAL.md（契约面同批原子落） |
| 261015-gov-review-changes-taxonomy | 2026-10-16 | §5.5.1 :278 仓结构行——`delivery/changes/` 指针更新为六目录新树（review/intake/retro/archive + 既有三家；changes/ 伞解散归档）。档 0 勘误通道，零语义变更 | delivery/review/261015-gov-review-changes-taxonomy/PROPOSAL.md（FROZEN v0.4，T6 第 3 条改写类） |
