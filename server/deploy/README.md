# KidPal direction-B gateway — 部署指引

KidPal 方向 B「唯一公网入口 = 流式网关」（spec 决策 18 / §3.0.0）的服务器端部署承载。本文件是 `server/deploy/` 下部署件的 README 性指引（GWA-A2 / GWA-E2 的对齐文档），指向任务包 `260903-gateway-directionB` 与 `delivery/taskpackages/260903-gateway-directionB/deploy.md`（部署期实证证据）。

## 部署拓扑

```
 设备 (wss://<ECS>:8000/xiaozhi/v1/)
     │  wss (TLS, 自签证书 ≥10y)
     ▼
 TLS FRONT  server/gateway/front  （公网 8000，终结 TLS + 强制设备鉴权）
     │  plain ws -> LOOPBACK 127.0.0.1:8010
     ▼
 容器引擎  xiaozhi-esp32-server（官方镜像 + engine-patch 部署副本补丁）
     │  LLM type:openai -> OpenClaw（host loopback 18789，V28 锁）
```

- **引擎腿**：官方 `ghcr.nju.edu.cn/xinnan-tech/xiaozhi-esp32-server:server_latest`（China mirror；拉不到退 `ghcr.io/...`）。容器镜像本体无改；display fence 剥离补丁以**部署副本 bind-mount** 形态覆盖镜像内 `core/`（见下节「引擎部署副本补丁」）。`data/.config.yaml` overlay + models 卷挂载，keys 不入镜像层、数据跨重建持久。
- **传输腿**：引擎 plain ws:8000 仅暴露于宿主 **LOOPBACK 127.0.0.1:8010**；设备侧公网 wss:8000 由 TLS FRONT 承担——front 终结 TLS + 强制 token 鉴权后转发到 loopback 腿。引擎不外露。（260903-device-ws-switch live 重切：`docker-compose.yml` 改 `network_mode: host`，引擎**自绑** `127.0.0.1:8010`、无 ports 网桥——对外形状不变，见 `delivery/taskpackages/260903-device-ws-switch/`。）
- **脑腿**：OpenClaw 网关 `openclaw.json gateway.bind=loopback`（18789 只绑 `127.0.0.1`，V28 硬前置）；`network_mode: host` 下容器经**真 loopback `127.0.0.1:18789`** 直达宿主 OpenClaw（原 `host.docker.internal:18789` 网桥随 host 模式移除，260903-device-ws-switch live）。

## 部署入口（manifest + deploy.sh · 261013-gov-review-deploy-single-source-loop 起）

ECS 三件套的部署已从手工拷贝切为「GitHub 单源 → ECS 拉取 → manifest 铺放 → 机械核验」闭环：

- **清单**：[manifest.yaml](manifest.yaml) =「什么该在 live 上」的唯一权威（front 源 / overlay 输入与渲染产物 / OpenClaw 创作面 / reminder 消费位 / 漂移 timer / cron 作业核验）。加改部署面 = 改清单进 review。
- **部署**：`cd /opt/kidpal/deploy-clone && bash server/deploy/deploy.sh [--ref origin/main]`——fetch + checkout → 按清单铺放（变更集决定重启面，引擎重启 = 设备全断只在引擎面变更时发生）→ 引擎面变更时跑 `apply-xiaozhi-overlay.sh` 渲染 → 落 `.deployed-commit` 戳 + 快照 → 自检。`--dry-run` 为**只读预览**（261212）：只 `fetch` 不 `checkout`、不建工作树、不写任何文件，铺放清单与各条目源内容从目标提交（`git show`）读取，预览后部署克隆 HEAD 保持不变。
- **核验**：[verify-deploy.sh](verify-deploy.sh) 三时机共用——部署前拦截（有未对账漂移拒铺，`--first-run` 例外）、部署后自检、每日 04:17 systemd timer（`kidpal-deploy-drift.timer`）落 `/opt/kidpal/alerts/deploy-drift.json`。核验的仓库侧基准 = `.deployed-commit` 戳记录的**已部署提交**（`--base COMMIT` 可显式覆盖；戳路径由 env `KIDPAL_DEPLOYED_COMMIT` 单源，缺省 `/opt/kidpal/.deployed-commit`），不依赖克隆 HEAD（261212）。部署前核验要求戳存在且提交可解析，戳缺失或坏戳直接报错退出、不取码也不回落到 HEAD；确属首次对账铺放用 `--first-run`，否则先恢复戳记录。每日巡检与手工调用不带参数时同样以戳为基准，戳不存在时回落 HEAD 并打印提示。
- **一次性 bootstrap**（deploy key / clone / 首铺 / timer 安装）见 [ecs-bootstrap.md](ecs-bootstrap.md)。
- **纪律**：live 紧急热修允许，但下次部署被 verify fail-loud 拦截直至回流仓；OpenClaw 运行态（DREAMS.md / memory / sessions）不入清单、部署不碰；secrets 仅存 ECS。

