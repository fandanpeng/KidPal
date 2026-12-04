/*
 * Frozen acceptance tests — TaskPackage 261128-pfd-device-confirm（host 面）。
 * (subsystem: firmware/main —— display/points_page 覆盖层子态与 points_confirm 载荷
 *  shape 校验 + display/view_router points_confirm 第 10 view + display/keybar 三槽
 *  键帽与页点消失 + display/kidpal_render_node 覆盖层演出与回落路径 + mcp_server
 *  手势分派 + protocols 上行发送缝 + host 验收登记; rigor=full; riskTier=high;
 *  sourceType=proposal; workstream 261128-points-freeform-deduct)。
 *
 * Story 语义权威 = docs/requirements.md v1.73（updating）:
 *   - S-F6.3 AC4（扣分即时生效 + 设备端确认弹窗：整屏覆盖压当前页之上、KEY 确认 /
 *     BOOT 取消 / timeout_sec 静默取消、取消与超时不落账不跳页、确认后跳积分本页
 *     展示新余额、落点两支不回落首页）；
 *   - S-F6.3 AC1（完整扣分句触发）/ AC6（断网可见安抚）——本包只消费 front 下发的
 *     points_confirm 帧，不本地判护栏；
 *   - S-F6.1 AC1/AC2/AC3/AC5 / S-F6.2 AC1/AC3/AC4 零回归（窄读：主页与进度线不重画）；
 *   - §2.3 键位矩阵「P3 · 扣分确认子态」行；NFR-PERF-4（软时延，真机半）；NFR-OFF-1
 *     （设备零写权、零本地账本）。
 * FROZEN 契约 = docs/contracts/interface-contract.md:
 *   - §1.3⑨ points_confirm（五键 command_id(str)/points(正整数)/reason(非空)/
 *     balance_after(整数且不为负)/timeout_sec(正整数)，restore 键出现即拒、来源门禁
 *     self_push）；§1.4 deduct_points（网关决定类，front 截获执行、不直接下发设备）；
 *   - §四 kidpal_points_confirm（上行 command_id 原样回传、decision ∈ {ok,cancel}、
 *     设备不回传数值、落账结果由 points_home 帧承载 = 隐式 ack；可重发同一 command_id）。
 * FROZEN PROPOSAL 261128-points-freeform-deduct D-03/D-04/D-08/D-10/D-12/D-15/D-16。
 *
 * Nature: 行为级（新 seam 纯逻辑真函数 + weak 哨兵：实现未编入前哨兵恒返回
 * KPD_UNIMPLEMENTED = 「冻结契约未实现」设计态红，不是编译错）+ 结构级（真实
 * 工作树源锚扫描；device TU kidpal_render_node.cc / mcp_server.cc / application.cc /
 * protocols 目录的 .cc 不进 host 构建，源锚代理承载——运行时归 PDD-E7 真机轮）。
 *
 * 本文件**不 include** display/points_page.h / view_router.h / keybar.h（镜像公共
 * 形状，K2 points_device_ui 先例；落地后 host runner 中 display/points_page.c +
 * view_router.c + keybar.c 的强符号覆盖本文件 weak 哨兵）。
 *
 * ===========================================================================
 * 设备结果标记（261129 批归属语义：marker 属于写它的那个包 = 本包 W2）。
 * 声明本包用户可见、实现落在 host 不可编面的验收结果面；marker ref = 本包 acceptance
 * id（PFD-*，点号-free、可被设备结果闸 marker 解析），与 launch-card.md 的 deviceOutcome
 * 申报（story AC 粒度）语义同向、ref 集合取**并集**（requiredRefs = launch-card 的
 * story AC ∪ 本处 PFD-*）；device-round-evidence.md 的真机观测须同时覆盖两者 PASS。
 * 路径均为 verify-gates.deviceOutcomeGate 已登记项且在本包 changeManifest 内（builder
 * 做实际改动 → 必在合并 diff）。真机轮 PDD-E7 负责目击 PASS。归属登记见
 * .claude/verify-gates.json deviceOutcomeGate.markerOwnership。
 * device-outcome: PFD-B2 PFD-B4 PFD-B6 PFD-C2 PFD-C7
 * host-uncompilable-path: firmware/main/application.cc
 * host-uncompilable-path: firmware/main/mcp_server.cc
 * host-uncompilable-path: firmware/main/display/kidpal_render_node.cc
 *
 * ===========================================================================
 * Seam contract pinned by this file（builder implements；「home =」为冻结落点）。
 * 冻结纪律：本文件全部 seam 为 261128-pfd-device-confirm 新增 additive 面，
 * K0/K2/K4 冻结面（points_spike [G1]..[G4]、points_device_ui [P1]..[P7]、
 * reward_goal_config [G1]/[G2]、keybar_three_slot）零触碰——points_page.h 只增
 * 不改/移，view_router.c 只 additive 尾部追加，keybar.c 只 additive 追加 case。
 *
 *   [A1] view 路由第 10 view（home = display/view_router.{c,h}; PDD-A1 / D-04 /
 *        arch §5.1.1「10 view 白名单路由」）:
 *
 *          enum { ... VRT_ROUTE_POINTS_LEDGER = 8,
 *                 VRT_ROUTE_POINTS_CONFIRM = 9,   〔additive 尾部追加，既有 0..8 零偏移〕
 *                 VRT_ROUTE_UNKNOWN = (-1) };
 *          kidpal_display_route("points_confirm") -> 9;
 *          既有 text/home/control/char/schedule/story_list/story_text/points_home/
 *          points_ledger -> 0..8 零偏移; 白名单外 / NULL -> UNKNOWN(-1)。
 *
 *   [A2] points_confirm 载荷 shape 校验 fail-closed（home = display/points_page.{h,c};
 *        PDD-A2 / 契约 §1.3⑨ 字段约束；沿 kidpal_points_home_parse 的既有 fail-closed
 *        体例）:
 *
 *          typedef struct {
 *              char command_id[KPTS_CONFIRM_COMMAND_ID_CAP];  〔= 64；front 建立、
 *                                                             设备原样回传不解析〕
 *              int  points;         〔正整数 = 扣分绝对值〕
 *              char reason[KPTS_ENTRY_REASON_CAP];  〔= 96；非空事由〕
 *              int  balance_after;  〔整数预览值，护栏保证 >= 0〕
 *              int  timeout_sec;    〔正整数 = 静默取消秒数（帧值生效）〕
 *          } kidpal_points_confirm_t;
 *
 *          int kidpal_points_confirm_parse(const char *data_json,
 *                                          kidpal_points_confirm_t *out);
 *            -- 0 = 成功；-1 = 显式降级（NULL 载荷 / NULL out / 非 JSON 对象 /
 *               缺 command_id|points|reason|balance_after|timeout_sec 任一键 /
 *               类型错（points/timeout_sec 非整数、command_id/reason 非字符串）/
 *               points <= 0 / reason 空串 / balance_after < 0 / command_id 空串 /
 *               出现 data.restore 键）——一律拒收不画、不崩、不留半态。
 *
 *   [A3] 网关决定类 control 动作设备侧恒不可路由的负锚族（home = display/view_router.c;
 *        PDD-A3 / F-06 / 契约 §1.4「不直接下发设备」）:
 *          kidpal_display_control_action("deduct_points") == VRT_CTRL_UNKNOWN（新平行
 *          负锚，与 redeem_points 同族）；redeem_points / add_points 负锚保持；
 *          既有 end_session=0 / stop_speaking=1 / start_recording=2 /
 *          start_organizing=3 零偏移。
 *
 *   [B1] 子态与上界放宽（home = display/points_page.h + points_page.c [P7] 区;
 *        PDD-B1 / plan「跨包事实」第 6 条——最容易漏的一行）:
 *          #define KPTS_SUBSTATE_DEDUCT_CONFIRM 3   〔additive；现三条 NONE/LEDGER/
 *                                                DELETE_CONFIRM 值零偏移〕
 *          kidpal_points_ui_set_substate(3) 后 kidpal_points_ui_substate() == 3
 *            〔**不得被 points_page.c:1143 硬编上界静默归零为 NONE**〕；
 *          越界（99 / -1）仍归 NONE；既有 0/1/2 三值照旧可 set/get。
 *
 *   [B2] 三手势闭集（home = display/points_page.c; PDD-B2 / 契约 §1.3⑨ 板子行为 /
 *        §2.3 矩阵「P3 · 扣分确认子态」行；与 kidpal_points_delete_confirm_decide 同族同形）:
 *
 *          #define KPTS_CONFIRM_GESTURE_KEY_SHORT   0  〔确认扣分〕
 *          #define KPTS_CONFIRM_GESTURE_BOOT_SHORT  1  〔取消回原页〕
 *          #define KPTS_CONFIRM_GESTURE_BOOT_DOUBLE 2  〔取消〕
 *          #define KPTS_CONFIRM_GESTURE_BOOT_LONG   3  〔取消〕
 *          #define KPTS_CONFIRM_GESTURE_OTHER       4  〔KEY 双击/长按等：不响应〕
 *          #define KPTS_CONFIRM_ACT_NONE   0
 *          #define KPTS_CONFIRM_ACT_OK     1  〔上行 decision=ok〕
 *          #define KPTS_CONFIRM_ACT_CANCEL 2  〔上行 decision=cancel〕
 *          int kidpal_points_confirm_decide(int gesture);
 *            -- KEY_SHORT -> OK；BOOT_SHORT/DOUBLE/LONG -> CANCEL；OTHER -> NONE。
 *
 *   [B3] timeout_sec 静默取消（home = display/points_page.c; PDD-B3 / D-08 / arch §6.5
 *        第 4 条——超时值属行为策略、权威在 arch 而非契约，故帧内值必须生效）:
 *          int kidpal_points_confirm_idle_step(unsigned long *idle_ms,
 *                                              unsigned long dt_ms,
 *                                              unsigned long timeout_ms);
 *            -- *idle_ms += dt_ms 后 >= timeout_ms -> 1（调用方静默取消回原页并复位）；
 *               未到点 0；NULL 入参 -> -1。**timeout_ms 取帧内 timeout_sec*1000，
 *               不得无视帧内值只认硬编 10000**（delete 族的 10000 只是同族先例）。
 *          int kidpal_points_confirm_timeout_decision(void);
 *            -- 恒返回 KPTS_CONFIRM_ACT_CANCEL（2）——**超时绝不能等于确认**
 *               （超时即确认 = 把 fail-safe 翻成 fail-dangerous：未确认却扣分）。
 *
 *   [B5] 键帽三槽（home = display/keybar.c; PDD-B5 / UIUX-DESIGN-BRIEF §9.4 逐字；
 *        additive 追加 case，既有 LEDGER/DELETE_CONFIRM/NONE 槽位零偏移）:
 *          kidpal_keybar_points_slots(KPTS_SUBSTATE_DEDUCT_CONFIRM, &l, &r)
 *            -> rc=0, l="确认", r="取消"（左 KEY 短按确认扣分 / 右 BOOT 取消；
 *               中槽页点由既有 overlay_top 机制隐去，不画）。
 *
 *   [B6] 上行 kidpal_points_confirm（home = protocols/protocol.{h,cc}; PDD-B6 / 契约 §四;
 *        沿 SendKidpalPointsDelete 同族无接收者发送原语）:
 *          无接收者发送原语 SendKidpalPointsConfirm 在世；线形状逐字
 *          {"session_id":"<sid>","type":"kidpal_points_confirm",
 *           "command_id":"<front 下发值>","decision":"ok"|"cancel"}；
 *          command_id **原样回传、不解析不改造**，转义复用 kidpal_points_json_escape
 *          （不得自造转义）；设备**不回传 points/reason/balance_after 任何数值**。
 *          设备**零本地算余额、零本地扣分、零乐观更新**（权威余额只由 points_home 帧承载）。
 *
 *   [B7] 上行丢失兜底 —— **显式裁定 = ① 有界重发 + 对账**（见文件尾「PDD-B7 裁定」）。
 *        home = display/points_page.c（additive seam，镜像 delete 族）:
 *          #define KPTS_CONFIRM_RESEND_MS  5000UL
 *          #define KPTS_CONFIRM_RESEND_MAX 3
 *          int kidpal_points_confirm_resend_due(int tries, uint32_t age_ms);
 *            -- tries >= KPTS_CONFIRM_RESEND_MAX -> 0（上限后静默停发）；否则
 *               age_ms >= KPTS_CONFIRM_RESEND_MS -> 1；否则 0。
 *          int kidpal_points_confirm_reconcile_hit(const char *pending_command_id,
 *                                                  const kidpal_points_home_t *frame);
 *            -- pending 非空且收到权威 points_home 帧（frame != NULL）-> 1（= 隐式 ack
 *               到达，停止重发并冲销 pending）；pending 空 -> 0；pending NULL / frame
 *               NULL -> -1。（沿 delete 族「重推对账 = 隐式 ack」纪律，ack 载体从
 *               points_ledger 换为 confirm 环的 points_home。）
 *
 *   [B8] 积分语境不因新子态丢失（home = application.cc 消费 kidpal_points_ui_substate;
 *        PDD-B8 / S-F6.3 补充规则；结构源锚）:
 *          会话发起点的 source_page 判定已纳入 KPTS_SUBSTATE_DEDUCT_CONFIRM（或把
 *          判据泛化为 != KPTS_SUBSTATE_NONE），扣分确认覆盖层前台时语音轮仍带积分语境。
 *
 *   [C1] points_home 解析/四态/进度线/刻度几何零回归（home = 既有 K0/K2/K4 实现;
 *        PDD-C1 / D-16 / PROPOSAL §3.3 第 4、8 条）——本文件用行为回归钉（真函数真跑）。
 *
 *   [C2] R2 回归 canary（additive；PDD-C2/PDD-E4 / commit 32534a67 / story_page.h:402; 结构源锚）:
 *        `void kidpal_render_node_voice_end(void)` 定义在世，且函数窗内以 s_local_page
 *        为渲染权威（rn_render_kidpal_page_locked ... s_local_page）= 回落**原页而非首页**。
 *        既有冻结承载 = record_session_repair.acceptance.c seam [R5]；本文件不改它，只
 *        additive 加本 canary。chrome_ghost.acceptance.c:1069-1090 的字面结构锚由该件
 *        自己继续看守（must-stay-green，本包不改）。
 *
 *   [C4] 固件侧 redeem 两处 C 类注释（home = display/points_page.h / view_router.c;
 *        PDD-C4 / F-05 / D-15）:
 *          points_page.h 的 int delta 注释改为「负数 = 扣分（含兑换名目）」（契约 §1.3⑦
 *          落地后旧「负数 = 兑换」与契约相反）；view_router.c 的负锚注释改指 §1.4
 *          deduct_points 行并保留 redeem_points 作「已退役动作不得复活成可路由」负锚。
 *          **两处零行为改动**——node delta 语义 / 解析结果零变化（本文件用 parse 回归钉）。
 *
 *   [C6] host 登记 append-only（home = firmware/main/test/host_app/main/CMakeLists.txt;
 *        PDD-C6 / F-09）: 本文件登记进 HOST_ACCEPTANCE_SRCS 且置于 host_infra_smoke
 *        之前；既有 points_spike / points_device_ui / reward_goal_config 三条逐字保留。
 *
 * ===========================================================================
 * 契约 / 决策条目 ↔ 验收断言 的强度申报（acceptance-evidence「契约条目 ↔ 验收断言」节）:
 *
 * | 契约 / 决策条目 | 承载断言 | 性质档 |
 * |---|---|---|
 * | 契约 §1.3⑨ points_confirm 五键形状 + restore 不适用 | TEST 2（confirm_parse 决策表真跑：缺键/类型错/非正/负余额/restore 全拒） | 行为级 |
 * | D-04 / arch §5.1.1 第 10 view additive | TEST 1（display_route("points_confirm")=9 + 既有 0..8 零偏移）+ view_router.h 枚举锚 | 行为级 + 源锚代理（枚举） |
 * | 契约 §1.4 deduct_points 不直接下发设备 | TEST 3（control_action deduct_points/redeem_points/add_points 恒 UNKNOWN）+ points_spike 平行负锚 | 行为级 |
 * | plan 跨包事实第 6 条 / PDD-B1 子态上界放宽 | TEST 4（set/get DEDUCT_CONFIRM=3 不被归零 + 越界仍 NONE） | 行为级（真函数） |
 * | 契约 §1.3⑨ 三手势板子行为 / §2.3 矩阵行 | TEST 5（decide：KEY->OK / BOOT->CANCEL / 其余 NONE） | 行为级 |
 * | D-08 / arch §6.5 超时值帧内生效 + 超时≠确认 | TEST 5（idle_step 帧值阈值 + timeout_decision 恒 CANCEL） | 行为级 |
 * | UIUX §9.4 键帽三槽 / WF-F6-03 | TEST 6（points_slots(3)=(确认,取消)）+ keybar_three_slot additive tooth | 行为级（字面单源 = §9.4） |
 * | PDD-B4 覆盖层演出 / 页点消失 / BOOT 不翻页 | TEST 7（keybar_dots overlay_top 机制真跑 + mcp DEDUCT_CONFIRM 手势消费结构 + 覆盖层层进 front_is_overlay 闭集） | 行为级（dots 机制）+ 源锚代理（overlay 接线、BOOT 消费） |
 * | 契约 §四 kidpal_points_confirm 上行 command_id 原样 / 不回传数值 | TEST 8（resend_due/reconcile_hit 真跑 + protocol.cc 发送缝 escape(command_id) 逐字 + 无本地余额算术负锚） | 行为级（重发/对账）+ 源锚代理（wire bytes / 零本地账） |
 * | PDD-B7 上行丢失兜底裁定 ① | TEST 8（resend_due 有界 + reconcile_hit 隐式 ack）+ 文件尾「PDD-B7 裁定」 | 行为级 |
 * | S-F6.3 补充规则 / PDD-B8 积分语境 | TEST 9（application.cc 语境判定纳入 DEDUCT_CONFIRM 或泛化） | 源锚代理 |
 * | PDD-C1 主页/进度线零回归（窄读） | TEST 10（home_parse / home_state / progress / scale_x 真跑回归钉） | 行为级 |
 * | PDD-C2/E4 R2 canary 回落原页 | TEST 11（voice_end 定义 + s_local_page 渲染权威，源锚） | 源锚代理（运行时归 record_session_repair seam [R5] + 真机轮） |
 * | PDD-C4 redeem 两处 C 类注释零行为改动 | TEST 12（注释字面更新 + parse 行为零变） | 源锚代理 + 行为级 |
 * | PDD-C6 host 登记 append-only | TEST 13（cmake 自检：本件在册且在 smoke 前 + 三条既有在册） | 源锚代理（构建清单自检） |
 * | PDD-E7 收口轮八项 / NFR-PERF-4 时延 / S-F6.3 真机往返 | coverage: PFD-C7（live-manual；载体 device-round-evidence.md，不落自动断言） | live-manual |
 *
 * 弱于契约处（显式缺口，不得当已兑现）:
 *   GAP-1 覆盖层「压在孩子当前页之上、页点消失、BOOT 不翻页」的**运行时四态联动**
 *         （层栈 push/pop、lcd_display 读 front_is_overlay、键路由板级 dispatch）住
 *         device TU，host 不可执行；TEST 7 只钉机制（keybar_dots overlay_top）+ 结构
 *         接线（mcp DEDUCT_CONFIRM 消费手势 + 覆盖层层进 front_is_overlay 闭集），
 *         运行时效果归 PDD-E7 真机轮 ①②⑥。
 *   GAP-2 上行 wire 的逐字节形态（session_id 拼接 / 发送时机）住 protocols 目录的 .cc
 *         device TU + Protocol 实例态，host 不可执行；TEST 8 只钉 command_id 经
 *         kidpal_points_json_escape 原样转义（不解析不改造）+ 无本地余额算术；真机
 *         WS 往返时序归 PDD-E7 ③（消费端可观测，不接受生产者自证）。
 *   GAP-3 确认后「收 points_home 帧重画并跳积分本页展示新余额」由既有 points_home
 *         takeover 路径承载（K0/K2 已在世、绿）；本包 TEST 8 以「设备零本地余额
 *         算术」负锚 + 结构锚保证不另造本地算路，跳页运行时归真机轮。
 *   GAP-4 本文件行为红基线在 host runner 中因 seam 未实现（哨兵/真函数旧上界）而红，
 *         非编译错；builder 落地后转绿，mutationEvidence 逐条兜底敏感性。
 *
 * 行为等价假设（显式；不写即默认不成立）:
 *   EQ-1 「weak 哨兵被强符号覆盖 = seam 接线落地」：standalone 红跑不链接
 *        points_page.c / view_router.c / keybar.c，哨兵恒 -99 = 设计态红；host runner
 *        中三源已在册（points_spike/points_device_ui 先例），本文件经登记守（TEST 13）
 *        进 HOST_ACCEPTANCE_SRCS 后真跑。
 *   EQ-2 「镜像 == 真头」：本文 kidpal_points_entry_t / kidpal_points_home_t 镜像 = K0
 *        冻结形状（逐字）；kidpal_points_confirm_t 形状权威 = 本文件（builder 头文件须
 *        逐字同序同型）。
 *   EQ-3 「源锚 = 运行时行为」：device TU 结构锚只证明源码具备消费/驱动形状，不证明
 *        设备上真完成「弹窗 → 按键 → 上行 → 落账 → 屏上余额变化」——PDD-E7 真机轮承载。
 *   EQ-4 「KPTS_SUBSTATE_DEDUCT_CONFIRM == 3」：本文与 keybar_three_slot 冻结件均以
 *        字面 3 钉（实现未落前不引未定义宏），实现面须同值。
 *
 * Fixture 自含性声明：全部样例载荷/分录为文件内字面构造（契约 §1.3⑨ 形状 + §1.3⑦
 * 帧 facts），不依赖外部资产/时间真值/环境；结构锚依赖仓根（KIDPAL_REPO_ROOT 显式
 * 注入或 walk-up 探测——acceptance-evidence「root 注入」纪律）。
 *
 * Run protocol（host runner, C4.4 惯例；**登记属 builder FIRST ACTION**——K2 先例）:
 *   0) builder 接线（重取基线后 FIRST ACTION）: 向 firmware/main/test/host_app/
 *      main/CMakeLists.txt 的 HOST_ACCEPTANCE_SRCS 追加
 *      "../../points_deduct_confirm.acceptance.c"（points_page.c / view_router.c /
 *      keybar.c 已在册，无需重复登记强符号源；TEST 13 登记守红 = 未接线）。
 *   1) wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build
 *   2) cd firmware/main/test/host_app && wsl -d Ubuntu-24.04 -- ./build/host_infra_test.elf
 *   本文件亦随 host runner 全量跑（WHOLE_ARCHIVE 强制注册）。
 *
 * RED baseline（冻结相位实跑，见 taskpackage.json redBaselineResult）：既有套件基线 =
 *   327 tests / 3 failures（仅 p1_auxbar AB-A1/A2/A4 存量红，非本包责任）；本文件新增
 *   TEST 1/2/4/5/6/7部分/8/9部分/12部分 在实现未落时真红（哨兵 -99 或旧上界归零或
 *   结构锚缺席），TEST 3/10/11/13 与 keybar/B6 回归半绿（既有实现 / 负锚 / 登记）。
 * ---------------------------------------------------------------------------
 * Coverage map (acceptance id -> test):
 *   coverage: PFD-A1 -- points_confirm 第 10 view additive（display_route=9 + 0..8 零偏移）（TEST 1）
 *   coverage: PFD-A2 -- points_confirm 五键 shape fail-closed（TEST 2）
 *   coverage: PFD-A3 -- deduct_points/redeem_points/add_points 网关决定类负锚族（TEST 3）
 *   coverage: PFD-B1 -- KPTS_SUBSTATE_DEDUCT_CONFIRM=3 设值不被上界归零 + 越界仍 NONE（TEST 4）
 *   coverage: PFD-B2 -- 三手势闭集 decide（KEY->OK / BOOT->CANCEL / 其余 NONE）（TEST 5）
 *   coverage: PFD-B3 -- timeout_sec 帧值生效 + 超时恒取消（timeout_decision=CANCEL）（TEST 5）
 *   coverage: PFD-B5 -- 扣分子态键帽三槽「确认/取消」+ 既有槽位零偏移（TEST 6 + keybar_three_slot）
 *   coverage: PFD-B4 -- 覆盖层演出：keybar_dots overlay_top 机制 + mcp BOOT 消费 + front_is_overlay 层闭集（TEST 7）
 *   coverage: PFD-B6 -- 上行 command_id 原样 + 不回传数值 + 设备零本地余额算术（TEST 8）
 *   coverage: PFD-B7 -- 上行丢失兜底 ①：有界重发 + 隐式 ack 对账（TEST 8 + 文件尾裁定）
 *   coverage: PFD-B8 -- 积分语境不因新子态丢失（application.cc 语境判定纳入）（TEST 9）
 *   coverage: PFD-C1 -- points_home 解析/四态/进度线/刻度几何零回归（TEST 10）
 *   coverage: PFD-C2 -- R2 canary 语音轮结束回落原页（voice_end 源锚）（TEST 11）
 *   coverage: PFD-C3 -- points-delete-confirm 三手势/10s 静默取消零回归（TEST 10 尾）
 *   coverage: PFD-C4 -- 固件侧 redeem 两处 C 类注释零行为改动（TEST 12）
 *   coverage: PFD-C6 -- host 登记 append-only + 新件在 smoke 前（TEST 13）
 *   coverage: PFD-C7 -- 真机收口轮八项 / NFR-PERF-4 时延（live-manual，载体
 *              device-round-evidence.md，不落自动断言）
 * ------------------------------------------------------------------------- */

