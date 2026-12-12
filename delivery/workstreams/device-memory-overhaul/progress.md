# progress · device-memory-overhaul

> 执行日志（append-only）：改了什么、测了什么、失败/修复。行不覆盖。

## 2026-10-22 · 拆包（portfolio-planner，同 changeId 第二轮）

- **status：`awaiting-human:slicing-review`** —— 四件套已齐备并落盘，停于「门 1 + human 过目切法」之前；不拉子会话、不 launch Pod。
- **上游复核（intake）**：workstream PROPOSAL FROZEN v1.0（pin `sha1:b03fdcbb2150cbfa`）；arch PROPOSAL FROZEN v1.1（pin `sha1:68254183b7f6e6ab`，commit `0411e957` landing PASS）；review.md 契约四分类闭合（处 A `NO_CONTRACT_CHANGE` / 处 B `ACCOMPANIES_SPEC_CHANGE` 已随批原子落）；requirements v1.67 frozen；task_plan.md P1–P5 phases；milestones.jsonl `M5-device-memory`（state=planning）。
- **上轮停等两件复核**：① 里程碑登记（`M5-device-memory` 行在场，`delivery-status.mjs` 已重跑）✅；② `task_plan.md`（phases P1–P5 + merge order + launch 前置 + 已知窗口）✅；连同 PROPOSAL（③ 判据）三件齐全，拆包顺序链停等解除。
- **拆 5 包（单 Pod 串行，merge order 50–54）**：
  - `261022-m5-k1-prompt-carrier-migration`（P1，mo50，dependsOn []，medium/full/proposal）
  - `261022-m5-n2a-schedule-mechanical-injection`（P5，mo51，dependsOn K1，medium/lite/regression）
  - `261022-m5-k2b-persistent-session`（P2，mo52，dependsOn K1，high/full/proposal）
  - `261022-m5-k3-honcho-memory-production`（P3，mo53，dependsOn K2+K1，high/full/proposal）
  - `261022-m5-k4-history-corpus-backfill`（P4，mo54，dependsOn K3，high/full/proposal）
- **切片内容与 changeManifest 种子**：以 PROPOSAL §4 + task_plan.md + review.md §5 逐文件清单为准；P1 的 `openclaw-system-prompt.v12.md` 新建项已按 arch §6.1 / OQ-8 撤销，改为新增 `server/deploy/openclaw-agents/kidpal-dynamic-context.v1.txt`；既有 `kidpal-agent-prompt.txt` 去留/改写归 P1 定形（二选一、不得并存）。
- **story 机查**：S-F5.1（requirements v1.67 新建）不在 §8 已砍清单；可行性 AC1/AC2 ✅、AC3/AC4/AC5 🟡，无 🔴，无需立项处置记录。S-F1.3（课表问答）沿用。
- **跨包共享常量 / 冻结面交叉扫描**：常量互斥型未发现；行为碰撞型四处已登记处置——(a) manifest `.config.yaml` marker 锚「实时事实回合」P1 必须同批换成动态块锚；(b) 冻结验收 harness（test_prompt_v7_round_routing / test_261010 / test_261017）P1 经 acceptance-author 留痕 supersede；(c) `openclaw.json` 被 P1（tools）与 P3（Honcho 插件/hooks）两次声明式 patch，须顺序 apply / 幂等 / drift_guard；(d) `workspace-kidpal/AGENTS.md` 被 P1（v11 迁移）与 P3（v12 守则）串行编辑。详见 `decision-coverage.json` `_doc`。
- **落盘制品**：
  - `roadmap.md`（① 六目的投影 / ② render-roadmap.mjs 机械渲染 5 包列车图 / ③ 每包效果与回指 / ④ 非目标）
  - `delivery/taskpackages/<changeId>/taskpackage.json` ×5（acceptance 为空骨架 `[]`，acceptanceTestsFile 空——Draft 态，验收唯一写点归 Pod 内 acceptance-author）
  - `delivery/taskpackages/<changeId>/plan.md` ×5（背景摘录锚 workType 分流 / 可行性判据 / 跨包事实与共享冻结面约束 / 铁律 / demo 证据形态）
  - `decision-coverage.json`（R1–R9 + OQ-1–OQ-10 + 切片 + 非目标全覆盖；`crossPackageBehaviors` 8 条；`launchPreconditions` LP1–LP5）
- **机检**：5 包 JSON 均通过 `taskpackage-required-check.mjs` 除 Draft 态两字段（`acceptance` / `acceptanceTestsFile`）外零错误、零 warning；`render-roadmap.mjs` 渲染成功且编号与 changeId token 一致（M5-K1 / M5-N2a / M5-K2b / M5-K3 / M5-K4）。
- **board**：5 pod 预填 `queued` + merge order 50–54（`portfolio-reconcile.mjs --set-pod` 单一写者；worktree-path 留 null，由 launch 侧预填）。
- **待办（交给 human / 门 1）**：① human 发起门 1（architect 轻量 checklist 五项 + workType 分流），裁决 append `review.md` 门 1 节；② 门 1 GREEN + human 过目切法；③ commit-before-launch（四件套 commit 到专用 base ref，非 main；board 不入 commit）；④ 逐包 launch（P1 先，P5/P2 次，P3、P4 串行）。

## 2026-10-22 · 门 1 GREEN + 判官 A1–A5 补正落盘（portfolio-planner）

- **门 1**：human 确认 verdict GREEN、过目切法；判官 A1–A5 五项补正经 human 终裁，均不构成否回、不改切片结构。裁决已耐久记录 `review.md`「门 1」节（GREEN 不留聊天）。
- **A1（K1 · SOUL/USER 清理）**：落 K1 `plan.md`「跨包事实」节 + taskpackage `K1-E8`（structural / live 处置项）——live 核实 `workspace-kidpal/SOUL.md` 与 `USER.md`：存在则清空/瘦身并登记为 P1 launch card 人工步骤（随 deploy.sh 铺放批次一并处理），不存在则显式记 moot；不扩 changeManifest。
- **A2（K3 种子外扩项确认）**：落 `decision-coverage.json` `_doc`——`server/deploy/261022-openclaw-honcho-plugin/**` 属种子外扩，依据 = P3 范围「生产 profile 插件+hooks 授权」+ K3-E6 + 261017 声明式 patch 先例，无他包认领（human 2026-10-22 确认）。
- **A3（K4 出处指针改正）**：K4 `plan.md`「arch PROPOSAL §4」→「workstream PROPOSAL.md:99 · §4 P4 行」。
- **A4（glob 重叠注记）**：落 K3 `plan.md`「跨包事实」节——`server/deploy/honcho/backfill/**` 子树归 P4，K3 只建栈本体、不预建/不改动 backfill 目录。
- **A5（launch brief 提醒）**：落 `roadmap.md` ④ 节 + `decision-coverage.json` `_doc`——OQ 编号两套不同源（workstream vs arch PROPOSAL），实现侧按包内 `sourceRefs` 读、勿裸引 OQ 号。
- **LP4 状态翻转**：`decision-coverage.json` `launchPreconditions` LP4 → `verified`（evidence = review.md 门 1 节 + 本节点补正）。
- **机检**：5 包 `taskpackage-required-check.mjs` 重跑（见同日验证输出）；JSON 语法与 Draft 态豁免字段核对。
- **status：`ready-for-commit-before-launch`** —— 四件套就绪；LP5 commit-before-launch（专用 base ref，非 main）与逐包 launch 交主线程（human）。本轮不拉子会话、不 launch Pod。

## 2026-10-23 · P1（K1）launch + 冻结相位起跑（主线程 = Pod m2 本体）

- **launch 形态**：human 指示「开始开发第一个包」——本树（`C:/AI/KidPal-pod-m2`，`dev/pod-m2`）即 Pod 本体就地起 loop（m2-char-window / 261010-p3-storylist 先例），不另建树、不派 headless。K1 为 server/deploy 纯云端包，本树环境可用，无固件等价化需求。
- **launch 面动作**：① 五包 board worktreePath 预填 `C:/AI/KidPal-pod-m2`（`portfolio-reconcile.mjs --set-pod` ×5，status=queued、mergeOrder 50–54 维持）；② K1 启动卡落盘 `delivery/taskpackages/261022-m5-k1-prompt-carrier-migration/launch-card.md`（已知窗口判红豁免 / live 门前停等 `awaiting-human:live-deploy` / 共享冻结面纪律 / medium 合并门预期）。
- **loop 进度**：acceptance-author 冻结相位已派（红基线实跑回填 + K1-E1..E6 host 面验收冻结 + 三件冻结验收 supersede 换代 + `test_261022_openclaw_kidpal_tools.acceptance.py` + taskpackage.json 回填）。后续 builder → verifier↔fixer → integrator → supervisor 按 full rigor 串行。

## 2026-10-23 · K1 冻结相位收口 + 扩单两项（planner）

