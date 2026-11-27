---
workstream: 261128-points-freeform-deduct
slug: 261128-points-freeform-deduct
status: active
opened: 2026-11-28
closed:
summary: 积分任意扣分与扣分确认环——目标与兑换门禁解绑（任意金额、任意名目，兑换塌缩为扣分）+ 云端发起·设备确认·front 持 pending 的写前确认环 + 拒绝沿对孩子可见（不再静默）+ 模型不预宣结果；QQ 家长通道同开且不设确认弹窗、家长被动可查审计
owner: main-thread
area: systems
changes:
  - 261128-pfd-cloud-deduct
  - 261128-pfd-device-confirm
---

# task_plan · 261128-points-freeform-deduct（workstream 级分波交付计划）

> 本件 = workstream 拆包顺序链必备节。设计权威 = [PROPOSAL.md](PROPOSAL.md)（**FROZEN v1.0**，`freezeState: frozen`，pin `sha1:000a6e676104917f`）；拆包评审 = [review.md](review.md)（architect 分流 review，**③拆包 N=2 GREEN**，findings F-01–F-12，pin `sha1:d2e6896567215e1d`；**门 1 尚未派发**）；决策覆盖与 launch 前置 = [decision-coverage.json](decision-coverage.json)；架构+契约权威 = `delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md`（FROZEN v1.1，R1 BLOCK(F1)→R2 GREEN，landed `7e27fc63` / tree `982ee968`，landing-verifier **PASS**，`pre-merge-escalation-gate.mjs` 实测 **PASS**，收口 `51fa7c57`）；需求权威 = `docs/requirements.md` **v1.73 frozen**（`780f8973`，hash `2fd0e7047f200bd0fe35ef7a9e165f7f2ac7a873`）；跨面路由账本 = `delivery/intake/261128-points-freeform-deduct.md`（spine，anchors 3/4）+ 同目录 `.design.md`（companion 设计稿，含 37 项「本批不动清单」）。里程碑登记 = `delivery/milestones/milestones.jsonl` `M9-points-freeform-deduct`（2026-11-28 主线程补登，state=planning / health=green；补登依据 = portfolio-planner Step 1 fail-closed 三件之①未满足，先例 = 261115 批门 1 F-09 同型缺失经 human 2026-11-16 裁「补登」落 `f1619d61`）。

