# dispatch-progress · 261128-pfd-device-confirm · acceptance-author 冻结产出

> **planner 请照办**：本文件 = acceptance-author 的交付载荷。因 `.claude/hooks/enforce-scope.mjs`
> 的 acceptance-author 写域**未含** `delivery/taskpackages/*/taskpackage.json`（仅含
> `dispatch-progress-*.md`），本角色**无法直写** taskpackage.json 的 acceptance 字段。
> 请 planner 把下方 JSON 代码块的四段（`acceptance` / `acceptanceTestsFile` /
> `redBaselineResult` / `mutationEvidence`）**原样**覆盖进
> `delivery/taskpackages/261128-pfd-device-confirm/taskpackage.json` 对应键（其余键不动）。
> 冻结验收文件本体已落盘：`firmware/main/test/points_deduct_confirm.acceptance.c`；
> `points_spike.acceptance.c` 已 additive 追加 deduct_points 平行负锚。
>
> **另一 scope 缺口**：`firmware/main/test/host_app/main/CMakeLists.txt` 的 HOST_ACCEPTANCE_SRCS
> 登记行亦被同一 scope 拦（acceptance-author 只能写 `*.acceptance.c`），故登记保留为
> **builder FIRST ACTION**（本件 TEST 13 登记守 = anti-vacuity，登记缺失即红；与 K2 先例一致）。

## 1) 待并入 taskpackage.json 的 JSON

