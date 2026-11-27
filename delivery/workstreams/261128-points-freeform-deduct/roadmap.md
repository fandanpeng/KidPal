# 积分任意扣分与扣分确认环（目标与兑换门禁解绑）· roadmap

> workstream：`261128-points-freeform-deduct` ｜ 设计权威：`PROPOSAL.md`（**FROZEN v1.0**，pin `sha1:000a6e676104917f`）｜ 分流 review：`review.md`（architect，③拆包 N=2 GREEN，findings F-01–F-12 + sign-off，pin `sha1:d2e6896567215e1d`）｜ 本件 ② 节与达成状态列由 `render-roadmap.mjs` 投影渲染、人工禁改；包集与达成状态权威 = board（`$(git rev-parse --git-common-dir)/devloop/`）+ `delivery/taskpackages/<changeId>/taskpackage.json`，本件只投影不裁决。
>
> **拆包权威链**：本件 + 两包 `taskpackage.json` + 两包 `plan.md` = 四件套，须经**门 1**（architect 轻量 checklist review）GREEN + **human 过目切法**后方可 launch。PROPOSAL §4「拆包预判」是意图提示、非权威；本件对它的偏离逐条记在 ④ 节。

## ① 效果目标投影

**（投影自 `PROPOSAL.md` §1 业务目的清单七条，只引条目号 + 一句判据摘要 + 权威指针，不复制正文、不改写 story 语义。story 语义唯一权威 = `docs/requirements.md` v1.73。）**

| 目的# | 判据摘要（一行） | workType | 权威指针 | 承载包 |
|---|---|---|---|---|
| 1 | 真机说「兑换铅笔扣五分」→ 弹确认窗（扣 5 分 / 事由「兑换铅笔」/ 扣后余额）→ KEY 短按确认 → 余额 −5、详细账本出现该条单行分录、设备跳积分本页 | new-capability | `PROPOSAL.md#§1` 目的 1 | W1 云端半 + **W2 设备半（可见位）** |
| 2 | KEY 短按确认才落账；BOOT 任一手势或 10 秒无操作 = 不落账 + 一句轻回应 + 停留原页；其余手势不响应；覆盖层内页点消失、BOOT 不翻页 | new-capability | `PROPOSAL.md#§1` 目的 2 | **W2** |
| 3 | 余额 3 时说「扣 5 分」→ 不落账、孩子听到一句含真实余额的如实说明、`points/state.json` 零写入、屏上零 `points_home` 帧 | new-capability | `PROPOSAL.md#§1` 目的 3 | **W1** |
| 4 | 缺事由 / 超余额 / 畸形意图 / 确认超时四类拒绝沿，孩子都听到一句如实说明，且四类均零 `points_home` 帧（不伪造一次没有发生的记账） | remediation | `PROPOSAL.md#§1` 目的 4（缺陷证据 `front_app.py:1069-1073`） | **W1**（真机复证归 W2） |
| 5 | 真机扣分回合的模型话术不含「已经扣好啦 / 已经兑换啦 / 我这就帮你换」，只有中性承接语 + front 注入的确认提示语 + 依真实回执播报的结果 | remediation | `PROPOSAL.md#§1` 目的 5（缺陷证据 `workspace-kidpal/AGENTS.md:68`） | **W1**（措辞与对账）+ **W2**（真机判定） |
| 6 | QQ 说「扣他 5 分，弄坏玩具」→ 单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；歧义 / 超余额 / 缺事由一次性普通文本报错、不追问、不调 `ask_user` | new-capability | `PROPOSAL.md#§1` 目的 6 | **W1**（QQ 不走确认环，D-11） |
| 7 | QQ 问「最近扣了什么」→ `recent` 回执如实列出每条扣分的事由、分值、变动前后余额与时间；本批不建任何云端→家长主动推送通路 | new-capability | `PROPOSAL.md#§1` 目的 7 | **W1** |

> **分型节名（plan.md 背景摘录的锚点，与 PROPOSAL §2 逐字一致）**：新建型锚 `### 现状与差距`，整改型锚 `### 问题与根因`。本 workstream `workType = [new-capability, remediation]`，两包 plan.md 均两锚并取。

## ② 列车图（依赖 + 批次）

<!-- render-roadmap:begin -->
<!-- 本区块由 .claude/scripts/render-roadmap.mjs 机械渲染（workstream=261128-points-freeform-deduct，渲染时刻 2026-11-27T21:50:55.820Z）。
     人工禁改；渲染源唯一 = board + taskpackage JSON。全量重算、幂等。 -->
