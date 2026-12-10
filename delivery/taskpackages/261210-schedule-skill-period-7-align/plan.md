---
changeId: 261210-schedule-skill-period-7-align
rigor: lite
riskTier: low
sourceType: maintenance
reviewed-by: architect（/triage-change 比例化 review，2026-12-10；human 同日裁「不修 P1，只做 P2」，即确认本包 ②单包 Lite / low）
date: 2026-12-10
---

# 261210-schedule-skill-period-7-align — `kidpal-schedule-answer` 两份 skill 的取数列范围 第6节 → 第7节

## 0. 分流裁决记录（/triage-change，2026-12-10）

- 五档 = **② 单包 Lite**；riskTier = **low**；human 同日裁决「不修 P1（ARQ-261029 首页下划线），只做 P2」即本包。
- rationale 摘要：Lite 五判据全中——单一来源（`TECH-261030-schedule-answer-skill-period-stale` debt 晋升）、单 owning 面（`server/deploy/openclaw-skills/**` 两份纯文本 skill）、无悬挂契约/人类决策（第7节语义在 live `schedule.md` 与 `workspace-main/AGENTS.md:224` 已定，本包只是把 skill 追平）、无迁移删数、一轮可收。不升 Full：low 未达升级线；security 轴 / 迁移 / 跨包 / 触契约零命中。不判 nano：有净增验收语义（五条新冻结断言 + 「第7节 = 兴趣课」这条映射首次进 skill 文本）。
- **sourceType 修正（相对 architect 种子 `arch-review`）**：本包上游是 debt 条目（2026-10-30 主线程 ECS 核查产出），不是架构评审 handoff，故 `sourceType` = `maintenance`、`origin.upstreamType` = `maintenance`。其余字段按 architect reviewed plan 落。
- lite 判注（快路径资格）：纯文本断言型验收，`server/acceptance` 下 pytest 离线闭环（零网络 I/O、零第三方库、零 fixture 外部资产），fast path 适用；firmware 面零触碰，host 构建不参与。
- 逃生门：**NO_CONTRACT_CHANGE**——`docs/contracts/interface-contract.md` 零改动（B1 结构定义「星期 × 第N节」本身节数无关；§2.2 样本表只列到第6节属示例陈旧，见 §8 非目标）。单面实现，触面 = 1，不建 spine。
- 本 plan 是 architect 审过的 reviewed plan，planner **只读消费、改需留痕**；§3/§4 可视作 Step 1g 前置技术预评等价产出（留痕 = 本文件 reviewed-by 行）。builder/fixer 发现 changeManifest 不够 → 经 planner 带根因假设走扩单通道回评 architect。

## 1. 背景与来源

- debt：`docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md`（SHOULD / deferred，trigger「下个动 OpenClaw skill / 课表部署面的批」）。本包即该 trigger 命中的批。
- 事实（2026-10-30 ECS 直读 + 2026-12-10 仓内复核）：live `/opt/kidpal/schedule.md` 自 2026-09-21 起为七节网格，`> 第7节 = 兴趣课（= 下午第三节课）`，周一/周二/周四为足球；两份 skill 的第 2 步仍写「表列是 `第1节…第6节`」——模型按指令取数时把第7节当表外内容，「下午第三节课是什么」「明天有什么课」在周一/二/四会漏答或答错。
- 已知 `workspace-main/AGENTS.md:224` 早在 2026-09-21 就改成了 `第1节…第7节`（「下午第三节课」= 当天第7节）——本包是把 skill 追平到同一口径，不是新立语义。
- 总流：`delivery/workstreams/tech-debt-reduction/task_plan.md` W2 项 8；包归属 workstream = `m3-schedule`。
- 同批拆解的两块不进本包：ARQ-261029 已于 2026-12-10 裁 accepted-risk（首页下划线不修）；TECH-261012 仓内离线面已闭、只剩 QSW-A5 live 运维验证（不立包，交部署轮）。

## 2. 代码事实锚（2026-12-10 实读）

