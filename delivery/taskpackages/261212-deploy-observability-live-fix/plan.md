---
changeId: 261212-deploy-observability-live-fix
rigor: lite
riskTier: medium
sourceType: regression
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-deploy-observability-live-fix — 261211 两包 live 首铺收口（路径 / 可见性 / 音色）

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = medium；sourceType = regression（触发源 = 261211 两包 live 首铺
  自检与探针实测，上游 = `delivery/intake/261211-deploy-observability-batch.md`）。
- 非新机制批：无新子系统 / 新外部依赖 / 新数据迁移。
- 不判 nano：有新行为决策（相对路径基目录的解析顺序、默认密钥来源、timer 失败可见性），需行为级
  验收测试 case。
- 不判 Full：无安全轴变更（密钥处理方式不变、不打印值）、无真库、无迁移、无契约决策。
- 不拆包：三处缺陷同属一个修法族（deploy-clone 内运行的脚本把「仓库相对路径」误当「live 部署
  路径」，或把 live 失败静默吞掉），改动面同属 `server/deploy`，同一次 live 部署收口。
- lite 判注：验收内循环在 host 侧闭环（假 docker 子进程真跑 + 函数级断言 + 源锚），零网络合成、
  零真 docker、零固件编译面，快路径适用。
- 逃生门：NO_CONTRACT_CHANGE——零 wire、零契约、零固件、零 manifest 改动。
- 音色变更（第 2.4 节）并入本包：spine q4 原本就写明「音色在切换演习时 human 听过再定，模型/音色
  均为配置项」；本次 human 2026-12-12 持板听音后定选 `longwan_v3.1`（龙婉），属按既定裁定完成
  定选，不是新方向。需求面（NFR-SEC-2 ⑥）只点名模型、不含音色，零需求改动。
- planner 只读消费本 plan，改需留痕；changeManifest 不够走扩单通道回评 architect。

## 1. 背景（证据 = ECS 实测 2026-12-12 03:42–03:47 CST，deploy-clone @ e69919ca）

三处缺陷同属一个修法族：deploy-clone 内运行的脚本把「仓库相对路径」误当成「live 部署路径」，
或把 live 失败静默吞掉。

1. **engine_patch_check.py 路径假红**：`_resolve_compose()` 默认取脚本同目录 compose，
   `_engine_patch_mounts()` 以脚本同目录展开 `./engine-patch/...`，得
   `/opt/kidpal/deploy-clone/server/deploy/engine-patch/...`；容器实挂源在
   `/opt/kidpal/xiaozhi-esp32-server/deploy/engine-patch/...`。结果 5 条 mount 假红 + 1 条
   digest 假红（line-ending 归一后 md5 相等）。实测
   `KIDPAL_COMPOSE_FILE=/opt/kidpal/xiaozhi-esp32-server/deploy/docker-compose.yml` 时
   `drift_count=0`（挂载全在位、字节一致、edge-tts 7.3.1、标记行在场）。
2. **deploy.sh timer 段**：两个 timer 的 `systemctl enable --now` 带 `2>/dev/null || true`；
   首铺后 `kidpal-tts-probe.timer` 实际 `disabled`，失败原因无任何输出（事后手工 enable 成功，
   06:41 首跳）。
3. **tts_probe.py 的 `_resolve_dashscope_key()`**：默认回落 `脚本同目录/secrets.env`（ECS 上
   不存在）；备份槽恒判 red「DASHSCOPE_API_KEY 为空——备份降级」。live 真身 =
   `/opt/kidpal/xiaozhi-esp32-server/deploy/secrets.env`（root 600，键非空）。
4. **音色定选（human 2026-12-12）**：切换演习功能面通过（设备出声、display 画面下发正常、
   播报未混入原始 display 内容），但 `longanhuan_v3.1` 音色「太叼，不适合产品定位」；human 从
   官方音色表 12 个候选样音中选定 `longwan_v3.1`（龙婉，细腻柔声）。
5. **overlay 注释插值密钥（原包 pod-retro NIT 5）**：`apply-xiaozhi-overlay.sh` 第 77 行起为
   未加引号的 `<<EOF`，第 108 行注释中的 `$DASHSCOPE_API_KEY` 被插值成真实密钥。live 渲染产物
   注释已实测含密钥明文；密钥仍由同文件 `api_key:` 行合法承载，不是新暴露面，但注释泄漏无必要。