<!-- 编号读法：<WS>-<K|N><波次><并行字母?>（如 M1-K2a）——K=承重（被下游依赖或主干终点）、N=游离（无人等待的侧线）；
     波次=依赖深度+1（跨 workstream 外部前置不占波次）；同波次字母=并行占位序、非合并序。编号随依赖重渲染自动重算，确切依赖边以本图为准。 -->
```mermaid
graph LR
  261128_pfd_cloud_deduct["261128-points-freeform-deduct-K1｜261128-pfd-cloud-deduct (mo79)"]
  261128_pfd_device_confirm["261128-points-freeform-deduct-K2｜261128-pfd-device-confirm (mo80)"]
  261124_preset_points_config["261124-preset-points-config<br/>（跨 workstream 外部前置）"]
  261124_preset_points_config -.-> 261128_pfd_cloud_deduct
  261128_pfd_cloud_deduct --> 261128_pfd_device_confirm
  classDef achieved fill:#e6f4ea,stroke:#34a853
  classDef deviation fill:#fce8e6,stroke:#ea4335
  class 261124_preset_points_config external
  classDef external stroke-dasharray: 4 3,color:#5f6368
```
| 编号 | changeId | mergeOrder | 达成状态 | deviation 裁定锚 |
|---|---|---|---|---|
| 261128-points-freeform-deduct-K1 | 261128-pfd-cloud-deduct | 79 | pending | — |
| 261128-points-freeform-deduct-K2 | 261128-pfd-device-confirm | 80 | pending | — |

> 外部前置（跨 workstream，不计入本 workstream 包集）：`261124-preset-points-config`
<!-- render-roadmap:end -->

## ③ 每包条目

### 261128-pfd-cloud-deduct（W1）

- **mergeOrder**：79
- **owning 面**：`server/**`（生产面 3 件 + prompt/部署声明面 4 件 + 测试面 11 件 + 1 个预填新验收件 = changeManifest 19 项）
- **完成后人能看到什么**：家长在 QQ 里说「扣他 5 分，弄坏玩具」就能真扣，并拿到一行含 `delta` / `balance` / `reason` / `command_id` 的回执；说得不清楚时一次性收到普通文字说明、不被追问卡住；问「最近扣了什么」能如实看到每条扣分的事由、分值与前后余额（目的 6、7）。云端从此不再静默拒绝——缺事由、超余额、畸形意图、确认超时四类都会给孩子一句如实说明，同时屏上一个 `points_home` 帧都不推、账本一个字都不写（目的 3、4）。模型侧的 prompt 四面完成语义换向：不再教模型「兑换只认激活目标分值」，也不再告诉孩子「你还不够分，攒够才能换」，「孩子按板子上的兑换键」这句存量错话被删掉（目的 5 的措辞半）。**但孩子在板上还看不到确认弹窗**——确认环是跨端往返，本包单独 live 时旧固件按 UNKNOWN 拒收 `points_confirm`，弹窗不出现、front pending 10 秒超时不扣分（账本安全，fail-safe），孩子「说了扣分却什么都没发生」，只是这次会听到一句无来由的「这次没扣成」= **缺陷1 的翻版**。故本包**不得单独部署 live**，孩子可见的效果由 W2 的收口轮一次性呈现。
- **回指**：`S-F6.3 · 设备语音记账与扣分`（AC1、AC3、AC4、AC5、AC6 的云端半）+ `S-F6.2 · 浏览详细账本与删除误记`（AC4：负余额只出现在删除重算路径半）+ `S-F6.4 · QQ 家长记账与更正`（AC1、AC2、AC4）+ `NFR-PERF-4 · 记账反馈时延`（第一段「说完 → 确认弹窗出现」软时延）+ `NFR-OFF-1 · 离线边界`。**整改型缺陷锚** = `server/gateway/front/front_app.py:1069-1073`（缺陷1 静默拒绝）与 `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68`（缺陷2 规范在位而 live 违背），根因两节见 PROPOSAL `### 问题与根因`；**新建型差距锚** = PROPOSAL `### 现状与差距` 差距四件之 ①（`points.py` 没有 `deduct_points`）②（front 没有确认环）④（prompt 四面仍教门禁 + 缺陷2 从未对账）。
- **demo 证据形态**：server pytest（三护栏 / 两类幂等 / 四条拒绝沿 / live-shape 读取冒烟 / QQ CLI 回执）+ 假设备 WS 夹具驱动确认环云端半（先例 `test_points_e2e_spike.acceptance.py:485` `_engine_to_device`）+ 缺陷2 部署面对账证据（三份 prompt 的行尾归一 md5 仓内 vs live 对比表 + live 文件实读摘录 + 二择一结论）+ 逐行 A/B/C census 产物 + 冻结验收处置证据（两条授权反转 diff + REVISION LOG append + 五条 additive 守卫全绿）+ prompt 四面机械清零与语义断言实跑。**L0 backend slice：不占用真机 UI 配额，且不得声称任何孩子可见的结果**（F-08）。
- **达成状态**：pending（board / taskpackage 为准）

