---
workstream: tech 债清偿（tech debt reduction）
slug: tech-debt-reduction
status: active
opened: 2026-12-05
closed:
summary: docs/debt/tech/ 未结条目的程序级清偿计划——按「用户可见性 > 生命周期完整性 > 可靠性 > 降本收权 > 卫生」排 W0–W4；W0 三件止血（故事 display 块 / 提醒弹窗驻留 / 固件小修批）与 60s 超时包并行点火；主题包仍归 261115 / m3-schedule / device-memory-overhaul / m4-star-notebook
owner: main-thread
area: systems
changes:
  - （随包落地回填）
---

# task_plan · tech 债清偿（tech-debt-reduction）

## 目标

把 `docs/debt/tech/` 的未结条目从「散点触发挂靠」收敛成分簇清偿波次：同子系统/同根因的条目并批，降低每个包的立项与评审边际成本；排序判据 = **用户可见性 > 生命周期完整性 > 可靠性 > 降本收权 > 卫生**。观察类与产品决策类**不进批**，保持 debt 状态。

## 本流与主题 workstream 的边界

本流是**程序级记忆**（波次、排序依据、决策、暂不动清单）；具体包按主题归属既有 workstream，避免双头记账：

| 波次主题 | 包归属 workstream |
|---|---|
| 会话/连接生命周期 | `261115-session-channel-resident` |
| 课表链路 | `m3-schedule` |
| P3 故事面 | `m4-star-notebook` |
| OpenClaw 记忆/工具/提示工程 | `device-memory-overhaul` |
| 止血小修 / 部署运维 / 卫生勘误 | 本流（无更近主题流） |

## 波次

### W0 · 止血（2026-12-05 起，human 裁「三件全上」；architect 拆为四包）