- **冻结完成**：红基线终态 = 冻结前既有套件 246 passed 全绿无先存红；冻结后 242 passed / 26 failed（全设计态红：新件 18〔承载迁移 8 + tools 覆写 10〕+ supersede 换代红 8），零 infra 红。新验收两件：`test_261022_m5_k1_prompt_carrier_migration.acceptance.py`（12 齿，K1-E1/E2/E3/E5/E6 + README 指针节齿）+ `test_261022_openclaw_kidpal_tools.acceptance.py`（10 齿，K1-E4 四态契约仿 261017 先例）。K1-E7/E8 live 项零自动断言、docstring 申报。
- **planner 裁定 A(a)**：supersede 扩面授权——m3k3（2 齿）/ m4k3（2 齿）/ perf-k1（4 齿）承载拓扑守卫与已换代三件同类，K1-E3 落地必转红；选项 (b)「保留 v11 指针线」与 K1-E1 冲突且留死指针，不取。扩面后六件全部 SUPERSEDED-BY 留痕、与承载无关断言零回改、perf 数值断言零放松。m3k3 一齿（`test_a1_wired_prompt_carries_v6_schedule_anchors`）在 planner 点名清单外、与点名齿共用帮手同属承载拓扑断言，acceptance-author 按同授权一并换代，planner 追认。
- **扩单两项（planner 决定，record 于 taskpackage.json changeManifest）**：① `server/deploy/perf-k1/probe_gate.py`（acceptance-author 申报——resolver 改指 AGENTS.md 是 perf 三齿转绿前置，prompt_sha256 口径不动）；② `server/deploy/README.md`（prompt 指针节散文随承载反转改写）。impactedTests 补 m3k3/m4k3/perf-k1 三件。
- **taskpackage.json 回填完成（planner 代写，acceptance-author 写权被 scope 层拦属预期防线）**：acceptance 8 条目（E1–E6 + E7/E8 structural）+ acceptanceTestsFile 两件 + redBaselineResult 终态 + 扩单；`taskpackage-required-check.mjs` 零错误零 warning；`brief-inputs.mjs` 生成 input-brief.md（0 warnings / 14 advisories）。
- **TODO-BUILDER 锚（冻结相位移交，随 builder brief 下发）**：E2 二选一定形推荐「新件取代」（OQ-8 单源）；E2 课表摘要占位措辞建议「课表摘要」；E3 静态承载键键形不钉名（key: value 行且值含 AGENTS.md 路径）；E4 运行时键形假设 `agents.entries.kidpal.tools.allow`（部署轮不符走 tighten-only、不得静默凑合）；渲染注入形态假设 `.config.yaml prompt:` 块 2 空格缩进现行 sed 口径。另：m4k3 换代新增「≤12 字标题」AGENTS.md 迁入要求，builder 迁移时须逐条承载。

## 2026-10-23 · K1 builder 全绿 + verifier 双轮绿 + 进 integrator 收口（planner）

- **builder 实现（未 commit）**：26 设计态红全部转绿——acceptance `268 passed / 4 deselected / 33 subtests`、unit `115 passed`、契约零 diff。逐 K1-E：E1 v11 全量静态语义迁 AGENTS.md（路由五行/回复格式/各域节/硬约束/底线三不变量 + m4k3 换代新增「≤12 字标题」锚；v11 本体零触碰 sha256 仍绿）；E2 定形 **「原地改写」**（判法约束下的唯一自洽解，见下）；E3 三面接线翻转（carrier 静态/动态面声明、provider static_prompt/dynamic_context 键、overlay 改注入动态内容块、manifest 锚集撤「实时事实回合」换「本回合时间/课表摘要」、verify-deploy md5/marker 路径原样、README 指针节改写、perf probe resolver 改指 AGENTS.md）；E4 `261022-openclaw-kidpal-tools/` 四态工作台（apply 幂等 SKIP / drift exit3 / UTC 备份 / rollback，与 261017 skills 组合共存真跑，openclaw.json 零入仓）。
- **E2 定形裁定（planner 追认「原地改写」）**：冻结判法组合（内容源齿读 `DEPLOY_DIR/<裸名>` × 存在性齿读 `openclaw-agents/` × PV-A4 身份齿要 `{{base_prompt}}`）下唯一自洽解 = 内容源 `kidpal-agent-prompt.txt` + 装配壳 `kidpal-dynamic-context.v1.txt`；验收头注明列该分支合法。推荐「新件取代」形态若要取需扩单根名新件或 tighten-only 调验收路径，不值。
- **canonical docs 窄漂移（声明性，本包不改 docs）**：arch §5.5.5 把装配壳描述为渲染内容源的动态模板——实现为「内容源 + 装配壳」两件分工。处置：docs-delta.md 登记 + 建议随 P5 小批措辞修正；**P5 注入落点注记已落 `261022-m5-n2a plan.md` 跨包事实节**（真实占位 = `kidpal-agent-prompt.txt` 的 `{{schedule_summary}}`；装配壳无内容占位勿改）。
- **v11 声明面保留（刻意，非漏改）**：`test_char_meaning_merge` 守卫仍解析 provider 三键/overlay PROMPT_SRC 指 v11——保留为「冻结终点版/data 存档」声明面（不再注入 prompt 键），后续包勿当废弃清理。
- **verifier 双轮**：scoped r1（invocation `aa4e8924`）`ok:true`，FS-EVIDENCE-2 过；final r2 由 integrator Step 4 携 scope-file 跑（invocation `28f4ca43`，round 2——首个 final 尝试因缺 `--scope-file` 被 verify.mjs fail-closed 举手、未产证据、轮号回收复用）。FS-EVIDENCE-1 过（19 tracked 改动全部在 changeManifest 面）；current/ 投影已字节级刷新；dispatch-stamp ×2 + over-scan friction ×2 落账。
- **board**：K1 `running`；integrator 转绿后置 `verifier-green`。

## 2026-10-23 · K1 closeout + supervisor 闸 ESCALATE 停人类门（planner）

- **integrator 收口（commit `f08d7d28`，40 files，未 push）**：final bearing r2（invocation `28f4ca43`）`ok:true` 10 闸全绿；test-scope-final.txt 10 行无降级（detect_changes 可用，impacted 2 全在种子内）；closeout 两 blocking 制品落盘、closeout-check PASS；demo 对账行 + 未覆盖面申报六行如实（K1-E7/E8 标「待 human 部署轮」）；两条非 BLOCKING findings（SHOULD：§5.5.5 措辞漂移随 P5；NIT：carrier 历史段时态混排顺手改）。FS-EVIDENCE-3 过。
- **supervisor 机械闸 = ESCALATE（停人类合并门）**：diff 重算 tier=`high`（判据 `all-mock: test-files-no-real-db/event-assertion`——本包 diff 全为验收/声明/部署脚本面、无真实 DB/事件断言，启发式上浮），声明的 medium 向上取效为 high → high 判 ESCALATE。provenance v2 全过（`supervisor-gate-check` exit 0）、evidenceComplete、熔断轮 2。非缺陷路径：medium 包被 diff 启发式上浮属闸的诚实行为。board 置 `blocked`；pod-retro.md 已落（closeout advisory 消）。
- **待 human 裁**：合并放行（人批 → pod-events `human-decision` → `merge-driver --pod` 本地合并）或维持停等。**部署轮提醒**：合并后 live 项仍待 human——K1-E7（prompt_tokens ≤11,000 / cache hit / 工具 4 项）+ K1-E8（SOUL/USER live 清理，launch card 人工步骤）；**AGENTS.md 不得单独铺放**（v11 语义已在仓内镜像就位，走 deploy.sh 整批铺放即安全）。另：loop-retro 触发阈值已到（30 pending，advisory），归主线程排期。

## 2026-10-23 · K1 合并 DONE（planner 收口）

- **人批 → 合并**：human 会话内批准；human-decision 凭据两落（首条 `3a031d29` actor 误落 planner 未过五要素核验 fail-closed，修正条 `00e18128` actor=human 过验——**教训：pod-events 人批事件 actor 字段恒 = human**，planner 是记录者不是决策者）；`pre-merge-escalation-gate` PASS；merge-driver 本地合并 DONE（merge OK，quick-check 2 闸 OK，merge token 串行化走完）。rebase 期间工作树未提交簿记被 fail-closed 拦一轮，commit `fc75c7ee→67ee0e3f` 后放行。
- **收口状态**：board K1 = **merged**（merge order 50）；`delivery/taskpackages/INDEX.md` dev 段 K1 = closed（全量重建收敛；`--upsert` 子命令对本包撞 naming 检查误报，全量重建绕开）；P1→P5/P2→P3→P4 链下一包 = **P5 `261022-m5-n2a-schedule-mechanical-injection`**（mo51，dependsOn K1 已满足）。
- **停等位：`awaiting-human:live-deploy`**——live 观测项移交 human 部署轮：① K1-E7 复测单轮 prompt_tokens ≤11,000（基线 22,116）+ cache 命中覆盖稳定前缀 + `openclaw` 工具审计 = 4 项、57KB schema 消失；② K1-E8 live 核实 `workspace-kidpal/SOUL.md`/`USER.md` 存在则清空/瘦身、不存在记 moot；③ **AGENTS.md 走 deploy.sh 整批铺放、不得单独铺放**（仓内镜像已反转，单独铺 = 护栏真空）；④ 部署后 verify-deploy.sh 对 AGENTS.md 的 md5 漂移报属预期已知窗口不判红。
- **移交下一包的实现面事实**：动态内容源 = `kidpal-agent-prompt.txt`（`{{schedule_summary}}` 占位），装配壳 = `openclaw-agents/kidpal-dynamic-context.v1.txt`；v11 在 provider/overlay 的「冻结终点版/data 存档」声明面刻意保留（test_char_meaning_merge 守卫仍在解析）——两注记均已落 P5 plan.md 跨包事实节。