### 261128-pfd-device-confirm（W2 · 兼本 workstream 收口轮 owner）

- **mergeOrder**：80
- **owning 面**：`firmware/**`（实现与头文件 12 件 + 既有测试 4 件 + 1 个预填新验收件 = changeManifest 17 项）；**不得写入 `server/**` 任何文件**（F-09）
- **完成后人能看到什么**：孩子说「兑换铅笔扣五分」，板上立刻弹出整屏确认窗，压在他**当前所在的那一页**之上（不先跳页），窗里写清扣几分、事由是什么、扣完还剩多少；短按 KEY 就真扣分、屏幕跳到积分本显示新余额，详细账本里能看到那条单行分录；按 BOOT（短按、双击、长按都算）或十秒不理它，弹窗悄悄关掉、回到原来那一页、一分不扣，还会听到一句轻回应。弹窗期间底部的页点消失，按 BOOT 也不会翻页。语音轮结束后设备仍然回到原来那页，不会被踢回首页（R2 回归 canary）。积分主页的余额、目标进度线、四个奖励场景美术、详细账本的翻页与删除确认，全部和现在一样（零回归）。**这是本 workstream 唯一一次孩子可见的交付**，也是七条业务目的的真机呈现位与收口轮 owner。
- **回指**：`S-F6.3 · 设备语音记账与扣分`（AC4 确认环设备半、AC1 跳页落点、AC6 断网可见失败）+ `S-F6.1 · 看积分进度与最近记录`（AC1–AC6 零回归，含 AC3 进度线作为储蓄激励保留）+ `S-F6.2 · 浏览详细账本与删除误记`（AC1–AC5 零回归，含删除确认同族）+ `docs/requirements.md:144` §2.3 权威键位矩阵「P3 · 扣分确认子态」行 + `:681` WF-F6-03 线框 + `NFR-PERF-4`（第二段「确认 → 积分页刷新出新余额」软时延）。**整改型缺陷锚** = commit `32534a67`「语音轮结束回落原页而非首页——修 P2/P3 被踢回 P1」的回落路径（与本批确认环收口共用 `kidpal_render_node_voice_end`）；**新建型差距锚** = PROPOSAL `### 现状与差距` 差距四件之 ③（固件没有 `points_confirm` 分支、没有 `points-deduct-confirm` 覆盖层子态、没有该上行帧的发送缝）。
- **demo 证据形态**：host runner 注入帧（三手势映射 / 静默取消步进 / 子态上界 / 键帽三槽 / 页点隐藏与 BOOT 不翻页 / shape 校验逐类拒收 / `command_id` 原样回传）+ device build + **一轮真机收口轮**（PROPOSAL §5 八项：七条业务目的逐条真机可观察、模型判据边界三句式实际 action 取证、确认环真机往返第一取证项〔消费端可观测、不接受生产者自证〕、部署序三件证据、退役面机械清零核验、R2 canary 实跑、零回归守卫、五条 additive 守卫全绿）+ 看屏照片入 `device-evidence/`。**不出 V9 图、不升 `UI-DESIGN-VERSIONS.md` 指针**（human `openQ.q11=(b)` 豁免，依据列已载入 requirements §9 v1.73 行）。
- **达成状态**：pending（board / taskpackage 为准）

## ④ 非目标与批次归属

### 调度：blocking edges、WIP、merge token

**blocking edges 图**（`-->` = 硬边；`-_->` = 跨 workstream 外部前置）：

