---
changeId: 261211-deploy-observability-batch
rigor: lite
riskTier: medium
sourceType: planning-workstream
reviewed-by: architect（/triage-change 比例化 review，2026-12-11；human 同日「分析完你就建包，然后开始 build feature 去开发」全权委托落地）
date: 2026-12-11
---

# 261211-deploy-observability-batch — 部署可观测性：engine-patch 机械断言 + TTS 合成探针 + 告警通知

## 0. 分流裁决记录（/triage-change，2026-12-11）

- 五档 = **② 单包 Lite**；riskTier = **medium**；sourceType = **planning-workstream**（挂既有 `delivery/workstreams/tech-debt-reduction`，`planningImpact: attach-existing`）；`deliveryImpact: none`；`gateProfile: [test-quality, docs-sync]`。
- rationale 摘要：单一 owning 面（`server/deploy/**`），无悬挂契约决策、无迁移删数、一轮可收。不升 Full：安全轴 / 真库 / 迁移 / 契约 / `core.*` 信号零命中。不判 ③：另一包 `261211-dashscope-tts-backup` 同属实现面，串行两次 `/build-feature` 即可，不需要 portfolio-planner 拆包。不判 ⓪ nano：有新行为验收语义（探针三态、标记行三态判定、告警去重）且多文件。
- **新机制批判定：未命中**。docker CLI、systemd timer、告警状态件、OpenClaw cron trigger 都是既有机制的常规新用法；没有新子系统、新外部依赖集成、新数据迁移。
- 逃生门：**NO_CONTRACT_CHANGE**——设备下行仍为引擎既有 Opus 帧；provider 选择是引擎内部配置；告警状态件非跨系统消费形状。不派 `architect-reviewer` 四分类（无「疑似触契约」点）。
- 四面：需求面（仅另一包）、架构面（两包合并后文档批）、实现面（本包）三面动；契约、治理不动。spine = `delivery/intake/261211-deploy-observability-batch.md`。
- **lite 判注**：本包验收内循环在 host 侧闭环——`server/tests/` 用假 `docker` 可执行子进程真跑脚本，`server/acceptance/` 做接线级冻结断言；零固件编译面、零网络合成、零第三方服务依赖，快路径适用。
- 本 plan 是 architect 审过的 reviewed plan，planner **只读消费、改需留痕**；builder/fixer 发现 changeManifest 不够 → 经 planner 带根因假设走扩单通道回评 architect。

## 1. 背景与来源

- debt：`docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md`（每日 TTS 探针）、`docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md`（engine-patch 缺机械门）、`docs/debt/tech/TECH-261012-edgetts-403-hotpatch.md`（容器重建后 TTS 出声证据）。
- workstream：`delivery/workstreams/tech-debt-reduction/task_plan.md` W2 项 9。
- 现状事实（2026-12-11 主线程 live 只读实测）：deploy-clone @ `f7b2aef5`、`drift_count: 0`、五条 engine-patch/edge-tts bind-mount 在位、容器内 `edge_tts.__version__` = 7.3.1、近 24h 四条 `patch active` 标记行。
- 缺口：① engine-patch 的「挂载在位 / 标记行」仍是 README 里的人工核验，无机械门；② 没有 TTS 可用性探针，edge-tts 再被微软收紧时只能等孩子卡思考页；③ `deploy-drift.json` 自 261013 起没有任何机械消费者，写文件没人看。

## 2. 设计

### 2.1 engine-patch 机械断言：`server/deploy/engine_patch_check.py`（新增）

由 `verify-deploy.sh` 尾部调用（与 Honcho 段同款接法：非零退出则 `VERIFY_RC=1`），也可单独手动执行。

**期望挂载集来源**：从 live 的 `server/deploy/docker-compose.yml`（manifest 已登记的那份）解析 `xiaozhi-esp32-server` 的 volumes，取宿主路径以 `./engine-patch/` 开头的条目；期望宿主绝对路径 = compose 文件所在目录 + 相对路径。**不在脚本里另抄挂载清单**——备份 provider 等后续新增挂载自动被覆盖。

