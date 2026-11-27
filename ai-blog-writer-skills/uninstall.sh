#!/usr/bin/env bash
set -euo pipefail

if [ "${1:-}" = "--dest" ]; then
  DEST="${2:?--dest requires a directory}"
  DEST="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$DEST")"
  HOME_DIR="${AI_BLOG_WRITER_HOME:-${BLOG_SKILLS_HOME:-${HOME}/.ai-blog-writer-skills}}"
  HOME_DIR="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$HOME_DIR")"
  mkdir -p "$HOME_DIR"
  LOCK_DIR="$HOME_DIR/.ai-blog-writer-skills.lock"
  attempt=0
  until mkdir "$LOCK_DIR" 2>/dev/null; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 20 ]; then
      echo "ERROR: runtime lock is held: $LOCK_DIR" >&2
      exit 3
    fi
    sleep 0.1
  done
  trap 'rmdir "$LOCK_DIR" 2>/dev/null || true' EXIT
  OWNER_FILE="$DEST/.ai-blog-writer-skills-owner.json"
  if [ ! -f "$OWNER_FILE" ]; then
    echo "ERROR: refusing to remove $DEST: owner manifest is missing" >&2
    exit 2
  fi
  OWNER="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["owner"])' "$OWNER_FILE" 2>/dev/null || true)"
  if [ "$OWNER" != "ai-blog-writer-skills" ]; then
    echo "ERROR: refusing to remove $DEST: owner is not ai-blog-writer-skills" >&2
    exit 2
  fi
  python3 - "$DEST" "$OWNER_FILE" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
owner_file = Path(sys.argv[2])
payload = json.loads(owner_file.read_text(encoding="utf-8"))
files = payload.get("files")
if not isinstance(files, dict):
    print("ERROR: refusing to remove: owner manifest has no file ledger", file=sys.stderr)
    raise SystemExit(2)

modified = []
for relative, expected in files.items():
    path = root / relative
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        modified.append(relative)

added = []
for path in root.rglob("*"):
    if not path.is_file():
        continue
    relative = path.relative_to(root).as_posix()
    if relative in files or relative == owner_file.name:
        continue
    if "__pycache__" in path.parts or path.suffix == ".pyc":
        continue
    added.append(relative)

if modified or added:
    if modified:
        print("ERROR: refusing to remove: modified files: " + ", ".join(sorted(modified)[:10]), file=sys.stderr)
    if added:
        print("ERROR: refusing to remove: user-added files: " + ", ".join(sorted(added)[:10]), file=sys.stderr)
    raise SystemExit(2)
PY
  BACKUP="$HOME_DIR/backups/$(date +%Y%m%d-%H%M%S)-$$"
  mkdir -p "$(dirname "$BACKUP")"
  cp -a "$DEST" "$BACKUP"
  rm -rf "$DEST"
  echo "Uninstalled ai-blog-writer-skills from $DEST (backup: $BACKUP)"
  exit 0
fi

# ai-blog-writer-skills uninstaller
# Removes verified package-owned files and preserves unknown or edited content.
#
#   bash uninstall.sh [--force-adopt]
#
#   --force-adopt  Also remove installed files that were edited after install.
#                  Each edited file is first copied to
#                  ${BLOG_SKILLS_HOME:-~/.ai-blog-writer-skills}/ai-blog-writer-skills-backups/<timestamp>/.

# The ownership engine prints "refusing symlinked path component <path>" for a
# symlinked profile directory. Older installed copies of the engine print the
# cryptic "unsafe parent at skills: Not a directory"; rewrite that into the
# same clear message so users always see which directory is the problem.
run_ownership_engine() {
    local errors status=0
    errors="$(mktemp -t ai-blog-writer-skills-ownership-err.XXXXXX)"
    python3 "$@" 2>"${errors}" || status=$?
    if [ -s "${errors}" ]; then
        sed -E \
            -e 's#ERROR: installation path has an unsafe parent at ([^:]+): Not a directory#ERROR: refusing symlinked path component \1 (a directory in the install profile is a symlink, not a real directory)#' \
            -e 's#ERROR: install profile path has an unsafe ancestor at ([^:]+): Not a directory#ERROR: refusing symlinked path component \1#' \
            "${errors}" >&2
    fi
    rm -f "${errors}"
    return "${status}"
}