## 引擎部署副本补丁（engine-patch · 260907-g-relay-fix）

方向 B 的 display fence 剥离以「引擎为主剥离、front 为校验/relay 权威」分工落地（TaskPackage `260907-g-relay-fix`，human 批准首例部署副本代码补丁，pod-events decision `engine-patch-approval` 事件 `37469170`）。补丁形态：官方镜像不动，`server/deploy/engine-patch/` 下两个部署副本文件经 `docker-compose.yml` bind-mount 原位覆盖镜像内 `core/`：

| 仓库文件（宿主） | 容器内落点 | 内容 |
|---|---|---|
| `server/deploy/engine-patch/connection.py` | `/opt/xiaozhi-esp32-server/core/connection.py` | 0.9.6 部署副本改：LLM 流式累积段（`tts_text_queue` 入队前）接 fence 状态机；对话历史 `dialogue.put` 收剥离前原文；连接建立时打补丁标记行 |
| `server/deploy/engine-patch/kidpal_display_strip.py` | `/opt/xiaozhi-esp32-server/core/kidpal_display_strip.py` | 纯 Python fence 状态机（流式 `feed()`/`finish()`），剥离出的 display 原始载荷经 `kidpal_display_blocks` 侧通道哑管道透传 front |

front 侧对应职责（`server/gateway/front_app.py`）：截获侧通道帧 → `display_schema` 机械校验（脏块降级友好提示，不静默）→ 逐块以 `{"type":"mcp","payload":<kidpal/display tools/call>}` mcp 帧下发设备。

### 核验方式（机械核验 · 261211-deploy-observability-batch 起）

engine-patch 的「挂载在位 / 字节一致 / 标记行 / edge-tts 遮蔽」已从人工步骤升级为**机械核验**，
由 `verify-deploy.sh` 尾部 engine-patch 段调 `engine_patch_check.py` 承载（期望挂载集只从
`docker-compose.yml` 现推，不另抄清单）。三个时机共用：部署前前置（有漂移拒铺）、部署后自检、
每日 04:17 `kidpal-deploy-drift.timer` 落 `/opt/kidpal/alerts/deploy-drift.json`。

- **engine-patch 机械断言**（`engine_patch_check.py`）：① 逐条核对 compose 声明的
  `./engine-patch/` bind-mount 在容器 Mounts 在位；② 单文件挂载容器内 md5 == 宿主源
  （排除宿主原子替换、容器仍看旧 inode 的假绿）；③ 容器内 `edge_tts.__version__` 与
  compose `edge_tts-<版本>.dist-info` 一致、`__file__` 落在被遮蔽的 site-packages；
  ④ 标记行三态——有 `kidpal display-strip patch active` = 绿；无标记但存在超过宽限期的
  建连行（`conn - Headers:`）= 红；无标记也无建连 = 不判（消安静时段假红）；出现
  `kidpal persistent-session patch INACTIVE` = 确定性红。
