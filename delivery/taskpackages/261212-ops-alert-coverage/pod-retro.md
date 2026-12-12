# pod-retro · 261212-ops-alert-coverage

- 日期：2026-12-12
- 包：`261212-ops-alert-coverage`（② 单包 Lite / low / human-ad-hoc）
- 结果：OAC-A1..A5 5/5、单测 38、全量 acceptance 574 passed；scoped r1 绿、final r2 十闸绿；closeout 绿；commit `9bbb5733`；supervisor ESCALATE（all-mock 启发式）经 human 批准后合并 `5b984f4a`；PR #75 merge `0a9a9e10`；live OAC-L1/L2/L3 全部通过（见 `live-evidence.md`）。
- 生命周期：triage（architect + human 触点①）→ acceptance-author 冻结 OAC → builder 扩接两来源 → verifier r1 绿 → integrator final r2 → supervisor ESCALATE → human 批准 → 合并 → 发布 → 部署 → live 演练。

## 经验

1. **告警闸扩接是纯 additive**：新来源各自独立解析（缺失/非 JSON 按缺失处理），合并后复用既有指纹去重与 notified 清空；`compute` 只加两个带默认值的关键字参数，旧调用方零改动。
2. **live 端到端演练要等回合结束再恢复状态件**：`openclaw cron run` 入队后 trigger 评估有延迟，过早恢复会让 trigger 看到干净状态而不发消息。正确时序 = 写合成告警 → 触发 → 等 run `completionStatus=succeeded` → 恢复 → 闸复核 `fire:false`。
3. **手动 `cron run` 是 debug 通道**：即使 trigger 不 fire 也会跑一个 agent 回合并消耗模型调用；它不能用来证明「不 fire 时零成本」，只能用来验证 fire 路径。
4. **`pod-events-append.mjs` 不补前置换行**：文件末尾无换行时追加的事件会粘到上一行，破坏 JSONL（本包发生两次）。主线程用 Write 建 pod-events 时须以换行结尾；该脚本的健壮性缺口建议登记为治理 ARQ。
5. **supervisor 的 all-mock 启发式第三次对纯脚本运维包假阳**（261206 / 261210 / 本包）：无 DB / 事件存储的只读判定器被一律判 high。human 已三次走人工批准通道；建议在 loop-retro 里评估给「无持久化面的运维脚本」一条申报或豁免口径。
6. **launch-card 验证形态申报行 advisory 持续出现**（261211 包二起）：带列表前缀的申报行被解析器计为 0 行；非阻断，但申报实际未被消费，值得一并修。
7. **acceptance ID 的可匹配性**：本轮 `acceptance[]` 直接用 `OAC-A1` 这类纯 ID，coverage 门一次过；对照上一包「DTB-A1/A5 重钉」的教训，建包时 ID 段只放可匹配的短标识。

## 遗留

- 架构文档批（spine 顺序4：§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）待 `/arch-change`。
- 状态件新鲜度（按 `checked_at` 年龄判陈旧）未做，另起小包。
- loop-retro 阈值已达（merge-driver advisory：combined 22 ≥ 10），由主线程发起。
- 治理缺口候选：`pod-events-append` 换行健壮性、launch-card 申报行解析、all-mock 启发式对无持久化运维包的口径。