根因（缺陷 1/3 共性）：既有单测与验收只覆盖显式 env 覆盖路径（`KIDPAL_COMPOSE_FILE` /
`KIDPAL_SECRETS`），默认路径行为从未被机判钉住；timer 段只有源锚、失败分支不可见。

## 2. 设计

### 2.1 engine_patch_check.py：相对路径基目录与 compose 来源同源解析

- 新增常量 `DEFAULT_ENGINE_DEPLOY_DIR = "/opt/kidpal/xiaozhi-esp32-server/deploy"`
  （= `manifest.yaml` 中 `server/deploy/docker-compose.yml` 条目 dst 的父目录）。
- 基目录规则（冻结）：
  1. compose 取自 `KIDPAL_COMPOSE_FILE` / `KIDPAL_COMPOSE` → 基目录 = 该文件所在目录
     （显式覆盖即全权；live 上手工指定该环境变量的既有用法与 03:42 实测结果不变）；
  2. 否则取自 `KIDPAL_DEPLOY_DIR` → 基目录 = 该目录；
  3. 否则（脚本同目录的仓库副本，即 systemd timer 与 verify-deploy.sh 的默认调用形态）→
     基目录 = `DEFAULT_ENGINE_DEPLOY_DIR`。
- compose **内容**来源不变（仍可取 deploy-clone 的仓库副本）；期望挂载集仍只从 compose 现推，
  不另抄清单。期望集保持仓库侧权威，不随容器自身创建配置自指漂移。
- 无静默回退：基目录下挂载源不存在 → 既有「宿主挂载源缺失」判红（exit 1），不回退脚本同目录。
- report 增记 `compose_path`、`mount_base_dir` 两字段，下次路径类假红可直接从状态件定位。
- 被否决备选：读容器标签 `com.docker.compose.project.config_files`（期望集自指、降级分支多）。

### 2.2 tts_probe.py：默认 secrets 路径指 live 引擎部署目录

- 新增同一常量 `DEFAULT_ENGINE_DEPLOY_DIR`；`DEFAULT_TTS_CONFIG` 改由它派生（单源）。
- `_resolve_dashscope_key()` 默认文件 = `DEFAULT_ENGINE_DEPLOY_DIR + "/secrets.env"`；
  优先级不变：env `DASHSCOPE_API_KEY` > `KIDPAL_SECRETS` > 默认文件。
- 不采用「在 systemd unit 里加 Environment 绕过」——会制造与 manifest 登记单元文件的 md5 漂移。
- 密钥值不得出现在任何输出、状态件或 reason 字符串中（现状已如此，本包不得破坏）。

### 2.3 deploy.sh：timer 启用失败可见

- 两个 timer 的 `systemctl enable --now` 不再抑制 stderr、不再 `|| true`；失败时输出 `WARN`
  （含 timer 名与捕获的 stderr），脚本继续、成功路径不变。不加重试、不改为失败即中止部署。
- 参考形状：

  ```bash
  for t in kidpal-deploy-drift.timer kidpal-tts-probe.timer; do
    [ -f "$TIMER_DIR/$t" ] || continue
    if ! out="$(systemctl enable --now "$t" 2>&1)"; then
      echo "WARN: systemctl enable --now $t 失败（部署继续，请手工启用并排查）：$out" >&2
    fi
  done
  ```

- 保持 DOB-A5 的五个源锚（`kidpal-deploy-drift`、`kidpal-tts-probe`、`/etc/systemd/system`、
  `daemon-reload`、`kidpal-tts-probe.timer`）仍然命中。

### 2.4 备份 TTS 音色：`longanhuan_v3.1` → `longwan_v3.1`

- `server/deploy/provider.config.yaml` 的 AliBL `voice` 改为 `longwan_v3.1`。
- `server/deploy/apply-xiaozhi-overlay.sh` 的 heredoc 渲染字面量同步改（已实读：overlay 是硬编码
  模板，不从 `provider.config.yaml` 渲染；两处必须同改，DTB-A1/A5 共用同一常量天然钉住同值）。
- 模型 `qwen-audio-3.1-tts-flash` / `format: pcm` 不变；需求面与 manifest `.config.yaml` 锚集
  （`AliBL` / `qwen-audio-3.1-tts-flash`，不含音色字面）零改动。

### 2.5 overlay 注释不插值密钥

