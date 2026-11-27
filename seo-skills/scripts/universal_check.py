#!/usr/bin/env python3
"""Verify the package has zero platform-specific coupling.

Scans every text file in the package for tokens that bind it to one agent
harness. Exit 0 means the package is portable; exit 1 lists every offender.

Usage:
    python scripts/universal_check.py
    python scripts/universal_check.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Harness-specific identifiers that must never appear in a universal skill.
FORBIDDEN = [
    # Platform-specific identifiers.
    "CLAUDE_PLUGIN_ROOT",
    "CLAUDE_PLUGIN_DATA",
    "CLAUDE_PLUGIN_DIR",
    "CLAUDE_SKILL_DIR",
    "CLAUDE_SEO_",
    ".claude-plugin",
    "~/.claude/",
    "user-invocable",
    "argument-hint",
    "maxTurns",
    "mcp__",
    "skool.com",
    "Built by agricidaniel",
    # Brand remnants (domain facts such as ClaudeBot/SearchBot are allowed).
    "claude-seo",
    "claude_seo",
    "Claude SEO",
    "ClaudeSEO",
]

# Tool names bound to one harness (only flagged in frontmatter tools: lines or
# when backticked; plain English words like "Write the report" are allowed).
HARNESS_TOOLS = {"Read", "Write", "Edit", "Bash", "Glob", "Grep", "WebFetch", "Task"}
TEXT_SUFFIXES = {".md", ".py", ".sh", ".ps1", ".cjs", ".json", ".txt", ".html"}
NO_SUFFIX_SCRIPTS = {"seo"}
TOKEN_RE = re.compile(r"`(Read|Write|Edit|Bash|Glob|Grep|WebFetch|Task)`")


# Meta files describe the removed tokens on purpose; they are not skill content.
SKIP = {"README.md", "UNIVERSAL-CONTRACT.md", "scripts/universal_check.py"}


def scan() -> list[dict]:
    offenders: list[dict] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in NO_SUFFIX_SCRIPTS:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in SKIP:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for token in FORBIDDEN:
            if token in text:
                line = text[: text.index(token)].count("\n") + 1
                offenders.append({"file": rel, "line": line, "token": token})
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.startswith("tools:") and any(
                re.match(rf"\b{tool}\b", line) for tool in HARNESS_TOOLS
            ):
                offenders.append({"file": rel, "line": lineno, "token": "harness tool name in tools:"})
            for match in TOKEN_RE.finditer(line):
                offenders.append({"file": rel, "line": lineno, "token": f"backticked tool {match.group(1)}"})
    return offenders


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    offenders = scan()
    if args.json:
        print(json.dumps({"pass": not offenders, "offenders": offenders}, indent=2))
    elif offenders:
        print("FAIL: platform-specific coupling found")
        for o in offenders:
            print(f"  {o['file']}:{o['line']}  {o['token']}")
    else:
        print("PASS: no platform-specific coupling found")
    return 1 if offenders else 0


if __name__ == "__main__":
    sys.exit(main())
