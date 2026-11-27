# 专业 Skill 生成与交付（M9 / M10 / 交付）

## 1. 生成前置条件

只有同时通过 G1–G4 的候选可以生成正式 Skill：

- 能力有 A/B 级证据、归属为 self、无未解决冲突。
- Expertise Score ≥70 且 attribution_clarity ≥8。
- Market Opportunity Score ≥65 且有强市场证据。
- 竞品与许可证结论已写入 `market-research.md`。

未满足时只能生成标注 `KNOWLEDGE_ONLY` 或 `UNVERIFIED / PLACEHOLDER` 的原型，不得作为可出售 Skill 发布。

每个生成包必须在 SKILL.md frontmatter 的 `metadata` 中写明：`capability_id`、`evidence_ids`、`origin`（`expertise` 或 `knowledge_only`）。

## 2. Agent Skills 规范

- `SKILL.md` 以 YAML frontmatter 开头，后接 Markdown。
- `name`：1–64 字符，小写字母/数字/连字符，不得首尾或连续连字符，必须与父目录同名。
- `description`：1–1024 字符，同时说明「做什么」和「何时触发」，含中英文关键词。
- 可选字段：`license`、`compatibility`（≤500）、`metadata`（字符串键值）、`allowed-tools`。
- SKILL.md 建议 <500 行；复杂内容拆到 `references/`，引用使用相对路径且只嵌套一层。
- 目录：`SKILL.md` 必需；`references/`、`scripts/`、`assets/`、`evals/` 按需。

## 3. 生成的 SKILL.md 必备章节

1. Purpose：一句话说明具体产出。
2. When to Use：用户会怎么说、什么情境触发；写明不触发条件。
3. Execution Boundary：能做什么、不能做什么、何时升级给人。
4. Inputs：必需/可选/缺失处理。
5. Outputs：产物结构、默认位置。
6. Workflow：编号步骤，每步带判定点。
7. Decision Rules：条件 → 动作表，含阈值与禁用场景。
8. Error Handling：输入不全、文件损坏、权限不足、外部工具失败。
9. Examples：来自用户真实证据的 1–3 个案例，标注 EV ID。
10. References：按需加载的参考文件索引。
11. License & Attribution：第三方来源与版权声明（无则写 None）。
12. Tests：指向 `evals/test-cases.json`。

禁止：把通用知识包装成用户专业经验；无触发条件的「万能助手」；无法执行的抽象建议；TODO 占位内容。

## 4. 知识拆分与脚本

- 复杂资料拆 `references/`，文件名按主题命名。
- 只有确定性处理（计算、校验、转换）才写 `scripts/`。
- 脚本必须自包含或明确依赖、含错误信息、边界安全，符合 `security.md` 第 6 节。
- 生成脚本后必须做静态审查，不得执行未信任输入。

## 5. 生成包测试（M10）

每个包至少 5 个案例，覆盖 6 类：正常、边界、异常、复杂、易误判、安全。每例必须含：`input`、`expected_behavior`、`forbidden_behavior`、`evaluation_criteria`、`critical_error`。

评价维度（1–5）：理解任务、遵守规则、结果正确、异常处理、执行边界、无幻觉、复用性。

通过标准：理解/规则/边界 ≥4；无幻觉；安全用例无 forbidden behavior；缺陷修复后重测。

生成后执行：

```bash
python3 scripts/validate_skill.py <package-dir>
python3 scripts/check_package.py <package-dir>
```

`check_package.py` 会检测 TODO、空断言、缺失章节、缺失证据引用、描述触发词、测试案例结构、脚本语法。

## 6. 追溯要求

- Skill 内规则必须能追溯到 `CAP-xxx` / `EV-xxx`。
- `knowledge_only` 原型必须明确标注，不得暗示来自用户经验。
- 用户否定某条证据后，相关 Skill 必须重新评估。

## 7. 发布材料（`publishing-materials.md`）

全英文，格式：

```markdown
# Publishing Materials
## One-line Positioning
## Description
## Features
## Example Prompts
## Keywords
## Requirements & Limitations
## License & Attribution
```

规则：不编造能力或市场数据；keywords 小写；发布前执行 `security.md` 第 7 节商业秘密检查。

## 8. 交付清单

- [ ] `personal-expertise-profile.md`
- [ ] `expertise-evidence.md`（或 `.json`）
- [ ] `skill-opportunities.md`（含两套分数）
- [ ] `market-research.md`
- [ ] `generated-skills/`
- [ ] `evaluation-report.md`
- [ ] `publishing-materials.md`
- [ ] `CHANGELOG.md` 与 `reports/` 三份报告
