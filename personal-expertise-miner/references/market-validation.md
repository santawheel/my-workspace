# Market Opportunity Score 与已有 Skill 调研（M7 / M8）

本评价体系只回答：**这项能力是否值得转化为可出售的 Skill**。它与 Expertise Score 完全独立，不得相加或互相补偿。

## 1. 市场证据要求

每条市场判断必须写入 `market_evidence` 数组：

```json
{
  "signal_type": "paying_request | paid_product_observed | procurement_requirement | repeated_discussion | trend_report | ai_inference",
  "source_location": "可核实的 URL 或本地记录位置",
  "observed_at": "YYYY-MM-DD",
  "note": "观察到的原文或事实，不写推断"
}
```

强信号：`paying_request`、`paid_product_observed`、`procurement_requirement`。
中信号：`repeated_discussion`。弱信号：`trend_report`。`ai_inference` 不足以支撑任何正分。

没有联网搜索能力时：写「市场需求未验证」，`market_unverified=true`，`willingness_to_pay ≤5`、`market_evidence_quality ≤5`、总分封顶 **60**。

禁止编造搜索量、竞品收入、价格、市场规模、付费意愿。合规写法：「在检索到的 3 个 issue 中出现同类诉求（来源：repo/issues/123、/187、/204；检索日期 2026-11-19）；未见公开付费数据。」

## 2. 七维评分（总分 100）

### 2.1 痛点强度 pain_intensity（20）
18–20：用户明确表达强烈且重复的痛点；14–17：真实痛点但非紧急；10–13：间接痛点；0–9：推测痛点。

### 2.2 目标用户清晰度 target_user_clarity（15）
13–15：可识别具体角色与使用场景；9–12：角色较明确；4–8：泛泛人群；0–3：说不清。

### 2.3 付费意愿证据 willingness_to_pay（20）
18–20：有可核实的付费请求或已付费产品；14–17：采购/招聘需求；10–13：反复讨论；0–9：无证据。未联网时 ≤5。

### 2.4 差异化 differentiation（15）
13–15：用户独有方法且竞品无法提供；9–12：部分差异；4–8：仅表达差异；0–3：无差异。

### 2.5 市场证据质量 market_evidence_quality（15）
13–15：强信号且来源可查、日期明确；9–12：中信号；4–8：弱信号；0–3：无来源或仅 AI 推断。未联网时 ≤5。

### 2.6 商业化风险 commercialization_risk（10）
9–10：低风险（无许可证冲突、无商业秘密、交付成本低）；6–8：中风险；0–5：高风险。

### 2.7 分发可行性 distribution_feasibility（5）
5：有明确平台与发布路径；3–4：路径存在但需准备；0–2：无路径。

## 3. 已有 Skill 研究（M8）

检索来源：GitHub（`filename:SKILL.md <关键词>`）、skills.sh、Anthropic Skills、Agent Skills 开源仓库、公开 Skill 市场。

对比矩阵维度：功能、工作流程、适用用户、技术方案、质量、使用限制、许可证、差异化。

高相似竞品处理：

1. 记录竞品链接、许可证、最近更新时间。
2. 若许可证允许且质量更高 → 优先复用或扩展，只写差异部分，保留原作者版权。
3. 若许可证不兼容 → 不复用，重新实现，并在 `market-research.md` 写明原因。
4. 若竞品已完全覆盖用户方法 → 候选判 `HOLD`，不得生成重复 Skill。

无联网时：写明「未能联网检索，本地资料中未发现同类实现；市场需求未验证」，不得假装搜索过。

## 4. 许可证核查

| 许可证 | 商业使用 | 要求 |
|---|---|---|
| MIT / Apache-2.0 / BSD | 允许 | 保留版权与声明，Apache 注意 NOTICE |
| CC-BY | 允许 | 署名 |
| GPL / AGPL | 冲突风险 | 衍生作品可能需同许可证开源，勿复用 |
| CC-BY-NC | 禁止商业 | 不可用于出售的 Skill |
| 未标注 / Proprietary | 不可用 | 不复用 |

## 5. 结论分类

| 分类 | 条件 |
|---|---|
| READY | 总分 ≥65 且有至少一条强市场证据；无许可证阻断 |
| UNVERIFIED | 无联网或无强证据；总分封顶 60，只能做内部原型 |
| WEAK | 总分 40–64，需补需求验证 |
| HOLD | 总分 <40 或竞品已完全覆盖 |

## 6. 计分脚本

```bash
python3 scripts/score_opportunity.py candidate.json --json
```

`market` 对象必须包含全部七个维度。脚本会在 `market_unverified=true` 时自动封顶并输出警告。

## 7. `market-research.md` 结构

```markdown
# Market Research
## 调研方法与日期
## 市场证据（signal_type / source / date / 原文）
## 已有实现对比矩阵
## 许可证与合规结论
## Market Opportunity Score 明细
## 决策：复用 / 扩展 / 新建 / HOLD
## 未验证事项与后续验证建议
```
