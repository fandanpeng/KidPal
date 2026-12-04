---
id: ARQ-261201-oq3-structural-items-in-device-outcome-marker
title: 冻结验收件把结构断言申报成 device-outcome（SEI-A1..A4），制造一条真机原理上不可满足的设备轮义务；且只删 device-outcome 会留下「有申报、无条目」的未定义形态
domain: gov
status: deferred
severity: SHOULD
owner: /triage-change（实现面 ②Lite，执行者 acceptance-author）+ 主线程（保护面一行，随下个触 deviceOutcomeGate 的 /gov-change 批）
trigger: human 决定执行 OQ3 修正时。硬前置 = 261128-pfd-cloud-deduct（W1）已合并，且其时不得有 Pod 正在 dev/pod-m2 上运行（该 Pod 的 changeManifest 无 firmware 面，多出本件会红它的 change-manifest-check）
opened: 2026-12-01
closed: ""
closedBy: ""
paths: ["firmware/main/test/session_end_intent_longretry.acceptance.c", ".claude/verify-gates.json"]
source: ["delivery/review/261129-gov-review-device-outcome-marker-scoping/events.jsonl seq=20（human 裁定）", "delivery/review/261129-gov-review-device-outcome-marker-scoping/events.jsonl seq=15（被 seq=20 撤销的前一裁定）", "delivery/taskpackages/261117-session-end-intent-longretry/device-round-evidence.md", ".claude/agents/acceptance-author.md:36（marker 归属书写约定）", "delivery/taskpackages/261117-session-end-intent-longretry/launch-card.md:6（userVisible:true 自带两条 ref）"]
---

**问题陈述**：`firmware/main/test/session_end_intent_longretry.acceptance.c:7` 的申报行 `device-outcome: SEI-A1 SEI-A2 SEI-A3 SEI-A4` 把四条 `[structural]` 断言申报成设备可观测结果。四条断言体全部是 host 侧读源码文本的静态检查（`:434`/`:467`/`:534`/`:599`/`:703` 的 TEST_CASE tag 逐字带 `[structural]`；断言用 `sei_count_in_slice` / `sei_region_between` / `sei_member_fn` 计数与位序），真机上没有对应可观测量。该文件自己的强度申报块（`:72-107`）早就把四条定性为「源锚代理 / 机制级」，并写明行为本体归真机轮 B 的 B1 / B4 / B7 / B8 —— 即 `:7` 与文件自身已冻结的定性互相矛盾。

**实证**：261117 的真机轮 `device-round-evidence.md` 只有三项 PASS —— SEI-A1（human-visual，「拜拜」后会话来结束）、`docs/requirements.md#S-F1.4`（kplog）、SCR-A8（kplog）。SEI-A2 / A3 / A4 零目击，当时如实记 NOT_RUN 转合并后观察。故该行申报的六条 ref 里有三条从未证过、且真机原理上不可证。

**human 裁定（两次，后者撤销前者）**：

1. 2026-12-01 早先裁「补真机目击」（`events.jsonl` seq=15）—— 发现四条皆为结构断言后撤回。
2. 2026-12-01 重裁（`events.jsonl` seq=20）逐字「**改对 marker：把结构条目从 device-outcome 里摸掉**」。
3. 2026-12-01 追加一句「起一个最小档的包把它改掉吧，或者看 architect 会不会评估出直接改」。**注意：这一句是索取评估，不构成 AGENTS.md Hard Rule 所指「human 明确说跳过流程」的例外援引**；① 直接修若要走，须另取一句明确授权并落 `human-decision` pod-event 如实记「跳过流程」。

**已定形态（2026-12-01 architect 比例化 review 结论，本条按此执行，不再重新论证）**：

