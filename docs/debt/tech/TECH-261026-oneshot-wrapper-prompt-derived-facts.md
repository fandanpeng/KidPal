---
id: TECH-261026-oneshot-wrapper-prompt-derived-facts
title: 设备流程回合的「机器包装指令」随孩子原话一起以 owner 身份入库，被 deriver 抽成「孩子要求整理成文」的过程性结论
domain: tech
status: deferred
severity: SHOULD
owner: dev-loop（实现候选）+ 主线程（清理运维轮）+ architect（上游提报形态）
trigger: 下一次动记忆管线（抽取策略 / honcho 插件版本升级 / 需求面记忆口径再评）时一并裁；或运营面观察到该族结论再次挤占画像窗口时
opened: 2026-10-26
closed: ""
closedBy: ""
paths:
  - server/gateway/front/front_app.py
  - server/deploy/honcho/
  - server/deploy/261022-openclaw-honcho-plugin/
source: "需求面批 261025-spec-reconciliation-memory-writing-scope 的可行性核实（architect 2026-10-26 核实报告，逐条对实现与 live 数据）；live 实证 = Honcho documents 表 owner 侧 6 条过程性结论（说明见正文）；源消息形态 = front_app.py:409-410 与 :848-849 的恒定包装模板"
handoff: "机制修复 → dev-loop（候选路线见正文，需 human 选路）；上游提报 → architect 起草 issue 形态；运营清理 → 主线程运维轮"
---

**证据**（2026-10-26 live 实测 + 代码定位）：

1. **源消息形态**：front 的两条一次性回合把「机器指令」与「孩子原话」拼成**一条 user 消息**——整理回合 `f"孩子讲的内容：\n{material}\n\n请按指令把这段话忠实整理成一篇。"`（`server/gateway/front/front_app.py:409-410`）、引导回合 `f"孩子到目前为止讲的内容：\n{spoken}\n\n孩子停顿了，请按指令给一句轻声引导。"`（同文件 `:848-849`）。后半句是常量，机器/孩子边界在源头 100% 可分离。
2. **归属机制**：该消息以 `role=user`、`peer_name=owner` 入库（经 `provider.py` 的 `user=<device_id>` 透传落设备 session 键族），deriver 的观察者扇出是**按 role 而非 authorship**——owner 的 user 消息扇出到 `(owner, owner)` 与 `(agent-kidpal, owner)` 两个「关于孩子」的结论集合。
3. **live 实证**：owner 侧存在 6 条过程性结论，全部由包装指令派生：
   `owner asks agent-kidpal to faithfully organize one passage of the child's speech into an article.`（2026-10-24 11:30）
   `On 2026-10-22, owner instructed the agent to faithfully organize into an article the child's account of making rubber-clay crafts.` 等（同日 11:29/11:21，共 5 条）。
   按 created_at 倒序排名分别为第 **35 / 38 / 52 / 63 / 66 / 69** 位，**全部落在最近 100 条输入窗口内**（owner 侧结论总数 404 条）。
4. **不是偶发**：多数由 **backfill** 重新灌入 10-20 / 10-22 的整理回合后派生（documents.created_at 为 10-24，内容指向 10-20/10-22），说明历史语料同样携带该形态。
5. **三个环节都无处置通道**（2026-10-26 核查）：① 发送前不能删——R2 已实证 request 级 system 不被模型跟随后，指令必须留在 user 消息里，否则整理产出退化；② 采集时不能裁——honcho 插件 `noisePatterns` 只支持整条丢（当初整条丢导致孩子原话也没进记忆，即本次需求口径反转的起因）；③ 派生时不能标记——Honcho 的 `messages.metadata` 列存在但不参与派生决策，无 skip 标记，deriver 提示词在容器镜像 `/app/src/deriver/prompts.py`（改它 = 自管镜像补丁）。

