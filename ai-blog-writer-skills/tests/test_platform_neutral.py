"""Tests for the platform-neutral adapter layer (Task 2).

These tests only validate the NEW neutral layer. They do not modify or assert
on professional content; original test suite remains the authority for the
writing engine.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_neutral_entrypoints_exist():
    assert (ROOT / "SKILL.md").is_file()
    assert (ROOT / "AGENTS.md").is_file()
    assert (ROOT / "docs" / "EXECUTION_PROTOCOL.md").is_file()
    frontmatter = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
    assert "name: ai-blog-writer-skills" in frontmatter
    for host_specific_field in ("argument-hint:", "compatibility:", "user-invocable:"):
        assert host_specific_field not in frontmatter


def test_execution_protocol_covers_nine_elements_and_two_modes():
    text = (ROOT / "docs" / "EXECUTION_PROTOCOL.md").read_text(encoding="utf-8")
    for heading in (
        "## 1. 输入参数",
        "## 2. 任务目标",
        "## 3. 上下文要求",
        "## 4. 工具需求",
        "## 5. 执行步骤",
        "## 6. 输出格式",
        "## 7. 质量标准",
        "## 8. 失败处理",
        "## 9. 任务交接规范",
        "### 5.2 模式 A — 多 Agent",
        "### 5.3 模式 B — 单 Agent",
    ):
        assert heading in text, f"missing protocol section: {heading}"
    for marker in ("[ROLE:", "[HANDOFF:", "DEGRADED:", ">=90", "zero-P0"):
        assert marker in text, f"missing protocol marker: {marker}"


def test_variable_map_has_canonical_names():
    data = _load_json("adapters/variable-map.json")
    assert set(data["canonical"]) >= {
        "BLOG_SKILL_ROOT", "BLOG_SKILLS_DIR", "BLOG_SCRIPT_DIR", "BLOG_RUNTIME_DIR",
        "BLOG_REFERENCE_ROOT", "BLOG_TEMPLATE_ROOT",
    }
    assert "legacy_aliases" not in data
    assert {"workbuddy", "kimi", "qoder", "generic"} <= set(data["platforms"])


def test_agent_bindings_preserve_all_five_roles_and_both_modes():
    data = _load_json("adapters/agent-bindings.json")
    roles = {r["id"] for r in data["roles"]}
    assert roles == {
        "blog-researcher", "blog-writer", "blog-seo", "blog-reviewer", "blog-translator",
    }
    for role in data["roles"]:
        assert (ROOT / role["contract"]).is_file()
        assert (ROOT / role["instruction"]).is_file()
    reviewer = next(r for r in data["roles"] if r["id"] == "blog-reviewer")
    assert reviewer["blocking"] is True
    assert reviewer["minimum_score"] == 90
    assert len(data["multi-agent"]["bindings"]) == 5
    seq = [s["role"] for s in data["single-agent"]["sequence"]]
    assert len(seq) == 5 and len(set(seq)) == 5


def test_role_contracts_reference_original_full_instructions():
    for role in ("blog-researcher", "blog-writer", "blog-seo", "blog-reviewer", "blog-translator"):
        text = (ROOT / "roles" / f"{role}.md").read_text(encoding="utf-8")
        assert f"agents/{role}.md" in text
        assert "必须全文读取" in text
        assert "## 输出格式" in text
        assert "## 失败与降级" in text
        assert "## 交接" in text


def test_capability_matrix_matches_role_bindings():
    caps = _load_json("adapters/capabilities.json")
    bindings = _load_json("adapters/agent-bindings.json")
    for role in bindings["roles"]:
        assert role["capabilities"] == caps["role_capability_matrix"][role["id"]]
    assert "subagent" in caps["capabilities"]


def test_skill_registry_covers_all_skill_directories():
    text = (ROOT / "docs" / "SKILL_REGISTRY.md").read_text(encoding="utf-8")
    skills = sorted(p.name for p in (ROOT / "skills").iterdir()
                    if p.is_dir() and (p / "SKILL.md").is_file())
    assert len(skills) == 32
    for skill in skills:
        assert f"`{skill}/SKILL.md`" in text or f"`skills/{skill}/SKILL.md`" in text


def test_resolve_outputs_absolute_paths_only(tmp_path: Path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "adapters" / "resolve.py"),
         "--platform", "workbuddy", "--root", str(ROOT), "--format", "env"],
        capture_output=True, text=True, check=True,
    )
    lines = dict(line.split("=", 1) for line in result.stdout.strip().splitlines())
    assert len(lines) == 6
    for key, value in lines.items():
        assert key.startswith("BLOG_")
        assert Path(value).is_absolute(), f"{key} is not absolute: {value}"
    assert Path(lines["BLOG_SCRIPT_DIR"], "blog_preflight.py").is_file()
    assert Path(lines["BLOG_REFERENCE_ROOT"], "blog-delivery-contract.md").is_file()


def test_resolve_rejects_nonabsolute_root():
    result = subprocess.run(
        [sys.executable, str(ROOT / "adapters" / "resolve.py"),
         "--platform", "qoder", "--root", "relative/path", "--format", "env"],
        capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "absolute" in result.stderr.lower()


@pytest.mark.parametrize("platform", ["workbuddy", "kimi", "qoder", "generic"])
def test_resolve_ignores_legacy_platform_argument(platform):
    def resolve(with_platform: str) -> dict:
        result = subprocess.run(
            [sys.executable, str(ROOT / "adapters" / "resolve.py"),
             "--platform", with_platform, "--root", str(ROOT), "--format", "json"],
            capture_output=True, text=True, check=True,
        )
        return json.loads(result.stdout)

    assert resolve(platform) == resolve("another-agent")
