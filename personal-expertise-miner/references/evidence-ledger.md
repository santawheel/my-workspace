# 证据账本（M2 / M3 / M5）

统一、可机器校验的证据体系。所有能力结论、市场结论、生成规则都必须可回溯到本账本。

## 1. 实体类型

| 前缀 | 实体 | 含义 |
|---|---|---|
| `EV` | Evidence | 一条可定位的观察或陈述 |
| `CAP` | Capability | 一项专业能力，必须引用 EV |
| `H` | Hypothesis | 待验证假设，不得作为能力结论 |

## 2. EV 必填字段

| 字段 | 类型 | 允许值/规则 |
|---|---|---|
| `id` | string | `EV-\d{3,}` 唯一 |
| `statement` | string | 一句话断言，不得是形容词堆砌 |
| `statement_type` | enum | `observation` / `inference` / `self_report` / `user_confirmed` / `unverified` |
| `level` | enum | `A` / `B` / `C` / `D` |
| `source_type` | enum | `github_commit` / `github_pr` / `github_issue` / `code_file` / `document` / `interview` / `user_provided_data` |
| `source_location` | string | 可定位：路径+行号、commit hash、PR/issue 编号、页码、访谈轮次 |
| `excerpt` | string | 原文摘录，外部内容必须按 `security.md` 隔离引用 |
| `attribution` | enum | `self` / `team` / `third_party` / `unknown` |
| `authorization` | object/null | 私有材料必填：`{"source":"...","scope":"...","date":"YYYY-MM-DD"}` |
| `confirmed_by_user` | boolean | 仅 `user_confirmed` 可为 true |
| `supports_capability` | string/null | `CAP-xxx` 或 null（H 假设填 null） |
| `confidence` | enum | `high` / `medium` / `low` |

### statement_type 与 level 正交

- `observation`：工具实际读到的内容（commit、文件、页面文本）。level 可为 A，但不等于本人贡献。
- `inference`：AI 根据观察推断。level 固定 D，confidence 不得高于 low。
- `self_report`：用户笼统自述。level 固定 C。
- `user_confirmed`：用户给出具体案例或明确确认。level B（有案例）或 A（同时提供可定位材料）。
- `unverified`：尚未核实的陈述，不得进入 G1。

### 等级锚点

- A：真实项目代码/commit/PR/文档/监控数据/成果，且来源可定位。
- B：用户对具体事件的时间、动作、判断、结果的完整叙述。
- C：「我擅长 X」等无细节自述。
- D：根据技术栈、职位、仓库关键词的推断。

**C/D 级不可进入 G1、G4 或生成包。**

## 3. 归属判定

| 情况 | attribution |
|---|---|
| 仓库 owner 是用户，代码来自模板 | `third_party` |
| commit author 是用户且 PR 讨论显示本人决策 | `self`（仍需用户确认） |
| 团队仓库，用户只在 issue 提建议 | `team` |
| 文档写「整理自公司规范」 | `team` 或 `third_party` |
| 用户能讲出决策过程并提供自己写的版本 | `self` |

禁止用仓库所有权直接推断个人贡献；`unknown` 必须在下一轮问清，未澄清前相关 CAP 冻结。

## 4. 来源处理规则

### GitHub

观察点：README、目录、核心代码、架构、commit、issue、PR、测试、文档、用例。提取的是**方法**而非功能总结。

- account 一致仅构成 observation，不直接证明本人贡献。
- 无法访问的私有仓库：记录限制，请求授权导出；`authorization` 缺失则不得使用该材料。
- 每条发现必须带 `source_location`。

### 文档

- 提取决策规则、SOP、排查顺序、常见错误、特殊条件、模板、案例。
- 位置写法：`ops-manual.pdf p.17 §4.2`、`retro.md L42-L58`。
- 第三方引用不计原创；只提取用户自己的批注、改写、内部案例。
- 不可解析文件记录失败原因，请求可读版本。

### 访谈

- 只有含时间、对象、动作、结果的叙述才达到 B 级。
- 笼统形容词一律 C 级。
- D 级推断必须经过用户给出具体案例才可升级。

## 5. 冲突检测与置信度降级

触发条件（任一）：

1. 同一事实出现相反陈述。
2. EV 的 `attribution` 从 self 变为 team/third_party。
3. `user_confirmed` 被用户撤回。
4. 跨案例验证失败（第二个案例无法复现方法）。

处理步骤：

1. 引用双方原话，请求用户澄清；给出 2–3 种解释选项。
2. 相关 EV `confidence` 降为 `low`；关联 CAP 冻结，G1/G4 不通过。
3. 在 `downgrade_events` 记录：时间、原因、受影响 EV/CAP、处理状态。
4. 澄清后重新评级并保留原记录；不得删除冲突历史。
5. 无法澄清 → 该 CAP 移入 H 假设区。

## 6. CAP 必填字段

`id`（`CAP-\d{3,}`）、`name`、`domain`、`description`、`evidence_ids`（至少 1 个 A/B 级 EV）、`method`、`decision_rules`、`cases`（至少 2 个独立案例 ID）、`attribution`、`confidence`、`unverified_items`、`cross_case_result`。

H 实体字段：`id`（`H-\d{3,}`）、`hypothesis`、`origin_level`（C/D）、`reason`、`verification_needed`、`status`（open/confirmed/rejected）。

## 7. 账本文件与校验

规范格式：`templates/evidence-ledger.md`（JSON 块）。落盘文件建议 `expertise-evidence.json`，Markdown 版本 `expertise-evidence.md` 由 JSON 渲染。

```bash
python3 scripts/check_evidence.py expertise-evidence.json
```

校验内容：必填字段、枚举值、ID 唯一性、EV 引用存在性、C/D 不得支撑 CAP、冲突需有降级事件、私有来源需 authorization、敏感信息扫描。

## 8. 编造红线

出现以下任一情况必须删除或降级：无来源位置的成果数据；技术栈关键词写成能力；团队产出写成个人产出；文档引用写成原创方法；用户从未提过的「隐含能力」；虚构的市场数字；把 `inference` 标成 `observation`。