**四项检查**：

1. **挂载在位**：`docker inspect` 运行中容器的 Mounts，逐条核对 Source 与 Destination；缺任一条即漂移。
2. **容器内字节一致**（单文件挂载，现为 `connection.py` / `kidpal_display_strip.py` / `openai.py`）：`docker exec` 在容器内算该文件 md5，与宿主侧挂载源文件比对——排除「宿主原子替换、容器仍看旧 inode」。
3. **edge-tts 版本与遮蔽生效**：容器内读 `edge_tts.__version__` 与 `edge_tts.__file__`；期望版本从 compose 里 `edge_tts-<版本>.dist-info` 目录名解析（不另写常量）；`__file__` 必须落在被挂载的 site-packages 目录下。
4. **标记行三态判定**（消「安静时段假红」）：
   - 取容器 `StartedAt`，只看 `docker logs --since <StartedAt> --timestamps`。
   - 有 `kidpal display-strip patch active` → 绿。
   - 没有标记，但存在**早于宽限期（默认 120 秒）的建连行** → 红。建连行 = 上游原生代码在 `handle_connection` 开头打印的 `conn - Headers:`，补丁丢失时原生代码同样打印，是独立于补丁的活动信号。
   - 没有标记也没有建连 → **不判**（`pending-connection`），不算漂移。
   - 附加确定性红：日志出现 `kidpal persistent-session patch INACTIVE`（现有 `connection.py` 在 openai.py 挂载丢失时打 ERROR）即漂移。

**失败语义**：退出码 0 全绿或不判 / 1 有漂移 / 2 脚本自身错误。判红时三个时机都让 `verify-deploy.sh` 退出 1；脱困口 = `deploy.sh --first-run`（README 写明）。状态件原子写 `/opt/kidpal/alerts/engine-patch.json`；`verify-deploy.sh` 部署前调用带 `--no-alerts` 时透传不写。

**不做**：不给 engine-patch 增加进程启动期标记（改 `connection.py` 属引擎补丁面语义变更，收益小、回归风险大；容器内字节比对 + 建连标记已足够）。

### 2.2 TTS 合成探针：`server/deploy/tts_probe.py` + `kidpal-tts-probe.service/.timer`（新增）

**在哪跑**：`docker exec xiaozhi-esp32-server python3 -c <内嵌小程序>`，容器内直接调 `edge_tts.Communicate().stream()`。只有容器内才解析到被 bind-mount 遮蔽的 7.3.1 并走与引擎相同的网络路径；宿主 venv 会测到宿主自己的 edge-tts（假绿风险）。

**判据（三态，不采纳「非 403 即绿」）**：

| 结果 | 状态 |
|---|---|
| 收到音频字节 > 0 | `green` |
| 握手被拒且状态码 403 | `red` |
| 握手成功但零音频 | `red` |
| 引擎容器未运行 | `red` |
| 超时 / 其它 4xx/5xx / DNS 或网络失败 / 输出无法解析 | `unknown` |
| 宿主 docker 不可用 / 脚本异常 | 退出 2 |

- 超时默认 20 秒（env 可调）；debt 里「3 秒」是草拟值，过紧会误报。
- **持续不可判升级**：连续 3 次 `unknown` 升级为 `red`（计数从上一份状态件读取），避免单次网络抖动误报，也避免永远判不了而假绿。
- 退出码：0 = green 或未升级 unknown；1 = red；2 = 自身错误。red / 2 让 systemd unit 进入 failed，`systemctl --failed` 可见。

**告警落点**：独立文件 `/opt/kidpal/alerts/tts-probe.json`，**不并入 `deploy-drift.json`、不进 `verify-deploy.sh`**——`deploy.sh` 部署前会因漂移 REFUSE，外部网络抖动塞进去会误拦部署。两者语义不同：漂移 = live 与仓库是否一致；探针 = 外部依赖现在是否可用。

