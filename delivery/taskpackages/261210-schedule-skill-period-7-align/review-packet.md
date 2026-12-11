# Review Packet · 261210-schedule-skill-period-7-align

> rigor=lite · riskTier=low · sourceType=maintenance · workstream=m3-schedule · 包级 diff base ref `71aee584`（启动卡）。
> 上游 = `docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale`（W2 项 8 P2）。human 2026-12-10 裁「不修 P1，只做 P2」。
> 本件 = closeout blocking 二人件之一；配 `docs-delta.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。

## Change Size

- **Files changed**：
  - 实现面：2 份 `server/deploy/openclaw-skills/{workspace-kidpal,workspace-main}/kidpal-schedule-answer/SKILL.md` 各 1 行改写（第 2 步枚举行）；新增冻结件 `server/acceptance/test_schedule_skill_period_align.acceptance.py`（297 行）。
  - docs-sync 簿记面：`docs/debt/tech/TECH-261030-…md`（+9 行修复段）、`delivery/workstreams/tech-debt-reduction/{task_plan.md,progress.md}`、`delivery/workstreams/m3-schedule/progress.md`（+26/−2 合计，含 hook 机械再生的 `delivery/workstreams/INDEX.md`）。
- **Net diff**：tracked SKILL.md = `2 insertions(+) / 2 deletions(−)`；新冻结件 = 297 行新增；docs/workstream = `+26 / −2`。
- **Scope**：server-only 纯文案对齐 + 冻结验收 + docs/workstream 簿记。**零 firmware / 零契约 / 零需求 / 零架构 / 零 wire / 零 manifest 改**（部署走既有两条 verify=md5 条目）。
- **Split recommendation**：不拆。单一来源（一条 debt）、单一 owning 面（两份 skill 文本）、一轮可收；Lite 五判据全中。

## Verification Evidence

- **Structural gates（final r2）**：
  - `firmware-build` PASS —— 真编译（venv + idf_run.py wrapper），`xiaozhi.bin` 0x32a700 bytes / 8% free，镜像生成成功。**注**：本包固件面零 diff；此闸为 final 相位恒跑的结构闸，构建过程对 `firmware/sdkconfig` 的装饰空节副写入不进本包提交（已知 debt `TECH-261014-sdkconfig-decorative-empty-section`）。
  - `contract-lint` PASS —— 唯一告警为既有历史断链（`260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md` 相对链接，与本包无关）。
- **Acceptance / unit（final r2，`--scope-file` 影响面圈定）**：
  - 冻结件 `test_schedule_skill_period_align.acceptance.py` SPA-A1..A5 **5/5 绿**（`python -m pytest -q --import-mode=importlib -m "not live"` 实跑）。
  - acceptance 闸按 41 件圈定清单求交真跑；server 全量 acceptance 离线基线 **543 passed / 0 failed / 9 deselected / 45 subtests passed**（冻结前 538 + 5 条 SPA，零新增红）。
  - 圈定依据见 `test-scope-final.txt`：detect_changes(project=C-AI-KidPal-pod-m2, since base 71aee584) blast radius impacted_total=0（纯文本 + 测试，无代码调用方）→ 映射测试由内容读取面（读 SKILL 文本/目录的静态语义件）+ seed「全量 acceptance 基线 must-stay-green」合成。per-Pod 图索引可用，正常圈定未降级。
- **Security gate**：`securityReviewRequired=false` → skipped-pass（纯文本，无权限/secret/输入面）。
- **changeManifest 对账（final r2 change-manifest PASS）**：对账面（`firmware/**` + `server/**`）实际改动 = 2 份 SKILL.md（单行）+ 新冻结件，**全部在 changeManifest 内**（`manifestSize=8` / `reconciledFaceCount=3`）；零清单外实现面文件。docs/workstream 簿记面属豁免面、且亦在 manifest 显式列入。`firmware/sdkconfig` 构建副作用**未入提交**（已 `git checkout` 还原，非本包行为）。
- **Mutation check**：skipped —— 交付物即文本本身，断言直读仓内文本两态（改前 4F1P 红 / 改后 5P 绿）天然构成变异证据；口径同 261023-agents-md-static-semantics-alignment。
- **Docs sync**：PASS —— `docs-delta.md` 逐条；TECH-261030 正文 append 修复段（status 维持 deferred、不翻 closed），两 workstream 进度 + task_plan 销账注记，debt INDEX 机械再生（未变）。
- **Verifier fact**：scoped `verifier-evidence/rounds/r1.json`（`ok:true`，7 闸绿）+ final `verifier-evidence/rounds/r2.json`（`ok:true`，全闸绿；`verifier-evidence-check.mjs --phase final --round 2` 核验见回执）。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 无 `minimal:` 标记命中 | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| — | — | — | 无 BLOCKING / 无 SHOULD / 无 NIT 命中（gate 全绿 + 五轴语义 review 无缺陷） | — | — |

## Five-Axis Review

1. **Correctness**：两份 SKILL.md 第 2 步枚举行由 `第1节…第6节` 改为 `第1节…第7节`，并追平 live 口径补「第7节 = 下午第三节课 = 兴趣课」映射；满足 debt 声明的取数范围缺陷（周一/二/四第7节=兴趣课/足球不再被当表外）。映射句**不写死具体课程**（体育课/足球以 `schedule.md` 为准），避免换课时成第二事实源；周三/周五第7节空由 schedule.md 空单元格自然承载。SPA-A1 行锚 + A2 全文负锚 + A3 单源守卫 + A4 第三份副本守卫 + A5 结构在场，逐条钉住设计态，断言真实文本两态。
2. **Test quality**：SPA 五齿方向独立不互替——A1 行级（防文末追加式假修）、A2 全文撤净、A3 恰一处（防双源）、A4 全目录聚合（防第三份副本残留）+ `workspace-main/AGENTS.md` 参照正锚 must-stay-green、A5 防第2步挪出流程结构。冻结件路径由 `__file__` 推导仓根（不依赖 cwd），文件缺失=infra 红不 skip。红基线 4F1P → 绿 5P，零 collection error。**已知盲区**：LLM 行为遵循度 offline 不可机判，归部署轮（下节申报）。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff（B1 网格结构「星期 × 第N节」N-agnostic、§1.6 答复格式不涉节数）；需求/架构零 diff；D5（§2.2 样本表停在第6节，示例陈旧）显式 dropped、不在本包。无 events/tools/shared-types 漂移。
4. **Operability/security**：纯文本 skill，无 ErrorEnvelope / correlationId / 权限 / secret / 输入面；部署复用既有 `deploy.sh`/`verify-deploy.sh`（verify=md5），无新增运维面。
5. **Maintainability/simplicity**：改动局部——每份文件 1 行、同源口径逐字一致；新冻结件与同型先例（261023 静态语义件）同形态；无过早抽象、无重复实现。deletion test：`第7节` 映射句进 skill 文本使模型取数范围与 live 网格对齐，删之则缺陷回归——非空壳。

## 白盒复核（White-box）

`n/a（rigor=lite）` —— 白盒取证（逐符号覆盖率 / 变异实证 / 逐路径审计）是 nano 档取值；本包 rigor=lite 非 nano，且交付物为纯文本断言型（断言直读仓内文本两态即天然变异证据），无白盒取证面。

## Residual Risk

- **Known limitation（offline 盲区）**：LLM 遵循度（模型是否据新措辞把第7节取进「明天有什么课」/「下午第三节课」）offline 不可机判 → 主线程部署轮真机 / QQ 复证（SPA-X5，非 blocking 本包合并）。
- **Known limitation（示例陈旧，已登记 dropped）**：契约 §2.2 样本表只列到第6节（D5）。示例陈旧、`schedule.py` 网格解析 N-agnostic，不影响解析语义；建议主线程登记 contract 域 debt，等下次契约门顺带改。
- **Known limitation（构建副作用，非本包问题）**：final firmware-build 重写 `firmware/sdkconfig` 装饰空节（`TECH-261014-sdkconfig-decorative-empty-section`）——**已排除出本包提交**，非本包行为。
- **`decisionCoverage` 中 `landsIn:dropped` 且 `reason` 以 `risk-accepted` 开头条目**：**none**（D5 dropped 的 reason 为「契约面禁写 + 示例陈旧」，非 risk-accepted）。
- **Follow-up recommended**：ECS `deploy.sh` 铺设两处 live 副本 → `verify-deploy.sh` md5 回绿 → 真机/QQ 问一轮课表（含第7节）复证 → 按 SPA-X3 翻 debt closed（主线程部署轮）。
- **Human decision needed**：合并门无（low tier 走机械 supervisor 闸 + 前置升级闸）；live 复证归部署轮 human 持板。

## 两节（workstream=m3-schedule 强制）

### demo 对账行

- **demo 证据形态**：本包离线证据形态 —— 冻结件 `test_schedule_skill_period_align.acceptance.py` 5/5 绿 pytest 输出 + server 全量 acceptance 543 passed / 0 failed 基线（相对冻结前 538 +5，零新增红）。
- **与 roadmap §3 效果段一致性**：roadmap §3 `M3-K3` 效果 = 「随口问『明天有什么课』答复跟百科问答一样在问答框里给（含备注带物读回）」；本包把两份 skill 取数范围追平 **live 七节网格** + 补「第7节 = 兴趣课」映射，正是该效果的前置**文本等价条件**。结论：**skill 文本已正确指示模型取到第7节，offline 侧等价条件就位且机判绿；真机效果（模型实测取到第7节/足球）归主线程部署轮真机 · QQ 复证**——offline 能证的（文本就位）已证，不能证的（LLM 遵循）已如实申报。

### 未覆盖面申报（对照 acceptance[] + 引用契约条目 + roadmap §3 效果段）

| 面 / 条目 | 设计性质 | 现状 | 去向 |
|---|---|---|---|
| SPA-A1..A5（两份 skill 取数范围 + 映射 + 副本守卫 + 结构） | offline 纯文本断言 | 冻结件 5/5 绿 | 已覆盖，无缺口 |
| D5（契约 §2.2 样本表停第6节） | dropped（本包不修） | 示例陈旧不改，解析 N-agnostic | 主线程登记 contract debt / 下次契约门 |
| SPA-X5（ECS 两处副本 + verify-deploy md5 + 真机/QQ 课表复证） | live（offline 不可机判） | 未跑（非 blocking 本包合并） | 主线程部署轮（human 持板） |
| roadmap §3「问课表答复含第7节」的 LLM 遵循度 | 行为 seam（静态文本 → 模型取数） | 文本等价条件已就位；模型遵循未验 | 部署轮真机/QQ 复证（SPA-X5） |

> 零隐式缺口：上表逐条给出「设计性质 + 现状 + 去向」，无「未申报的未跑面」。offline 侧唯一的性质盲区（LLM 遵循度）与 live 面（部署 + 复证）均已显式申报并指向主线程部署轮。