- **档位 = ② 单包 Lite。** ⓪ nano 机械不可行：nano 的执行者是 fixer，而 `scope-map` 里 builder / fixer 的 deny 均含 `**/*.acceptance.c`，且 nano 显式豁免 Step 8 与 `acceptanceTestsFile`；要让 nano 跑通就得改 scope-map 或改 nano 档定义 = 治理变更，为四行注释开治理批不成比例。① 直接修机械不可合并：前置升级闸在 changeId 既无 taskpackage 也无 review 目录时报 `kind='unknown'` → BLOCK，除非 diff 全落账本前缀，而 `firmware/**` 明确不在允许集。Lite 保留 Step 8，执行者为 `acceptance-author`（`scope-map` 中唯一 allow `firmware/**/*.acceptance.c` 的 agent）。
- **改法 = 三行全删（`:7`、`:8`、`:9`）**，并修掉 `:10` 开头的「（成对申报；」悬挂片段。理由：`acceptance-author.md:36` 要求 marker 只在「声明用户可见结果**且**实现落 host 不可编面」时写、两者成对；只删 device-outcome 留 host-uncompilable-path 是闸没有设计过的形状（见下「两处事实订正」）。
- **新建 REVISION LOG 节**（该文件当前无此节），必含五件：① human 裁定原话 + `events.jsonl` seq=20 出处（注明撤销 seq=15）；② 被删三行原文逐字；③ 理由一句（四条 TEST_CASE 全带 `[structural]`，与文件强度申报块的定性一致）；④ 诚实声明本次修订落在 `DEV-GOVERNANCE.md` §6 tighten-only 窗口之外（删除行 ≠ 0）、授权载体是 human 裁定而非 §6，**且不得写「§6 机器闸 PASS」——该机器闸经检索并不存在，只有闸脚本 `:541` 的一句注释**；⑤ 判据实测结果。
- **实现陷阱（不写进派发书就会当场复发本缺陷）**：闸 `:540` 扫全文每一行、不只扫文件头。新建 REVISION LOG 里凡提到 marker 字面**必须用反引号包裹**；裸写会被 T2a 正则（`:552`）当活申报重新解析出来。`session_channel_resident.acceptance.c:1753-1754` 踩过同一个坑（`verify-gates.json` 该行 note 有记）。
- **验收判据（四条，均已给基线）**：① marker 解析归零探测——改后 `acceptanceDeviceMarkers` 对 `261117` / `261128-pfd-device-confirm` / 任一探针 changeId，在「真归属表」与「空归属表」两态下**六行全部**为 `refs:[] paths:[] inherited:[] rejected:0 advisories:0`（空表那组为空 = 证明新形态不依赖归属表）；② 剩余 `device-outcome:` / `host-uncompilable-path:` 命中必须全部在反引号内；③ `pre-merge-escalation-gate.mjs --self-check` 逐字 `pass:132 fail:0 total:132 ok:true`（改前基线已实跑；夹具在 `mkdtempSync` 临时目录内自建，真文件改动结构上不可能破它，跑它作 canary）；④ host 套件逐字 `327 Tests / 3 Failures / 0 Ignored`、exit 3，3 红仍是 `p1_auxbar_style.acceptance.c` 的 AB-A1/AB-A2/AB-A4。
- **diff 卫生**：删除行必须恰为上述三行 +「成对申报；」片段；新增行必须全部落在新建 REVISION LOG 内。零删除于任何 TEST_CASE 体、`coverage:` 注释、`[S1]`-`[S5]` 离线契约块、强度申报块、变异敏感点块、RED baseline 块。`delivery/taskpackages/261117-session-end-intent-longretry/` 必须零 diff（SEI-A1 那条真机 PASS 记录不得被抹）。

**两处事实订正（主线程初判有误，以本条为准）**：

1. **`:607` 的 BLOCK 不落在 261117 身上。** 主线程初判「只删 device-outcome → 属主包 `requiredRefs` 为空 → BLOCK」。实测否：`requiredRefs` 是 `declaredVisible ? declared.acceptanceRefs : []` 与 `markerRefs` 的并集，而 `delivery/taskpackages/261117-session-end-intent-longretry/launch-card.md:6` 申报 `userVisible:true` 且自带 `docs/requirements.md#S-F1.4` 与 `docs/requirements.md#§2.1` 两条 ref，二者在证据件里都有合法 PASS。故 261117 在三态对照下均零 marker 相关 reason。**该 BLOCK 的真实落点是「未来任何绑定该件的包」**：若只删 device-outcome、留两条 host-uncompilable-path，则 `hasAcceptanceDeclaration` 恒真 → `required=true` → `requiredRefs` 半边已掏空 → 报 `device-outcome-acceptance-refs-empty`，而这条无法靠补目击满足（没有 ref 可补），是纯死路。这正是「三行全删」而不只删一行的机械依据。
2. **host 面基线不是「327 通过」，是 `327 Tests / 3 Failures / 0 Ignored`、exit 3。** 3 红为上游先存红（`p1_auxbar_style.acceptance.c` 的 AB-A1 `ic_batt_15` / AB-A2 `ic_thermo_12` / AB-A4 `ic_wifi_14`）。判据写成「327 通过」会让执行者把 3 红误当回归。

