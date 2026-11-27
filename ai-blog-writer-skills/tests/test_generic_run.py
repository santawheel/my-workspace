import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_install_root(base: Path) -> Path:
    root = base / "install"
    for relative in ("skills/blog", "skills/blog/references", "skills/blog/templates", "scripts", "brain/scripts"):
        (root / relative).mkdir(parents=True, exist_ok=True)
    return root


def invoke(root: Path, script: str, *extra: str, runtime_home: Path | None = None) -> subprocess.CompletedProcess:
    args = [sys.executable, "adapters/run.py", "--root", str(root)]
    if runtime_home is not None:
        args += ["--runtime-home", str(runtime_home)]
    args += ["--", script, *extra]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True)


def test_run_injects_blog_variables(tmp_path):
    root = make_install_root(tmp_path)
    probe = root / "scripts" / "probe.py"
    probe.write_text(
        'import os\nprint(os.environ["BLOG_SKILL_ROOT"])\n',
        encoding="utf-8",
    )

    result = invoke(root, "scripts/probe.py", runtime_home=tmp_path / "home")

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(root / "skills" / "blog")


def test_run_injects_review_state_dir(tmp_path):
    root = make_install_root(tmp_path)
    probe = root / "scripts" / "review_probe.py"
    probe.write_text(
        'import os\nprint(os.environ["BLOG_REVIEW_STATE_DIR"])\n',
        encoding="utf-8",
    )

    result = invoke(root, "scripts/review_probe.py", runtime_home=tmp_path / "home")

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str((tmp_path / "home" / "runtime" / "review-nonces").resolve())


def test_run_defaults_cwd_to_caller(tmp_path):
    root = make_install_root(tmp_path)
    probe = root / "scripts" / "cwd_probe.py"
    probe.write_text("from pathlib import Path\nprint(Path.cwd())\n", encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "adapters" / "run.py"),
            "--root", str(root),
            "--runtime-home", str(tmp_path / "home"),
            "--", "scripts/cwd_probe.py",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(tmp_path.resolve())


def test_run_rejects_script_outside_trusted_roots(tmp_path):
    root = make_install_root(tmp_path)
    outside = tmp_path / "evil.py"
    outside.write_text("print('bad')\n", encoding="utf-8")

    result = invoke(root, str(outside), runtime_home=tmp_path / "home")

    assert result.returncode != 0
    assert "outside trusted roots" in result.stderr


def test_run_rejects_relative_parent_escape(tmp_path):
    root = make_install_root(tmp_path)
    (tmp_path / "outside.py").write_text("print('bad')\n", encoding="utf-8")

    result = invoke(root, "../outside.py", runtime_home=tmp_path / "home")

    assert result.returncode != 0
    assert "outside trusted roots" in result.stderr


def test_run_rejects_symlink_outside_trusted_roots(tmp_path):
    root = make_install_root(tmp_path)
    outside = tmp_path / "outside.py"
    outside.write_text("print('bad')\n", encoding="utf-8")
    link = root / "scripts" / "link.py"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        return

    result = invoke(root, "scripts/link.py", runtime_home=tmp_path / "home")

    assert result.returncode != 0
    assert "outside trusted roots" in result.stderr


def test_run_propagates_returncode(tmp_path):
    root = make_install_root(tmp_path)
    failing = root / "scripts" / "failing.py"
    failing.write_text("import sys\nsys.exit(7)\n", encoding="utf-8")

    result = invoke(root, "scripts/failing.py", runtime_home=tmp_path / "home")

    assert result.returncode == 7


def test_run_uses_install_root_for_relative_script(tmp_path):
    root = make_install_root(tmp_path)
    probe = root / "brain" / "scripts" / "probe.py"
    probe.write_text("print('brain-ok')\n", encoding="utf-8")

    result = invoke(root, "brain/scripts/probe.py", runtime_home=tmp_path / "home")

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "brain-ok"
