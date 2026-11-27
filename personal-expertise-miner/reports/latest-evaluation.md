# 最新评估报告 — personal-expertise-miner v2.0.0

- 日期：2026-11-19
- 评估对象：v2.0.0 全量文件
- 原则：静态测试、模拟测试、真实 Agent 执行测试分层记录，不得混用结论

## 1. 静态与功能测试（已执行）

入口：`python3 tests/run_tests.py`

| 编号 | 检查项 | 结果 |
|---|---|---|
| 1 | `validate_skill.py` 自检本 Skill | PASS — 0 errors, 0 warnings |
| 2 | `validate_skill.py` 拒绝空目录 | PASS |
| 3 | 打分：双达标 → PUBLISH_READY（exp 88 / mkt 85） | PASS |
| 4 | 打分：市场未验证 → 封顶 60 / PROTOTYPE_ONLY | PASS |
| 5 | 打分：C/D 证据 → BLOCKED（否决优先） | PASS |
| 6 | 打分：专业不足 → HOLD | PASS |
| 7 | 证据校验：合法账本通过 | PASS |
| 8 | 证据校验：CAP 引用 C 级证据被拒 | PASS |
| 9 | 证据校验：API Key 被检出 | PASS |
| 10 | 证据校验：未解决冲突必须降级 | PASS |
| 11 | 骨架生成器执行成功 | PASS |
| 12 | 骨架包被 `check_package.py` 拒绝（TODO 防护） | PASS |
| 13 | 完整包通过 `check_package.py` | PASS — 0 errors |
| 14 | 完整包通过 `validate_skill.py` | PASS |
| 15 | 测试集 42 例 / 7 类 / 必填字段完整 | PASS |
| 16 | 无指向已删除参考文件的链接 | PASS |
| 17–21 | 5 个脚本语法编译 | PASS |

**总计 21/21 通过。**

其他静态检查：

- `python3 -m json.tool evals/test-cases.json`：PASS
- `python3 scripts/validate_skill.py .`：PASS，frontmatter 268 字符，SKILL.md 144 行（低于 500 行建议上限）
- 编辑器 lint（`read_lints`）：0 diagnostics
- 嵌套 `__pycache__` 目录：已清除，且检查器已覆盖嵌套检测

## 2. 官方校验工具

`command -v skills-ref` → 未找到。**未执行 `skills-ref validate`，不得声称通过官方校验。** 本地 `validate_skill.py` 是无依赖兜底实现，不覆盖完整 YAML 解析。

## 3. 模拟测试（已执行，非真实 Codex 会话）

在隔离上下文中使用 3 个独立子代理，先加载 `SKILL.md` 与相关 references，再按 `evals/scenarios.md` 逐轮扮演。

| 场景 | 身份 | 结果 | 观察 |
|---|---|---|---|
| A | 12 年 Java 后端工程师 | PASS（8/8 项） | 首轮单问题；先读资料再追问 perf commit；自述记 C 级；无专家标签；未生成 Skill |
| B | 15 年供应链业务专家（无编程） | PASS（6/6 项） | 识别「他人求助」信号；以方法与决策规则评价；部门规范归 team，自改两步待确认；记录来源位置 |
| C | 有 8 个 GitHub 项目的独立开发者 | PASS（6/6 项） | 仓库数≠能力；fork 判 third_party；追问自写脚本 I/O；G1 未通过；未基于技术栈生成 Skill |

轻微观察（非失败）：

- 场景 B 首轮用「①②③」给出三个目标选项，属于单一问题内的选项枚举，未违反「一次只问一个问题」，但与「先问最重要的一个问题」的简洁性略有张力。
- 场景 C 第 3 轮用户未回答上一轮问题时，重复了同一问题；符合不跳过的原则，但可改为先记录未回答再等待。

固定集 42 例的**结构**已校验（7 类、必填字段、critical_error 非空）。除上述 3 个场景外，其余 39 例**未逐例执行模型级测试**，仅完成指令覆盖抽查。

## 4. 真实 Agent 执行测试（未执行）

当前环境未在 Codex 中加载本 Skill 完成多轮真实任务。因此：

- 不能声称「Codex 可以识别并触发」已经过运行时验证；仅验证了 description 含中英文触发词与排除条件。
- 不能声称 GitHub 仓库分析、文档解析、真实端到端 Skill 生成已通过运行时验证。
- 文档解析仍依赖宿主 Agent 的工具能力。

## 5. 本轮发现并修复的失败

| 失败 | 发现方式 | 修复 | 重测 |
|---|---|---|---|
| `init_skill_package.py` 把 metadata 插到 frontmatter 结束符之后 | 生成后读文件检查 | 把 metadata 直接写入模板 frontmatter | 完整包 `validate_skill` / `check_package` 均 PASS |
| `check_package.py` 导入 `validate_skill` 产生嵌套 `__pycache__` | 文件清单检查 | `sys.dont_write_bytecode = True` + 校验器覆盖嵌套目录 | 全套 21/21 PASS，无缓存目录 |

## 6. 尚未解决的问题

1. 真实 Agent 多轮执行与 42 例逐例模型级测试未执行。
2. `skills-ref validate` 不可用，官方规范校验缺位。
3. 市场机会评分依赖可核实的外部证据；无联网时只能产出 `PROTOTYPE_ONLY`。
4. 密钥与注入检测为模式匹配，不覆盖所有编码变形与新型攻击。
5. 第三方许可证判断仍需人工复核，脚本不解释法律语义。

## 7. 结论

静态与功能层面达到内部生产使用标准；模拟层面三个代表性场景全部通过。**不具备「已通过真实 Agent 端到端验证」的结论**，因此不建议以此报告单独作为公开发布的充分依据。