- `apply-xiaozhi-overlay.sh` 第 108 行注释 `$DASHSCOPE_API_KEY` 转义为 `\$DASHSCOPE_API_KEY`，
  渲染产物注释保持字面占位符；密钥仅出现在两处合法的 `api_key:` 承载位（AliBL 与
  Qwen3ASRFlash）。

## 3. 验收

### 3.1 单元测试（并入既有两件，假 docker 真跑 / 函数级）

`server/tests/test_deploy_observability_units.py` 增：

- 默认基目录：剥净 `KIDPAL_COMPOSE_FILE` / `KIDPAL_COMPOSE` / `KIDPAL_DEPLOY_DIR` 运行，
  状态件 `expected_mounts[*].source` 全部落在 `DEFAULT_ENGINE_DEPLOY_DIR` 下；
- `KIDPAL_DEPLOY_DIR` 作基目录；
- 显式文件 env 同时存在时以显式文件所在目录为准。

`server/tests/test_tts_backup_switch_units.py` 增：

- 默认 secrets 路径 == `<引擎部署目录>/secrets.env`（函数级，用桩值，不读真文件）；
- env `DASHSCOPE_API_KEY` 优先于 `KIDPAL_SECRETS` 文件（两个不同桩值区分）；
- 夹具音色同步为 `longwan_v3.1`。

### 3.2 冻结验收（新件 DOL-A1..A6）

见 `server/acceptance/test_deploy_observability_live_fix.acceptance.py`：

| 编号 | 可机判断言 | 冻结时点 |
|---|---|---|
| DOL-A1 | 默认 compose 相对路径基 = 引擎部署目录：剥净三个相关 env，假 docker 真跑 `engine_patch_check.py`（alerts 开），`engine-patch.json` 的 `expected_mounts[*].source` 全部以「manifest.yaml 中 `server/deploy/docker-compose.yml` 条目 dst 的父目录」开头（期望目录从 manifest 现推，测试内不写死） | 设计态红 |
| DOL-A2 | env 覆盖仍优先（must-stay-green）：`KIDPAL_COMPOSE_FILE` 指向临时目录中的 compose 副本时，`expected_mounts[*].source` 全部落在该临时目录；既有 18 条单测与 DOB-A12 不动即绿 | 现态绿 |
| DOL-A3 | 降级 fail-loud：默认基目录下挂载源在 host 不存在时，退出码 1 且输出含「宿主挂载源缺失」与引擎部署目录路径；不得 exit 2、不得静默回退脚本同目录 | 设计态红 |
| DOL-A4 | 备份探针默认密钥路径：`tts_probe.py` 默认 secrets 路径解析为「manifest 现推的引擎部署目录 + `/secrets.env`」（函数级断言 + 源锚常量与 manifest dst 父目录逐字一致）；`KIDPAL_SECRETS` 与 env `DASHSCOPE_API_KEY` 的优先级由单测钉住。断言只涉路径与桩值，不读取、不打印任何真实密钥 | 设计态红 |
| DOL-A5 | timer enable 失败可见：`deploy.sh` 中两个 timer 的 `systemctl enable --now` 均不再匹配 `2>/dev/null` 加 `|| true` 的抑制形态；失败分支输出含 `WARN` 与对应 timer 名；成功路径不变（`daemon-reload` 与两个 timer 启用语句在场，DOB-A5 五个源锚保持命中） | 设计态红 |
| DOL-A6 | 渲染产物注释不插值密钥：离线真跑 `apply-xiaozhi-overlay.sh`（桩 secrets.env），渲染产物文本中桩密钥值恰好出现 2 次（AliBL 的 `api_key:` 行与 Qwen3ASRFlash 行），且注释行为字面 `$DASHSCOPE_API_KEY` | 设计态红（现为 3 次） |

音色变更由修订后的 DTB-A1 与 DTB-A5 承载，不在 DOL 内重复设条目。

### 3.3 DTB 冻结件与单测修订清单

`server/acceptance/test_dashscope_tts_backup.acceptance.py`（**仅 acceptance-author**）：

1. 文件头部追加修订记录块（只追加，不覆盖原红基线记录）：修订日期 2026-12-12；归属 changeId
   `261212-deploy-observability-live-fix`；范围 = 仅重钉配置值 `BACKUP_VOICE`
   （`longanhuan_v3.1` → `longwan_v3.1`）及说明文字同步，断言语义与强度不变；依据 = human
   2026-12-12 持板听音选定龙婉 + 触点①确认；修订后红基线 = DTB-A1、DTB-A5 两红（builder
   动工前实测登记）。
