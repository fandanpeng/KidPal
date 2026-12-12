# pod-retro · 261212-deploy-observability-live-fix

- 日期：2026-12-12
- 包：`261212-deploy-observability-live-fix`（② 单包 Lite / medium / regression）
- 结果：DOL-A1..A6 6/6、重钉 DTB-A1..A8 8/8、单测 40、全量 acceptance 569 passed；scoped r2 绿、final r3 十闸绿（`observedGateExit=0`）；closeout 绿；commit `5380b672`；merge-driver 本地合并 `728ecb78`；PR #74 merge `78734b21`；live 运维轮全绿（见 `live-evidence.md`）。
- 生命周期：triage（architect 比例化 review + human 触点①）→ acceptance-author 冻结 DOL + 重钉 DTB → builder 修三处路径/可见性 + 音色 + 注释转义 → verifier r1（红，台账）→ r2 绿 → integrator final r3 → supervisor APPROVE → 本地合并 → 发布 → 部署 → live 证据 → 三 debt 结项。

## 经验

1. **deploy-clone 运行期脚本不能用「脚本所在目录」推 live 路径**：`engine_patch_check.py` 的 compose 相对路径基、`tts_probe.py` 的 secrets 回退都是同一族病灶。修法 = 显式 live 引擎部署目录常量（`DEFAULT_ENGINE_DEPLOY_DIR`），compose **内容**仍取仓库副本（期望集保持仓库权威，避免从容器自身创建配置自指漂移）；显式 env 覆盖优先于默认目录。
2. **冻结验收的 acceptance ID 必须能被 coverage 门精确匹配**：`acceptance[]` 里写 `DTB-A1/A5 重钉` 会让 `acceptance-coverage` 取整段做 ID 并判缺失；拆成 `DTB-A1`、`DTB-A5` 两条即绿。r1 的红是台账问题，不是实现问题。
3. **音色是产品决策，定选前先做同模型样音**：用 live 容器内同模型（`qwen-audio-3.1-tts-flash`）生成候选 WAV 给 human 试听，比直接切到设备反复试快得多。本次 12 个候选、human 一次选定 `longwan_v3.1`。
4. **未加引号 heredoc 的注释会插值密钥**：overlay 的 `$DASHSCOPE_API_KEY` 注释在渲染产物里变成真密钥。并入本包一行转义即可；DOL-A6 用「桩密钥恰好出现 2 次 + 注释字面」把这条钉死。
5. **live 时序**：pre-fix 假红会让普通 `deploy.sh` 被部署前拦截 REFUSE，必须 `--first-run`；部署后自检预期只余 cron 缺失一条；**创建 cron 后立刻跑一次干净 verify**，避免陈旧「作业缺失」发现被告警闸误推。
6. **supervisor 的 launch-card 申报行 advisory 第二次出现**（261211 包二同款）：申报行带列表前缀时解析器计 0 行。非阻断，但值得在 loop-retro 里统一格式（或让解析器容忍 bullet 前缀）。
7. **builder 的「pod-retro 不在盘」判断是错的**：`delivery/taskpackages/261211-dashscope-tts-backup/pod-retro.md` 实际在盘；brief-inputs 的 missing-ref 噪声会误导。后续 intake 以 `ls` 为准。
8. **final 的 firmware-build 会改写 `firmware/sdkconfig`**：integrator 已 `git checkout --` 还原后提交；后续包沿用「提交前还原」。

## 遗留

- 架构文档批（spine 顺序4：§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）仍待 `/arch-change`。
- 告警闸消费面扩展（engine-patch + alibl 两来源）已由 human 裁定另起小包 `261212-ops-alert-coverage`（Lite/low），并批准一次带测试标识的真实 QQ 端到端投递。
- live 残余：QQ 投递路径在扩展包中验证；`longwan_v3.1` 的设备端出声未单独再跑人工听音（human 已听同模型同音色样音并选定）。