## 2026-10-23 · K1 ECS 部署轮（human 授权主线程执行，两轮收口）

- **部署序**：PR #18/#19/#20 三次 push（K1 实现 + SKILL.md 热修回流 + manifest 补登）；`deploy.sh --first-run` 两轮（预检按 10-14 旧基线拦对账铺放，`--first-run` 跳预检、铺后自检须绿；全量快照 `/opt/kidpal/deploy-backups/20261023-124026`）。**终态 drift_count=0，DEPLOY OK @ 462d0cfe**。
- **部署实证缺口两个（已修）**：① `kidpal-reminder-semantic/SKILL.md` live 热修未回流（10-21 三条陷阱实证）→ 原样回流仓（88e8bdb3）；② **apply-xiaozhi-overlay.sh 自身不在 manifest**（ECS 停旧版致渲染链走旧布局：装配壳缺失、prompt 块为旧 v11 内容、内容源被旧脚本回写）+ 新脚本 `$HERE` 消费位无输入铺放条目 → manifest 补三条（脚本自身 + 内容源/装配壳输入副本，fabc6e4c；输入行 restart:engine 保证同轮触发渲染与引擎重启）。教训进 pod-retro 语境：K1 离线验收 `$HERE`=repo 布局成立、ECS `$HERE` 布局不成立，渲染脚本的输入面必须在 manifest 成对登记。
- **openclaw 运行态补丁**：`apply_agent_tools.py` APPLIED（allow=[read,write,exec,web_search]，备份 `openclaw.json.bak-kidpal-tools-20261023T044104`；复跑 SKIP 幂等 ✓）——注意 ECS 默认 python3=3.6 需 `/usr/bin/python3.11`（SKILL.md 热修同款坑）。
- **K1-E8 执行**：`workspace-kidpal/SOUL.md`(1518B)/`USER.md`(871B) 在场 → 备份 `/opt/kidpal/deploy-backups/20261023-k1-soul-user/` 后瘦身为指针壳（228B/224B）。
- **live 核验全绿**：engine boot 干净（ASR/组件初始化成功）；设备 12:40:44 重连，`kidpal display-strip patch active` 标记行在场；**`快速初始化组件: prompt成功 <context>`** = 引擎装配壳 + 动态块生效（v11 注入退役）；`.config.yaml` 锚集 本回合时间/课表摘要 命中；`prompt_template` → 装配壳路径；front/openclaw-gateway active；tools allow 四项读回一致。
- **K1-E7 余项（待语音回合）**：真机语音对话单轮 prompt_tokens ≤11,000 + cache 命中——设备在连但未开嗓，等 human 安排一轮回读数。

## 2026-10-23 · K1-E7 live 实测达标——P1 全 exitCriteria 闭合（planner）

- **观测回合**：human 让设备问「今天西安天气怎么样」（12:44:57，session 5cbd765f）。链路全通：ASR → kidpal agent 调 `web_search`（四项收窄工具真实工作）→ 真实数据播报（晴间多云 9-17℃，有查询支撑、非编造——底线不变量行为级验证）。
- **token 实测**（openclaw transcript usage）：首轮 input 7,761 / cacheRead 0（新会话冷启动，≤11,000 目标 ✓，基线 22,116 → -65%）；二轮 input 3,949 + cacheRead 7,808 = 11,757（含 web_search 结果 ~3k 回合事实）——**cache hit 66% 覆盖稳定前缀（基线 32%，翻倍达成）**，每轮真成本（未缓存）14,948 → 3,949（**-74%**）。
- **P1 收口**：K1-E1..E8 全部闭合（E7 实测达标、E8 已执行）。board merged / INDEX closed 不变；部署缺口两修复（SKILL 回流 + manifest 三补登）随 PR #19/#20 在 origin/main。
- **下一包** = P5 `261022-m5-n2a-schedule-mechanical-injection`（mo51；消费本包动态块 `{{schedule_summary}}` 占位）。

## 2026-10-23 · P5（N2a 课表机械注入）launch + 冻结相位起跑（planner，K1 同会话续跑）

- **launch 面**：human 指示起包；board `running`（mo51）；current/ 投影切 P5；`brief-inputs.mjs` 产单（0 warnings / 11 advisories）；启动卡落盘（基线锚 = K1 后 268 passed；T5 + 契约 §1.5 为架构权威；通道形态若需改 front 侧文件而 changeManifest 未含 → 停报扩单）。
- **S-F1.3 权威通读**（1e 硬前置）：AC1 共享问答框口径 / AC4 备注参与答复——本包锚 AC1（注入使课表回合零工具调用也答对）；补充规则「备注列参与语音答复」落 K5-E3 受控集的备注断言。
- **loop 进度**：acceptance-author 冻结相位已派（K5-E1..E6 冻结 + 红基线回填 + 通道形态现状排查——front_app.py 不在 changeManifest，是否需要扩单由排查结论定）。

## 2026-10-23 · P5 冻结收口 + 扩单一项 + builder 起跑（planner）

- **冻结完成**：红基线 = 冻结前 268 全绿无先存红；冻结后 270 passed / 8 failed（全设计态红，成因单一：派生接缝 `build_schedule_summary` 不在世 + 接线面未落）+ 2 must-stay-green；零 error。变异自检在案（窗口越界 / 内容抽空分别新爆 6/7 红）。新验收件 = `test_261022_schedule_injection.acceptance.py`（10 断言，K5-E1..E6）。
- **冻结契约定形**：派生接缝 = `front_app.py` 模块级纯函数 `build_schedule_summary(model, today_iso)`；内部通道帧 token = `kidpal_schedule_summary`（kidpal_speak 同型先例）；填充接缝 = connection.py 内 `{{schedule_summary}}` 替换、引擎零解析；定稿窗口 = 3 日历日 / ≤2048 字节；**注入内容含学校节次名 + 备注列逐字**（TECH-261018 编造证据恰是学校课与带物）。
- **扩单一项（planner 决定）**：`server/gateway/front/front_app.py` 入 changeManifest——T5 候选甲通道原点必在 front 侧派生，manifest 内自足落法只剩 connection.py 自解析 MD = T5 已否决 + 违反契约 §1.5。launch-card 预设停等判据命中，扩单后放行 builder。
- **簿记**：dispatch-stamp ×2（补实测值）+ over-scan ×1；taskpackage.json 回填（acceptance 6 条目 + acceptanceTestsFile + redBaselineResult + 扩单）；brief 重生成（refs 改动）；current/ 投影刷新；required check 零错误。
- **builder 已派**（例行形态默认档）：8 红转绿目标 = acceptance 278 passed。

## 2026-10-23 · P5 builder 全绿 + verifier scoped 绿 + 进 integrator（planner）

- **builder 实现（未 commit，改动 3 件全在 changeManifest 内）**：`front_app.py` 新增 `build_schedule_summary(model, today_iso)` 纯函数（只调 `items_for_date` 单源符号、学校节次+备注从单源模型行回查、窗口 3 日历日/≤2048 字节整日粒度截断）+ 会话建立时经 `_send_engine_leg_frames` 发 `kidpal_schedule_summary` 帧；`connection.py` 占位填充单收口落 `change_system_prompt`（三时序安全：帧先到/后到/二次到达均正确，缺席填「（本次会话未提供）」不编造）+ 启动标记 `kidpal schedule-summary patch active`；manifest 仅补 note 标记载行。**schedule.py 零改动**；`kidpal-agent-prompt.txt`/装配壳零改动；m3k1/m3k3 冻结件零触碰。
- **验证**：acceptance **278 passed / 4 deselected / 33 subtests**（逐字达标）、unit 115 passed、契约零 diff。分支/边界由一次性探针覆盖（未持久化——unit 层按 K1 先例以既有套件零新增红承载，integrator docs-delta 诚实申报）。
- **P1 遗留观察项（builder 遗留②，跨包）**：装配壳 jinja2 单遍渲染下 `{{today_date}}` 等日期/天气占位可能字面进 live prompt（`{{schedule_summary}}` 本包已填不受影响）——K5-E4 live 轮顺带实证，若确认归 P1 收尾小批（候选落点 connection.py `change_system_prompt` 同缝），本包不扩。
- **verifier**：scoped r1（invocation `86204f35`）`ok:true`、FS-EVIDENCE-2 过；final r2 由 integrator 携 scope-file 跑（invocation `becb85f0`）。FS-EVIDENCE-1 过（3 件改动全在 manifest 面）；dispatch-stamp ×2 + over-scan ×1 落账。

