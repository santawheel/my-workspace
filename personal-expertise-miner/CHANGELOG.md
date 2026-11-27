# CHANGELOG

## 2.0.0 — 2026-11-19

生产级加固版本。核心目标不变：发现个人真正有价值的专业能力，转化为可出售、可复用、可验证的 Agent Skills。

| 修改内容 | 修改原因 | 影响功能 | 测试结果 | 回归 |
|---|---|---|---|---|
| 主 SKILL.md 从 250 行重构为 144 行，改为 10 模块 + G1–G6 门禁 | 审计 A-04/A-29：职责过载、上下文消耗大 | 全流程调度、阶段小结 | validate_skill PASS；3 场景模拟 PASS | 无 |
| description 加入中英文触发词与排除条件 | A-02：中文环境下触发不可靠 | 触发识别 | 静态校验 268 字符 PASS | REG-001 通过 |
| 拆分 Expertise Score 与 Market Opportunity Score 为两套独立体系 | A-06：混合评分允许互相补偿 | M5、M7、M8、候选模板 | 4 组打分测试 PASS | REG-003 通过 |
| 调整顺序为 M7 市场验证 → M8 竞品研究 → 最终市场结论 | A-07：竞品结果无法回流评分 | 市场与竞品模块 | 打分脚本门禁测试 PASS | 无 |
| 新增统一证据账本 schema、模板与 `check_evidence.py` | A-12/A-13/A-14：证据不可校验、冲突不降级 | M2–M5 | 4 组证据测试 PASS | REG-002/006 通过 |
| 新增五种访谈技术（Case/Critical Incident/Decision/Counterexample/Cross-case）与资料驱动追问 | 任务三：强化 Deep Interview | M1、M4 | 3 场景 9 轮模拟 PASS | REG-005 通过 |
| 新增 `references/security.md`：注入隔离、脱敏、授权、许可证、商业秘密 | A-23~A-27：安全与隐私缺失 | 全流程 | 注入/密钥/冲突测试 PASS | REG-004 通过 |
| 重写 `score_opportunity.py`：market_evidence 强信号约束、未联网封顶 60 | A-17：布尔字段可绕过市场上限 | M7、G4 | 4 组打分测试 PASS | REG-003 通过 |
| 新增 `check_package.py`，骨架包保留 TODO 必须被拒 | A-20/A-22：占位包可误判通过 | M9、M10 | 骨架失败 + 完整包通过，双向测试 PASS | 无 |
| 固定测试集从 8 例扩展到 7 类 42 例，每例 5 必填字段 | A-21：覆盖不足、缺严重错误判定 | Evals | 结构校验 42/42 PASS | 全部 REG 通过 |
| 新增 `tests/run_tests.py` 与 3 份报告 | A-31/A-32：无版本记录、测试层级混淆 | 质量与维护 | 21/21 PASS | 无 |
| 修复骨架 metadata 落在 frontmatter 之外 | 本轮发现：生成包追溯失效 | 骨架生成器 | 完整包 check_package PASS | 无 |
| 修复嵌套 `__pycache__` 漏检与自动生成 | 本轮发现：非法目录漏检 | 校验器 | 缓存目录为 0，全套 PASS | 无 |

## 1.0.0 — 2026-11-19（基线）

初版：11 阶段工作流、5 references、3 templates、3 scripts、8 个行为测试案例。审计结论见 `reports/initial-audit.md`：安全与隐私缺失、专业与市场混算、证据体系不可机器校验，不具备公开发布条件。
