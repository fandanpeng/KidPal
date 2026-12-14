---
id: TECH-261022-openclaw-prep-tax-memory-pressure
title: OpenClaw embedded run prep 固定税 ~7s（bootstrap-context ~6.5s）+ 内存压力增长趋势——整理回合靠 front 60s 超时兜住，网关侧改善为长线候选
domain: tech
status: closed
severity: MAJOR
owner: 主线程（OpenClaw 网关运维面；front 侧容错已由 261021 包承载）
trigger: 已结项——2026-12-13 线上复查确认「每回合约 7 秒固定延迟」当前测不到，human 裁结项；偶发心跳延迟归 TECH-261115 承接
opened: 2026-10-22
closed: 2026-12-13
closedBy: "主线程（2026-12-13 human 原话「7 秒固定延迟把它关掉」；依据 = 同日线上复查，见文末收口节）"
paths: ["server/gateway/front/front_app.py", "docs/debt/tech/_archive/2026/TECH-261021-story-session-cancel-lifecycle.md"]
source: 2026-10-22 真机轮三源日志（front journalctl story_llm_round_unreachable TimeoutError ×2；OpenClaw liveness warning event_loop_delay 38s / rss 600MB 超阈 125%；trace:embedded-run totalMs=7052 其中 bootstrap-context 6538ms）
handoff: 与 OpenClaw 升级 / ECS 规格调整 / 记忆库治理批同批；front 侧容错（60s 超时 + 失败安抚路径）已在 261021-p3-record-cancel-lifecycle 落地
---

**证据（2026-10-22 真机轮，三源）**：

1. **prep 固定税**：`trace:embedded-run` 实测 `totalMs=7052`，分项 = workspace-sandbox 24ms / skills 10ms / core-plugin-tools 267ms / **bootstrap-context 6538ms** / bundle-tools 56ms / system-prompt 41ms / session-resource-loader 24ms / agent-session 78ms / stream-setup 14ms——每个 embedded run（含 front 的整理/引导回合）都要先付这笔，然后模型才开始生成。
2. **环境约束**：ECS 2 核 / 2GB（可用 ~955MB）；Node 网关单进程 rss 600MB（当日超阈值 125% 告警一次）；记忆库 = 共享 openclaw.sqlite 60MB + kidpal agent 库 26MB，bootstrap 期查询；重启后冷缓存放大首回合延迟。
3. **front 侧现状**：整理回合 `_ORGANIZE_LLM_TIMEOUT_S = 60.0`（2160fef7）已把 prep 税 + 生成长尾包住，真机复验整理成功；引导回合 10s 维持（短 prompt 实测可通过）。

**影响面**：整理回合端到端延迟下限 ≈ 7s prep + 生成时间（孩子按收尾后要等 10s+ 才见正文）；内存压力若持续增长会复发 event loop 退化（今天 38s 退化 + 整理超时 ×2 即该形态），front 60s 超时只能兜住不困死、兜不住体验。

**建议改动（候选，交 review 不自批）**：① OpenClaw 侧查 bootstrap-context 6.5s 的构成（memory-core 查询 / 插件装载 / 会话资源恢复），评估会话资源缓存或降载——OpenClaw 升级批内做；② ECS 内存规格评估（2GB 对 600MB rss + 引擎容器共置偏紧）；③ front 侧整理回合失败重试一次（60s 内二次尝试）作为体验兜底——若做属 front 实现面小批；④ 记忆库治理（26MB agent 库增长趋势观察）。

**风险**：riskTier: medium——候选改动全部在网关运维 / front 容错面，不动契约与回合路由；② 有停机窗口成本。

---

**2026-12-13 线上复查（append-only，主线程只读核查 ECS，status 未改）**：human 指示「7 秒固定延迟，这个要查一下」。

1. **「每个 embedded run 固定先付约 7 秒」在当前线上不成立**。front 日志里两次真实的整理回合，从孩子收尾到整理完成分别用了约 4.1 秒（2026-12-05 20:08:47 → 20:08:51，其中模型请求 20:08:50.013 发出、20:08:50.534 返回）和约 1.3 秒（同日 23:09:14 → 23:09:15）；紧接着的一轮普通回合从发起到结束约 0.74 秒。原条目写的「孩子收尾后要等 10 秒以上」现在测不到。
2. **`bootstrap-context` 这一阶段超过 5 秒的情况，自 2026-10-25 起没有再出现在日志里**。网关只在「准备阶段总计达到 10 秒，或任一阶段达到 5 秒」时才打印分阶段耗时（源码常量 `EMBEDDED_RUN_STAGE_WARN_TOTAL_MS = 1e4`、`EMBEDDED_RUN_STAGE_WARN_STAGE_MS = 5e3`）。自日志起点 2026-10-24 起共 8 条：10-25 两条（其中一条 `bootstrap-context` 9.2 秒，是记忆整理的夜间任务），10-29 至 10-30 五条（慢在 `stream-setup` 约 20 秒，是另一个阶段），12-06 一条（总计 11.5 秒，属于家庭侧 main agent，当时同时有两条数据库慢事务告警）。10-30 之后只有这 1 条。
3. **没有量到的部分**：未超过告警线的运行不打印分阶段耗时，所以 kidpal agent 现在每一次运行准备阶段的准确数字没有直接测量值，只能确定总计低于 10 秒、各阶段低于 5 秒。要拿到准确数字需要临时把网关日志调到 trace 级别再跑一轮，本次没有做（属于改动线上配置）。
4. **内存**：ECS 现为 2 核、约 3.5 GB 内存，可用约 1.5 GB；网关进程占用约 550 MB，没有设置内存上限。条目正文里「2 核 / 2 GB、可用约 955 MB」的环境描述已过时。心跳延迟告警（`liveness heartbeat delayed`，超时约 1–3 秒）仍偶发，例如 12-11 00:29 至 00:33 和 12-12 08:11 至 09:49 各有数条，这部分与 `TECH-261115` 记的事件循环问题同类。

---

**2026-12-13 结项（append-only，status: deferred → closed）**：human 看过上面的线上复查后原话「7 秒固定延迟把它关掉」。

- **结项依据**：条目登记的「整理回合端到端延迟下限约 7 秒、孩子收尾后要等 10 秒以上」在线上已测不到，最近两次真实整理回合分别约 4.1 秒和 1.3 秒；`bootstrap-context` 阶段超过 5 秒的情况自 2026-10-25 起没有再出现在日志里。条目里「ECS 2 核 / 2 GB」的环境前提也已不成立（现约 3.5 GB）。建议改动①（查 `bootstrap-context` 6.5 秒的构成）失去对象，不再做。
- **原建议中未做、随本条一并了结的部分**：② ECS 内存规格评估（机器已升级，未再出现内存压力告警）；③ front 侧整理回合失败重试一次（60 秒超时兜底在位，整理回合近期没有失败记录，没有再加一层的依据）；④ 记忆库增长观察（网关状态库现约 30 MB、kidpal 库约 8 MB，没有设置上限，暂无处置必要）。
- **移交出去的残余**：偶发的网关心跳延迟告警（约 1–3 秒）不属于本条，已由 `TECH-261115-openclaw-upgrade-batch-residuals` 记的事件循环问题承接，不在此重复登记。
- **重开条件**：整理或引导回合再出现超时失败，或日志再出现准备阶段告警（任一阶段达到 5 秒或总计达到 10 秒）且落在 kidpal agent 上时，按新证据另立条目并引本条目。