2. `BACKUP_VOICE = "longwan_v3.1"`（行尾注释标明 261212 修订来源）；`BACKUP_ANCHOR_TOKENS`
   自动跟随。
3. 强度申报中的旧音色字样与 DTB-A1 docstring 同步为 `longwan_v3.1`。
4. DTB-A1 与 DTB-A5 的断言代码不动，随常量生效。

`server/tests/test_tts_backup_switch_units.py`（builder）：

1. `BACKUP_VOICE = "longwan_v3.1"`。
2. 解析器夹具 `voice: longwan_v3.1`（与常量一致）。
3. 新增 3.1 节所列默认 secrets 路径与优先级用例。

### 3.4 live 段（loop 外，主线程运维轮，证据落 live-evidence.md）

- DOL-L1：`deploy.sh --first-run` 部署本包后，不带任何 env 跑 `verify-deploy.sh` → 退出 0、
  `drift_count=0`、engine-patch 段输出 `OK`。
- DOL-L2：`systemctl start kidpal-tts-probe.service` → edge 与 alibl 两槽均 green
  （alibl 使用 `longwan_v3.1` 合成，`audio_bytes>0`）。
- DOL-L3：部署输出 timer 段无 WARN；若有 WARN 当场排查并记录原因。
- DOL-L4：`kidpal-ops-alert` 作业在位后手工跑一次告警闸，确认 `fire:false`；
  `.config.yaml` 的 `voice` 为 `longwan_v3.1`、注释为字面 `$DASHSCOPE_API_KEY`、密钥只在两处
  `api_key:` 承载位。

## 4. scope / changeManifest

实现面：

- `server/deploy/engine_patch_check.py`（缺陷 1：相对路径基目录）
- `server/deploy/tts_probe.py`（缺陷 3：默认 secrets 路径）
- `server/deploy/deploy.sh`（缺陷 2：timer 启用失败可见）
- `server/deploy/provider.config.yaml`（音色 → `longwan_v3.1`）
- `server/deploy/apply-xiaozhi-overlay.sh`（音色字面同步 + 第 108 行注释转义）
- `server/deploy/README.md`（核验方式节补默认路径口径与 env 覆盖口）

测试面：

- `server/tests/test_deploy_observability_units.py`（新增默认基目录与优先级用例）
- `server/tests/test_tts_backup_switch_units.py`（新增默认 secrets 路径与优先级用例；夹具音色同步）
- `server/acceptance/test_deploy_observability_live_fix.acceptance.py`（新增冻结件）
- `server/acceptance/test_dashscope_tts_backup.acceptance.py`（**仅 acceptance-author 修订**，
  builder 与 fixer 禁写；changeManifestNotes 须写明）

簿记面（integrator / 主线程）：

- `delivery/intake/261211-deploy-observability-batch.md`（imp anchors 回填，含音色定选）
- `delivery/workstreams/tech-debt-reduction/progress.md`、`task_plan.md`

不改：`verify-deploy.sh`、`manifest.yaml`、两个 systemd unit、`ops_alert_gate.py`、
`docs/contracts/**`、`docs/architecture.md`、`.claude/**`。`docs/debt/tech/`
`TECH-261023-edge-tts-drm-single-point.md` 第 49 行提到的旧音色属历史记录，不回改。

回归种子（must-stay-green）：

- `server/tests/test_deploy_observability_units.py` 既有 18 条、`test_tts_backup_switch_units.py`
  既有用例；
- `server/acceptance/test_deploy_observability_batch.acceptance.py`（DOB-A5 / A6 / A12）；
- `server/acceptance/test_dashscope_tts_backup.acceptance.py`（DTB-A1..A8，音色重钉后）；
- `server/acceptance/test_261010_engine_decision21_overlay_persist.acceptance.py` 与
  `test_261022_m5_k1_prompt_carrier_migration.acceptance.py`（两者离线真跑 overlay 并核
  `.config.yaml` 锚集，须在音色与注释转义后保持绿）；
- `server/acceptance` 全量离线基线零新增红（动工前实测 @ bedd296a = 563 passed / 0 failed /
  9 deselected / 45 subtests passed）。

## 5. 风险与边界