- `server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md:19` —
  `   表列是 \`第1节…第6节\`、行是星期，逐格取值，按节次顺序排好课程名（答话与屏显都用「第N节 课程名」）。`
- `server/deploy/openclaw-skills/workspace-main/kidpal-schedule-answer/SKILL.md:19` — 同一行逐字相同（两份 skill 分工不同、第 2 步文本同源）。
- 两份文件都**只有这一处**节次枚举；`第N节` 泛称另见 `workspace-kidpal/AGENTS.md:45`、`workspace-main/AGENTS.md:224`、`openclaw-system-prompt.v7..v11.md`（历史版本文件，不改）。
- `server/deploy/manifest.yaml:223-226`（main 侧）与 `:245-248`（kidpal 侧）两条 `owner: deploy.sh, verify: md5, restart: none` 条目已在册，`src` → live 路径（`/root/.openclaw/workspace/skills/...`、`/root/.openclaw/workspace-kidpal/skills/...`）；`deploy.sh` 行尾归一 md5 判同、异则铺设，`verify-deploy.sh` 同口径核 drift。→ **部署面零新增**，本包只改 `src` 文本，manifest 不需改。
- `server/deploy/openclaw-skills/**` 全目录扫描：`第1节…第6节` 恰好 2 处（上述两份 skill），无第三份副本。
- 同型先例：`server/acceptance/test_261023_agents_md_static_semantics_alignment.acceptance.py`（纯文本静态语义冻结件，A1–A3 源锚代理档），本包冻结件照此形态。

## 3. 修法（两份 SKILL.md 各改一行，零结构变更）

两份文件第 2 步的枚举行改为：

```
   表列是 `第1节…第7节`、行是星期，逐格取值，按节次顺序排好课程名（答话与屏显都用「第N节 课程名」；第7节 = 下午第三节课 = 兴趣课）。
```

- 只改列范围 + 在既有括号内追加一句映射，不增删步骤、不动 frontmatter、不动「验证」「边界」节。
- 两文件该行保持逐字一致（同源口径）；文件其余部分本就不同（workspace-main 多「改课表 & 板子显示分档」节），不做对齐。
- 映射句**不写体育课/足球**等 live 数据——兴趣课具体内容以 `schedule.md` 为准，写死会在换课时变成第二事实源。
- `第N节` 泛称照旧（已正确，N-agnostic）。

## 4. 冻结验收设计（种子；定稿细化 = acceptance-author 唯一写点）

新文件 `server/acceptance/test_schedule_skill_period_align.acceptance.py`（id 前缀 SPA；纯 `str` 断言，仓根由 `__file__` 推导，零第三方库、零网络；**零改任何既有冻结件**）。被读对象 = 两份 SKILL.md（`server/deploy/openclaw-skills/{workspace-kidpal,workspace-main}/kidpal-schedule-answer/SKILL.md`）。

五齿：

- **SPA-A1（主齿，行锚）**：每份文件里含 `表列是` 的行**恰 1 行**，该行含 `第1节…第7节` 与 `第7节 = 下午第三节课 = 兴趣课`，且不含 `第6节`。**现树红**（`第1节…第6节`）。行锚而非全文包含——防止 builder 在文末追加一句更正、正文仍旧。
- **SPA-A2（负锚，全文）**：每份文件全文 `第6节` 计数 = 0。**现树红**（各 1 处）。
- **SPA-A3（单源守卫）**：每份文件全文 `第1节…第7节` 计数 = 1（与 A1 互补：A1 管「正确行存在」，A3 管「只此一处」，防双源漂移）。**现树红**（计数 0）。
- **SPA-A4（第三份副本守卫）**：`server/deploy/openclaw-skills/**/*.md` 全文 `第1节…第6节` 计数 = 0；且 `workspace-main/AGENTS.md` 仍含 `第1节…第7节`（must-stay-green：2026-09-21 已正确的参照锚不得被本包误改/回退）。**现树红**（2 处陈旧命中）。
- **SPA-A5（结构在场，must-stay-green）**：两份文件 frontmatter 仍含 `name: "kidpal-schedule-answer"`，且「## 步骤」标题仍在、「第7节」出现在其后的步骤正文中——防止改写时把第 2 步挪出流程结构。**现树绿**（现树已满足，设计态须保持）。