#include <unity.h>

#include <assert.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>

/* -------------------------------------------------------------------------- *
 * 冻结数值镜像（跨 case 同一宏引用，禁散字面）。
 * ------------------------------------------------------------------------ */

/* points_page.h 容量镜像（K0 [G2]/[G3] 冻结形状，逐字同值）。 */
#define KPD_ENTRY_ID_CAP      64
#define KPD_ENTRY_REASON_CAP  96
#define KPD_ENTRY_AT_CAP      40
#define KPD_TARGET_NAME_CAP   64
#define KPD_TARGET_ASSET_CAP  16
#define KPD_RECENT_MAX        3
#define KPD_CONFIRM_COMMAND_ID_CAP 64   /* 本包新类型（= 分录 id cap 同值） */

/* view 路由数值码镜像（view_router.h 冻结枚举，逐字同值）。 */
#define KPD_ROUTE_TEXT          0
#define KPD_ROUTE_HOME          1
#define KPD_ROUTE_CONTROL       2
#define KPD_ROUTE_CHAR          3
#define KPD_ROUTE_SCHEDULE      4
#define KPD_ROUTE_STORY_LIST    5
#define KPD_ROUTE_STORY_TEXT    6
#define KPD_ROUTE_POINTS_HOME   7
#define KPD_ROUTE_POINTS_LEDGER 8
#define KPD_ROUTE_POINTS_CONFIRM 9   /* 本包新增（additive 尾部） */
#define KPD_ROUTE_UNKNOWN       (-1)

