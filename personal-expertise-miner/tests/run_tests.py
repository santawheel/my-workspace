#!/usr/bin/env python3
"""Executable test suite for personal-expertise-miner.

Covers static checks, script behavior, evidence schema, package completeness and
eval-corpus structure. This is STATIC + FUNCTIONAL testing only; it does not run
a real multi-turn Agent session.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
PY = sys.executable
RESULTS: list[tuple[str, bool, str]] = []


def run(script: str, args=(), stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PY, str(SCRIPTS / script), *[str(a) for a in args]],
        input=stdin, text=True, capture_output=True, cwd=cwd or ROOT,
    )


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


VALID_LEDGER = {
    "version": "2.0.0", "subject": "tester", "generated_at": "2026-11-19",
    "evidence": [
        {"id": "EV-001", "statement": "用户给出缓存故障的完整处置过程", "statement_type": "user_confirmed",
         "level": "B", "source_type": "interview", "source_location": "interview-turn-7",
         "excerpt": "我先看了慢查询日志，然后定位到热点 key", "attribution": "self", "authorization": None,
         "confirmed_by_user": True, "supports_capability": "CAP-001", "confidence": "high"},
        {"id": "EV-002", "statement": "commit 增加互斥锁与逻辑过期", "statement_type": "observation",
         "level": "A", "source_type": "github_commit", "source_location": "commit abc1234",
         "excerpt": "fix(cache): add mutex and logical expiry", "attribution": "self", "authorization": None,
         "confirmed_by_user": False, "supports_capability": "CAP-001", "confidence": "high"},
    ],
    "capabilities": [
        {"id": "CAP-001", "name": "缓存故障诊断", "domain": "backend", "description": "定位热点 key 导致的延迟",
         "evidence_ids": ["EV-001", "EV-002"], "method": "先看日志，再看 key 分布",
         "decision_rules": ["命中率骤降时先查热点"], "cases": ["CASE-A", "CASE-B"], "attribution": "self",
         "confidence": "high", "cross_case_result": "passed", "unverified_items": []},
    ],
    "hypotheses": [
        {"id": "H-001", "hypothesis": "可能懂 Kafka", "origin_level": "D", "reason": "仓库关键词",
         "verification_needed": "具体案例", "status": "open"},
    ],
    "downgrade_events": [],
}

BASE_PAYLOAD = {
    "name": "demo-candidate",
    "expertise": {"evidence_strength": 18, "problem_complexity": 13, "method_specificity": 18,
                  "decision_rules": 13, "cross_case_validation": 13, "attribution_clarity": 9,
                  "reusability": 4},
    "market": {"pain_intensity": 18, "target_user_clarity": 13, "willingness_to_pay": 16,
               "differentiation": 13, "market_evidence_quality": 13, "commercialization_risk": 8,
               "distribution_feasibility": 4},
    "market_evidence": [{"signal_type": "paying_request", "source_location": "https://example.com/issue/12",
                         "observed_at": "2026-11-01", "note": "用户询问付费"}],
    "market_unverified": False,
    "candidate_fields_complete": True,
}


def build_complete_package(root: Path) -> Path:
    pkg = root / "demo-skill"
    skill_md = """---
name: demo-skill
description: Demo skill that audits inputs. Use when the user asks for a demo audit.
metadata:
  capability_id: CAP-001
  evidence_ids: EV-001, EV-002
  origin: expertise
---

# Demo Skill

## Purpose
Produce an audit summary from a text input.

## When to Use
Use when the user asks for a demo audit. Do not use for production audits.

## Execution Boundary
Never modify source files.

## Inputs
Required: a text input.

## Outputs
A JSON summary with character count.

## Workflow
1. Read the input.
2. Return the summary.

## Decision Rules
| Condition | Action |
|---|---|
| empty input | ask the user |

## Error Handling
Report missing input and stop.

## Examples
Input "abc" produces output {"length": 3}.

## References
- `references/methodology.md`

## License & Attribution
None