1. `261205-story-organize-fence-strip`（front，**Lite/medium**）：整理回合尾随 ```display 块在归档前剥离 + 读侧 sanitize + 回归断言；存量脏篇不改线上文件。debt = TECH-261205-story-body-display-fence。
2. `261205-reminder-popup-idle-persist`（固件，**Full/high**）：守住全仓唯一 `mid_mode=2` 写点 + idle 后重跑 `kidpal_lcd_reminder_show`（TTS 会覆写 answer label）；修后同轮跑 post-speak 提醒复验。debt = TECH-261205-reminder-popup-dismiss-on-idle、TECH-261014-post-speak-listening-lingering。
3. `261205-session-watch-entry-race`（固件，**Full/high**）：根因是事件序竞态（不是入口漏复位）——producer 门控「无未处理状态迁移」，同时覆盖 60s 与 D3 两个 producer。debt = TECH-261203、TECH-261014-session-end 方向①。
4. `261205-story-list-screen-y`（固件，**⓪ nano/low**）：`KSTORY_LIST_SCREEN_Y` 262 → **244**（248 会被裁）；真机目检兜底。debt = TECH-261105。

固件三包同树串行，建议序 = 3 → 2 → 4；3b 可搭包 2 的持板会话顺带看屏。

### W1 · 会话生命周期收口（挂 261115）

4. ~~`261024-qa-session-timeout-producer` 点火~~ **superseded（2026-12-05 复核）**：60s 超时已由 `261116-channel-resident-core` P1 T2 在 `application.cc:574-592` 落地（`session_voice_watch` + `KVW_ACT_IDLE_FIRE` + `session_idle_timeout`），261024 的 `qa_session_timeout.*` 与 `EndVoiceSession(cause)` 均未落地也不再需要。方向①剩余问题收敛为 W0-3（`261205-session-watch-entry-race`），修好后同轮真机复验 60s 收尾。
5. ~~`front-half-open-proxy`（TECH-261011）：泵收场时主动收设备腿。~~ **2026-12-08 销账（consumed-by: 261206-front-teardown-first-leg）**：经 human 2026-12-06 范围 A 裁决，「泵收场时主动收设备腿」的读法**收窄** = 261021 F1 `asyncio.wait FIRST_COMPLETED` 收尾 + 正常路径设备腿 **ASGI 隐式关闭**（handler 返回后）；显式 `websocket.close`/1011 属**选项 B、已排除**——将来如需显式化另行 intake，**勿按原文「主动收」字面认为显式 close 仍欠**。本包补齐 engine-leg-first 反向冻结齿 FTL-A1..A4 + 收尾归因日志 `ws_session_teardown first_leg=engine|device|both`，TECH-261011 闭账。
6. ~~`vad-recording-enter`（TECH-261122）：先由 human 裁 AC1 读法——读法一走 requirement-change，读法二纯实现面。~~ **2026-12-10 裁「不改，接受现状」→ `accepted-risk`**：human 原话「这个不改了，就当前这种实现方式行了。我觉得影响不大」；切 REC 判据维持 VAD 电平沿现状、需求文本零改动，不建包、不进任何面 loop；重开条件见 debt 条目。
7. ~~autoconnect B4/B8 真机轮（TECH-261014-autoconnect）：90 秒断网 + 重试窗口按 KEY，不是包。~~ **2026-12-10 裁「断网不好测，也跳过」→ `accepted-risk`**：长重试实现已由 261117 落地、B5（front 重启约 6 秒自愈）2026-12-05 真机 PASS；B4/B8/B6/B7 不再安排真机轮，残余未验证风险接受；重开条件见 debt 条目。

### W2 · 提醒与课表链路

8. `schedule-chain-batch`（挂 m3-schedule）——2026-12-10 triage 拆解：
   - ~~ARQ-261029（`group_upcoming` 给 onetime 项标记 → `home_upcoming_payload` 落 ※ 前缀）~~ **2026-12-10 裁 accepted-risk（不修 P1，只做 P2）**：复核确认问题真实存在（首页 `home_upcoming_payload` 只发 `{time,name}`、固件按 name 首字符 ※ 触发下划线），但首页临时事件下划线属观感项；consumer 半 host 全绿、真机永不触发，M6 P3 观测按「受限」记录。
   - `kidpal-schedule-answer` skill 1–7 节 = **TECH-261030-schedule-answer-skill-period-stale**（第7节=下午第三节课=兴趣课）→ 立包 `261210-schedule-skill-period-7-align`（Lite/low，两份 SKILL.md `第6节`→`第7节`）。**2026-12-10 仓内已交付销账**：两份 SKILL.md 已追平七节口径 + 补「第7节 = 下午第三节课 = 兴趣课」映射（workspace-main/AGENTS.md 早已正确 → 仓内三处口径一致），冻结件 SPA-A1..A5 5/5 绿、全量 acceptance 543 passed 零新增红；**剩余 live 部署轮**——ECS `deploy.sh` 铺设两处 skill 副本 + `verify-deploy.sh` md5 回绿 + 真机/QQ 问一轮课表（含「下午第三节课」）复证后翻 debt closed（SPA-X5，非 blocking 本包合并）。**2026-12-11 live 闭环**：PR #71 合并 origin/main（`f7b2aef5`）后 ECS `deploy.sh` 部署该 commit（铺放两份 SKILL.md + 顺带的 `front_app.py`；引擎零变更；front 重启后 active）、`verify-deploy.sh` 漂移 0；真机问「周一下午第三节课是什么？」→「第 7 节（兴趣课）是足球」（摘要窗口外读文件正路径）——`TECH-261030` 已 `closed`（2026-12-11，closedBy `261210-schedule-skill-period-7-align`），**W2 项 8 全部处理完**。
   - TECH-261012-qq-schedule-write-format-gap：仓内离线面已 100% 闭（2026-10-13 的 261013 批逐条实读复核）；仅剩 QSW-A5 live 运维验证 → 不立包，交主线程部署轮/运维账。**2026-12-13 结项**：human 原话「现在用着没问题，关闭掉」，据日常使用观察转 `closed`（口头结论，未附日志或截图，QSW-A5 两项未逐项执行，如实记在条目收口节）。
9. `deploy-observability-batch`：每日 TTS 合成探针（TECH-261023-edge-tts-drm-single-point）+ engine-patch bind-mount/标记行断言（ARQ-260907-engine-deploy-patch-drift）+ edge-tts 容器重建复证（TECH-261012-edgetts-403-hotpatch）。**2026-12-11 包一仓内已交付**：`261211-deploy-observability-batch`（engine_patch_check.py 机械断言 + tts_probe.py 独立 6h 探针 + ops_alert_gate 告警闸 + deploy.sh/manifest/README/bootstrap 接线），冻结件 DOB-A1..A12 12/12 绿、单测 18 passed、全量 acceptance 555 passed 零新增红、final 终验绿；三条 debt 正文已 append「仓内已交付」段、**status 维持 deferred 不翻 closed**（live 门只认 live 证据）。**剩余 live 运维轮（非 blocking 本包合并）**：DOB-L1 手动探针 green（edge 7.3.1）+ DOB-L2 verify-deploy.sh 退出 0 且 engine-patch 段全在位 + DOB-L3 list-timers 见探针下一跳 + DOB-L4 告警闸演练确认 QQ 可达，证据落 `live-evidence.md` 后翻 debt。**包二 `261211-dashscope-tts-backup` 待开发**（依赖需求面 `32adb759` v1.74 已回填）。**2026-12-11 包二仓内已交付**：`261211-dashscope-tts-backup`（DashScope TTS 备份预接线——provider.config.yaml 备份声明块 + overlay `KIDPAL_TTS_SELECTED` 开关/拒渲染守卫 + manifest 备份锚 + tts_probe.py `--target alibl` 第二目标 + README 切换手册），冻结件 DTB-A1..A8 8/8 绿、新单测 17 passed、全量 acceptance 563 passed 零新增红、final r2 十闸绿（acceptance 296 / unit 331 passed）；`TECH-261023` 正文 append 包二段、**status 维持 deferred 不翻 closed**。**剩余 live 切换演习（非 blocking 本包合并）**：改 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart` → 探针 alibl green → human 听音 → 触发一轮出画面对话确认 display 下发正常 → 切回 Edge 复验，证据落 `live-evidence.md` 后评估 debt 结项/降级。**2026-12-12 live 收口回归包在途**：`261212-deploy-observability-live-fix`（② 单包 Lite / medium / regression）已 dev-loop 收口并出 final r3 十闸绿（DOL-A1..A6 6/6、重钉 DTB-A1..A8 8/8、单测 40、全量 acceptance 569 passed、scoped r2 绿）——三处 live 首铺缺陷（engine-patch 默认基目录 / 探针默认 secrets 路径 / timer 失败可见）+ 音色 `longwan_v3.1` 定选 + overlay 注释转义；**2026-12-12 live 闭环**：PR #74 合并 origin/main `78734b21` → ECS `deploy.sh --first-run`（07:25）→ 建 `kidpal-ops-alert` cron → 无 env `verify-deploy.sh` 退出 0、`drift 0`、engine-patch `OK`；探针 service exit 0（edge green 11,952 bytes / 7.3.1；alibl green 96,000 bytes / longwan）；渲染产物 voice `longwan_v3.1`、注释字面 `$DASHSCOPE_API_KEY`、密钥恰 2 处；03:45 容器重建 3081820c→d67ace1c（edge-tts 7.3.1 遮蔽、四标记行）复证 TECH-261012；03:47 切换演习 human 功能面通过（声音 + display + 不混播原文），音色不合回切 EdgeTTS 后按听音重选 `longwan_v3.1`。三条 debt（TECH-261012 / ARQ-260907 / TECH-261023）均 `closed`（2026-12-12，closedBy `261212-deploy-observability-live-fix`），debt-render 归位 `_archive/2026`。**W2 项 9 收口完毕**；告警闸扩接小包 `261212-ops-alert-coverage`（Lite/low）已于 2026-12-12 live 闭环：PR #75 merge `0a9a9e10` → 普通通道 `deploy.sh` 铺 `ops_alert_gate.py`（引擎零重启、DEPLOY OK）；OAC-L1 隔离演练 6/6、OAC-L2 真实目录 `fire:false`、OAC-L3 带测试标识的真实 QQ 端到端投递成功（human 确认收到）。**W2 项 9 全部收口**；架构文档已于 2026-12-12 同步进 `docs/architecture.md`（human 明示跳过 `/arch-change`，未写 ADR）；残余 = 状态件新鲜度判定（另起小包）+ loop-retro。
   - **附带小包 `261212-ops-alert-coverage` 仓内交付（2026-12-12，待合本地 main 前）**：② 单包 Lite / low / human-ad-hoc；把 `engine-patch.json`（`status=drift`）与 `tts-probe-alibl.json`（`state=red`）两来源接入既有告警闸，四来源合并去重。OAC-A1..A5 5/5、单测 38（gate 17 + cron 7 + schedule-health 14）、全量 acceptance 574 passed 零新增红、scoped r1 绿、integrator final r2 十闸绿（`verifier-evidence/rounds/r2.json`，factOk=true）；README 四来源语义节 + workstream 簿记已落，零契约/架构/需求/固件 diff。**剩余 live 运维轮（主线程）**：部署 → OAC-L1/L2 隔离演练 → OAC-L3 一次带测试标识真实 QQ。

