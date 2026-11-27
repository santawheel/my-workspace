import hashlib
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
NEW_NAME = "ai-blog-writer-skills"


def run(args, cwd=REPO_ROOT):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def test_copy_folder_bootstrap_render_run_gates(tmp_path):
    dest = tmp_path / "agent-skills" / NEW_NAME
    shutil.copytree(REPO_ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    runtime_home = tmp_path / "home"

    source = dest / "skills" / "blog" / "SKILL.md"
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()

    rendered = run(
        [
            sys.executable,
            "adapters/render.py",
            "skills/blog/SKILL.md",
            "--root",
            str(dest),
            "--runtime-home",
            str(runtime_home),
        ],
        cwd=dest,
    )
    assert rendered.returncode == 0, rendered.stderr
    for key in (
        "BLOG_SKILL_ROOT",
        "BLOG_SKILLS_DIR",
        "BLOG_SCRIPT_DIR",
        "BLOG_RUNTIME_DIR",
        "BLOG_REFERENCE_ROOT",
        "BLOG_TEMPLATE_ROOT",
    ):
        assert "${" + key not in rendered.stdout
    assert hashlib.sha256(source.read_bytes()).hexdigest() == source_hash

    validated = run(
        [
            sys.executable,
            "adapters/run.py",
            "--root",
            str(dest),
            "--runtime-home",
            str(runtime_home),
            "--",
            "scripts/validate_release.py",
            "--root",
            str(dest),
        ],
        cwd=dest,
    )
    assert "release validation passed" in validated.stdout, validated.stdout + validated.stderr
    assert validated.returncode == 0, validated.stdout + validated.stderr

    caches = list((runtime_home / "runtime").glob("paths-*.json"))
    assert len(caches) == 1


def test_render_works_with_read_only_install_dir(tmp_path):
    dest = tmp_path / "readonly-skills" / NEW_NAME
    shutil.copytree(REPO_ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    runtime_home = tmp_path / "home"

    def set_writable(root: Path, writable: bool) -> None:
        for path in root.rglob("*"):
            path.chmod(path.stat().st_mode | stat.S_IWUSR if writable else path.stat().st_mode & ~stat.S_IWUSR)

    set_writable(dest, False)
    try:
        rendered = run(
            [
                sys.executable,
                "adapters/render.py",
                "SKILL.md",
                "--root",
                str(dest),
                "--runtime-home",
                str(runtime_home),
            ],
            cwd=dest,
        )
    finally:
        set_writable(dest, True)

    assert rendered.returncode == 0, rendered.stderr
    assert "ai-blog-writer-skills" in rendered.stdout
    assert list((runtime_home / "runtime").glob("paths-*.json"))