- **TTS 可用性探针**（`tts_probe.py` + `kidpal-tts-probe.timer`，每 6h :41 错开整点）：在
  引擎容器内经 `docker exec` 调 `edge_tts.Communicate().stream()` 合成一小段，判
  green/red/unknown，落**独立**状态件 `/opt/kidpal/alerts/tts-probe.json`（连续 3 次
  unknown 升级 red）。**不进 `verify-deploy.sh`**——探针测的是外部依赖现在是否可用，漂移
  核验测的是 live 与仓库是否一致，外部网络抖动不得误拦部署。
- **告警通知闸**（`openclaw-patch/ops_alert_gate.py` + `kidpal-ops-alert` cron，每小时）：
  读四个状态件（`deploy-drift.json` / `tts-probe.json` / `engine-patch.json` / `tts-probe-alibl.json`），
  指纹去重后经 QQ 告知家长（同一告警确认前不重复推送；口径见下「告警闸四来源与去重口径」）。
- **默认路径口径（261212-deploy-observability-live-fix）**：`engine_patch_check.py` 不带 compose
  系 env 时，compose 内容取 deploy-clone 内脚本同目录副本，相对挂载源（`./engine-patch/...`）
  展开基目录 = 引擎 live 部署目录 `/opt/kidpal/xiaozhi-esp32-server/deploy`（manifest 中
  `docker-compose.yml` 条目 dst 的父目录）；`tts_probe.py` 的默认 secrets 文件 = 同一目录下的
  `secrets.env`。覆盖口：`KIDPAL_COMPOSE_FILE`（设了就以其所在目录为基目录）、`KIDPAL_SECRETS`
  （备份探针密钥文件）、`KIDPAL_TTS_CONFIG`（备份探针读取的渲染产物）。
- **脱困口**：engine-patch 判红会挡住下一次部署，而那次部署可能正是修复手段——用
  `bash server/deploy/deploy.sh --first-run` 跳过部署前拦截（铺完后的自检仍须绿）。

> 一次性接线（新 cron 作业）：本包 `cron_triggers.py` 的 JOBS 映射未改，`kidpal-ops-alert`
> 作业需手动创建并 apply trigger：
> `openclaw cron create --name kidpal-ops-alert --agent main --every 60m "<payload>"`，
> 再 `openclaw cron edit <automation-id> --trigger-script /opt/kidpal/openclaw-patch/triggers/ops-alert.trigger.js`。

### 告警闸四来源与去重口径

`ops_alert_gate.py` 只读四份状态件、只写确认状态件（`ops-alert-state.json`），本身不发送任何
消息；stdout 恒为严格单行 JSON `{fire, message?, state?}`，`fire:true` 时由 `kidpal-ops-alert`
trigger 拉起 main agent 回合经 QQ 告知家长。四个来源各自独立、互不压制（一份状态件缺失 / 非
JSON / 形态异常只让该来源静默，不崩溃也不误报）：

| 来源 | 状态件（缺省） | 触发条件 | 指纹前缀 | 文案要点 |
|---|---|---|---|---|
| deploy-drift | `deploy-drift.json` | `drift_count>0` | `drift:` | 「部署漂移：<kind> <id> —— <detail>」（逐 finding） |
| edge 探针 | `tts-probe.json` | `state==red` | `tts:` | 「TTS 合成探针判红（target=edge）：<reason>」 |
| 引擎补丁漂移 | `engine-patch.json` | `status==drift` | `engine:` | 「引擎补丁挂载漂移（drift_count=N）：<kind> <id> —— <detail>」（逐 finding；drift 但无 findings 时整件指纹兜底报一次；`ok`/`pending` 不告警） |
| 备份探针红 | `tts-probe-alibl.json` | `state==red` | `tts-alibl:` | 「TTS 备份探针判红（警告 warning，target=alibl）：<reason>」（`unknown`/`green` 不告警） |