## 2026-10-23 · P5 integrator 收口（未 commit→commit，未合并）

- **final bearing r2 绿**（invocation `becb85f0-afdb-4d4d-a281-a40b99fb0325`，evidence r2.json，fact ok:true，10 闸全绿）：acceptance 圈定跑 160 passed / 5 subtests（scope 清单 10 件恰合）+ unit 220 passed / 5 subtests + firmware 真编译绿；verifier-evidence-check exit 0。scoped r1（`86204f35`）此前已绿。
- **范围圈定**：detect_changes（C-AI-KidPal-pod-m2，base=main，merge_base fdd643b3，impacted_total=66）+ impactedTests 4 件种子 + 共享 seam 4 件合成 test-scope 清单落盘 `test-scope-final.txt`（正常圈定、无降级）；路径一行已记 review-packet。
- **制品**：docs-delta.md（两声明注记：P1 遗留占位观察 + unit 层口径）+ review-packet.md（findings 仅 2 NIT judgement-call，无 BLOCKING/SHOULD）+ verdict.json / verification.json 晋升 + closeout-check --update-index 绿。
- **TECH-261018 结项（K5-E5）**：status closed + closedBy = 本包 + 结项记 append；debt-render 跑过、归位 `docs/debt/tech/_archive/2026/`。
- **停等位**：`awaiting-human:live-deploy`——K5-E4 live 段（真机 ≥20 轮零工具调用零编造）挂 human 部署轮；connection.py engine-face 重启 = 设备断连重连（K1 同款）；manifest note 三条生效标记行核验锚。

## 2026-10-23 · P5 supervisor 闸 ESCALATE → 人批 → 合并 DONE（planner）

- **supervisor 机械闸 = ESCALATE（与 K1 同形）**：diff 启发式（all-mock: test-files-no-real-db/event-assertion）把装配/声明面上浮 high，声明的 medium 向上取效 → 人批放行。provenance v2 全过（gate-check exit 0）；board 置 blocked → merge-driver approvalRefUnlock 消解。
- **人批 → 合并**：human-decision 凭据 `5f792801`（actor=human 一次到位，K1 教训已吸收）；merge-driver 本地合并 **DONE**（quick-check 2 闸 OK；Step 0 治理面收口自动 commit 了在途 pod-events）。board = **merged**（mo51）；INDEX dev 段 P5 = closed（全量重建收敛）。
- **M5 五包列车进度**：P1 ✓（merged + 部署实测达标）→ **P5 ✓（merged，待部署）** → P2/K2b（mo52）→ P3/K3（mo53）→ P4/K4（mo54）。本地 main 领先 origin/main（P5 合并 + K1 记账数 commit），push 归 human。

## 2026-10-23 · P5 部署 + live 实测全绿——P5 完全收口（planner）

- **部署**：PR #21（release/261023-5）push 后 `deploy.sh` **常规闸直接过**（预检 drift 0——K1 manifest 补登后对账稳态恢复，无需 --first-run）；铺 front_app.py（front 重启）+ connection.py（引擎重启）；DEPLOY OK @ 2d338dd1，快照 `20261023-134048`。
- **live 实测（human 持板 4 轮 + transcript 机验）**：
  - 三 patch 标记行全在场（display-strip / stop-truncation / **schedule-summary** 新标记）；
  - **窗口内零工具调用**：「明天有什么课」5 秒直答（周六两节课：新东方英语 8 点 / 街舞 17 点，含地点与提前 15 分钟——注入块事实，transcript 无 toolResult）；「大后天」= 10月26日星期一在窗口外，模型**正确转 read 文件**（窗口外行为 = 读文件不编造，K5-E3 live 证）；
  - 「哪天有美术课」跨窗口泛问 → read 工具查全表（周三第五节/周五第三节）诚实回答；天气混合轮 web 工具正常且**顺带交叉引用了课表**（「早上八点上英语课记得穿外套」）——注入无污染反成加分；
  - **cache 实测**：cacheRead 6,144→9,600 递增（含课表摘要的稳定前缀全命中），每轮 input 仅 341-2,188；
  - transcript 全量 `{{` 零命中——P1 遗留占位（today_date 等）**无行为级泄漏**（回答日期全部正确），降级为外观级清理候选、不另起批。
- **P5 = 全 exitCriteria 闭合**（E4 host 21 轮冻结断言 + live 抽样 4 轮全绿）。M5 列车：P1 ✓ P5 ✓ → 下包 **P2/K2b 持久会话**（mo52）。

## 2026-10-23 · P2（K2b 持久会话）launch + 冻结相位起跑（planner，K1/P5 同会话续跑）

- **launch 面**：human 指示起包；board `running`（mo52）；current/ 投影切 K2b（stale P5 verdict 移除）；`brief-inputs.mjs` 产单（0 warnings / 12 advisories——「TECH-261022 引用腐坏」经核实为裸 token 形态探针误报，`docs/debt/tech/` 下两件 debt 文件均在场）；启动卡落盘（纪律红线四条 / bind-mount 人工生效步 / riskTier=high → ESCALATE 人批为预期路径）。
- **架构权威**：arch T2 + ADR-015 双历史单一权威 + 契约 §四 :287 定案；基线锚 = acceptance 278 passed（P5 后本树实测）。
- **loop 进度**：acceptance-author 冻结相位已派（K2-E1..E5 冻结 + K2-E6 live 项零自动断言申报 + 红基线实跑回填 + taskpackage.json 回填）。

## 2026-10-23 · P2 冻结收口 + builder 起跑（planner）

- **冻结完成**：红基线 = 冻结前 278 passed / 4 deselected / 33 subtests（P5 后锚逐字命中、无偏离）；冻结后 **281 passed / 11 failed**（全设计态红，三源同因：openai.py 补丁未建 4 / connection.py 接线未落 5 / compose+manifest 登记 2）+ must-stay-green 3 条冻结时点即绿；零 error。新验收件 = `server/acceptance/test_261022_persistent_session.acceptance.py`（14 断言，K2-E1..E6；connection.py/openai.py 不可离线 import，走 AST 抽取 + 受限 exec 行为驱动）。变异自检 9 项全抓（双写禁区 / 切片丢史 / 丢 user 注入 / max_tokens 禁带 / marker 门控），自检纠出 harness 两缺陷（exec 命名空间回传 / E4 fixture RAM 历史）。
- **判法定形（acceptance-author，planner 追认）**：connection.py 模块级纯函数 `_kidpal_turn_messages(assembled, actual_start, keep_tail_count)` + provider 探针 `_kidpal_provider_supports_user(llm)`（反射失败 False 不抛）；marker 字面 `kidpal persistent-session patch active` 须探针门控（openai.py bind-mount 丢失时 stock provider 静默吞 user kwargs，无门控 marker = 假绿报警锚）；openai.py 两腿命名参数 `user`（缺省 None）、零 max_tokens（契约 §四 :288 禁带）。
- **簿记**：dispatch-stamp 落账（189k tokens / 66 tool-uses / 23.7min）；over-scan friction 1 笔（同族验收先例两件 + 参考树 05 openai.py/dialogue.py 源码——低风险同向消费）；taskpackage.json 回填（acceptance 6 条目 + acceptanceTestsFile + redBaselineResult 终态 + verify-deploy.sh 零 diff 预期注记）；brief 重生成（refs 改动）；required check 零错误零 warning；current/ 投影刷新。
- **builder 已派**：11 设计态红转绿目标 = acceptance 281 passed / 0 failed。

## 2026-10-23 · P2 builder 全绿 + verifier scoped r1 全闸绿 + 进 integrator（planner）

- **builder 实现（未 commit，4 件改动全在 changeManifest 内）**：`engine-patch/openai.py` 新增（参考树 05 stock 基线整文件复制 + keyword-only `user=None` 两腿 / `if user:` 注入 / 零 max_tokens 语义保持 / thinking 钩子原样）；`connection.py` 切片接线（`_kidpal_turn_messages` 纯函数 + `_kidpal_provider_supports_user` 探针 + depth==0 记 turn_start + 两发送腿内联切片携 `user=self.device_id` + 探针门控第四条 marker，探针失败打 error 不打 marker——假绿锚防护；`dialogue.put` 记账照旧；P5 schedule-summary 段与既有三 marker 零回退）；compose 新增 openai.py bind-mount 行（注释含 compose up -d 人工生效步）；manifest 新资产条目（md5/restart=engine/note 含人工生效步）+ connection.py 条目 marker 清单补第四条。
- **验证实测**：acceptance **292 passed / 0 failed / 4 deselected / 33 subtests**（= 278 既有 + 冻结件 14 全绿）；unit 115 passed 零新增红；契约零 diff；verify-deploy.sh 零改动（预期内，如实申报）。builder 另以真实 Dialogue + 抽取切片函数做四场景离线仿真旁证（未落文件、不计判据）。
- **形态申报**：① 判法目标数 281 是冻结时点值，11 红转绿后实数 292（判据全达成）；② unit 专用补件因 manifest 边界未做（清单外停手，行为级证据由冻结件 ET 断言承载）；③ `_kidpal_prefix_count` few-shot 补位假设 minimal: 注记（nointent 部署面该段为空）。
- **verifier scoped r1**（invocation `7322233d`，round 1）：`ok:true`、factOk true、8 闸全 PASS（taskpackage-required / change-manifest / firmware-build / contract-lint / acceptance-coverage / mutation-check / docs-sync / security）。verifier-evidence-check 过。over-scan friction 1 笔落账（builder 超读申报 5 行）。board 置 `verifier-green`。
- **integrator 已派**（final r2 由其携 scope-file 跑，full bearing 模式）。

