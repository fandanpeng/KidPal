# 启动卡 · 261124-preset-points-config

跑 `261124-preset-points-config`（单包，rigor=full，riskTier=**high**，sourceType=proposal；无 workstream/mergeOrder——`/triage-change` 收尾分档的 spine 源单包，非拆包产物，先例 = `261019-p3-record-dialogue-guide` / `261016-p3-story-body-sd-cache`）。

- **reviewed plan**：`delivery/taskpackages/261124-preset-points-config/plan.md`（triage 2026-11-28 architect 实读复核维持 ②单包 Full + human 触点① 确认）；`taskpackage.json` 已建并 commit（`a1856940`，触点① 授权回填 `bd6b6f54`）——`portfolio-reconcile.mjs --check-launch 261124-preset-points-config --base-ref dev/pod-m2` **GREEN**（`blocking: []` / `warn: []`；非拆包产物，基准 ref = `dev/pod-m2` 而非 main）。`settings-lint.mjs` **0 RED / 0 WARN**。
- **落盘后三道机械门实跑结果（与 plan.md §11 预期逐字相符）**：`taskpackage-required-check` → `missing` 恰为 Draft 态三件（`redBaselineResult` / `acceptance` / `acceptanceTestsFile`，= Pod 内 acceptance-author 的唯一写点）、`coverageErrors: []`、`warnings: []`；`devloop-artifact-check` → `ok: true` / `errors: []` / `advisories: []`；`brief-inputs --dry-run` → info=15 / **warning=0** / exit 0。
- **上游 anchors（三面全已 landing，不等任何上游面）**：req = `docs/requirements.md` §9 v1.72 立的 S-F6.5 AC5 / S-F6.4 AC6（现文已升 **v1.73**，本包按 v1.73 现文引，功能范围仍为 v1.72 所立，见 plan.md §0）；arch = `architecture.md` §12 changeId 行 `261125-arch-review-preset-points-config`（landed `ec195ec5` / tree `31845120`）；contract = `ACCOMPANIES_SPEC_CHANGE`（§1.3⑦⑧/§1.4 示例载荷 40→100，wire 形状零改动，同批随架构原子落 `ec195ec5`）。`origin.upstreamFrozen` = `sha1:c8762107dd140f2a`（上游 PROPOSAL 工作树现文 pin；其 3 行 reviewer append 已由 `fa8963df` 提交，工作树 == HEAD，pin 收敛单值、不触发收口期 `UPSTREAM_DRIFT`）。spine = `delivery/intake/261124-preset-points-config.md`，anchors **4/4**、`status: in-flight`。
- **基线锚**（非拆包产物，无 workstream progress.md；两面分记，producer 五要素齐 = 计数 + 命令 + 日期 + 量测 HEAD SHA + 面域）：
  - **判停前置**：上锚 = `delivery/workstreams/261115-session-channel-resident/progress.md:88-92`（量测 HEAD `05417c1f`，2026-11-19）。`git diff --quiet 05417c1f HEAD -- server` 与 `-- firmware` **两面均有差异**（server 5 文件 / firmware 12 文件），故按 consumer 差异判停协议**两面均现跑、不引锚**。
  - **server 面**：现跑 2026-11-28 @ HEAD `bd6b6f54`，`python -m pytest -q --import-mode=importlib -m "not live" C:/AI/KidPal-pod-m2/server/acceptance` → **502 passed / 0 failed / 9 deselected / 43 subtests passed，exit 0**。**零已知红**。
  - **firmware host 面**：现跑 2026-11-28 @ HEAD `bd6b6f54`，`MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash /mnt/c/AI/KidPal-pod-m2/firmware/main/test/host_app/espidf_wsl.sh build` 后跑 `firmware/main/test/host_app/build/host_infra_test.elf` → **327 Tests / 3 Failures / 0 Ignored，exit 3**。3 红全 = `firmware/main/test/p1_auxbar_style.acceptance.c` 的**上游先存红** AB-A1（`ic_batt_15` 原生直出未接入）/ AB-A2（`ic_thermo_12` 落位越半区）/ AB-A4（`ic_wifi_14` 消费点缺席），与上锚 `05417c1f` 的 322/3 同一批、**零新增红**（测试数 +5 来自 `session_end_intent_longretry.acceptance.c`）。
  - **交接卫生已核**：按换包协议删除 gitignored 再生面 `firmware/main/test/host_app/sdkconfig`，host 构建从 tracked `sdkconfig.defaults` 重生成（TECH-261014 陈旧假红修法）；`firmware/build` 与 `firmware/managed_components` 软链按白名单保留（`managed_components isdir = True` 已验）；`git status --porcelain` 净，残留仅各包 gitignored 机器再生面（`overlap-probe.json` / `.claude/verify-logs/` / `.pytest_cache/`），无半成品。
  - **consumer 判停指令**：后续复用本锚前先核 `git diff --quiet bd6b6f54 HEAD -- server` / `-- firmware`——零差异引本卡行（SHA + 落盘锚 verbatim），有差异重跑该面。