**去重与恢复口径**：每条活动告警按内容算一枚指纹（漂移/引擎漂移取逐 finding 内容哈希；探针取
`state+reason+consecutive_unknown` 哈希）。指纹不在 `notified` 集合里 → `fire:true` 并把当前活动
指纹写回；全部指纹都已在 `notified` → `fire:false`（确认前不重复推送）；无任何活动告警 →
`fire:false` 且 `notified` 清空（问题恢复后再次出现会重新推送）。状态件路径与结构对旧版本兼容，
无需迁移。四个状态件的缺省路径可用 env 覆盖：`KIDPAL_DEPLOY_DRIFT_JSON|FILE`、
`KIDPAL_TTS_PROBE_JSON|FILE`、`KIDPAL_ENGINE_PATCH_JSON|FILE`、`KIDPAL_TTS_ALIBL_JSON|FILE`。

### 漂移告警语义

- **标记行缺失 = 补丁丢失或未装载**：镜像更新/重建后若 compose 卷映射被改动或部署副本文件不在位，容器会静默回退到镜像原生 `connection.py`（fence 重新混入播报文本、display relay 断链）——唯一的机械报警锚就是标记行不再出现，等价于 live 缺陷回归，应立即对照本节排查。
- **镜像升级 = 补丁语义漂移风险**：官方镜像升级后镜像内 `core/connection.py` 上游演进，宿主部署副本（0.9.6 基线）可能与新版引擎内部 API 不匹配。升级镜像前先核对上游 diff；标记行仍在但引擎行为异常时优先怀疑此漂移。治理项已登记 `docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md`（owner=dev-loop 运维面；原 `docs/ARCH-REVIEW-QUEUE.md` 261019 批删除）。
- 已知环境怪癖（非本补丁引入）：容器 healthcheck 显示 `unhealthy`——镜像内无 `ss`/`netstat`，健康检查命令恒失败；引擎实际健康以标记行 + 设备可建连为准。

## TTS 备份切换手册（edge-tts → 阿里云 DashScope AliBL · 261211-dashscope-tts-backup）

主路径 TTS = edge-tts（`selected_module.TTS = EdgeTTS`）。备份 = 阿里云 DashScope 双流
TTS（`AliBL`，`type: alibl_stream`，引擎容器已内置 `core/providers/tts/alibl_stream.py`）。
**备份块恒渲染（休眠态）**，切换只是人工改一个开关并重启引擎——**人工切换 + 机械发现**，
不做引擎内自动故障转移。切换的判定权在 human：edge-tts 疑似失效（探针主路径 red /
设备卡思考页）时由人确认后执行。

### 切到备份（AliBL）

1. 在 ECS 的 `server/deploy/secrets.env` 追加/修改：`KIDPAL_TTS_SELECTED=AliBL`
   （该键缺省 = `EdgeTTS`；放 secrets.env 而非仓库文件，切换不在 deploy-clone 里制造漂移）。
   确认同文件 `DASHSCOPE_API_KEY` 非空——选中 AliBL 而密钥为空时 overlay **拒绝渲染**（fail-closed）。
2. 重跑渲染：`bash /opt/kidpal/deploy-clone/server/deploy/apply-xiaozhi-overlay.sh`
   （非法开关值 / 缺 key 会非零退出且不写 `.config.yaml`——这是有意拦截，语音全哑比拒绝启动更糟）。
3. 重启引擎：`docker restart xiaozhi-esp32-server`。**切换期间设备断连几秒后自动重连**（引擎重建
   WS 会话，设备侧自愈重连，无需人工干预）。
4. 复验备份路径：`python3 /opt/kidpal/deploy-clone/server/deploy/tts_probe.py --target alibl`
   → 状态件 `/opt/kidpal/alerts/tts-probe-alibl.json` 应为 `green`（红 = 备份降级 warning）。
5. **human 持板验收**：① 听音——确认设备出声、音色可接受；② **触发一轮会出画面的对话**
   （如问「X 怎么写」/ 课表 / 积分页面）——确认 display 画面下发正常、播报里**不混入原始
   display 内容**（双流 provider 与 display 剥离的配合从未验证，此步必做）。

