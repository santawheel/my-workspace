import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_install_root(base: Path) -> Path:
    root = base / "install"
    for relative in ("skills/blog", "skills/blog/references", "skills/blog/templates", "scripts", "adapters"):
        (root / relative).mkdir(parents=True, exist_ok=True)
    return root


def valid_paths(root: Path) -> dict[str, str]:
    return {
        "BLOG_SKILL_ROOT": str(root / "skills" / "blog"),
        "BLOG_SKILLS_DIR": str(root / "skills"),
        "BLOG_SCRIPT_DIR": str(root / "scripts"),
        "BLOG_RUNTIME_DIR": str(root / ".runtime"),
        "BLOG_REFERENCE_ROOT": str(root / "skills" / "blog" / "references"),
        "BLOG_TEMPLATE_ROOT": str(root / "skills" / "blog" / "templates"),
    }


def write_profile(root: Path, content: str) -> Path:
    path = root / "adapters" / "tool-profile.json"
    path.write_text(content, encoding="utf-8")
    return path


def test_missing_optional_dependency_is_warn_not_fail(tmp_path):
    root = make_install_root(tmp_path)
    profile = write_profile(root, '{"capabilities": {}}')
    from adapters.doctor import check_all

    def find_spec(name):
        return None if name in {"googleapiclient", "patchright", "weasyprint"} else object()

    checks = check_all(
        valid_paths(root),
        root,
        version=(3, 11),
        find_spec=find_spec,
        profile_path=profile,
    )

    optional = next(c for c in checks if c.name == "optional_deps")
    renderer = next(c for c in checks if c.name == "renderer")
    assert optional.status == "WARN"
    assert renderer.status == "WARN"
    assert not any(c.status == "FAIL" for c in checks)


def test_invalid_tool_profile_is_fail(tmp_path):
    root = make_install_root(tmp_path)
    profile = write_profile(root, "{invalid json")
    from adapters.doctor import check_all

    checks = check_all(
        valid_paths(root),
        root,
        version=(3, 11),
        find_spec=lambda name: object(),
        profile_path=profile,
    )

    tool_profile = next(c for c in checks if c.name == "tool_profile")
    assert tool_profile.status == "FAIL"


def test_python_version_below_floor_is_fail(tmp_path):
    root = make_install_root(tmp_path)
    profile = write_profile(root, '{"capabilities": {}}')
    from adapters.doctor import check_all

    checks = check_all(
        valid_paths(root),
        root,
        version=(3, 10),
        find_spec=lambda name: object(),
        profile_path=profile,
    )

    python = next(c for c in checks if c.name == "python")
    assert python.status == "FAIL"


def test_incomplete_tool_profile_is_warn_not_ok(tmp_path):
    root = make_install_root(tmp_path)
    profile = write_profile(root, '{"capabilities": {}}')
    from adapters.doctor import check_all

    checks = check_all(
        valid_paths(root),
        root,
        version=(3, 11),
        find_spec=lambda name: object(),
        profile_path=profile,
    )

    tool_profile = next(c for c in checks if c.name == "tool_profile")
    assert tool_profile.status == "WARN"


def test_renderer_ok_when_only_patchright_present(tmp_path):
    root = make_install_root(tmp_path)
    profile = write_profile(root, '{"capabilities": {}}')
    from adapters.doctor import check_all

    def find_spec(name):
        if name in {"weasyprint", "googleapiclient"}:
            return None
        return object()

    checks = check_all(
        valid_paths(root),
        root,
        version=(3, 11),
        find_spec=find_spec,
        profile_path=profile,
    )

    renderer = next(c for c in checks if c.name == "renderer")
    assert renderer.status == "OK"


def test_doctor_cli_json(tmp_path):
    root = make_install_root(tmp_path)
    write_profile(root, (REPO_ROOT / "adapters" / "tool-profile.json").read_text(encoding="utf-8"))
    result = subprocess.run(
        [
            sys.executable,
            "adapters/doctor.py",
            "--root",
            str(root),
            "--json",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    data = json.loads(result.stdout)
    assert data
    assert all({"name", "status", "detail"} <= set(item) for item in data)
    statuses = {item["name"]: item["status"] for item in data}
    assert statuses["python"] == "OK"
    assert statuses["paths"] == "OK"
    assert statuses["tool_profile"] == "OK"
