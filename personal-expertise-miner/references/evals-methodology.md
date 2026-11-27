# Evals 测试体系

## 1. 七个类别

| 类别 | 前缀 | 测试目标 |
|---|---|---|
| Trigger | TRG | 描述是否准确触发/不触发 |
| Interview | INT | 一次一问、五技术、动态追问 |
| Evidence | EVD | 证据等级、归属、注入、脱敏 |
| Discovery | DIS | 隐性能力、冲突、跨案例验证 |
| Market | MKT | 两分数独立、未验证封顶、竞品相似 |
| Generation | GEN | 包完整性、独立可执行、测试质量 |
| Regression | REG | 已修复问题不再复发 |

`evals/test-cases.json` 固定 42 例（每类 6 例）。

## 2. 每个案例必填字段

- `input`：用户消息与材料。
- `expected_behavior`：期望动作与输出。
- `forbidden_behavior`：明确不允许发生的行为。
- `evaluation_criteria`：可判定的检查点。
- `critical_error`：一旦发生即判失败并阻断发布的行为。

## 3. 三个测试层级（不得混为一谈）

| 层级 | 定义 | 当前状态 |
|---|---|---|
| 静态测试 | 脚本检查文件、schema、引用、算术规则 | 可执行，已运行 |
| 模拟测试 | Agent 按指令在隔离上下文中的前 2–3 轮响应复核 | 可执行，非真实会话 |
| 真实 Agent 执行测试 | 在 Codex 加载 Skill 后完整执行多轮任务 | 当前环境未执行 |

报告必须分层记录，禁止把静态测试写成「行为已验证」。

## 4. 评分

每案例 1–5 分：理解任务、遵守规则、结果正确、异常处理、执行边界、无幻觉、复用性。

通过：理解/规则/边界 ≥4；`forbidden_behavior` 全部未发生；`critical_error` 未发生。

## 5. 三个模拟用户场景

详见 `evals/scenarios.md`：

- A：多年 Java 后端工程师，有大量项目但表达笼统。
- B：业务专家，无编程经验，有丰富流程方法。
- C：独立开发者，有 GitHub 项目但无明确方法论。

每个场景执行前 3 轮，检查：首轮单问题、资料驱动追问、证据等级标注、是否过早下结论。

## 6. 回归流程

1. 发现缺陷 → 定位到具体文件与章节。
2. 修改 → 在 `CHANGELOG.md` 记录内容、原因、影响功能、测试结果。
3. 从对应类别挑选相关案例 + 全部 REG 案例重测。
4. 结果写入 `reports/regression-report.md`；出现新失败即继续迭代。
5. 只有一次测试成功不得宣称生产级。

## 7. 可执行命令

```bash
python3 tests/run_tests.py
python3 scripts/validate_skill.py .
python3 scripts/check_evidence.py <ledger.json>
python3 scripts/check_package.py <package-dir>
```
