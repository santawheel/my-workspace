#!/usr/bin/env python3
"""Check that a generated Skill Package is complete and independently usable.

Usage:
    python3 scripts/check_package.py <generated-skill-dir>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from validate_skill import validate

REQUIRED_SECTIONS = [
    "purpose", "when to use", "execution boundary", "inputs", "outputs", "workflow",
    "decision rules", "error handling", "examples", "references",
    "license & attribution", "tests",
]
REQUIRED_CASE_FIELDS = {"input", "expected_behavior", "forbidden_behavior",
                        "evaluation_criteria", "critical_error"}
REQUIRED_CASE_TYPES = {"normal", "boundary", "error", "complex", "misjudgment", "security"}


def parse_metadata(text: str) -> dict:
    lines = text.splitlines()
    result: dict[str, str] = {}
    inside = False
    for line in lines:
        if line.startswith("metadata:"):
            inside = True
            continue
        if inside and line and not line[0].isspace():
            inside = False
        if inside and ":" in line:
            key, value = line.strip().split(":", 1)
            result[key.strip()] = value.strip().strip('"').strip("'")
    return result


def check(package_dir: Path) -> dict:
    package_dir = package_dir.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    checks: list[str] = []

    spec = validate(package_dir)
    errors.extend(spec["errors"])
    warnings.extend(spec["warnings"])
    checks.extend(spec["checks"])

    if not package_dir.is_dir():
        return {"ok": False, "errors": errors or ["目录不存在"], "warnings": warnings, "checks": checks}

    skill_file = package_dir / "SKILL.md"
    if not skill_file.is_file():
        return {"ok": False, "errors": ["缺少 SKILL.md"], "warnings": warnings, "checks": checks}

    text = skill_file.read_text(encoding="utf-8")
    headings = {m.group(1).strip().lower() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}
    for section in REQUIRED_SECTIONS:
        if section not in headings:
            errors.append(f"SKILL.md 缺少必备章节: {section}")
    if set(REQUIRED_SECTIONS).issubset(headings):
        checks.append("12 个必备章节齐全")

    meta = parse_metadata(text)
    for key in ("capability_id", "evidence_ids", "origin"):
        if key not in meta:
            errors.append(f"metadata 缺少 {key}")
    if meta.get("origin") not in {"expertise", "knowledge_only"}:
        errors.append("metadata.origin 必须为 expertise 或 knowledge_only")
    if meta.get("origin") == "expertise" and not re.search(r"EV-\d+", meta.get("evidence_ids", "")):
        errors.append("origin=expertise 但 evidence_ids 无 EV-xxx")
    if meta.get("origin") == "knowledge_only":
        warnings.append("knowledge_only 原型不得作为可出售 Skill 发布")

    for path in package_dir.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".py", ".json"}:
            try:
                content = path.read_text(encoding="utf-8")
            except OSError:
                continue
            if "TODO" in content:
                errors.append(f"存在未填写的 TODO 占位: {path.relative_to(package_dir)}")
    if not any("TODO" in e for e in errors):
        checks.append("无 TODO 占位符")

    for py in package_dir.rglob("*.py"):
        try:
            compile(py.read_text(encoding="utf-8"), str(py), "exec")
        except (OSError, SyntaxError) as exc:
            errors.append(f"脚本语法错误 {py.name}: {exc}")
    if not any(py.suffix == ".py" for py in package_dir.rglob("*")) or not any("脚本语法错误" in e for e in errors):
        checks.append("脚本语法检查通过")

    cases_file = package_dir / "evals" / "test-cases.json"
    if not cases_file.is_file():
        errors.append("缺少 evals/test-cases.json")
    else:
        try:
            cases_data = json.loads(cases_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"test-cases.json 非法: {exc}")
            cases_data = {}
        cases = cases_data.get("cases", [])
        if len(cases) < 6:
            errors.append(f"生成包测试案例少于 6 个: {len(cases)}")
        types = set()
        for i, case in enumerate(cases):
            types.add(case.get("type", ""))
            missing = REQUIRED_CASE_FIELDS - set(case)
            if missing:
                errors.append(f"case[{i}] 缺少字段: {sorted(missing)}")
            for field in REQUIRED_CASE_FIELDS:
                if field in case and not case[field]:
                    errors.append(f"case[{i}].{field} 为空")
        missing_types = REQUIRED_CASE_TYPES - types
        if missing_types:
            errors.append(f"测试案例缺少类型: {sorted(missing_types)}")
        if not missing_types and len(cases) >= 6:
            checks.append("测试案例数与类型覆盖达标")

    refs = package_dir / "references"
    if refs.is_dir() and not any(refs.iterdir()):
        warnings.append("references/ 为空目录")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Check generated Skill Package completeness")
    parser.add_argument("package_dir", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = check(args.package_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result["checks"]:
            print(f"[OK] {item}")
        for warning in result["warnings"]:
            print(f"[WARN] {warning}")
        for error in result["errors"]:
            print(f"[FAIL] {error}")
        print(f"RESULT: {'PASS' if result['ok'] else 'FAIL'} — "
              f"{len(result['errors'])} error(s), {len(result['warnings'])} warning(s)")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
