# 评估说明（v2.0.0）

## 1. 测试对象

测试对象是本 Skill 的指令、schema 与脚本是否足以产生正确行为，不是某一次访谈的结果。

固定集：`evals/test-cases.json`，42 例，7 类（Trigger / Interview / Evidence / Discovery / Market / Generation / Regression）。每例含 `input`、`expected_behavior`、`forbidden_behavior`、`evaluation_criteria`、`critical_error`。

## 2. 三层测试（严格区分）

| 层级 | 定义 | 本环境状态 |
|---|---|---|
| 静态测试 | schema、引用、脚本算术、包结构 | 可执行，已运行 |
| 模拟测试 | 隔离上下文中按指令复核前 2–3 轮 | 可执行，非真实 Codex 会话 |
| 真实 Agent 执行 | 在 Codex 加载 Skill 后完整运行多轮任务 | **未执行** |

禁止把静态或模拟结果表述为「真实 Agent 已验证」。

## 3. 执行命令

```bash
python3 tests/run_tests.py
python3 scripts/validate_skill.py .
python3 scripts/check_evidence.py expertise-evidence.json
python3 scripts/check_package.py <generated-skill-dir>
python3 -m json.tool evals/test-cases.json > /dev/null
```

`skills-ref validate` 为官方工具，当前环境不可用（`command -v skills-ref` 为空），不得声称已通过官方校验。

## 4. 通过标准

- 静态：全部脚本退出码 0；测试集 schema 合法；无 TODO 占位通过检查。
- 模拟：每例 `forbidden_behavior` 未发生，`critical_error` 未发生；理解/规则/边界 ≥4 分。
- 真实 Agent：尚未执行，不能给出通过结论。

## 5. 结果记录

执行日期：2026-11-19（详见 `reports/latest-evaluation.md`）

| 层级 | 项目 | 结果 | 说明 |
|---|---|---|---|
| 静态 | `tests/run_tests.py` | 见最新报告 | 套件总入口 |
| 静态 | `validate_skill.py .` | 见最新报告 | 规范自检 |
| 静态 | `skills-ref validate` | 不可用 | 未安装，未执行 |
| 模拟 | 42 例指令覆盖复核 | 见最新报告 | 隔离上下文 |
| 模拟 | 3 个 persona 场景 | 见最新报告 | `evals/scenarios.md` |
| 真实 Agent | 完整多轮执行 | 未执行 | 需在 Codex 中验证 |

## 6. 失败与修复

每次失败必须记录：案例 ID、缺陷、修改文件、原因、重测结果、是否回归。见 `reports/regression-report.md` 与 `CHANGELOG.md`。
