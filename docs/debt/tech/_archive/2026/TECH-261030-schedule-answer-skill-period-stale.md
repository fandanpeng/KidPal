---
id: TECH-261030-schedule-answer-skill-period-stale
title: `kidpal-schedule-answer` skill 仍写「表列第1节…第6节」，live `schedule.md` 已有第7节——设备课表问答会漏掉周一/二/四的兴趣课（足球）
domain: tech
status: closed
severity: SHOULD
owner: dev-loop（server/deploy OpenClaw skill 部署面）
trigger: 下个动 OpenClaw skill / 课表部署面的批；或设备课表问答再现「漏第7节 / 漏足球」
opened: 2026-10-30
closed: 2026-12-11
closedBy: 261210-schedule-skill-period-7-align
paths: ["server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md", "server/deploy/openclaw-skills/workspace-main/kidpal-schedule-answer/SKILL.md"]
source: 2026-10-30 主线程 ECS 核查（仓内镜像 grep + live 文件直读）；线索来自同日 01:55 OpenClaw main 会话 compact 摘要保留的 2026-09-21 遗留待办
handoff: 与下个动 OpenClaw skill 部署面的批同批；live 两处 workspace 的 skill 副本须与仓内镜像同批改
---

**证据**（2026-10-30 直读，ECS 8.137.91.16）：

1. live `/opt/kidpal/schedule.md:9` 注记 `> 第7节 = 兴趣课（= 下午第三节课）：周一/周二/周四 足球，周三/周五 空。`；`:13` 表头已列到 `第7节`；`:15` 周一第7节 = 足球。
2. 两个 workspace 的 `kidpal-schedule-answer/SKILL.md:19` 仍写「表列是 `第1节…第6节`、行是星期，逐格取值」——取数范围把第 7 节排除在外。
3. 仓内镜像同文同病：`server/deploy/openclaw-skills/workspace-kidpal/kidpal-schedule-answer/SKILL.md:19` 与 `server/deploy/openclaw-skills/workspace-main/kidpal-schedule-answer/SKILL.md:19` 均命中。
4. 2026-09-21 曾尝试直接 patch live skill，未生效：`skill_workshop` 报 `skill "kidpal-schedule-answer" was not used in this run and cannot be repaired autonomously`（该遗留待办由 2026-10-30 compact 摘要保留下来）。

**影响面**：设备课表问答走这份 skill；指令只点名 1–6 节，模型按指令取数时会把第 7 节（兴趣课）当表外内容——「明天有什么课」「下午第三节课是什么」这类问题会漏答或答错，周一/周二/周四三天受影响。不触契约、不触固件，但家长与孩子看到的是错误答案。

**建议改动**（候选，交 review、不自批）：① 两份 skill 第 19 行的列范围改为「第1节…第7节」，并补一句「第7节 = 下午第三节课 = 兴趣课」；② 同批同步 ECS live 两处副本（`/root/.openclaw/workspace-kidpal/skills/kidpal-schedule-answer/`、`/root/.openclaw/workspace/skills/kidpal-schedule-answer/`）；③ 清点 skill 里其余节次硬编码（例如「第1节…第6节」的其他出现处），一次改净。

**风险**：riskTier: low——纯 skill 文案改动，无契约 / 实现面牵连；改动后需真机问一轮课表（含第 7 节）复证。

**关联**：`TECH-261012-qq-schedule-write-format-gap`（同属课表链路口径漂移——那条管写入格式，本条管读取时的取数范围）。

---

**修复段（2026-12-10，仓内半闭环；live 半归主线程部署轮）**：

- **2026-12-10 human 裁决**：「不修 P1（ARQ-261029 首页下划线），只做 P2」——本条目即 P2，当日立包 `261210-schedule-skill-period-7-align`（Lite/low，挂 m3-schedule）。
- **仓内三处口径已对齐（本包交付）**：两份 `kidpal-schedule-answer/SKILL.md`（`workspace-kidpal` / `workspace-main`）第 2 步枚举行由 `第1节…第6节` 改为 `第1节…第7节`，并在既有括号内补「第7节 = 下午第三节课 = 兴趣课」映射；连同早已正确的 `workspace-main/AGENTS.md:224` 七节口径，仓内三处口径一致。skill 目录内无第三份陈旧副本——`server/deploy/openclaw-skills/**/*.md` 全文 `第1节…第6节` 计数已撤至 0。新冻结件 `server/acceptance/test_schedule_skill_period_align.acceptance.py`（SPA-A1..A5）5/5 绿；server 全量 acceptance 离线基线 543 passed / 0 failed（相对冻结前 538 增 5 条 SPA，零新增红）。
- **剩余（非 blocking 本包合并，归主线程部署轮）**：live 两处 skill 副本（ECS `/root/.openclaw/workspace-kidpal/skills/kidpal-schedule-answer/`、`/root/.openclaw/workspace/skills/kidpal-schedule-answer/`）随既有 `deploy.sh` 条目铺设 + `verify-deploy.sh` md5 核验回绿，再以真机 / QQ 问一轮课表（须含「下午第三节课」或任一第7节有课日）复证——见本包 exitCriteria SPA-X5。
- **status 维持 `deferred`**：live 证据未落前不翻 `closed`（本仓「合并 ≠ 部署，live 门只认 live 证据」——条目原文明列「改动后需真机问一轮课表（含第 7 节）复证」，live 证据未落即翻 closed = 过度宣称）。闭账动作归主线程部署轮：届时 append live 证据 + 置 `closed` / `closedBy`，本条目不归位归档。

---

**live 复证与结项（2026-12-11，部署轮）**：

- **部署**：PR #71（`release/261211`）合并 origin/main（merge `f7b2aef5`）后，ECS `deploy.sh` 部署 commit `f7b2aef5`——铺放 3 件（两份 SKILL.md + `front_app.py`，后者属 261206 顺带带上），引擎面零变更未重启引擎，front 重启后 `active`、8000 在听；部署前漂移 0、部署后 `verify-deploy.sh` 输出 `{"drift_count": 0}`，快照 `/opt/kidpal/deploy-backups/20261211-214623`。
- **live 副本核验**：两处副本 `:19` 均为 `第1节…第7节` + 「第7节 = 下午第三节课 = 兴趣课」；`第6节` 计数均为 0。
- **真机复证（板侧 workspace-kidpal，human 持板实测「都正常」）**：2026-12-11 21:47:56 设备会话（front 重启后 21:46:34 重连、新会话在部署之后建立）——ASR「周一下午第三节课是什么？」→ 模型「周一不在今天和明天的课表摘要里，我去翻一下课表哈」→「周一的下午第三节课（第 7 节，也就是兴趣课）是**足球**」→ 再补「上午第 3 节也是足球」。核对 live `schedule.md` 周一第 3 节、第 7 节均为足球，回答准确；路径 = 摘要窗口外降级读文件（skill 正路径）。
- **结项**：本条目 `closed`（2026-12-11，closedBy `261210-schedule-skill-period-7-align`）——仓内半由该包交付、live 半由部署轮真机复证，两半齐。
