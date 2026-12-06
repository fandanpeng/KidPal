# Review Packet

> 包 `261205-story-list-screen-y`（tech-debt-reduction lane B 末包；rigor=nano / riskTier=low / sourceType=regression / 固件）。收口方 = integrator（Step 4 范围圈定 + final r3 终审 + Step 3 docs-sync + Step 5 closeout）。承重判分位 = SLSY-X3 真机目检（human 持板）——**未履行不得 PASS / 不得合并**。

## Change Size
- Files changed（实现 + docs）：2 — `firmware/main/display/story_page.c`（1 文件），`docs/debt/tech/TECH-261105-p3-list-screen-label-clipped.md`（docs-sync append）；另有 taskpackage/current 制品与收尾件（plan/launch-card/pod-events/dispatch-progress/host-suite-evidence/verifier-evidence/verify-runs/docs-delta/review-packet/test-scope-final，非实现面）。
- Net diff（实现 + docs，base `9f674faf`）：`+12 / -1`。其中实现净改 = `story_page.c` `+1 / -1`（单常量）。
- Scope：`KSTORY_LIST_SCREEN_Y`（`story_page.c:67`）数值 `262 → 244` + 注释语义；`KSTORY_LIST_FOOTER_Y=226` 及其它常量、逻辑、文案、行流几何均未动。准入名单（changeManifest）= story_page.c + 该 debt 条目，实际非证据 diff 全部落在名单内。
- Split recommendation：无需拆分（单常量单文件，已是原子最小改动）。

## Verification Evidence
- Structural gates（final r3，`verifier-evidence/rounds/r3.json`）：`ok:true` / `observedGateExit:0`。10 闸全绿——taskpackage-required / change-manifest / firmware-build / contract-lint / acceptance-coverage / mutation-check / docs-sync / security / unit / acceptance。
  - **firmware-build = 真编译**（非降级 fail-open）：闸经 ESP-IDF venv（`idf5.5_py3.10_env` python + `idf_run.py`）跑 `ninja all`，exitCode 0、ok true（stdout 被 harness 截断至 ~16KB，无 error/FAILED 行）。启动卡原预估的「idf.py 不在 PATH ⇒ fail-open」未发生，实际拿到了真实设备固件编译绿。
  - **acceptance** = 结构性 oracle-pass（固件 acceptance files 4 个在盘、不静默跳过；on-target 验收真机/台架触发，本闸不担保实机已过）。
  - **unit** = scope 内 0 条可跑（firmware `.c` 测试在 Windows 扩展会话无 host-runner 可跑执行器 → 诚实绿跳过，对偶 state4 no-files 绿）。
  - mutation-check = nano 档跳过（判分位 = SLSY-A1 suiteGate + 真机目检 + 10c 白盒复核）。
- Acceptance/unit/api/ui/e2e（host 实跑，planner 量测，消费不自跑）：`344 Tests / 3 Failures / 0 Ignored`。3 红 = 既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/AB-A2/AB-A4（非本包责任，与 W0-2 冻结 floor 同型同数）；SLSY-A1 目标两族 `story_page_v2.acceptance.c`（SPV2-A2 分屏指示逐字 / SPV2-B1 真帧 / story_list_rows4 复用键）+ `story_typography.acceptance.c`（STY-A1/A7 + 列表分屏不随动 + 复用键守卫）**全 PASS、零新增红**。改动文件真实编译进 `host_infra_test.elf`。证见 `host-suite-evidence.md`。
- Security gate：securityReviewRequired=false，PASS（纯渲染坐标常量，无输入/权限/secret/网络面）。
- Docs sync：PASS；debt 条目 append「修复落地」段（status 维持 deferred），spec/契约零 diff（见 `docs-delta.md`）。
- 范围圈定：`test-scope-final.txt` 落盘 = 影响面圈定清单（detect_changes + impactedTests 种子合成，per-Pod 图索引可用、正常圈定未降级）；清单一行记入上列 r3 结果元数据锚。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| （无） | `story_page.c` 改动区无 `minimal:` 标记 | — | no-trigger |

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| （无） | — | — | 五轴语义 review 未检出 finding；结构闸全绿按纪律不复述为 finding | — | none |

## Five-Axis Review