```yaml
workstream: 261128-points-freeform-deduct
phases:
  - id: P1
    name: 云端扣分链路（deduct_points 执行器 + 结构化拒绝回执 + front 确认环云端半 + prompt 四面语义换向）
    scope: points.py 新增 deduct_points（护栏 = 单笔 ≤ 当前余额 / 事由必填 / points 正整数；command_id 传输幂等与短窗语义去重同族复用；拒绝面从裸 ValueError 升级为结构化回执 = reason code + 可播报数值）+ 删 redeem_points/_cmd_redeem/CLI 注册项；front_app.py 的 _consume_points_intent 改为确认环（截获薄意图 → 建 command_id → 持 per-connection pending → 下发 points_confirm → 消费上行 kidpal_points_confirm → 执行 → 推 points_home + 播报）+ 四类拒绝沿（缺事由/超余额/畸形意图/确认超时）语音注入（缺陷1 收口，复用 :1081-1101 的 build_speech_injection + _send_engine_leg_frames）+ redeem_points 保留一个版本显式拒绝；display_schema.py 加 points_confirm（VALID_VIEWS 9→10 + shape floor + 仅 front 自推）与动作枚举 redeem→deduct；prompt 四面语义换向（workspace-kidpal/AGENTS.md 两类薄意图 + 判据边界 + 不预宣强化；kidpal-points-write/SKILL.md 加 deduct 子命令 + 反转 :153「不提供惩罚性扣分入口」；kidpal-points-answer/SKILL.md 门禁复述语义换向 + 删「孩子按板子上的兑换键」存量错话；manifest.yaml:240 子命令注记）；redeem census 逐行 A/B/C 三类分类（两轴并集实跑 321 行/24 文件，排除假阳性轴「兑现」）；两条硬基数断言 9→10 显式申报反转 + 三条拆包期新查出的对撞 C-1/C-2/C-4 待授权裁定
    changeManifest: server/gateway/points.py、server/gateway/front/front_app.py、server/gateway/display_schema.py、server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md、server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md、server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md、server/deploy/manifest.yaml、server/acceptance/test_points_e2e_spike.acceptance.py、server/acceptance/test_points_ledger_core.acceptance.py、server/acceptance/test_points_device_ui.acceptance.py、server/acceptance/test_qq_points_channel.acceptance.py、server/acceptance/test_reward_goal_config.acceptance.py、server/acceptance/test_session_end_intent.acceptance.py、server/acceptance/test_record_dialogue_guide.acceptance.py、server/tests/test_points_spike_units.py、server/tests/test_points_cli_units.py、server/tests/test_points_ledger_units.py、server/tests/test_points_goal_units.py、server/acceptance/test_points_deduct_confirm.acceptance.py（新增）
    riskTier: high
    rigor: full
    sourceType: proposal
    gateProfile: [contract-drift, state-machine, security, ai-cost-audit, test-quality, evidence-integrity, docs-sync]
  - id: P2
    name: 固件扣分确认覆盖层 + 上行回执（兼本 workstream 收口轮 owner）
    scope: points_page.c/.h 新增 points_confirm 帧解析与 shape 校验（:672-677 的 revision/balance/target 必带校验保持不动）+ 扣分确认覆盖层子态（复用 points-delete-confirm 同族布局与坐标；human 已豁免出图，坐标权威 = 既有删除确认帧 + brief §9 规格单）+ KEY 确认 / BOOT 任一手势取消 / 10 秒静默取消 / 其余手势不响应 + 键帽三槽「确认 / 取消」+ 页点消失 + BOOT 不翻页；view_router.c/.h 白名单 9→10；kidpal_render_node.cc/.h 层栈与前台裁决接入新覆盖层；keybar.c/.h 新子态槽行；mcp_server.cc 工具说明与路由；application.cc + protocols/protocol.cc/.h 上行 kidpal_points_confirm 发送缝（command_id 只回传 front 下发过的值、设备不造 id、不回传数值）；**points_page.c:1143 子态上界校验硬编 > KPTS_SUBSTATE_DELETE_CONFIRM 即归零为 NONE，新增子态 3 而不同步放宽会导致弹窗永不出现且不报红**；R2 回归 canary = 语音轮结束回落原页不得回退 commit 32534a67（additive 落自己新件，不改 chrome_ghost.acceptance.c:1069-1080 与 record_session_repair.acceptance.c seam [R5] 两件既有冻结承载）；既有 points_home 解析与进度线几何断言全部保持绿（窄读的关键收益：主页不重画、进度线全族保留）
    changeManifest: firmware/main/display/points_page.c、firmware/main/display/points_page.h、firmware/main/display/view_router.c、firmware/main/display/view_router.h、firmware/main/display/keybar.c、firmware/main/display/keybar.h、firmware/main/display/kidpal_render_node.cc、firmware/main/display/kidpal_render_node.h、firmware/main/mcp_server.cc、firmware/main/application.cc、firmware/main/protocols/protocol.h、firmware/main/protocols/protocol.cc、firmware/main/test/points_deduct_confirm.acceptance.c（新增）、firmware/main/test/points_spike.acceptance.c、firmware/main/test/keybar_three_slot.acceptance.c、firmware/main/test/points_device_ui.acceptance.c、firmware/main/test/host_app/main/CMakeLists.txt
    riskTier: high
    rigor: full
    sourceType: proposal
    gateProfile: [contract-drift, state-machine, security, ai-cost-audit, test-quality, evidence-integrity, docs-sync]
```

## 分波与依赖

- **WIP limit = 2，两包可并行开发**：文件面 `server/**`（P1，19 项）与 `firmware/**`（P2，17 项）**交集 = ∅**，且无共享构建清单（与 261103 批 K0a/K0 双认领 `host_app/main/CMakeLists.txt` 的形态不同——本批该文件只归 P2）。
- **mergeOrder = P1(79) → P2(80)**。PROPOSAL §5 说「合并序与部署序无关」，但同节又钉「收口轮 owner = P2 且其真机取证必然要求 P1 已 live」，而 Pod 的真机轮在合并之前 ⇒ P2 结构上不可能先合。mergeOrder 与该结构事实对齐，避免 `merge-driver.mjs` 的序列化与现实倒挂。
- **P1 的 `dependsOn` = `261124-preset-points-config`（跨 workstream 外部硬前置，当前【未满足】）**：两批同改 `server/gateway/points.py` 与同四份 deploy 声明面，且是**同文件内的行级交错**（261124 刷 write SKILL `:36`/`:105`/`:160` 与 answer SKILL `:22`/`:26`/`:30`；本批 P1 退役同一批文件的 `:36`/`:105`/`:132-139`/`:153`/`:172` 与 answer `:32`/`:43`/`:49`）。顺序颠倒会让 261124 去刷一个即将被删的 `redeem` 动作。261124 实现包档位已由 triage 裁为 ②单包 Full / high / full，**human 2026-11-28 裁「现在起」**，`plan.md` 待主线程落。
- **P2 的 `dependsOn` = `261128-pfd-cloud-deduct`**：结构性依赖——`points_confirm` 只能由 front 产生（契约 §1.3⑨ 来源门禁），故 P2 的真机端到端取证必然要求 P1 已 merged + live。**但开发相位不受此限**（文件面不相交，P2 可用 host 注入帧独立验证全部渲染与手势语义，覆盖 PDD-E1/E2/E3/E5/E6 全部离线断言）；该条在 P2 包面是**相位前置**而非 launch 前置。
- 批次判定权交主线程的 launch 面准备：261124 短期不能合 → 先起 P2 做离线相位；261124 能立即合 → 按 mergeOrder 串行起 P1 → P2 更省事（少一次 Pod 停车与重启）。merge token 串行、一次一个，消费者 = `merge-driver.mjs`。

