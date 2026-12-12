---
changeId: 261212-deploy-dry-run-readonly-stamp-baseline
rigor: lite
riskTier: medium
sourceType: regression
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-deploy-dry-run-readonly-stamp-baseline — 空跑只读，漂移核验改以已部署提交为基准

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = medium；sourceType = regression。
- 范围 = 方向 A（空跑不改动部署克隆的 HEAD 与工作树）加方向 C（漂移核验以
  `.deployed-commit` 戳记录的提交为基准）。把方向 C 并入本次修复是 human 在触点①的裁定
  （经主线程转达）；初版裁决只含方向 A。
- 非新机制批：没有新子系统、新外部依赖集成或新数据迁移。
- 不判 nano：「空跑不改动克隆 HEAD」与「核验以戳记录为基准」都是新的行为不变式，
  需要新的行为级验收测试 case 承载。
- 不判 Full：无安全轴、无真库、无迁移、无契约决策；改动限于同一目录下的两个脚本，
  不带参数的调用保持兼容，systemd 单元文件不改。本机测试对被测脚本与 git 状态是真跑。
- 加强条件（随 riskTier = medium 一并成立）：
  1. 基准相关的验收测试 case 不得豁免变异验证，把基准改回 HEAD 的变异必须实测转红；
  2. 实现中若发现必须修改 `engine_patch_check.py` 或 systemd 单元文件，属于出界，
     走扩单通道回评，不得就地扩。
- 契约四分类：NO_CONTRACT_CHANGE，零 wire、零契约。
- human 触点①裁定（2026-12-12）：① 档位 ② 单包 Lite；② 残余问题（人工在克隆里手动
  checkout 或 pull 同样能打破核验前提）并入本次修复；③ 修订方案确认——漂移核验（含每晚
  巡检）以戳记录的已部署提交为基准，戳文件缺失或不可解析时部署直接报错，不回落到 HEAD。
- planner 只读消费本 plan，改需留痕。

## 1. 背景与现象

`server/deploy/deploy.sh` 是 ECS 部署的唯一入口，在部署克隆 `/opt/kidpal/deploy-clone`
内运行。2026-12-12 的部署中发生如下现象：

1. 先跑 `deploy.sh --dry-run` 预览。它执行了 `git fetch origin` 与 `git checkout origin/main`，
   把克隆的 HEAD 从已部署提交 `33b7f5ab` 推到新提交 `3c70c8d2`，然后只报告了铺放清单。
2. 接着跑不带参数的正式 `deploy.sh`。部署前漂移核验报出
   `DRIFT [md5] /opt/kidpal/front/gateway/schedule.py`，脚本 `REFUSE` 退出。
3. 这不是真实漂移。线上文件与上一个已部署提交里的版本一致（行尾归一后的 md5 都是
   `e8838db8cd30` 开头），差异只来自尚未部署的新提交。
4. 处置办法是把克隆 `git checkout 33b7f5ab`，再跑正式部署，这次核验 `drift_count: 0`，部署成功。

同类失效形态有先例：`docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`
第 62 行记录了 2026-10-26 的一次同形事故，当时的处置是用 `--first-run` 绕过了部署前核验。

## 2. 根因

部署前漂移核验（第 0 步）发生在取代码（第 1 步）之前。核验由 `verify-deploy.sh` 执行，
它以部署克隆的工作树为基准读取清单、各条目源文件和触发器源文件。所以核验隐含依赖
一个前提：克隆的 HEAD 就是上一次已部署的提交。

这个前提有两种方式被打破：

- `--dry-run` 只跳过第 0 步，第 1 步照常执行，空跑把 HEAD 推到未部署的新提交却不铺放文件。
  这是 12-12 事故的直接触发方式，也是脚本自 261013 创建以来一直存在的潜在缺陷。
- 运维人员在克隆里手动 checkout 或 pull，同样会让 HEAD 离开已部署提交。

由此产生三个后果：

- 部署前核验误拦，把「尚未部署的变更」判成「线上漂移」。
- 提示里给出的出口 `--first-run` 会跳过真正的漂移拦截，缺陷会把运维引向跳过安全检查。
- 每晚巡检误报。`kidpal-deploy-drift.service` 直接运行克隆内的 `verify-deploy.sh`。
  HEAD 停在未部署的提交上时，04:17 的巡检会写出 `drift_count` 大于 0 的
  `/opt/kidpal/alerts/deploy-drift.json`，再经告警闸 `ops_alert_gate.py` 推送给家长。

## 3. 修复方案

### 3.1 空跑只读（方向 A）

