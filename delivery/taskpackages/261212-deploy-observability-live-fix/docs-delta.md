# docs-delta · 261212-deploy-observability-live-fix

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 需求面 / 契约面 / 架构面的文档漂移与同步落点。**本包实现面 docs-sync 责任 = integrator**；spec 面（`docs/requirements.md` / `docs/architecture.md`）本包零改动。
> 包级 diff base ref = `bedd296a72f5361d68f1d5ab6414c5aca62344a2`（= 点火时 HEAD，`dev/pod-m2`）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2,r3}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，server/deploy 运维 + 配置面）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `server/deploy/engine_patch_check.py` | 修改（+38/−8；`_resolve_compose()` 同时解析 compose 内容来源与相对挂载源展开基目录 `mount_base_dir`；新增 `DEFAULT_ENGINE_DEPLOY_DIR`；状态件增记 `compose_path` / `mount_base_dir`） | 本体 docstring 默认路径口径 + README 默认路径口径节 |
| `server/deploy/tts_probe.py` | 修改（+16/−4；`DEFAULT_ENGINE_DEPLOY_DIR` 单源派生 `DEFAULT_TTS_CONFIG` / `DEFAULT_SECRETS_FILE`；`_resolve_dashscope_key()` 默认文件改为引擎部署目录下 `secrets.env`，优先级 env > `KIDPAL_SECRETS` > 默认文件） | 本体 docstring + README 默认路径口径节 |
| `server/deploy/deploy.sh` | 修改（+10/−8；两个 timer 的 `systemctl enable --now` 改 for 循环，不抑制 stderr、不 `|| true`，失败输出 `WARN` + timer 名 + 捕获的 stderr，部署继续） | 自述注释 + README 既有的 `--first-run` 脱困口节 |
| `server/deploy/provider.config.yaml` | 修改（1 行；备份 TTS `voice` `longanhuan_v3.1` → `longwan_v3.1`，行尾注释标注 human 听音定选） | 本体注释 |
| `server/deploy/apply-xiaozhi-overlay.sh` | 修改（2 行；渲染块 `voice` 同步 `longwan_v3.1`；第 108 行注释 `$DASHSCOPE_API_KEY` 转义为 `\$DASHSCOPE_API_KEY`，注释不再插值密钥） | 本体注释 + README 默认路径口径节 |
| `server/deploy/README.md` | 修改（+6；「默认路径口径（261212-deploy-observability-live-fix）」节：默认基目录 / 默认 secrets 文件 / 三个 env 覆盖口） | 本体即 docRef |

## ② 测试面

| 路径 | 性质 |
|---|---|
| `server/acceptance/test_deploy_observability_live_fix.acceptance.py` | 新增（646 行，冻结件 DOL-A1..A6：默认基目录三态、env 覆盖仍优先、缺源 fail-loud、默认 secrets 路径、timer 失败可见、注释不插值） |
| `server/acceptance/test_dashscope_tts_backup.acceptance.py` | 修改（+21/−2；**仅 acceptance-author** 重钉 `BACKUP_VOICE = "longwan_v3.1"` + 追加修订记录块；DTB-A1/A5 断言代码未动，断言语义与强度不变） |
| `server/tests/test_deploy_observability_units.py` | 修改（+95；新增默认基目录 / `KIDPAL_DEPLOY_DIR` / 显式 compose 覆盖三用例，连同既有 18 条共 21 条） |
| `server/tests/test_tts_backup_switch_units.py` | 修改（+52/−4；夹具音色同步 + 默认 secrets 路径与 env 优先级两用例，连同既有 17 条共 19 条） |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- 设备下行仍为引擎既有 Opus 音频帧、wire 零新形状；本包只改运维核验脚本的默认路径解析、探针密钥来源、部署脚本输出语义、备份音色配置值与渲染注释。`docs/contracts/**` 零 diff，不派 `architect-reviewer` 四分类（plan §0 已裁定）。

## ④ 架构面 / 需求面零改动

- `docs/architecture.md` 零 diff；`docs/requirements.md` 零 diff——需求 NFR-SEC-2 ⑥ 只点名模型、不含音色，音色定选是 spine q4「音色为配置项、切换演习时 human 听过再定」既定裁定的完成，非新方向（human 2026-12-12 持板听音定选 `longwan_v3.1`）。
- `.claude/**` 零 diff。

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（DOL 6/6、单测 40、全量 569、scoped r2、final r3、live 段待主线程） | integrator（本包已落） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | W2 项 9 行追加 261212 在途态（合本地 main 前） | integrator（本包已落） |
| `delivery/intake/261211-deploy-observability-batch.md` | spine imp anchors 回填（含音色定选 `longwan_v3.1`、本包 live 收口状态） | **主线程**（integrator 按边界不写 spine） |
| `docs/debt/tech/{TECH-261023,ARQ-260907,TECH-261012}` 翻账 | live 运维证据落 `live-evidence.md` 后再评估 closed / 降级 | **主线程 + human**（live 门只认 live 证据；本包不改 debt 状态） |
| `server/deploy/README.md` 默认路径口径 | 已由 builder 补齐（+6），integrator 复核在场 | builder（已落）/ integrator（已核） |

## ⑥ 残余风险

见 `review-packet.md`「Residual Risk」节（live 运维轮未执行、告警闸消费面扩展待后续小包、timer 失败原始终因已被吞掉、DOL-A1/A3 不适用于 ECS 环境、supervisor all-mock 启发式可能假阳升级）。

## 结论

本包 docs-sync 仅涉 `server/deploy/README.md` 默认路径口径节 + tech-debt-reduction workstream 两件簿记；契约 / 架构 / 需求文本本包零改动；spine imp anchors 与 debt 翻账按边界归主线程。docs-sync 闸 scoped r2 绿、final r3 绿（见 `verifier-evidence/rounds/r3.json`）。