## 部署序（与合并序无关，写死在 roadmap ④）

**先烧固件（P2）→ 后部署云端（P1）→ prompt 四面与云端同窗铺放并核验**，两步压在同一窗口。

- `F_new + S_old` = 零回归可接受（旧 front 永不发 `points_confirm`，弹窗永不出现；`points_home` 形状未变，积分页与进度线零回归）。
- `F_old + S_new` = 安全但体验劣化（旧固件 `view_router` UNKNOWN 拒收 → 弹窗不出现 → pending 10 秒超时不扣分，账本 fail-safe，但孩子「说了扣分却什么都没发生」= **缺陷1 翻版**）→ 由部署序排除。
- **核验口径订正（portfolio-planner 实读补出，收口证据按此采集、不虚报）**：四面中只有三份 prompt 文件在 `manifest.yaml` 里有 live 对应件（`:206-209` / `:237-240` / `:249-252`，均 `verify: md5`）；**`manifest.yaml` 自身是核验清单、不部署**，故第四面只能做仓内一致性核验（`:240` note 的子命令枚举与实际 CLI 面对齐），**不能做 md5 比对**。PROPOSAL §5 第 4 项「prompt 四面 md5 核验」的措辞按此收窄。
- 合并 ≠ 部署，live 门只认 live 证据；设备不在手边时 P1 可先合并 main 但不部署 live。

## 收口标准（owner = P2）

一次真机轮覆盖 PROPOSAL §1 七条业务目的 + 部署序三件证据（烧板 → front 部署 → prompt 三份 md5 核验 + manifest 第四面仓内一致性核验）+ **确认环真机往返第一取证项**（front 下发 `points_confirm` → 真机弹窗 → KEY → 上行 → 落账 → 屏上余额变化；**消费端可观测，不接受生产者自证**）+ **R2 回归 canary**（从 P2 课表页发起扣分 → 取消 → 必须回 P2，不得回退 `32534a67`）+ 模型判据三句式（不预宣 / 不代设备宣布确认结果 / 任意兑换名目落 deduct）。

## 当前未满足的 launch 前置（如实记，四条全 unverified）

1. **261124 实现包已建立并合并本地 main** —— 2026-11-28 实查未满足：`delivery/taskpackages/` 无 261124 条目、其 spine `anchors.imp` 仍待回填、`status: in-flight`。human 已裁「现在起」。
2. **三面 anchors 齐 + spine `anchors.imp` 已回填** —— 前三件已满足（requirements v1.73 frozen `780f8973`；架构+契约 landed `7e27fc63` / tree `982ee968`、landing-verifier PASS、合并闸 PASS、收口 `51fa7c57`）；`anchors.imp` 待主线程回填本 workstream 两个包 id。
3. **门 1（拆包冻结门）GREEN + human 过目切法 + C-1/C-2/C-4 授权裁定** —— 门 1 未派发。三条对撞不在 PROPOSAL D-14 的两条授权反转内、也不在 review F-11 的五条 must-stay-green 清单内，属拆包期交叉扫描新增的授权缺口：**C-1** `test_points_e2e_spike.acceptance.py:903-906` 对 `AGENTS.md` 的 `("add_points","redeem_points")` 正锚（清零即硬红）；**C-2** `test_qq_points_channel.acceptance.py:782` 的 `("redeem 子命令","redeem")` needle（CLI 退役即硬红）；**C-4** `test_session_end_intent.acceptance.py:90` 的 `POINTS_ACTIONS = ("add_points","redeem_points")` —— **不红但静默失效**（`display_schema.validate_display` 对未知 control 动作 fail-closed，故该断言以「unknown / not forwardable」的理由继续绿，覆盖变 vacuous，而 `deduct_points` 反而零正锚），**比红更危险**。按「不带冲突进 launch」纪律须由门 1 判官 + human 裁，建议处置 = 按 F-06 同型反转为 `deduct_points`。
4. **四件套已 commit 到专用 base ref（commit-before-launch，非 main）** —— 待主线程执行；缺此不变量则 Pod 拿不到拆包产物、planner 会静默回退 human-ad-hoc 建错 scope 或绕门。
