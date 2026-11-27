#!/usr/bin/env python3
"""Validate an Agent Skill directory against the Agent Skills specification.

No third-party dependencies. This is a best-effort local check, NOT the official
`skills-ref validate` tool. Usage:

    python3 scripts/validate_skill.py <skill-dir> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ALLOWED_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
ILLEGAL_DIRS = {"__pycache__", "node_modules", ".git", ".venv", "venv"}


def parse_frontmatter(text: str) -> tuple[dict, int, list[str], str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, 0, [], "SKILL.md 必须以 '---' 开头"
    end = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = i
            break
    if end is None:
        return {}, 0, [], "缺少 frontmatter 结束分隔符 '---'"
    fields: dict[str, str] = {}
    errors: list[str] = []
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            continue
        if ":" not in line:
            errors.append(f"frontmatter 行缺少冒号: {line!r}")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in fields:
            errors.append(f"frontmatter 重复键: {key}")
        fields[key] = value.strip().strip('"').strip("'")
    return fields, max(0, len(lines) - end - 1), errors, None


def validate(skill_dir: Path) -> dict:
    skill_dir = skill_dir.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    checks: list[str] = []
    if not skill_dir.exists() or not skill_dir.is_dir():
        return {"ok": False, "errors": [f"目录不存在: {skill_dir}"], "warnings": [], "checks": []}

    if skill_dir.name != skill_dir.name.lower():
        errors.append(f"目录名包含大写字母: {skill_dir.name}")
    else:
        checks.append("目录名小写")

    for bad in ILLEGAL_DIRS:
        if any(p.is_dir() for p in skill_dir.rglob(bad)):
            errors.append(f"非法目录: {bad}")

    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return {"ok": False, "errors": ["缺少 SKILL.md"], "warnings": warnings, "checks": checks}
    checks.append("SKILL.md 存在")

    try:
        text = skill_file.read_text(encoding="utf-8")
    except OSError as exc:
        return {"ok": False, "errors": [f"无法读取 SKILL.md: {exc}"], "warnings": warnings, "checks": checks}

    fields, body_lines, fm_errors, parse_error = parse_frontmatter(text)
    errors.extend(fm_errors)
    if parse_error:
        errors.append(parse_error)
        return {"ok": False, "errors": errors, "warnings": warnings, "checks": checks}

    for key in fields:
        if key not in ALLOWED_FIELDS:
            warnings.append(f"未知 frontmatter 字段: {key}")

    name = fields.get("name", "")
    description = fields.get("description", "")
    compatibility = fields.get("compatibility", "")

    if not name:
        errors.append("缺少必填字段 'name'")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"'name' 非法: {name!r}")
    else:
        checks.append("name 合法")
    if name and name != skill_dir.name:
        errors.append(f"name ({name}) 与目录名 ({skill_dir.name}) 不一致")
    elif name:
        checks.append("name 与目录名一致")

    if not description:
        errors.append("缺少必填字段 'description'")
    elif len(description) > 1024:
        errors.append(f"description 超过 1024 字符: {len(description)}")
    elif "TODO" in description or "todo" in description:
        errors.append("description 含 TODO 占位符")
    else:
        checks.append(f"description 长度合规 ({len(description)})")
        trigger_ok = ("Use when" in description or "use when" in description
                      or "触发" in description or "when the user" in description.lower())
        if not trigger_ok:
            warnings.append("description 建议包含触发条件（Use when / 触发）")

    if compatibility and len(compatibility) > 500:
        errors.append(f"compatibility 超过 500 字符: {len(compatibility)}")
    if "license" in fields and not fields["license"]:
        warnings.append("license 为空")
    if "allowed-tools" in fields and not fields["allowed-tools"]:
        warnings.append("allowed-tools 为空")

    total_lines = len(text.splitlines())
    if total_lines > 500:
        warnings.append(f"SKILL.md 共 {total_lines} 行，建议 <500 行")
    else:
        checks.append(f"SKILL.md 行数 {total_lines}（正文 {body_lines}）")

    for md in skill_dir.rglob("*.md"):
        try:
            content = md.read_text(encoding="utf-8")
        except OSError:
            continue
        for match in LINK_RE.finditer(content):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            resolved = (md.parent / clean).resolve()
            if not resolved.exists():
                errors.append(f"相对链接不存在: {md.relative_to(skill_dir)} -> {target}")

    for sub in ("references", "scripts", "assets", "evals"):
        path = skill_dir / sub
        if path.exists() and not path.is_dir():
            errors.append(f"{sub} 应为目录，实际是文件")

    evals_dir = skill_dir / "evals"
    if evals_dir.is_dir():
        for required in ("test-cases.json", "evaluation.md"):
            if not (evals_dir / required).is_file():
                warnings.append(f"evals/ 缺少 {required}")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an Agent Skill directory (local, not official)")
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = validate(args.skill_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for check in result["checks"]:
            print(f"[OK] {check}")
        for warning in result["warnings"]:
            print(f"[WARN] {warning}")
        for error in result["errors"]:
            print(f"[FAIL] {error}")
        print(f"RESULT: {'PASS' if result['ok'] else 'FAIL'} — "
              f"{len(result['errors'])} error(s), {len(result['warnings'])} warning(s)")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
