# deploy-evidence · 261128-pfd-cloud-deduct（W1）

## §1 PDC-E1 部署面对账（**采集于任何仓内 prompt 编辑之前**）

- 采集时间：2026-12-02T01:30Z（CST 09:30）｜采集时 HEAD：`763890e4`（仓内 prompt 与 live 均为 261124 收口后的形态，**本包尚未编辑任何 prompt**）
- 命令（仓内）：`tr -d '\r' < <file> | md5sum`（行尾归一）
- 命令（live）：`python c:/tmp/ssh_helper.py "tr -d '\r' < <dst> | md5sum"`（经 `kidpal-ecs-gateway` 登记通路 ssh_helper）

| # | 仓内 src | live dst | 仓内 md5 | live md5 | 一致 |
|---|---|---|---|---|---|
| 1 | `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` | `/root/.openclaw/workspace-kidpal/AGENTS.md` | `9f284ca917ba9074d6cd3a1fe03aed9f` | `9f284ca917ba9074d6cd3a1fe03aed9f` | ✅ |
| 2 | `server/deploy/openclaw-skills/workspace-main/AGENTS.md` | `/root/.openclaw/workspace/AGENTS.md` | `74493c1e2638d5c09b639f19c92f81a8` | `74493c1e2638d5c09b639f19c92f81a8` | ✅ |
| 3 | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` | `/root/.openclaw/workspace/skills/kidpal-points-write/SKILL.md` | `3c7cd6f842462b303ffc8a9e77112e39` | `3c7cd6f842462b303ffc8a9e77112e39` | ✅ |
| 4 | `server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md` | `/root/.openclaw/workspace-kidpal/skills/kidpal-points-answer/SKILL.md` | `2cf4cb132db1e43efc6174cb3769be90` | `2cf4cb132db1e43efc6174cb3769be90` | ✅ |

`manifest.yaml` 自身是核验清单、不部署，按 plan 口径只做仓内一致性核验（见 §4），不做 md5 比对。

### 结论（二择一）

**(b) 镜像一致 = 模型遵循度不足 → 强化措辞、由真机轮判定。** 不是部署漂移——四份 live 文件与仓内逐字节一致（行尾归一后 md5 全等），故缺陷2（模型预宣结果 / 通道口径错话）的根因不在部署面；本包的 prompt 语义换向 + 禁令句强化是正解，改后需按 manifest 全量重新部署并复核 md5。

### live 实读摘录（对账靶心，逐字）

`/root/.openclaw/workspace-kidpal/AGENTS.md` 积分节（`:66` 一带）：

```
- **兑换**：孩子说出一句完整的兑换句（例如「我要兑换游乐场」）→ display 下发薄意图 `{"view":"control","data":{"action":"redeem_points","points":100}}`；`points` 必须等于当前激活目标的分值，你不提供目标 id、不提供负分录——目标名与负向分录由网关执行器生成。
```

同节 `:68` 一带禁令句（现有版本，缺「不得代替设备宣布确认结果」半句）：

```
你也**不宣称已记账 / 已兑换成功**，只按网关推来的真实结果说话。
```

`/root/.openclaw/workspace-kidpal/skills/kidpal-points-answer/SKILL.md` `:32` / `:43` 一带：

```
     - 「能不能兑换 XX」→ 只报「够 / 不够 + 差多少分」，例如「还差 20 分，攒够就能换」。**不执行兑换、不报成功**；兑换由孩子按板子上的兑换键、网关执行器落账。
...
- 兑换类问题只有「够 / 不够 + 差多少」，没有任何写动作、没有「已经换好了」式宣称。
```

`/root/.openclaw/workspace/skills/kidpal-points-write/SKILL.md` 子命令表 `:36` 一带：

```
| `redeem` | `redeem --points 100 --command-id <ID>` | `entry_id` `delta=-100` `balance` `reason`（= 兑换目标名） `revision` |
```

（以上三条与仓内当前文本一致，即缺陷2 的 prompt 根因在**措辞与判据边界**，不在部署。）

## §2 待收口证据（实现后补）

- prompt 五面改动后的 `grep -rn "redeem" server/deploy/` = 0 输出 + 补盲轴 `grep -rnP '兑(?!换|现)' server/deploy/` = 0。
- `manifest.yaml:240` note 与实际 `_CLI_COMMANDS` 表一致（仓内一致性核验）。
- live 部署窗口：`points.py` + 五份声明面全量 md5 复核（部署动作归主线程/发布通道，Pod 不部署）。

## §3 说明

- 本证据的采集时点严格早于任何仓内 prompt 编辑（HEAD `763890e4` 的 prompt 文件与 main 一致，未含本包改动）。
- 第 5 面 `workspace-main/AGENTS.md` 是 1g 按 PROPOSAL §3.4 逃生门第 6 条扩单加入的（原不在四面清单），其 live 对应件同样一致。