防假绿三条：① A1 是行级语义锚（不是子串在全文中能找到就算）；② A2/A3/A4 是三条独立方向的负向/计数守卫，与 A1 不互替；③ A4 的 AGENTS.md 半是唯一 must-stay-green 正锚，其余四条都是 red→green。

## 5. 红基线策略

- 单文件：`cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance/test_schedule_skill_period_align.acceptance.py`
- 现树预期：**4 failed（SPA-A1/A2/A3/A4）/ 1 passed（SPA-A5） / exit 1**，零 collection error。
- 全量：`cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance` 录 pass 基线；实现后要求新文件 5/5 绿 + 全量零新增红。

## 6. changeManifest

实现 + 测试面（builder/fixer 文件级硬边界）：
1. `server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md`
2. `server/deploy/openclaw-skills/workspace-main/kidpal-schedule-answer/SKILL.md`
3. `server/acceptance/test_schedule_skill_period_align.acceptance.py`（新建）

docs-sync 面（integrator 收口落；debt 写槽 scope-map 已授）：
4. `docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md`（正文 append 修复段；**status 维持 deferred**，理由见 §7 SPA-X3）
5. `docs/debt/tech/_archive/2026/TECH-261030-schedule-answer-skill-period-stale.md`（若本包内翻 closed 才由 debt-render 归位——本包不翻，故此路径预计不产生；登记仅为免意外）
6. `docs/debt/tech/INDEX.md` 与 `docs/debt/tech/_archive/2026/INDEX.md`（debt-render 再生件，不手改）
7. `delivery/workstreams/tech-debt-reduction/task_plan.md`（W2 项 8 的 P2 行销账注记）
8. `delivery/workstreams/tech-debt-reduction/progress.md`（进度 append）
9. `delivery/workstreams/m3-schedule/progress.md`（进度 append）

注：`delivery/taskpackages/261210-schedule-skill-period-7-align/**` 为包证据面（不入 manifest 违例判定）；workstream hook 若再生 `delivery/workstreams/INDEX.md` / `index.jsonl` 属机械再生面，按既有闸口径处理。

## 7. intake 字段种子（planner 落盘 taskpackage.json 照抄，本节为权威）