- 假绿方向：基目录修对后，若容器被从非受管目录的 compose 重建，期望集仍取自仓库 → 判红
  （正确的漂移语义）。
- 部署自锁：当前 live 的旧 `engine_patch_check.py` 在默认路径下假红，`deploy.sh` 的部署前
  漂移拦截会 REFUSE 普通部署；本包必须用 `bash server/deploy/deploy.sh --first-run` 部署
  （README 已写明的脱困口）。部署后自检跑的是新脚本，engine-patch 段应直接转绿。
- alibl 修好后每 6 小时有一次真实 DashScope 合成（极小费用与出网），spine q4/q5 已接受。
- 合并门：live 段不在 loop 内执行，supervisor 的 all-mock 启发式可能再次假阳升级，planner
  按既有流程处理。
- DOL-A1 / DOL-A3 依赖「host 上不存在 `/opt/kidpal/xiaozhi-esp32-server/deploy`」，这套离线
  验收不应在 ECS 上运行。

## 6. live 时序（主线程运维轮）

前提更正：live 缺 `kidpal-ops-alert` cron 作业，是 `deploy-drift.json` 里一条真实漂移
（03:42 自检 `drift_count: 1`）；该作业不存在，所以当前没有任何路径会推 QQ。

1. 修复落地前不对 live 做任何动作。04:17 的每日检查会再次得到同一条真实漂移加 engine-patch
   假红，漂移 service 单元进入 failed，可接受。不做热修（会制造新的 md5 漂移）。
2. 部署本包必须用 `bash server/deploy/deploy.sh --first-run`：部署前拦截会因「cron 作业缺失」
   与 engine-patch 假红两处而 REFUSE 普通部署。本包改了 `provider.config.yaml`
   （manifest 登记为 `restart: engine`），deploy.sh 会重跑 overlay 渲染并 `docker restart`
   引擎，设备会断开数秒后自动重连。
3. 部署后自检预期仍是退出 1，且只剩一条发现（`kidpal-ops-alert` 作业缺失）；engine-patch 段
   此时应输出 `OK`。deploy.sh 的自检在 `set -e` 下非零即停，最后一行 `DEPLOY OK` 不会打印，
   这是既有的 fail-loud 设计，不是故障。
4. 紧接着按 README 手工创建 `kidpal-ops-alert` 作业（内联 `ops-alert.trigger.js`），然后立刻
   不带任何 env 跑一次 `bash server/deploy/verify-deploy.sh`，预期退出 0、`drift_count=0`、
   engine-patch 段 `OK`。两步背靠背：创建作业之后、下一次干净 verify 之前，
   `deploy-drift.json` 里还是那条陈旧的「作业缺失」发现。
5. 手工跑一次告警闸确认输出 `fire:false`；`systemctl start kidpal-tts-probe.service` 确认
   edge 与 alibl 两槽均 green（alibl 使用真实密钥并以 `longwan_v3.1` 合成）。
6. 核对 live 渲染产物 `.config.yaml`：`voice` 为 `longwan_v3.1`；注释行为字面
   `$DASHSCOPE_API_KEY`；密钥只出现在两处 `api_key:` 承载位。
7. 此后普通 `deploy.sh`（不带 `--first-run`）恢复可用。

## 7. 后续小包（human 已裁，本次不落盘）

告警闸消费面扩展：`ops_alert_gate.py` 增读 `engine-patch.json`（`status=drift` 即告警）与
`tts-probe-alibl.json`（`state=red` 即告警），沿用既有指纹去重与确认状态件，验收钉住去重
语义对这两个新来源的覆盖；不改探针与检查脚本自身的判定语义。建议排在本包部署并有一次干净
verify 之后。

## 8. 残余风险

1. 告警闸在后续小包落地前仍看不到 engine-patch 真实漂移与备份探针红，窗口期内这两类问题只能
   靠状态件或 `systemctl --failed` 发现。
2. timer 启用失败的原始终因已被吞掉，本包只保证下次可见；下次部署若再现 `WARN` 再按输出排查。
3. DOL-A1 与 DOL-A3 依赖「host 上不存在 `/opt/kidpal/xiaozhi-esp32-server/deploy`」，这套离线
   验收不应在 ECS 上运行。
4. 合并门：live 段不在 loop 内执行，supervisor 的 all-mock 启发式可能再次假阳升级，planner
   按既有流程处理。