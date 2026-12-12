# 进度快照 — 261212-ws-protocol-version-pin / acceptance-author

> 自包含进度记录（Write 覆盖式）。不载 tokens / gates / rounds / verdict。

## 已完成段落

1. 输入面读取：input-brief.md（①/②/④/⑥）、plan.md（§2 设计 / §4 验收断言 / §5 红基线）、
   taskpackage.json（acceptance[] WPV-A1..A5）、boot_auto_connect.acceptance.c 的 kac_* 助手与
   coverage/TEST_CASE 风格、被扫源 websocket_protocol.{h,cc} 与 ws_provision.{h,cc}、
   债务条目 ARQ-260906。
2. 冻结验收件落盘（见下），含 WPV-A1..A5 五个 TEST_CASE + coverage 标记。
3. 红基线通道 1（独立 gcc + runner.c + unity.h stub）实跑：5 Tests / 4 Failures，A1–A4 红
   （行为缺失）、A5 绿；红因全部 = 本 story 缺失的真实行为。
4. 绿路可达性 + 变异敏感性自检（scratch 副本，未触实现）：修复态 5/0；A1/A2/A3/A4 四个单点
   变异各自只翻红对应断言，其余保持绿。scratch 脚本已删除。
5. C 类实编：验收件以 `-Wall -Wextra -Werror` 独立编译通过。
6. 红基线通道 2（冷构建 host 套件）实跑：347 Tests / 3 Failures / 0 Ignored，3 红 = 既有存量
   p1_auxbar_style AB-A1 / AB-A2 / AB-A4，零其它红；新验收件此时未登记进 host_app CMakeLists
   （builder FIRST ACTION），故通道 2 不含新件——预期，非遗漏。

## 已落盘文件

- `firmware/main/test/ws_protocol_version_pinned.acceptance.c`（冻结验收件，WPV-A1..A5）
- `firmware/main/test/acceptance/red-baseline/wpv_red_wrapper.sh`（红基线通道 1 wrapper，
  仓根相对路径即此）

## 下一步

planner Step 8b 对账；builder FIRST ACTION = 把新验收件登记进
`firmware/main/test/host_app/main/CMakeLists.txt` 的 HOST_ACCEPTANCE_SRCS（置于
host_infra_smoke 之前）。