## 2026-10-23 · P2 integrator 收口（final r2 全绿 + 制品落盘 + commit 冻结 diff）

- **final bearing round 2**（invocation `2b7d9e4a-5c31-4f8a-9e62-d01c4471ab55`，evidence `verifier-evidence/rounds/r2.json`，fact `ok:true`，observedGateExit 0，**10 闸全绿**）；verifier-evidence-check 过（exit 0 / factOk true）。acceptance 闸按 scope-file 圈定 = 89 passed / 4 subtests（7 件恰合清单）；unit 同清单求交 89 passed。
- **范围圈定**：test-scope 清单落 `delivery/taskpackages/261022-m5-k2b-persistent-session/test-scope-final.txt`（acceptanceTestsFile 1 + 种子 3 pytest + 共享 seam 2〔P5 接线守卫 / K1 承载不变式〕+ 安全余量 2〔R9 工具 / 模型名漂移〕；detect_changes impacted_total=7 全为 builtins/usage 边噪声，正常圈定无降级）。
- **制品**：review-packet.md（findings 2 NIT judgement-call，无 BLOCKING/SHOULD；K2-E6 live 项挂 human 部署轮）+ docs-delta.md（四条声明性注记）+ verdict.json/verification.json 晋升 + closeout-check 绿（--update-index inserted，INDEX 收敛）。
- **commit**：feat(m5-k2b) 冻结 diff 收口（实现 4 件 + 冻结验收件 + 簿记面），本地 `dev/pod-m2`、不 push、不合并；待 supervisor 闸（riskTier=high → ESCALATE 人批为预期路径）。

## 2026-10-23 · P2 supervisor 闸 ESCALATE → 停人类合并门（planner）

- **supervisor 机械闸 = ESCALATE（预期路径，launch-card 钉死）**：riskTier=high（`all-mock:test-files-no-real-db/event-assertion` 启发式 + adjudicate critical/high）；provenance v2 全过（`supervisor-gate-check` exit 0）；evidenceComplete、轮 2。verdict 落 `supervisor-verdict.json`；board 置 `blocked`。
- **收尾簿记**：integrator dispatch-stamp ×2（0 值条 + 实测修正条）+ over-scan 落账；pod-retro.md 落（closeout advisory Q5 消）。
- **待 human 裁**：合并放行（人批 → pod-events `human-decision` → `merge-driver --pod` 本地合并）或维持停等。**部署轮提前提醒（比 K1/P5 多一步）**：合并后 ① 新增 bind-mount 首次生效须人工 `docker compose up -d` 重建容器（deploy.sh 只 restart 不重建；容器重建 = 设备全断，需安排窗口）；② K2-E6 真机跨 WS 新会话回忆复证；③ 持久会话增长 / auto-compaction 成本只记观察（arch §8.1 风险 14）。

## 2026-10-23 · P2 人批 → 合并 DONE（planner 收口）

- **人批 → 合并**：human 会话内 AskUserQuestion 批准；human-decision 凭据 `596028f3`（actor=human 一次到位）；`pre-merge-escalation-gate` PASS；merge-driver 本地合并 **DONE**（escalation gate PASS → rebase OK → quick-check 2 闸 OK → merge OK，merge token 串行化走完）。首跑被未提交簿记 fail-closed 拦一轮（K1 同款），收尾簿记 commit `f0856754` 后放行。
- **收口状态**：board K2b = **merged**（mo52）；`delivery/taskpackages/INDEX.md` dev 段 = closed（行 98）。merge commit `a62321cf`；Step 5b 簿记落 main（`190b1a28`）。本地 main 领先 origin/main（P2 合并 + 簿记），push 归 human。
- **停等位：`awaiting-human:live-deploy`**——live 项移交 human 部署轮：① **先 `docker compose up -d` 重建容器**（新增 bind-mount 首次生效 = 唯一路径，deploy.sh 只 restart 不重建；容器重建 = 设备全断，需安排窗口）；② K2-E6 真机跨 WS 新会话问此前讲过的事实能答出（真机半）；③ 引擎日志见 `kidpal persistent-session patch active` 标记行（探针门控——若见 `INACTIVE` error 行 = bind-mount 未生效，即回查）；④ 持久会话增长 / auto-compaction 成本只记观察，不在本包定阈值。
- **M5 五包列车进度**：P1 ✓ → P5 ✓ → **P2 ✓（merged，待部署）** → P3/K3（mo53，dependsOn K2 已满足）→ P4/K4（mo54）。
- **部署核对锚（可机判）**：`docker compose config` 应见 `./engine-patch/openai.py:/opt/xiaozhi-esp32-server/core/providers/llm/openai/openai.py` 挂载；manifest md5 核验过 verify-deploy；两轮追问「我刚才说的第二件事是什么」跨新 WS 会话仍记得 = 持久会话生效。

## 2026-10-23 · P2 部署轮——机械锚全绿 + Edge TTS 403 事故热修（planner 主线程，human 授权）

- **部署收口**：`deploy.sh` 常规闸过（首跑 REFUSE 属 dry-run 把 clone HEAD 留在新批态的伪漂移——clone 拨回部署戳 2d338dd1 后 drift 0 放行，教训：dry-run 后跑真部署前把 clone 拨回上一部署戳）；DEPLOY OK @ 3cd909e6（快照 20261023-144516）；`docker compose up -d` 重建容器 → openai.py bind-mount 在场；**四 marker 全打**（含探针门控的 `kidpal persistent-session patch active`——能打出 = provider 探针实测过）；设备 14:46 重连，课表摘要入会话态 len=158。
- **Edge TTS 403 事故（真机首回合「卡思考页」）**：LLM 腿全通（回复内容正确且引用课表注入——P2/P5 均在工作）；卡死点 = TTS 每段 403（`speech.platform.bing.com` 拒 7.2.6 的 Sec-MS-GEC 参数，13:40–14:48 之间微软侧收紧）。判别链：时钟同步排除 → 容器 3/3 稳定 403 排除瞬时 → 本机同库 7.3.1 成功 → **升级 7.3.1 即愈**。
- **热修两步**：① 容器内 pip 升级 + 引擎重启（即时解除，14:55 四 marker 复现全绿）；② 耐久化载体 = `server/deploy/engine-patch/edge-tts-731/`（wheel 原样解包、与容器内逐字节同源）+ compose 两条 bind-mount 阴影 site-packages（`edge_tts` + dist-info）+ manifest 16 条 `restart: none` 登记——`docker compose up -d` 重建不回退。回流仓随本批 commit（K1 热修回流先例）。
- **debt 登记**：`docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md`（deferred——TTS 单点外部依赖余量：无可用性探针 / 备选 TTS 未接通〔box 上现有凭据无可直插路径，选型归 human〕/ carrier 不防下次版本淘汰）。
- **待办**：① K2-E6 两轮真机复证（TTS 解除后做——第 1 轮同会话记忆 + 第 2 轮跨 WS 断连重连后记忆）；② 热修 commit push 归 human → ECS deploy.sh 对账铺载体（挂载已手工在位，对账轮零设备断连）；③ 本地 main 与 origin 差 = 热修批。

## 2026-10-23 · P2 K2-E6 live 实测达标——P2 全 exitCriteria 闭合（planner）