```
261124-preset-points-config（外部前置 · 当前未满足）
        ┊
        ┊ 硬边（同改 server/gateway/points.py 与同四份 deploy 声明面，且是同文件内的行级交错）
        ▼
261128-pfd-cloud-deduct（W1，mergeOrder 79）
        │
        │ 硬边（结构性：W2 的真机端到端取证必然要求 W1 已 merged + live）
        ▼
261128-pfd-device-confirm（W2，mergeOrder 80，收口轮 owner）
```

- **W1 的 `dependsOn` = `261124-preset-points-config`**（按 spine changeId 预填）。PROPOSAL §4 与 review F-01（BLOCKING）都要求把它写成 `dependsOn` 硬边而非 mergeOrder 注记，理由是行级交错：261124 的刷新目标是 `kidpal-points-write/SKILL.md:36`/`:105`/`:160` 与 `kidpal-points-answer/SKILL.md:22`/`:26`/`:30`（40 分字面），W1 的退役目标是**同一批文件**的 `:36`/`:105`/`:132-139`/`:153`/`:172` 与 answer skill 的 `:32`/`:43`/`:49`；顺序颠倒会让 261124 去刷一个即将被删的 `redeem` 动作，产生一次纯浪费的改动 + 一个必然的冲突面。**该边目前未满足**（2026-11-28 实查：`delivery/taskpackages/` 无 261124 条目，其 spine `anchors.imp` 仍为「待回填」、`status: in-flight`；档位已由 triage 裁为 ② 单包 Full / high / full，但 `plan.md` 尚未落、包尚未 launch）。若该实现包最终 changeId 与 spine changeId 不同，主线程须同步改 W1 的 `dependsOn` 与 `launchPreconditions` 第 1 条，并重跑 `render-roadmap.mjs`（② 节的外部前置节点标签随渲染重算，不构成拆包制品变更、不重过门 1）。**注：两批的 live 部署与真机轮不共享**（261124 零固件改动、独立部署只需云端重启、能立即清掉线上临时目标「游乐场 100 分」）。
- **W2 的 `dependsOn` = W1**。这条边是**收口相位的硬边、不是开发相位的硬边**：两包文件面交集 = ∅，开发与离线验证可并行；但 `points_confirm` 帧只能由 front 产生（契约 §1.3⑨ 来源门禁），故 W2 的真机取证在结构上必然要求 W1 已 live——这正是 PROPOSAL §5 把收口轮 owner 判给 W2 的原因（「结构性的、不是指派性的」）。
- **WIP limit = 2（允许并行开发）**。理由 = 文件所有权不相交（W1 `server/**` / W2 `firmware/**`，交集 ∅，PROPOSAL §4 与 review F-09 已逐条核实），无共享构建清单（与 261103 批 K0a/K0 双认领 `host_app/main/CMakeLists.txt` 的形态不同：本批该文件只归 W2）。**批次推荐（判定权归主线程的 launch 面准备）**：若 261124 的实现包短期内不能合并，先起 W2 做离线相位（host 注入帧可覆盖 PDD-E1/E2/E3/E5/E6 的全部离线断言），W1 待 261124 merged 后起；两包离线相位完成后按部署序进入**同一个真机窗口**，由 W2 收口。若 261124 能立即合并，按 mergeOrder 串行起 W1 → W2 更省事（少一次 Pod 停车与重启）。
- **merge token 串行、一次一个**：token 的消费者是 `merge-driver.mjs`（`--pod <changeId>`，`--no-ff` 可回滚），按 mergeOrder 逐个 rebase → quick-check → merge → 释放 token。顺序 = W1（79）→ W2（80）；进门前强制 rebase 到当前 main。**合并序与部署序无关**（文件面不相交，谁先合并皆不产生冲突），本处把 W1 排在前面只是因为 W2 的收口结构上晚于 W1 live。
- **各 Pod 在自己的 worktree 内跑完内层 loop**（acceptance-author → builder → verifier↔fixer → integrator → supervisor）；supervisor APPROVE 后由各 Pod 的 planner 跑前置升级闸（`pre-merge-escalation-gate.mjs`）→ 放行则本地合并。portfolio-planner 不 launch、不 merge、不推 main。

### 部署序（写死，与合并序分开）

**先烧固件（W2）→ 后部署云端（W1）→ prompt 四面与云端同窗铺放 + 核验**，两步压在同一窗口内（PROPOSAL D-13，arch §5.3.3 `:283` 已 landed 全套四格中间态分析、定性为「强推荐而非硬约束」）。