/* control 动作数值码镜像（view_router.h 冻结枚举，逐字同值）。 */
#define KPD_CTRL_END_SESSION      0
#define KPD_CTRL_STOP_SPEAKING    1
#define KPD_CTRL_START_RECORDING  2
#define KPD_CTRL_START_ORGANIZING 3
#define KPD_CTRL_UNKNOWN          (-1)

/* 积分子态镜像（points_page.h [P7]；KPTS_SUBSTATE_DEDUCT_CONFIRM = 3 本包新值）。 */
#define KPD_SUBSTATE_NONE           0
#define KPD_SUBSTATE_LEDGER         1
#define KPD_SUBSTATE_DELETE_CONFIRM 2
#define KPD_SUBSTATE_DEDUCT_CONFIRM 3

/* 四态 / 键位手势 / 删除动作镜像（points_page.h 既有，逐字同值；C1/C3 回归用）。 */
#define KPD_HOME_STATE_NODATA   0
#define KPD_HOME_STATE_EMPTY    1
#define KPD_HOME_STATE_NORMAL   2
#define KPD_HOME_STATE_NEGATIVE 3
#define KPD_GESTURE_KEY_SHORT   0
#define KPD_GESTURE_KEY_DOUBLE  1
#define KPD_GESTURE_KEY_LONG    2
#define KPD_GESTURE_BOOT_SHORT  3
#define KPD_GESTURE_BOOT_DOUBLE 4
#define KPD_GESTURE_BOOT_LONG   5
#define KPD_DEL_GESTURE_KEY_SHORT   0
#define KPD_DEL_GESTURE_BOOT_SHORT  1
#define KPD_DEL_GESTURE_BOOT_DOUBLE 2
#define KPD_DEL_GESTURE_BOOT_LONG   3
#define KPD_DEL_GESTURE_OTHER       4
#define KPD_DEL_ACT_NONE     0
#define KPD_DEL_ACT_CONFIRM  1
#define KPD_DEL_ACT_CANCEL   2
#define KPD_DELETE_IDLE_MS   10000UL
#define KPD_PAGE_POINTS_HOME 2      /* KP_PAGE_POINTS_HOME 四页骨架镜像 */
#define KPD_PAGE_COUNT       4

/* 本包新 seam 常量（[B2]/[B3]/[B7]）。 */
#define KPD_CONFIRM_GESTURE_KEY_SHORT   0
#define KPD_CONFIRM_GESTURE_BOOT_SHORT  1
#define KPD_CONFIRM_GESTURE_BOOT_DOUBLE 2
#define KPD_CONFIRM_GESTURE_BOOT_LONG   3
#define KPD_CONFIRM_GESTURE_OTHER       4
#define KPD_CONFIRM_ACT_NONE   0
#define KPD_CONFIRM_ACT_OK     1
#define KPD_CONFIRM_ACT_CANCEL 2
#define KPD_CONFIRM_RESEND_MS  5000UL
#define KPD_CONFIRM_RESEND_MAX 3

/* 未实现哨兵：永不是任何整型 seam 的合法返回值。 */
#define KPD_UNIMPLEMENTED (-99)

/* -------------------------------------------------------------------------- *
 * 结构镜像（与真头逐字同序同型）。
 * ------------------------------------------------------------------------ */

typedef struct {
    char id[KPD_ENTRY_ID_CAP];
    int delta;
    char reason[KPD_ENTRY_REASON_CAP];
    char occurred_at[KPD_ENTRY_AT_CAP];
    int balance_before;
    int balance_after;
} kidpal_points_entry_t;

typedef struct {
    int revision;
    int balance;
    char target_name[KPD_TARGET_NAME_CAP];
    int target_points;
    char target_asset[KPD_TARGET_ASSET_CAP];
    kidpal_points_entry_t recent[KPD_RECENT_MAX];
    int recent_count;
    int restore;
} kidpal_points_home_t;

typedef struct {
    int valid;
    int pos;
    int target_points;
    int solid_len;
    int overshoot;
} kidpal_points_progress_t;

/* 本包新类型（形状权威 = 本文件，EQ-2）。 */
typedef struct {
    char command_id[KPD_CONFIRM_COMMAND_ID_CAP];
    int points;
    char reason[KPD_ENTRY_REASON_CAP];
    int balance_after;
    int timeout_sec;
} kidpal_points_confirm_t;

typedef struct {
    int visible;
    int total;
    int active;
} kidpal_keybar_dots_t;

/* -------------------------------------------------------------------------- *
 * 纯逻辑 seam 声明（与真头逐字同型；host runner 强符号覆盖本文件 weak 哨兵）。
 * ------------------------------------------------------------------------ */

int kidpal_display_route(const char *view);
int kidpal_display_control_action(const char *action);
void kidpal_points_ui_set_substate(int substate);
int  kidpal_points_ui_substate(void);
int kidpal_keybar_points_slots(int substate, const char **out_left,
                               const char **out_right);
int kidpal_keybar_dots(int page, int overlay_top, kidpal_keybar_dots_t *out);
int kidpal_points_home_parse(const char *data_json, kidpal_points_home_t *out);
int kidpal_points_home_state(const kidpal_points_home_t *frame);
int kidpal_points_progress(const kidpal_points_home_t *frame,
                           kidpal_points_progress_t *out);
int kidpal_points_scale_x(int target_points, int points, int track_w, int *x_out);
int kidpal_points_delete_confirm_decide(int gesture);
int kidpal_points_delete_idle_step(unsigned long *idle_ms, unsigned long dt_ms);

/* 本包新增 seam（builder 实现；未实现前 weak 哨兵 -99 = 设计态红）。 */
int kidpal_points_confirm_parse(const char *data_json, kidpal_points_confirm_t *out);
int kidpal_points_confirm_decide(int gesture);
int kidpal_points_confirm_idle_step(unsigned long *idle_ms, unsigned long dt_ms,
                                    unsigned long timeout_ms);
int kidpal_points_confirm_timeout_decision(void);
int kidpal_points_confirm_resend_due(int tries, uint32_t age_ms);
int kidpal_points_confirm_reconcile_hit(const char *pending_command_id,
                                        const kidpal_points_home_t *frame);

/* -------------------------------------------------------------------------- *
 * Weak 哨兵（host runner 中 display/points_page.c / view_router.c / keybar.c 强定义
 * 覆盖；standalone 红跑不链接实现 = 哨兵恒 -99）。
 * ------------------------------------------------------------------------ */

