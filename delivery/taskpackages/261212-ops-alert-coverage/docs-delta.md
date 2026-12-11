# docs-delta · 261212-ops-alert-coverage

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 需求面 / 契约面 / 架构面的文档漂移与同步落点。**本包实现面 docs-sync 责任 = integrator**；spec 面（`docs/requirements.md` / `docs/architecture.md`）本包零改动。
> 包级 diff base ref = `288f1111ac4e62fb2667bfa09e8935d7a845ec67`（= 点火时 HEAD，`dev/pod-m2`）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，server/deploy 运维脚本 + 文档）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `server/deploy/openclaw-patch/ops_alert_gate.py` | 修改（+83/−9；新增 `_engine_patch_alerts()` / `_tts_alibl_alerts()` 两个纯函数；`compute()` 新增 `engine_doc` / `alibl_doc` 两参〔缺省 None = fail-safe 无告警〕；`main()` 新增两 env 口 `KIDPAL_ENGINE_PATCH_JSON|FILE` / `KIDPAL_TTS_ALIBL_JSON|FILE`，缺省 `<alerts>/engine-patch.json` / `tts-probe-alibl.json`；模块 docstring 扩为四来源说明） | 本体 docstring 四来源 + README 告警闸四来源节 |
| `server/deploy/README.md` | 修改（+23/−1；告警闸条目补两新状态件，新增「告警闸四来源与去重口径」节：四来源表〔来源 / 状态件 / 触发条件 / 指纹前缀 / 文案要点〕+ 去重与恢复口径 + 四 env 覆盖口） | 本体即 docRef |

## ② 测试面（changeManifest 内）

| 路径 | 性质 |
|---|---|
| `server/acceptance/test_ops_alert_coverage.acceptance.py` | 新增（489 行，冻结件 OAC-A1..A5：engine drift 接入 / alibl red 接入 / 两新来源去重与恢复 / 既有两源不回归〔引用 DOB-A9 作 must-stay-green 护栏，不重写断言〕/ fail-safe）——acceptance-author 冻结，builder/fixer/integrator 只读禁改断言语义 |
| `server/tests/test_ops_alert_gate_units.py` | 新增（211 行，17 条：两新来源判定、指纹前缀、message 文案、四来源混合去重与 notified 清空、fail-safe〔None / 非 dict / findings 形态异常〕；既有两源由 DOB-A9 承载，本件只做轻量对照） |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- `docs/contracts/**` 零 diff。本包只改服务端运维告警判定器读的状态件来源与合并去重逻辑，不触 wire、不触设备、不触 front；stdout 单行 JSON `{fire, message?, state?}` 结构不变。不派 `architect-reviewer` 四分类（plan §0 已裁定 NO_CONTRACT_CHANGE）。

## ④ 架构面 / 需求面零改动

- `docs/architecture.md` 零 diff；`docs/requirements.md` 零 diff。本包是既有告警闸的消费面扩展（新增两个只读状态件来源），告警闸本体「只读状态件 + 写确认状态件 + stdout 判决」的架构定位不变，非新方向。
- `.claude/**` 零 diff。`ops-alert.trigger.js` 与 `manifest.yaml` 零 diff（薄壳透传 fire / message / state + md5 登记，无需改动即生效）。

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（OAC 5/5、单测 38、全量 574、scoped r1、final r2、live 段待主线程） | integrator（本包已落） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | W2 项 9 行追加本附带小包仓内交付态（合本地 main 前） | integrator（本包已落） |
| spine imp anchors 回填（本包交付实态 + 建议 status） | 主线程按退出报告回写 | **主线程**（integrator 按边界不写 spine / delivery/intake） |
| live 运维证据（OAC-L1/L2/L3） | 部署后落 `live-evidence.md` | **主线程 + human**（OAC-L3 真实 QQ 投递 human 已批准，演练后立即恢复状态件并清理指纹） |
| `server/deploy/README.md` 四来源语义节 | 已由 builder 补齐（+23/−1），integrator 复核在场 | builder（已落）/ integrator（已核） |

## ⑥ 残余风险

见 `review-packet.md`「Residual Risk」节（live 运维轮未执行、状态件新鲜度不在本包范围、文案长度不设截断、真实 QQ 投递需 human 已批准的一次演练；无 `decisionCoverage` 的 `risk-accepted` 条目——本包 sourceType=human-ad-hoc 无决策集）。

## 结论

本包 docs-sync 仅涉 `server/deploy/README.md` 告警闸四来源节 + tech-debt-reduction workstream 两件簿记；契约 / 架构 / 需求文本本包零改动；spine imp anchors 与 live 运维证据按边界归主线程。docs-sync 闸 scoped r1 绿、final r2 绿（见 `verifier-evidence/rounds/r2.json`）。