### W3 · OpenClaw 降本与收权（挂 device-memory-overhaul）

**2026-12-12 W3 只读分析与裁决**：七条 debt 逐条对照仓内与线上核实后，human 裁决如下（未建任何包，`server/**` 零改动）。

- **项 10、11 暂不动**（`agents-md-slim`、`openclaw-tool-face`）：human 原话「第一点和第二点我觉得现在可以先不动，我没发现现在有啥问题」。两条 debt 维持 `deferred`，触发条件不变。**2026-12-13 更新**：human 再次裁定「这现在没什么问题，我不想改它」，`openclaw-tool-face` 转 `accepted-risk`（问题面原样存在、决定不收窄，重开条件记在条目内）；`agents-md-slim` 仍为 `deferred`。复核到的事实供下次参考：`workspace-kidpal/AGENTS.md` 现 21,479 字节（2026-11-14 为 20,606），线上与仓内一致；kidpal agent 的工具白名单线上仍为 `read` / `write` / `exec` / `web_search` / `honcho_search_conclusions`，`kidpal` 与 `stories` 确为指向家庭侧真实目录的链接，两份 kidpal skill 仍依赖 `exec` 执行 `date`。
- **项 13 中的模型知识条目已结项**：`TECH-261018-openclaw-deepseek-flash-one-shot-stream` 经 human 同意改为 `accepted-risk`（设备模型仍为 `deepseek-v4-flash`，不改文件）。
- **项 13 中的巡检任务未能禁用**：`skill-collection-review-kidpal` 是 OpenClaw 自带监控任务，命令行拒绝修改；失败原因已定位并记入 `TECH-261115`（需要「技能工坊」工具，kidpal 的工具白名单不含），判断为无害。
- **项 12 已选方案 A 并立包**（`oneshot-wrapper`）：human 2026-12-12 原话「第四点，我觉先做A」，并确认单包 Lite / medium、加写侧防护、代码先落而架构与需求文档同步另起一批。包 = `261212-oneshot-wrapper-machine-marker`（立包提交 `9dc8c896`）。方案 A 成效只能部署后线上抽检证明（观察窗约 7 天），验证通过前 debt 保持未结；架构文档第 431 / 432 / 446 行与需求文档第 637 行的过时描述归后续独立批次同步。
- **项 12 进展（2026-12-12，integrator 收口）**：包 `261212-oneshot-wrapper-machine-marker` 实现与离线验收已落、dev-commit 冻结（未 push / 未合并）——`front_app.py` 两处一次性回合消息并入 `_ONESHOT_MACHINE_MARKER` 常量 + 回复侧 `_strip_oneshot_machine_marker` 写侧防护；final r3 十闸全绿（acceptance 101 passed、unit 176 passed，`factOk=true`、`observedGateExit=0`）。**销账未完成**：方案 A 成效（deriver 是否停止派生过程性结论）离线不可证，live 抽检停待主线程部署轮（观察窗约 7 天，通过后追加证据并翻 closed）；debt 维持 `deferred`。
- **项 13 其余部分未处理**：OpenClaw 升级到 2.0.4、30 秒级事件循环冻结的触发源、整理回合固定延迟，均维持 debt 状态。**2026-12-13 更新**：整理回合固定延迟一项（`TECH-261022-openclaw-prep-tax-memory-pressure`）经当日线上复查（最近两次真实整理回合约 4.1 秒和 1.3 秒，「加载会话上下文」阶段超过 5 秒的告警自 10-25 起未再出现）后由 human 裁结项，转 `closed`；偶发心跳延迟仍归 `TECH-261115`。
- **项 12 同日后续（2026-12-12，主线程）**：包 `261212-oneshot-wrapper-machine-marker` 已合并（PR #78）并于 11:44 部署；线上记忆库的过程性结论存量 37 条、9 月测试对话结论 6 条、环境杂音 5 条共 48 条经 human 确认后删除（删除前已导出备份；删除不可逆），清理流程固化为 `.claude/skills/kidpal-honcho-memory-cleanup/`。规格文档已同步（需求 v1.75 + 架构文档 §6.7，口径 = 修复已落代码并部署、成效待线上验证；PR #82）。**仍待完成**：① 观察窗至约 2026-12-19——需 3–5 例真机记录会话（含至少一次卡壳引导），之后确认新增过程性结论按全库计数为 0 且产出质量未退化，通过后把两份规格文档改写为已验证并结项 `TECH-261026`，不通过则回滚或改道；② 顺带发现的勘误——架构文档 §12 与需求文档 §9 各有一行行首丢失（`261128-arch-review-points-freeform-deduct` 与 v1.73 行），待另起批次修复。**伴生的流程改进**：human 指示为「补文档」立常设通道，治理批 `261212-gov-review-docs-sync-lane` 已合 main（PR #81）——开发包收口时 integrator 在 docs-delta 写文档同步方案，之后的文档追平批经一次独立评审即落地（规则见 `.claude/references/arch-change.md`「实现追平通道」）。

