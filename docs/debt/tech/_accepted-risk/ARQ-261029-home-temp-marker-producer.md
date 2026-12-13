---
id: ARQ-261029-home-temp-marker-producer
title: F-9 首页临时事件下划线——上游写入侧从不往 name 落 ※ 前缀，[U1] 机制真机永不触发
domain: tech
status: accepted-risk
severity: MAJOR
owner: ""
trigger: human 2026-12-10 复核后裁「不修 P1，只做 P2」→ accepted-risk；重开条件 = 首页临时事件下划线被重新判为用户可见需求，或 M6 P3 终端收口轮要求补齐该观测样本
opened: 2026-10-29
closed: ""
closedBy: ""
paths: ["server/gateway/schedule.py", "firmware/main/display/home_p1.c"]
source: delivery/taskpackages/261028-m6-k2a-p1-home-16px/taskpackage.json notes 升级② + human 2026-10-29 裁定（pod-events / AskUserQuestion 留痕）
---

P1 包 acceptance-author 冻结轮跨端核对实况：server/gateway/schedule.py 的 home_upcoming_payload 逐项 {time,name} verbatim——**现网 producer（front / OpenClaw 写入侧）从不往 name 写任何临时标记**。服务端临时性由 flags bit0 承载，但 home 载荷剥 flags（wire 不变是 F-9 的原裁定），v1.68 线框「春游 ※临时」从未在设备落地。P1 冻结件 [U1] 钉的「name 首字符 ※（U+203B）= 临时」是 firmware 消费半唯一零 wire 通道——机制本身可全绿，但上游不写 ※ 则真机永不触发。

**human 2026-10-29 裁定**：上游补写入侧任务——临时事件创建路径（front / OpenClaw 工具写入侧）在 name 落 `※` 前缀，wire 不变、不扩字段，符合 F-9 原裁定「不改 wire、不扩字段」；须在 M6 统一真机轮（P0 探针 + P1 首页 + P2/P3 终端轮）之前落位，否则该轮下划线观测无样本。

**处置去向**：server/OpenClaw 侧单面实现小任务——走 /triage-change 分流立包，或并入既有 server 侧批次；完成判据 = 创建临时事件后设备侧 home 载荷 name 首字符为 0x203B（真机统一轮观测）。P1 固件消费半不阻塞本条目（[U1] 断言照钉，[M] 键 p1_home_p1_h_no_temp_field 负向锁不扩字段）。

---

**2026-12-10 human 复核与裁决（append-only，status: blocker → accepted-risk）**：

- **复核触发**：human 质疑「补 ※ 前缀——这不是已经改成下划线了吗，为什么还补？」要求先确认问题是否仍存在。
- **复核证据（fresh 实跑）**：
  - `docs/requirements.md:225/:277/:953`：v1.69 退役的是**显示出来的 ※ 字形**（「标记 = 事件名下画线」「※ 前缀全设备退役」），不是机器信号。
  - `firmware/main/display/home_p1.c:849-866`：`p1_strip_temp_marker` 按 `name` 首字符 `0x203B` 触发下划线并剥离字形——※ 是**不可见带内信号**。
  - `server/gateway/schedule.py:450-453`：`home_upcoming_payload` 只发 `{time,name}`、剥 flags；实跑输出 `{"time":"14:00","name":"牙医复诊"}`，无 ※。
  - `firmware/main/test/p1_home_16px.acceptance.c:107-108`：冻结件自述「上游须在临时事件 name 落 ※，否则本机制 host 全绿而真机永不触发」。
  - 结论：**问题真实存在**——首页「接下来」区的临时事件下划线在真机从未出现；课表页（P2）走 `flags bit0` 不受影响。
- **human 裁决原话**：「不修 P1，只做 P2」（2026-12-10 AskUserQuestion）。
- **风险接受内容**：首页临时事件下划线属**观感项**，不是数据错误；consumer 半 host 全绿、真机永不触发；M6 P3 终端收口轮的下划线观测继续按「观测受限」记录，不宣称真机实证。
- **重开条件**：首页临时事件下划线被重新判为用户可见需求，或 M6 P3 收口轮要求补齐该样本。