1. `--dry-run` 仍执行 `git fetch origin`，它只更新远程跟踪引用，不影响 HEAD 和工作树。
2. `--dry-run` 不执行 `git checkout`。目标提交用 `git rev-parse --verify "${REF}^{commit}"`
   解析；引用不可解析时非零退出并明确报错，HEAD 保持不变。
3. 铺放清单与各条目源文件的内容从目标提交读取（`git show <提交>:<路径>`），
   不建临时 worktree，不写任何文件。目标提交里缺少某条目的源文件时明确报错。
4. 判同口径不变：沿用现有「行尾归一后比 md5」的同一段表达式，只是输入字节改来自目标提交。
5. 空跑结束时输出说明：预览基于哪个提交，部署克隆的 HEAD 保持不变。

空跑只读仍然必要，即使核验的基准已经不依赖 HEAD：克隆工作树里的脚本正是各 timer 实际
执行的代码，HEAD 停在未部署的提交上，意味着巡检运行的是未上线的脚本。

### 3.2 漂移核验以已部署提交为基准（方向 C）

`verify-deploy.sh` 增加可选参数 `--base COMMIT`，基准只决定「从仓库读什么」
（清单、条目源文件、cron 作业的触发器源文件），live 侧的读取与断言不变。

基准解析顺序：

1. 显式给了 `--base`：必须解析成提交，否则退出码 2 并明确报错，不回落到 HEAD。
2. 没给 `--base` 且戳文件存在：读取戳里第一行 `commit=` 记下的提交。戳文件存在但读不出
   提交，或提交在本克隆里不存在，退出码 2 并明确报错，不回落到 HEAD。
3. 没给 `--base` 且戳文件不存在：以 HEAD 为基准，输出一行明确提示，并在报告里记下
   基准来源。

实现约定：

- 基准解析放在脚本开头的 bash 部分，早于任何漂移输出。
- 仓库侧内容一律用 `git show <基准提交>:<路径>` 读取；部署克隆是深度 1 的浅克隆，
  fetch 到的提交带完整文件对象，这种读法可用。
- 行尾归一口径不变。
- 报告里的 `repo_commit` 字段记实际使用的基准提交，并新增一个基准来源字段。
- 戳文件路径单源：读环境变量 `KIDPAL_DEPLOYED_COMMIT`，未设时用 `/opt/kidpal/.deployed-commit`。
  `deploy.sh` 调用核验前导出该变量。

三个调用方：

| 调用方 | 基准 | 调用方式 |
|---|---|---|
| 部署前核验（`deploy.sh` 第 0 步） | 戳记录的提交 | 增加传参 `--base <戳提交>` |
| 部署后自检（`deploy.sh` 第 5 步） | 刚写入戳里的提交，即本次部署的提交 | 不变 |
| 每晚巡检（`kidpal-deploy-drift.service`）与手工调用 | 戳记录的提交 | 不变，单元文件不改 |

`deploy.sh` 第 0 步的行为：

- 戳文件缺失，或戳里的提交在本克隆中不可解析：在调用核验之前以退出码 2 明确报错并退出，
  不取码。报错说明两种处置：确属首次对账铺放时用 `--first-run`；否则先恢复戳记录。
- 克隆 HEAD 与戳记录不一致：打印一行提示，不拦截。核验以戳记录为基准继续进行。
- 核验失败时的 REFUSE 提示改写：先说明核验基准是上次已部署的提交，把「把热修回流仓
  或按清单对账」列为首选处置，并写明 `--first-run` 会跳过这道核验，只用于首次对账铺放。
  `verify-deploy.sh` 第 310 行的同类提示加上同样的限定。

每晚巡检以戳记录为基准的理由：巡检要回答的是「live 是否仍然等于已部署的内容」，
戳记录是这件事的直接记载，HEAD 只是它的代理。空跑只读管不住人工 checkout 或 pull，
所以只做方向 A 时凌晨的误报仍会发生。正常运行时两者一致，巡检行为与现在完全相同。

### 3.3 本设计的边界

- 核验脚本尾部的 engine-patch 段仍从克隆工作树读 compose 副本，Honcho 段是纯 live 状态
  断言，两者不随基准切换。`engine_patch_check.py` 只接受 compose 文件路径这一种覆盖方式，
  显式指定文件会同时改变挂载基准目录，牵动已冻结的验收语义，因此不在本包处理。
- 各段被执行的脚本版本始终取自克隆工作树。

## 4. 不在范围内的内容

