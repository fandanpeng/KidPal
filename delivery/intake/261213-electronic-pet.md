---
changeId: 261213-electronic-pet
sources:
  humanVerbatim:
    - "我现在想加一个新的功能，一个电子宠物的功能。比如我们现在"小伴"上就有一个猫咪的图标，我们可以把它做成一个电子宠物：• 可以用我们星星积分里的积分去兑换宠物的吃的、喝的、玩的，或者洗澡之类的 • 也可以用讲故事里面的积分去给它兑换一些吃的、喝的"
    - "1.要降，三天不喂食，就转冬眠模式，中间你可以考虑一下其他状态，2.同意，3.固定价格，4.不用，利用首页左侧 猫咪展示区域"
    - "吃、玩、洗澡 要加，蔫蔫的、脏兮兮的、冬眠睡觉，这少了啥都好的开心状态，小伴状态就变成宠物状态，其他都同意，先出相关设计图设计出来，我好确定需求"
    - "设计的不错，讲一个故事 积分本就加1积分，这样我们就只管积分本的积分，和故事的个数记录就解耦了，"
    - "1.删除不扣，2可以，启动吧"
  refs:
    - "delivery/intake/261213-electronic-pet.design.md（companion 设计稿：三轮讨论的裁定与最终口径，本变更的设计输入）"
    - "docs/ui/drafts/261213-electronic-pet.html 与 docs/ui/drafts/261213-electronic-pet/（设计草图与 1:1 黑白图，human 已看图认可；讨论稿，不是正式设计母版，现行母版仍为 v9）"
    - "delivery/intake/261128-points-freeform-deduct.md（现状基线：扣分确认环与任意名目扣分已合本地 main，本变更的购买确认窗与护栏建立在它之上；其远程 PR 应先于本变更发布）"
    - "docs/debt/tech/TECH-261114-vad-split-points-double-add.md（相邻观察条目：语音切句致积分重复记账；本变更不消费它）"
    - "docs/requirements.md 头部状态行 frozen · v1.77 · 2026-12-12（本变更的需求面起点）"