__attribute__((weak)) int kidpal_display_route(const char *view)
{ (void)view; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_display_control_action(const char *action)
{ (void)action; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) void kidpal_points_ui_set_substate(int substate)
{ (void)substate; }
__attribute__((weak)) int kidpal_points_ui_substate(void)
{ return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_keybar_points_slots(int substate, const char **out_left,
                                                     const char **out_right)
{ (void)substate; (void)out_left; (void)out_right; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_keybar_dots(int page, int overlay_top,
                                             kidpal_keybar_dots_t *out)
{ (void)page; (void)overlay_top; (void)out; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_home_parse(const char *data_json,
                                                   kidpal_points_home_t *out)
{ (void)data_json; (void)out; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_home_state(const kidpal_points_home_t *frame)
{ (void)frame; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_progress(const kidpal_points_home_t *frame,
                                                 kidpal_points_progress_t *out)
{ (void)frame; (void)out; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_scale_x(int target_points, int points,
                                                int track_w, int *x_out)
{ (void)target_points; (void)points; (void)track_w; (void)x_out; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_delete_confirm_decide(int gesture)
{ (void)gesture; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_delete_idle_step(unsigned long *idle_ms,
                                                         unsigned long dt_ms)
{ (void)idle_ms; (void)dt_ms; return KPD_UNIMPLEMENTED; }

__attribute__((weak)) int kidpal_points_confirm_parse(const char *data_json,
                                                      kidpal_points_confirm_t *out)
{ (void)data_json; (void)out; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_confirm_decide(int gesture)
{ (void)gesture; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_confirm_idle_step(unsigned long *idle_ms,
                                                          unsigned long dt_ms,
                                                          unsigned long timeout_ms)
{ (void)idle_ms; (void)dt_ms; (void)timeout_ms; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_confirm_timeout_decision(void)
{ return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_confirm_resend_due(int tries, uint32_t age_ms)
{ (void)tries; (void)age_ms; return KPD_UNIMPLEMENTED; }
__attribute__((weak)) int kidpal_points_confirm_reconcile_hit(
    const char *pending_command_id, const kidpal_points_home_t *frame)
{ (void)pending_command_id; (void)frame; return KPD_UNIMPLEMENTED; }

/* -------------------------------------------------------------------------- *
 * 工具：失败消息 / 仓根定位 / 文件读取 / 注释剥离 / 子串计数 / 函数窗（自包含，
 * 复制自 points_device_ui / chrome_ghost 的助手族，命名前缀 kpd_；全 static）。
 * ------------------------------------------------------------------------ */

#define KPD_MAX_PATH 1024
#define KPD_MAX_READ (8u * 1024u * 1024u)
#define KPD_FN_WINDOW 5000u

static char kpd_fm_buf[2048];
static const char *kpd_fm(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static const char *kpd_fm(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(kpd_fm_buf, sizeof(kpd_fm_buf), fmt, ap);
    va_end(ap);
    return kpd_fm_buf;
}

static int kpd_is_regular(const char *path)
{
    struct stat st;
    return stat(path, &st) == 0 && S_ISREG(st.st_mode);
}

static char kpd_root[KPD_MAX_PATH];
static int kpd_root_ready;

static int kpd_locate_root(void)
{
    static const char *const cands[] = {
        ".", "..", "../..", "../../..", "../../../..", "../../../../..",
        "../../../../../.."
    };
    char probe[KPD_MAX_PATH];
    const char *env_root;
    size_t i;

    if (kpd_root_ready) {
        return 1;
    }
    env_root = getenv("KIDPAL_REPO_ROOT");
    if (env_root != NULL && env_root[0] != '\0') {
        snprintf(probe, sizeof(probe), "%s/firmware/main/CMakeLists.txt", env_root);
        if (kpd_is_regular(probe)) {
            snprintf(kpd_root, sizeof(kpd_root), "%s", env_root);
            kpd_root_ready = 1;
            return 1;
        }
    }
    for (i = 0; i < sizeof(cands) / sizeof(cands[0]); i++) {
        snprintf(probe, sizeof(probe), "%s/firmware/main/CMakeLists.txt", cands[i]);
        if (kpd_is_regular(probe)) {
            snprintf(kpd_root, sizeof(kpd_root), "%s", cands[i]);
            kpd_root_ready = 1;
            return 1;
        }
    }
    return 0;
}

static char *kpd_read(const char *rel, size_t *out_len)
{
    char p[KPD_MAX_PATH * 2 + 2];
    FILE *f;
    long sz;
    char *buf;

    if (!kpd_locate_root()) {
        return NULL;
    }
    snprintf(p, sizeof(p), "%s/%s", kpd_root, rel);
    f = fopen(p, "rb");
    if (f == NULL) {
        return NULL;
    }
    if (fseek(f, 0, SEEK_END) != 0 || (sz = ftell(f)) < 0 ||
        (unsigned long)sz > KPD_MAX_READ || fseek(f, 0, SEEK_SET) != 0) {
        fclose(f);
        return NULL;
    }
    buf = (char *)malloc((size_t)sz + 1);
    assert(buf != NULL);
    if (sz > 0 && fread(buf, 1, (size_t)sz, f) != (size_t)sz) {
        fclose(f);
        free(buf);
        return NULL;
    }
    buf[sz] = '\0';
    fclose(f);
    if (out_len != NULL) {
        *out_len = (size_t)sz;
    }
    return buf;
}

static char *kpd_strip_c_comments(const char *src)
{
    size_t n, i = 0, o = 0;
    char *out;

    if (src == NULL) {
        return NULL;
    }
    n = strlen(src);
    out = (char *)malloc(n + 1);
    if (out == NULL) {
        return NULL;
    }
    while (i < n) {
        if (src[i] == '/' && i + 1 < n && src[i + 1] == '*') {
            i += 2;
            while (i + 1 < n && !(src[i] == '*' && src[i + 1] == '/')) {
                i++;
            }
            i = (i + 2 > n) ? n : i + 2;
            out[o++] = ' ';
            continue;
        }
        if (src[i] == '/' && i + 1 < n && src[i + 1] == '/') {
            while (i < n && src[i] != '\n') {
                i++;
            }
            out[o++] = ' ';
            continue;
        }
        if (src[i] == '"' || src[i] == '\'') {
            char q = src[i];
            out[o++] = src[i++];
            while (i < n) {
                out[o++] = src[i];
                if (src[i] == '\\' && i + 1 < n) {
                    out[o++] = src[i + 1];
                    i += 2;
                    continue;
                }
                if (src[i] == q) {
                    i++;
                    break;
                }
                i++;
            }
            continue;
        }
        out[o++] = src[i++];
    }
    out[o] = '\0';
    return out;
}

static char *kpd_strip_file(const char *rel)
{
    char *raw = kpd_read(rel, NULL);
    char *out;

    if (raw == NULL) {
        return NULL;
    }
    out = kpd_strip_c_comments(raw);
    free(raw);
    return out;
}

static int kpd_count_substr(const char *hay, const char *needle)
{
    int count = 0;
    size_t nlen;

    if (hay == NULL || needle == NULL || needle[0] == '\0') {
        return 0;
    }
    nlen = strlen(needle);
    while ((hay = strstr(hay, needle)) != NULL) {
        count++;
        hay += nlen;
    }
    return count;
}

static const char *kpd_find_in(const char *hay, const char *end, const char *needle)
{
    size_t nl;

    if (hay == NULL || needle == NULL || end == NULL || hay >= end) {
        return NULL;
    }
    nl = strlen(needle);
    if (nl == 0) {
        return hay;
    }
    for (; hay + nl <= end; hay++) {
        if (hay[0] == needle[0] && memcmp(hay, needle, nl) == 0) {
            return hay;
        }
    }
    return NULL;
}

static const char *kpd_win_end(const char *start, size_t win)
{
    const char *end = start + win;
    size_t total = strlen(start);

    if ((size_t)(end - start) > total) {
        end = start + total;
    }
    return end;
}

/* 定义点定位：签名 needle 的多处命中中取**其后首个非空白字符为 '{'** 的那一处
 * （前向声明与定义同签名文本并存；chrome_ghost cg_find_def 同款）。 */
static const char *kpd_find_def(const char *hay, const char *needle)
{
    size_t nl = strlen(needle);
    const char *p = hay;

    if (hay == NULL || needle == NULL || nl == 0) {
        return NULL;
    }
    while ((p = strstr(p, needle)) != NULL) {
        const char *q = p + nl;
        while (*q == '\r' || *q == '\n' || *q == ' ' || *q == '\t') {
            q++;
        }
        if (*q == '{') {
            return p;
        }
        p++;
    }
    return NULL;
}

/* 行内双 needle 计数（结构枚举锚：符号与数值同行）。 */
static int kpd_count_lines_with_both(const char *src, const char *a, const char *b)
{
    int count = 0;
    const char *p = src;

    if (src == NULL || a == NULL || b == NULL) {
        return 0;
    }
    while (p != NULL && *p != '\0') {
        const char *nl = strchr(p, '\n');
        const char *end = (nl != NULL) ? nl : p + strlen(p);
        if (kpd_find_in(p, end, a) != NULL && kpd_find_in(p, end, b) != NULL) {
            count++;
        }
        p = (nl != NULL) ? nl + 1 : NULL;
    }
    return count;
}

#define KPD_REQUIRE_ROOT() TEST_ASSERT_TRUE_MESSAGE(kpd_locate_root(), \
    "PFD RED(infra): repo root not located from cwd — run from the repo root, " \
    "firmware/main/test/host_app or firmware/main/test/acceptance/red-baseline, " \
    "or pass KIDPAL_REPO_ROOT (see acceptance-evidence root injection rule)")

/* 哨兵守卫：-99 = seam 未实现（设计态红）；host runner 登记后转绿。 */
#define KPD_REQUIRE_IMPL(v, what) \
    TEST_ASSERT_TRUE_MESSAGE((v) != KPD_UNIMPLEMENTED, \
        kpd_fm("PFD RED: 冻结 seam 未实现（weak 哨兵返回 -99）——%s；builder 落地 " \
               "display/points_page.c（additive seam）并登记 points_deduct_confirm." \
               "acceptance.c 进 HOST_ACCEPTANCE_SRCS 后转绿", what))

/* -------------------------------------------------------------------------- *
 * Fixture（文件内字面构造；契约 §1.3⑦ 形状，C1 回归用）。
 * ------------------------------------------------------------------------ */

static kidpal_points_home_t kpd_make_home(int balance, int target_points,
                                          int recent_count)
{
    kidpal_points_home_t f;

    memset(&f, 0, sizeof(f));
    f.revision = 12;
    f.balance = balance;
    snprintf(f.target_name, sizeof(f.target_name), "%s", "游乐场");
    f.target_points = target_points;
    snprintf(f.target_asset, sizeof(f.target_asset), "%s", "sc-wheel");
    f.recent_count = recent_count;
    if (recent_count > 0) {
        snprintf(f.recent[0].id, sizeof(f.recent[0].id), "%s", "pt_01J...");
        f.recent[0].delta = -5;
        snprintf(f.recent[0].reason, sizeof(f.recent[0].reason), "%s", "兑换铅笔");
        snprintf(f.recent[0].occurred_at, sizeof(f.recent[0].occurred_at), "%s",
                 "2026-11-28T09:00:00+08:00");
        f.recent[0].balance_before = balance + 5;
        f.recent[0].balance_after = balance;
    }
    return f;
}

/* 一条合法 points_confirm 载荷（契约 §1.3⑨ 示例形状）。 */
static const char *KPD_CONFIRM_OK =
    "{\"command_id\":\"ptc_01JABC\",\"points\":5,\"reason\":\"兑换铅笔\","
    "\"balance_after\":65,\"timeout_sec\":10}";

/* ========================================================================== *
 * TEST 1 — PFD-A1 view 路由第 10 view additive（PDD-A1 / D-04）。
 * coverage: PFD-A1 -- kidpal_display_route("points_confirm")=9 + 既有 0..8 零偏移
 *           + view_router.h 枚举锚。
 * RED today（设计态）: view_router 未扩 points_confirm（返回 UNKNOWN -1）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: points_confirm is additive view #10, 0..8 zero-offset "
          "(PFD-A1)",
          "[points_deduct_confirm][PFD-A1][linux][behavior][structural]")
{
    static const struct {
        const char *view;
        int expect;
    } table[] = {
        { "text",           KPD_ROUTE_TEXT },
        { "home",           KPD_ROUTE_HOME },
        { "control",        KPD_ROUTE_CONTROL },
        { "char",           KPD_ROUTE_CHAR },
        { "schedule",       KPD_ROUTE_SCHEDULE },
        { "story_list",     KPD_ROUTE_STORY_LIST },
        { "story_text",     KPD_ROUTE_STORY_TEXT },
        { "points_home",    KPD_ROUTE_POINTS_HOME },
        { "points_ledger",  KPD_ROUTE_POINTS_LEDGER },
    };
    char *hdr;
    size_t i;

    /* 既有 9 view 零偏移（must-stay-green；additive 纪律只增不改/移）。 */
    for (i = 0; i < sizeof(table) / sizeof(table[0]); i++) {
        KPD_REQUIRE_IMPL(kidpal_display_route(table[i].view), "kidpal_display_route");
        TEST_ASSERT_EQUAL_INT_MESSAGE(
            table[i].expect, kidpal_display_route(table[i].view),
            kpd_fm("PFD-A1 RED: kidpal_display_route(\"%s\") 未返回 %d —— 既有数值码"
                   "偏移（additive 纪律只增不改/移；契约 §1.3 白名单 9→10 的设备消费半）",
                   table[i].view, table[i].expect));
    }

    /* 第 10 view：points_confirm = 9（additive 尾部；RED today）。 */
    KPD_REQUIRE_IMPL(kidpal_display_route("points_confirm"), "kidpal_display_route");
    TEST_ASSERT_EQUAL_INT_MESSAGE(
        KPD_ROUTE_POINTS_CONFIRM, kidpal_display_route("points_confirm"),
        "PFD-A1 RED: kidpal_display_route(\"points_confirm\") 未返回 9 —— points_confirm "
        "第 10 view 分支未加（契约 §1.3⑨ / arch §5.1.1「10 view 白名单路由」；additive "
        "尾部追加，既有 0..8 零偏移）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_ROUTE_UNKNOWN, kidpal_display_route("bogus_view"),
        "PFD-A1 RED: 未知 view 未降级 VRT_ROUTE_UNKNOWN（绝不盲渲染）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_ROUTE_UNKNOWN, kidpal_display_route(NULL),
        "PFD-A1 RED: NULL view 未降级。");

    /* 结构半：view_router.h 枚举 VRT_ROUTE_POINTS_CONFIRM = 9 同行（数值单源）。 */
    KPD_REQUIRE_ROOT();
    hdr = kpd_strip_file("firmware/main/display/view_router.h");
    TEST_ASSERT_NOT_NULL_MESSAGE(hdr, "PFD-A1 RED(infra): view_router.h unreadable");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_lines_with_both(hdr, "VRT_ROUTE_POINTS_CONFIRM", "9") >= 1,
        "PFD-A1 RED: view_router.h 无 VRT_ROUTE_POINTS_CONFIRM = 9 同行 —— additive "
        "枚举未落头（数值单源；实现侧用别值 = wire 语义偏移）。");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_lines_with_both(hdr, "VRT_ROUTE_POINTS_LEDGER", "8") >= 1 &&
        kpd_count_lines_with_both(hdr, "VRT_ROUTE_POINTS_HOME", "7") >= 1 &&
        kpd_count_lines_with_both(hdr, "VRT_ROUTE_TEXT", "0") >= 1,
        "PFD-A1 RED: view_router.h 既有 0/7/8 数值行偏移或缺失（additive 零偏移被破）。");
    free(hdr);
}

/* ========================================================================== *
 * TEST 2 — PFD-A2 points_confirm 载荷 shape fail-closed（PDD-A2 / 契约 §1.3⑨）。
 * coverage: PFD-A2 -- confirm_parse 五键形状 + restore 不适用，逐类拒收。
 * RED today（设计态）: parse seam 未实现（哨兵 -99）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: points_confirm payload shape fail-closed (PFD-A2)",
          "[points_deduct_confirm][PFD-A2][linux][behavior]")
{
    kidpal_points_confirm_t c;

    /* 合法帧：成功 + 五键回填。 */
    memset(&c, 0, sizeof(c));
    KPD_REQUIRE_IMPL(kidpal_points_confirm_parse(KPD_CONFIRM_OK, &c),
                     "kidpal_points_confirm_parse");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_confirm_parse(KPD_CONFIRM_OK, &c),
        "PFD-A2 RED: 合法 points_confirm 载荷未解析成功（契约 §1.3⑨ 五键形状）。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("ptc_01JABC", c.command_id,
        "PFD-A2 RED: command_id 未回填（front 建立的唯一键）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(5, c.points, "PFD-A2 RED: points 未回填为正整数绝对值。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("兑换铅笔", c.reason, "PFD-A2 RED: reason 未回填。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(65, c.balance_after,
        "PFD-A2 RED: balance_after 未回填（front 只读预览值）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(10, c.timeout_sec, "PFD-A2 RED: timeout_sec 未回填。");

    /* fail-closed 逐类拒收（-1 = 拒收不画、不崩、不留半态）。 */
    KPD_REQUIRE_IMPL(kidpal_points_confirm_parse("x", &c),
                     "kidpal_points_confirm_parse");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_parse(NULL, &c),
        "PFD-A2 RED: NULL 载荷未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_parse(KPD_CONFIRM_OK, NULL),
        "PFD-A2 RED: NULL out 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_parse("[]", &c),
        "PFD-A2 RED: 非 JSON 对象未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_parse("123", &c),
        "PFD-A2 RED: 非对象标量未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"points\":5,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: 缺 command_id 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: 缺 points 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,"
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: 缺 reason 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"r\","
            "\"timeout_sec\":10}", &c),
        "PFD-A2 RED: 缺 balance_after 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"r\","
            "\"balance_after\":1}", &c),
        "PFD-A2 RED: 缺 timeout_sec 未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":0,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: points=0（非正整数）未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":-5,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: points<0（非正整数）未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":\"5\",\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: points 类型错（字符串）未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: reason 空串未拒收（事由必填）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"r\","
            "\"balance_after\":-1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: balance_after 为负未拒收（护栏保证不为负，负值 = 违反契约）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":0}", &c),
        "PFD-A2 RED: timeout_sec=0（非正整数）未拒收。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"\",\"points\":5,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10}", &c),
        "PFD-A2 RED: command_id 空串未拒收。");
    /* restore 不适用：出现 data.restore 键即拒（契约 §1.3⑨「restore 不适用」条）。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_points_confirm_parse("{\"command_id\":\"x\",\"points\":5,\"reason\":\"r\","
            "\"balance_after\":1,\"timeout_sec\":10,\"restore\":true}", &c),
        "PFD-A2 RED: 出现 data.restore 键未拒收 —— points_confirm 是前台覆盖层演出帧，"
        "不属恢复性数据更新（契约 §1.3⑨「restore 不适用」）。");
}

/* ========================================================================== *
 * TEST 3 — PFD-A3 网关决定类 control 动作负锚族（PDD-A3 / F-06 / 契约 §1.4）。
 * coverage: PFD-A3 -- deduct_points/redeem_points/add_points 恒 UNKNOWN；既有 0..3
 *           零偏移。本锚亦 additive 落 points_spike.acceptance.c（平行负锚）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: gateway-decision control actions unroutable incl "
          "deduct_points (PFD-A3)",
          "[points_deduct_confirm][PFD-A3][linux][behavior]")
{
    KPD_REQUIRE_IMPL(kidpal_display_control_action("end_session"),
                     "kidpal_display_control_action");
    /* 新增平行负锚：deduct_points 网关决定类，设备侧不可路由（契约 §1.4「不直接下发
     * 设备」——front 截获、建 command_id、下发 points_confirm 覆盖层帧，控制帧不下发）。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_UNKNOWN,
        kidpal_display_control_action("deduct_points"),
        "PFD-A3 RED: control/deduct_points 在设备侧可路由 —— 网关决定类不直接下发设备"
        "（契约 §1.4）；设备侧若可路由 = 扣分语义可被 display 流触达。");
    /* 保留 redeem_points 负锚（已退役动作不得复活成可路由）。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_UNKNOWN,
        kidpal_display_control_action("redeem_points"),
        "PFD-A3 RED: control/redeem_points 在设备侧可路由 —— 已退役动作复活（契约 §1.4 "
        "2026-11-28 退役）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_UNKNOWN,
        kidpal_display_control_action("add_points"),
        "PFD-A3 RED: control/add_points 在设备侧可路由 —— 网关决定类不直接下发设备。");
    /* 既有动作零偏移（must-stay-green）。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_END_SESSION,
        kidpal_display_control_action("end_session"), "PFD-A3 RED: end_session 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_STOP_SPEAKING,
        kidpal_display_control_action("stop_speaking"), "PFD-A3 RED: stop_speaking 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_START_RECORDING,
        kidpal_display_control_action("start_recording"), "PFD-A3 RED: start_recording 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CTRL_START_ORGANIZING,
        kidpal_display_control_action("start_organizing"), "PFD-A3 RED: start_organizing 偏移。");
}

/* ========================================================================== *
 * TEST 4 — PFD-B1 子态上界放宽（PDD-B1 / plan 跨包事实第 6 条）。
 * coverage: PFD-B1 -- set(DEDUCT_CONFIRM=3) 后 get==3 不被静默归零；越界仍 NONE；
 *           既有 0/1/2 可 set/get。
 * RED today（设计态）: points_page.c:1143 硬编上界将 3 静默归零为 NONE。
 * ========================================================================== */
TEST_CASE("points deduct confirm: DEDUCT_CONFIRM substate set is not clamped to NONE "
          "(PFD-B1)",
          "[points_deduct_confirm][PFD-B1][linux][behavior]")
{
    KPD_REQUIRE_IMPL(kidpal_points_ui_substate(), "kidpal_points_ui_substate");
    /* 最易漏的一行：不同步放宽上界，新子态被静默归零为 NONE（弹窗永不出现、键帽画错、
     * 且不报红）。 */
    kidpal_points_ui_set_substate(KPD_SUBSTATE_DEDUCT_CONFIRM);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_DEDUCT_CONFIRM,
        kidpal_points_ui_substate(),
        "PFD-B1 RED: set_substate(DEDUCT_CONFIRM=3) 后 get 未回 3 —— 子态上界硬编常量"
        "（points_page.c:1143 `substate > KPTS_SUBSTATE_DELETE_CONFIRM` 归 NONE）未同步"
        "放宽，新子态被静默归零（弹窗永不出现、键帽画错且不报红）。");

    /* 既有三值照旧。 */
    kidpal_points_ui_set_substate(KPD_SUBSTATE_DELETE_CONFIRM);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_DELETE_CONFIRM,
        kidpal_points_ui_substate(), "PFD-B1 RED: DELETE_CONFIRM(2) set/get 偏移。");
    kidpal_points_ui_set_substate(KPD_SUBSTATE_LEDGER);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_LEDGER,
        kidpal_points_ui_substate(), "PFD-B1 RED: LEDGER(1) set/get 偏移。");
    kidpal_points_ui_set_substate(KPD_SUBSTATE_NONE);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_NONE,
        kidpal_points_ui_substate(), "PFD-B1 RED: NONE(0) set/get 偏移。");

    /* 越界仍归 NONE（既有防御保留）。 */
    kidpal_points_ui_set_substate(KPD_SUBSTATE_DEDUCT_CONFIRM);
    kidpal_points_ui_set_substate(99);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_NONE, kidpal_points_ui_substate(),
        "PFD-B1 RED: 越界值 99 未归 NONE（防御被破）。");
    kidpal_points_ui_set_substate(KPD_SUBSTATE_DEDUCT_CONFIRM);
    kidpal_points_ui_set_substate(-1);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_SUBSTATE_NONE, kidpal_points_ui_substate(),
        "PFD-B1 RED: 越界值 -1 未归 NONE（防御被破）。");
}

