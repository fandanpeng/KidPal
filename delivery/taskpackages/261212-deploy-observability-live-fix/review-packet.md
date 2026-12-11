# Review Packet · 261212-deploy-observability-live-fix

> rigor=lite · riskTier=medium · sourceType=regression · workstream=tech-debt-reduction（W2 项 9 live 收口回归包）
> 包级 diff base ref = `bedd296a72f5361d68f1d5ab6414c5aca62344a2`（= 点火时 HEAD，`dev/pod-m2`）。上游 = `delivery/intake/261211-deploy-observability-batch.md`（spine）+ 261211 两包 live 首铺实测（ECS 2026-12-12 03:42–03:47 CST，deploy-clone @ e69919ca）+ human 2026-12-12 听音定选。
> 本件 = closeout blocking 二人件之一；配 `docs-delta.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2,r3}.json` 同阅。
> **live 运维段不在本包 loop 内**：ECS 部署 / 建 cron / 干净 verify / 探针 / 渲染产物核对归主线程（plan §6 时序），不影响本包合入门。

## Change Size

- **Files changed**（相对 base `bedd296a`）：
  - 实现面（`server/deploy/**`）修改 6 件：`engine_patch_check.py` +38/−8、`tts_probe.py` +16/−4、`deploy.sh` +10/−8、`provider.config.yaml` +1/−1、`apply-xiaozhi-overlay.sh` +2/−2、`README.md` +6。tracked `server/` 净值 = **`+231 insertions / −29 deletions`（9 件，含测试面）**。
  - 测试面：新增 `server/acceptance/test_deploy_observability_live_fix.acceptance.py`（646 行，冻结件 DOL-A1..A6）+ 修改 `test_dashscope_tts_backup.acceptance.py`（+21/−2，仅 acceptance-author 重钉 `BACKUP_VOICE` 与修订记录）+ 两个单测文件扩展（`test_deploy_observability_units.py` +95、`test_tts_backup_switch_units.py` +52/−4）。
  - 簿记面：`delivery/workstreams/tech-debt-reduction/{progress.md,task_plan.md}`（append）、`delivery/taskpackages/current/` 投影（taskpackage/verdict）+ 本包收尾制品（docs-delta / review-packet / test-scope-final / verifier-evidence / verify-runs / pod-events / input-brief）。
- **Scope**：server-only 运维核验与配置面（相对挂载源基目录解析 / 探针默认密钥路径 / timer 失败可见 / 备份音色值 / overlay 注释转义）。**零 firmware / 零契约 / 零架构 / 零 wire / 零需求文本 / 零新依赖**。
- **Split recommendation**：不拆。三处缺陷同属一个修法族（deploy-clone 相对路径误当 live 路径 / live 失败静默吞），同属 `server/deploy`、同一次 live 收口；音色与注释转义按 plan §0 并入本包（human 既定裁定内的定选完成）。Lite ② 单包 / medium 判档。

## 实际 diff ⊆ changeManifest 核对