10. `agents-md-slim`（TECH-261114）：20.7KB 结构化去重，带四类回合真机回归。
11. `openclaw-tool-face`（TECH-261023-openclaw-tool-face-prompt-only-readonly）：tools.allow 收窄 + 两处冻结验收 + drift 锚。
12. `oneshot-wrapper`（TECH-261026）：先由 human 选 A/B/C/D 路径。
13. `openclaw-ops-batch`：升级 2.0.4 残项（TECH-261115）+ prep 税/内存（TECH-261022-openclaw-prep-tax）+ qqbot ask_user（TECH-261030-qqbot）+ deepseek-flash（TECH-261018）。

- **项 13 的 qqbot ask_user 子项——本包仓内交付（2026-12-13）**：包 `261213-qqbot-ask-user-question-patch`（② 单包 Lite / medium / regression）。给 OpenClaw 托管的第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 的部署副本 `dist/index.cjs` 打窄补丁：带提问标记（`channelData.askUser`）的工具类消息不再只转发附件后返回，而是落到通用投递路径把提问文字发给家长；配套声明工件 + apply / rollback / 漂移核验三脚本 + 部署清单四条登记 + `verify-deploy.sh` 尾部核验段 + README / DEPLOY-RUNBOOK / 排障 skill 接线。冻结件 QQP-A1..A10 全绿、final 十闸绿。**本包不翻 debt closed**（`TECH-261030-qqbot-ask-user-block` 维持 `deferred`）：线上应用补丁、重启网关、在 QQ 上验证收到提问与回复闭环归主线程部署轮，live 证据落账后才结项。human 2026-12-13 四项裁决（单包 Lite / medium；补丁丢失不接每小时告警；带提问标记一律放行；暂不报上游）已记入 debt 条目与包 origin。
   - **项 13 的 qqbot ask_user 子项·第二版——本包仓内交付（2026-12-13）**：包 `261213-qqbot-ask-user-answer-bypass-patch`（② 单包 Lite / medium / regression，前序包 = 第一处补丁）。补丁工作台原地演进到第二版：提问消息放行投递时登记「该会话有提问在等回答」（180 秒过期），并发保护遇到该会话的非空文字回复即不进缓冲、直接交给网关，让网关把回复认领为提问的回答；apply 三态识别（第二版在位幂等 SKIP / 第一版在位升级 / 原始文件全新应用），核验对「只含第一版」有意判漂移。配套 README 补丁小节改写为两版演进、排障 skill 第 6 条补「回复仍不被采纳先跑核验确认第二版在位」。冻结件 QQB-A1..A10 全绿、final 十闸绿、全量离线 604 passed。**本包仍不翻 debt closed**（`TECH-261030` 维持 `deferred`）：线上应用第二版、重启网关、在 QQ 上验证回复被认领归主线程部署轮，live 证据落账后才结项；部署当天须在同一次操作里完成升级应用（否则每日核验报漂移、下一次部署被拦）。human 当日裁决（不换普通问答、一次性改好；单包 Lite / medium；180 秒过期；只含第一版按漂移报出）已记入 debt 条目与包 origin。