/* ========================================================================== *
 * TEST 5 — PFD-B2/B3 三手势闭集 + timeout_sec 静默取消 + 超时恒取消（PDD-B2/B3）。
 * coverage: PFD-B2 -- decide（KEY->OK / BOOT->CANCEL / 其余 NONE）；
 *           PFD-B3 -- idle_step 帧值阈值 + timeout_decision 恒 CANCEL（超时≠确认）。
 * RED today（设计态）: decide/idle_step/timeout_decision seam 未实现（哨兵 -99）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: three-gesture decide, frame timeout, timeout is never "
          "confirm (PFD-B2/PFD-B3)",
          "[points_deduct_confirm][PFD-B2][PFD-B3][linux][behavior]")
{
    unsigned long idle;
    int rc;

    /* 三手势闭集。 */
    KPD_REQUIRE_IMPL(kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_KEY_SHORT),
                     "kidpal_points_confirm_decide");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_OK,
        kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_KEY_SHORT),
        "PFD-B2 RED: KEY 短按未映射为确认（契约 §1.3⑨：KEY 短按 = 确认扣分）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_CANCEL,
        kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_BOOT_SHORT),
        "PFD-B2 RED: BOOT 短按未映射为取消。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_CANCEL,
        kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_BOOT_DOUBLE),
        "PFD-B2 RED: BOOT 双击未映射为取消。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_CANCEL,
        kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_BOOT_LONG),
        "PFD-B2 RED: BOOT 长按未映射为取消。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_NONE,
        kidpal_points_confirm_decide(KPD_CONFIRM_GESTURE_OTHER),
        "PFD-B2 RED: 其余手势（KEY 双击/长按等）未映射为不响应（NONE = 零动作零上行）。");

    /* timeout_sec 帧值生效：timeout_ms 由帧内 timeout_sec*1000 决定，不得硬编 10000。
     * 用 timeout_ms=5000（帧 timeout_sec=5）证帧值生效。 */
    KPD_REQUIRE_IMPL(kidpal_points_confirm_idle_step(&idle, 0, 0),
                     "kidpal_points_confirm_idle_step");
    idle = 0;
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_idle_step(NULL, 100, 5000),
        "PFD-B3 RED: idle_step NULL 入参未返回 -1。");
    idle = 0;
    rc = kidpal_points_confirm_idle_step(&idle, 4999, 5000);
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, rc,
        "PFD-B3 RED: 帧 timeout_sec=5（5000ms）未满即取消（应 0）。");
    rc = kidpal_points_confirm_idle_step(&idle, 1, 5000);
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, rc,
        "PFD-B3 RED: 帧 timeout_sec=5（5000ms）满即静默取消（应 1）——帧内 timeout_sec "
        "值必须生效（超时值权威在 arch §6.5 第 4 条，契约不钉数值；delete 族 10000 只是"
        "同族先例，不得硬编无视帧值）。");
    /* 帧 timeout_sec=10（10000ms）同型：未满 0、满 1。 */
    idle = 0;
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_confirm_idle_step(&idle, 9999, 10000),
        "PFD-B3 RED: 10000ms 窗口未满即取消（应 0）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, kidpal_points_confirm_idle_step(&idle, 1, 10000),
        "PFD-B3 RED: 10000ms 窗口满未取消（应 1）。");

    /* 超时绝不能等于确认：timeout_decision 恒 CANCEL（fail-dangerous 守卫）。 */
    KPD_REQUIRE_IMPL(kidpal_points_confirm_timeout_decision(),
                     "kidpal_points_confirm_timeout_decision");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_CONFIRM_ACT_CANCEL,
        kidpal_points_confirm_timeout_decision(),
        "PFD-B3 RED: 超时决策非取消 —— 超时即确认 = 把 fail-safe 翻成 fail-dangerous"
        "（未确认却扣分）；契约 §1.3⑨「timeout_sec 秒无操作 = 静默取消」，任何情形不得"
        "设备侧「超时即确认」。");
    TEST_ASSERT_TRUE_MESSAGE(
        kidpal_points_confirm_timeout_decision() != KPD_CONFIRM_ACT_OK,
        "PFD-B3 RED: 超时决策 == 确认（OK）—— 绝不接受超时即确认。");
}