- 不修改 `engine_patch_check.py`、`tts_probe.py`、`ops_alert_gate.py`、`manifest.yaml`、
  两个 systemd 单元文件。
- 不修改 `deploy.sh` 正式部署路径的铺放语义，包括备份、积分目录、timer 启用、overlay 渲染、
  重启、落戳和部署后自检的调用方式。
- 不处理「基准与 HEAD 不一致时 engine-patch 段仍读工作树 compose」这一残余。
- 不统一 `deploy.sh` 与 `verify-deploy.sh` 在孤立 `\r` 归一上的细微差异。
- 不触及 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`.claude/**`。

## 5. 验收设计

### 5.1 本机离线可闭环的断言

夹具形态建议：临时目录内建一个裸仓库充当远端，用深度 1 克隆镜像 ECS 的部署克隆，
把真实的 `deploy.sh` 与 `verify-deploy.sh` 提交进夹具仓库；清单里的 live 路径指向临时目录；
告警目录用 `KIDPAL_ALERTS_DIR`、戳用 `KIDPAL_DEPLOYED_COMMIT` 指向临时文件。

空跑只读部分：

| 编号 | 断言 | 冻结时点 |
|---|---|---|
| DRY-A1 | 空跑前后 `git rev-parse HEAD` 相同，`git status --porcelain` 输出相同 | 设计态红 |
| DRY-A2 | 空跑的预览内容来自目标提交：目标提交相对 live 有变化的条目被列出，无变化的不列出 | 现态绿 |
| DRY-A3 | 不带参数的正式部署顺序不变：部署前核验失败时退出码为 1、输出含 `REFUSE`、HEAD 不变、未进入取码 | 现态绿 |
| DRY-A4 | `--first-run` 仍跳过部署前核验并进入取码 | 现态绿 |
| DRY-A5 | `--ref` 指向不可解析的引用时，空跑非零退出并明确报错，HEAD 不变 | 设计态红 |

戳基准部分：

| 编号 | 断言 | 冻结时点 |
|---|---|---|
| DRY-A6 | 核验行为：HEAD 指向较新的提交、live 等于已部署提交的版本时，带 `--base <已部署提交>` 运行 `verify-deploy.sh`，清单条目零漂移 | 设计态红（事故复现） |
| DRY-A7 | 缺省模式（巡检与手工调用的形态）：戳指向已部署提交、HEAD 指向较新提交、live 等于已部署提交的版本，不带参数运行，清单条目零漂移，输出显示基准来自戳记录 | 设计态红 |
| DRY-A8 | `--base` 给了但不可解析：退出码 2，明确报错，不输出漂移清单，不回落到 HEAD | 设计态红 |
| DRY-A9 | 戳文件存在但读不出提交，或提交在克隆里不存在：不带参数运行，退出码 2，明确报错，不回落到 HEAD | 设计态红 |
| DRY-A10 | 戳文件不存在：不带参数运行，以 HEAD 为基准，输出里有明确的提示，报告中记下基准来源 | 设计态红 |
| DRY-A11 | 部署前核验的接线：正式部署调用 `verify-deploy.sh` 时带 `--no-alerts`，且 `--base` 的值等于戳记录的提交 | 设计态红 |
| DRY-A12 | `deploy.sh` 遇到戳文件缺失：以非零退出码明确报错，既不调用核验也不取码 | 设计态红 |
| DRY-A13 | 克隆 HEAD 与戳记录不一致时跑正式部署：输出提示，不被拦截，核验以戳为基准并进入取码步 | 设计态红 |
| DRY-A14 | 空跑之后紧接不带参数的正式部署：部署前核验不报漂移，脚本进入取码步 | 设计态红（端到端复现） |

变异验证要求：对 DRY-A6、A7、A11、A13、A14，把基准改回 HEAD 的变异必须实测转红，
这几条不得豁免变异验证。

夹具注意点：

- 两个脚本的 python 解释器回落到裸 `python3`，本机需要 PATH 垫片指向 `sys.executable`
  （先例见 `server/tests/test_deploy_observability_units.py`）。
- `verify-deploy.sh` 后半部分依赖 ECS 环境（记忆子系统目录、容器状态）。本机断言针对
  清单比对段的漂移计数与明细行；报错类用例断言退出码 2，这类错误发生在脚本开头。
- 正式部署路径在本机只能闭环到取码步。之后的落戳写的是写死的 `/opt/kidpal` 路径，
  应避免在本机产生写入；`/opt/kidpal` 真实存在时跳过，防止在 ECS 上运行。