faceMap:
  requirements: 动（结构性变更：新增宠物需求 + 多条冻结口径改写 + 触 UI），走 `/requirement-change` 档 2。逐处清单（行号为 2026-12-13 architect 实读）：`:7-8` 头部状态行升 v1.79；`:332` F2 边界句与 `:645` F6 边界句「记录故事不加积分、两套数字互不影响」反转为每存一篇故事积分加 1 分，星星仍只数篇数、不能花；`:190` §2.4 P3 行与 `:790` §4 金币与星星边界句补同一口径；`:236` S-F1.1 AC1「小伴常驻演出、姿态随时段与日程变化」改为宠物状态表情；`:238` S-F1.1 AC3「不做小伴睡姿演出」限定为低电不做（冬眠有睡觉的样子）；`:188` §2.4 P1 行、`:214-229` WF-F1-01 线框（小伴区改七种表情加头顶气泡、云朵装饰退场）、`:246` 锚行 pose-daily 更换；新增 Feature 承载宠物需求（建议编号 F7「电子宠物」，含看状态、买东西照顾、冬眠与唤醒、问状态按实回答）；`:509` S-F2.4 AC1 与 `:427-439` WF-F2-03 盖章画面加「积分 +1」；`:736` S-F6.3 AC1 补边界（宠物商品句走购买，不映射为普通扣分）；`:738` S-F6.3 AC3 的「拒绝必须说出来」扩到宠物购买；`:739` S-F6.3 AC4 与 `:144` §2.3 扣分确认子态行不改，另加「宠物购买确认子态」行（落点停在首页）；`:158` §2.3 破坏性动作口径「同族口径住三处」改四处并写明落点差异；`:71` §2.2 键帽条覆盖层枚举加宠物购买确认；`:839-840` NFR-OFF-1 与 `:858-860` NFR-PERF-4 各补宠物购买一句；`:926` §8 低电打盹行加注「冬眠的睡觉样子由宠物状态承载，不是本行复活」，§8 新增两条规则级砍除行（首页姿态随时段与日程变化、记录故事不加积分）；`:949` 之上 §9 表首追加 v1.79 行；`:208` Epic E1 目的与 `:891-896` §6 阶段五各补一项。`docs/glossary.md` 由主线程改：`:8` 小伴、`:10` 星星、`:15` 激活目标、`:16` 账本分录补注，新增「电子宠物」「冬眠」两词条。
  architecture: 动，走 `/arch-change`。`docs/architecture.md` §5.1.1：`:182` 页面组件行（首页增宠物表情与气泡）、`:183` view 路由、`:188` MCP 工具面；§5.1.2：`:199` front 行（确认环的待确认项扩展、故事归档成功后触发加分、宠物状态注入会话）、`:201` display_schema、`:208` points.py 行（宠物状态、商品目录、购买与故事加分）、`:209` QQ 技能行（声明不扩）；§5.2：`:234` 场景④末补「归档成功后系统写加 1 分」、`:238-244` 场景⑥新增宠物购买链路；§5.3.3 `:286` 后新增本批部署序；§5.4 `:297` 积分状态存储行与 `:303` 渲染缓存行；§5.5.2 `:325` 美术分区预算复核、§5.5.4 `:337-342` UI 态、§5.5.5 `:354` 购买薄意图纪律；§4 `:154`、`:158` 两条 NFR 映射；§6.5 `:400-404` 幂等；§12 `:566-571` 追加本批 changeId 行；头部冻结指针随 v1.79。`docs/decisions/ADR.md` 新增 ADR-023（宠物状态与随时间下降、购买确认的承载方式、故事加分）。
  contract: 动，以加法为主，走 `/arch-change`（四分类预计为随需求变更携带）。`docs/contracts/interface-contract.md`：§1.3⑥ home（`:142-163`）或新增 view 承载宠物状态的下发（二选一归架构批）；§1.3⑨ points_confirm（`:231-241`）若复用确认环需加法字段表达商品与落点，若新开 view 则不动；§1.4 动作表（`:253-260`）新增购买薄意图行，表后段（`:262`）「四个网关决定类动作分两型」的计数随成员变化改写；§1.5 第 3 条（`:272`）白名单现值 10，新增 view 时 10 变 11；第 7 条（`:276`）补宠物面的机械职责；§1.6（`:283`）提示词纪律补购买句式、不得生成价格、不得宣称已买到；§四 kidpal_points_confirm（`:378`）复用或新增上行消息，kidpal_session_ctx（`:372`）不动；§1.3 末与 §四末的变更记录段各追加一段。白名单若扩容，`server/tests/test_points_spike_units.py:561` 的基数断言须按先例显式申报反转。
  implementation: 动，判 ③ 拆包、共 2 包（human 2026-12-13 确认）。W1 云端包：`server/**`，含 `server/gateway/points.py`、`server/gateway/front/front_app.py`（故事归档收口点 `_story_finish_session` 在 `:2582` 一带）、`server/gateway/display_schema.py`、`server/deploy/engine-patch/connection.py`（积分摘要占位在 `:103` 一带）、`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`、`manifest.yaml` 与相关验收、单元测试；riskTier high、rigor full、sourceType proposal。W2 固件与资产包：`firmware/**`，含 `firmware/main/display/home_p1.c`（小伴位 `:1312-1317`，现为单张 96 像素静态图）、`points_page.c`、`story_page.c`（盖章文案 `:49-50`）、`view_router.c`、`mcp_server.cc`、`protocols/protocol.cc`，以及 `tools/asset-pipeline/gen_assets.mjs`；riskTier high、rigor full、sourceType proposal。两包文件面没有交集，可以并行开发。「是否首次引入新子系统、新外部依赖或新数据迁移」一问未命中：宠物状态从空起步，状态存储、恢复推送、确认环、资产管线、会话状态注入在仓内都有已落地的同类先例；随时间下降须在架构批明确为读取时按时间戳现算，不新引入后台调度器。
  governance: 不动（2026-12-13 复核）：`.claude/` 下的 agent 定义、脚本、钩子与参考文件里，没有任何脚本或钩子硬编码 view 基数、动作清单或 story 编号表；`brief-inputs.mjs:31` 的常量只列契约节号（§1.5、§三、§四），本批契约改动都落在这三节之内。