/* ========================================================================== *
 * TEST 6 — PFD-B5 扣分子态键帽三槽（PDD-B5 / UIUX §9.4）。
 * coverage: PFD-B5 -- points_slots(3) = (确认, 取消)；既有 LEDGER/DELETE_CONFIRM/
 *           NONE 槽位零偏移。
 * RED today（设计态）: keybar.c 无 DEDUCT_CONFIRM case（default -> -1）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: DEDUCT_CONFIRM keycaps confirm/cancel, existing slots "
          "zero-offset (PFD-B5)",
          "[points_deduct_confirm][PFD-B5][linux][behavior]")
{
    const char *left = NULL;
    const char *right = NULL;
    int rc;

    KPD_REQUIRE_IMPL(kidpal_keybar_points_slots(KPD_SUBSTATE_LEDGER, &left, &right),
                     "kidpal_keybar_points_slots");
    /* 新子态键帽：UIUX-DESIGN-BRIEF §9.4 逐字「确认 / 取消」（KEY 短按确认扣分 /
     * BOOT 取消回原页；中槽页点隐去）。 */
    rc = kidpal_keybar_points_slots(KPD_SUBSTATE_DEDUCT_CONFIRM, &left, &right);
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, rc,
        "PFD-B5 RED: DEDUCT_CONFIRM 子态键帽不可得（-1）—— keybar.c 未 additive 追加 "
        "KPTS_SUBSTATE_DEDUCT_CONFIRM case（keybar.c:292 同族；UIUX §9.4）。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("确认", left,
        "PFD-B5 RED: 扣分确认左槽键帽偏移 —— UIUX §9.4 左槽「确认」（KEY 短按 = 确认扣分）。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("取消", right,
        "PFD-B5 RED: 扣分确认右槽键帽偏移 —— UIUX §9.4 右槽「取消」（BOOT = 取消回原页）。");

    /* 既有槽位零偏移（must-stay-green；V9 points-ledger / points-delete-confirm）。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(0,
        kidpal_keybar_points_slots(KPD_SUBSTATE_LEDGER, &left, &right),
        "PFD-B5 RED: LEDGER 键帽回归偏移。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("问一问", left, "PFD-B5 RED: LEDGER 左槽偏移。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("下移", right, "PFD-B5 RED: LEDGER 右槽偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0,
        kidpal_keybar_points_slots(KPD_SUBSTATE_DELETE_CONFIRM, &left, &right),
        "PFD-B5 RED: DELETE_CONFIRM 键帽回归偏移。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("删掉", left, "PFD-B5 RED: DELETE_CONFIRM 左槽偏移。");
    TEST_ASSERT_EQUAL_STRING_MESSAGE("算了", right, "PFD-B5 RED: DELETE_CONFIRM 右槽偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
        kidpal_keybar_points_slots(KPD_SUBSTATE_NONE, &left, &right),
        "PFD-B5 RED: NONE 子态未回落（应 -1，基层页槽表接管）。");
}

/* ========================================================================== *
 * TEST 7 — PFD-B4 覆盖层演出：dots 机制 + BOOT 不翻页 + 层进 front_is_overlay 闭集
 *          （PDD-B4 / D-10 / arch §5.5.4）。
 * coverage: PFD-B4 -- keybar_dots overlay_top 机制真跑 + mcp DEDUCT_CONFIRM 手势消费
 *           结构 + 覆盖层层进 front_is_overlay 闭集（宽容：新层被闭集收，或复用已覆盖
 *           同族层）。
 * 行为半绿（dots 既有机制）；结构半 RED today（mcp/render_node 无 DEDUCT_CONFIRM）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: overlay dots hidden via front_is_overlay, BOOT consumed, "
          "layer in closure (PFD-B4)",
          "[points_deduct_confirm][PFD-B4][linux][behavior][structural]")
{
    kidpal_keybar_dots_t dots;
    char *mcp;
    char *rn;
    const char *clos;
    const char *clos_end;

    /* 机制半（既有 keybar_dots overlay_top 语义，must-stay-green）：覆盖层顶层 ->
     * 页点隐藏（隐藏不抹 total/active）；基层 -> 可见。这是「页点消失」的机制载体，
     * 新覆盖层必须复用本机制、不得新造第二套开关。 */
    KPD_REQUIRE_IMPL(kidpal_keybar_dots(KPD_PAGE_POINTS_HOME, 1, &dots),
                     "kidpal_keybar_dots");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_keybar_dots(KPD_PAGE_POINTS_HOME, 1, &dots),
        "PFD-B4 RED: 覆盖层 dots 调用失败（既有冻结 seam 偏移）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, dots.visible,
        "PFD-B4 RED: 覆盖层顶层页点未隐藏（§2.3 覆盖层口径，front_is_overlay 同源机制）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_PAGE_COUNT, dots.total,
        "PFD-B4 RED: 覆盖层下 total 被抹（隐藏不抹机制状态）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_keybar_dots(KPD_PAGE_POINTS_HOME, 0, &dots),
        "PFD-B4 RED: 基层 dots 调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, dots.visible,
        "PFD-B4 RED: 基层页点不可见（覆盖层关闭后页点恢复偏移）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(2, dots.active,
        "PFD-B4 RED: P3 页点 active 偏移（第 3 实心 = active 2）。");

    KPD_REQUIRE_ROOT();
    /* 结构半：mcp_server.cc 子态分派——DEDUCT_CONFIRM 分支须先于通用路由消费全手势
     * （BOOT 任一手势在覆盖层前台只关层、不翻页；return true = 吞手势）。 */
    mcp = kpd_strip_file("firmware/main/mcp_server.cc");
    TEST_ASSERT_NOT_NULL_MESSAGE(mcp, "PFD-B4 RED(infra): mcp_server.cc unreadable");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_substr(mcp, "\"points_confirm\"") >= 1,
        "PFD-B4 RED: mcp_server.cc 无 \"points_confirm\" 视图分派 —— points_confirm 帧"
        "到达无消费点（弹窗永不出现）。");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_substr(mcp, "KPTS_SUBSTATE_DEDUCT_CONFIRM") >= 1 ||
        kpd_count_substr(mcp, "kidpal_display_points_substate") >= 1,
        "PFD-B4 RED: mcp_server.cc 无扣分子态接线（KPTS_SUBSTATE_DEDUCT_CONFIRM 或经 "
        "kidpal_display_points_substate 映射）—— 扣分确认覆盖层在设备手势链缺席。");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_substr(mcp, "kidpal_points_confirm_decide") >= 1,
        "PFD-B4 RED: mcp_server.cc 无 kidpal_points_confirm_decide 消费 —— 覆盖层手势"
        "未交三手势闭集裁决（BOOT 取消/KEY 确认未接入）。");
    /* 结构半：render_node 子态分派处（KP_PAGE_POINTS_HOME case）分派 DEDUCT_CONFIRM
     * 覆盖层渲染（压在当前页之上、不先跳页）。 */
    free(mcp);
    rn = kpd_strip_file("firmware/main/display/kidpal_render_node.cc");
    TEST_ASSERT_NOT_NULL_MESSAGE(rn, "PFD-B4 RED(infra): kidpal_render_node.cc unreadable");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_substr(rn, "KPTS_SUBSTATE_DEDUCT_CONFIRM") >= 1,
        "PFD-B4 RED: kidpal_render_node.cc 无 KPTS_SUBSTATE_DEDUCT_CONFIRM 渲染分派 —— "
        "弹窗永不出现在屏（覆盖层演出缺席）。");

    /* 结构半：覆盖层所在的层进 front_is_overlay 闭集（页点隐藏 + 键路由同源；不得新造
     * 第二套页点隐藏开关）。宽容判据：扣分确认覆盖层 begin 函数若以 kidpal_layer_push
     * 推新层，则该层 token 须出现在 front_is_overlay 闭集；若复用既有同族覆盖层
     * （STORY_DELETE / REMINDER），则既有闭集本已覆盖、无需扩。 */
    clos = kpd_find_def(rn, "int kidpal_render_node_front_is_overlay(void)");
    TEST_ASSERT_NOT_NULL_MESSAGE(clos,
        "PFD-B4 RED(infra): kidpal_render_node.cc 无 front_is_overlay 定义锚（既有锚漂移, "
        "须复核不得改判为绿）");
    clos_end = kpd_win_end(clos, 700u);
    /* 既有五层必须仍全在闭集（负向：builder 不得摘除既有覆盖层语义）。 */
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_find_in(clos, clos_end, "KIDPAL_LAYER_VOICE") &&
        kpd_find_in(clos, clos_end, "KIDPAL_LAYER_SERVER_PAGE") &&
        kpd_find_in(clos, clos_end, "KIDPAL_LAYER_REMINDER") &&
        kpd_find_in(clos, clos_end, "KIDPAL_LAYER_CHAR_WINDOW") &&
        kpd_find_in(clos, clos_end, "KIDPAL_LAYER_STORY_DELETE"),
        "PFD-B4 RED: front_is_overlay 闭集摘除了既有覆盖层层（VOICE/SERVER_PAGE/"
        "REMINDER/CHAR_WINDOW/STORY_DELETE 须全在，负向：不得因加新覆盖层而漂移既有语义）。");
    /* 正层：若存在扣分确认专用层 push，须被闭集收。检测：在 rn 中找与扣分确认相关的
     * layer_push（同函数窗口附近含 DEDUCT/CONFIRM/points_confirm/deduct 关键字）。 */
    {
        const char *p = rn;
        const char *pushed = NULL;
        while ((p = strstr(p, "kidpal_layer_push(&s_layer_stack, KIDPAL_LAYER_")) != NULL) {
            const char *ltok = p + strlen("kidpal_layer_push(&s_layer_stack, ");
            const char *ltok_end = ltok;
            const char *win;
            const char *win_end;
            /* token = KIDPAL_LAYER_<NAME> */
            while (*ltok_end == 'K' || *ltok_end == 'I' || *ltok_end == 'D' ||
                   *ltok_end == 'P' || *ltok_end == 'A' || *ltok_end == 'L' ||
                   *ltok_end == '_' || *ltok_end == 'O' || *ltok_end == 'R' ||
                   *ltok_end == 'E' || *ltok_end == 'N' || *ltok_end == 'M' ||
                   *ltok_end == 'S' || *ltok_end == 'V' || *ltok_end == 'C' ||
                   *ltok_end == 'W' || *ltok_end == 'G' || *ltok_end == 'T' ||
                   *ltok_end == 'Y' || *ltok_end == 'U' || *ltok_end == 'X') {
                ltok_end++;
            }
            win = (p > rn + 700) ? p - 700 : rn;
            win_end = kpd_win_end(p, 700u);
            (void)win;
            /* 该 push 附近（前后 700B）若含扣分确认语义关键字，视作扣分确认层。 */
            if (kpd_find_in(win, win_end, "deduct") ||
                kpd_find_in(win, win_end, "DEDUCT") ||
                kpd_find_in(win, win_end, "points_confirm") ||
                kpd_find_in(win, win_end, "POINTS_CONFIRM") ||
                kpd_find_in(win, win_end, "confirm") ||
                kpd_find_in(win, win_end, "CONFIRM")) {
                pushed = ltok;
                break;
            }
            p += strlen("kidpal_layer_push");
        }
        if (pushed != NULL) {
            /* 找到专用层 push：其 token 必须字面出现在 front_is_overlay 闭集。 */
            char tok[64];
            size_t tl = 0;
            while (pushed[tl] != '\0' && pushed[tl] != ',' && pushed[tl] != ')' &&
                   pushed[tl] != '\n' && pushed[tl] != '\r' && pushed[tl] != ' ' &&
                   tl < sizeof(tok) - 1) {
                tok[tl] = pushed[tl];
                tl++;
            }
            tok[tl] = '\0';
            TEST_ASSERT_TRUE_MESSAGE(
                kpd_find_in(clos, clos_end, tok) != NULL,
                kpd_fm("PFD-B4 RED: 扣分确认覆盖层以 %s 推层，但该层未进 front_is_overlay "
                       "闭集 —— 覆盖层前台时页点不隐藏、键路由不同源（不得新造第二套页点"
                       "隐藏开关；须经既有 front_is_overlay 同源机制）。", tok));
        }
        /* pushed == NULL = 复用既有同族覆盖层（闭集已覆盖，上条负向已守住），无需额外断言。 */
    }
    free(rn);
}

/* ========================================================================== *
 * TEST 8 — PFD-B6/B7 上行 command_id 原样 + 有界重发 + 隐式 ack 对账 + 零本地账
 *          （PDD-B6 / PDD-B7 / 契约 §四 / D-12）。
 * coverage: PFD-B6 -- resend_due/reconcile_hit 真跑 + protocol 发送缝 escape(command_id)
 *           逐字 + 设备无本地余额算术负锚；
 *           PFD-B7 -- 有界重发（tries<MAX && age>=RESEND_MS）+ 隐式 ack（points_home 帧
 *           到达即冲销 pending）。
 * RED today（设计态）: resend_due/reconcile_hit seam 未实现（哨兵 -99）；protocol.cc
 *   无 SendKidpalPointsConfirm。
 * ========================================================================== */