- DRY-A11 与 DRY-A13 可以用记录调用参数的核验桩来断言接线；DRY-A14 优先用真实的
  `verify-deploy.sh` 做部署前核验。

### 5.2 只能部署后在 ECS 核对的项（不阻塞合并，证据落 live-evidence.md）

- DRY-L1：用新脚本跑 `deploy.sh --dry-run`，克隆 HEAD 前后一致，`.deployed-commit` 不变，
  没有任何服务被重启。
- DRY-L2：空跑之后紧接不带参数的正式部署，部署前核验 `drift_count: 0`。
- DRY-L3：不带参数跑 `verify-deploy.sh --no-alerts`，输出显示基准来自戳记录且漂移为 0。
- DRY-L4：手动触发一次 `kidpal-deploy-drift.service`，`deploy-drift.json` 里的基准提交
  等于戳里的提交，`drift_count` 为 0，告警闸输出 `fire:false`。
- DRY-L5：当晚 04:17 巡检后的 `deploy-drift.json` 同样为 0。

### 5.3 回归保护

以下在役断言不受本修复影响，须保持通过：

- `server/acceptance/test_deploy_observability_batch.acceptance.py` 的 DOB-A1、DOB-A2、DOB-A5；
- `server/acceptance/test_deploy_observability_live_fix.acceptance.py` 的 DOL-A5；
- `server/tests/test_deploy_observability_units.py`、`server/tests/test_tts_backup_switch_units.py`；
- `server/acceptance` 全量离线基线零新增红。

实现提醒：DOB-A2 与上述单测禁止 `verify-deploy.sh` 出现网络合成调用相关的标记词，
新写的注释里不要提到探针脚本。

## 6. changeManifest

实现面：

- `server/deploy/deploy.sh`
  - 允许：头部注释中 `--dry-run` 的说明；空跑分支内不 checkout、解析目标提交、
    从目标提交读清单与条目内容、结束提示；第 0 步里读取戳、导出 `KIDPAL_DEPLOYED_COMMIT`、
    传 `--base`、HEAD 与戳不一致的提示、戳缺失或不可解析时的报错，以及为此把 `STAMP`
    的定义上移；REFUSE 提示的措辞。
  - 不得改：timer 启用段、备份、积分目录、overlay 渲染、重启、落戳、第 5 步自检的调用方式。
- `server/deploy/verify-deploy.sh`
  - 允许：参数解析增加 `--base`；开头增加基准解析；清单、条目源文件、触发器源文件
    按基准提交读取；报告里的基准提交与基准来源字段。
  - 不得改：Honcho 段、engine-patch 段、告警写入、最终退出逻辑。
- `server/deploy/README.md`：「部署入口」与「核验」相关段落，写明空跑只读、
  核验以戳记录的已部署提交为基准、戳缺失时的处置。

可有可无：

- `server/deploy/ecs-bootstrap.md`：「日常此后」一节至多一个短句。

测试面：

- `server/tests/test_deploy_*_units.py`（本包新增）
- `server/acceptance/test_deploy_dry_run_*.acceptance.py`（本包新增，仅 acceptance-author 可写）

簿记面：

- `delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/**`

明确不改：`kidpal-deploy-drift.service`、`kidpal-deploy-drift.timer`、`engine_patch_check.py`、
`tts_probe.py`、`ops_alert_gate.py`、`manifest.yaml`、`docs/contracts/**`、`docs/architecture.md`、
`docs/requirements.md`、`.claude/**`、`docs/debt/**`。

## 7. 部署与上线注意事项

1. 两个脚本都只在克隆里，没有 live 副本，直接从克隆工作树运行。承载修复的那次部署里，
   部署前核验用的是取码之前的旧脚本，基准仍是 HEAD；部署后自检用的是取码之后的新脚本，
   基准取自刚写入的戳。
2. 因此在修复部署完成之前，不要在 ECS 上跑 `--dry-run`。
3. 部署前核对前提：`git -C /opt/kidpal/deploy-clone rev-parse HEAD` 应等于
   `/opt/kidpal/.deployed-commit` 记录的提交。不相等时先在克隆里 checkout 到该提交。
4. 用不带参数的正式部署，不要带 `--first-run`。
5. 本包自身不触发铺放或重启，systemd 单元文件没有改动。随修复提交一同上线的其它变更
   决定重启面。
6. 回滚：在克隆里 checkout 到上一个提交即可，两个脚本同时回退，不需要重新加载 systemd；
   若同一次部署铺放了其它文件，按戳记录的备份目录拷回，并按重启面重启。
7. 部署完成后按第 5.2 节在 ECS 上核对五项。
