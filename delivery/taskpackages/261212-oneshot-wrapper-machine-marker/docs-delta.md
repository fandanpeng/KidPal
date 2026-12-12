# docs-delta · 261212-oneshot-wrapper-machine-marker

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 契约面 / 架构面 / 需求面的文档漂移与同步落点。**本包 docs-sync 责任 = integrator**（`docsOwner: integrator`）；spec 面（`docs/architecture.md` / `docs/requirements.md`）本包**零写权、零 diff**——其过时描述另起独立批次同步（逐条见 ④）。
> 包级 diff base ref = `9dc8c89640b021b9637bda6401b28d9ab895711b`（立包提交，非 main）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2,r3}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，server 代码）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `server/gateway/front/front_app.py` | 修改（+48/−6 附近；新增模块级常量 `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"` + 写侧防护函数 `_strip_oneshot_machine_marker`；两处一次性回合消息拼装（整理回合 `_organize_and_archive`、卡壳引导回合 `_story_guide_round`）并入标记常量；回复侧在「播报 / 切标题正文 / 落盘」前剥标记）。不改函数签名、仍携 `user=<device_id>` | 本体注释 + 常量单一源；debt `TECH-261026` 方案 A 落代码段（见 ⑤） |

## ② 测试面（changeManifest 内）

| 路径 | 性质 |
|---|---|
| `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py` | 新增（冻结件 OMM-A1..A6：机械可区分 / 非文末追加式 / 素材含相似字面不错切 / 标记不进入面向孩子的输出〔归档故事 + 引导播报两面〕/ 回复消费链未变 / 两条历史约束不被推翻）——acceptance-author 冻结，builder/fixer/integrator 只读禁改断言语义 |
| `server/acceptance/test_261022_memory_isolation.acceptance.py` | 修改（re-anchor；K3 两包装常量 `K3_ONESHOT_ORGANIZE_WRAP` / `K3_ONESHOT_GUIDE_WRAP` 随包装换代重锚，新增 `K3_ONESHOT_MACHINE_MARKER` 字面写测试内、不从 front_app 导入；三处整条消息逐字相等断言〔①整理 / ②引导 / ④空制品回退〕**强度不变**、非降级成「包含标记」；device-id 缺席降级路径断言不动）——归 acceptance-author 显式换代，非静默放宽 |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- `docs/contracts/**` 零 diff。本包只改 front 内部一次性回合 user 消息的文字包装与回复侧剥离，不触 wire、不触设备（该消息只送 OpenClaw、不下发设备）、不触契约钉定的 `user=<device_id>` 携带语义。architect-reviewer 2026-12-12 四分类 = `NO_CONTRACT_CHANGE`。

## ④ 架构面 / 需求面过时面（本包**零写权、零 diff**，逐条列全并指明去向）

> 行号以 integrator 2026-12-12 实读现文核对（`docs/architecture.md:429-450` / `:197-201`，`docs/requirements.md:635-640` / `:952-956`），与 plan §3 所列一致、未漂移。

| 路径:行 | 现在的过时内容 | 为何过时 | 去向 |
|---|---|---|---|
| `docs/architecture.md:431` | 回合 1（卡壳引导）行逐字引用了旧包装「孩子到目前为止讲的内容：…\n\n孩子停顿了，请按指令给一句轻声引导。」 | 现包装在指令句前并入 `_ONESHOT_MACHINE_MARKER`、与指令句同行 | 后续**架构面** `/arch-change` 批次同步（本包零写权） |
| `docs/architecture.md:432` | 回合 2（忠实整理）行逐字引用了旧包装「孩子讲的内容：…\n\n请按指令把这段话忠实整理成一篇。」 | 同上（现包装并入标记） | 后续**架构面** `/arch-change` 批次同步 |
| `docs/architecture.md:446` | 残余（四）「包装指令被抽成过程性结论」：处置状态「当前处理 = 运营面定期清理；机制修复另行立项」，并引 `front_app.py:409-410` / `:848-849` 旧行号 | 机制修复（方案 A）已落实现并冻结验收；行号已漂移（实际拼装在 `_organize_and_archive` / `_story_guide_round` 内） | 后续**架构面** `/arch-change` 批次同步（处置状态 + 行号刷新） |
| `docs/requirements.md:637` | S-F5.1 补充规则「已知残余」句：「指令部分可能被抽成关于孩子的过程性结论（当前处理方式 = 运营面定期清理，机制修复另行立项）」 | 机制修复（方案 A）已落实现；成效待 live 抽检，但「机制修复另行立项」字样已过时 | 后续**需求面** `/requirement-change` 档 1 批次同步（机制修复落地状态与 live 抽检挂点） |
| `docs/architecture.md:199` | front 网关组件行（「§6.7 按内容归属：孩子原话照常参与记忆，包装指令与模型回复的残余见该节残余申报」） | **不需改**——纯指针行，指向 §6.7 残余申报，本身不引用包装字面或机制修复状态 | none（维持现状） |
| `docs/requirements.md:954` | 版本记录行 v1.69（只追加不改写） | **不需改**——历史版本记录 append-only，不随现状修订 | none（维持现状） |

- **去向明确**：以上四处过时面归后续**独立**架构面（`/arch-change` 主路径）与需求面（`/requirement-change` 档 1）批次；本包对 `docs/architecture.md`、`docs/requirements.md` 零写权，**两份 spec 文件本包零 diff**（`git diff 9dc8c896 -- docs/architecture.md docs/requirements.md` 为空）。
- 先例 = `261024-oneshot-user-uniformity`：实现包列举过时规格面，后续规格面批次同步。

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md` | 正文 append「方案 A 落代码段」（human 2026-12-12 裁决、包 changeId、离线验收证据摘要、成效待部署后约 7 天线上抽检）；**status 维持 `deferred`、closed / closedBy 不填**（合并 ≠ 部署，live 门只认 live 证据） | integrator（本包已落） |
| `docs/debt/tech/INDEX.md` | `debt-render.mjs` 再生（生成件，不手改）——本次 status 未变，渲染器报「未变」，无需改动 | integrator（已跑，未变） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | W3 项 12 追加进展注记（实现与离线验收已落、live 抽检待部署轮） | integrator（本包已落） |
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（包 / 成果 / 验证口径 / 停等位 = live 抽检） | integrator（本包已落） |
| `delivery/workstreams/device-memory-overhaul/progress.md` | append 本包交付段（记忆写入 seam 实现面 + 停等位 + 规格过时面去向） | integrator（本包已落） |
| spine imp anchors 回填（跨面变更在册时） | 主线程按退出报告回写 | **主线程**（integrator 按边界不写 spine / delivery/intake） |
| live 抽检证据（§5 判据） | 部署后追加回 `TECH-261026` 并翻 closed | **主线程 + human**（部署轮） |

## ⑥ 残余风险

见 `review-packet.md`「Residual Risk」节。要点：方案 A 成效（deriver 是否停止派生过程性结论）离线不可证、只可线上抽检；`decisionCoverage` 的 `D5` 为 `landsIn: dropped` + `reason` 以 `risk-accepted` 开头（不清理已入库过程性结论存量），其 human 接受依据一并列于 review-packet Residual Risk。

## 结论

本包 docs-sync 仅涉 `docs/debt/tech/TECH-261026` 方案 A 落代码段 + debt-render 再生（未变）+ 两 workstream 簿记（三件）；契约面零改动（NO_CONTRACT_CHANGE），架构 / 需求两份 spec 本包**零 diff**、四处过时面归后续独立批次（见 ④）。docs-sync 闸 scoped r2 绿、final r3 绿（见 `verifier-evidence/rounds/r3.json`）。