```jsonc
{
  "changeId": "261210-schedule-skill-period-7-align",
  "rigor": "lite",
  "sourceType": "maintenance",
  "origin": {
    "type": "maintenance",
    "upstreamType": "maintenance",
    "upstreamRef": "docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md",
    "upstreamFrozen": "reviewed plan = delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md（/triage-change 2026-12-10：architect 比例化 review 判 ②单包 Lite / low，human 同日裁「不修 P1，只做 P2」）。plan 即冻结输入，只读消费。",
    "workstream": "m3-schedule"
  },
  "subsystem": "server/deploy/openclaw-skills（workspace-kidpal 与 workspace-main 两份 kidpal-schedule-answer skill 的第 2 步取数列范围）+ server/acceptance（新冻结件 SPA 五齿）",
  "planRef": "delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md",
  "story": "TECH-261030-schedule-answer-skill-period-stale（SHOULD，debt 晋升）· 课表问答 skill 取数范围对齐 live 七节网格；需求 / 架构 / 契约文本零改动（B1 结构与契约 §1.6 答复格式均不涉节数）。",
  "sourceRefs": [
    "docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md",
    "delivery/workstreams/tech-debt-reduction/task_plan.md",
    "delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md"
  ],
  "acceptance": [
    "SPA-A1: 每份 SKILL.md 中含「表列是」的行恰 1 行，且该行含 `第1节…第7节` 与 `第7节 = 下午第三节课 = 兴趣课`、不含 `第6节`。设计态红（现为 `第1节…第6节`）",
    "SPA-A2: 每份 SKILL.md 全文 `第6节` 计数 = 0。设计态红（各 1 处）",
    "SPA-A3: 每份 SKILL.md 全文 `第1节…第7节` 计数 = 1（单源守卫）。设计态红（计数 0）",
    "SPA-A4: server/deploy/openclaw-skills/**/*.md 全文 `第1节…第6节` 计数 = 0 且 workspace-main/AGENTS.md 含 `第1节…第7节`（后者 must-stay-green）。设计态红（2 处陈旧命中）",
    "SPA-A5: 两份文件 frontmatter 含 name: \"kidpal-schedule-answer\"、「## 步骤」标题在场、`第7节` 出现在「## 步骤」之后正文（结构在场）。must-stay-green"
  ],
  "acceptanceTestsFile": [
    "server/acceptance/test_schedule_skill_period_align.acceptance.py"
  ],
  "requiredLayers": ["acceptance-offline"],
  "redBaselineCommand": "cd server && python -m pytest -q --import-mode=importlib -m \"not live\" acceptance/test_schedule_skill_period_align.acceptance.py",
  "redBaselineResult": "（acceptance-author 冻结实跑后填；triage 审预期形态：4 failed（SPA-A1/A2/A3/A4）/ 1 passed（SPA-A5）/ exit 1、零 collection error；全量 acceptance 基线 pass 数另录，本包除设计态红外零新增红）",
  "exitCriteria": [
    "SPA-X1: 新冻结件 SPA-A1..A5 五齿全绿；server 全量离线基线零新增红（pass 数不降；红基线按 plan §5 预期形态先录）",
    "SPA-X2: 实际非证据 diff ⊆ changeManifest；两份 SKILL.md 的实现 diff 各自 = 第 2 步枚举行单行改写（±1 行级），frontmatter / 步骤结构 / 验证 / 边界节零改动；实际非证据 diff 内不含 `server/deploy/manifest.yaml`（两条部署条目已在册，无需改）",
    "SPA-X3: docs-sync 落盘（责任 = integrator）：TECH-261030 正文 append 修复段（记 2026-12-10 human「不修 P1，只做 P2」裁决、仓内三处口径已对齐、剩余 live 同步与真机复证）；**status 维持 deferred、不填 closedBy**（依据：本仓「合并 ≠ 部署，live 门只认 live 证据」——debt 原文明列「改动后需真机问一轮课表（含第7节）复证」，live 证据未落前翻 closed = 过度宣称；闭账动作归主线程部署轮，届时 append live 证据 + 翻 closed，本条目不会由本包 debt-render 归位）；tech-debt-reduction task_plan W2 项 8 的 P2 行销账注记（仓内已交付 / 剩余 live）+ 两处 progress 簿记；docs-delta 显式声明契约/需求/架构面零改动",
    "SPA-X4: Lite 不豁免任何闸——verifier 证据、closeout 两 blocking 制品（docs-delta.md、review-packet.md）、pod-retro、supervisor 合并门 + 前置升级闸照常",
    "SPA-X5: 部署与 live 复证（非 blocking 本包合并，归主线程部署轮）：ECS 跑 `server/deploy/deploy.sh` 铺设两份 SKILL.md + `verify-deploy.sh` md5 核验回绿，再以真机/QQ 问一轮课表（须含「下午第三节课」或任一第7节有课日）复证；证据落账后按 SPA-X3 翻 debt closed"
  ],
  "iterationBudget": 2,
  "fixBudget": 2,
  "supervisorBlockBudget": 2,
  "deliveryImpact": "none",
  "planningImpact": "attach-existing",
  "planningRefs": [
    "delivery/workstreams/m3-schedule/",
    "delivery/workstreams/tech-debt-reduction/"
  ],
  "riskTier": "low",
  "gateProfile": ["test-quality", "docs-sync"],
  "contractRefs": ["docs/contracts/interface-contract.md"],
  "docRefs": [
    "docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md",
    "delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md"
  ],
  "docsSyncRequired": true,
  "docsOwner": "integrator",
  "docsNoChangeReason": "契约/需求/架构零改动（NO_CONTRACT_CHANGE；B1 网格结构「星期 × 第N节」与契约 §1.6 两段作答格式都不涉节数；本包只改 skill 取数范围文案）。docs 侧仅 TECH-261030 修复段 + debt-render 再生 + 两 workstream 簿记。",
  "securityReviewRequired": false,
  "securityAxes": [],
  "adrRequired": false,
  "planningWorkstreamRequired": false,
  "mutationRequired": false,
  "mutationSkipReason": "无 DB/落库/事件存储/行为代码面；交付物即文本本身，断言直读仓内文本两态（改前红 / 改后绿）天然构成变异证据，无另行 mutation 取证面。口径同 261023-agents-md-static-semantics-alignment。",
  "crossEnd": {
    "counterparts": [],
    "exempt": "纯 skill 文案对齐，零 wire、零固件消费面、零 front 代码；live 消费方 = ECS OpenClaw 两个 workspace agent（workspace-kidpal 板侧课表问答、workspace-main 家庭侧/QB 入口），部署走既有 manifest 两条 verify=md5 条目（deploy.sh / verify-deploy.sh），live 复证归主线程部署轮。"
  },
  "decisionCoverage": [
    {
      "decision": "D1",
      "summary": "两份 skill 取数列范围 第1节…第6节 → 第1节…第7节，并补「第7节 = 下午第三节课 = 兴趣课」映射",
      "sourceRefs": ["docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md"],
      "landsIn": "acceptance:SPA-A1"
    },
    {
      "decision": "D2",
      "summary": "skills 目录内第三份副本守卫 + 已正确的 workspace-main/AGENTS.md 参照锚不回退",
      "sourceRefs": ["docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md"],
      "landsIn": "acceptance:SPA-A4"
    },
    {
      "decision": "D3",
      "summary": "live 两处副本同步 + 真机第7节复证（deploy.sh / verify-deploy.sh 既有通道）",
      "sourceRefs": ["docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md"],
      "landsIn": "exitCriteria:SPA-X5"
    },
    {
      "decision": "D4",
      "summary": "本包不翻 debt closed（live 证据未落；闭账归主线程部署轮）",
      "sourceRefs": ["delivery/taskpackages/261210-schedule-skill-period-7-align/plan.md"],
      "landsIn": "exitCriteria:SPA-X3"
    },
    {
      "decision": "D5",
      "summary": "契约 §2.2 样本表只列到第6节（示例陈旧）不在本包修",
      "sourceRefs": ["docs/contracts/interface-contract.md"],
      "landsIn": "dropped",
      "reason": "契约面禁写且示例陈旧不动解析语义（`schedule.py` 的网格解析 N-agnostic）；主线程另行登记 contract 域 debt，等下次契约门顺带改。"
    }
  ],
  "changeManifest": [
    "server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md",
    "server/deploy/openclaw-skills/workspace-main/kidpal-schedule-answer/SKILL.md",
    "server/acceptance/test_schedule_skill_period_align.acceptance.py",
    "docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md",
    "docs/debt/tech/INDEX.md",
    "delivery/workstreams/tech-debt-reduction/task_plan.md",
    "delivery/workstreams/tech-debt-reduction/progress.md",
    "delivery/workstreams/m3-schedule/progress.md"
  ],
  "impactedTestsSeed": [
    {
      "path": "server/acceptance/test_schedule_skill_period_align.acceptance.py",
      "kind": "new",
      "note": "新冻结件：SPA-A1/A2/A3/A4 设计态红→绿；SPA-A5 must-stay-green（前后皆绿）"
    },
    {
      "path": "server/acceptance/test_261023_agents_md_static_semantics_alignment.acceptance.py",
      "kind": "must-stay-green",
      "note": "同目录同型静态语义件；其 B1 口径断言读 workspace-kidpal/SKILL.md 的「课表摘要」「覆盖的日期直接用摘要作答」「本次会话未提供」三锚——本包只改第 2 步枚举行，三锚零触，须保持全绿"
    },
    {
      "path": "server/acceptance/",
      "kind": "must-stay-green",
      "note": "全量离线基线零新增红（pass 数不降）"
    }
  ],
  "notes": "非新机制批（既有 skill 文案追平 live 七节网格；无新子系统/依赖/迁移）。快路径适用（lite 判注：纯文本断言，server acceptance 离线闭环）。changeManifest 不含 server/deploy/manifest.yaml——两条部署条目已在册且 verify=md5，改 src 文本即随既有通道生效。debt 闭账时序（ARQ-261025 教训）：sourceRefs/docRefs 一律写**当前 top-level 活路径**（归档终态路径此时不存在，写了会在 docs-sync scoped 闸报红）；本包不翻 closed，条目不会归位，故无回填终态动作。planner intake 时顺核 m3-schedule 的 decision-coverage.json launchPreconditions 有无 scope=workstream 未 verified 条目涉本包（--check-launch 同口径，文面自查非新门）。scope-map 已核：builder/fixer allow server/**、integrator allow docs/debt/** 与 delivery/**，changeManifest 目标路径全覆盖。UIUX L0（纯文案，无 uiux 键）。"
}
```