**影响面**：孩子画像的输入窗口被「孩子要求把这段话整理成文章」这类从未说过的过程性陈述占用（当前 6 条），与 dreaming 污染同属「机器生成文本被署成 owner」的同一结构缝隙；本次 dreaming 那条已由全局关停 + 数据清理闭合，本条是**同一缝隙的另一形态**，且形成路径（模板包装）仍在生产新数据。不修则随每次故事整理/引导回合继续累积。另注：因 `honcho_search_conclusions` 已放行给记忆回忆回合，这类结论也可能被检索召回。

**建议改动**（候选，交 review / human 选路，不自批）：

- **A 改包装形态**（成本最低，成效不确定）：给机器部分加显式标记（如 `【设备指令】…`），寄望 deriver 不再当作孩子的事实；需实测抽检能否真的不再派生该类结论。
- **B deriver 抽取策略过滤**（确定性最高，代价最大）：改自托管 deriver 的提示词模板（镜像层），加「忽略整理/格式类指令，只抽孩子世界的事实」规则；须自管镜像补丁并承担升级漂移（对齐 `ARQ-260907-engine-deploy-patch-drift` 的同族教训）。
- **C 运营面定期清理**（现状）：按族删除过程性结论，无法根治，且两次清理之间仍会挤占窗口。
- **D 上游提报**（正解、周期不可控）：向 honcho 插件 / Honcho 提「消息级不参与派生标记」的 feature 请求，让发送侧能声明「这段是设备指令，不是用户话语」。

**风险**：riskTier **medium**——改动落在消息形态或派生策略上，不触契约面、不触设备端；主要风险 = 方案 A 无效却以为解决（须以 live 抽检结论为准）、方案 B 的镜像漂移、方案 C 的清理不及时。review profile = **Track B**（三要件：执行测出有实证 / 问题与修复路径清晰 / 爆炸半径已量化），path 不落 G1/G3/契约面。owner = dev-loop + 主线程 + architect。**形态注记**：若最终选定方案 B（改镜像）或 D（改插件），按约定升 full-adversarial + human。

---

## 方案 A 落代码段（2026-12-12，integrator 收口）

**human 裁决**（2026-12-12 原话「第四点，我觉先做A」；同日 AskUserQuestion 逐项确认）：① 按「单包 Lite / medium」起包；② 加写侧防护——模型把标记抄进回复时，在播报或存入故事之前去掉；③ 代码先落，架构文档与需求文档的同步另起一批；④ 上一轮记账提交合本地 main（与本条无关）。

**落地包**：`261212-oneshot-wrapper-machine-marker`（Lite / riskTier=medium / sourceType=arch-review；立包提交 `9dc8c896`；dev 分支 `dev/pod-m2`，commit 冻结、**未 push / 未合并**）。实现实现面 = `server/gateway/front/front_app.py`：
- 模块级常量 `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"`，单源消费于两处一次性回合消息拼装（整理回合与卡壳引导回合）与写侧剥离，不在任何调用点内联字面量；
- 标记**紧贴指令句之前、与指令句同行**（「只加不挪」：首行标签与素材不动；指令句原文不改、仍在 user 消息末尾，守 2026-10-24 修正案 R2）；
- 回复侧写侧防护 `_strip_oneshot_machine_marker`：模型把标记字面抄进回复时，在「播报 / 切标题正文 / 落盘」**之前**去掉标记、保留内容（`str.replace`，无标记时原样返回、零改写；非 str 入参原样返回不抛）；
- 不变项：两条回合仍携 `user=<device_id>`、落同一设备 session 键族；不改任何函数签名；插件声明与回灌脚本零改动。

