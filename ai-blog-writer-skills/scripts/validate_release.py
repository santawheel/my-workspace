#!/usr/bin/env python3
"""Read-only release validator for ai-blog-writer-skills.

Replaces the former marketplace/public-release validator with platform-neutral
checks: canonical manifest validity, version coherence, no nested manifests,
no private-repository URLs in tracked documentation (public install raw URLs
remain allowed, matching the original validator's intent), no symlinked dirs.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT_MANIFEST = "ai-blog-writer-skills.manifest.json"
PYPROJECT = "pyproject.toml"
CITATION = "CITATION.cff"

# The original validator forbade only private-org repository URLs, while public
# install raw URLs (README/docs) were explicitly allowed. Preserve that intent:
# flag a raw/blob URL only when it points at a private/non-public owner path.
PRIVATE_URL_RE = re.compile(
    r"https?://(?:raw\.githubusercontent\.com|github\.com)/"
    r"(?:AI-Marketing-Hub|private|org)(?:/|[-.])",
    re.IGNORECASE,
)
VERSION_RE = re.compile(r"^version\s*=\s*\"([^\"]+)\"", re.MULTILINE)
CITATION_VERSION_RE = re.compile(r"^version:\s*([^\s]+)", re.MULTILINE)


def validate(root: Path) -> dict:
    root = root.resolve()
    errors: list[dict] = []
    manifest_path = root / ROOT_MANIFEST
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        errors.append({"kind": "invalid_manifest", "file": ROOT_MANIFEST})
        data = {}
    for key in ("name", "description", "author", "version"):
        if key not in data:
            errors.append({"kind": "missing_manifest_field", "file": ROOT_MANIFEST, "field": key})
    if data.get("name") != "ai-blog-writer-skills":
        errors.append({"kind": "invalid_manifest_name", "file": ROOT_MANIFEST})

    version = str(data.get("version", ""))
    if version:
        pyproject = (root / PYPROJECT).read_text(encoding="utf-8")
        match = VERSION_RE.search(pyproject)
        if not match or match.group(1) != version:
            errors.append({"kind": "version_mismatch", "file": PYPROJECT})
        citation = (root / CITATION).read_text(encoding="utf-8")
        cmatch = CITATION_VERSION_RE.search(citation)
        if not cmatch or cmatch.group(1) != version:
            errors.append({"kind": "version_mismatch", "file": CITATION})

    for nested in sorted(root.rglob(ROOT_MANIFEST)):
        if nested != manifest_path:
            errors.append({
                "kind": "nested_manifest",
                "file": nested.relative_to(root).as_posix(),
            })

    for directory in ("skills", "agents", "scripts", "roles", "adapters"):
        if (root / directory).is_symlink():
            errors.append({"kind": "symlinked_payload", "file": directory})

    for doc in sorted(root.glob("*.md")) + sorted((root / "docs").glob("*.md")):
        text = doc.read_text(encoding="utf-8")
        if PRIVATE_URL_RE.search(text):
            errors.append({
                "kind": "private_raw_url",
                "file": doc.relative_to(root).as_posix(),
            })
    return {"ok": not errors, "errors": errors}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root")
    parser.add_argument("--json", action="store_true", help="Emit JSON result")
    args = parser.parse_args(argv)
    result = validate(Path(args.root))
    if args.json:
        print(json.dumps(result, indent=2))
    elif result["ok"]:
        print("release validation passed")
    else:
        for error in result["errors"]:
            print(f"{error['kind']}: {error['file']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
