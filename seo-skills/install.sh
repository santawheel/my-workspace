#!/usr/bin/env bash
# Universal installer for the Universal SEO Skills package.
# Installs into an arbitrary agent's skills directory, with no dependency on
# any specific agent platform and no writes to platform-private directories.
set -euo pipefail

PKG_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
TARGET="${1:-${SEO_SKILLS_DIR:-}}"

if [[ -z "$TARGET" ]]; then
  echo "Usage: install.sh <agent-skills-dir>" >&2
  echo "  Example: install.sh ~/.config/qoder/skills" >&2
  echo "  Or set SEO_SKILLS_DIR=<dir> and run with no arguments." >&2
  exit 2
fi

# Normalise to an absolute path so SKILL_DIR stays valid after cwd changes.
case "$TARGET" in
  /*) ;;
  *) TARGET="$(CDPATH= cd -- "$TARGET" 2>/dev/null && pwd -P)" || {
       echo "Target directory does not exist: $TARGET" >&2; echo "Create it first: mkdir -p <dir>" >&2; exit 2;
     } ;;
esac

case "$TARGET" in
  /|"$HOME") echo "Refusing to install into a broad root directory." >&2; exit 2 ;;
esac

mkdir -p "$TARGET/skills" "$TARGET/agents" "$TARGET/scripts" "$TARGET/schema" "$TARGET/data"
cp -R "$PKG_DIR/skills/." "$TARGET/skills/"
cp -R "$PKG_DIR/agents/." "$TARGET/agents/"
cp -R "$PKG_DIR/scripts/." "$TARGET/scripts/"
cp -R "$PKG_DIR/schema/." "$TARGET/schema/"
cp -R "$PKG_DIR/data/." "$TARGET/data/"
cp "$PKG_DIR/requirements.txt" "$TARGET/requirements.txt"
cp "$PKG_DIR/runtime-plugin.json" "$TARGET/runtime-plugin.json"
cp "$PKG_DIR/LICENSE" "$TARGET/LICENSE"
chmod +x "$TARGET/scripts/seo" 2>/dev/null || true

# Set SKILL_DIR to the target root so skill scripts can locate the runtime.
# We do not modify the user's shell profile; callers set it in their agent config.
echo "Installed Universal SEO Skills into: $TARGET"
echo "Skills: $(find "$TARGET/skills" -name SKILL.md | wc -l | tr -d ' ')"
echo "Agents: $(find "$TARGET/agents" -name '*.md' | wc -l | tr -d ' ')"
echo ""
echo "Next steps:"
echo "  1. Set SKILL_DIR=$TARGET in your agent's environment/skill config."
echo "  2. Run: \"\${SKILL_DIR}/scripts/seo\" doctor"
echo "  3. Trigger a skill with natural language, e.g. 'Audit SEO for https://example.com'."
