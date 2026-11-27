#!/usr/bin/env python3
"""Report generic-runtime readiness without treating optional extras as fatal."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.bootstrap import ensure_paths, validate_paths  # noqa: E402

ANALYSIS_DEPS = ("textstat", "bs4")
OPTIONAL_DEPS = ("googleapiclient", "patchright", "weasyprint")
EXPECTED_CAPABILITIES = (
    "read", "write", "edit", "web_search", "web_fetch", "shell",
    "code_exec", "subagent", "skill_invoke", "image_gen", "tts", "browser",
)


@dataclass
class Check:
    name: str
    status: str
    detail: str


def check_all(
    paths: dict[str, str],
    install_root: Path,
    *,
    version: tuple[int, int] | None = None,
    find_spec=None,
    profile_path: Path | None = None,
) -> list[Check]:
    finder = find_spec or importlib.util.find_spec
    checks: list[Check] = []

    actual_version = version or (sys.version_info.major, sys.version_info.minor)
    checks.append(
        Check(
            "python",
            "OK" if actual_version >= (3, 11) else "FAIL",
            f"Python {actual_version[0]}.{actual_version[1]} (floor 3.11)",
        )
    )

    has_shell = bool(shutil.which("bash")) or os.name == "nt"
    checks.append(Check("shell", "OK" if has_shell else "FAIL", "bash or Windows shell"))

    errors = validate_paths(paths)
    checks.append(Check("paths", "FAIL" if errors else "OK", "; ".join(errors) if errors else "six BLOG_* roots resolved"))

    profile = profile_path or install_root / "adapters" / "tool-profile.json"
    try:
        profile_data = json.loads(profile.read_text(encoding="utf-8"))
        capabilities = profile_data.get("capabilities")
        if not isinstance(capabilities, dict):
            profile_status, detail = "FAIL", "capabilities must be an object"
        else:
            missing = [name for name in EXPECTED_CAPABILITIES if name not in capabilities]
            malformed = [
                name for name, value in capabilities.items()
                if not isinstance(value, dict)
                or not isinstance(value.get("tool"), str)
                or not isinstance(value.get("host_arguments"), str)
            ]
            if missing or malformed:
                profile_status = "WARN"
                detail = "missing: " + ", ".join(missing) if missing else "malformed: " + ", ".join(malformed)
            else:
                profile_status, detail = "OK", "tool-profile.json complete"
    except (OSError, json.JSONDecodeError) as exc:
        profile_status, detail = "FAIL", str(exc)
    checks.append(Check("tool_profile", profile_status, detail))

    missing_analysis = [name for name in ANALYSIS_DEPS if finder(name) is None]
    checks.append(
        Check(
            "analysis_deps",
            "WARN" if missing_analysis else "OK",
            "missing: " + ", ".join(missing_analysis) if missing_analysis else "all present",
        )
    )

    missing_optional = [name for name in OPTIONAL_DEPS if finder(name) is None]
    checks.append(
        Check(
            "optional_deps",
            "WARN" if missing_optional else "OK",
            "missing: " + ", ".join(missing_optional) if missing_optional else "all present",
        )
    )

    renderer_ready = finder("patchright") is not None or finder("weasyprint") is not None
    checks.append(
        Check(
            "renderer",
            "OK" if renderer_ready else "WARN",
            "renderer available" if renderer_ready else "PDF/screenshot gates blocked until installed",
        )
    )
    return checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--runtime-home", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    install_root = Path(args.root).resolve()
    try:
        paths = ensure_paths(install_root, Path(args.runtime_home) if args.runtime_home else None)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    checks = check_all(paths, install_root)
    if args.json:
        print(json.dumps([asdict(c) for c in checks], indent=2))
    else:
        for check in checks:
            print(f"{check.status:4}  {check.name}: {check.detail}")
    return 2 if any(c.status == "FAIL" for c in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())
