import json
import shlex
import subprocess
import sys
from pathlib import Path

EXPECTED_KEYS = {
    "BLOG_SKILL_ROOT",
    "BLOG_SKILLS_DIR",
    "BLOG_SCRIPT_DIR",
    "BLOG_RUNTIME_DIR",
    "BLOG_REFERENCE_ROOT",
    "BLOG_TEMPLATE_ROOT",
}

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_install_root(base: Path, name: str = "install") -> Path:
    root = base / name
    for relative in (
        "skills/blog",
        "skills/blog/references",
        "skills/blog/templates",
        "scripts",
    ):
        (root / relative).mkdir(parents=True, exist_ok=True)
    return root


def test_resolve_paths_returns_six_absolute_blog_variables(tmp_path):
    root = make_install_root(tmp_path)
    from adapters.bootstrap import resolve_paths

    paths = resolve_paths(root)
    assert set(paths) == EXPECTED_KEYS
    assert all(Path(value).is_absolute() for value in paths.values())
    assert paths["BLOG_SKILL_ROOT"] == str(root / "skills" / "blog")
    assert paths["BLOG_SCRIPT_DIR"] == str(root / "scripts")


def test_cache_lands_in_runtime_home_not_install_dir(tmp_path):
    root = make_install_root(tmp_path)
    runtime_home = tmp_path / "home"
    from adapters.bootstrap import cache_path, ensure_paths

    before = {str(p.relative_to(root)) for p in root.rglob("*")}
    root.chmod(0o555)
    try:
        cache = cache_path(root, runtime_home)
        paths = ensure_paths(root, runtime_home)
    finally:
        root.chmod(0o755)

    assert runtime_home in cache.parents
    assert cache.exists()
    assert paths["BLOG_SKILL_ROOT"] == str(root / "skills" / "blog")
    after = {str(p.relative_to(root)) for p in root.rglob("*")}
    assert after == before


def test_stale_cache_is_rebuilt_for_new_install_root(tmp_path):
    first = make_install_root(tmp_path, "first")
    second = make_install_root(tmp_path, "second")
    runtime_home = tmp_path / "home"
    from adapters.bootstrap import ensure_paths

    ensure_paths(first, runtime_home)
    ensure_paths(second, runtime_home)

    caches = sorted((runtime_home / "runtime").glob("paths-*.json"))
    assert len(caches) == 2
    payloads = [json.loads(c.read_text(encoding="utf-8")) for c in caches]
    assert {p["install_root"] for p in payloads} == {
        str(first.resolve()),
        str(second.resolve()),
    }


def test_bootstrap_cli_json_format(tmp_path):
    root = make_install_root(tmp_path)
    result = subprocess.run(
        [sys.executable, "adapters/bootstrap.py", "--root", str(root), "--format", "json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert EXPECTED_KEYS <= set(data)


def test_bootstrap_cli_rejects_relative_root():
    result = subprocess.run(
        [sys.executable, "adapters/bootstrap.py", "--root", "relative/path", "--format", "env"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "absolute" in result.stderr.lower()


def test_corrupt_cache_is_rebuilt(tmp_path):
    root = make_install_root(tmp_path)
    home = tmp_path / "home"
    from adapters.bootstrap import cache_path, ensure_paths

    cache = cache_path(root, home)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text("{broken json", encoding="utf-8")

    paths = ensure_paths(root, home)

    assert paths["BLOG_SKILL_ROOT"] == str(root / "skills" / "blog")
    assert json.loads(cache.read_text(encoding="utf-8"))["paths"] == paths


def test_resolve_cli_delegates_to_bootstrap(tmp_path):
    root = make_install_root(tmp_path)
    home = tmp_path / "home"
    result = subprocess.run(
        [
            sys.executable,
            "adapters/resolve.py",
            "--platform",
            "generic",
            "--root",
            str(root),
            "--runtime-home",
            str(home),
            "--format",
            "json",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert EXPECTED_KEYS <= set(data)
    assert data["BLOG_RUNTIME_DIR"].startswith(str(home.resolve()))


def test_bootstrap_shell_format_quotes_metacharacters(tmp_path):
    root = make_install_root(tmp_path, "install $(id)")
    home = tmp_path / "home"
    result = subprocess.run(
        [
            sys.executable,
            "adapters/bootstrap.py",
            "--root",
            str(root),
            "--runtime-home",
            str(home),
            "--format",
            "shell",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "export BLOG_SKILL_ROOT=" + shlex.quote(str(root / "skills" / "blog")) in result.stdout
    assert 'export BLOG_SKILL_ROOT="' not in result.stdout


def test_ensure_paths_rejects_relative_root():
    from adapters.bootstrap import ensure_paths

    try:
        ensure_paths(Path("relative/root"))
    except ValueError as exc:
        assert "absolute" in str(exc)
    else:
        raise AssertionError("ensure_paths accepted a relative root")


def test_resolve_wrapper_matches_ensure_paths(tmp_path):
    root = make_install_root(tmp_path)
    home = tmp_path / "home"
    from adapters.bootstrap import ensure_paths
    from adapters.resolve import resolve

    assert resolve(root, str(home / "runtime")) == ensure_paths(root, home)