**离线验收证据**（桩 LLM，只能证明指令句仍在、位置仍在、消费链没变）：新冻结件 `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py`（OMM-A1..A5 行为断言 + A6 历史约束）+ 重锚件 `server/acceptance/test_261022_memory_isolation.acceptance.py`（K3 两包装常量与三处整条消息逐字相等断言随包装换代重锚，强度不变、非「包含」降级）。final r3 十闸全绿：acceptance gate **101 passed / 3 deselected / 12 subtests**、unit gate **176 passed / 3 deselected / 15 subtests**、firmware-build 真编译通过；`verifier-evidence-check.mjs --phase final --round 3` → **factOk=true、observedGateExit=0**。OMM-A7 must-stay-green 回归面（honcho_backfill 历史语料 / backfill 单测 / 各桩件）随 final scoped 清单全绿。

**成效判定（未做，停待部署轮）**：方案 A 是否真的让 deriver 不再把机器指令抽成过程性结论，**离线不可证**——只能部署后做 live 抽检（观察窗约 7 天：部署前取记忆库 owner 侧过程性结论基线，部署后 3–5 例真机记录会话含至少一次卡壳引导并做产出质量核对 + deriver 正向对照；新样本过程性结论为 0 才算通过）。判定命令单 = 该包 `review-packet.md` 与 `plan.md` §5。**通过前本条维持 `deferred`、不翻 closed、不填 closedBy**——合并 ≠ 部署，live 门只认 live 证据；闭账动作归主线程部署轮。规格文档（`docs/architecture.md:431/:432/:446`、`docs/requirements.md:637`）的四处过时描述归后续独立架构面 / 需求面批次同步，本包对两份 spec 零写权、零 diff。

---

**2026-12-12 合并、部署与存量清理（append-only，status 维持 deferred——成效观察中）**：

- **合并与部署**：human 同日「合并吧」批准 ESCALATE 合并（merge `9ea61bac`），PR #78 合并 origin/main `9133b777`；ECS `deploy.sh --first-run` 于 11:44 铺放 `front_app.py` 并重启 front（`DEPLOY OK @ 9133b777`，自检 drift 0，front 启动无报错，引擎未重启）。普通通道被部署前漂移拦截——线上文件与上一已部署提交逐字一致，差异即本次改动本身，故按部署说明用 `--first-run`。
- **存量清理（human 确认后执行）**：部署前基线显示 owner 侧过程性结论已从 10-26 的 6 条增长到 **37 条**（最新 12-05）。经 Honcho 删除接口标记删除全部 37 条（先按 id 导出备份到 `/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-20261212-115128.json` 与 `…-115731.json`）；删除后同类 live = 0、孩子画像中疑似措辞出现次数 0。其中 8 条是首轮用较窄检索词漏掉、加宽检索词后补充清理的。清理流程已固化为 `.claude/skills/kidpal-honcho-memory-cleanup/`。
- **未处理的相邻数据**：243 条内容仅为一行 `[Chat messages since your last reply - for context]` 的空分隔标记消息（无正文、不产生结论）与 2026-09 下旬用设备测试留下的对话结论，均不属于本条的脏数据，保持原状。
- **同日追加（human 指示「清理掉」）**：2026-09 下旬测试话术产生的 6 条对话结论已删除（告别功能测试 5 条、课表修复测试 1 条；备份 `…-120542.json`）；与孩子闲聊混在一起、来源无法确定的 5 条未删。另更正：Honcho 删除接口的标记删除只是过渡态，服务会在十几分钟内物理清除这些行——前两轮删除的 37 行复查时已不存在，恢复只能依靠备份文件。
- **同日 12:17 追加**：human 判上述来源无法确定的 5 条为环境杂音并指示「删了吧」，已删除（备份 `…-121726.json`）；本次累计清理结论 48 条（过程性 37 条 + 测试对话 6 条 + 环境杂音 5 条）。
- **成效判定仍未完成**：观察窗自 2026-12-12 11:44 起约 7 天，需 3–5 例真机记录会话的产出质量核对、带标记消息入库样本与 deriver 正向对照；证据与判定项见 `delivery/taskpackages/261212-oneshot-wrapper-machine-marker/live-evidence.md`。
