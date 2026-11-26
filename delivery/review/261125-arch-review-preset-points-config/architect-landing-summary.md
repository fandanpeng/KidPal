# architect-landing-summary · 261125-arch-review-preset-points-config

packet-id：FROZEN PROPOSAL §2 改法集（T1–T7，含 T6 契约包三节）+ §5 验证集 · 评审轮次 R1 GREEN（主路径 / 契约 ACCOMPANIES_SPEC_CHANGE / spike 无新机制）+ R2 靶向复核 PASS · change-id `261125-arch-review-preset-points-config`

## 1. 落地点 ↔ 改法对应

| 改法（FROZEN §2） | 落地文件 | 结果 |
|---|---|---|
| T1 · 预置分值改为「代码内出厂种子 + state 内稀疏覆盖」 | `docs/architecture.md` §5.4 | 数据行、逻辑事实句与不变量句已落；合并点唯一在 points.py、覆盖缺席即种子、改值零分录只 bump revision |
| T2 · points.py 组件行补读侧合并单源 | `docs/architecture.md` §5.1.2 | 组件行尾句已落（front / QQ skill / 板侧问答不得各自硬编预置默认分值） |
| T3 · 场景⑥E 补「改预置分值」运行行为 | `docs/architecture.md` §5.2 | 只认 id、只接受预置 id、5–200 同尺、零分录不改余额、同族 command_id 幂等、同值 no-op |
| T4 · 运维面登记出厂种子换代与线上收口三步 | `docs/architecture.md` §5.3.3 | 新条已追加为第七条第（additive 可选键、不跑迁移）+ 线上收口三步与证据形态 |
| T5 · 新增 ADR-020 | `docs/decisions/ADR.md` | 文件尾 append，既有 19 条零改（numstat 8 增 / 0 删）；ADR-020 五小节各 1、ADR-021 零命中 |
| T6 · 契约示例载荷换代 + 消费方禁硬编约束 | `docs/contracts/interface-contract.md` §1.3⑦⑧ / §1.4 | `target.points` 40→100、`recent`/`items` 示例 `-100 / 123→23` 自洽、§1.4 `redeem_points` 示例 100、§1.3 末契约变更记录已追加；wire 形状零改动 |
| T7 · 头部 frozen 指针刷新与 §12 定稿记账 | `docs/architecture.md` 头部与 §12 | 头部定名行改 `v1.72 frozen / 2026-11-24`；§12 表首插入本批行（changeId + 改动面 + ADR-020 依据） |

## 2. 验证证据

- **§5 第 1 项 preflight**：`landing-fidelity-check.mjs --preflight` → `ok:true`、`anchorCount:3`、`anchorUnion` 三件、`findings:[]`、`advisories:[]`。
- **§5 第 2 项 cite-check draft**：`--phase draft` → `ok:true`、`checkedCount:13`、`missing:[]`、`unverified:[]`（落地前实跑）。
- **§5 第 3 项 assemble-edits**：`landing-edits.json` → `ok:true`，16 条 oldStr 各恰命中 1 次；三件 after sha256 = `47c6ed1d…ca48` / `1b63ed7a…4edd` / `395f822a…4793`。
- **§5 第 4 项 spec-anchor**：`ok:true`、`designIdCount=78`、`archSectionCount=48`、`storyCount=20`、`anchorLines=44`、`errors:[]`（落地前后同值）。
- **§5 第 5 项需求面零触**：`git hash-object docs/requirements.md` = `2e285aeb…50a4`（基线 B，落地前后同值）。
- **§5 第 6 项架构正反配对**（落地后 canonical 实跑）：正向 `预置分值覆盖`=4 / `ADR-020`=4 / `合并点唯一在 points.py`=1 / `只接受预置目标 id`=1 / `代码内出厂种子 + state 内稀疏覆盖`=1 / changeId=2 / v1.72 镜像句=1；负向三项=0；头部 `v1.71`=0；白名单 `v1.71 frozen`=1（唯一合法残留 = §12 的 261103 历史行）。
- **§5 第 7 项契约正反配对**（落地后 canonical 实跑）：旧值命中 0；`"points": 100,`=1 / `"delta": -100,`=2 / `"balance_before": 123,`=2 / `"balance_after": 23`=2 / `points":100}`=1 / 本批变更记录=1。
- **§5 第 8 项 ADR append 形态**：`git diff --numstat -- docs/decisions/ADR.md` = 8 增 / 0 删；`^## ADR-020 ·`=1、`^## ADR-`=20、`^## ADR-021`=0；五小节各 1。
- **§5 第 10 项契约 JSON 严格解析**（落地后 canonical 实跑）：12 个 json 围栏；`points_home` `target.points=100`、`recent[0].delta=-100`、`123−100=23` 自洽；`points_ledger` `delta=-100`、自洽；解析失败集合仍恰为第 1、2 块。
- **§5 第 11 项契约 lint 与需求哈希**：`contract-lint` `ok:true`，warnings 仍为基线 E 同一条既有 warning；需求哈希仍 = 基线 B。

## 3. 诚实注记

- **cite-check `--phase landing` 的两条 missing 是刻意排除的非 manifest 块**：`ok:false`、`checkedCount=18`，其中 16 个「替换后 / 追加」落地块全部命中；两条 `missing` = 第 80 行 `server/gateway/points.py:72-77` 现状证据块与第 115 行 `preset_points` 状态形状示意块。两者按 PROPOSAL §5 第 2 项刻意不进 manifest、不参与 cite 对账（前者是实现面证据引用、后者是交实现面的示意）；脚本在 landing 相位把无 cue 块归类为 result 并计入 missing，与 draft 相位的 notChecked 归类不同。**无真实落地块缺失**，交付 landing-verifier 独立复核。
- **同批携带 requirements v1.72 的两处架构镜像未提交改动**：`docs/architecture.md` §5.4 数据行与 §5.5.2 `sc-wheel（游乐场 100）` 属需求面 v1.72 批，本批装配按工作树现文（基线 H）取锚并同批落地；requirements.md 本身零改动（哈希 = 基线 B）。
- **工作树另有三件与本批无关的固件改动**（`firmware/main/application.cc`、`waveshare-s3-rlcd-4.2.cc`、`kidpal_render_node.cc`），非本批产出，不入本批提交；post-commit 范围核验以本批 base 到 HEAD 的已提交 diff 为基准。
- **F3（5–200 重复）明确不改**；**OQ-2 恢复出厂默认**本批不做（§6 留根）；**OQ-1 自定义改值**挂 `REQ-261126-custom-target-points-edit`；**OQ-3 覆盖语义**挂 `TECH-261126-preset-override-seed-equal-semantics`，本批按「保留显式覆盖」实施并保持同值 no-op。
- **下游实现未落**：§5 第 14–18 项是实现契约 validationPlan，交 `/triage-change` + dev-loop，不构成本文档批绿灯；线上收口（切回 `preset-playground`、删自定义「游乐场 100」）在实现上线后执行。

```landing-manifest
docs/architecture.md
docs/decisions/ADR.md
docs/contracts/interface-contract.md
```