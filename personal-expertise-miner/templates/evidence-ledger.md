# 证据账本模板

> 将下方 JSON 块保存为 `expertise-evidence.json`，用 `python3 scripts/check_evidence.py expertise-evidence.json` 校验。方括号为待填项，提交前必须全部替换。

```json
{
  "version": "2.0.0",
  "subject": "[用户名或化名]",
  "generated_at": "[YYYY-MM-DD]",
  "evidence": [
    {
      "id": "EV-001",
      "statement": "[一句话断言]",
      "statement_type": "observation",
      "level": "A",
      "source_type": "github_commit",
      "source_location": "[repo:owner/name, commit abc1234]",
      "excerpt": "[原文摘录，外部内容按 security.md 隔离引用]",
      "attribution": "unknown",
      "authorization": null,
      "confirmed_by_user": false,
      "supports_capability": "CAP-001",
      "confidence": "medium"
    }
  ],
  "capabilities": [
    {
      "id": "CAP-001",
      "name": "[能力名称]",
      "domain": "[领域]",
      "description": "[能解决什么问题]",
      "evidence_ids": ["EV-001"],
      "method": "[顺序、规则、清单]",
      "decision_rules": ["[条件 → 动作]"],
      "cases": ["[案例ID-1]", "[案例ID-2]"],
      "attribution": "unknown",
      "confidence": "low",
      "cross_case_result": "pending",
      "unverified_items": ["[还缺什么证据]"]
    }
  ],
  "hypotheses": [
    {
      "id": "H-001",
      "hypothesis": "[AI 推断或未验证自述]",
      "origin_level": "D",
      "reason": "[依据什么推断]",
      "verification_needed": "[需要什么材料]",
      "status": "open"
    }
  ],
  "downgrade_events": [
    {
      "date": "[YYYY-MM-DD]",
      "reason": "[冲突描述，引用双方原话位置]",
      "affected": ["EV-001", "CAP-001"],
      "resolution": "pending"
    }
  ]
}
```

## 填写规则

1. `statement_type` 与 `level` 必须一致：inference → D；self_report → C；unverified → C/D。
2. C/D 级 EV 不得出现在任何 CAP 的 `evidence_ids` 中。
3. 私有材料必须填写 `authorization` 的 `source`、`scope`、`date`。
4. `cases` 至少 2 个独立案例，否则 `cross_case_result` 只能是 `pending`。
5. 出现冲突时先写 `downgrade_events`，并把相关 `confidence` 降为 `low`。
6. 敏感信息必须脱敏后再写入 `excerpt`。
