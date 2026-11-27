from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def frontmatter_name(text: str) -> str:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return ""


def test_root_skill_frontmatter_declares_new_discovery_name():
    text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert frontmatter_name(text) == "ai-blog-writer-skills"