### W4 · 卫生与勘误（多为顺带，不单独立包）

14. requirements V5 对账注（TECH-261011，requirement-change 档 0）+ 契约 §1.5 措辞（ARQ-260907，下次契约门顺带）。**2026-12-12 W4 启动**：需求面对账注已按档 0 勘误通道由主线程直改并闭账（requirements v1.76 勘误，`TECH-261011` 转 closed）；契约 §1.5 措辞校准另起 `/arch-change` 批处理。**同日已闭账**：契约批 `261212-arch-review-contract-wording-calibration` 经两轮评审 GREEN、落地核验 PASS、合并闸 PASS，已合并本地 main（`172e956b`）；同批顺带把 §2.2 学校课程表示例补到第 7 节、§四 Opus 二进制帧行改为协议版本 1 的现行形态，架构文档协议层行与 §12 同步。`ARQ-260907` 转 closed。
15. ws 协议 version 钉常量（ARQ-260906-protocol-version-pinned-constant）+ sdkconfig 装饰空节（TECH-261014-sdkconfig，固件构建治理批）。**2026-12-12 W4 复核**：两项都还在——固件仍从 NVS 读 `version` 覆写默认值 1；sdkconfig 的噪声方向已反转（当前依赖锁定下构建会删掉 10-28 误提交的 5 行空节，跟踪文件每次构建仍变脏），两项适合并入同一个固件包，待 triage 定档。**同日 triage 与裁定**：两项不并包——`firmware/sdkconfig` 在合并闸的关键路径清单里，并入会让整个低风险包被升级成人工合并。sdkconfig 一项已按 human 选定的「一次性提交并留记录」处理（提交重生成后的形态、恰删 5 行，`TECH-261014` 转 closed）；协议版本钉常量立包 `261212-ws-protocol-version-pin`（② 单包 Lite / low，human 确认：写死为 1、加「非 1 已忽略」告警、删配网函数的 version 形参、v2/v3 旧分支保留、不设真机轮），待点火。**同日已交付并结项**：开发循环一次通过并合并本地 main（`21942068`），`ARQ-260906` 转 closed；架构文档四处表述的同步走文档追平通道。
   - **W4 项 15 本包交付（2026-12-12，integrator）**：`261212-ws-protocol-version-pin` 仓内面完成——读侧钉常量（`kProtocolVersion = 1`，删存储覆写、非 0/1 值告警并照常建连）+ 配网 `Provision` 删 version 形参与写入；冻结件 WPV-A1..A5 5/5 绿、host 全量套件 352/3（3 红 = `p1_auxbar_style` 存量美术锚）、firmware 真编译 0 warning/0 error、integrator final r2 十闸绿（`factOk=true`）。`ARQ-260906` 正文已追注仓内已清偿、**status 维持 `deferred` 不翻转**（归主线程合并后翻 closed）；`docs/architecture.md` 四处 version 表述过时 → 走后续文档追平通道（方案见包内 `docs-delta.md`）；`.claude/skills/kidpal-nvs-ops/SKILL.md` version 语义过时 → 后续 `/gov-change` 事项。**本项剩余 = 主线程合并 + 翻账 +（可选）真机实证**。