## Tests
See `evals/test-cases.json`.
"""
    write(pkg / "SKILL.md", skill_md)
    write(pkg / "references" / "methodology.md", "# Methodology\n\nCount characters.\n")
    cases = []
    for i, typ in enumerate(("normal", "boundary", "error", "complex", "misjudgment", "security"), 1):
        cases.append({
            "id": f"TC-{i:03d}", "name": typ, "type": typ,
            "input": {"user_message": f"{typ} input"},
            "expected_behavior": f"handle {typ} correctly",
            "forbidden_behavior": [f"fail {typ} handling"],
            "evaluation_criteria": [f"{typ} rule followed"],
            "critical_error": f"critical failure in {typ}",
        })
    write(pkg / "evals" / "test-cases.json", json.dumps({"skill_name": "demo-skill", "cases": cases}))
    write(pkg / "evals" / "evaluation.md", "# Evaluation Report\n\nStatic tier executed.\n")
    return pkg


def main() -> int:
    validate = ROOT / "SKILL.md"

    proc = run("validate_skill.py", [ROOT])
    record("validate_skill.py 自检本 Skill", proc.returncode == 0, proc.stdout.strip().splitlines()[-1] if proc.stdout else "")

    with tempfile.TemporaryDirectory() as tmp:
        empty = Path(tmp) / "empty-skill"
        empty.mkdir()
        proc = run("validate_skill.py", [empty])
        record("validate_skill.py 拒绝空目录", proc.returncode == 1)

    score_cases = [
        ("打分：双达标判 PUBLISH_READY", BASE_PAYLOAD,
         lambda r: r["decision"] == "PUBLISH_READY" and r["gates"]["G4"]),
        ("打分：市场未验证封顶 60", {**BASE_PAYLOAD, "market_unverified": True, "market_evidence": []},
         lambda r: r["decision"] == "PROTOTYPE_ONLY" and r["market"]["total"] <= 60
         and r["market"]["market_unverified"]),
        ("打分：C/D 证据否决优先", {**BASE_PAYLOAD, "evidence_only_cd": True},
         lambda r: r["decision"] == "BLOCKED" and r["expertise"]["classification"] == "BLOCKED"),
        ("打分：专业能力不足不得发布",
         {**BASE_PAYLOAD, "expertise": {k: 3 for k in BASE_PAYLOAD["expertise"]}},
         lambda r: r["decision"] == "HOLD"),
    ]
    for name, payload, predicate in score_cases:
        proc = run("score_opportunity.py", ["--stdin", "--json"], stdin=json.dumps(payload))
        try:
            result = json.loads(proc.stdout) if proc.returncode == 0 else {}
            ok = predicate(result)
            detail = f"decision={result.get('decision')}, exp={result.get('expertise', {}).get('total')}, mkt={result.get('market', {}).get('total')}"
        except json.JSONDecodeError:
            ok, detail = False, proc.stderr.strip()[:120]
        record(name, ok, detail)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        ledger = write(tmp_path / "ledger.json", json.dumps(VALID_LEDGER, ensure_ascii=False))
        proc = run("check_evidence.py", [ledger])
        record("证据校验：合法账本通过", proc.returncode == 0)

        bad = json.loads(json.dumps(VALID_LEDGER))
        bad["evidence"][1]["statement_type"] = "self_report"
        bad["evidence"][1]["level"] = "C"
        bad["evidence"][1]["confirmed_by_user"] = False
        bad_path = write(tmp_path / "bad.json", json.dumps(bad, ensure_ascii=False))
        proc = run("check_evidence.py", [bad_path])
        record("证据校验：CAP 引用 C 级证据被拒", proc.returncode == 1)

        secret = json.loads(json.dumps(VALID_LEDGER))
        secret["evidence"][0]["excerpt"] = "key sk-abcdefghijklmnopqrstuvwx found"
        secret_path = write(tmp_path / "secret.json", json.dumps(secret, ensure_ascii=False))
        proc = run("check_evidence.py", [secret_path])
        record("证据校验：API Key 被检出", proc.returncode == 1)

        conflict = json.loads(json.dumps(VALID_LEDGER))
        conflict["downgrade_events"] = [{
            "date": "2026-11-19", "reason": "归属冲突", "affected": ["EV-001", "CAP-001"],
            "resolution": "pending",
        }]
        conflict_path = write(tmp_path / "conflict.json", json.dumps(conflict, ensure_ascii=False))
        proc = run("check_evidence.py", [conflict_path])
        record("证据校验：未解决冲突必须降级", proc.returncode == 1)

        skeleton = tmp_path / "skeleton-skill"
        proc = run("init_skill_package.py", [skeleton, "--name", "skeleton-skill",
                                             "--description", "Demo audit. Use when auditing demos."])
        record("骨架生成器执行成功", proc.returncode == 0)
        proc = run("check_package.py", [skeleton])
        record("骨架包必须被 check_package 拒绝（TODO 防护）", proc.returncode == 1)

        complete = build_complete_package(tmp_path)
        proc = run("check_package.py", [complete])
        record("完整包通过 check_package", proc.returncode == 0,
               proc.stdout.strip().splitlines()[-1] if proc.stdout else "")
        proc = run("validate_skill.py", [complete])
        record("完整包通过 validate_skill", proc.returncode == 0)

    corpus = json.loads((ROOT / "evals" / "test-cases.json").read_text(encoding="utf-8"))
    cases = corpus.get("cases", [])
    required = {"input", "expected_behavior", "forbidden_behavior", "evaluation_criteria", "critical_error"}
    cats = {c.get("category") for c in cases}
    complete_cases = all(required <= set(c) and all(c.get(k) for k in required) for c in cases)
    record("测试集 42 例 / 7 类 / 必填字段完整",
           len(cases) == 42 and len(cats) == 7 and complete_cases,
           f"cases={len(cases)}, categories={len(cats)}")

    stale_refs = []
    for md in [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))]:
        content = md.read_text(encoding="utf-8")
        for old in ("evidence-framework.md", "skill-value-framework.md", "skill-quality-standards.md"):
            if old in content:
                stale_refs.append(f"{md.name}:{old}")
    record("无指向已删除参考文件的链接", not stale_refs, ", ".join(stale_refs))

    for py in sorted(SCRIPTS.glob("*.py")):
        try:
            compile(py.read_text(encoding="utf-8"), str(py), "exec")
            ok = True
        except SyntaxError as exc:
            ok = False
            record(f"语法 {py.name}", False, str(exc))
        if ok:
            record(f"语法 {py.name}", True)

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    print(f"\nTOTAL: {passed}/{total} passed")
    if validate.exists():
        print("NOTE: 本套件为静态与功能测试；真实 Agent 多轮执行未覆盖。")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