- **本包 base ref**：`bd6b6f541720b267fa1f7397555d26bfbcec3381`（= 点火时 `git rev-parse HEAD`、包首提交父；常驻分支 `dev/pod-m2`，运行时 worktree `C:/AI/KidPal-pod-m2`）——包级 diff（终验 scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**（main 落后本树多个未合并批次）。本卡自身的 commit 是该 ref 的**直接子提交、属 launch 面制品**（非实现面），故包级 diff 会含本卡一行——integrator 做 scope 圈定时按 `delivery/taskpackages/261124-preset-points-config/**` 归入包制品、不计入实现负向 scope 命中。先例同型 = `261019-p3-record-dialogue-guide/launch-card.md`（「tracked 改动仅本卡与 dev INDEX 投影行，随本卡 commit 归零」）。
- **上一包留根**：`delivery/taskpackages/261117-session-end-intent-longretry/pod-retro.md`（本树最近一个 dev Pod，35 行）；intake 逐条评估，构成 blockingDecision → fail-closed 上报。
- **图索引**：复用树沿用既有项目 `C-AI-KidPal-pod-m2`（`list_projects` 在册，`index_status` = **ready**，22724 节点 / 68438 边，随树自动增量刷新；ARQ-260905 launch 面必办项已满足）。**注意 `server/deploy` 在 `not_indexed.dirs` 内**（`.cbmignore` 设计排除）——本包 4 份声明面（`workspace-kidpal/AGENTS.md`、`kidpal-points-write/SKILL.md`、`kidpal-points-answer/SKILL.md`、`manifest.yaml`）不在图内，查它们**降级 Grep**，不得凭图查询结果做「零残留」类负向断言。
- **固件严格模式默认开**：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开；本包 rigor=full，无 defer 短路——scoped/final 相位恒跑）。**但本包零固件生产面改动、不烧板**：changeManifest 内 `firmware/**` 只有 3 件 host 验收文件（`points_spike.acceptance.c` / `points_device_ui.acceptance.c` / `reward_goal_config.acceptance.c`，只在 host 测试构建里编译，不进设备镜像），`firmware/main/display/**` 生产面零改动。固件严格模式在本包的实际作用面 = host 验收构建，不是设备镜像构建。
- **验证形态申报**（机器消费行，闸按顶格前缀解析）：

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"本包 diff 零触已登记的六件 host 不可编路径（changeManifest 内 firmware/** 仅 3 件 host 验收测试文件，不进设备镜像；负向 scope 明禁碰 firmware/main/display/** 与 mcp_server.cc），且本包不产出固件 binary，故 deviceOutcome 闸结构上不适用——其 required 分支要求申报路径必须出现在合并 diff（gate :526）并要求 binaryRef SHA-256 对账（:546），二者本包均无法满足，申报 userVisible:true 会构成虚假申报或强制 BLOCK。申报 false 不减免 PPC-E6/PPC-E7 的真机与 live 取证义务：设备端进度线刻度画到新分值、场景标落新分值位、不抢前台、改非激活项画面不变、真实 QQ 四条回执原文，均须 live 证据，文件写入或 pytest 读回不得单独作为通过依据——该义务由 closeout/live-evidence 承载，不由本申报行豁免。同型先例 = 261104-k3-qq-points-channel（server 面单包，同申报 false）。"}}

- **结构性义务三件（plan.md §5.1 与 261128 批的行级交错边界，implementation 期红线）**：
  1. **不得创建 `deduct_points`**、不得实现扣分护栏——全归 `261128-pfd-cloud-deduct`（W1）。
  2. **不得删 `redeem_points`、不得动其目标门语义**——`points.py:625` 的目标门必须保持完整。plan.md §4.2 的 17 个耦合算术簇换代是**为保住该门的判别力**（出厂种子改 100 后 `redeem 40` 会被目标门先拒），不是拆它。
  3. **不得触碰 `server/gateway/front/front_app.py` 与 `server/gateway/display_schema.py`**，也不得「顺手」把代码对齐到已 landed 的新 spec。
  - **由此存在一段 spec 超前于 code 的漂移窗口**：261128 架构批 `7e27fc63` 已把 `redeem_points` 退役写成规范（契约 §1.4 删行 + §1.5.3 白名单 9→10）而代码未改。该漂移**非本包造成、亦非本包能修**，已如实申报；本包范围内 `redeem` 动作名与 §5.1 表右列的 W1 独占行**零改动**（PPC-E5 判据）。
