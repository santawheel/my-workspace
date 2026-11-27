#!/usr/bin/env python3
"""Print a capability file with BLOG_* placeholders resolved, without editing it."""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.bootstrap import ensure_paths  # noqa: E402

SIMPLE = re.compile(r"\$\{(BLOG_[A-Z0-9_]+)\}")
DEFAULT = re.compile(r"\$\{(BLOG_[A-Z0-9_]+):-[^{}]*\}")


def _replace(match: re.Match[str], paths: dict[str, str]) -> str:
    key = match.group(1)
    if key in paths:
        return paths[key]
    logging.warning("Unknown BLOG placeholder left unresolved: %s", key)
    return match.group(0)


def render_text(text: str, paths: dict[str, str], profile: dict | None = None) -> str:
    previous = None
    while previous != text:
        previous = text
        text = SIMPLE.sub(lambda match: _replace(match, paths), text)
        text = DEFAULT.sub(lambda match: _replace(match, paths), text)

    if profile is not None:
        encoded = json.dumps(profile, indent=2, sort_keys=True).replace("-->", "--&gt;")
        text += "\n\n<!-- BLOG_TOOL_PROFILE\n" + encoded + "\n-->\n"
    return text


def paths_for_source(source: Path, paths: dict[str, str]) -> dict[str, str]:
    skills_root = Path(paths["BLOG_SKILLS_DIR"]).resolve()
    try:
        relative = source.resolve().relative_to(skills_root)
    except ValueError:
        return paths
    if len(relative.parts) < 2:
        return paths
    module = skills_root / relative.parts[0]
    if not module.is_dir():
        return paths
    resolved = dict(paths)
    resolved["BLOG_SKILL_ROOT"] = str(module)
    resolved["BLOG_REFERENCE_ROOT"] = str(module / "references")
    resolved["BLOG_TEMPLATE_ROOT"] = str(module / "templates")
    return resolved


def load_profile(path: Path | None) -> dict | None:
    if path is not None:
        return json.loads(path.read_text(encoding="utf-8"))
    default = Path(__file__).resolve().parent / "tool-profile.json"
    if default.is_file():
        return json.loads(default.read_text(encoding="utf-8"))
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Capability file to render to stdout")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--runtime-home", default=None)
    parser.add_argument("--profile", default=None, help="Path to a tool-profile JSON")
    args = parser.parse_args(argv)

    try:
        paths = ensure_paths(Path(args.root), Path(args.runtime_home) if args.runtime_home else None)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    source = Path(args.file)
    try:
        profile = load_profile(Path(args.profile) if args.profile else None)
        text = source.read_text(encoding="utf-8")
    except (OSError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    sys.stdout.write(render_text(text, paths_for_source(source, paths), profile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