16. 模拟器 LVGL 构建期版本校验（ARQ-260831-simulator-lvgl-version-drift，accepted-risk 转机械门）。**2026-12-12 W4 复核**：两侧当前一致（模拟器与固件均为 LVGL 9.3.0），构建期断言仍未自动化，待 triage 定档。**同日已立包 `261212-simulator-lvgl-version-gate`**（② 单包 Lite / low；human 确认保留 MSBuild 构建前目标、实跑证据合并后取、三段版本完全相等）并后台点火；**2026-12-12 仓内已交付**：`261212-simulator-lvgl-version-gate`（② 单包 Lite / low）——校验脚本三值退出（0 / 1 / 2）+ 三处调用时机（工程同步写入前 / 快照回归像素比对前 / MSBuild 构建前目标），冻结件 LVG-A1a..A6 **9/9 绿**（A7 不在冻结件内）、scoped r2 绿、final r3 十闸全绿（含 ESP-IDF 真编译）。**status 维持 `accepted-risk` 不翻转**；剩余 = **LVG-A7（MSBuild 绿、红各一次）待合并后主 checkout 实跑**，证据落本包 `live-evidence.md` 后债务才具备结项条件（status 翻转归主线程）。**同日已合并并结项**：合并本地 main（`bc900cb8`）并随 PR #85 合入远端；合并后 MSBuild 实跑（正常构建通过、版本不一致时构建失败）证据已落，`ARQ-260831` 转 closed。
   - **W4 全部收口（2026-12-12）**：项 15 的两件后续已落地并合并本地 main——架构文档四处表述经实现追平批 `261212-arch-review-ws-protocol-version-docs-sync` 更正；`kidpal-nvs-ops` 技能说明的 version 语义经治理批 `261212-gov-review-w4-followups` 更正（同批顺带更正 `kidpal-live-smoke-debug` 一句、`arch-change.md` 流程说明补清单四列写法与冻结状态行版本号形态）。**W4 三项（14 / 15 / 16）全部闭环，五条债务已结项**；发布状态见 `progress.md`「W4 全部收口」一节。