facePlan:
  - "步骤0 主线程（本会话）：落本 spine，状态置为等待立项确认；human 确认四面范围与实现面档位后，状态转为进行中。"
  - "步骤1 需求面，必须排在最前：`/requirement-change` 档 2 并触 UI。story-author 起草（新 Feature 与 story、faceMap 需求列的全部改行、「互不影响」全文逐处交代）→ architect 可行性三件（可由本次探测免派，留痕）→ uiux-author 把已认可的草图并入正式设计母版并出正式页图 → requirement-reviewer 审稿 → human 看图终拍 → 冻结 v1.79，主线程回填需求锚点。它是后三面的行为权威。"
  - "步骤2 架构与契约面：`/arch-change` 主路径。起草可与步骤1 并行，落地必须在 v1.79 冻结之后。产出 ADR-023、契约加法、architecture §12 本批行，过 landing-verifier 与机械凭据闸后合并，主线程回填架构与契约两个锚点。architect 分流 review 留给架构批定案的四件：购买确认用哪种 wire 形态承载（复用 points_confirm 加法字段，或新增 view）；宠物状态如何送进语音会话（建议在引擎补丁里新增宠物摘要占位，由 front 注入）；购买的原子性（建议把宠物状态放进积分状态文件，扣分与生效在同一把锁内完成）；「玩两次变脏」需要持久的玩耍计数。"
  - "步骤3 实现面：human 确认档位后，主线程建 `delivery/workstreams/261213-electronic-pet/`，落 PROPOSAL 与 review，human 盖冻结，portfolio-planner 拆 2 包并登记里程碑，过门 1 后逐包启动。启动的硬前置：需求、架构、契约三面锚点齐备，首页正式页图随 v1.79 出齐。"
  - "步骤4 部署与收口：部署顺序由架构批按契约形态定（新增 view 时须先烧板后部署云端）；真机端到端验证由固件包承接，至少覆盖：存故事后盖章出现「积分 +1」且账本多一条加 1 分、连续存两篇加 2 分、购买的确认与取消、余额不足与已饱时的口头拒绝、断食三天进入冬眠与喂食唤醒、问状态回答与屏幕一致、语音会话期间原有姿态优先、扣分确认后仍跳积分本页。"
