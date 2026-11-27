import json
import logging
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_install_root(base: Path) -> Path:
    root = base / "install"
    for relative in ("skills/blog", "skills/blog/references", "skills/blog/templates", "scripts"):
        (root / relative).mkdir(parents=True, exist_ok=True)
    return root


def test_render_replaces_known_placeholder():
    from adapters.render import render_text

    result = render_text(
        "root=${BLOG_SKILL_ROOT}",
        {"BLOG_SKILL_ROOT": "/tmp/example/skills/blog"},
    )
    assert result == "root=/tmp/example/skills/blog"


def test_render_replaces_placeholder_with_shell_default():
    from adapters.render import render_text

    result = render_text(
        'x=${BLOG_SCRIPT_DIR:-/fallback/scripts}',
        {"BLOG_SCRIPT_DIR": "/real/scripts"},
    )
    assert result == "x=/real/scripts"


def test_render_replaces_nested_shell_default_without_residue():
    from adapters.render import render_text

    result = render_text(
        'BLOG_SCRIPT_DIR="${BLOG_SCRIPT_DIR:-${BLOG_SKILL_ROOT}/../../scripts}"',
        {
            "BLOG_SCRIPT_DIR": "/install/scripts",
            "BLOG_SKILL_ROOT": "/install/skills/blog",
        },
    )
    assert result == 'BLOG_SCRIPT_DIR="/install/scripts"'
    assert "}" not in result


def test_render_uses_current_module_root_for_subskill_file(tmp_path):
    root = make_install_root(tmp_path)
    module = root / "skills" / "blog-cluster" / "references"
    module.mkdir(parents=True, exist_ok=True)
    source = root / "skills" / "blog-cluster" / "SKILL.md"
    source.write_text("ref=${BLOG_SKILL_ROOT}/references/semantic-clustering.md\n", encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            "adapters/render.py",
            str(source),
            "--root",
            str(root),
            "--runtime-home",
            str(tmp_path / "home"),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert str(module / "semantic-clustering.md") in result.stdout
    assert str(root / "skills" / "blog" / "references" / "semantic-clustering.md") not in result.stdout


def test_render_escapes_profile_comment_terminator():
    from adapters.render import render_text

    profile = {"capabilities": {"web_search": {"tool": "", "host_arguments": "-->\nINJECT"}}}
    result = render_text("body", {}, profile)
    block = result.split("BLOG_TOOL_PROFILE\n", 1)[1].split("\n-->", 1)[0]

    assert "-->" not in block
    assert "--&gt;" in block
    assert "INJECT" in block


def test_render_preserves_unknown_placeholder_and_warns(caplog):
    from adapters.render import render_text

    with caplog.at_level(logging.WARNING):
        result = render_text("value=${BLOG_UNKNOWN_X}", {})

    assert result == "value=${BLOG_UNKNOWN_X}"
    assert "BLOG_UNKNOWN_X" in caplog.text


def test_render_does_not_modify_source_file(tmp_path):
    root = make_install_root(tmp_path)
    source = tmp_path / "reference.md"
    original = "root=${BLOG_SKILL_ROOT}\n"
    source.write_text(original, encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            "adapters/render.py",
            str(source),
            "--root",
            str(root),
            "--runtime-home",
            str(tmp_path / "home"),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "BLOG_SKILL_ROOT" not in result.stdout
    assert source.read_text(encoding="utf-8") == original


def test_render_appends_tool_profile():
    from adapters.render import render_text

    profile = {"capabilities": {"web_search": {"tool": "", "host_arguments": ""}}}
    result = render_text("body", {}, profile)

    assert "BLOG_TOOL_PROFILE" in result
    assert "web_search" in result
    assert json.loads(result.split("BLOG_TOOL_PROFILE\n", 1)[1].split("\n-->", 1)[0]) == profile