### 回切到主路径（EdgeTTS）

1. `server/deploy/secrets.env` 改回 `KIDPAL_TTS_SELECTED=EdgeTTS`（或删该键，缺省即 EdgeTTS）。
2. 重跑 `apply-xiaozhi-overlay.sh` → `docker restart xiaozhi-esp32-server`（同样几秒断连自愈）。
3. 复验：`tts_probe.py`（默认 edge 目标）主路径 green；再听音一遍。

### 回退与登记

- 切换后若听音 / 画面复验任一不通过：**回退 EdgeTTS**（按上面回切步骤），不要强行留在备份上。
- 失败时登记具体不兼容点（哪个环节红：密钥 / provider 缺失 / 画面下发 / 播报混入 display 原文）
  到本 workstream，供后续修复；不把未验证的备份当已上线。

## OpenClaw system prompt 承载（静态语义 = AGENTS.md · 动态 context 块）

261022-m5-k1-prompt-carrier-migration 起 prompt 承载反转（arch §5.5.5 / ADR-001 重定义）：

- **静态语义（主承载，缓存边界之上）**：单一事实源 = `openclaw-agents/workspace-kidpal/AGENTS.md`
  （manifest 登记、`deploy.sh` 铺放、`verify-deploy.sh` 每日 md5 核验）。回合路由、各域纪律、
  底线三不变量全部住这里，不再进引擎注入面。
- **动态 context 块（每轮，缓存边界之下）**：模板 = `openclaw-agents/kidpal-dynamic-context.v1.txt`，
  由 `apply-xiaozhi-overlay.sh` 以 2 空格缩进注入引擎 `.config.yaml` 顶层 `prompt:` 键；内容有界
  （本回合时间 / 日期 + 课表摘要占位），不含静态纪律。
- **冻结终点版存档**：`openclaw-system-prompt.v11.md` 原地冻结、不再 bump；`PROMPT_SRC` /
  `PROMPT_DST` 仍把它拷进 ECS `data/`（历史可 diff、版本无关守卫可解析），但**不再注入
  `prompt:` 键**。版本演进史唯一全量副本 = `OPENCLAW_SYSTEM_PROMPT_CARRIER`。

**承载不变式（ADR-001 重定义）**：① 静态面：渲染面（live workspace `AGENTS.md`）== 声明面
（`OPENCLAW_SYSTEM_PROMPT_CARRIER` + `provider.config.yaml` 的 `static_prompt` 三键）== 被测面
（探针直读同一 `AGENTS.md`）；② 动态面：渲染面（`.config.yaml` `prompt:` 值）== 声明面
（`provider.config.yaml` 的 `dynamic_context` 三键，装配壳 `prompt_template` 不计第二模板件）
== 被测面（探针请求同源）。

机械承载 = 冻结验收 `test_261022_m5_k1_prompt_carrier_migration.acceptance.py`（K1-E1/E2/E3：
静态语义迁移锚、动态件有界、离线渲染产物反解内容源恰一、marker 锚集 ↔ 渲染产物一致性）与
`test_261022_openclaw_kidpal_tools.acceptance.py`（K1-E4 工具面收窄）。版本无关接线守卫
（`test_char_meaning_merge.acceptance.py` 等）继续从 `PROMPT_SRC` 与 `system_prompt` 三键解析
终点版文件——两处结构化指向保持不变。

### v11 上 ECS 的动作序（本包只产制品，未执行上线）

1. `bash server/deploy/apply-xiaozhi-overlay.sh`（把 v11 拷进 ECS `data/` 存档 + 把动态 context
   块注入 overlay `prompt:` 键）；
2. 重启 `openclaw-gateway`（prompt 生效面）与 `kidpal-front`（装配壳与 stories 旁路消费；stories
   归档目录由 `KIDPAL_STORIES_DIR` 决定，缺省 `/opt/kidpal/stories`）；