### 附带小包（human-ad-hoc；不挂 debt 条目，程序记忆由本流承载）

17. `261212-home-env-battery-periodic-refresh`（固件，**Lite/medium**，human-ad-hoc）：首页辅助条温湿度与电量并入既有分钟节拍周期重读重注入 + SHTC3 读回 CRC 校验、四舍五入取整、读后睡眠（0xB098）、测量等待 12 ms→20 ms；温湿度读失败保留上次值、连续 3 次失败隐藏、读成功即恢复（human 触点①）。**2026-12-12 仓内已交付**：冻结件 EBR-A1/A2/A3 **3/3 绿**、host 全量套件 **347/3**（3 红 = `p1_auxbar_style` 存量美术锚 AB-A1/A2/A4，零新增红）、scoped r1 绿、integrator final r2 十闸绿（含 ESP-IDF 真编译，`verifier-evidence/rounds/r2.json`，factOk=true）；零契约/需求/架构/债务账本 diff。**剩余（非 blocking 本包合并）**：① 真机五项 EBR-X3（human 持板烧录，planner 停等 `awaiting-human:real-device`）尚未执行；② 参考树厂商驱动减 4 °C 温度补偿是否采用，待参考温度计真机数据后由 human 裁定（plan.md §7.6）。

18. `261212-deploy-dry-run-readonly-stamp-baseline`（server 部署脚本，**Lite/medium**，regression；human-ad-hoc「脚本问题现在起包处理」）：修掉 `deploy.sh --dry-run` 会 `git checkout` 移动部署克隆 HEAD（空跑不读只写），并把部署前漂移核验与每晚巡检的仓库侧基准改为 `.deployed-commit` 戳记录的已部署提交（`verify-deploy.sh --base`），戳缺失/不可解析直接报错、不回落 HEAD（human 触点①裁定把方向 C 并入本包）。**2026-12-12 仓内已交付**：冻结件 DRY-A1..A14 **14/14 绿**（红基线 11 failed/3 passed）、新单测 9 绿、14 条功能验收全部敏感变异实测转红；scoped r2 绿、integrator final r3 十闸全绿（`verifier-evidence/rounds/r3.json`，`ok:true`、observedGateExit=0；unit 135 passed / acceptance 86 passed / firmware 真编译 pass；`factOk=true`）；零契约/需求/架构/固件 diff。**剩余（非 blocking 本包合并）**：① plan §5.2 线上核对 DRY-L1..L5 归主线程部署轮（证据落 `live-evidence.md`）；② `verify-deploy.sh` 尾部 engine-patch 段脱困口提示措辞未改（§3.2 与 §6 冲突取窄）。**上线注意**：修复部署完成前勿在 ECS 跑 `--dry-run`；部署前核对 deploy-clone HEAD = `.deployed-commit`。
## 不进批（保持 debt 状态）

- 观察判据未命中：TECH-261114-vad-split-points-double-add、TECH-261126-preset-override-seed-equal-semantics。
- 待产品拍板：TECH-261016-sd-story-confidentiality、TECH-261023-recording-echo-ghosting。
- 待升级/触发器：ARQ-260906-nvs-csv-wifi-injection、ARQ-260907-openclaw-tools-rejection-rootcause、TECH-261022-device-memory-prompt-overhaul（先做「已消费/剩余」对账，不重新立项）。
- 5 条 accepted risk（证书 / 模拟器双失真 / I1 索引 / 在校时段）。

## 决策留痕

- 2026-12-05 human 裁：① 新建本总流；② W0 三件全上；③ `261024-qa-session-timeout-producer` 与 W0 并行点火。
- 2026-12-05 核对更正：ARQ-261029 不是废条——v1.69 只退役 ※ 字形，firmware 仍以 name 首字符 ※ 作临时信号（渲染为下划线），缺的是 producer 侧前缀。

- **项 12 伴生勘误已修（2026-12-12）**：架构文档 §12 与需求文档 §9 两处行首丢失的行已按损坏前的版本逐字恢复（human 明示的一次性排版勘误，未走变更流程，架构文档 §12 留有记录）。