| 中间态 | 后果 | 处置 |
|---|---|---|
| F_new + S_old（先烧板、云端未部署） | 旧 front 永不发 `points_confirm` → 弹窗永不出现；积分页与进度线**零回归**（`points_home` 形状未变） | **可接受**，是推荐序的中间态 |
| F_old + S_new（云端先部署） | 旧固件 `view_router` 按 UNKNOWN 拒收 → 弹窗不出现 → front pending 10 秒超时 → 不扣分（账本安全，fail-safe），但孩子「说了扣分却什么都没发生」，且若 W1 的超时语音注入已上线还会听到一句无来由的「这次没扣成」 | **安全但体验劣化 = 缺陷1 翻版 → 由部署序排除**，不采用云端先部署的方案 |

**合并 ≠ 部署，live 门只认 live 证据**：设备不在手边时 W1 可先合并 main 但不部署 live，等设备在手时按上述序一次完成。**prompt 四面核验的口径订正**（本拆包按实读补出，收口证据按此采集、不虚报）：四面中只有三份 prompt 文件在 `server/deploy/manifest.yaml` 里有 live 对应件（`AGENTS.md` `:206-209`、`kidpal-points-write/SKILL.md` `:237-240`、`kidpal-points-answer/SKILL.md` `:249-252`，均 `verify: md5`），**`manifest.yaml` 自身是核验清单、不部署**，故第四面只能做仓内一致性核验（`:240` note 的子命令枚举与实际 CLI 面对齐），不能做 md5 比对。且 **md5 相等只证明部署保真、不证明语义正确**（F-02/F-03 正是「md5 可以完全相等而语义完全错误」的实证），故 md5 核验与 token 清零 + 语义断言三者并列、不互相替代。

### 拆包期交叉扫描查出的授权缺口（**launch 前必须闭合，不带冲突进 launch**）

按 portfolio-planner「跨包共享常量 / 共享冻结面交叉扫描」的**行为碰撞型**判据（本批改面撞既有冻结验收的断言；冻结面优先，supersede 须走授权）查出三条，**均不在 PROPOSAL D-14 的两条授权反转与 review F-11 的五条 must-stay-green 清单内**：

| # | 位置与现文（逐字） | 冲突性质 | 建议处置 |
|---|---|---|---|
| C-1 | `server/acceptance/test_points_e2e_spike.acceptance.py:903-906`：`for needle in ("add_points", "redeem_points"):` → `self.assertIn(needle, prompt, …)`，`prompt = AGENTS_MD.read_text(...)`（`AGENTS_MD` 定义在 `:267`） | **硬红**：PROPOSAL §5 收口第 5 项要求 `grep -rn "redeem" server/deploy/` → 0（依据 = landed arch §5.5.5「不再出现在任何 prompt 面」），清零即红 | 反转成 `("add_points", "deduct_points")`，与 F-06 对 `:848` 的处置同型；REVISION LOG（`:226`）同条 append |
| C-2 | `server/acceptance/test_qq_points_channel.acceptance.py:782`：`("redeem 子命令", "redeem"),`（在 `:775` `test_k3q_a5_pins_machine_surface` 的 `pairs` 元组内，由 `assertEqual(missing, [])` 钉死） | **硬红**：`redeem` CLI 子命令退役即红 | 反转成 `("deduct 子命令", "deduct")` |
| C-4 | `server/acceptance/test_session_end_intent.acceptance.py:90`：`POINTS_ACTIONS = ("add_points", "redeem_points")`，驱动 `:369-375` 的 self_push 恒拒正锚 | **不红但静默失效**：`display_schema.validate_display` 对未知 control 动作 fail-closed（`:174-176`），故 `redeem_points` 移出集合后该断言以「unknown / not forwardable」的理由继续绿——覆盖变 vacuous，而 `deduct_points` 反而**零正锚** | 重指为 `("add_points", "deduct_points")`，`:12`/`:336` docstring 同步刷新。**比红更危险，必须显式处置** |

C-3（非断言，C 类文字刷新）：同 `test_points_e2e_spike.acceptance.py:138-148` 文件头 D 面声明 docstring 仍写「完整兑换句只产 `control/redeem_points {points}`」。

**处置要求**：三条的建议改法与 D-14 同源（都是已 landed 契约 §1.4/§1.5 的机械后果，不是改判据），但**授权载体须由门 1 判官与 human 认定后再动冻结件**。已写入 W1 的 `launchPreconditions` 第 3 条（`status: unverified`）。