anchors:
  req: "docs/requirements.md §9 v1.79 行（2026-12-14 frozen，头部状态行 `frozen · v1.79 · 2026-12-14` 在位）——新增 F7「电子宠物」四条 story（S-F7.1 看状态与冬眠、S-F7.2 买东西、S-F7.3 讲故事挣积分、S-F7.4 问状态）+ F2 / F6 边界句与 §2.4、§4 的「互不影响」反转为每存一篇加 1 分 + S-F1.1 首页小伴改宠物状态 + 盖章画面加金币与「积分 +1」+ S-F6.2 / S-F6.3 / S-F6.4 与 S-F7.2 AC8 的购买分录不可删除 + §2.2 / §2.3 覆盖层与矩阵新行 + NFR-OFF-1 / NFR-PERF-4 各补一句 + §8 两条规则级砍除。流程留痕 = §9 v1.79 依据列（story-author 起草 → architect 可行性三件无红灯 → uiux-author 产增量片段、主线程合成完整母版 v10 并出正式图 13 张入 `docs/ui/V10/` → requirement-reviewer 五查两轮通过 → human 2026-12-14 看图终拍四条 → 终拍修订后再经两轮复审通过）；spec-anchor-check 绿（24 stories / 48 锚行 / 89 设计 id）。glossary 由主线程同批同步（小伴 / 星星 / 星星积分本 / 金币 / 账本分录 / 覆盖层改注，新增电子宠物与冬眠两词条）。设计简报 brief 升 v10 并加 §10；`docs/ui/UI-DESIGN-VERSIONS.md` 的 current 指针 = v10，终拍打回修订已并入 v10 行。盖章画面的最终构图由 human 授权主线程选定（原话「你可以从新设计那个页面」）"
  arch: "docs/architecture.md 本批落地（提交 `b4d8a826`，日期一字勘误另随合并提交）——§5.1.1 / §5.1.2 组件行（首页宠物表情与气泡、购买薄意图、front 确认环扩展、故事归档后加分、宠物摘要注入、QQ skill 拒绝话术）、§5.2 场景②④⑥与新增宠物购买链路、§5.3.3 部署序（依赖 261128 批固件先发布）、§5.4 宠物状态存积分状态文件与购买原子写、购买分录不可删除与重算豁免、§5.5.4 界面状态与提示槽位、§5.5.5 提示词纪律、§4 两条 NFR 映射、§6.5 幂等、§12 本批行；新增架构决策记录 ADR-023 并给 ADR-022 补 amend 注记（`docs/decisions/ADR.md` 纯追加）。流程 = `/arch-change` 主路径 Track B：architect 起草 v0.1 → architect-reviewer R1 BLOCK（五条）→ v0.2 / R2 GREEN → v0.3 / R3 GREEN → v0.4 按 human oq-12 裁定改正式设计 / R4 GREEN → v0.5 与需求条文对齐 / R5 GREEN → 主线程标 FROZEN → packet-bound 落地 50 条逐字编辑 → landing-fidelity-check ok → landing-verifier PASS（reviewedCommit b4d8a826）→ 前置升级闸 PASS（kind=gov）"
  contract: "docs/contracts/interface-contract.md 随批原子落地（提交 `b4d8a826`，19 条编辑）——§1.3⑥ `home` 帧可选键 `data.pet`（face 闭集 / bubble / act，状态帧不抢前台，演出帧排在空 data 首页帧之后）、§1.3⑨ `points_confirm` 加可选键 `item_name`（复用确认环，零新增 view）、故事正文帧加可选键表示本次是否确实加分、§1.3⑧ 账本帧加可选键 `delete_refused`、§1.4 新增 `buy_pet_item` 薄意图（网关决定类动作四→五）、§1.5 白名单基数维持 10 与 front 专属键、§1.6 提示词纪律（模型不产价格、不宣称已买到或已删除）、§四 `kidpal_points_confirm` 复用与 `kidpal_points_delete` 的购买分录拒绝段、两处变更记录段。四分类 = ACCOMPANIES_SPEC_CHANGE；机械凭据闸三件联立（FROZEN PROPOSAL + PASS verdict + manifest 覆盖）齐备，无人类签字门"
  imp: "workstream PROPOSAL FROZEN v0.2（human 2026-12-14 原话「同意」）→ portfolio-planner 拆 2 包并登记：W1 云端包 `delivery/taskpackages/261214-pet-k1a-cloud/`（PET-K1a，mergeOrder 81，`server/**`，high/full/proposal，UI L0）、W2 固件与资产包 `delivery/taskpackages/261214-pet-k1b-firmware/`（PET-K1b，mergeOrder 82，`firmware/**` + `tools/asset-pipeline/**`，high/full/proposal，UI L2 挂 `docs/ui/V10/` 13 帧）。两包 dependsOn 为空、可并行开发，合并顺序 W1→W2；W2 承接 workstream §5 的真机十条，其相位前置 = W1 已合并且云端已部署 live。workstream 侧 task_plan / roadmap / decision-coverage（D-1..D-15 全覆盖）/ progress 已建，共享 board 两包为 queued。里程碑 M10-electronic-pet 由主线程补登（portfolio-planner 写 `delivery/milestones/**` 被 scope 钩子正确拦截），`STATUS.md` 由 `delivery-status.mjs` 重建。剩余 = 门 1 review + human 过目切法 → 制品 commit 到专用 base ref → launch prep 与启动【2026-12-15 进度回写（主线程）】W1 云端包 261214-pet-k1a-cloud 开发循环已收口（提交 e305dfab，dev/pool-channel，未合并主干）：30 条冻结验收全绿、全量离线 620 passed / 0 failed、变异证据 20 条逐条实跑登记过闸、范围验证第 2 轮与最终第 3 轮全绿（factOk=true）、closeout 与 pod-closed 落账；中途两次验收夹具矛盾升级均闭环（builder 上报 → acceptance-author 修订窗口修复 → REVISION LOG 留痕）。待 human 确认后走 supervisor 合并门 → 本地合并 → 发布 PR；W2 依合并顺序 W1→W2 待 launch；真机十条归 W2 真机联合轮"