- **冻结验收换代授权凭据两件（PPC-E4 须在 review-packet 有指针）**：① 上游 `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` §3.2（A 类逐字要求「须在 TaskPackage 内显式记录授权来源」）；② plan.md §4 逐条列名（A 类 18 行 / B 类 50 行 / C 类 21 行 + §4.2 的 17 个耦合算术簇 C1–C17 + §4.3 三条假绿陷阱 + 14 条 must-stay-green）+ human 触点① 2026-11-28 裁定（`taskpackage.json` `launchPreconditions[3].evidence`）。**本包换代不适用 `DEV-GOVERNANCE.md` §6 的 tighten-only 修订窗口**（该窗口要求 `git diff -U0` 删除行数 = 0，而改既有断言期望值必然产生删除行），按 `:314`「超窗即改验收」走正常通道。
- **§4.2 组织口径**：冻结验收再生成**按耦合算术簇组织、不按行组织**（plan.md §4.2 逐字）。三条假绿陷阱（`test_points_cli_units.py:326` / `test_qq_points_channel.acceptance.py:518` / `test_points_ledger_core.acceptance.py:826`）须按 PPC-C3 **复证判别力**，不以「用例绿了」为完成凭据。C16（`points_device_ui.acceptance.c` 十处自洽几何夹具）结论 = **全部不动并显式记录**；C17（`reward_goal_config.acceptance.c:460` 断言消息「须 40」）须同批改，否则出现「断言值 100、消息说须 40」自相矛盾。
- **live/真机门前停等（本包特有）**：PPC-E6 的线上收口三步（顺序不可换：① 只读列举核对预置游乐场已为 100 → ② `target-switch --target-id preset-playground` → ③ `target-delete` 删临时自定义项）+ **部署前备份 live `/opt/kidpal/points/state.json` 并记 md5**（本批唯一一次不可逆 live 写动作的唯一回滚凭据）；PPC-E7 的真机与真实 QQ 取证需 human 持板与真实家长通道——**到门即停**，status 写 `awaiting-human:live-deploy`，观察项整理成持板/运维操作单。**spine `openQ.q5` ruling 兑现纪律**：在预置游乐场确认为 100 之前**不得提前删**该临时自定义项（提前删会让设备端目标从 100 掉回 40）。
- **合并门预期**：riskTier=**high** → supervisor 合并门升级 human（预期停 status=`awaiting-human:merge-gate`，属单向守卫正常行为，非故障）。本包是 `261128-pfd-cloud-deduct`（W1，mergeOrder 79）的**硬前置**，须先合并；但**两批的 live 部署与真机轮各自成窗、不共享**（本包只重启 `kidpal-front.service`，不烧板）。
- **会话标识**：VS Code 扩展内交互会话（planner 主线程，2026-11-28 点火，worktree `C:/AI/KidPal-pod-m2`，分支 `dev/pod-m2`；human 明确要求就地开发、不 headless——`claude -p --dangerously-skip-permissions` 形态被 auto-mode 分类器拒绝，未绕行）——叫停时核「进程确实已死」。

## 命令行

① 人在场交互式（CLI 形态）：

```
claude --settings .claude/dev-loop.settings.json --agent planner
```

② 无人值守 headless（本包**未采用**——该形态被 auto-mode 分类器拒绝，且 human 要求就地开发）：

```
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner "/build-feature 261124-preset-points-config —— 开场即读 delivery/taskpackages/261124-preset-points-config/{taskpackage.json,plan.md,launch-card.md} + spine delivery/intake/261124-preset-points-config.md；riskTier=high 合并门到 human 即停（status=awaiting-human:merge-gate），live 收口与真机门到门即停（status=awaiting-human:live-deploy），见本启动卡"
```

**非 CLI 形态（VS Code 扩展会话 / IDE 内会话）降级面**：本次实际形态即此。该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 `supervisor-gate-check` 门、PostToolUse 的 portfolio-sync 自动 reconcile、`permissions.ask` 的 git merge/rebase 三件**按缺席处理**，per-agent allow/deny 对主线程恒不生效（`enforce-scope.mjs:9`）。故本包须在 pod-events 记 `settings-presence`（`declaredForm=extension-session`），并在收尾相位**手工**跑 `supervisor-gate-check.mjs`、board **手跑** `portfolio-reconcile.mjs`。先例 = `261117-session-end-intent-longretry/launch-card.md`（同形态、同处置）。