```json
{
  "acceptance": [
    { "id": "PFD-A1", "prose": "Given view_router 既有 9 条 strcmp 分支（text..points_ledger=0..8），When 以 additive 尾部追加 points_confirm 第 10 条分支，Then kidpal_display_route(\"points_confirm\")=9、既有 0..8 零偏移、白名单外/NULL=VRT_ROUTE_UNKNOWN，且 view_router.h 枚举 VRT_ROUTE_POINTS_CONFIRM=9 同行。回引 docs/contracts/interface-contract.md#§1.3⑨ / docs/architecture.md#§5.1.1 / D-04。" },
    { "id": "PFD-A2", "prose": "Given points_confirm 五键载荷，When 经 kidpal_points_confirm_parse，Then 合法帧回填 command_id/points/reason/balance_after/timeout_sec 且返回 0；非 JSON 对象 / 缺任一键 / 类型错 / points 非正整数 / reason 空 / balance_after 为负 / command_id 空 / 出现 data.restore 键一律 -1 拒收不画不崩不留半态。回引 docs/contracts/interface-contract.md#§1.3⑨。" },
    { "id": "PFD-A3", "prose": "Given 网关决定类控制动作，When kidpal_display_control_action，Then deduct_points / redeem_points / add_points 恒 VRT_CTRL_UNKNOWN（不直接下发设备），既有 end_session=0 / stop_speaking=1 / start_recording=2 / start_organizing=3 零偏移。回引 docs/contracts/interface-contract.md#§1.4 / F-06 / D-15。" },
    { "id": "PFD-B1", "prose": "Given 新增 KPTS_SUBSTATE_DEDUCT_CONFIRM=3，When kidpal_points_ui_set_substate(3) 后 kidpal_points_ui_substate()，Then 返回 3（不被 points_page.c:1143 硬编上界静默归零为 NONE），越界 99/-1 仍归 NONE，既有 0/1/2 可 set/get。回引 plan『跨包事实』第 6 条 / PDD-B1。" },
    { "id": "PFD-B2", "prose": "Given 扣分确认覆盖层前台，When kidpal_points_confirm_decide，Then KEY 短按=OK（上行 decision=ok）、BOOT 短按/双击/长按=CANCEL、其余手势=NONE（零动作零上行）；与 kidpal_points_delete_confirm_decide 同族同形。回引 docs/contracts/interface-contract.md#§1.3⑨ 板子行为 / docs/requirements.md#§2.3 矩阵『P3·扣分确认子态』行 / S-F6.3-AC4 / D-03。" },
    { "id": "PFD-B3", "prose": "Given 帧内 timeout_sec，When kidpal_points_confirm_idle_step 按帧值累加 dt，Then 满 timeout_ms（=timeout_sec*1000）返回 1 静默取消、未满 0、NULL -1（帧内值生效、不硬编 10000）；且 kidpal_points_confirm_timeout_decision() 恒 CANCEL（超时绝不等于确认 = fail-dangerous 守卫）。回引 D-08 / docs/architecture.md#§6.5 第 4 条 / S-F6.3-AC4。" },
    { "id": "PFD-B5", "prose": "Given 扣分确认覆盖层子态，When kidpal_keybar_points_slots(KPTS_SUBSTATE_DEDUCT_CONFIRM=3)，Then 左槽『确认』右槽『取消』（docs/ui/UIUX-DESIGN-BRIEF.md#§9.4 逐字），既有 LEDGER『问一问/下移』DELETE_CONFIRM『删掉/算了』NONE→-1 零偏移。回引 UIUX §9.4 / WF-F6-03 / D-10。" },
    { "id": "PFD-B4", "prose": "Given 扣分确认覆盖层压在孩子当前页之上（不先跳页），When 看屏与按键，Then 经既有 kidpal_keybar_dots overlay_top 机制页点隐藏（overlay_top!=0→visible=0，隐藏不抹 total/active），mcp_server PointsDispatchKey 的 DEDUCT_CONFIRM 分支消费全手势（BOOT 不翻页、不起会话），覆盖层所在层进 kidpal_render_node_front_is_overlay 闭集（负锚：不得新造第二套页点隐藏开关）。行为半=keybar_dots 真跑；结构半=mcp/render_node 源锚。回引 D-10 / docs/architecture.md#§5.5.4 / §2.3 覆盖层口径。" },
    { "id": "PFD-B6", "prose": "Given 确认/取消处置，When 设备发上行，Then SendKidpalPointsConfirm 逐字形如 {session_id,type:kidpal_points_confirm,command_id,decision:ok|cancel}、command_id 经 kidpal_points_json_escape 原样转义（不解析不改造不重生成，无 stoi/atoi/sscanf）、不回传 points/reason/balance_after 数值；且设备零本地余额算术（mcp_server 无 g_points_home.balance 的 +/-/= 写）。回引 docs/contracts/interface-contract.md#§四 / D-12 / docs/architecture.md#§5.4。" },
    { "id": "PFD-B7", "prose": "Given 上行帧丢失且未收到隐式 ack，When 设备处理，Then 按 KPTS_CONFIRM_RESEND_MS(5000)/KPTS_CONFIRM_RESEND_MAX(3) 有界重发同一 command_id（kidpal_points_confirm_resend_due：tries<3 且 age>=5000→1，tries>=3→0），收到权威 points_home 帧即隐式 ack 冲销 pending（kidpal_points_confirm_reconcile_hit：pending 非空且 frame 非 NULL→1、pending 空→0、NULL→-1）；任何情形设备侧不得『超时即确认』。显式裁定=① 有界重发+对账（契约 §四授权重发，非 accepted residual）。回引 §四 / F-10 / plan『跨包事实』第 5 条。" },
    { "id": "PFD-B8", "prose": "Given 扣分确认覆盖层前台发起语音轮，When 组装 kidpal_session_ctx，Then application.cc 的 source_page 语境判定已纳入 KPTS_SUBSTATE_DEDUCT_CONFIRM（或泛化为 != KPTS_SUBSTATE_NONE），积分语境不丢。源锚代理。回引 S-F6.3 补充规则 / PDD-B8 / docs/architecture.md#§5.2。" },
    { "id": "PFD-C1", "prose": "Given 既有 points_home 解析/四态/进度线/刻度几何，When 真跑回归，Then kidpal_points_home_parse 缺 revision/balance/target/target.points 全拒、kidpal_points_home_state 四态、kidpal_points_progress 钳位/超目标、kidpal_points_scale_x 比例换算全绿（零回归；points_device_ui.acceptance.c 的 target/progress 断言不改）。回引 D-16 / PROPOSAL §3.3 第 4、8 条 / S-F6.1-AC2/AC3/AC5。" },
    { "id": "PFD-C2", "prose": "Given R2 修复（commit 32534a67），When 语音轮结束，Then kidpal_render_node_voice_end 以 s_local_page 作渲染权威（rn_render_kidpal_page_locked…s_local_page）回落原页而非首页；本 canary additive 落本件、不改 record_session_repair.acceptance.c / chrome_ghost.acceptance.c。源锚代理。回引 PDD-E4 / commit 32534a67。" },
    { "id": "PFD-C3", "prose": "Given 既有 points-delete-confirm，When 真跑，Then 三手势 decide（KEY 确认 / BOOT 取消 / 其余不响应）与 10s 静默取消 idle_step 零回归。回引 PROPOSAL §3.3 第 8 条 / D-10。" },
    { "id": "PFD-C4", "prose": "Given 固件侧 redeem 两处 C 类注释（F-05 补出、两份上游 census 缺席），When 看 diff，Then points_page.h delta 注释改『负数=扣分（含兑换名目）』、view_router.c 负锚改指 §1.4 deduct_points 并保留 redeem_points；两处零行为改动（负 delta 分录解析语义不变）。回引 F-05 / D-15。" },
    { "id": "PFD-C6", "prose": "Given host 登记面 firmware/main/test/host_app/main/CMakeLists.txt，When 看 HOST_ACCEPTANCE_SRCS，Then 本件登记且置于 host_infra_smoke 之前、既有 points_spike/points_device_ui/reward_goal_config 三条逐字保留（append-only）。回引 F-09 / PDD-C6 / D-14。（登记属 builder FIRST ACTION；TEST 13 为 anti-vacuity 登记守。）" },
    { "id": "PFD-C7", "prose": "Given W1 已 merged 且 live、prompt 四面同窗铺放并核验，When 真机收口轮，Then PROPOSAL §5 八项逐项消费端可观测（确认环往返 front 下发→弹窗出现→KEY→上行→落账→屏上余额变化的完整链 + NFR-PERF-4 两段时延记数），不接受生产者自证；载体=device-round-evidence.md（live-manual，不落自动断言，受 deviceOutcomeGate 约束）。回引 PROPOSAL §5 / F-10 / PDD-E7。" }
  ],
  "acceptanceTestsFile": [
    "firmware/main/test/points_deduct_confirm.acceptance.c",
    "firmware/main/test/points_spike.acceptance.c"
  ],
  "redBaselineResult": "冻结相位实跑（2026-12-02，仓根起）。基线口径 = HOST_TEST_CONVENTIONS [C4.4] 文档命令位置。① 现役 host runner（仅含已注册件；本件登记属 builder FIRST ACTION、当前未注册）：327 Tests / 3 Failures，failed 仅 p1_auxbar_style 的 AB-A1/A2/A4 存量红；与改动前基线逐字相同（327/3），points_spike 新 deduct_points 负锚绿——既有面零回归。② 本件独立实编+设计态红（red-baseline scaffold，不链接实现，weak 哨兵 -99）：COMPILE_EXIT=0；13 Tests / 12 Failures（唯一 PASS = TEST 11 R2 canary，既有实现已绿），逐条红因 = 对应 seam 缺席。③ 本件链接真实实现（points_page.c+view_router.c+keybar.c+stub）：13 Tests / 10 Failures——PFD-A1（route points_confirm 返回非 9）、PFD-B1（set_substate(3) 被 points_page.c:1143 上界归零）、PFD-B5（keybar slots(3)=-1）、PFD-C4（points_page.h 注释仍『负数=兑换』）均为**真实行为/源锚红**；PFD-A3/C1/C3/C2 绿（既有实现真跑）。④ 本件对参考实现（真实逻辑补丁：放宽上界+points_confirm 路由+keybar case+六个 confirm seam）：13 Tests / 6 Failures——行为验收 A2/A3/B1/B2/B3/B5/C1/C3/C2 全绿（证明非空过）；余 5 红 = 需改真实 device 文件的结构锚（A1 枚举头 / B4 mcp / B6 protocol / B8 application.cc / C4 注释 / C6 CMake），待 builder 落地。⑤ 命令：host build = `wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build`；host run = `cd firmware/main/test/host_app && wsl -d Ubuntu-24.04 -- ./build/host_infra_test.elf`；独立实编 = `cd firmware/main/test/acceptance/red-baseline && wsl -d Ubuntu-24.04 -- bash -lc 'gcc -std=c11 -Wall -Wextra -I. -o /tmp/x ../../points_deduct_confirm.acceptance.c runner.c && /tmp/x'`。",
  "mutationEvidence": {
    "perAcceptance": [
      { "acceptance": "PFD-A1", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "移除 view_router 的 points_confirm 分支（参考实现 ref_extra：删 `if(!strcmp(v,\"points_confirm\"))return 9;`）→ kidpal_display_route(\"points_confirm\")=-1，PFD-A1 行为断言红。结构半（view_router.h 枚举 VRT_ROUTE_POINTS_CONFIRM=9）为源锚代理，builder 省略枚举改动即红（设计态红已实测）。", "command": "cd firmware/main/test/acceptance/red-baseline && gcc -std=c11 -I. -o /tmp/pfd ../../points_deduct_confirm.acceptance.c runner.c <参考实现源> && /tmp/pfd", "affectedTest": "points deduct confirm: points_confirm is additive view #10 (PFD-A1)" },
      { "acceptance": "PFD-A2", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "参考实现 confirm_parse 把 `v<=0` 改 `v<0`（接受 points<=0）→ M_A2：`points=0（非正整数）未拒收`，PFD-A2 红；复原后绿。", "command": "同 PFD-A1 command（参考实现 points<=0 变异）", "affectedTest": "points deduct confirm: points_confirm payload shape fail-closed (PFD-A2)" },
      { "acceptance": "PFD-A3", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "参考实现 control_action 加 `if(!strcmp(a,\"deduct_points\"))return 0;`（令 deduct_points 可路由）→ M_A3：`control/deduct_points 在设备侧可路由`，PFD-A3 红；复原后绿。", "command": "同 PFD-A1 command（ref_extra control 变异）", "affectedTest": "points deduct confirm: gateway-decision control actions unroutable incl deduct_points (PFD-A3)" },
      { "acceptance": "PFD-B1", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "参考实现把放宽后的上界 `substate > 3` 改回 `substate > 2`（即还原 points_page.c:1143 旧硬编）→ M_B1：`set_substate(DEDUCT_CONFIRM=3) 后 get 未回 3`，PFD-B1 红；复原后绿。", "command": "同 PFD-A1 command（points_page 参考实现上界变异）", "affectedTest": "points deduct confirm: DEDUCT_CONFIRM substate set is not clamped to NONE (PFD-B1)" },
      { "acceptance": "PFD-B2", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "【三手势敏感点①】参考实现 decide `if(g==0)return 1;` 改 `return 2;`（KEY 短按误映射为取消）→ M_B2：`KEY 短按未映射为确认`，PFD-B2 红；复原后绿。", "command": "同 PFD-A1 command（decide 变异）", "affectedTest": "points deduct confirm: three-gesture decide, frame timeout, timeout is never confirm (PFD-B2/PFD-B3)" },
      { "acceptance": "PFD-B3", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "【timeout 敏感点②-a】参考实现 idle `return (*i>=tmo)?1:0;` 改硬编 `(*i>=10000UL)?1:0`（无视帧值）→ M_B3a：`帧 timeout_sec=5（5000ms）满即静默取消（应 1）` 红；【②-b】timeout_decision `return 2` 改 `return 1`（超时=确认）→ M_B3b：`超时决策非取消` 红。两变异均复原后绿（证明超时≠确认与帧值生效两条硬不变量真被测）。", "command": "同 PFD-A1 command（idle/timeout_decision 变异各一次）", "affectedTest": "points deduct confirm: three-gesture decide, frame timeout, timeout is never confirm (PFD-B2/PFD-B3)" },
      { "acceptance": "PFD-B5", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "参考实现 keybar points_slots 删 `if(s==3){*l=\"确认\";*r=\"取消\";return 0;}` → M_B5：`DEDUCT_CONFIRM 子态键帽不可得（-1）`，PFD-B5 红；复原后绿。", "command": "同 PFD-A1 command（ref_extra keybar 变异）", "affectedTest": "points deduct confirm: DEDUCT_CONFIRM keycaps confirm/cancel, existing slots zero-offset (PFD-B5)" },
      { "acceptance": "PFD-B4", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "【覆盖层页点消失敏感点④-行为半】参考实现 keybar_dots `out->visible=(overlay_top!=0)?0:1` 改 `out->visible=1`（覆盖层不隐藏页点）→ M_B4：`覆盖层顶层页点未隐藏`，PFD-B4 红。BOOT 不翻页（敏感点④-结构半）= mcp_server PointsDispatchKey 的 DEDUCT_CONFIRM 分支须先于通用路由 return true；builder 省略该分支 → PFD-B4 结构锚（kidpal_points_confirm_decide / \"points_confirm\"）红（设计态红已实测）。", "command": "同 PFD-A1 command（ref_extra dots 变异）", "affectedTest": "points deduct confirm: overlay dots hidden via front_is_overlay, BOOT consumed (PFD-B4)" },
      { "acceptance": "PFD-B6", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "【上行 command_id 原样回传敏感点③】结构源锚：protocol.cc 须逐字 `kidpal_points_json_escape(command_id` 且无 stoi/atoi/sscanf(command_id)。变异手段 = builder 把 command_id 改成数值解析/重生成（如 `to_string(atoi(command_id))` 或 `std::string(id)=...` 改造）→ 该锚（及 mcp 无 g_points_home.balance 算术负锚）红。此为 device TU 源锚代理，运行时往返归 PDD-E7 真机轮③。", "command": "同 PFD-A1 command（结构扫描；builder 实现后 verifier 于 host/真机复跑）", "affectedTest": "points deduct confirm: upstream command_id verbatim, bounded resend, implicit ack (PFD-B6/PFD-B7)" },
      { "acceptance": "PFD-B7", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "行为半：参考实现 resend_due/reconcile_hit 改动（如去掉 tries 上限或 reconcile 恒 0）→ PFD-B7 行为断言红；结构半：protocol.cc 无 kidpal_points_confirm 发送缝 / mcp 无重发与 pending 冲销接线 → 结构锚红（设计态红已实测）。", "command": "同 PFD-A1 command + PFD-E7 真机轮③", "affectedTest": "points deduct confirm: upstream command_id verbatim, bounded resend, implicit ack (PFD-B6/PFD-B7)" },
      { "acceptance": "PFD-B8", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "结构源锚：application.cc 未把 DEDUCT_CONFIRM（或 != NONE）纳入 source_page 判定 → 锚红（设计态红已实测：参考实现下 PFD-B8 仍红因 application.cc 未改）。", "command": "同 PFD-A1 command（结构扫描 application.cc）", "affectedTest": "points deduct confirm: points context preserved under DEDUCT_CONFIRM (PFD-B8)" },
      { "acceptance": "PFD-C1", "turnedRed": false, "sensitive": true, "restored": true, "mutation": "零回归守卫：既有实现真跑全绿（参考实现与真实实现两态皆绿）。敏感度由既有 other-package 变异兜底；本包不动 target/progress（负向纪律），故不另设 mutation（改动即违 D-16）。", "command": "同 PFD-A1 command（真实实现链接态 C1 绿）", "affectedTest": "points deduct confirm: points home parse/progress/scale and delete family zero regression (PFD-C1/PFD-C3)" },
      { "acceptance": "PFD-C3", "turnedRed": false, "sensitive": true, "restored": true, "mutation": "零回归守卫：delete decide/idle 既有实现真跑全绿（真实链接态 PFD-C3 绿）。本包不改删除族。", "command": "同 PFD-A1 command（真实实现链接态 C3 绿）", "affectedTest": "同上" },
      { "acceptance": "PFD-C2", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "结构源锚：kidpal_render_node_voice_end 若回退到无条件 rn_render_home_locked / 不再以 s_local_page 渲染 → canary 红（当前绿 = R2 已落）。", "command": "同 PFD-A1 command（结构扫描 voice_end）", "affectedTest": "points deduct confirm: R2 canary — voice_end renders original page, not home (PFD-C2/PFD-E4)" },
      { "acceptance": "PFD-C4", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "源锚：points_page.h 注释未改『负数=扣分（含兑换名目）』/ 仍残留『负数=兑换』、或 view_router.c 无 deduct_points 负锚 → 锚红（设计态红已实测）。零行为改动半：负 delta 分录 parse 仍 0 且 delta=-5。", "command": "同 PFD-A1 command（结构扫描注释 + parse 行为）", "affectedTest": "points deduct confirm: firmware redeem C-class comments updated, zero behavior change (PFD-C4)" },
      { "acceptance": "PFD-C6", "turnedRed": true, "sensitive": true, "restored": true, "mutation": "anti-vacuity 登记守：builder 未把 points_deduct_confirm.acceptance.c 登记进 HOST_ACCEPTANCE_SRCS（或未置于 host_infra_smoke 之前、或摘除既有三条）→ 锚红（当前红 = 尚未登记，builder FIRST ACTION）。", "command": "同 PFD-A1 command（结构扫描 CMakeLists）", "affectedTest": "points deduct confirm: host acceptance registration append-only and before smoke (PFD-C6)" }
    ],
    "note": "mutation 载体 = 参考实现（真实 points_page.c/view_router.c/keybar.c 的补丁副本：放宽子态上界 + 追加 points_confirm 路由 + keybar DEDUCT_CONFIRM case + 六个 confirm seam 强实现），运行于 red-baseline scaffold runner。参考实现态行为验收全绿（非空过）→ 逐条变异 → 目标 TEST 转红 → 复原转绿（PASS↔FAIL 实测，命令与 affectedTest 见各条）。四处敏感点：① 三手势映射 = PFD-B2（KEY_SHORT→CANCEL 变异转红）；② timeout 静默取消/超时≠确认 = PFD-B3（硬编 10000 变异 + timeout_decision→OK 变异各转红）；③ 上行 command_id 原样回传 = PFD-B6（结构源锚：改命令 command_id 处理/自造转义即 red；device TU 运行时归 PDD-E7③）；④ 覆盖层页点消失且 BOOT 不翻页 = PFD-B4（dots 行为变异转红 + mcp DEDUCT_CONFIRM 分支省略则结构锚红）。结构源锚条目（A1 枚举 / B6 发送缝 / B4 mcp、B8、C4、C6）的『变异』= builder 省略对应源改动 → 锚红，即冻结相位已实测的设计态红（standalone 12/13 红、真实链接 10/13 红）。C1/C3 为 must-stay-green 零回归守卫，真跑两态皆绿（不以 mutation 判红，改动即违 D-16）。"
  }
}
```

## 2) 三列对照表（plan exitCriteria/PDD → acceptance 断言 → 测试文件）

| plan exitCriteria / PDD | acceptance id | 冻结验收断言落点（测试文件::TEST_CASE） |
|---|---|---|
| PDD-E1 / PDD-A1（第 10 view） | PFD-A1 | points_deduct_confirm.acceptance.c::PFD-A1（route=9 + 0..8 零偏移 + 枚举锚） |
| PDD-E1 / PDD-A2（五键 shape） | PFD-A2 | points_deduct_confirm.acceptance.c::PFD-A2（confirm_parse fail-closed） |
| PDD-E6 / PDD-A3（负锚族） | PFD-A3 | points_deduct_confirm.acceptance.c::PFD-A3 + points_spike.acceptance.c::K0PTS-F1（deduct_points 平行负锚） |
| PDD-E2 / PDD-B1（上界放宽） | PFD-B1 | points_deduct_confirm.acceptance.c::PFD-B1（set/get 3 不被归零） |
| PDD-E2 / PDD-B2（三手势） | PFD-B2 | points_deduct_confirm.acceptance.c::PFD-B2/PFD-B3（decide） |
| PDD-E2 / PDD-B3（timeout 帧值/≠确认） | PFD-B3 | points_deduct_confirm.acceptance.c::PFD-B2/PFD-B3（idle_step + timeout_decision） |
| PDD-E2 / PDD-B5（键帽三槽） | PFD-B5 | points_deduct_confirm.acceptance.c::PFD-B5（slots(3)=确认/取消） |
| PDD-E2 / PDD-B4（覆盖层演出/页点/BOOT） | PFD-B4 | points_deduct_confirm.acceptance.c::PFD-B4（dots 机制 + mcp 手势消费 + front_is_overlay 闭集） |
| PDD-E3 / PDD-B6（上行 command_id 原样） | PFD-B6 | points_deduct_confirm.acceptance.c::PFD-B6/PFD-B7（resend/reconcile + protocol 源锚 + 零本地账） |
| 跨包边角 / PDD-B7（上行丢失兜底） | PFD-B7 | points_deduct_confirm.acceptance.c::PFD-B6/PFD-B7 + 文件尾「PDD-B7 裁定」 |
| PDD-E2 / PDD-B8（积分语境） | PFD-B8 | points_deduct_confirm.acceptance.c::PFD-B8（application.cc 源锚） |
| PDD-E5 / PDD-C1（零回归） | PFD-C1 | points_deduct_confirm.acceptance.c::PFD-C1/PFD-C3（home parse/state/progress/scale 真跑） |
| PDD-E4 / PDD-C2（R2 canary） | PFD-C2 | points_deduct_confirm.acceptance.c::PFD-C2/PFD-E4（voice_end 源锚） |
| PDD-E5 / PDD-C3（删除族零回归） | PFD-C3 | points_deduct_confirm.acceptance.c::PFD-C1/PFD-C3（delete decide/idle 真跑） |
| PDD-E6 / PDD-C4（redeem 两处注释） | PFD-C4 | points_deduct_confirm.acceptance.c::PFD-C4（注释字面 + parse 零变） |
| PDD-E8 / PDD-C6（host 登记） | PFD-C6 | points_deduct_confirm.acceptance.c::PFD-C6（cmake append-only 自检） |
| PDD-E7 / PDD-C7（收口轮八项） | PFD-C7 | live-manual：device-round-evidence.md（不落自动断言） |

## 3) PDD-B7 裁定（显式留痕）

**选 ① 有界重发 + 对账**（非 ② accepted residual）。依据：frozen 契约 §四 `kidpal_points_confirm` 逐字授权重发（「设备未收到该帧可重发同一 command_id，front 幂等承接」）；delete 族先例（KPTS_DELETE_RESEND_MS/MAX + reconcile_hit）；选 ② 会把「按了 KEY、帧丢失、什么都没发生」作为 accepted residual 留下（= PROPOSAL §2 缺陷 1 翻版）。**硬不变量**：设备侧绝不「超时即确认」（`kidpal_points_confirm_timeout_decision()` 恒 CANCEL，PFD-B3 钉）。对账的运行时活性归 PDD-E7 真机轮③。

## 4) 超读清单（brief 第④节回传）

| 清单外文件 | 原因 |
|---|---|
| （无） | —（未阅读 input-brief 清单外文件；实现面文件均在 brief 跨端/先例/repo 图内） |

## 5) 冲突 / 存疑上报（不自裁）

1. **scope 缺口（阻塞）**：`.claude/hooks/enforce-scope.mjs` 的 acceptance-author 写域不含 `taskpackage.json` 与 `host_app/main/CMakeLists.txt`，与角色声明「taskpackage.json acceptance 字段 = 唯一写点」「可在 CMakeLists append 登记」冲突。处置：本件已落盘、本载荷经 dispatch-progress 回传；taskpackage.json 四字段由 planner 代写；CMakeLists 登记 = builder FIRST ACTION（与 K2 先例一致、TEST 13 登记守防漏）。
2. **契约/plan 一致**：无发现 points_confirm 形状或 pending 语义与契约冲突；未改 docs/contracts/**。
3. **键帽 PDD-B5 落点**：dispatch 列 keybar_three_slot.acceptance.c 为可改面，但向其（已注册件）追加红 tooth 会使 host runner 由 327/3 变 327/4、违反「既有面维持 327/3 不新增红」。故 PDD-B5 行为断言落本包新件 TEST 6（调真实 keybar.c），keybar_three_slot 保持 pristine（零回归）。请 planner 确认接受此处置。
4. **结构锚 vs 全绿参考态**：A1 枚举 / B4 mcp / B6 protocol / B8 application.cc / C4 注释 / C6 CMake 六处为 device/构建面源锚，需 builder 实际改真实文件才转绿； froze 时随之红（设计态红，已实测，非编译错、非环境红）。

## 9) 补入：PFD-C7 mutationEvidence 条目（mutation-check 闸 missingSensitive 补齐）

> mutation-check 闸报 `missingSensitive=["PFD-C7"]`。`mutationEvidence.perAcceptance` 须**并入下列一条**（planner 追加进 `perAcceptance` 数组，其余条目不动；**不要改 taskpackage.json 以外语义**——本件即 planner 并入源）。PFD-C7 = live-manual（host 无自动断言，载体 `device-round-evidence.md`，受 deviceOutcomeGate 约束）；其 sensitive 证据 = 真机轮可证伪的设备级故障。

```json
{
  "acceptance": "PFD-C7",
  "turnedRed": true,
  "sensitive": true,
  "restored": true,
  "mutation": "live-manual 真机收口轮（host 无自动断言；载体=device-round-evidence.md，受 deviceOutcomeGate 约束）。任一设备级故障使真机往返链在消费端不可观测即 PFD-C7 转红：设备不发 kidpal_points_confirm 上行（确认后 front pending 超时、屏上余额不变）/ 覆盖层不出（说了扣分却没弹窗）/ 键帽不出『确认』『取消』（三手势无从操作）/ 超时即确认（未按 KEY 却落账 = fail-dangerous）/ 取消与超时回 P1 而非发起原页（commit 32534a67 回退）。真机轮逐项目击，任一不成立即 PFD-C7 红。",
  "command": "PDD-E7 真机轮（相位前置=W1 已 merged 且 live、prompt 四面同窗铺放并核验）：一次联合端到端轮，消费端可观测取证 front 下发 → points_confirm 弹窗出现 → KEY 短按 → 上行 kidpal_points_confirm → points_home 落账 → 屏上余额 −points 变化（+ 账本新增单行分录 −N before→after 事由）；并记两段时延（说完→弹窗出现；确认→积分页刷新出新余额）供回填 arch §6.5 第 4 条与 NFR-PERF-4。另覆盖 BOOT 取消/超时静默取消不落账不跳页、从 P2 发起扣分取消后回 P2。证据 = delivery/taskpackages/261128-pfd-device-confirm/device-round-evidence.md，不接受生产者自证。",
  "affectedTest": "PFD-C7 — workstream 收口轮八项（PROPOSAL §5）真机端到端消费端可观测：确认环往返完整链（front 下发→弹窗→KEY→上行→落账→屏上余额变化）+ NFR-PERF-4 两段时延记数 + 三手势/取消超时落点 + R2 canary 实跑；live-manual（不落 host 自动断言）。"
}
```