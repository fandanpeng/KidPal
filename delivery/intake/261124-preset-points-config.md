---
changeId: 261124-preset-points-config
sources:
  humanVerbatim:
    - "1.把积分本种现在的所有测试积分删除掉，2. 加初始积分40分，3.谁知100积分 游乐场，"
    - "游乐场40分这个不对，把他取消掉，"
    - "这些预制的奖项分支后面可以改，不能像这次还要走需求变更，我们本来就把它做成可配置了呀"
    - "就是那几个要预出的图片，我们把它预制了，它的分支应该是可配置的呀"
  refs:
    - requirements v1.72 §9 版本行（本批需求面定稿载体，落稿后回填）
    - S-F6.5 奖励场景与激活目标配置 / S-F6.4 QQ 家长记账与更正
    - server/gateway/points.py PRESET_TARGETS / DEFAULT_TARGET（现状 = 冻结常量，缺口 = 预置分值不可配）
    - delivery/taskpackages/261104-k3-qq-points-channel / 261104-k4-reward-goal-config（现目标配置实现基线）
faceMap:
  requirements: 动（档 1，human 2026-11-24 裁轻流程）——S-F6.5 AC1 预置默认值改 巧克力20/看电影30/游乐场100（默认激活）/礼物50 + 新增 AC5 预置分值可配置（仅分值、5–200、不产分录不改余额、激活目标改值后进度线与兑换门槛联动）；S-F6.4 新增 AC6 改预置分值（一次性可判、越界报错）；S-F6.1/6.2/6.3 数值示例同步 100 分制；§9 v1.72。未派 architect 可行性（human 明确档 1）。
  architecture: 动——§5.3.2 镜像句同批已改；深层设计（预置项从实现内常量改为可配存储/出厂种子、state 模型与 /opt/kidpal/points/state.json 迁移、CLI 子命令、§5.2 场景⑥E 行为句）归 /arch-change。
  contract: 待判——interface-contract.md §1.3⑦⑧ 示例载荷仍为 40（形状不约束分值）；是否需新增字段/命令由 /arch-change 的 architect-reviewer 四分类裁定。
  implementation: 动——points.py 预置常量与 DEFAULT_TARGET 改为出厂种子 + 可配覆盖；新增改预置分值的 CLI/QQ 命令；旧 state 迁移；冻结验收测试联动；上线后删除当前自定义「游乐场 100 分」并切回预置 preset-playground。分档待 /triage-change。
  governance: 不动。
facePlan:
  - 顺序1 需求面（本会话内联）：/requirement-change 档 1——story-author 两轮盘上起草（40→100 + 预置分值可配置）→ requirement-reviewer 四查 → 主线程翻 frozen v1.72 + §9 版本行。
  - 顺序2 架构+契约面：/arch-change——architect 起草（state 模型、CLI、迁移、契约触点）→ architect-reviewer 四查/四分类 → FROZEN → packet-bound 落地。
  - 顺序3 实现面：/triage-change 五档分流 → /build-feature；上线核对 = 预置游乐场 100 生效、删除自定义重复项并切回预置、设备端进度线与兑换门槛联动。
anchors:
  req: "requirements.md §9 版本行 v1.72（2026-11-24 frozen，§9 行在位）——S-F6.5 AC1 预置四项 巧克力20/看电影30/游乐场100（出厂默认激活）/礼物50 + 新增 AC5 预置分值可配置（仅分值 5–200、名称/场景美术/数量固定不可删、改值不产分录不改余额、激活目标改值后进度线与兑换门槛联动）；S-F6.4 新增 AC6 改预置分值（一次性可判、越界报错）+ AC5 事件枚举与补充规则；S-F6.1/6.2/6.3 数值示例同步 100 分制；architecture §5.4 镜像句 + §5.5.2 资产登记同批；流程留痕 = §9 v1.72 行依据列（story-author 两轮 + requirement-reviewer 四查 R1 闭合 + 靶向复核 PASS；未派 architect 可行性 = human 档 1 裁定）；spec-anchor-check 绿"
  arch: "architecture.md §12 changeId 行 `261125-arch-review-preset-points-config`（2026-11-26 landed，提交 ec195ec5 / tree 31845120）——§5.1.2 读侧合并单源 / §5.2 场景⑥E 改预置分值行为 / §5.3.3 运维条（出厂种子换代 + 线上收口三步）/ §5.4 数据行与尾段（出厂种子 + state 稀疏覆盖、合并点唯一在 points.py）/ §5.5.2 资产登记 / 头部定名行 v1.72 指针；ADR-020 = docs/decisions/ADR.md；制品 = delivery/review/261125-arch-review-preset-points-config/（FROZEN v1.2 PROPOSAL + architect-reviewer R1 GREEN / R2 PASS + architect-landing-summary + landing-edits.json + landing-verdict 待出）；主路径 Track B，packet-bound"
  contract: "ACCOMPANIES_SPEC_CHANGE——contract §1.3⑦⑧/§1.4 示例载荷 40→100（-100 / 123→23 自洽）+ 消费方禁硬编目标分值约束 + §1.3 末契约变更记录；wire 形状零改动；同批随架构原子落，提交 ec195ec5；review id 261125-arch-review-preset-points-config"
  imp: （待回填：/triage-change 分档与 taskpackage id；实现面清单见 PROPOSAL §3.3）
openQ:
  - id: q1-可配范围
    question: 预置四项开放到什么程度可配？
    ruling: human 2026-11-24 裁「只改分值」——名称、场景美术、数量固定；预置仍不可删。
    status: resolved
  - id: q2-出厂默认
    question: 新设备出厂默认游乐场多少分？
    ruling: human 2026-11-24 裁「游乐场默认改 100」——预置四项默认 20/30/100/50。
    status: resolved
  - id: q3-档位
    question: 预置可配置使范围跨 S-F6.4/S-F6.5 并牵动架构实质变更，是否升档 2？
    ruling: human 2026-11-24 裁「仍按档 1 轻流程」——不派 architect 可行性；架构深层设计另走 /arch-change，§9 依据列如实记录。
    status: resolved
  - id: q4-设计稿
    question: 设计稿 40 分示例是否本批同步？
    ruling: human 2026-11-24 裁「设计稿暂不动」；运行时可配后进度线随目标伸缩，留待设计稿迭代同步。
    status: resolved
  - id: q5-线上临时状态
    question: 当前线上自定义「游乐场 100 分」如何收口？
    ruling: 实现上线并确认预置游乐场为 100 后，删除该自定义项并把激活目标切回 preset-playground；在此之前保留以维持设备端 100 分目标。
    status: resolved
status: in-flight
---