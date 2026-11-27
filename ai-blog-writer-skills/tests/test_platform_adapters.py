"""Guard the removal of platform-specific adapter entries.

The generic protocol is the only supported install path. These tests fail if a
platform entry is reintroduced into the release tree.
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("workbuddy", "kimi", "qoder", "generic")
REMOVED_FILES = ("install.sh", "package.sh", "PACKAGE.md")


@pytest.mark.parametrize("platform", PLATFORMS)
def test_platform_entry_directories_are_absent(platform):
    directory = ROOT / "platforms" / platform
    assert not (directory / "SKILL.md").exists()
    assert not (directory / "README.md").exists()


@pytest.mark.parametrize("filename", REMOVED_FILES)
def test_platform_installer_files_are_absent(filename):
    assert not (ROOT / "platforms" / filename).exists()


def test_platforms_directory_only_contains_generic_readme():
    entries = sorted(path.name for path in (ROOT / "platforms").iterdir())
    assert entries == ["README.md"]


def test_root_skill_has_no_platform_frontmatter_fields():
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    for forbidden in ("whenToUse:", "type: command", "context: fork"):
        assert forbidden not in text