- **真机轮（human 持板 + transcript 机验）**：事实轮（15:11:05「周六下午你和方可馨一块下楼去玩，这个约定我记住啦」）→ 孩子两轮**跨新 WS 会话**考记忆且两轮念错名字（15:11:32「方可欣是谁？」/ 15:12:24「方可清是谁？」）→ 设备两轮都纠正回「方可馨」并复述事实（同栋楼 + 周六同玩）——**跨 session 07fe22ae → 8ec360aa → face646d 三个 WS 会话记忆全保持**（含设备重连产生的新会话），TTS 全程 `语音生成成功 重试0次`。
- **OpenClaw 侧机证（node:sqlite 读 agent db）**：`session_windows` 表**恰一条**持久会话窗口，`session_key = agent:kidpal:openai-user:58:e6:c5:72:0c:bc`（device_id = 设备 MAC）——与冻结判定的键形逐字一致、单一窗口承载全部会话；旧行为（每请求 `openai:<randomUUID>`）下不可能出现跨会话保持。
- **三件机验结论**：① 请求携 `user=<device_id>` ✓（键形在场）；② 零历史重放 ✓（单窗口 + 冻结验收 E1/E2 结构断言承载）；③ 两轮 session 键一致 ✓（跨会话行为 + 单窗口双证）。**K2-E6 = 达标，P2 E1..E6 全闭合、完全收口**。
- **遗留账**：热修批 `e52e55d1`（edge-tts 载体）+ `aca6c957`（记账）在 `dev/pod-m2` 未进 main——push 归 human，push 后 ECS `deploy.sh` 对账铺载体（消每日 drift timer 的 compose 漂移报，零设备断连）。M5 列车：P1 ✓ P5 ✓ P2 ✓ → 下包 **P3/K3**（mo53）。

## 2026-10-23 · P3（K3 Honcho 记忆生产化）launch + 冻结相位收口（planner，K1/P5/P2 同会话续跑）

- **launch 面**：human 指示起包；board `running`（mo53）；current/ 投影切 K3（stale K2b verdict 移除）；`brief-inputs.mjs` 产单（0 warnings / 14 advisories——NFR-*/TECH-* 裸 token 误报同 P2 先例）；启动卡落盘（纪律红线八条 / A4 backfill 禁区 / openclaw.json 双声明式 patch 顺序 / riskTier=high → ESCALATE 人批为预期路径）。
- **冻结相位（429 中断 + planner 代收口）**：acceptance-author 派发被 API 429（周配额，reset 10-26）拦腰——**两验收件 1741 行已完整落盘**（test_261022_honcho_memory 696 行 E1/E3/E4 面 + test_261022_memory_isolation 1046 行 E2/E5/E6 面，含头注 FROZEN OFFLINE CONTRACT 与 2 条 live 标记），仅收口回填未做。planner 接手回填：红基线实跑（既有套件剔除新件 = **292 passed / 0 failed / 4 deselected / 33 subtests，P2 后锚逐字命中**）；acceptance 七条目（K3-E1..E7）+ acceptanceTestsFile + redBaselineResult；Step 8b 核出 **AC2 回引缺口**（sourceRefs 声明 S-F5.1-AC2 而 acceptance 各条目零回引——其唯一承载 = K3-E7 live 轮正证）补正；required check 零 error 零 warning；brief 重生成 + 双投影刷新。17 设计态红六源归因：E1 栈面 8 / E6 patch 工作台 7 / E2 / E3 / E4 / E5 各 1；must-stay-green 4 条冻结时点即绿。
- **acceptance-author dispatch 记账**：terminal-status=interrupted 如实落账（429，非造假完成）。

## 2026-10-23 · K3 builder 一轮全绿 + verifier scoped r2 全绿（planner）

- **builder（opus 档，重头形态）**：17 设计态红全绿——acceptance **313 passed / 0 failed / 6 deselected / 33 subtests**（= 既有 292 零新增红 + 新件 21 条全绿）；unit 115 passed 零新增红。实现：`server/deploy/honcho/` 五件（五容器 compose 全端口显式 127.0.0.1 / honcho.env.example 凭据名字引用 1536 维 / apply-rollback-healthcheck 三脚本）+ `261022-openclaw-honcho-plugin/` 四件（declaration + apply 幂等-drift_guard exit3-时间戳备份 + rollback 同形制 261017/P1 + honcho-plugin.js 资格门 carrier 探针门控 marker）+ manifest 9 条登记 + AGENTS.md v12 单向追加（P1 六锚逐字保留）+ verify-deploy.sh Honcho 核验段（loopback 双核验 + 五容器健康门）。front_app.py 零触碰（E2 must-stay-green 现状即合规——P2 单源构造已封 user 旁路）。插曲自修：manifest note 含 `[` YAML 解析错牵连 9 既有红，改写后全量复跑确认。
- **口径差修正**：builder 指出 redBaselineResult「转绿目标 296」字面差（冻结时点 passed 计数 vs 红转绿后全量 313）——planner 修正式附算式。
- **verifier scoped r1**：8 闸 7 PASS + security 红——**taskpackage 拆包 Draft 态缺 securityEvidence 字段**（gateProfile 声明 security 但拆包模板无此字段占位，acceptance-author 回填范围亦未列）；planner 读 security-check.mjs 判据后回填安全证据面文本（loopback / 出网两条记账 / 凭据不入仓 / 资格门 / 删除备份 / 降级五面）即消，非实现缺陷。
- **verifier scoped r2**（invocation 3374c476）：`ok:true`、factOk true、8 闸全 PASS；verifier-evidence-check 过。board 置 `verifier-green`。
- **簿记**：builder/acceptance-author dispatch-stamp 落账 + over-scan friction 1 笔（builder 超读申报 5 行，低风险同向消费）。

## 2026-10-23 · K3 integrator 收口（final r3 十闸全绿 + 制品齐 + commit 冻结）

- **范围圈定**：detect_changes impacted_total=56（正常圈定无降级）；scope 清单落 `test-scope-final.txt`（11 测试文件：acceptanceTestsFile 两件 ∪ impactedTests 四件 ∪ 爆炸半径映射 ∪ 共享 seam 三件 ∪ 安全余量两件）。
- **final bearing round 3**（invocation e59ae7a3）：fact `ok:true`、**10 闸全 PASS**；scope 圈定口径 acceptance 140 passed / 6 deselected；全量口径 313 passed 与转绿目标逐字一致；verifier-evidence-check 过。
- **制品**：review-packet.md（BLOCKING 无 / SHOULD 无 / NIT×1——verify-deploy.sh honcho 段假设 docker compose v2，ECS 若仅 v1 该段恒判 DRIFT，部署轮顺手核）+ docs-delta.md（声明性注记四条）+ verdict/verification 投影（integrator 首轮漏晋升，advisory 补票轮补齐——补票后 commit amend）。closeout-check exit 0。
- **commit**：feat(m5-k3) 单 commit 收口（amend 后；30 files +3853/−153；rebase 后 hash = **5c43bdc8**，簿记 = 04d5592f），本地 dev/pod-m2、不 push、不合并。
- **簿记**：integrator dispatch-stamp ×2 + pod-retro.md 落盘（closeout advisory Q5 消）。

## 2026-10-23 · K3 supervisor 闸 ESCALATE → 停人类合并门（planner）

- **supervisor 机械闸 = ESCALATE（预期路径，launch-card 钉死）**：riskTier=high（security-axis-declared + adjudicate critical/high）；evidenceComplete、completedRounds 3；provenance v2 经 supervisor-gate-check 全过（exit 0）。verdict 落 `supervisor-verdict.json`；board 置 `blocked`；pod-events 落 agent-escalation（resolution=pending）。
- **待 human 裁：合并放行**（人批 → pod-events `human-decision` 凭据 → `merge-driver --pod 261022-m5-k3-honcho-memory-production --human-approval-ref <eventId>` 本地合并；人批不豁免 off-main/契约/provenance，闸照拦）。
- **停等位：`awaiting-human:merge-approval` + `awaiting-human:live-deploy`**——K3-E7 live 观测项（新 WS 新会话跨会话回忆对照 / seeded 负向探针 live 轮零命中 / marker 探针 DB+日志双证 / 2C/4G prep 税与内存读数复测回填 TECH-261022-openclaw-prep-tax-memory-pressure / arch §6.7 抽取策略实测成形〔回填走 /arch-change〕）。**部署轮注意（比 K2b 多两步）**：① `/opt/honcho/.env` 先填真实凭据（模板 honcho.env.example）；② ECS /opt/honcho 已有在跑探针栈——铺放前先 diff 线上 compose 与本仓声明（manifest md5 核验会把差异显式化为 drift，属预期报警路径）；③ verify-deploy.sh honcho 段假设 docker compose v2 在位（NIT）；④ plugin patch apply 须在 P1 已应用态之后顺序跑。
- **M5 五包列车进度**：P1 ✓ → P5 ✓ → P2 ✓ → **P3/K3 全绿待人批合并（mo53）** → P4/K4（mo54）。
- **advisory 转交**：loop-retro 触发阈值已到（22 pending + 8 waiting = 30 ≥ 3），发起归主线程（run /loop-retro）。

## 2026-10-23 · K3 人批 → 合并 DONE（planner 收口）

