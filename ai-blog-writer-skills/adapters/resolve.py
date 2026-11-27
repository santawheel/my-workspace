#!/usr/bin/env python3
"""Compatibility wrapper: resolve BLOG_* paths through the generic bootstrap."""
from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.bootstrap import CANONICAL, ensure_paths, validate_paths  # noqa: E402


def resolve(root: Path, runtime_dir: str | None = None) -> dict[str, str]:
    runtime_home = Path(runtime_dir).parent if runtime_dir else None
    return ensure_paths(root, runtime_home)


def validate(paths: dict[str, str]) -> list[str]:
    return validate_paths(paths)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", default=None,
                        help="Deprecated: accepted for compatibility; paths no longer depend on a platform")
    parser.add_argument("--root", required=True, help="Absolute path to the installed skill root")
    parser.add_argument("--runtime-home", default=None, help="Persistent runtime home")
    parser.add_argument("--runtime-dir", default=None, help="Deprecated alias for --runtime-home")
    parser.add_argument("--format", choices=["shell", "json", "env"], default="shell")
    args = parser.parse_args(argv)

    if not Path(args.root).is_absolute():
        print("--root must be an absolute path", file=sys.stderr)
        return 2

    runtime_home = args.runtime_home or args.runtime_dir
    try:
        paths = ensure_paths(Path(args.root), Path(runtime_home) if runtime_home else None)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(paths, indent=2, sort_keys=True))
    elif args.format == "env":
        for key in CANONICAL:
            print(f"{key}={paths[key]}")
    else:
        for key in CANONICAL:
            print(f"export {key}={shlex.quote(paths[key])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
