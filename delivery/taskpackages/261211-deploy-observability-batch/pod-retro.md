# pod-retro · 261211-deploy-observability-batch

- 日期：2026-12-11
- 包：`261211-deploy-observability-batch`（tech-debt-reduction W2 项 9 包一）
- 结果：scoped r1 绿（round 1）、final r2 绿（`observedGateExit=0`）、commit `7d2c4332`、closeout-check 绿；待 supervisor 合并门。
- 生命周期：acceptance-author 冻结 12 条（11 红 / 1 must-stay-green）→ builder 实现 13 件 + 18 条单测（12/12 冻结件绿、全量 555 passed 零新增红）→ integrator 圈定 24 件终验面 + docs-sync + commit。

## 经验

1. **先查 live 容器再设计 provider 适配**：architect 初版包二设计为「新增 DashScope provider 文件 + bind-mount」，但 live 引擎容器已内置 `alibl_stream.py`（DashScope 双流 TTS），实际只需改 overlay 配置。教训 = 设计前先 `docker exec ls core/providers/tts/`，不要凭参考树或历史快照推定镜像能力。
2. **同一 worktree 跑需求面与实现面要显式归属**：需求面 v1.74 的 `docs/requirements.md` 修改与包一实现同枝。change-manifest 闸只对账 `firmware/** + server/**`，`docs/**` 豁免，故未误红；但 docs-delta/review-packet 必须显式声明「需求面独立提交 `32adb759`、不计入本包 changeManifest、不还原」。后续跨面包建议需求面先独立 commit 再点火实现包。
3. **新增 cron 作业会带动既有 verify 判据泛化**：包一新增每小时 `kidpal-ops-alert` 作业，`verify-deploy.sh` 原 `every_min != 15` 硬编码会对 60m 作业假报漂移；builder 将 `expect_schedule` 解析泛化为 `every Nm/Nh/hourly`。这是新增作业的最小必要配套，既有两 15m 作业回归全绿。
4. **容器内 `md5sum` 依赖是残余风险**：`engine_patch_check.py` 单文件字节比对用容器内 `md5sum`（python:3.10-slim 假设有 coreutils）；极简镜像缺工具会 fail-loud 假红，运维轮首跑需看输出。版本/`__file__` 两条走 `docker exec python3 -c`，不依赖外部工具。
5. **final 的 firmware-build 会重写 `firmware/sdkconfig`**（TECH-261014 装饰空节副作用）：integrator 已 `git restore` 排除，保持本包 diff 干净；后续包同理。
6. **合并门 all-mock 假阳预期**：本包 live 段（DOB-L1..L4）在 loop 内不执行，supervisor 机械闸的 all-mock 启发式可能再次 ESCALATE，与 261206 / 261210 同型；按人类判通道处理，不自行登记先例。

## 遗留

- live 运维轮 DOB-L1..DOB-L4（部署 + 探针 + engine-patch 断言 + 告警演练）；首铺 `deploy.sh --first-run`。
- 包二 `261211-dashscope-tts-backup`（复用内置 `alibl_stream`、overlay 开关、探针双目标、切换手册）。
- 架构文档批（§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）按 spine 顺序 4 另走 `/arch-change`。