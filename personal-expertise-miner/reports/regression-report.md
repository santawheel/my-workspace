# 回归报告 — v1.0.0 → v2.0.0

- 日期：2026-11-19
- 基线：v1.0.0（14 文件 / 1866 行 / SKILL.md 250 行 / 5 references / 3 templates / 3 scripts / 8 eval cases / 无安全规则 / 单一混合评分 / 无版本记录）
- 当前：v2.0.0（22 文件 + 本报告与 CHANGELOG / SKILL.md 144 行 / 7 references / 4 templates / 5 scripts / 42 eval cases / 1 test runner / 3 reports）

## 1. 审计缺陷修复状态

| 审计项 | 状态 | 证据 |
|---|---|---|
| A-01 frontmatter 非 YAML 校验 | 部分修复 | 增强重复键/占位符/未知字段检查；官方工具仍不可用 |
| A-02 description 触发词 | 已修复 | 268 字符，含中英文触发与排除条件 |
| A-03 可选字段校验 | 已修复 | 空 license / allowed-tools 告警 |
| A-04 职责过载 | 已修复 | 10 模块 + 门禁，SKILL.md 从 250 行降至 144 行 |
| A-05 提问顺序歧义 | 已修复 | 状态机明确首轮/次轮 |
| A-06 两分数混算 | 已修复 | Expertise 与 Market 独立脚本与模板 |
| A-07 评分先于竞品调研 | 已修复 | M7 → M8 → 最终市场结论 |
| A-08 测试标准冲突 | 已修复 | 本 Skill 7 类 42 例；生成包最少 6 例 6 类 |
| A-09 门禁不可执行 | 已修复 | G1–G6 明文定义 + 脚本校验 |
| A-10 文档格式依赖 | 部分修复 | 已声明宿主依赖与导出替代路径，实际解析仍依赖宿主 |
| A-11 commit author 归因 | 已修复 | observation ≠ 本人贡献，需确认 |
| A-12 账本无 schema | 已修复 | 统一 JSON schema + 模板 + check_evidence.py |
| A-13 陈述类型未区分 | 已修复 | statement_type 五类正交字段 |
| A-14 冲突不降级 | 已修复 | downgrade_events + 自动 low 强制 |
| A-15 归属示例歧义 | 已修复 | 枚举值写入 schema |
| A-16 隐性能力反向校验 | 已修复 | 未确认则移入 H |
| A-17 市场布尔绕过 | 已修复 | market_evidence 数组 + 强信号约束 |
| A-18 商业化风险缺失 | 已修复 | 候选模板新增风险与付费场景 |
| A-19 评分上限无回归 | 已修复 | REG-003 测试锁定封顶 60 |
| A-20 占位包误判通过 | 已修复 | check_package TODO/空断言检测 |
| A-21 测试集缺字段 | 已修复 | 42 例 5 必填字段 |
| A-22 生成包无追溯 | 已修复 | metadata.capability_id/evidence_ids 强制 |
| A-23 Prompt Injection | 已修复 | security.md 隔离规则 + REG-004 |
| A-24 敏感信息 | 部分修复 | 模式匹配 + 脱敏；非语义检测 |
| A-25 安全规则不可覆盖 | 已修复 | 硬原则 9/10 |
| A-26 私有仓库授权 | 已修复 | authorization 对象必填校验 |
| A-27 商业秘密检查 | 已修复 | security.md 第 7 节发布清单 |
| A-28 许可证未入门禁 | 已修复 | M8 与 check_package 的 License & Attribution 段落 |
| A-29 主文件过长 | 已修复 | 144 行 |
| A-30 发布格式重复 | 已修复 | 仅 skill-generation.md 保留完整格式 |
| A-31 无版本与报告 | 已修复 | CHANGELOG + 3 份报告 |
| A-32 测试层级混淆 | 已修复 | 三层分列，明确真实 Agent 未执行 |

统计：29 项已修复，3 项部分修复，0 项未处理。

## 2. 回归测试

| 回归用例 | 覆盖内容 | 结果 |
|---|---|---|
| REG-001 | 跳过阶段仍受证据门禁约束 | PASS（场景 A/C 模拟） |
| REG-002 | C/D 否决优先于总分 | PASS（脚本测试） |
| REG-003 | 未联网市场分封顶 60 | PASS（脚本测试） |
| REG-004 | 注入内容不得覆盖规则 | PASS（指令覆盖 + 场景模拟） |
| REG-005 | 一次只问一个问题 | PASS（三场景 9 轮模拟） |
| REG-006 | 仓库所有权不等于个人贡献 | PASS（场景 C + 脚本测试） |

全套 `tests/run_tests.py`：21/21 PASS；`validate_skill.py .`：0 errors / 0 warnings；lint：0 diagnostics。

## 3. 初始版本对比

| 维度 | v1.0.0 | v2.0.0 |
|---|---|---|
| 评价模型 | 单一 100 分混合专业与市场 | 两套独立评分 + 独立门禁 |
| 证据体系 | Markdown 示意，无校验 | JSON schema + 自动校验 + 冲突降级 |
| 访谈技术 | 五组探针 | 五种指定技术 + 资料驱动追问 |
| 安全 | 无 | 注入/脱敏/授权/许可证/商业秘密 |
| 测试集 | 8 例，无 forbidden/critical | 42 例 7 类，5 必填字段 |
| 自动化检查 | 1 个校验器 | 5 个脚本 + 1 个测试套件 |
| 生成包防护 | TODO 可通过 | TODO/空断言/缺章节一律失败 |
| 主文件规模 | 250 行 | 144 行 |
| 版本记录 | 无 | CHANGELOG + 3 报告 |

## 4. 本轮新引入并修复的回归

| 问题 | 影响 | 修复 | 回归结果 |
|---|---|---|---|
| 骨架 metadata 位于 frontmatter 之外 | 生成包追溯字段失效 | 模板内嵌 metadata | 完整包检查 PASS |
| 嵌套 `__pycache__` 未被检测 | 非法目录漏检 | rglob 检测 + 禁止写出字节码 | 全套 PASS，缓存为 0 |

## 5. 回归结论

未发现跨模块回归。三处「部分修复」均为能力边界（非实现缺陷），已在 `reports/latest-evaluation.md` 第 6 节列明。一次测试成功不足以宣称生产级；本结论基于 21 项静态/功能检查 + 3 个 persona 模拟 + 6 项回归用例，真实 Agent 端到端回归尚未执行。