### 拆包顺序链的两件缺失（portfolio-planner Step 1 fail-closed 项，**归主线程补齐，本 agent 未代写**）

按 `delivery/workstreams/README.md`「拆包顺序链」与 portfolio-planner Step 1「拆包顺序链停等三件」逐条核（2026-11-28 实查）：

| 件 | 判据 | 实查结果 | 处置 |
|---|---|---|---|
| ① 里程碑登记 | `delivery/milestones/milestones.jsonl` 已登记本倡议（含 `nextAction`），且登记**先于**拆包派遣 | **未满足**：注册表现有 M1–M8，无「积分任意扣分 / points-freeform-deduct」条目（M7-star-points-cover 是 261103 列车、M8-session-channel-resident 是 261115 批，均非本倡议） | 主线程补登（建议 `M9-points-freeform-deduct`，`state: planning`、`planningRefs` 指本 workstream），并跑 `delivery-status.mjs` 再生 `STATUS.md`。**直接先例**：261115 批门 1 F-09（MINOR · human 裁）同型缺失，human 2026-11-16 裁「补登」，落在 commit `f1619d61`（含 `task_plan.md` 与 M8 条目） |
| ② workstream 已有 roadmap 或 task_plan 有 phases 节 | `roadmap.md` 在场，或 `task_plan.md` 有 `phase` 节 | **部分满足**：`roadmap.md` = 本件（由本次拆包产出，与 261103 / 261115 两个先例同形态——两批的 `roadmap.md` 与 `task_plan.md` 都是在拆包 commit 内首次落盘）；**`task_plan.md` 缺失**，故 `planning-index.mjs` 的机器索引源与 workstream INDEX 投影目前无本条目 | 主线程补 `task_plan.md`（frontmatter `workstream` / `slug` / `status: active` / `opened` / `summary` / `changes:` 两包 id + 分波 phases 节），与 261115 门 1 F-09 的同批处置一致 |
| ③ 已有 PROPOSAL 或等价业务目的清单 | FROZEN PROPOSAL + §1 枚举式业务目的清单（每条带可观察判据） | **满足**：`PROPOSAL.md` FROZEN v1.0（248 行，pin `sha1:000a6e676104917f`），§1 七条目的均带可观察判据与 story 引用；起草侧自检两查通过（story 编号无一命中已砍清单、可行性五 story 全 🟡 零 🔴），本拆包已按 `docs/requirements.md:937` 行正文复核该两查（不按标题字面 grep 判定） | — |

**另需主线程补一件（写域所限，本 agent 未写）**：workstream 级 `delivery/workstreams/261128-points-freeform-deduct/decision-coverage.json`。它是 `launchPreconditions` 的 canonical 落点（`task-intake-and-slicing.md:319`）与 `--check-launch` 的唯一读侧（`portfolio-reconcile.mjs:295-306`，缺失时走 warn 通道），也是 `crossPackageBehaviors` 的 workstream 写面（`brief-inputs.mjs` 第五路「跨包承接面」扫两写面）。本次派发的写域只含本 roadmap 与两个新包目录，故 `launchPreconditions` / `decisionCoverage` / `crossPackageBehaviors` 三件已按 261116 / 261117 的先例形态**落在两包的 `taskpackage.json` 内**（包面写侧，语义同源）；workstream 面的顶层键须由主线程补齐，否则 `--check-launch` 会报 warn 且门 1 的「两包 `launchPreconditions` 非 null」判据（261115 门 1 F-02 先例）无凭据。

### census 口径与实跑差集（W1 的 1g 交付义务，不是可选项）