openQ:
  - id: oq-1-故事加分与短窗去重
    question: 故事加分会不会被语音记账的十分钟短窗去重吞掉（`server/gateway/points.py:75` 去重窗口 600 秒，`:568` 判重只看分值与归一化事由）？十分钟内存两篇故事，第二篇的加 1 分会被判为重复而不入账。
    ruling: 主线程就地裁定（有设计稿依据）：故事加分走专用入口，以故事 id 作幂等键，明文豁免短窗去重。依据 = 设计稿 §2.2 与 §4「讲几篇加几分」，以及 human 原话「讲一个故事 积分本就加1积分」。由架构批写入 ADR-023，由云端包实现。
    status: resolved
  - id: oq-2-冬眠睡觉样子与不做睡姿的冻结字面
    question: 冬眠的睡觉样子与 `docs/requirements.md:238`「不做小伴睡姿演出」、`:926` 已砍的「低电打盹」字面冲突，设计稿 §7 没有列出。
    ruling: 主线程就地裁定（有人工认可的设计为据）：`:238` 限定为「低电时不做」，`:926` 加注「冬眠的睡觉样子由宠物状态承载，不是本行复活」。依据 = human 看图认可的草图里有冬眠表情（原话「设计的不错」）。由需求面起草时落实。
    status: resolved
  - id: oq-3-饱但无聊时能否买牛奶或罐头
    question: 小伴吃饱但开心不足时，买牛奶或罐头算不算「已经饱了还要喂」而被拒绝？设计稿没有写到这种情形。
    ruling: human 2026-12-13 裁「可以」：小伴吃饱但开心不足时可以买牛奶或罐头。规则定为只要三项状态里有一项不满就能买；小鱼干只让吃饱回满，所以只在饿的时候才能买，牛奶和罐头还让开心回升，所以无聊时也可以买。
    status: resolved
  - id: oq-4-家长在QQ里说买宠物商品
    question: 家长在 QQ 里说「给小伴买罐头，扣 5 分」，会被普通扣分通道落账，但小伴的状态不会变。
    ruling: human 2026-12-13 裁「不用做这个功能」。主线程按字面执行：QQ 家长通道不为宠物商品做任何专门处理，家长那样说时仍按普通扣分规则落账，小伴状态不变，与设计稿 §8「QQ 家长通道不新增宠物命令」一致。
    status: resolved
  - id: oq-5-是否出正式页图并看图终拍
    question: 本批实质改版首页常驻区域，需求面是否照档 2 的完整流程出正式页图并由 human 看图终拍？
    ruling: human 2026-12-13 裁「同意」：照完整流程出正式页图，由 human 看图终拍。
    status: resolved
  - id: oq-6-是否新立Feature
    question: 宠物需求是新立一个 Feature（建议 F7「电子宠物」），还是挂在现有 Feature 下？
    ruling: human 2026-12-13 裁「同意」：新立 Feature F7「电子宠物」。
    status: resolved
  - id: oq-7-实现面档位确认
    question: architect 裁定实现面为 ③ 拆包、共 2 包（云端包与固件资产包，均为 high、full、proposal）。
    ruling: human 2026-12-13 裁「同意」，确认 ③ 拆包、共 2 包。
    status: resolved
  - id: oq-8-立项确认
    question: 四面范围与实现面档位待 human 做立项确认。
    ruling: human 2026-12-13 原话逐字「1.同意，2.可以，3.不用做这个功能，4.同意，5.同意」，立项确认完成，状态转为进行中。
    status: resolved
  - id: oq-9-可行性评估带出的八处口径
    question: 需求 v1.79 草稿完成后，architect 做了可行性评估：四条新 story 与被修改的验收标准全部可以做，没有红灯；同时指出八处需求没有写到或字面不一致的地方。
    ruling: 主线程就地裁定，由 story-author 修订需求时落实。① 升级或新设备第一次，小伴三项状态全满。② 首页还没收到小伴状态时显示开心表情、不带气泡（沿积分页数据未达的先例）。③ 盖章上的「积分 +1」只在这一次确实加了分时显示。④ 购买确认窗对齐 human 已认可的草图：不显示倒计时提示，键帽文字「买下」和「算了」。⑤ S-F7.1 AC4 改为「冬眠不影响语音问答、提醒等既有功能，只限制购买」。⑥ 三项状态都好时也显示气泡「我今天很开心！」（依据是 human 认可的草图）。⑦ 牛奶的「开心回升一档」定义为好无聊升为有点无聊、有点无聊升为满；洗澡后玩耍计数从头再数；拒绝的话术按商品分别写。⑧ 同一天两篇同名故事被覆盖时，按实际保存下来的故事计，一篇加 1 分；覆盖问题不在本批处理，另记技术债。依据 = 设计稿、human 认可的草图与现行先例。
    status: resolved
  - id: oq-10-留给架构批的三件技术事实
    question: 可行性评估另外确认了三件实现上的事实，架构方案需要采用。
    ruling: 主线程已转给架构起草的 architect。① 购买也要跳过短窗去重，否则孩子连买两次牛奶时第二笔会被吞掉。② 故事正文帧需要一个加法字段表示这一次是否确实加了分，它触及契约。③ 宠物状态送进语音会话要新增独立的摘要占位，对所有页面发起的会话都注入，成交后重新注入一次。
    status: resolved
  - id: oq-11-需求面评审过程
    question: 需求 v1.79 的起草、可行性、界面设计与审稿走了哪些轮次，结论是什么。
    ruling: 记账。story-author 起草后，architect 做可行性评估：没有红灯，指出八处缺口与不一致，已由 oq-9 与 oq-10 处置。界面设计由 uiux-author 产出增量片段，主线程以 v9 为基底并入，合成完整母版 v10（89 个画面标识，v9 的 78 个全部保留），声明面当前指针翻到 v10，正式图 13 张落在 `docs/ui/V10/`。requirement-reviewer 第一轮不通过，打回首页线框标注错位与一句过时的设计稿版本引用；story-author 修完后第二轮复核通过。词汇表由主线程同步。锚点机检全部通过。另有两处主线程定的小口径：「好无聊」的气泡文字是「好无聊，陪我玩嘛」；F7 商品表的表头去掉「初值」，与 human「固定价格」的原话一致。现在等待 human 看图终拍。
    status: resolved
  - id: oq-12-购买分录被删后宠物状态怎么办
    question: 孩子可以在详细账本里删除任意一条分录，删除后余额重算（S-F6.2 AC3、AC4），家长在 QQ 里也可以删。给小伴买东西后，如果孩子把这条购买分录删掉，积分会退回来，但小伴已经吃饱、变开心；这样孩子可以反复「买东西、再删分录」，不花积分把小伴养好。架构方案第一轮评审指出这一点。
    ruling: human 2026-12-14 回复「4.同意」，同意主线程的建议，裁定为甲：购买分录不允许删除。孩子对购买分录请求删除时不删除、账本不变、屏幕给出提示；家长在 QQ 里要求删除时用普通文字说明不能删；讲故事的自动加 1 分记录不受影响。由需求面写进 v1.79，架构方案随之对齐。
    status: resolved
  - id: oq-13-看图终拍
    question: 正式设计图 13 张出齐后，三处与原草图不同或新作的取舍需要 human 看图终拍：冬眠气泡的文字、购买确认窗的样式、盖章画面的小伴缩小并下移。
    ruling: human 2026-12-14 原话逐字「1.Zzz… 我在冬眠，买点吃的叫醒我，2.保留草图样式，3.你可以从新设计那个页面我觉得不好看，4.同意，」。① 冬眠气泡恢复两行提示「Zzz… 我在冬眠，买点吃的叫醒我」，设计母版与正式图已改。② 购买确认窗保留草图的样式，不改。③ 盖章画面重新设计，由界面设计角色出候选稿，主线程选定后并入设计母版并重新出图，再请 human 看。④ 见 oq-12。
    status: resolved
  - id: oq-14-需求版本号撞号
    question: 本批的需求版本记为 v1.78，但 main 上另一批 `261213-story-voice-cancel-removed`（撤录音态「讲错啦」语音取消）已于 2026-12-13 冻结为 v1.78，两批撞号。
    ruling: 主线程在合并 main 时就地裁定：本批改记为 v1.79，另一批的 v1.78 字样逐字保留。需求头部状态行 = `frozen · v1.79 · 2026-12-14`，§9 表首为本批的 v1.79 行、其下是另一批的 v1.78 行；§8 已砍清单两批的行都保留。架构头部冻结指针与 §12 记账行、契约变更记录段、词汇表、设计简报与设计稿版本声明、实现方案里的本批引用同步改 v1.79。FROZEN 的架构方案与评审记录不改原文，其中的 v1.78 一律读作 v1.79，勘误说明追加在落地摘要与核验结论里。语义零变化，属簿记勘误。
    status: resolved
status: in-flight
---

# spine · 电子宠物（首页小伴成为可以用星星积分照顾的宠物）

设计输入见 [261213-electronic-pet.design.md](261213-electronic-pet.design.md)。本文件是路由记录，不设冻结；各面的冻结事实记在上面的 anchors 里。

## 查重（2026-12-13）

`delivery/intake/`、`delivery/workstreams/`、`delivery/taskpackages/` 与 `docs/debt/` 四个域里没有宠物主题的在途件或未结条目。最相近的是 261128 那一批积分变更，它是本变更的现状基线，不是重复件。