3. `deploy.sh` 铺放仓内 `AGENTS.md` 到 live workspace（静态语义主承载；铺放后 `verify-deploy.sh`
   的 md5 漂移消失）；
4. 复跑版本无关守卫与 K1 验收（offline 段应全绿，live 段机械 skip）。


## QQ 插件 ask_user 提问 / 回答放行补丁（261213-qqbot-ask-user-question-patch · 第二版）

家长在 QQ 里触发「提问」工具（内部标识 `ask_user`）后，OpenClaw 网关把提问文本作为一条
`kind=tool` 的消息交给 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 的 `dist/index.cjs`。
原始插件在投递回调里对 `kind=tool` 只转发图片附件后直接返回，文字不发，提问整条被丢弃；家长
发出的回答又会被插件自带的并发保护中间件（`concurrencyGuard`，线上以 `strategy: "merge"`
使用）扣在插件缓冲区约两分钟，到不了网关。本补丁分两版修复插件侧的这两个问题，但截至
2026-12-13 的线上验证，网关答复认领仍未修复，整条提问工具链路尚未修好：

- **第一版（patch_level 1）让提问送达**：在投递回调的 `kind=tool` 分支前加一个窄条件——消息
  带 `channelData.askUser` 标记时不走「只转发附件后返回」，而是落到紧随其后的通用投递路径，
  把提问文字发给家长（复用插件原有的文字去抖发送、引用回复与已发送文字登记）。
- **第二版（patch_level 2）让回答即时到达网关，不等于被认领**：在并发保护「忙」分支里、进
  缓冲之前加一条放行分支——提问消息被放行投递时，按发送目标把会话键（`${scope}:${targetId}`，
  与并发保护自己的键逐字同形）记进一个模块级映射并带 180 秒过期；随后该会话若来一条非空文字
  消息、且映射里有未过期登记，就不进缓冲、直接 `await next()` 交给网关。放行不写并发保护的
  状态、不清空已有缓冲；非文字消息（图片 / 表情）不消费登记。除带提问标记的工具类消息外，其它
  工具类消息的行为不变。第二版线上验证表明，回复到达网关后仍未被认领为提问回答，而是等原对话
  约 120 秒结束后才作为新消息处理；剩余根因在网关内部，尚未定位。

**当前 QQ 临时规则**：在网关答复认领修好并通过端到端验证前，main agent 在 QQ 上需要澄清时
使用普通文字消息，家长在下一轮用文字回答，不调用 `ask_user`。两版补丁继续保持应用并接受既有
漂移核验；补丁核验为 `normal` 只证明补丁完整，不证明提问工具的回答认领链路已经恢复。

**入库什么、不入库什么**：补丁后的整份插件文件（约 547 KB 的第三方产物）不入仓；入库的是
`server/deploy/261213-qqbot-ask-user-question-patch/` 下的四个文件——声明工件
`qqbot-ask-user-patch-declaration.json`（记录包名、声明版本 2.0.3、`patch_level: 2`、线上原始
文件的 sha256、插件定位规则、标记串、备份命名、已应用标记路径与回滚脚本名）、应用脚本
`apply_qqbot_ask_user_patch.py`、回滚脚本 `rollback_qqbot_ask_user_patch.py`、核验脚本
`qqbot_patch_check.py`。三个脚本只用 Python 标准库，并写成 Python 3.6 兼容（服务器系统自带
python = 3.6.8）。被补丁的插件文件本身不登记进部署清单（它不是仓内源、落点目录名带哈希），
其完整性由核验脚本负责。

**apply 的三态识别**（`apply_qqbot_ask_user_patch.py`）：按文件内容区分三种合法输入态——①
第二版已在位 → 打印 SKIP、退出 0、不写不备（幂等）；② 第一版在位 → 升级（先把第一版六行替换
块反向换回四行原始块、整文件哈希须等于声明的原始哈希，否则拒绝）；③ 原始文件 → 全新应用（先
做第一版替换，再与升级路径合流）。三种以外一律退出码 3、零写入零备份。三个第二版锚点在（完成
第一版替换的）内容里必须各恰一次，否则同样拒绝。