main() {
    local SKILLS_HOME="${BLOG_SKILLS_HOME:-${HOME}/.ai-blog-writer-skills}"
    local SKILL_DIR="${SKILLS_HOME}/skills"
    local AGENT_DIR="${SKILLS_HOME}/agents"
    local MANIFEST="${SKILLS_HOME}/ai-blog-writer-skills-manifest.txt"
    local SCRIPT_DIR
    local FORCE_ADOPT=0
    local package_skills=(
        "blog-analyze" "blog-audio" "blog-audit" "blog-brand" "blog-brief"
        "blog-calendar" "blog-cannibalization" "blog-chart" "blog-cluster"
        "blog-decay" "blog-discourse" "blog-factcheck" "blog-flow" "blog-geo"
        "blog-google" "blog-image" "blog-locale-audit" "blog-localize"
        "blog-multilingual" "blog-notebooklm" "blog-outline" "blog-persona"
        "blog-repurpose" "blog-rewrite" "blog-schema" "blog-seo-check"
        "blog-strategy" "blog-style" "blog-taxonomy" "blog-translate"
        "blog-write"
    )
    local helper_scripts=(
        "analyze_blog.py" "blog_preflight.py" "blog_render.py" "blog_hygiene.py" "cognitive_load.py"
        "discourse_research.py" "generate_hero.py" "load_untrusted_root.py"
        "lint_prose.py" "sync_flow.py"
        "ai_citation_score.py" "content_decay.py" "quality_gate.py" "style_learn.py"
        "check_google_currentness.py" "check_secrets.py" "consistency_check.py" "dependency_smoke.py"
        "installer_ownership.py" "sync_google_updates.py" "validate_public_release.py"
    )
    local agent_files=(
        "blog-researcher.md" "blog-reviewer.md" "blog-seo.md"
        "blog-translator.md" "blog-writer.md"
    )

    # Retain the explicit package inventories for cross-platform sync checks and
    # legacy review. The ownership engine below never applies a wildcard delete.
    : "${SKILL_DIR}" "${AGENT_DIR}" "${package_skills[*]}" "${helper_scripts[*]}" "${agent_files[*]}"

    local arg
    for arg in "$@"; do
        case "${arg}" in
            --force-adopt) FORCE_ADOPT=1 ;;
            -h|--help)
                sed -n '/^# ai-blog-writer-skills uninstaller/,/^$/p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
                return 0
                ;;
            *)
                echo "ERROR: unknown option: ${arg} (supported: --force-adopt, --help)" >&2
                return 2
                ;;
        esac
    done

    if [ -f "${BASH_SOURCE[0]:-}" ] && [ -d "$(dirname "${BASH_SOURCE[0]}")/skills/blog" ]; then
        SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    else
        SCRIPT_DIR=""
    fi

    echo "=== Uninstalling ai-blog-writer-skills ==="
    echo ""

    if ! command -v python3 &>/dev/null; then
        echo "ERROR: python3 3.11+ is required for ownership-safe uninstall." >&2
        echo "  On macOS install a current Python (for example: brew install python@3.12) and open a new terminal." >&2
        return 1
    fi

    if [ ! -e "${MANIFEST}" ] && [ ! -L "${MANIFEST}" ]; then
        echo "  No installation manifest found at ${MANIFEST}."
        echo "  Nothing was removed: this uninstaller only deletes files that a manifest proves it installed."
        echo "  - Installed as a plugin? Remove it with your platform uninstall command."
        echo "  - Installed by an older release, or the manifest was deleted? Files under ${SKILLS_HOME}/skills/blog*,"
        echo "    ${SKILLS_HOME}/agents/blog-*.md and ${SKILLS_HOME}/scripts/ are left untouched. Review them yourself"
        echo "    before deleting anything; a name prefix alone does not prove ownership."
        return 0
    fi

    local OWNERSHIP_ENGINE
    # Bash 3.2 treats an empty array as unset under nounset. Keep the
    # required command arguments in this array for standalone removal too.
    local OWNERSHIP_ARGS=(
        uninstall --profile "${SKILLS_HOME}" --manifest "${MANIFEST}"
    )
    if [ "${FORCE_ADOPT}" = "1" ]; then
        OWNERSHIP_ARGS+=(--force-adopt)
    fi
    if [ -n "${SCRIPT_DIR}" ] && [ -f "${SCRIPT_DIR}/scripts/installer_ownership.py" ]; then
        OWNERSHIP_ENGINE="${SCRIPT_DIR}/scripts/installer_ownership.py"
        OWNERSHIP_ARGS+=(--legacy-inventory "${SCRIPT_DIR}/data/legacy-install-ownership.json")
    elif [ -f "${SKILLS_HOME}/scripts/installer_ownership.py" ]; then
        OWNERSHIP_ENGINE="${SKILLS_HOME}/scripts/installer_ownership.py"
    else
        echo "ERROR: ownership engine is unavailable; use uninstall.sh from the complete reviewed repository." >&2
        return 1
    fi

    run_ownership_engine "${OWNERSHIP_ENGINE}" "${OWNERSHIP_ARGS[@]}"

    echo "  Shared Google credentials under ~/.config/ai-blog-writer-skills were left intact."
    echo ""
    echo "=== ai-blog-writer-skills uninstalled ==="
    echo ""
    echo "Reload your Agent Skills runtime to complete removal."
}

main "$@"
