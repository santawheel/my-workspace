import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
NEW_NAME = "ai-blog-writer-skills"
NEW_MANIFEST = f"{NEW_NAME}.manifest.json"
OLD_MANIFEST = "blog-skills.manifest.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_new_manifest_name():
    data = read_json(REPO_ROOT / NEW_MANIFEST)
    assert data["name"] == NEW_NAME
    assert data["displayName"] == NEW_NAME


def test_legacy_manifest_alias_matches_new():
    new = read_json(REPO_ROOT / NEW_MANIFEST)
    legacy = read_json(REPO_ROOT / OLD_MANIFEST)
    assert legacy["name"] == "blog-skills"
    assert legacy["version"] == new["version"]
    assert legacy.get("legacy_alias") is True
    assert legacy.get("target") == NEW_MANIFEST


def test_no_platform_specific_skill_entries():
    platforms = REPO_ROOT / "platforms"
    for name in ("workbuddy", "kimi", "qoder", "generic"):
        assert not (platforms / name / "SKILL.md").exists()
    assert not (platforms / "install.sh").exists()
    assert (platforms / "README.md").exists()


def test_release_validator_accepts_new_manifest(tmp_path):
    (tmp_path / NEW_MANIFEST).write_text(
        json.dumps(
            {
                "name": NEW_NAME,
                "description": "test",
                "author": {"name": "tester"},
                "version": "2.3.2",
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "pyproject.toml").write_text('version = "2.3.2"\n', encoding="utf-8")
    (tmp_path / "CITATION.cff").write_text("version: 2.3.2\n", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "scripts/validate_release.py", "--root", str(tmp_path)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_install_script_accepts_dest(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    home = tmp_path / "home"
    env = {**os.environ, "BLOG_SKIP_PIP": "1"}

    result = subprocess.run(
        ["bash", "install.sh", "--dest", str(dest), "--home", str(home)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert (dest / "SKILL.md").is_file()
    assert (dest / "adapters" / "bootstrap.py").is_file()
    assert (dest / "skills" / "blog" / "SKILL.md").is_file()
    owner = read_json(dest / ".ai-blog-writer-skills-owner.json")
    assert owner["owner"] == NEW_NAME
    assert "SKILL.md" in owner["files"]
    caches = list((home / "runtime").glob("paths-*.json"))
    assert len(caches) == 1
    assert "doctor:" in result.stdout


def test_install_rejects_foreign_nonempty_dest(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    dest.mkdir(parents=True)
    (dest / "keep.txt").write_text("mine", encoding="utf-8")

    result = subprocess.run(
        ["bash", "install.sh", "--dest", str(dest), "--home", str(tmp_path / "home")],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env={**os.environ, "BLOG_SKIP_PIP": "1"},
    )

    assert result.returncode != 0
    assert (dest / "keep.txt").read_text(encoding="utf-8") == "mine"


def test_uninstall_refuses_modified_files(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    subprocess.run(
        ["bash", "install.sh", "--dest", str(dest), "--home", str(tmp_path / "home")],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env={**os.environ, "BLOG_SKIP_PIP": "1"},
    )
    (dest / "SKILL.md").write_text("USER EDIT\n", encoding="utf-8")

    result = subprocess.run(
        ["bash", "uninstall.sh", "--dest", str(dest)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "refusing to remove" in result.stderr
    assert "modified files: SKILL.md" in result.stderr
    assert (dest / "SKILL.md").read_text(encoding="utf-8") == "USER EDIT\n"


def test_reinstall_refuses_modified_owner_dir(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    home = tmp_path / "home"
    install_args = ["bash", "install.sh", "--dest", str(dest), "--home", str(home)]
    env = {**os.environ, "BLOG_SKIP_PIP": "1"}
    assert subprocess.run(install_args, cwd=REPO_ROOT, capture_output=True, text=True, env=env).returncode == 0

    (dest / "SKILL.md").write_text("USER EDIT\n", encoding="utf-8")
    retry = subprocess.run(install_args, cwd=REPO_ROOT, capture_output=True, text=True, env=env)

    assert retry.returncode != 0
    assert "refusing to install" in retry.stderr
    assert (dest / "SKILL.md").read_text(encoding="utf-8") == "USER EDIT\n"


def test_reinstall_refuses_added_file_in_owner_dir(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    home = tmp_path / "home"
    install_args = ["bash", "install.sh", "--dest", str(dest), "--home", str(home)]
    env = {**os.environ, "BLOG_SKIP_PIP": "1"}
    assert subprocess.run(install_args, cwd=REPO_ROOT, capture_output=True, text=True, env=env).returncode == 0

    (dest / "user-note.txt").write_text("mine", encoding="utf-8")
    retry = subprocess.run(install_args, cwd=REPO_ROOT, capture_output=True, text=True, env=env)

    assert retry.returncode != 0
    assert "user-added files: user-note.txt" in retry.stderr
    assert (dest / "user-note.txt").read_text(encoding="utf-8") == "mine"


def test_install_normalizes_relative_dest(tmp_path):
    home = tmp_path / "home"
    relative = "relative-skills"

    result = subprocess.run(
        ["bash", str(REPO_ROOT / "install.sh"), "--dest", relative, "--home", str(home)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env={**os.environ, "BLOG_SKIP_PIP": "1"},
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / relative / "SKILL.md").is_file()
    assert (tmp_path / relative / ".ai-blog-writer-skills-owner.json").is_file()


def test_install_refuses_symlink_in_owner_dir(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    home = tmp_path / "home"
    env = {**os.environ, "BLOG_SKIP_PIP": "1"}
    assert subprocess.run(
        ["bash", "install.sh", "--dest", str(dest), "--home", str(home)],
        cwd=REPO_ROOT, capture_output=True, text=True, env=env
    ).returncode == 0

    outside = tmp_path / "outside.md"
    outside.write_bytes((dest / "SKILL.md").read_bytes())
    (dest / "SKILL.md").unlink()
    (dest / "SKILL.md").symlink_to(outside)

    retry = subprocess.run(
        ["bash", "install.sh", "--dest", str(dest), "--home", str(home)],
        cwd=REPO_ROOT, capture_output=True, text=True, env=env
    )

    assert retry.returncode != 0
    assert "symlink" in retry.stderr.lower()
    assert (dest / "SKILL.md").is_symlink()


def test_install_fails_when_runtime_lock_is_held(tmp_path):
    home = tmp_path / "home"
    lock = home / ".ai-blog-writer-skills.lock"
    lock.mkdir(parents=True)

    result = subprocess.run(
        ["bash", str(REPO_ROOT / "install.sh"), "--dest", str(tmp_path / "skills" / NEW_NAME), "--home", str(home)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env={**os.environ, "BLOG_SKIP_PIP": "1"},
        timeout=15,
    )

    assert result.returncode != 0
    assert "lock" in result.stderr.lower()
    assert not (tmp_path / "skills" / NEW_NAME).exists()


def test_uninstall_fails_when_runtime_lock_is_held(tmp_path):
    dest = tmp_path / "skills" / NEW_NAME
    home = tmp_path / "home"
    install_args = ["bash", str(REPO_ROOT / "install.sh"), "--dest", str(dest), "--home", str(home)]
    env = {**os.environ, "BLOG_SKIP_PIP": "1"}
    assert subprocess.run(install_args, cwd=tmp_path, capture_output=True, text=True, env=env).returncode == 0

    lock = home / ".ai-blog-writer-skills.lock"
    lock.mkdir()
    result = subprocess.run(
        ["bash", str(REPO_ROOT / "uninstall.sh"), "--dest", str(dest)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env={**env, "AI_BLOG_WRITER_HOME": str(home)},
        timeout=15,
    )

    assert result.returncode != 0
    assert "lock" in result.stderr.lower()
    assert dest.exists()


def test_uninstall_refuses_foreign_dest(tmp_path):
    dest = tmp_path / "foreign"
    dest.mkdir()
    (dest / "keep.txt").write_text("mine", encoding="utf-8")

    result = subprocess.run(
        ["bash", "uninstall.sh", "--dest", str(dest)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert (dest / "keep.txt").is_file()


@pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh unavailable; Windows behavior not verified here")
def test_powershell_dest_mode(tmp_path):
    dest = tmp_path / "windows-skills" / NEW_NAME
    home = tmp_path / "home"
    result = subprocess.run(
        ["pwsh", "-File", "install.ps1", "-Dest", str(dest), "-HomeDir", str(home)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (dest / "SKILL.md").is_file()
    assert (dest / ".ai-blog-writer-skills-owner.json").is_file()

    removed = subprocess.run(
        ["pwsh", "-File", "uninstall.ps1", "-Dest", str(dest), "-HomeDir", str(home)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert removed.returncode == 0, removed.stdout + removed.stderr
    assert not dest.exists()