- **人批 → 合并**：human 主会话 AskUserQuestion 批准；human-decision 凭据 `cf2b968c`（actor=human 五要素一次到位）；merge-driver **DONE**（approval-ref 五要素核验 OK → escalation gate PASS → rebase OK → quick-check 2 闸 OK → merge OK，merge token 串行化走完）。merge commit `e55f94ea`（human-approval-ref 在案）；Step 5b 簿记落 main（`933482b5`）。
- **收口状态**：board K3 = **merged**（mo53）；`delivery/taskpackages/INDEX.md` dev 段 = closed（行 99；旧行 open 保留，K2b 同款 append 纪律）。本地 main 领先 origin/main（K3 合并 + 簿记 + P2 热修批），push 归 human。
- **停等位：`awaiting-human:live-deploy`**——K3-E7 live 项移交 human 部署轮：① `/opt/honcho/.env` 先填真实凭据（模板 `server/deploy/honcho/honcho.env.example`：DASHSCOPE_API_KEY / DEEPSEEK_API_KEY / POSTGRES_PASSWORD，零内联入仓）；② ECS `/opt/honcho` 已有在跑探针栈——铺放前先 diff 线上 compose 与本仓声明（manifest md5 核验把差异显式化为 drift，属预期报警路径，K2b dry-run 伪漂移教训同理：先把 clone 拨回部署戳再跑真部署）；③ verify-deploy.sh honcho 段假设 docker compose v2 在位（NIT，首次跑核一下，仅 v1 随部署轮顺手改）；④ `261022-openclaw-honcho-plugin` patch apply 须在 P1 tools allowlist 已应用态之后顺序跑（drift_guard 现状锚 = P1 已应用态，先 K3 后 P1 会 exit 3 零写）。
- **K3-E7 live 核对锚（可机判）**：新 WS 新会话问「我最喜欢的颜色 / 我的小狗叫什么」答对（全新 user id 对照答不出）= 跨会话回忆生效；front 引导/整理回合后 Honcho DB 与日志 marker 零命中 = 资格门隔离生效；seeded 负向套问（家长姓名/电话/家庭安排）画像与答复零命中 = v12 隐私边界生效；prep 税/内存读数前后对照回填 TECH-261022-openclaw-prep-tax-memory-pressure。
- **M5 五包列车进度**：P1 ✓ → P5 ✓ → P2 ✓ → **P3 ✓（merged，待部署）** → P4/K4（mo54，dependsOn K3 已满足，可起）。
- **advisory 转交**：loop-retro 阈值已到（30 ≥ 3），发起归主线程。

## 2026-10-23 · K4 wire 修复轮复收口——final r6 全绿 + commit 冻结（integrator）

- **实锤与修法**：初轮收口（commit `fe89b6fa`，final r4 全绿；supervisor 闸 ESCALATE 停人类门 `44ed1db1`）后，主线程对照审查在 ECS `/opt/honcho` 现读实锤 builder 首轮 REST 适配 wire 形态错误（/v2 + 缺 workspace 上下文，pod-events friction `157cc490`）。builder 按 upstream main@7478be29 源码对读修复：`/v3` + workspace 作用域端点族、消息批量 ≤100 分块、POST /list 分页（size ≤100）、RESOURCE_NAME_PATTERN 适配的 `kidpal-bf-<base64url>` wire 名编码、Bearer 凭据 `HONCHO_JWT` 环境变量名字引用；acceptance-author 冻结件缺口申报收敛（tighten-only，断言零改动）。
- **验证**：scoped r5（invocation `baf02b5c`）8 闸绿；**final r6**（invocation `7c3e9a1f`）10 闸全绿、fact `ok:true`（scope 圈定口径：acceptance 52 passed / 3 deselected；unit 78 passed / 3 subtests，单测扩容 68→78 RestWireCase 十项 wire 形状断言）；verifier-evidence-check exit 0 / factOk true。test-scope 清单落 `test-scope-final-r6.txt`（per-Pod 索引 detect_changes 正常圈定，impacted_total=0，清单件数与 r4 相同）。
- **制品**：verdict.json（r6 fact 晋升）+ verification.json（finalScopedRun r6、priorRounds r1..r5）+ review-packet.md §13 wire 修复轮节（未覆盖面申报同步刷新：REST wire 形状从「未定形首验点」改为「host 面已落定，剩 metadata 可达性等四项 live 对账」）。commit 待落（本节随 commit 入册）。
- **停等位不变**：`awaiting-human:live-deploy`——K4-E6 live structural 项 + 收敛后四项 live 对账（metadata 可达性 / 真语料格式 / observations 异步增量 / 回滚逐 session 量预测）挂 human 部署轮。

## 2026-10-23 · K4 合并收口——human 人批 → merge-driver DONE(planner)

- **人批**：coordinator 转达 human 主会话既定指令「那就正常等吧,改完你再看一下 就走合并」+ 主线程对照审查通过(端点逐字对齐 /opt/honcho/src 含 workspace 作用域 / 请求体形状对 schemas / 全量 acceptance 333 passed 主线程独立实跑 / 语义零回退 + JWT 缺省容忍 USE_AUTH=false 确认)→ 审查通过即合并授权生效。pod-events human-decision 凭据 `3ad7e842`(actor=human,payload.decision="approve-escalated-merge",五要素一次到位)。
- **合并**：merge-driver **DONE**(approval-ref 核验 OK → escalation gate PASS → rebase OK → quick-check 2 闸 OK → merge OK,merge token 串行化走完)。merge commit `fe5d524c`(human-approval-ref 在案);Step 5b 簿记落 main(`911cb5dc`)。
- **收口状态**：board K4 = **merged**(mo54,M5 列车 P1/P5/P2/P3/P4 五包全 merged);INDEX dev 段重建投影;本地 main 领先 origin/main,push 归 human。
- **停等位：`awaiting-human:live-deploy`**——K4-E6 live 运维项挂 human 部署轮:ECS 全量 backfill + 计数报告过目 + 幂等二次跑零增量 + 清库回滚演练 + 画像抽查;四项 live 对账点(metadata 可达性 / 真语料格式 / DELETE 202 异步窗差 / conclusions 派生等待窗)。HONCHO_JWT 环境变量按 USE_AUTH 现状决定注入(现 ECS 未设 = false 形态,可不注入,工具容忍缺省)。
- **M5 五包列车进度**:P1 ✓ → P5 ✓ → P2 ✓ → P3 ✓ → **P4/K4 ✓(merged,待 live 部署)**;真机轮归 P5 收口轮(「王一诺」类旧事抽问)。
- **advisory 转交**：loop-retro 阈值已到(32 ≥ 3),发起归主线程。

## 2026-10-24 · K4b corpus 解析器 v2 收口——final r2 全绿 + commit 冻结（integrator）

- **包**：`261024-m5-k4b-corpus-parser-v2`（Lite / riskTier=high，mergeOrder 55，dependsOn K4 已满足）——K4 live 实证归因 bug 的修复轮：解析器 v2（逐行双层识别 + 续行归组 + 内嵌 turn 拆分 + created_at 回填 04:00 UTC 口径 + toolResult 路由 + 报告 additive 扩展）+ rollback `--source-kind` 选择性删除 + honcho.env.example 两键（K4B-E1..E6；技术方案权威 = k4-attribution-fix-review-20261024 §2.1，human D1-D5 五项裁决）。K4 HOLD 期 fixer 未 commit 补丁按 review §1.5 裁 KEEP 为基底，一并入本 commit。
- **验证**：scoped r1（invocation `f81ac003`）8 闸绿（lite firmware-build 后置）；**final r2**（invocation `9ceb48f1`）10 闸全绿、fact `ok:true`；verifier-evidence-check exit 0 / factOk true。test-scope 清单落 `delivery/taskpackages/261024-m5-k4b-corpus-parser-v2/test-scope-final-r2.txt`（5 文件，与 changeManifest 恰同）。全量口径 340 passed / 7 deselected / 33 subtests 零回退；A3/A4 真语料快照审计（21 文件 sha256 冻结）本机实跑零 skip——冻结锚 1652 行 → 1007 组 → 2879 段（user 1580 / assistant 1299）、wrapper 350、指纹全唯一、unparsed=0，与 review §4 判据逐项一致。
- **制品**：docs-delta.md（零 diff 声明：`git status docs/` 空，修复轮零 spec/契约面 diff）+ review-packet.md（demo 对账行 Gate A1-A4 逐项 + 未覆盖面申报 + live 运维命令单 + findings 2 NIT）+ verdict.json（r2 fact 晋升投影）+ verification.json（advisory）落包目录。debt 登记一处：`docs/debt/tech/TECH-261022-device-memory-prompt-overhaul.md` append「transcript 影子导出器重建（D2 裁不重灌）」条（三缺陷 + 重建前置件 + 形状漂移承载）。
- **停等位**：live 运维段（Phase 1.5-4：Gate B 试灌读回 / Gate C 硬删完成 / Gate D 派生后验）零 host 断言，归主线程经 human 授权（D5 低峰窗口）；命令单在 review-packet §4。合并门后续：supervisor-verdict-gate（planner 跑）→ pre-merge-escalation-gate → merge-driver --pod。

## 2026-10-24 · K4b 合并收口——human 人批 → merge-driver DONE(planner)

