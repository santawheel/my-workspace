#!/usr/bin/env python3
"""Resolve the generic install root into stable absolute BLOG_* paths."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import sys
import tempfile
from pathlib import Path

RESOLVER_VERSION = "2"
CANONICAL = (
    "BLOG_SKILL_ROOT",
    "BLOG_SKILLS_DIR",
    "BLOG_SCRIPT_DIR",
    "BLOG_RUNTIME_DIR",
    "BLOG_REFERENCE_ROOT",
    "BLOG_TEMPLATE_ROOT",
)


def default_runtime_home() -> Path:
    raw = (
        os.environ.get("AI_BLOG_WRITER_HOME")
        or os.environ.get("BLOG_SKILLS_HOME")
        or "~/.ai-blog-writer-skills"
    )
    return Path(raw).expanduser().resolve()


def resolve_paths(install_root: Path, runtime_dir: Path | None = None) -> dict[str, str]:
    root = Path(install_root).resolve()
    skills = root / "skills"
    scripts = root / "scripts"
    runtime = Path(runtime_dir).resolve() if runtime_dir else default_runtime_home() / "runtime"
    return {
        "BLOG_SKILL_ROOT": str(root / "skills" / "blog"),
        "BLOG_SKILLS_DIR": str(skills),
        "BLOG_SCRIPT_DIR": str(scripts),
        "BLOG_RUNTIME_DIR": str(runtime),
        "BLOG_REFERENCE_ROOT": str(skills / "blog" / "references"),
        "BLOG_TEMPLATE_ROOT": str(skills / "blog" / "templates"),
    }


def validate_paths(paths: dict[str, str]) -> list[str]:
    errors: list[str] = []
    for key in CANONICAL:
        value = paths.get(key, "")
        if not value or not Path(value).is_absolute():
            errors.append(f"{key}: must be an absolute path, got {value!r}")
        elif key != "BLOG_RUNTIME_DIR" and not Path(value).is_dir():
            errors.append(f"{key}: directory does not exist: {value}")
    return errors


def cache_path(install_root: Path, runtime_home: Path | None = None) -> Path:
    root = Path(install_root).resolve()
    home = Path(runtime_home).expanduser().resolve() if runtime_home else default_runtime_home()
    digest = hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:12]
    return home / "runtime" / f"paths-{digest}.json"


def ensure_paths(install_root: Path, runtime_home: Path | None = None) -> dict[str, str]:
    if not Path(install_root).is_absolute():
        raise ValueError("--root must be an absolute path")
    root = Path(install_root).resolve()
    cache = cache_path(root, runtime_home)
    expected = resolve_paths(root, cache.parent)

    if cache.is_symlink():
        cache.unlink()
    elif cache.is_file():
        try:
            data = json.loads(cache.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = None
        if (
            isinstance(data, dict)
            and data.get("schema_version") == "1.0"
            and data.get("resolver_version") == RESOLVER_VERSION
            and data.get("install_root") == str(root)
            and isinstance(data.get("paths"), dict)
            and data["paths"] == expected
            and not validate_paths(data["paths"])
        ):
            return data["paths"]

    errors = validate_paths(expected)
    if errors:
        raise ValueError("; ".join(errors))

    cache.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "1.0",
        "resolver_version": RESOLVER_VERSION,
        "install_root": str(root),
        "paths": expected,
    }
    descriptor, temporary = tempfile.mkstemp(prefix=cache.name + ".", dir=cache.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
        os.chmod(temporary, 0o600)
        os.replace(temporary, cache)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise
    return expected


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Absolute path to the installed skill root")
    parser.add_argument("--runtime-home", default=None, help="Override the persistent runtime home")
    parser.add_argument("--format", choices=["json", "env", "shell"], default="json")
    args = parser.parse_args(argv)

    if not Path(args.root).is_absolute():
        print("--root must be an absolute path", file=sys.stderr)
        return 2

    try:
        paths = ensure_paths(Path(args.root), Path(args.runtime_home) if args.runtime_home else None)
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