## 8. 相邻冻结锚扫查预注（planner 在 manifest 定稿后照程序实扫；本节为 triage 已知命中，零命中项须显式记）

- `test_261023_agents_md_static_semantics_alignment.acceptance.py` 对 `workspace-kidpal/kidpal-schedule-answer/SKILL.md` 有三条子串锚（「课表摘要」「覆盖的日期直接用摘要作答」「本次会话未提供」）→ 本包只改第 2 步枚举行，三锚零触；该件须零改动且保持绿。
- `workspace-main/AGENTS.md:224` 的 `第1节…第7节` / 「下午第三节课」→ 本包零改动，SPA-A4 半锚作 must-stay-green。
- `docs/contracts/interface-contract.md:321`（§2.2 样本表列到第6节）→ 契约面禁写，本包零触碰，按 D5 dropped 登记。
- `server/acceptance/test_m3k1_schedule_producer.acceptance.py:220` 等测试 fixture 的六节表（`| 星期 | 第1节 | … | 第6节 |`）→ 是测试自建样本数据，不是 skill 口径，本包零改动。
- `server/deploy/openclaw-system-prompt.v7..v11.md` 的「第N节」泛称 → 历史版本文件，零触。
- 新 token `第7节 = 下午第三节课 = 兴趣课` 预期零冲突（全仓首次出现在 skill 面）。