**部署当天须在同一次操作里完成升级应用**（重要）：按「部署 → 预检 → 手工语法检查 → 应用 →
重启网关 → 重跑部署核验」一气做完。原因：未升级前服务器上的插件文件仍是第一版，新版核验脚本
会把「只有第一版在位」判为漂移（这是有意的——第一版只修了一半），于是每日核验会把它记为漂移，
下一次部署也会被部署前拦截挡住。部署脚本自检这一段会在升级前显示漂移，属于预期、不是故障。

**怎么应用**（线上执行归人在部署窗口，开发循环不自行上服务器；应用后必须重启
`openclaw-gateway` 才生效，因为插件代码在网关进程启动时加载）：

1. 先跑预检，输出应说明识别到的状态（第一版在位时提示「将升级到第二版」）以及三个第二版锚点
   各命中一次：
   `python3 /opt/kidpal/openclaw-patch/261213-qqbot-ask-user-question-patch/apply_qqbot_ask_user_patch.py --dry-run`。
   预检模式只做定位 / 版本 / 状态识别 / 哈希 / 锚点检查，**不改写、不备份、不写标记、也不
   执行语法检查**。
2. 应用前先手工对目标插件文件跑一次语法检查，确认这台机器上的 `node` 能解析这个打包文件
   （预检不代劳；这一步通过，apply 第 ⑦ 步的自动语法检查才有意义）：
   `node --check /root/.openclaw/npm/projects/tencent-connect-openclaw-qqbot-*/node_modules/@tencent-connect/openclaw-qqbot/dist/index.cjs`。
   若 `node --check` 本身报错（`node` 缺失或文件无法解析），先排查环境，不要继续应用。
3. 去掉 `--dry-run` 正式应用：脚本会写时间戳备份（内容 = 执行前的当前文件：升级时是第一版、
   全新应用时是原始文件）、逐字节做三落点替换、对补丁后文件跑 `node --check`，检查失败会自动
   用备份还原（升级场景回到第一版）并以退出码 1 报告；成功则写已应用标记（记录 patch_level、
   补丁后 sha256、UTC 时间与插件版本）。重复执行是幂等的：第二版已在位时打印 SKIP 并退出 0，
   不再写文件、不再备份。
4. 重启 `openclaw-gateway`，按 `openclaw-patch/DEPLOY-RUNBOOK.md` §9 核对插件已加载。

**怎么核验**：核验脚本 `qqbot_patch_check.py` 判定三态——`normal`（第二版完整在位，状态件带
`patch_level: 2`）、`not_applied`（原始文件、无已应用标记，不算漂移）、`drift`（只含第一版、
插件缺失或定位歧义、版本变化、补丁丢失、文件被别的改动改过）。退出码 0 对应前两态、1 对应
漂移、2 是脚本自身错误；状态件落 `/opt/kidpal/alerts/qqbot-plugin-patch.json`（部署前调用带
`--no-alerts` 时不写）。它已接入 `verify-deploy.sh` 尾部：判漂移会把部署核验总退出码置为 1，
从而挡住下一次部署，每日 timer 也会把它记为漂移。人工随时可直接运行同一个脚本。

**怎么分级回滚**：`rollback_qqbot_ask_user_patch.py` 缺省取插件文件同目录下最新的
`index.cjs.bak-kidpal-qqbot-ask-user-*` 备份还原到原位并删除已应用标记——这是「退回上一个
状态」：第二版叠加在第一版之上，所以从第二版回滚得到第一版（升级时留下的备份），此时核验会
按「只检测到第一版」判漂移，提醒你「要么重新 apply、要么继续回滚」。要一步回到原始文件（第二
级），用 `--backup` 指向第一版应用时留下的原始备份。先加 `--dry-run` 可只打印意图。回滚后
同样需要重启网关才生效。

