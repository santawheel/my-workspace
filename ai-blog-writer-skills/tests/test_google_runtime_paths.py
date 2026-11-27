import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOOGLE_AUTH = ROOT / "skills" / "blog-google" / "scripts" / "google_auth.py"


def load_google_auth():
    spec = importlib.util.spec_from_file_location("google_auth_under_test", GOOGLE_AUTH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_google_auth_uses_runtime_dir_override(tmp_path, monkeypatch):
    runtime = tmp_path / "runtime"
    monkeypatch.setenv("BLOG_RUNTIME_DIR", str(runtime))
    monkeypatch.delenv("BLOG_GOOGLE_CONFIG_DIR", raising=False)

    module = load_google_auth()

    assert module.config_path() == runtime / "google" / "google-api.json"
    assert module.token_path() == runtime / "google" / "oauth-token.json"


def test_google_auth_explicit_override_wins(tmp_path, monkeypatch):
    explicit = tmp_path / "secrets"
    monkeypatch.setenv("BLOG_GOOGLE_CONFIG_DIR", str(explicit))
    monkeypatch.setenv("BLOG_RUNTIME_DIR", str(tmp_path / "runtime"))

    module = load_google_auth()

    assert module.config_path() == explicit / "google-api.json"
    assert module.token_path() == explicit / "oauth-token.json"