- **1. Correctness（S-F2.1 AC1）**：改动把分屏指示绘制纵坐标从 262（与键帽条上沿重合、真机被裁）上移到 244，恢复「列表超一屏时底部显示『第 x 屏 · 共 y 屏』」的可见性。坐标依据可核：`font_puhui_14_1.line_height=18`，244+18=262 恰好贴键帽条上沿、footer 占 226..244，可容区间 `y∈[244,244]`，故 244 是该几何下唯一合法值（plan.md 坐标裁决）。文案与逐字形状、`screens>1` 触发逻辑、消费点 `story_page.c:1362` 均零改。判分位里「纵向不被裁切」这一半 host 探不到（host runner 不画键帽条），由 SLSY-X3 真机目检兜底——本 review 不越位替真机判 PASS。
- **2. Test quality（SLSY-A1 must-stay-green）**：suiteGate 语义 = 既有套件零新增红而非新增断言（plan 明确不新增齿，几何不变量齿会把 nano 推 Lite，本包不做）。host 实跑 344/3，目标两族全绿、3 红均既有存量美术锚，判别力成立：单常量改值未扰动 SPV2-A2 逐字 / SPV2-B1 真帧 / STY-A1/A7 现有断言。impactedTests 种子两族 + 共享 seam story_cover_nav 均入 scope 圈定。
- **3. Contract/boundary safety**：`docs/contracts/**` 零 diff、spec 零 diff（`git diff --name-only 9f674faf -- docs/contracts/ docs/requirements.md docs/architecture.md` 空）；无 wire / events / shared types 漂移；逃生门 `NO_CONTRACT_CHANGE`。实际非证据 diff ⊆ changeManifest（story_page.c + debt 条目）。
- **4. Operability/security**：纯设备端渲染坐标值改动，无 ErrorEnvelope / correlationId / 权限 / 输入 / secret / 日志面；security gate PASS（securityReviewRequired=false）。可运维性零影响。
- **5. Maintainability/simplicity**：单常量 + 注释，局部、易懂、无过早抽象、无重复实现；消费点经宏名引用（`story_page.c:1362`）无硬编码 262，改动面收敛为一行宏定义。无过度设计，无 simplification tag 命中。

## 白盒复核（10c，nano 档强制；architect 结论 = PASS（白盒层），逐条核实际 diff vs 意图 vs manifest）

> 承接 architect 10c 白盒复核结论：**PASS（白盒层）**——是所说事 + 无出界 + 覆盖申报属实；**但最终验收 PASS 挂起待 SLSY-X3 真机目检**（本结论非 merge 放行）。

- **① 改的是不是这件事**：PASS。实际 diff = `story_page.c:67` `KSTORY_LIST_SCREEN_Y` `262→244`（+ 注释语义），即 plan.md「改动意图」所指同一符号同一值；消费点 `story_page.c:1362` `ksy_label(scr, sbuf, LV_HOR_RES/2-60, KSTORY_LIST_SCREEN_Y, ...)` 直接引用该宏、无硬编码残留。与意图一致。
- **② 有无顺手出界**：PASS（无出界）。diff 仅一行宏定义；`KSTORY_LIST_FOOTER_Y=226`、其它常量、行流几何、文案、逻辑、`screens>1` 触发均未动。未预防性改 footer（回退方案两常量属出界、本包不做）。实际非证据 diff ⊆ changeManifest。
- **③ 覆盖态申报属实**：PASS。plan 申报「目标区域有既有齿但只覆盖文案与在世、不覆盖纵向位置」「host runner 不画键帽条故探不到裁切」——与 host 实跑 344/3（两族绿、纵向位置无断言）一致；「不被键帽条裁切」半无齿可覆盖，交由 human 真机目检兜底，未虚报为零风险。
- **结论**：白盒层 PASS；**最终验收 PASS 待 SLSY-X3 真机目检**——列表 ≥2 屏（16 条）时「第 x 屏 · 共 y 屏」完整可见、不被键帽条上沿 262 裁切、不与 footer 粘连、翻屏随动。未履行前本包不得 PASS / 不得合并。

## 设备轮证据
- 结论：**none**（`deviceOutcome.userVisible=false`，见 launch-card 验证形态申报）。`story_page.c` 属 host 可编译单元，不在 `deviceOutcome.hostUncompilablePaths` 登记集，未触发设备轮硬门。真机可见性判分位 = SLSY-X3 **人工合并前目检**（human 持板），不属设备轮证据硬门；目检结果待 human 回填。

## Residual Risk
- **Known limitation**：host runner 不画键帽条，纵向可见性缺陷（撞键帽条上沿裁切）host 齿结构性探不到——本包修复是否正确最终只能由真机目检确认；host 侧仅证「透明编译 + 既有两族零新增红」。
- **Follow-up recommended**：可选几何不变量齿 `KSTORY_LIST_SCREEN_Y + 18 <= 262`——加入会把本 nano 推 Lite，本包不做，作为后续候选（已在 debt 条目「修复落地」段记 follow-up）。
- **Human decision needed**：**SLSY-X3 真机目检**（human 持板，故事列表 ≥2 屏 16 条场景）——这是本包承重判分位与合并前门；目检 PASS 后由主线程翻 debt closed + 跑 `debt-render` 归位，再交 supervisor 合并门。本 Review Packet 不替代该目检。
- **decisionCoverage 中 `landsIn: dropped` 且 `reason: risk-accepted` 条目**：无（本包 taskpackage 无 `decisionCoverage` 字段、无 dropped/risk-accepted 项）。