- 实现 / 测试面 9 件全部在 `changeManifest` 内（`server/deploy` 六件 + 两个单测 + 两个 acceptance 件），**零出界**。
- 清单外产物仅限生命周期 / 证据件（`delivery/taskpackages/261212-…/` 包目录、`delivery/taskpackages/current/` 指针投影）——交付面制品，非实现 diff，不属 changeManifest 对账面。
- `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`delivery/intake/**`（spine 回填归主线程）、`.claude/**` 零 diff。

## Verification Evidence

- **Structural gates（final r3，十闸全绿 `observedGateExit=0`，见 `verifier-evidence/rounds/r3.json`）**：
  - `taskpackage-required` / `change-manifest` / `acceptance-coverage` / `mutation-check`（skipped：无 DB/落库/事件存储，行为断言用假 docker 子进程 + overlay 离线渲染）/ `docs-sync` / `security`（`securityReviewRequired=false` skipped-pass）全 PASS。
  - `firmware-build` PASS（本包固件面零 diff）；`contract-lint` PASS（唯一告警为既有历史断链 `260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md`，与本包无关）。
- **Acceptance / unit（final r3，`--scope-file` 影响面圈定）**：
  - 冻结件 `test_deploy_observability_live_fix.acceptance.py` DOL-A1..A6 **6/6 绿**；重钉后 DTB-A1..A8 **8/8 绿**（两件联跑 14 passed）。
  - 两个单测文件 **40 passed / 2 subtests**（`test_deploy_observability_units.py` 21 + `test_tts_backup_switch_units.py` 19）。
  - acceptance gate：20 件 serverAcceptanceFiles 求交圈定，**290 passed / 6 deselected / 4 subtests passed**；unit gate：22 件求交圈定，**330 passed / 6 deselected / 6 subtests passed**（scope 内 acceptance 文件亦被 unit gate 枚举执行，两闸口径同 source 先例）。
  - 回归种子（`test_deploy_observability_batch` DOB-A5/A6/A12、`test_261010_engine_decision21_overlay_persist`、`test_261022_m5_k1_prompt_carrier_migration`、读 overlay / `provider.config.yaml` / `deploy.sh` 的其余验收）均在圈定清单内、全绿。
  - **全量 server/acceptance 离线基线 569 passed / 9 deselected / 45 subtests passed / 1 warning**（integrator 2026-12-12 实跑，命令 `python -m pytest -q --import-mode=importlib -m "not live" C:/AI/KidPal-pod-m2/server/acceptance`；相对 261211 包二 563 新增 6 条 DOL，零新增红）——为人工触发位，不在 final 默认跑全仓。
- **Scope 圈定依据**：`test-scope-final.txt`（**落盘路径 = `delivery/taskpackages/261212-deploy-observability-live-fix/test-scope-final.txt`**）——detect_changes（per-Pod 专属图索引 project=`C-AI-KidPal-pod-m2`，since=`bedd296a`，inbound/depth=2）**changed_files=23、seed_symbols=47、impacted_total=0**（被改面 = 运维脚本 / 配置数据 / 测试叶面，图符号级无 caller，同 261211 包二先例形态）；per-Pod 索引在册可用 → **正常圈定（非降级、非全量、非缩到本包档）**。映射测试由「读被改 deploy 面文件的 20 件验收 + 本包两冻结件 + 两单测」合成，并以 grep 消费面交叉核对（overlay / provider.config / deploy.sh / engine_patch_check / tts_probe 的测试引用）。**收口 commit 后复核（Step 9b advisory）**：changed_files=27（相对圈定时点的增量全为交付面制品——`taskpackages/INDEX.md`、`review-packet.md`，以及 `verifier-evidence/rounds/` 目录展开后的 r1/r2/r3 三文件），seed_symbols=47、impacted_total=0 不变，实现面影响面与圈定一致。
- **Verifier fact（机器产线件，只消费不重跑）**：scoped `verifier-evidence/rounds/r1.json`（`ok:false` —— 唯一红 = `acceptance-coverage` 缺 `DTB-A1/A5 重钉` 覆盖，taskpackage 已补拆为 DTB-A1 / DTB-A5 两条后消失）；scoped `r2.json`（`ok:true`、observedGateExit=0、invocationId `136315ce-c4f6-4f09-a1bf-a421fbb35645`）；final `r3.json`（`ok:true`、observedGateExit=0、invocationId `bbb114ad-025e-4b3b-b586-5f0b086ebc81`）。`verifier-evidence-check.mjs --phase final --round 3 --invocation-id bbb114ad-…` → **`factOk:true`**。
- **Security 人工核**：`tts_probe.py` 输出与状态件不含密钥值（DOL-A4 只断言路径与桩值）；overlay 渲染产物中密钥只出现在两处合法 `api_key:` 承载位（DOL-A6 钉住桩值恰好出现 2 次、注释行为字面 `$DASHSCOPE_API_KEY`）；无权限提升面、无凭据写入仓库。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 无 `minimal:` 标记命中（grep 实现 6 文件 + 4 测试件零命中） | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | env 语义 | `_resolve_compose()` 的 `KIDPAL_DEPLOY_DIR` 分支不再检查 `<dir>/docker-compose.yml` 是否存在即返回该路径；该文件缺席时由 main() 以 exit 2「compose 不存在」fail-loud，而旧行为是静默回落脚本同目录 compose。语义更严、与 plan §2.1「无静默回退」同向，且仓内无 live 调用方设置该 env（仅单测使用）；但属 plan 未逐字写明的行为增量。 | 变更 hunk `server/deploy/engine_patch_check.py:387-390`（`return (os.path.abspath(...), os.path.abspath(deploy_dir))` 无 isfile 保护）+ plan §2.1 基目录规则第 2 条（judgement-call，不引稳定规则） | 非 blocking、无需动作；记录为后续如遇「显式部署目录但 compose 暂缺」的部署脚本场景时的已知语义。 |

**BLOCKING finding 数 = 0**（可进合并门）。

## Five-Axis Review

1. **Correctness**：
   - `engine_patch_check.py`：`_resolve_compose()` 返回 `(compose_path, mount_base_dir)`，三态与 plan §2.1 冻结规则逐条一致——显式 compose 文件 env（`KIDPAL_COMPOSE_FILE`/`KIDPAL_COMPOSE`）→ 基目录 = 文件所在目录；否则 `KIDPAL_DEPLOY_DIR` → 基目录 = 该目录；否则脚本同目录仓库副本作内容源、基目录 = `DEFAULT_ENGINE_DEPLOY_DIR`。期望挂载集仍只从 compose 现推（未自指容器标签），无静默回退（缺源由既有「宿主挂载源缺失」判红 exit 1，DOL-A3 钉住）；状态件增记 `compose_path` / `mount_base_dir` 两字段，下次路径类假红可直接定位。
   - `tts_probe.py`：`DEFAULT_ENGINE_DEPLOY_DIR` 单源派生 `DEFAULT_TTS_CONFIG` 与 `DEFAULT_SECRETS_FILE`；`_resolve_dashscope_key()` 优先级 env > `KIDPAL_SECRETS` > 默认文件不变。与 `engine_patch_check.py` 的同一常量各自被冻结件对 manifest 现推值钉住（DOL-A1 / DOL-A4），跨文件漂移会被任一冻结件抓到。
   - `deploy.sh`：两 timer 改 for 循环，`if ! out="$(systemctl enable --now "$t" 2>&1)"; then … WARN … fi`——不抑制 stderr、不 `|| true`、失败不中断部署、成功路径不变（`daemon-reload` 与两个 timer 启用语句在场，DOB-A5 五个源锚 final 圈定内仍绿）。
   - `provider.config.yaml` + `apply-xiaozhi-overlay.sh`：音色两处同改 `longwan_v3.1`（overlay 是硬编码模板、不从 provider.config 渲染，两处必须同改——DTB-A1/A5 以共同常量钉住同值）；模型 `qwen-audio-3.1-tts-flash` / `format: pcm` 不变。
   - overlay 第 108 行注释 `\$DASHSCOPE_API_KEY` 转义后渲染产物注释保持字面占位符；两个合法 `api_key:` 承载位的插值不变（DOL-A6 钉住桩值出现次数 3 → 2）。
2. **Test quality**：DOL-A1..A6 方向独立不互替（默认基目录 / 显式覆盖仍优先 must-stay-green / 缺源 fail-loud / 默认 secrets 路径与优先级 / timer 失败可见 / 注释不插值）；A1 的期望目录从 manifest 现推、测试内不写死，A3 断言退出码 1 且不得 exit 2 / 不得静默回退。DTB 修订为 tighten-only（只重钉配置值 + 追加修订记录块，A1/A5 断言代码未动、强度未放宽，留痕含 human 依据与修订后红基线）。单测以假 docker 可执行子进程真跑（真实退出码 + 状态件读回）与 overlay 离线渲染到临时目录，新增 3 条默认基目录用例 + 2 条 secrets 路径/优先级用例；`_canon` 路径归一同时兼容 Windows 盘符与字面 `./`。红→绿判别力：冻结前实测 7 红（DOL-A1/A3/A4/A5/A6 + DTB-A1/A5）全落本包两件、全为断言失败零 error。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff（NO_CONTRACT_CHANGE：wire 零新形状，TTS provider 选择是引擎内部配置）；`docs/architecture.md` / `docs/requirements.md` 零 diff；`.claude/**` 零 diff；无跨层调用、无循环依赖、无未经批准新增依赖、无绕过 contracts 的本地类型。
4. **Operability/security**：部署前核验在默认调用形态下真绿（engine-patch 段不再假红），timer 启用失败下次可见（WARN 含 timer 名与捕获 stderr，部署继续）；`--first-run` 自锁脱困口已在 README；探针默认密钥路径落到 live 引擎部署目录、密钥不进输出/状态件/reason；overlay 注释不再携带密钥明文（非新暴露面，消除按行脱敏工具的回泄路径）。
5. **Maintainability/simplicity**：两脚本共用同一默认目录常量的语义由冻结件对 manifest 钉死；状态件新增两字段提升可诊断性；deploy.sh timer 段从两段重复 if 收敛为一个 for 循环；无 `minimal:` 标记。deletion test：删基目录解析 → 回到 live 默认路径假红（5 mount + 1 digest）；删 secrets 默认 → 备份槽恒误判 red；删 WARN → timer 失败再次静默；删注释转义 → 注释回泄密钥。均非空壳。

## 未覆盖面申报

| 面 / 条目 | 设计性质 | 现状 | 去向 |
|---|---|---|---|
| DOL-A1..A6 / DTB-A1..A8 | offline 源锚 + 假 docker 真跑 + overlay 离线渲染 | 冻结件 14/14 绿、单测 40 passed | 已覆盖，无缺口 |
| live 段 DOL-L1..L4（干净 verify drift 0 / 双槽探针 green / timer 无 WARN / 渲染产物核对） | live（ECS 运维轮） | 未跑（非 blocking 本包合并） | 主线程运维轮，证据落 `live-evidence.md`，并补原包未闭合的 DOB-L2 |
| 告警闸消费面扩展（engine-patch `status=drift` + `tts-probe-alibl.json` `state=red` 推 QQ） | 清单外（human 2026-12-12 已裁另起小包） | 未做 | 主线程在干净 verify 后另立小包 |
| DOL-A1 / DOL-A3 的 host 依赖 | offline，依赖 host 不存在 `/opt/kidpal/xiaozhi-esp32-server/deploy` | 本机绿 | **不应在 ECS 上运行**（plan §5 已声明） |

## Residual Risk

- **R1 live 运维轮未执行**：本包只保证默认调用形态在仓内真绿；ECS 部署 / cron 创建 / 干净 verify / 探针 / 渲染产物核对归主线程（plan §6），部署须用 `bash server/deploy/deploy.sh --first-run`（旧脚本假红 + cron 缺失两处会 REFUSE 普通部署）。合并 ≠ 部署，live 门只认 live 证据。
- **R2 告警闸窗口期盲区**：`ops_alert_gate.py` 当前仍只读 `deploy-drift.json` 与 `tts-probe.json`，看不到 engine-patch 真实漂移与备份探针 alibl 红；窗口期内这两类问题只能靠状态件或 `systemctl --failed` 发现，直到后续小包扩接。
- **R3 timer 原始终因未追溯**：首铺 `kidpal-tts-probe.timer` 失败的真实原因已被旧脚本 `2>/dev/null || true` 吞掉；本包只保证下次可见，若下次部署再现 `WARN` 再按输出排查。
- **R4 冻结件的 host 依赖**：DOL-A1/DOL-A3 依赖 host 上不存在 `/opt/kidpal/xiaozhi-esp32-server/deploy`，这套离线验收不应在 ECS 上运行。
- **R5 合并门启发式**：live 段不在 loop 内执行，supervisor 的 all-mock 启发式可能再次假阳升级；planner 按既有流程处理（261206 / 261210 同型人工判通道）。
- **`decisionCoverage` 中 `landsIn:dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**none**（本包 taskpackage 无 `decisionCoverage` 字段，`sourceType=regression` 不强制）。
- **回滚路径**：仓内 = 本包为 `dev/pod-m2` 上独立提交，`git revert <本包 commit>` 可干净回退（diff 纯增量）。live 侧 = 回退到上一部署 commit 并以 `deploy.sh --first-run` 重铺；若只需绕过新默认路径，可用既有 env 覆盖口（`KIDPAL_COMPOSE_FILE` / `KIDPAL_SECRETS`）临时指回人工路径，不改代码。
- **Follow-up recommended**：合并后主线程按 plan §6 时序部署 → 建 `kidpal-ops-alert` cron → 干净 verify → 探针 → 渲染产物核对；三 debt（`TECH-261023` / `ARQ-260907` / `TECH-261012`）维持 deferred，live 证据落账后再评估翻 closed / 降级；spine imp anchors 回填归主线程。
- **Human decision needed**：合并门无新增人工项（medium tier 走 supervisor 机械闸 + 前置升级闸；all-mock 假阳升级按同型人工判通道处理）。
- **设备轮证据**：`none`（launch-card 验证形态申报 `deviceOutcome.userVisible=false`，本包零固件 / 零设备消费面变更）。