**频率与形态**：独立 timer，`OnCalendar=*-*-* 00/6:41:00`（每 6 小时、错开整点）、`Persistent=true`；不并进 04:17 的 drift timer。

**状态件字段**：`checked_at` / `state` / `reason` / `latency_ms` / `audio_bytes` / `edge_tts_version` / `consecutive_unknown` / `first_red_at` / `last_green_at` / `container`；按 target 分槽（为包二备份目标预留结构）。

### 2.3 告警通知通道（并入本包）

`deploy-drift.json` 自 261013 起无机械消费者；探针只写文件不改变「发现靠孩子」的路径。复用 261031 的 trigger + gate 模式：

- 新增 `server/deploy/openclaw-patch/ops_alert_gate.py`：读 `deploy-drift.json` 与 `tts-probe.json`，带去重与确认状态件，输出是否触发的 JSON。
- 新增薄壳 `server/deploy/openclaw-patch/triggers/ops-alert.trigger.js`。
- manifest `cron_jobs` 增一个定时作业（建议每小时），由 main agent 给家长发 QQ 消息。
- 这样顺带补上漂移告警一直没人看的旧缺口。

### 2.4 接线改动

- `server/deploy/deploy.sh`：timer 重载段泛化，对 `kidpal-deploy-drift` 与 `kidpal-tts-probe` 两个 timer 都处理；判据从 `systemctl list-unit-files` 改为「单元文件是否在 `/etc/systemd/system/`」（原判据要等 bootstrap 手工安装 + reload 后才成立，新 timer 没有这一步，首铺不会被启用）。
- `server/deploy/manifest.yaml`：新增 tts-probe 的 service 与 timer 两条（`owner: deploy.sh`、`verify: md5`、`restart: none`）；探针脚本与检查脚本沿 `verify-deploy.sh` 先例不登记（从 deploy-clone 运行）。
- `server/deploy/ecs-bootstrap.md`：加新 timer 安装步。
- `server/deploy/README.md`：「核验方式」节从人工步骤改述为机械核验（三个时机 + 探针 timer + 告警闸）；保留「镜像升级前先对上游 `core/` diff」提示（机械断言抓不到语义漂移）。
- **首次部署注意**：manifest 新增条目在 live 尚无对应文件，部署前核验会报缺失并拒绝——本次部署需 `--first-run`（清单已有同款先例注记）。

## 3. 验收

### 3.1 单元测试（`server/tests/test_deploy_observability_units.py`，新增）

沿 `test_cron_triggers_units.py` 的「假 CLI 真跑」先例：临时目录造假 `docker` 可执行文件，让脚本子进程真跑，断言真实退出码与输出。

- 挂载：全对 / 缺一条 / 容器内摘要不符 / 版本回落到 7.2.6。
- 标记行：有则绿；无标记且无建连 = 不判；无标记且有超宽限期建连 = 红；无标记且建连仍在宽限期 = 不红；出现 INACTIVE 行 = 红。
- 探针：green / 403 / 超时 / 连续 3 次 unknown 升级 / 零音频 / 容器未运行 / docker 缺失退出 2。
- 隔离性：探针不碰 `deploy-drift.json`；探针红不影响 `verify-deploy.sh` 退出码。

### 3.2 冻结验收（`server/acceptance/test_deploy_observability_batch.acceptance.py`，DOB-A1 起）

