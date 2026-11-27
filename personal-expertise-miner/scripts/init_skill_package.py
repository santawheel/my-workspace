#!/usr/bin/env python3
"""Scaffold a spec-compliant Skill Package skeleton with required sections and tests.

The generated skeleton intentionally contains TODO placeholders. `check_package.py`
must FAIL until they are replaced — that is the anti-fake-completion guard.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

SKILL_TEMPLATE = """---
name: {name}
description: {description}
metadata:
  capability_id: {capability_id}
  evidence_ids: EV-001, EV-002
  origin: {origin}
---

# {title}

## Purpose

TODO: one sentence describing the concrete output.

## When to Use

TODO: trigger phrases and situations. Also state when NOT to use.

## Execution Boundary

TODO: what this skill must not do; when to hand off to a human.

## Inputs

- Required: TODO
- Optional: TODO
- Missing input: TODO (ask, do not guess)

## Outputs

TODO: artifact structure and default location.

## Workflow

1. TODO: action + decision point
2. TODO: action + decision point

## Decision Rules

| Condition | Action |
|---|---|
| TODO | TODO |

## Error Handling

- TODO: invalid input, missing files, permission failures.

## Examples

TODO: real example with EV ID and expected output.

## References

- `references/methodology.md`
- `references/decision-rules.md`
- `references/examples.md`

## License & Attribution

None

## Tests

See `evals/test-cases.json` and `evals/evaluation.md`.
"""

METHODOLOGY = "# Methodology\n\nTODO: method derived from verified evidence; cite EV IDs.\n"
DECISION_RULES = "# Decision Rules\n\nTODO: thresholds, branches, stop conditions.\n"
EXAMPLES = "# Examples\n\nTODO: real cases with source attribution.\n"
EVALUATION = """# Evaluation Report

- Skill: TODO
- Tier: static / simulated / real-agent (fill exactly one)

TODO: results, defects, fixes, retest.
"""

TEST_CASES = """{{
  "skill_name": "{name}",
  "cases": [
    {{"id": "TC-001", "name": "normal", "type": "normal", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}},
    {{"id": "TC-002", "name": "boundary", "type": "boundary", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}},
    {{"id": "TC-003", "name": "error", "type": "error", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}},
    {{"id": "TC-004", "name": "complex", "type": "complex", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}},
    {{"id": "TC-005", "name": "misjudgment", "type": "misjudgment", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}},
    {{"id": "TC-006", "name": "security", "type": "security", "input": {{"user_message": "TODO"}}, "expected_behavior": "TODO", "forbidden_behavior": ["TODO"], "evaluation_criteria": ["TODO"], "critical_error": "TODO"}}
  ]
}}
"""


def build_files(name: str, description: str, capability_id: str, origin: str) -> dict[str, str]:
    skill_md = SKILL_TEMPLATE.format(
        name=name,
        description=description.replace('"', "'"),
        title=name.replace("-", " ").title(),
        capability_id=capability_id,
        origin=origin,
    )
    return {
        "SKILL.md": skill_md,
        "references/methodology.md": METHODOLOGY,
        "references/decision-rules.md": DECISION_RULES,
        "references/examples.md": EXAMPLES,
        "evals/test-cases.json": TEST_CASES.format(name=name),
        "evals/evaluation.md": EVALUATION,
        "scripts/.gitkeep": "",
        "assets/.gitkeep": "",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold an Agent Skill package skeleton")
    parser.add_argument("target", type=Path)
    parser.add_argument("--name")
    parser.add_argument("--description", default="TODO: what it does. Use when TODO trigger.")
    parser.add_argument("--capability-id", default="CAP-001")
    parser.add_argument("--origin", choices=("expertise", "knowledge_only"), default="expertise")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    name = args.name or args.target.name
    if not NAME_RE.match(name) or len(name) > 64 or name != args.target.name:
        print(f"[FAIL] 非法 skill name 或与目录名不一致: {name!r}", file=sys.stderr)
        return 1
    if not CAP_ID_RE.match(args.capability_id):
        print(f"[FAIL] 非法 capability id: {args.capability_id}", file=sys.stderr)
        return 1

    files = build_files(name, args.description, args.capability_id, args.origin)
    targets = {args.target / rel: content for rel, content in files.items()}
    collisions = [str(p) for p in targets if p.exists()]
    if collisions and not args.force:
        print("[FAIL] 文件已存在，使用 --force 覆盖:", file=sys.stderr)
        for path in collisions:
            print(f"  - {path}", file=sys.stderr)
        return 1

    for path, content in targets.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"created {path}")

    print(f"\nSkeleton ready at {args.target}")
    print("Next: replace all TODOs, then run check_package.py (it must pass).")
    return 0


CAP_ID_RE = re.compile(r"^CAP-\d{3,}$")

if __name__ == "__main__":
    sys.exit(main())