- **必须两轴**：`redeem`（裸 token、大小写敏感）∪ `兑换`；范围 `server/**` + `firmware/main/**`，排除 `archive/`。单轴英文窄模式系统性漏计 **206 行**，漏计最密处正是缺陷2 所在的 prompt 面与验收夹具；且有两个文件只在并集模式下出现（`server/tests/test_points_goal_units.py`、`firmware/main/display/points_page.h`）。
- **必须排除假阳性轴 `兑现`**：本仓测试散文里的通用动词（= fulfilled），实证 `schedule_grid_16px.acceptance.c:54,174,1069,1088,1103`、`sd_card_mount.acceptance.c:68,106,821`、`chrome_ghost.acceptance.c:164`、`test_story_fetch.py:37`。误纳会把 census 从 319/22 虚高到 **377 行 / 47 文件**，多出的 25 个文件全是噪声。
- **拆包期实跑 = 321 行 / 24 文件**（`git grep` 两轴、tracked、排除 `archive/`），PROPOSAL §3.5 写 **319 行 / 22 文件**，差 **+2 行 / +2 文件**；窄模式对照实跑 = 179 行 / 20 文件（上游写 113 行 / 17 文件，因其窄模式是 `redeem_points\|redeem ` 带尾随空格、非裸 token，故两者不可直接比）。**W1 的 1g 须重跑并显式解释该 2 行 / 2 文件差集**（不解释 = 拆包漏扫）。
- **按 owning 面切分**（上游未给，本件补出作为两包 census 分工依据）：**W1 = `server/**` 303 行 / 18 文件**（测试面 11 件 = ledger_core 81、e2e_spike 39、reward_goal_config 27、spike_units 26、qq_points_channel 26、cli_units 13、points_device_ui 9、session_end_intent 4、ledger_units 3、goal_units 2、record_dialogue_guide 2；生产面 3 件 = points.py 35、front_app.py 7、display_schema.py 6；prompt/部署面 4 件 = write SKILL 13、answer SKILL 6、AGENTS.md 3、manifest.yaml 1）；**W2 = `firmware/main/**` 18 行 / 6 文件**（points_spike.acceptance.c 11、points_device_ui.acceptance.c 3、reward_goal_config.acceptance.c 1、host_app/main/CMakeLists.txt 1、view_router.c 1、points_page.h 1）。
- **性质声明（防误报，必须随 census 产物一起写）**：321/319 行是**引用面规模，不是退役规模，更不是改动规模**。B 类换造数手段后断言语义等价保留；历史夹具里的 `兑换游乐场` 事由与儿童口语名目「兑换铅笔」在 v1.73 下**是合法保留项**（契约 §1.4 `reason="兑换铅笔"` 就是新语义正例）；C 类只是文字刷新。A 类真退役抽样估算 10–20 行量级。**riskTier 不因这个行数升 critical**（工作量 ≠ 不可逆性）。
- **census 落点** = W1 的 `delivery/taskpackages/261128-pfd-cloud-deduct/plan.md`（或该包 1g 回执件，随包证据入库），**不落本 workstream 目录**（PROPOSAL §6 留根第 6 条：census 是 changeManifest 派生物、随包生命周期走；workstream 只保留 §3.5 的口径定义与三类授权，避免双源漂移）。收口时 integrator 的 docs-delta 引该包 census，不回抄。**plan.md 已写明「不得把 census 误报成退役规模」。**
- **§5 收口第 5 项的 grep 范围是 `server/gateway/` + `firmware/main/display/`**（拆包期实跑起点 = 50 行 / 5 文件：points.py 35、front_app.py 7、display_schema.py 6、view_router.c 1、points_page.h 1；其中 W1 = 48 行 / 3 文件，W2 = 2 行 / 2 文件）。`firmware/main/test/**` 与 `host_app/main/CMakeLists.txt` 的历史登记注记**不在清零范围内**，不得为了「清零好看」去改写别的包的冻结登记注记（append-only 账本体例）。

### 非目标（投影自 PROPOSAL §3.3 十条，防实现批扩面）