**连带项（本条的第二义务，可与主义务同批或随后单独处理）**：`.claude/verify-gates.json` 的 `deviceOutcomeGate.markerOwnership` 里 `session_end_intent_longretry.acceptance.c → 261117-session-end-intent-longretry` 一行，在主义务落地后变成三重问题——① **死数据**：查行与取 owner 都发生在闸 `:557` 的 `continue` 之前，marker 全删后永不被消费（真表/空表两态实测结果逐字相同）；② **note 变假话**：该行 note 逐字断言 `:7` 有四个 ref、`:8`/`:9` 有两条 path，改后全不存在，保护面数据文件里留一条可被证伪的事实断言；③ **向松地雷**：归属是文件级粒度（闸 `:535` 注释自陈），若将来任何包往这个共享冻结件新增自己的 device-outcome marker，该行会把新 marker 判给 261117，而归属核验三条全过 → 新 marker 判为继承、**不绑定它的真实作者包**，那个包静默逃掉自己的真机轮——与 261129 批「失效方向单向向严」的设计不变量方向相反。删掉该行即恢复 fail-closed 缺省（缺行 → 绑定当前包）。**不要捆进主义务的 Lite 包**（`verify-gates.json` 属保护面 G3，改它要走 `/gov-change` + 主线程落地），建议随下一个触 `deviceOutcomeGate` 的治理批一并处理；若届时两项已分离，本条应拆成两条。
**临时风险有界**：地雷只在「有人往该件新增 marker」时才炸，而 `acceptance-author.md:36` 已要求作者写 marker 时查归属表，构成既有约定兜底。具体暴露面 = `261128-pfd-device-confirm`（现为 Draft）将来若把该件升进 `acceptanceTestsFile[]` 并写自己的 marker。

**落地时序硬约束**：2026-12-01 22:57–22:58 CST 起，Workstream `261128-points-freeform-deduct` 的 W1 `261128-pfd-cloud-deduct`（rigor full）planner Pod 在 `C:/AI/KidPal-pod-m2` / `dev/pod-m2` 上运行。该 Pod 的 changeManifest 19 件、firmware 面 0 件，故**本件在它运行期间裸落同分支会红它的 `change-manifest-check`**。本义务必须在 W1 合并之后起包，或另开 worktree / 分支。

**不产生新漏判（已核）**：设备轮义务三条互相独立的触发源中，本次只移除第三条（验收件 marker）。① launch-card 的 `deviceOutcome` 申报不动；② diff 驱动的 `touched` = `sourceDiffPaths ∩ 已登记 hostUncompilablePaths` 不动——任何改 `application.cc` / `mcp_server.cc` 的包照旧被要求申报（`261128-pfd-device-confirm` 的 changeManifest 已含这两件，其真机轮义务与本件 marker 无关，这是「删 marker 不削弱其义务」的实读证据）。丢掉的只有「marker 推翻虚假 `userVisible:false` 申报」这一 tripwire，且仅对把该件列入 `acceptanceTestsFile[]` 的包生效；它今天已因归属表对所有后包继承而不生效，且其要求的 SEI-A2/A3/A4 本身不可满足，属 261129 批要治的同类病灶。

**对既有冻结证据的影响（须在本次批记录中显式注一句）**：`delivery/review/261129-gov-review-device-outcome-marker-scoping/PROPOSAL.md` 与 `implementation-verification.json` 断言「四个 owner 包对自身件全部 `binds=true` 且 refs 正确（含 `SEI-A1..A4`）」。改后该断言对本件不再可复现——对 append-only 冻结证据可接受（它记录落地当时的真相），但须注明它不是活不变量。