TEST_CASE("points deduct confirm: upstream command_id verbatim, bounded resend, implicit "
          "ack, no local balance arithmetic (PFD-B6/PFD-B7)",
          "[points_deduct_confirm][PFD-B6][PFD-B7][linux][behavior][structural]")
{
    {
        kidpal_points_home_t home;
        char *proto_cc;
        char *proto_h;
        char *mcp;

        /* ---- 有界重发（镜像 delete 族：tries<MAX && age>=RESEND_MS -> 1）。 ---- */
        KPD_REQUIRE_IMPL(kidpal_points_confirm_resend_due(0, 0),
                         "kidpal_points_confirm_resend_due");
        TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_confirm_resend_due(0, 4999),
            "PFD-B7 RED: 未到 5000ms 即重发（应 0）。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(1, kidpal_points_confirm_resend_due(0, 5000),
            "PFD-B7 RED: 到 5000ms 未重发（应 1）。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(1, kidpal_points_confirm_resend_due(2, 5000),
            "PFD-B7 RED: tries=2（< MAX 3）到点未重发（应 1）。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_confirm_resend_due(3, 5000),
            "PFD-B7 RED: tries 到 3（= MAX）后仍重发（应 0，上限后静默停发、不假删）。");

        /* ---- 隐式 ack 对账（points_home 帧到达即冲销 pending）。 ---- */
        KPD_REQUIRE_IMPL(kidpal_points_confirm_reconcile_hit("x", NULL),
                         "kidpal_points_confirm_reconcile_hit");
        home = kpd_make_home(65, 100, 1);
        TEST_ASSERT_EQUAL_INT_MESSAGE(1,
            kidpal_points_confirm_reconcile_hit("ptc_01JABC", &home),
            "PFD-B7 RED: 权威 points_home 帧到达未冲销 pending（应 1 = 隐式 ack，停止"
            "重发）——契约 §四「落账结果由既有 points_home 帧承载 = 隐式 ack 对账」。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_confirm_reconcile_hit("", &home),
            "PFD-B7 RED: pending 空串未返回 0。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_confirm_reconcile_hit(NULL, &home),
            "PFD-B7 RED: pending NULL 未返回 -1。");
        TEST_ASSERT_EQUAL_INT_MESSAGE(-1,
            kidpal_points_confirm_reconcile_hit("ptc_01JABC", NULL),
            "PFD-B7 RED: frame NULL 未返回 -1。");

        KPD_REQUIRE_ROOT();
        /* ---- 上行发送缝（协议 §四）：SendKidpalPointsConfirm 逐字 escape(command_id)。 ---- */
        proto_cc = kpd_strip_file("firmware/main/protocols/protocol.cc");
        TEST_ASSERT_NOT_NULL_MESSAGE(proto_cc,
                                     "PFD-B6 RED(infra): protocol.cc unreadable");
        TEST_ASSERT_TRUE_MESSAGE(
            kpd_count_substr(proto_cc, "kidpal_points_confirm") >= 1,
            "PFD-B6 RED: protocol.cc 无 kidpal_points_confirm 上行发送缝 —— 确认后设备发"
            "不出回执帧（SendKidpalPointsDelete K2 同族先例缺席），确认环全链死。");
        TEST_ASSERT_TRUE_MESSAGE(
            kpd_count_substr(proto_cc, "kidpal_points_json_escape(command_id") >= 1,
            "PFD-B6 RED: protocol.cc 未以 kidpal_points_json_escape(command_id) 原样转义 "
            "command_id —— command_id 被改造（解析/重新生成）或自造转义；契约 §四"
            "「command_id 只能取 front 下发过的值，设备不造 id」要求原样回传。");
        /* command_id 不得被数值化/重新格式化（防改造）。 */
        TEST_ASSERT_TRUE_MESSAGE(
            kpd_count_substr(proto_cc, "stoi(command_id") == 0 &&
            kpd_count_substr(proto_cc, "atoi(command_id") == 0 &&
            kpd_count_substr(proto_cc, "sscanf(command_id") == 0,
            "PFD-B6 RED: protocol.cc 对 command_id 做了数值解析 —— command_id 必须原样回传"
            "不解析不改造（契约 §四）。");
        free(proto_cc);

        proto_h = kpd_strip_file("firmware/main/protocols/protocol.h");
        TEST_ASSERT_NOT_NULL_MESSAGE(proto_h, "PFD-B6 RED(infra): protocol.h unreadable");
        TEST_ASSERT_TRUE_MESSAGE(
            kpd_count_substr(proto_h, "SendKidpalPointsConfirm") >= 1,
            "PFD-B6 RED: protocol.h 无 SendKidpalPointsConfirm 声明 —— 上行原语未进头。");
        free(proto_h);

        /* ---- 设备零本地余额算术（防乐观更新 / 本地扣分）。 ---- */
        mcp = kpd_strip_file("firmware/main/mcp_server.cc");
        TEST_ASSERT_NOT_NULL_MESSAGE(mcp, "PFD-B6 RED(infra): mcp_server.cc unreadable");
        TEST_ASSERT_TRUE_MESSAGE(
            kpd_count_substr(mcp, "g_points_home.balance -") == 0 &&
            kpd_count_substr(mcp, "g_points_home.balance +") == 0 &&
            kpd_count_substr(mcp, "g_points_home.balance =") == 0 &&
            kpd_count_substr(mcp, "p_home->balance -") == 0 &&
            kpd_count_substr(mcp, "p_home->balance +") == 0,
            "PFD-B6 RED: mcp_server.cc 对余额做本地算术 —— 设备零本地算余额、零本地扣分、"
            "零乐观更新；权威余额只由 points_home 帧承载（D-12 / arch §5.4）。");
        free(mcp);
    }
}

/* ========================================================================== *
 * TEST 9 — PFD-B8 积分语境不因新子态丢失（PDD-B8 / S-F6.3 补充规则；结构源锚）。
 * coverage: PFD-B8 -- application.cc 语境判定纳入 DEDUCT_CONFIRM（或泛化 != NONE）。
 * RED today（设计态）: application.cc 只认 KPTS_SUBSTATE_LEDGER，新子态丢语境的显式
 *   纳入缺席。
 * ========================================================================== */
TEST_CASE("points deduct confirm: points context preserved under DEDUCT_CONFIRM substate "
          "(PFD-B8)",
          "[points_deduct_confirm][PFD-B8][linux][structural]")
{
    char *app;

    KPD_REQUIRE_ROOT();
    app = kpd_strip_file("firmware/main/application.cc");
    TEST_ASSERT_NOT_NULL_MESSAGE(app, "PFD-B8 RED(infra): application.cc unreadable");
    TEST_ASSERT_TRUE_MESSAGE(kpd_count_substr(app, "kidpal_points_ui_substate") >= 1,
        "PFD-B8 RED: application.cc 无 kidpal_points_ui_substate 消费（积分语境判定缺席）。");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_count_substr(app, "KPTS_SUBSTATE_DEDUCT_CONFIRM") >= 1 ||
        kpd_count_substr(app, "!= KPTS_SUBSTATE_NONE") >= 1 ||
        kpd_count_substr(app, "!=KPTS_SUBSTATE_NONE") >= 1,
        "PFD-B8 RED: application.cc 语境判定未纳入 KPTS_SUBSTATE_DEDUCT_CONFIRM（也未见"
        "泛化为 != KPTS_SUBSTATE_NONE）—— 扣分确认覆盖层前台时语音轮会丢积分语境（孩子在"
        "弹窗上问『我为什么扣了 5 分』拿不到账本上下文；S-F6.3 补充规则）。");
    free(app);
}

/* ========================================================================== *
 * TEST 10 — PFD-C1/C3 零回归：points_home 解析/四态/进度线/刻度几何 + 删除族
 *           （PDD-C1/C3 / D-16 / PROPOSAL §3.3 第 4、8 条）。
 * coverage: PFD-C1 -- home_parse fail-closed / home_state 四态 / progress 画法 / scale_x
 *           几何零回归；PFD-C3 -- delete 三手势 + 10s 静默取消零回归。
 * 绿 today（既有实现，must-stay-green）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: points home parse/progress/scale and delete family zero "
          "regression (PFD-C1/PFD-C3)",
          "[points_deduct_confirm][PFD-C1][PFD-C3][linux][behavior]")
{
    kidpal_points_home_t h;
    kidpal_points_progress_t pg;
    unsigned long idle;
    int x = -1;

    KPD_REQUIRE_IMPL(kidpal_points_home_parse("{}", &h), "kidpal_points_home_parse");
    /* home_parse fail-closed（既有）：缺 revision/balance/target、target 缺 points 全拒。 */
    TEST_ASSERT_EQUAL_INT_MESSAGE(0,
        kidpal_points_home_parse(
            "{\"revision\":12,\"balance\":65,"
            "\"target\":{\"name\":\"游乐场\",\"points\":100,\"asset\":\"sc-wheel\"},"
            "\"recent\":[]}", &h),
        "PFD-C1 RED: 合法 points_home 载荷回归失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_home_parse(
        "{\"balance\":65,\"target\":{\"name\":\"游乐场\",\"points\":100}}", &h),
        "PFD-C1 RED: 缺 revision 未拒（既有 fail-closed 零回归被破）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_home_parse(
        "{\"revision\":12,\"target\":{\"name\":\"游乐场\",\"points\":100}}", &h),
        "PFD-C1 RED: 缺 balance 未拒。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_home_parse(
        "{\"revision\":12,\"balance\":65}", &h),
        "PFD-C1 RED: 缺 target 未拒。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_home_parse(
        "{\"revision\":12,\"balance\":65,\"target\":{\"name\":\"游乐场\"}}", &h),
        "PFD-C1 RED: target 缺 points 未拒。");

    /* 四态（既有）。 */
    KPD_REQUIRE_IMPL(kidpal_points_home_state(NULL), "kidpal_points_home_state");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_HOME_STATE_NODATA, kidpal_points_home_state(NULL),
        "PFD-C1 RED: NULL 未判 NODATA。");
    h = kpd_make_home(65, 100, 1);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_HOME_STATE_NORMAL, kidpal_points_home_state(&h),
        "PFD-C1 RED: 正常态判定回归。");
    h = kpd_make_home(0, 100, 0);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_HOME_STATE_EMPTY, kidpal_points_home_state(&h),
        "PFD-C1 RED: 空账态判定回归。");
    h = kpd_make_home(-5, 100, 0);
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_HOME_STATE_NEGATIVE, kidpal_points_home_state(&h),
        "PFD-C1 RED: 负余额态判定回归（如实显示负值不藏数）。");

    /* 进度线画法（既有）：负余额钳位 / 正常 / 超目标。 */
    KPD_REQUIRE_IMPL(kidpal_points_progress(NULL, &pg), "kidpal_points_progress");
    h = kpd_make_home(-5, 100, 0);
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_progress(&h, &pg),
        "PFD-C1 RED: progress 负余额调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, pg.valid, "PFD-C1 RED: 负余额 progress.valid 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, pg.pos, "PFD-C1 RED: 负余额 pos 未钳位 0。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, pg.solid_len, "PFD-C1 RED: 负余额 solid_len 未归 0。");
    h = kpd_make_home(65, 100, 1);
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_progress(&h, &pg),
        "PFD-C1 RED: progress 正常调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(65, pg.pos, "PFD-C1 RED: 正常 pos 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(65, pg.solid_len, "PFD-C1 RED: 正常 solid_len 偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, pg.overshoot, "PFD-C1 RED: 未超目标 overshoot 偏移。");
    h = kpd_make_home(123, 100, 1);
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_progress(&h, &pg),
        "PFD-C1 RED: progress 超目标调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, pg.overshoot,
        "PFD-C1 RED: 超目标 overshoot 未置 1（AC2 实线越场景标延伸、同页结构）。");

    /* 刻度几何（既有）。 */
    KPD_REQUIRE_IMPL(kidpal_points_scale_x(100, 50, 300, &x), "kidpal_points_scale_x");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_scale_x(100, 50, 300, &x),
        "PFD-C1 RED: scale_x 正常调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(150, x, "PFD-C1 RED: scale_x 比例换算偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_scale_x(100, 0, 300, &x),
        "PFD-C1 RED: scale_x points<=0 调用失败。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, x, "PFD-C1 RED: scale_x points<=0 未钳 0。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-1, kidpal_points_scale_x(0, 5, 300, &x),
        "PFD-C1 RED: scale_x target<=0 未返回 -1。");

    /* 删除族零回归（PFD-C3）：三手势 + 10s 静默取消。 */
    KPD_REQUIRE_IMPL(kidpal_points_delete_confirm_decide(KPD_DEL_GESTURE_KEY_SHORT),
                     "kidpal_points_delete_confirm_decide");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_DEL_ACT_CONFIRM,
        kidpal_points_delete_confirm_decide(KPD_DEL_GESTURE_KEY_SHORT),
        "PFD-C3 RED: 删除确认 KEY 短按回归偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_DEL_ACT_CANCEL,
        kidpal_points_delete_confirm_decide(KPD_DEL_GESTURE_BOOT_SHORT),
        "PFD-C3 RED: 删除确认 BOOT 短按回归偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_DEL_ACT_CANCEL,
        kidpal_points_delete_confirm_decide(KPD_DEL_GESTURE_BOOT_LONG),
        "PFD-C3 RED: 删除确认 BOOT 长按回归偏移。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(KPD_DEL_ACT_NONE,
        kidpal_points_delete_confirm_decide(KPD_DEL_GESTURE_OTHER),
        "PFD-C3 RED: 删除确认其余手势回归偏移。");
    KPD_REQUIRE_IMPL(kidpal_points_delete_idle_step(&idle, 0),
                     "kidpal_points_delete_idle_step");
    idle = 0;
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_delete_idle_step(&idle, 9999),
        "PFD-C3 RED: 删除 10s 静默取消未满即取消（应 0）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(1, kidpal_points_delete_idle_step(&idle, 1),
        "PFD-C3 RED: 删除 10s 静默取消满未取消（应 1，既有 KPTS_DELETE_IDLE_MS 零回归）。");
}

