#!/usr/bin/env python3
"""Execute a trusted script with resolved BLOG_* environment variables."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.bootstrap import ensure_paths  # noqa: E402


def trusted_roots(paths: dict[str, str]) -> list[Path]:
    return [Path(paths["BLOG_SCRIPT_DIR"]).resolve(), Path(paths["BLOG_SKILLS_DIR"]).resolve()]


def trusted_roots_for_install(paths: dict[str, str], install_root: Path) -> list[Path]:
    roots = trusted_roots(paths)
    brain_scripts = install_root / "brain" / "scripts"
    if brain_scripts.exists():
        roots.append(brain_scripts.resolve())
    return roots


def resolve_script(raw: str, install_root: Path, paths: dict[str, str]) -> Path:
    given = Path(raw)
    candidate = (given if given.is_absolute() else install_root / given).resolve()
    for root in trusted_roots_for_install(paths, install_root):
        try:
            candidate.relative_to(root)
            return candidate
        except ValueError:
            continue
    raise ValueError(f"script outside trusted roots: {candidate}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--runtime-home", default=None)
    parser.add_argument("--cwd", default=None, help="Working directory for the child process (default: caller's cwd)")
    parser.add_argument("script")
    parser.add_argument("script_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)

    install_root = Path(args.root).resolve()
    try:
        paths = ensure_paths(install_root, Path(args.runtime_home) if args.runtime_home else None)
        script = resolve_script(args.script, install_root, paths)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    review_state_dir = str((Path(paths["BLOG_RUNTIME_DIR"]) / "review-nonces").resolve())
    env = {**os.environ, **paths, "BLOG_REVIEW_STATE_DIR": review_state_dir}
    child_cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd().resolve()

    nofollow = getattr(os, "O_NOFOLLOW", 0)
    descriptor = None
    try:
        descriptor = os.open(script, os.O_RDONLY | nofollow)
        fd_stat = os.fstat(descriptor)
        path_stat = os.lstat(script)
        if (fd_stat.st_dev, fd_stat.st_ino) != (path_stat.st_dev, path_stat.st_ino):
            raise ValueError(f"script changed during validation: {script}")
        if os.name == "nt":
            script_arg = str(script)
        else:
            script_arg = f"/dev/fd/{descriptor}"
        kwargs = {"env": env, "cwd": str(child_cwd), "check": False}
        if os.name != "nt":
            kwargs["pass_fds"] = (descriptor,)
        completed = subprocess.run(
            [sys.executable, script_arg, *args.script_args],
            **kwargs,
        )
        return completed.returncode
    except (OSError, ValueError) as exc:
        print(f"cannot open trusted script without following symlinks: {exc}", file=sys.stderr)
        return 2
    finally:
        if descriptor is not None:
            os.close(descriptor)


if __name__ == "__main__":
    raise SystemExit(main())