## 9. exitCriteria 与责任分工

- SPA-X1..X5 见 §7 JSON `exitCriteria`（同文，不重列）。
- 责任分工：两份 SKILL.md 改写 + 新冻结件 = builder/fixer（Pod 内）；debt 修复段 + workstream 簿记 = integrator（scope-map 写槽已授）；ECS 部署 + live/真机复证 + debt 闭账 = 主线程部署轮（非 blocking）；合并 = supervisor 门 + 前置升级闸（low 不自动升级人类，照常）。

## 10. 非目标（越界即走扩单通道或回 /triage-change 重判）

`docs/contracts/**` 任何改动（含 §2.2 样本表第7节补齐）；`server/gateway/schedule.py`（解析 N-agnostic，无需改）；`server/deploy/manifest.yaml`（条目已在册）；`workspace-main/AGENTS.md`（已正确）；`openclaw-agents/**`、`openclaw-system-prompt.v*.md`；`kidpal-schedule-write` / `kidpal-schedule-health` 等其他 skill；TECH-261012 的 QSW-A5 live 验证与 `owner` 字段勘误；ARQ-261029 首页下划线（human 已裁不修）；firmware 任何面。

## 11. 测试纪律（硬约束）

- 不得只做「全文包含」断言：A1 锚到 `表列是` 那一行（防文末追加式假修）；A2/A3/A4 三条方向独立，不互替。
- 不得依赖 cwd：仓根一律由 `__file__` 推导（`Path(__file__).resolve().parents[1]` 至 repo root 的既有写法）。
- 文件缺失 = infra 红报出，不 `pytest.skip` 静默通过。
- 不改既有冻结件；红基线先录后实现。