| 编号 | 断言 |
|---|---|
| DOB-A1 | `verify-deploy.sh` 尾部接入 engine-patch 段，非零则 `VERIFY_RC=1`，`--no-alerts` 透传 |
| DOB-A2 | `verify-deploy.sh` 不含任何网络合成调用（防日后把探针并回漂移核验） |
| DOB-A3 | manifest 登记了 tts-probe 两条 unit 文件条目 |
| DOB-A4 | timer 错开整点且 `Persistent=true`；service 执行路径指向 deploy-clone |
| DOB-A5 | `deploy.sh` 对两个 timer 都做重载与启用，判据是单元文件在位 |
| DOB-A6 | 检查脚本不硬编码挂载清单，期望集只从 compose 推导 |
| DOB-A7 | README 核验方式节已改述，并保留上游 diff 提示 |
| DOB-A8 | bootstrap 含新 timer 安装步 |
| DOB-A9 | 告警闸去重行为（同一条告警在确认前不重复推送） |
| DOB-A10 | `ops-alert.trigger.js` 登记与 manifest 作业条目 |
| DOB-A11 | 探针状态件为独立 `tts-probe.json`，不写 `deploy-drift.json` |

**红基线**：冻结前 `engine_patch_check.py`、`tts_probe.py`、两个 unit 文件都不存在，`verify-deploy.sh` 没有 engine-patch 段——A1/A3/A4/A5 冻结即红。

### 3.3 live 段（loop 内不执行，运维轮产出，证据落 `live-evidence.md`）

- DOB-L1：手动触发探针服务，退出 0，状态件 `state=green`。
- DOB-L2：`verify-deploy.sh` 退出 0，engine-patch 段报告挂载全在位。
- DOB-L3：`systemctl list-timers` 能看到探针下一跳。
- DOB-L4：告警闸演练一次（可造临时红或 dry-run），确认 QQ 通道可达。

## 4. scope / changeManifest 种子

```text
server/deploy/engine_patch_check.py                          新增
server/deploy/tts_probe.py                                   新增
server/deploy/kidpal-tts-probe.service                       新增
server/deploy/kidpal-tts-probe.timer                         新增
server/deploy/verify-deploy.sh                               修改
server/deploy/deploy.sh                                      修改
server/deploy/manifest.yaml                                  修改
server/deploy/README.md                                      修改
server/deploy/ecs-bootstrap.md                               修改
server/deploy/openclaw-patch/ops_alert_gate.py               新增
server/deploy/openclaw-patch/triggers/ops-alert.trigger.js   新增
server/tests/test_deploy_observability_units.py              新增
server/acceptance/test_deploy_observability_batch.acceptance.py 新增
```

**回归种子**（既有测试可能读这些文件）：

- `server/acceptance/test_261022_honcho_memory.acceptance.py`（含 `verify-deploy.sh` 源锚）
- `server/acceptance/test_261031_openclaw_cron_trigger_gating.acceptance.py`（trigger 段锚 + manifest 作业核验）
- `server/acceptance/test_261010_engine_decision21_overlay_persist.acceptance.py`、`test_261022_m5_k1_prompt_carrier_migration.acceptance.py`（manifest / 渲染锚）
- `server/tests/test_cron_triggers_units.py`、`test_schedule_health_gate_units.py`（告警闸同族）

## 5. 风险与边界

- **误拦部署**：engine-patch 断言红会挡住下一次部署，而那次部署可能正是修复手段；脱困口 = `--first-run`，README 必须写明。
- **告警噪音**：QQ 通知必须带去重与确认；同一告警未确认前不重复推送。
- **live 段不在 loop 内**：本包合并只需 host 侧验收全绿；debt 结项只在运维轮 live 证据落账后由主线程翻转。
- **合并门**：live 段不在 loop 内执行，supervisor 的 all-mock 启发式可能再次假阳并升级 human（与 261206 / 261210 同型）——planner 按既有流程处理，不自行假设。
- **不触碰**：`docs/contracts/**`、`docs/architecture.md`（架构文档批另走 `/arch-change`）、`.claude/**`。

## 6. runbook

1. planner `/build-feature 261211-deploy-observability-batch`（本 pod，`dev/pod-m2`）。
2. 合并后主线程：先部署包一（`deploy.sh --first-run`），验证 engine-patch 断言与探针 live 绿。
3. 需求面回填后跑包二 `261211-dashscope-tts-backup`；两包都合并后做架构文档批与完整运维轮（容器重建 + 切换演习）。