1. 不做云端→家长主动推送通知（human 裁被动可查，spine `openQ.q5`）。
2. 不做加分侧上限护栏（S-F6.3 AC2 本批不动）——这是 ADR-021 决策⑤ accepted residual 的一半，**不对称是裁过的**，builder/verifier 不得「顺手」给加分侧加上限（那是架构面暗改需求）。
3. 不做语音删除（删除只走设备按键 S-F6.2 与 QQ S-F6.4）。
4. 不退役奖励库 / 进度线 / 预置四场景 / 家长可配分值（human 2026-11-27 推翻宽读）：S-F6.5 整条保留、ADR-020 决策本体逐条继续有效、`ec195ec5` 不回退、`delivery/review/261125-arch-review-preset-points-config/**` 不改写、固件积分主页不重画、三个验收件（`test_reward_goal_config.acceptance.py` / `test_points_goal_units.py` / `firmware/main/test/reward_goal_config.acceptance.c`）不退役。
5. 不动 `REQ-261126-custom-target-points-edit` 与 `TECH-261126-preset-override-seed-equal-semantics`（两条 debt 保持 live，本批不借其结项）。
6. 不做 state 迁移或键清理（`points/state.json` 形状零变化；`deduct` 分录与既有分录同六键 `ENTRY_KEYS`，历史 `reason="兑换游乐场"` 分录原样保留可读可渲染）。
7. 不解决「模型预宣 + 网关注入更正 = 孩子听到两句矛盾话」的抑制机制（既有 accepted residual，另立批）。本批只以 prompt 禁令句强化 + 确认提示语改由 front 注入两条缓解。
8. 不动设计稿 §7.5 列明的验收件：三个不退役件 + `test_points_e2e_spike.acceptance.py:842-843`（target 缺四键必拒）不反转 + `:762-764`（拒绝沿零 `points_home` 帧）保持绿 + `points_device_ui.acceptance.c` 的 target/progress 断言不改 + `HOST_ACCEPTANCE_SRCS` 既有登记不摘除只追加。
9. 不做多设备 / 多孩子身份体系，不重开引擎 Intent，不把故事星星与积分合并。
10. 不立 governance 面变更（`.claude/scripts/` 38 个脚本 + `verify-gates.json` + `hooks/` 无任何一处硬编 view 基数、view 名清单、control action 名或 story 编号表，review.md §B 独立复核成立）。UI-ready 文句判据半条字面不满足一事无机器强制 → planner launch 预检按 requirements §9 v1.73 依据列的 human 豁免记录放行 + `pod-events` 记 friction，**不立 ARQ**。

### 跨批次前置 / 后继与留根归属

- **前置（跨 workstream）**：261124 实现包（见上文 blocking edges）。其两条 debt 与 `ec195ec5` 均不在本 workstream scope 内。
- **后继（跨 workstream）**：front 对 `redeem_points` 的「一个版本显式拒绝 + 语音说明」的移除时点 = 下一个固件批顺带摘除（PROPOSAL §6 留根第 1 条）；已登记在 W1 的 `crossPackageBehaviors` 防「摘除时点无人盯 → 永久残留」。在此之前该拒绝路径必须保持「不静默、不当 `deduct_points` 执行」。
- **留根清单归属**（PROPOSAL §6 九条，本件只投影归属、不复制内容）：① 一个版本显式拒绝的移除时点 → W1 登记、下一个固件批承接；② `timeout_sec` 真机调优定数 → W2 真机轮提供记数、回填 arch §6.5 第 4 条（`:401`）；③ NFR-PERF-4 两段软时延定数 → 同②；④ 「两句矛盾话」根治 → 另立批；⑤ arch §5.3.3 部署序条的 live 演练证据 → 并入 §5 收口轮第 4 项，不另立演练批；⑥ census 产物落点 → W1 包内；⑦ answer skill 语义断言 → W1 的 acceptance；⑧ census 两轴纪律是否写成通用 reference → 归 `/gov-change`，本批不立 ARQ，留作 loop-retro 素材；⑨ 不借本批结项的三条 debt。
- **workstream 收口**：W2 是收口轮 owner，但**收口 ≠ W2 单包合并自动宣告整列车完成**——§5 八项缺一不算收口，且 live 门只认 live 证据。远程发布（`release-pr.mjs --publish`）与 PR 合并不在本 workstream 内，由主线程在两包合并本地 main + 收口轮通过后另办。

### commit / launch（本拆包不做）

门 1 GREEN + human 过目切法后，四件套先 **commit 到专用 base ref（非 main）**——commit 集 = `delivery/workstreams/261128-points-freeform-deduct/**`（PROPOSAL + review + roadmap + 待补的 task_plan / decision-coverage / progress）+ `delivery/taskpackages/261128-pfd-*/**`（各含 `taskpackage.json` 与 `plan.md`），**剔除 pod-board**（`board.json` / `pods/*.json` / `reconcile.lock` 恒在 git common dir、不入版本控制）；worktree 自该 base ref 建出，Pod checkout 天然含拆包产物。缺此不变量 → Pod 拿不到拆包产物、planner 静默回退 human-ad-hoc 建错 scope / 绕门。launch 中段（调度批次判定、`--check-launch`、worktree、固件环境、专属图索引、board 预填 `--worktree-path`、启动卡）的执行主体 = 主线程，操作手册 = `kidpal-pod-launch-prep` skill。**本拆包不 launch、不 merge、不 push、不部署。**