- **人批**:human AskUserQuestion 答复「批准合并」(2026-10-24);批准语境含 live 运维段授权主线程按 architect 命令单走、异常即停回报。pod-events human-decision 凭据 `85d4122d`(actor=human,五要素一次到位)。
- **合并**:merge-driver DONE(escalation gate PASS → rebase OK → quick-check 2 闸 OK → merge OK)。merge commit `ea89f427`(human-approval-ref 在案);Step 5b 簿记落 main(`79777341`);board=merged(mergeOrder 55)。
- **live 运维段(Phase 1.5-4)**:命令单 = `delivery/taskpackages/261024-m5-k4b-corpus-parser-v2/review-packet.md` §4 末;Gate B/C/D 判据按 review §4;D2 裁两批次均回滚、transcript 不重灌(debt:TECH-261022 影子导出器重建条)。
- **advisory 转交**:loop-retro 阈值已到(34 ≥ 3),发起归主线程。

## 2026-10-24 · 记忆回忆回合启用（261024-memory-recall-tool-enable）收口——final r2 全绿 + commit 冻结（integrator）

- **包**：`261024-memory-recall-tool-enable`（Lite / riskTier=high，mergeOrder 56，dependsOn K4b 已满足，gateProfile security）——human 四裁决之 P0 落地：`tools.allow` 四项→恰五项（放行 `honcho_search_conclusions`，不放 `honcho_search_messages`）+ 声明 drift_guard 扩「升级基准」（同时接受新机 unset 与 live 四项覆写，目标态五项由幂等分支承载）+ apply 双形态（直写语义零回退 + `--gen-patch` 走 `openclaw config patch` 写入口）+ AGENTS.md 新增「记忆回忆回合」行与记忆节检索澄清（记忆节原句「不调用任何工具去记」逐字保留）+ 冻结验收件 K1-E4 显式换代、新增 K1-E4-B 三条。技术权威 = `delivery/review/261022-arch-review-device-memory-prompt-overhaul/k4-recall-architecture-20261024.md` §B 选项 3。
- **验证**：scoped r1（invocation `cf638afa`）8 闸绿（lite firmware-build 后置）；**final r2**（invocation `4573a4d9`）10 闸全绿、fact `ok:true`、`observedGateExit=0`；verifier-evidence-check exit 0 / factOk true（integrator 复跑）。test-scope 清单落 `delivery/taskpackages/261024-memory-recall-tool-enable/test-scope-final-r2.txt`（四文件 = 实际 diff 四件；manifest 第五件 rollback 零 diff 不入 scope）。全量口径 integrator 独立复跑 = **346 passed / 7 deselected / 33 subtests**（冻结时点七条设计态红全转绿、339 既有断言零回退）。
- **范围圈定**：per-Pod 图索引正常圈定（project `C-AI-KidPal-pod-m2`，base main，merge_base `3ffd095d`）：changed_files 12 / seed_symbols 40 / **impacted_total=2**，两条都在改动验收件自身方法内，production 零调用方。gen-patch 产物独立实跑：展平恰一个叶键、五项含 `honcho_search_conclusions`、零 config 读写。
- **制品**：`docs-delta.md`（零 diff 声明：`git status docs/` 与 `firmware/` 均空）+ `review-packet.md`（demo 对账行 / 未覆盖面申报 / live 命令单 / findings 4 NIT-FYI / 五轴 / 残余风险）+ `verdict.json`（r2 fact 逐字晋升）+ `verification.json`（advisory 投影）落包目录。closeout-check exit 0。
- **停等位**：`awaiting-human:live-deploy`——live 四项（patch --dry-run 接受产物 / openclaw.json 四项态实升级 / 真机「王一诺是谁」答 9/30 事实 / 日志 `honcho_search_conclusions` 工具调用）归 human 部署轮，命令单在 review-packet §5；部署轮顺序约束：若还需重跑 `261022-openclaw-honcho-plugin` apply，必须在本包升级之前（其 drift 锚四项，五项态重跑 exit 3 零写）。
- **跨包陈旧基线（本包不改，留根）**：`261022-openclaw-honcho-plugin` 声明 drift 四项（被 memory_isolation 冻结件逐字钉死）+ `manifest.yaml` 251/313/317 行与 `apply_honcho_plugin.py` 头注「四项」字面——建议 follow-up Lite 包换代。合并门后续：supervisor-verdict-gate（planner 跑）→ pre-merge-escalation-gate → merge-driver --pod。

## 2026-10-25 · dreaming 污染收口第一批（261025-openclaw-dreaming-disable）起包——配置能力落地（planner）

- **包**：`261025-openclaw-dreaming-disable`（Lite / riskTier=high / gateProfile security，mergeOrder 58，dependsOn `261025-kidpal-tools-profile-fix` 已合 main 并部署完）。目标 = 把「全局关闭 memory-core dreaming」的**配置能力**落进仓：声明 `plugins.entries.memory-core.config.dreaming.enabled=false`（changes 恰一叶键）+ apply 安全编排（幂等 SKIP → drift-guard → 时间戳备份 → gen-patch → `config patch --dry-run --json` 核 schema → 正式 patch → validate → restart → health，零直写 openclaw.json）+ rollback（备份整档还原 + 重启面）+ manifest 三件登记 + 部署 runbook 升级清单钉一行 + 冻结验收件 DD-A1..DD-A5。
- **权威**：`delivery/review/261022-arch-review-device-memory-prompt-overhaul/dreaming-capture-noise-20261025.md` §4 architect 裁决（方案 A）+ §5 human 四裁决；`docs/debt/tech/TECH-261025-dreaming-capture-pollutes-honcho.md`。前账依赖 = 261025 工具面批（drift_guard 锚其 live 升级态：profile full / allow 五项 / deny []）。
- **1g 预评（architect）**：drift_guard dreaman 叶 `['unset', false]` + 工具面三叶（deny `['unset',[]]` / profile **精确 full** / allow 五项）；SKIP 先于 drift（照 honcho）且 SKIP 分支打 drift WARN；无 plugins install/inspect/doctor（bundled）；health 后附 NRestarts 核对；rollback 先 validate 再重启；不加顶层 plugins 镜像。残余风险：`config patch` 对 memory-core 的合并语义仓内无取证，部署轮须 patch 前后 `config get plugins.entries.memory-core` 比对。
- **边界**：数据清理 = human 运维轮（先导出/dry-run/再删），spec 修订 = 面 C；本包零 docs/ 契约面 diff、零固件 diff、零 ECS 动作。合并门后续：acceptance → build → verifier scoped/final → integrator → supervisor-verdict-gate（停等 human，不 push/不合并）。

## 2026-12-12 · 记忆写入 seam：一次性回合机器指令标记（261212-oneshot-wrapper-machine-marker，integrator）

- **包**：`261212-oneshot-wrapper-machine-marker`（Lite / riskTier=medium / sourceType=arch-review）。归属本 workstream（记忆写入口径实现面），总流 = `tech-debt-reduction` W3 项 12 / debt `TECH-261026` 方案 A。human 2026-12-12「第四点，我觉先做A」+ 同日四项确认（单包 Lite / 加写侧防护 / 代码先落文档另批 / 上一轮记账合本地 main）。
- **成果**：`front_app.py` 两处一次性回合（整理 / 卡壳引导）的 user 消息并入 `_ONESHOT_MACHINE_MARKER`（紧贴指令句之前、同行、只加不挪；指令句仍在 user 消息末尾，守 R2），加回复侧 `_strip_oneshot_machine_marker` 写侧防护（播报 / 切标题正文 / 落盘前去掉标记、保留内容）。不改函数签名、仍携 `user=<device_id>`、落同一设备 session 键族；插件声明与回灌脚本零改动。零 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`firmware/**` diff（NO_CONTRACT_CHANGE）。本包只处理「写入形态」，不动本节其余 seam（组装 / 会话反转 / 召回 / 出网）。
- **验证口径**：新冻结件 OMM-A1..A6 + 重锚 memory_isolation K3 三处整条消息逐字相等断言 + OMM-A7 must-stay-green 回归面（honcho_backfill / backfill 单测 / story_cancel 等 7 件）。final r3 十闸全绿（acceptance 101 passed / unit 176 passed，`factOk=true`、`observedGateExit=0`）；test-scope 清单 9 件落包目录。
- **停等位**：**live 抽检**——方案 A 成效（deriver 是否停止把机器指令抽成过程性结论）离线不可证，归主线程部署轮（观察窗约 7 天，3–5 例真机记录会话 + deriver 正向对照，新样本过程性结论为 0 才算通过）；debt `TECH-261026` 维持 `deferred`，通过后由主线程追加证据翻 closed。
- **规格文档过时面（本包零写权、零 diff）**：`docs/architecture.md:431/:432/:446`、`docs/requirements.md:637` 四处对现状的描述待后续独立架构面（`/arch-change`）与需求面（`/requirement-change`）批次同步；`docs/architecture.md:199`（指针行）与 `docs/requirements.md:954`（版本记录行）不需改。
- **证据指针**：`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/{review-packet.md, docs-delta.md, test-scope-final.txt, verifier-evidence/rounds/r3.json}`。
