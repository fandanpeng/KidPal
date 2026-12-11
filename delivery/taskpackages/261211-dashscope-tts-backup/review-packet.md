# Review Packet · 261211-dashscope-tts-backup

> rigor=lite · riskTier=medium · sourceType=planning-workstream · workstream=tech-debt-reduction（W2 项 9 包二）
> 包级 diff base ref = `5a3bbb7b2c093a37856966726db294214d7e4d69`（= 点火时 HEAD，`dev/pod-m2`）。上游 = `docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md` + 需求面 v1.74（NFR-SEC-2 第⑥条出网路径）+ `delivery/intake/261211-deploy-observability-batch.md`（spine）。
> 本件 = closeout blocking 二人件之一；配 `docs-delta.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。
> **需求面 / 包一归属声明**：需求面 v1.74（commit `32adb759`，改 `docs/requirements.md`）与包一 `261211-deploy-observability-batch`（`7d2c4332` 实现 + `5f59c190` merge + 簿记）**均在 base ref `5a3bbb7b` 之前已落地**，**不是本包 changeManifest 成员、不计入本包实现 diff、不还原**（详见 `docs-delta.md §②`）。

## Change Size

- **Files changed**（相对 base `5a3bbb7b`，工作树）：
  - 实现面（`server/deploy/**`）：修改 5 件 —— `provider.config.yaml` +13、`apply-xiaozhi-overlay.sh` +34/−2、`manifest.yaml` +3/−2、`tts_probe.py` +432/−76、`README.md` +35。tracked 净值 = **`+517 insertions / −80 deletions`**。
  - 测试面：新增 `server/tests/test_tts_backup_switch_units.py`（403 行，17 单测）+ `server/acceptance/test_dashscope_tts_backup.acceptance.py`（529 行，冻结件 DTB-A1..A8）。
  - docs-sync 簿记面：`delivery/workstreams/tech-debt-reduction/{progress.md,task_plan.md}`（append）、`docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md`（append，status 维持 deferred）、`docs/debt/tech/INDEX.md`（渲染再生，status 未变→未变）、`delivery/taskpackages/current/` 投影（taskpackage/input-brief/verdict）+ 本包收尾制品。
- **Scope**：server-only 部署/配置运维面（provider 声明块 + overlay 开关/守卫 + 探针第二目标 + README 手册）。**零 firmware / 零契约 / 零架构 / 零 wire / 零需求文本（需求面 `32adb759` 另计、非本包）**。
- **Split recommendation**：不拆。单一 owning 面（`server/deploy/**`），一轮可收；Lite ②单包 / medium 判档（plan §0 architect 比例化 review + human 2026-12-11 全权委托「就在这个 pod 做」）。

## Verification Evidence

- **Structural gates（final r2，全绿 `observedGateExit=0`，见 `verifier-evidence/rounds/r2.json`）**：
  - `firmware-build` PASS —— final 相位恒跑结构闸（本包固件面零 diff）。
  - `contract-lint` PASS —— 唯一告警为既有历史断链（`260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md`，与本包无关）。
  - `taskpackage-required` / `change-manifest` / `acceptance-coverage` / `mutation-check`（skipped）/ `docs-sync` / `security`（`securityReviewRequired=false` skipped-pass）全 PASS。
- **Acceptance / unit（final r2，`--scope-file` 影响面圈定）**：
  - 冻结件 `test_dashscope_tts_backup.acceptance.py` DTB-A1..A8 **8/8 绿**（acceptance gate：20 件 serverAcceptanceFiles 求交圈定、**296 passed / 9 deselected / 4 subtests passed**）。
  - 新单测 `test_tts_backup_switch_units.py` **17 passed**（unit gate 与冻结件同跑；unit gate 22 件求交圈定、**331 passed / 9 deselected / 6 subtests passed**）。
  - 回归种子（`test_261010_engine_decision21_overlay_persist` / `test_261022_m5_k1_prompt_carrier_migration` / `test_char_meaning_merge` / `test_deploy_observability_batch` / 包一单测 `test_deploy_observability_units` + 读 overlay/provider.config/manifest 的其它 15 件验收）均在圈定清单内、全绿。
  - **全量 server/acceptance 离线基线 563 passed / 9 deselected / 45 subtests passed**（相对包一 555 新增 8 DTB，零新增红）为开发期实证 + 人工触发位，不在 final 默认跑全仓。
- **Scope 圈定依据**：`test-scope-final.txt`（**落盘路径 = `delivery/taskpackages/261211-dashscope-tts-backup/test-scope-final.txt`**）——detect_changes（project=`C-AI-KidPal-pod-m2`，since=`5a3bbb7b`，inbound/depth=2）changed_files=11、seed_symbols=74、**impacted_total=0**（被改面 = 配置数据 / 运维脚本 / 叶子入口，图符号级无 caller，同 261012 先例形态）→ 映射测试由「读被改三部署面文件的 20 件验收 + 新测试本体 + 包一单测」合成；per-Pod 索引在册可用，属**正常圈定**（非降级、非全量、非缩到本包档）。
- **Verifier fact（机器产线件，只消费不重跑）**：scoped `verifier-evidence/rounds/r1.json`（`ok:true`，observedGateExit=0，invocationId `e2f9cb21-…`）+ final `verifier-evidence/rounds/r2.json`（`ok:true`，observedGateExit=0，invocationId `14dcc9e9-ae47-4117-9151-f7a0f7a2e2f7`）；`verifier-evidence-check.mjs --phase final --round 2 --invocation-id 14dcc9e9-…` → **`factOk:true`**。
- **Security gate**：`securityReviewRequired=false` → skipped-pass。人工核：密钥经 `secrets.env` → overlay 渲染进 secret 承载件 `.config.yaml`（设计如此，manifest 注「禁 md5 禁期望值」）；探针密钥经 `docker exec -e` 注入、不进容器内进程命令行/`ps`（单测 `test_probe_alibl_secret_via_docker_exec_env_not_ps` 钉住）；无权限提升面、无外部网络合成进部署前核验。
- **Mutation check**：skipped（`mutationSkipReason`：无 DB/落库/事件存储；overlay 离线渲染 + 假 docker 桩真跑承载行为断言，无 shell/python 变异算子面）。
- **Docs sync**：PASS（`docs-delta.md` 逐条）——README 切换/回切/回退手册、两 workstream 簿记、`TECH-261023` 正文 append（status 维持 `deferred`、不填 closedBy）、debt INDEX 机械再生（status 未变→未变）。契约 / 架构 / 需求文本本包零改动。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 无 `minimal:` 标记命中（grep 实现 5 文件 + 两测试件零命中） | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | secret hygiene | `apply-xiaozhi-overlay.sh` 的 `TTS.AliBL` 块注释行（heredoc 内、未加引号 `<<EOF`）含 `$DASHSCOPE_API_KEY` 字面，渲染时被插值为真实密钥，写进 `.config.yaml` 注释（实测渲染出 `# … 注入 sk-SECRETVALUE123。`）。该密钥本已在同文件 `api_key:` / ASR 行以明文存在（secret 承载渲染件属设计），**非新暴露面**；但按行脱敏工具（只掩 `api_key:` 行而不掩注释）会经注释回泄。 | 变更 hunk `server/deploy/apply-xiaozhi-overlay.sh:108`（诚实渲染验证：`XIAOZHI_ROOT=$tmp` 离线复现，密钥落入注释）+ 秘密卫生 heuristic「命令/注释不 echo 密钥」。非稳定规则/spec 引用（job judgement-call）。 | **非 blocking、本包不修**（final fact 已出，改实现需重出 fact；且严格出界于 integrator docs-sync 职责）。建议后续任一触碰该文件的包把注释里的 `$DASHSCOPE_API_KEY` 改为不插值写法（如去掉 `$` 或 `${DASHSCOPE_API_KEY:+已注入}`），使注释不携带密钥。 |

> **备份降级不接 QQ 告警闸**（设计取舍，非 finding，入 Residual Risk）：`tts_probe.py --target alibl` 判红写 `tts-probe-alibl.json`（severity=`warning`）+ systemd unit failed，但 `ops_alert_gate.py` **只读 edge 主路径槽 `tts-probe.json`**（已核），不读 alibl 槽——备份降级 ≠ 服务中断（主路径正常时服务不中断），扩接需另立包改 `ops_alert_gate.py`。属本包 changeManifest 清单外，如实申报、不强行扩。

**BLOCKING finding 数 = 0**（可进合并门）。

## Five-Axis Review

1. **Correctness**：
   - **overlay 开关与守卫**：`KIDPAL_TTS_SELECTED` env 优先、回落 `secrets.env`、缺省 `EdgeTTS`（实测：默认渲染 `TTS: EdgeTTS`、rc 0）；非法值 → fail-closed rc 1 且**不写产物**（实测 `Bogus` → rc 1、无 `.config.yaml`）；选中 `AliBL` 但 `DASHSCOPE_API_KEY` 为空 → fail-closed rc 1 且不写产物（实测）。守卫位置在 device-token 检查之后、`cat > "$OVERLAY" <<EOF` 之前，确保「写产物前」拦截。`$KIDPAL_TTS_SELECTED` / `$DASHSCOPE_API_KEY` 经未加引号 heredoc 正确插值（实测渲染 `selected_module.TTS: AliBL` + `AliBL.api_key: "sk-…"` + model/voice/format 三键齐全）。
   - **provider.config.yaml**：备份声明块 additive、字段齐（type/model/voice/format/api_key_env），不改既有 Edge/ASR 块。
   - **manifest.yaml**：`.config.yaml` 条目的锚集 append 两锚（`AliBL` / `qwen-audio-3.1-tts-flash`），note 同步说明「备份块休眠态也恒渲染，故默认 EdgeTTS 部署即命中」——与 overlay「两块并存恒渲染」一致，锚不自相矛盾。
   - **tts_probe.py 第二目标**：`--target alibl` 读 live `.config.yaml` 的 `TTS.AliBL`（PyYAML 缺席时回落 `_min_parser`）、密钥经 `_docker_exec_with_env` 以 `-e` 注入（不进 `cmd` 参数）、先 `_preflight_provider` 验容器内 `alibl_stream.py` 在位（缺失判 red=备份降级）、主备同轮加探（默认 edge 运行在 `.config.yaml` 在位时同轮探备份，离线无 config 则跳过保持既有 edge-only 行为）。三态判定复用 `_finalize_report`（edge 老键全保留 + 新增 `severity`，向后兼容 `ops_alert_gate` 的 `state/reason/consecutive_unknown` 指纹面）。
2. **Test quality**：DTB-A1..A8 方向独立不互替（A1 声明块 / A2 默认 EdgeTTS / A3 非法值拒渲染 / A4 缺 key 拒渲染 / A5 备份块三键渲染 / A6 manifest 备份锚 / A7 探针备份目标+密钥不进命令行 / A8 README 切换手册）；单测 17 条用 offline overlay 渲染到临时目录 + 假 docker 桩真跑子进程断言真实退出码/渲染产物，含方向独立覆盖（min/full parser、缺文件、缺块、green/provider-missing/zero-audio/auth-error 四路判定、默认同轮双探、密钥走 `-e`）。红基线（冻结前）8 failed / 全量零 collection error → 绿 8/8 + 17 passed。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff（NO_CONTRACT_CHANGE：设备下行仍引擎既有 Opus 帧、wire 零新形状；TTS provider 选择是引擎内部配置）；`docs/architecture.md` 零 diff（文档批另走 spine 顺序 4 `/arch-change`）；`docs/requirements.md` 本包零改动（diff 全归需求面 `32adb759`）。无 events/tools/shared-types 漂移。
4. **Operability/security**：切换需重跑 overlay + `docker restart`（设备断连几秒自愈，human 已授权）；探针独立状态件 `tts-probe-alibl.json` 与 `tts-probe.json` 分槽，**不碰 `deploy-drift.json`**（部署前漂移 REFUSE 不被外部网络抖动误拦）；密钥经 `docker exec -e` 注入不进 ps；README 写清回退路径与「不混入 display 原文」的复验要求。次要：注释 echoes 密钥（见 Findings NIT）。
5. **Maintainability/simplicity**：探针第二目标复用 `_finalize_report` / `_last_json_line` / `_docker` 既有基建，未另起一套三态；`_min_parser` 为无 PyYAML 环境的最小解析器（与 PyYAML 路径并列、缺依赖不 red）；provider/overlay/manifest 三处改动均 additive。deletion test：删备份块/开关 → 回到「备选 TTS 未接通、edge 失效需 human 临时写代码」；删第二目标 → 备份从不演练会悄悄失效（旧 NLS 400 现成例）。均非空壳。

## 未覆盖面申报

| 面 / 条目 | 设计性质 | 现状 | 去向 |
|---|---|---|---|
| DTB-A1..A8（声明块/开关/守卫/渲染/锚/探针/手册） | offline 源锚 + 假 docker 真跑 | 冻结件 8/8 绿、单测 17 passed | 已覆盖，无缺口 |
| 真实 DashScope WS 合成（出网） | live（offline 桩只验控制流） | 未跑（live 只读探针先例背书控制流） | 切换演习 |
| 双流 provider × display 剥离配合 | live 消费者侧 | 未验（从未验证） | 切换演习（必须触发出画面对话） |
| 备份降级 QQ 告警 | 清单外（ops_alert_gate 只读 edge 槽） | 未接线 | 另立包（如需） |
| live 切换演习（切 AliBL→听音→出画面对话→切回 Edge） | live（human 持板窗口） | 未跑（非 blocking 本包合并） | 主线程 + human 运维轮，证据落 `live-evidence.md` |
| 架构文档批（§1.2/§3.3/§5.3.3/§8.1 + ADR） | 架构面 | 未做 | spine 顺序 4 `/arch-change`（两包合并后） |

## Residual Risk

- **R1 备份降级不接 QQ 告警闸**：`tts-probe-alibl.json`（severity=warning + systemd failed）**不接** `ops_alert_gate`（只读 edge 槽）。备份降级 ≠ 服务中断；如需告警扩接需另立包改 `ops_alert_gate.py`（本包清单外，未扩）。
- **R2 真实合成仅 offline 桩验证控制流**：`--target alibl` 的协议拼装/三态/状态件由假 docker 桩真跑断言；真实 DashScope 出网合成由 2026-12-11 live 只读探针先例（`qwen-audio-3.1-tts-flash`/`longanhuan_v3.1`/`pcm`/task-started 0.25s）背书，live 归切换演习。
- **R3 双流 provider × display 剥离配合未验**：`alibl_stream` 双流 + `connection.py` display 剥离从未配合验证——切换演习**必须**触发一轮会出画面的对话，确认画面下发正常、播报不混入 display 原文；失败回退 Edge 并登记不兼容点。
- **R4 注释 echoes 密钥（NIT）**：见 Findings；非阻断，建议后续触碰该文件时把注释改为不插值写法。
- **live 切换演习清单（非 blocking 本包合并，主线程 + human 持板）**：① 记录当前 `KIDPAL_TTS_SELECTED`（缺省 EdgeTTS）+ 引擎启动时间；② 改 `secrets.env` 为 `AliBL` → 重跑 `apply-xiaozhi-overlay.sh` → `docker restart xiaozhi-esp32-server`；③ 探针 `--target alibl` 状态件 green（红 = 备份降级 warning）；④ human 听音（出声、音色可接受）；⑤ **触发一轮会出画面的对话**（查字 / 课表 / 积分）确认 display 下发正常、播报不混入 display 原文；⑥ 切回 `EdgeTTS` → 重跑 overlay → 重启 → 复验；证据落 `live-evidence.md`，失败回退 Edge 并登记不兼容点，不强行上线。
- **回滚路径**：本包为 `dev/pod-m2` 上独立提交，回滚 = `git revert <本包 commit>`（仓内 diff 纯增量、可干净回退）。live 侧回滚 = 切回 Edge：`secrets.env` 改 `KIDPAL_TTS_SELECTED=EdgeTTS`（或删该键，缺省即 EdgeTTS）→ 重跑 `apply-xiaozhi-overlay.sh` → `docker restart xiaozhi-esp32-server` → 探针默认 edge 目标 green 复验。不 push、不 merge main（合并门 = supervisor 机械闸 `supervisor-verdict-gate.mjs` + 前置升级闸 `pre-merge-escalation-gate.mjs` 放行后由 planner `merge-driver --pod` 本地合并）。
- **`decisionCoverage` 中 `landsIn:dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：**none**（本包 `sourceType=planning-workstream`，`decisionCoverage` 不强制，无 dropped/risk-accepted 条目）。
- **Follow-up recommended**：合并后主线程先部署包一（`deploy.sh --first-run`）+ 包二（overlay 重跑铺备份块）→ 跑 live 切换演习 → 证据落 `live-evidence.md` → 评估 `TECH-261023` 结项/降级；两包合并后做架构文档批 `/arch-change`。
- **Human decision needed**：合并门无新增人工项（medium tier 走 supervisor 机械闸 + 前置升级闸；若 `all-mock` 启发式再次假阳升级 human，按 261206/261210 同型既有人工判通道处理）；live 切换演习归 human 持板窗口。