/* ========================================================================== *
 * TEST 11 — PFD-C2/E4 R2 回归 canary：语音轮结束回落原页而非首页（additive）。
 * coverage: PFD-C2 -- kidpal_render_node_voice_end 定义在世且以 s_local_page 为渲染
 *           权威（回落原页，不回落首页）；不修改 record_session_repair.acceptance.c。
 * 绿 today（R2 修复 32534a67 已落；本 canary 守它不回退）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: R2 canary — voice_end renders original page, not home "
          "(PFD-C2/PFD-E4)",
          "[points_deduct_confirm][PFD-C2][linux][structural]")
{
    char *rn;
    const char *fn;
    const char *fn_end;

    KPD_REQUIRE_ROOT();
    rn = kpd_strip_file("firmware/main/display/kidpal_render_node.cc");
    TEST_ASSERT_NOT_NULL_MESSAGE(rn,
                                 "PFD-C2 RED(infra): kidpal_render_node.cc unreadable");
    fn = kpd_find_def(rn, "void kidpal_render_node_voice_end(void)");
    TEST_ASSERT_NOT_NULL_MESSAGE(fn,
        "PFD-C2 RED(infra): kidpal_render_node.cc 无 voice_end 定义锚（既有锚漂移, 须复核"
        "不得改判为绿；chrome_ghost 同款字面锚）");
    fn_end = kpd_win_end(fn, KPD_FN_WINDOW);
    /* 正向：以 s_local_page 作渲染权威（回落原页而非首页）。 */
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_find_in(fn, fn_end, "rn_render_kidpal_page_locked") != NULL,
        "PFD-C2 RED: voice_end 未以 rn_render_kidpal_page_locked 按页渲染 —— 回落到首页"
        "（commit 32534a67 回退；requirements §2.3「结束会话回原页」被破）。");
    TEST_ASSERT_TRUE_MESSAGE(
        kpd_find_in(fn, fn_end, "s_local_page") != NULL,
        "PFD-C2 RED: voice_end 窗口内无 s_local_page —— 渲染权威非原页（回落首页回归）。");
    free(rn);
}

/* ========================================================================== *
 * TEST 12 — PFD-C4 固件侧 redeem 两处 C 类注释 + 零行为改动（PDD-C4 / F-05 / D-15）。
 * coverage: PFD-C4 -- points_page.h delta 注释改「负数 = 扣分（含兑换名目）」；
 *           view_router.c 负锚指 deduct_points 并保留 redeem_points；parse 行为零变。
 * RED today（设计态）: 两处注释未改（delta 仍「负数 = 兑换」；view_router.c 无 deduct_points）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: firmware redeem C-class comments updated, zero behavior "
          "change (PFD-C4)",
          "[points_deduct_confirm][PFD-C4][linux][structural]")
{
    char *pp_h_raw;
    char *vr_raw;
    kidpal_points_home_t h;

    KPD_REQUIRE_ROOT();
    /* points_page.h：delta 注释（未剥注释——查的是注释字面本身）。 */
    pp_h_raw = kpd_read("firmware/main/display/points_page.h", NULL);
    TEST_ASSERT_NOT_NULL_MESSAGE(pp_h_raw,
                                 "PFD-C4 RED(infra): points_page.h unreadable");
    TEST_ASSERT_TRUE_MESSAGE(
        strstr(pp_h_raw, "负数 = 扣分") != NULL,
        "PFD-C4 RED: points_page.h delta 注释未改为「负数 = 扣分（含兑换名目）」—— 契约 "
        "§1.3⑦ 落地后旧「负数 = 兑换」与契约相反，且它是 builder 读得最勤的那类注释。");
    TEST_ASSERT_TRUE_MESSAGE(
        strstr(pp_h_raw, "负数 = 兑换") == NULL,
        "PFD-C4 RED: points_page.h 仍残留「负数 = 兑换」旧注释（与契约 §1.3⑦ 相反）。");
    free(pp_h_raw);

    /* view_router.c：负锚注释改指 deduct_points 并保留 redeem_points（未剥注释）。 */
    vr_raw = kpd_read("firmware/main/display/view_router.c", NULL);
    TEST_ASSERT_NOT_NULL_MESSAGE(vr_raw, "PFD-C4 RED(infra): view_router.c unreadable");
    TEST_ASSERT_TRUE_MESSAGE(
        strstr(vr_raw, "deduct_points") != NULL,
        "PFD-C4 RED: view_router.c 负锚注释未改指 §1.4 deduct_points 行（旧指针 "
        "redeem_points 已失效，§1.4 该行已删）。");
    TEST_ASSERT_TRUE_MESSAGE(
        strstr(vr_raw, "redeem_points") != NULL,
        "PFD-C4 RED: view_router.c 丢失 redeem_points 负锚说明 —— 须保留「已退役动作不得"
        "复活成可路由」的负锚。");
    free(vr_raw);

    /* 零行为改动：delta 仍是纯数值、parse 对负 delta 分录照常解析（语义不变）。 */
    KPD_REQUIRE_IMPL(kidpal_points_home_parse(
        "{\"revision\":12,\"balance\":65,"
        "\"target\":{\"name\":\"游乐场\",\"points\":100},"
        "\"recent\":[{\"id\":\"pt_1\",\"delta\":-5,\"reason\":\"兑换铅笔\","
        "\"occurred_at\":\"2026-11-28T09:00:00+08:00\",\"balance_before\":70,"
        "\"balance_after\":65}]}", &h),
        "kidpal_points_home_parse");
    TEST_ASSERT_EQUAL_INT_MESSAGE(0, kidpal_points_home_parse(
        "{\"revision\":12,\"balance\":65,"
        "\"target\":{\"name\":\"游乐场\",\"points\":100},"
        "\"recent\":[{\"id\":\"pt_1\",\"delta\":-5,\"reason\":\"兑换铅笔\","
        "\"occurred_at\":\"2026-11-28T09:00:00+08:00\",\"balance_before\":70,"
        "\"balance_after\":65}]}", &h),
        "PFD-C4 RED: 负 delta 分录解析失败 —— redeem 注释改动引入了行为变化（应零行为改动）。");
    TEST_ASSERT_EQUAL_INT_MESSAGE(-5, h.recent[0].delta,
        "PFD-C4 RED: delta 语义漂移（负 delta 仍应为扣分，数值原样）。");
}

/* ========================================================================== *
 * TEST 13 — PFD-C6 host 登记 append-only（PDD-C6 / F-09）。
 * coverage: PFD-C6 -- 本件在 HOST_ACCEPTANCE_SRCS 且置于 host_infra_smoke 之前；
 *           既有 points_spike/points_device_ui/reward_goal_config 三条逐字保留。
 * 绿 today（本件登记为本包落盘的一部分；本守 anti-vacuity）。
 * ========================================================================== */
TEST_CASE("points deduct confirm: host acceptance registration append-only and before smoke "
          "(PFD-C6)",
          "[points_deduct_confirm][PFD-C6][linux][structural]")
{
    char *cmake;
    const char *mine;
    const char *smoke;

    KPD_REQUIRE_ROOT();
    cmake = kpd_read("firmware/main/test/host_app/main/CMakeLists.txt", NULL);
    TEST_ASSERT_NOT_NULL_MESSAGE(cmake,
                                 "PFD-C6 RED(infra): host CMakeLists unreadable");
    mine = strstr(cmake, "points_deduct_confirm.acceptance.c");
    smoke = strstr(cmake, "host_infra_smoke.acceptance.c");
    TEST_ASSERT_NOT_NULL_MESSAGE(mine,
        "PFD-C6 RED: 本件未登记进 HOST_ACCEPTANCE_SRCS —— host runner 不编本件则全部行为"
        "断言空转（builder FIRST ACTION；K2 登记守先例）。");
    TEST_ASSERT_NOT_NULL_MESSAGE(smoke, "PFD-C6 RED(infra): 无 host_infra_smoke 登记行。");
    TEST_ASSERT_TRUE_MESSAGE(mine < smoke,
        "PFD-C6 RED: 本件登记行未置于 host_infra_smoke 之前 —— 包 0 boundary 注册序守卫"
        "（smoke 末位 = 最先执行）被破。");
    /* 既有三条逐字保留（append-only；不得摘除）。 */
    TEST_ASSERT_TRUE_MESSAGE(strstr(cmake, "points_spike.acceptance.c") != NULL,
        "PFD-C6 RED: points_spike.acceptance.c 既有登记被摘除。");
    TEST_ASSERT_TRUE_MESSAGE(strstr(cmake, "points_device_ui.acceptance.c") != NULL,
        "PFD-C6 RED: points_device_ui.acceptance.c 既有登记被摘除。");
    TEST_ASSERT_TRUE_MESSAGE(strstr(cmake, "reward_goal_config.acceptance.c") != NULL,
        "PFD-C6 RED: reward_goal_config.acceptance.c 既有登记被摘除。");
    free(cmake);
}

/* ========================================================================== *
 * PDD-B7 裁定（显式二择一并留痕；plan「跨包事实」第 5 条 / taskpackage
 * crossPackageBehaviors「上行帧丢失时的确认环兜底」）:
 *
 *   **选 ① 有界重发 + 对账**（非 ② accepted residual）。
 *   依据：
 *   - frozen 契约 §四 kidpal_points_confirm 逐字授权重发：「设备未收到该帧可重发同一
 *     command_id，front 幂等承接（pending 已消费 = 幂等 no-op，不重复落账）」——重发
 *     是契约预期的可靠性机制，不扩契约（契约未禁重发）。
 *   - delete 族已有先例（points_page.h:184-186 KPTS_DELETE_RESEND_MS 5000 /
 *     KPTS_DELETE_RESEND_MAX 3、points_page.c:1021-1050 resend_due + reconcile_hit），
 *     确认环是本仓首个「云端发起、设备确认、front 持有 pending」的写确认环，可靠性
 *     要求不低于删除族。
 *   - 选 ② 会把「孩子按了 KEY、上行帧丢失、front pending 超时、什么都没发生」作为
 *     accepted residual 留下——那正是 PROPOSAL §2 缺陷 1（拒绝静默）的翻版，与本包
 *     「确认环真机往返」核心目的相悖。
 *
 *   **硬不变量（任何情形）**：设备侧绝不「超时即确认」——超时决策恒为 CANCEL
 *   （kidpal_points_confirm_timeout_decision() == KPTS_CONFIRM_ACT_CANCEL，TEST 5 钉），
 *   否则把 fail-safe 翻成 fail-dangerous（未确认却扣分）失败面。
 *   有界重发（tries < 3、age >= 5000ms）+ 隐式 ack 对账（points_home 帧到达即冲销
 *   pending、停止重发）由 TEST 8 行为钉；对账的运行时活性归 PDD-E7 真机轮③。
 * ========================================================================== */