**插件升级后怎么办**：插件升级会覆盖 `dist/index.cjs`，补丁随之丢失。核验脚本会因此报漂移
（已应用标记还在、标记串不在），并在下一次部署时被拦。注意 2.0.4 的代码形状不同，直接重跑
apply 会因版本闸或锚点闸不符而拒绝（退出码 3、零写入）——此时先对照新版插件源码重新核对替换 /
插入块，再改声明里的版本与原始哈希，不在没核对过的代码上打补丁。声明工件与四个脚本的落点由
部署清单铺放，升级后先跑一次部署铺放，再按上面的预检、手工语法检查、应用、重启顺序处理。

## 关键环境变量

| 变量 | 含义 | 典型值 / 说明 |
|---|---|---|
| `GATEWAY_DEPLOY_DIR` | 部署源 | **live 引擎配置真身在 `deploy/xiaozhi-docker-data/`**（bind-mount 进容器 `data/`；`main/xiaozhi-server` 是 stale decoy，勿读勿写——261013 批修正本行旧注记）；manifest 化后该变量仅 overlay 渲染期内部使用 |
| `GATEWAY_SERVICE` | systemd 单元名 | `xiaozhi`（容器引擎） / `kidpal-front`（TLS front） |
| `GATEWAY_CERT_PATH` | 证书路径（frozen） | `/opt/kidpal/xiaozhi-esp32-server/cert/server.pem`（+ 同名 `server.key`，chmod 640） |
| `DAEMON_ENV` 等渲染源 | overlay 渲染输入 | 由 `apply-xiaozhi-overlay.sh` 从 `secrets.env` 注入 provider 配置 |

> live 验收运行期提示：冻结 live 断言 `test_a4_live_provider_config_declared_on_ecs` 读 `${GATEWAY_DEPLOY_DIR}/config.yaml`——跑 live 时显式置 `GATEWAY_DEPLOY_DIR=/opt/kidpal/xiaozhi-esp32-server/main/xiaozhi-server`（或把 provider 声明放该层 config.yaml）。见 review-packet residual risk「live A4 路径错位」。

## Secrets 管理

- **真实 secrets 只存 ECS** `server/deploy/secrets.env`（chmod 600）；**仓库仅保留** `secrets.env.example` 占位模版。
- `apply-xiaozhi-overlay.sh` 渲染 `data/.config.yaml` 时从 `secrets.env` 注入，**绝不硬编码**、不进镜像层。
- **设备共享单 token**（决策 22）：≥22 字符 / ≥128-bit，`auth.authorize` constant-time 比对；**token 未设 = 拒绝服务**（不留 validation-mode 后门）。
- `OPENCLAW_TOKEN`：brain loopback token（与 `server/shim.py` 共用，shim 随 WS 包退役）。
- 云端 ASR 凭据（决策 19 云优先 / V23；终选 Qwen3ASRFlash，human 2026-09-06）：`DASHSCOPE_API_KEY` 留空 = live ASR 已标注为 known credential gap（human 待办），结构面仍按可声明形状实现，不伪造绿。
- 本仓 grep 复查零泄漏：`sk-sp-` / 真 token 值全部只出在 ECS `secrets.env`(600)，git 树内无可回显值。

## 证书与轮换（GWA-A9 / ARQ-260902-cert-lifecycle-deadlock）

- `cert-renew.sh renew|force`：`-days 7300`（20 年 ≥ 决策 22 的 ≥10 年），幂等轮换（auto 对未到期有效证书跳过）。
- `cert-warn-expiry.sh`：解析 `notAfter`，30 天窗口内/已到期 → WARN + 非零退出（挂 cron/systemd）。
- 到期死局 = **accept-as-risk 记账**（human 2026-09-04）：验收面不变，不 OTA 提前，watchlist 留待 OTA 建立或证书剩余 <5 年时复议（ARQ-260903 登记）。