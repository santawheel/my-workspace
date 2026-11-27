#!/usr/bin/env bash
set -euo pipefail

if [ "${1:-}" = "--dest" ]; then
  DEST="${2:?--dest requires a directory}"
  HOME_DIR="${AI_BLOG_WRITER_HOME:-${BLOG_SKILLS_HOME:-${HOME}/.ai-blog-writer-skills}}"
  shift 2
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --home) HOME_DIR="${2:?--home requires a directory}"; shift 2 ;;
      *) echo "ERROR: unknown option: $1 (supported: --dest, --home)" >&2; exit 2 ;;
    esac
  done
  DEST="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$DEST")"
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
  SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  OWNER_FILE="$DEST/.ai-blog-writer-skills-owner.json"
  if [ -d "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ] && [ ! -f "$OWNER_FILE" ]; then
    echo "ERROR: refusing to install into non-empty directory without an owner manifest: $DEST" >&2
    exit 2
  fi
  python3 - "$DEST" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1])
links = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_symlink()]
if links:
    print("ERROR: refusing to install: symlinks in destination: " + ", ".join(sorted(links)[:10]), file=sys.stderr)
    raise SystemExit(2)
PY
  if [ -f "$OWNER_FILE" ]; then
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
    print("ERROR: refusing to install: owner manifest has no file ledger", file=sys.stderr)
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
        print("ERROR: refusing to install: modified files: " + ", ".join(sorted(modified)[:10]), file=sys.stderr)
    if added:
        print("ERROR: refusing to install: user-added files: " + ", ".join(sorted(added)[:10]), file=sys.stderr)
    raise SystemExit(2)
PY
  fi
  mkdir -p "$DEST"
  tar --exclude='./.git' --exclude='./.superpowers' --exclude='./__pycache__' --exclude='./.pytest_cache' -cf - -C "$SRC" . | tar -xf - -C "$DEST"
  python3 "$DEST/adapters/bootstrap.py" --root "$DEST" --runtime-home "$HOME_DIR" --format json >/dev/null
  echo "doctor:"
  python3 "$DEST/adapters/doctor.py" --root "$DEST" || true
  python3 - "$DEST" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
files = {}
for path in sorted(root.rglob("*")):
    if not path.is_file():
        continue
    relative = path.relative_to(root).as_posix()
    if relative == ".ai-blog-writer-skills-owner.json" or "__pycache__" in path.parts or path.suffix == ".pyc":
        continue
    files[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
payload = {"owner": "ai-blog-writer-skills", "version": "2.3.2", "files": files}
(root / ".ai-blog-writer-skills-owner.json").write_text(
    json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
PY
  echo "Installed ai-blog-writer-skills -> $DEST"
  exit 0
fi

# ai-blog-writer-skills installer
# Installs the blog skill ecosystem to ${BLOG_SKILLS_HOME:-~/.ai-blog-writer-skills}/skills/ and .../agents/
#
# Verified local install:
#   bash install.sh [--force-adopt]
# Download and verify this file with the README checksum instructions first.
# Set BLOG_REF to a full commit SHA (preferred) or a release tag: the
# cloned revision supplies the installer that does the work, so the digest of
# this wrapper alone does not pin what runs.
#
#   --force-adopt           Replace installed files that were edited after
#                           install. Each one is first copied to
#                           ${BLOG_SKILLS_HOME:-~/.ai-blog-writer-skills}/ai-blog-writer-skills-backups/<timestamp>/.
#   BLOG_SKIP_PIP=1  Skip the optional Python dependency step.
# Source: https://raw.githubusercontent.com/xiaohongaiweno/my-workspace/main/ai-blog-writer-skills/install.sh

TEMP_DIR=""
INSTALL_STATS_FILE=""
readonly BLOG_VERSION="2.3.2"

count_files() {
    local path="$1"
    [ -d "${path}" ] || {
        echo 0
        return
    }
    find "${path}" -type d -name '__pycache__' -prune -o -type f ! -name '*.pyc' -print | wc -l | tr -d ' '
}

print_commands() {
    local skill_md="$1"
    if [ ! -f "${skill_md}" ]; then
        return
    fi
    # Table cells escape a literal pipe as \| (for example "[generate\|edit]").
    # Protect those with a placeholder before splitting on the real columns.
    awk '
        /^\| `\/blog / {
            line = $0
            gsub(/\\[|]/, "\001", line)
            split(line, cells, "|")
            cmd = cells[2]
            desc = cells[3]
            gsub(/`/, "", cmd)
            gsub(/\001/, "|", cmd)
            gsub(/\001/, "|", desc)
            gsub(/^[ \t]+|[ \t]+$/, "", cmd)
            gsub(/^[ \t]+|[ \t]+$/, "", desc)
            printf "    %-38s %s\n", cmd, desc
        }
    ' "${skill_md}"
}

print_python_help() {
    cat <<'HELP'
  How to get Python 3.11 or newer:
    macOS: the stock /usr/bin/python3 from Apple's command line tools is too old (3.9 or older).
           Install a current Python, for example:  brew install python@3.12
           (or use the python.org installer, or: uv python install 3.12),
           then open a NEW terminal and check that `python3 --version` shows 3.11+.
    Linux: install it with your package manager, for example
           sudo apt install python3.12   or   sudo dnf install python3.12
    If a newer interpreter is already installed under another name (python3.12),
    put its directory first on PATH so that `python3` resolves to it, then re-run.
HELP
}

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

install_payload() {
    local source_dir="$1" profile_dir="$2" manifest="$3" stats="$4" force_adopt="$5"
    local force_args=()
    if [ "${force_adopt}" = "1" ]; then
        force_args=(--force-adopt)
    fi
    # Preserve the public standalone payload contracts for audit tests:
    # ${SKILL_DIR}/blog/data/google-updates.json
    # scripts/*.py
    run_ownership_engine "${source_dir}/scripts/installer_ownership.py" install \
        --source "${source_dir}" \
        --profile "${profile_dir}" \
        --manifest "${manifest}" \
        --stats "${stats}" \
        --version "${BLOG_VERSION}" \
        --legacy-inventory "${source_dir}/data/legacy-install-ownership.json" \
        ${force_args[@]+"${force_args[@]}"}
}

# Optional Python dependencies. Uses the same interpreter that was version
# checked (python3 -m pip, never a stray pip3), never sudo, and never
# --break-system-packages. Failure is a warning: the install itself is complete.
install_python_dependencies() {
    local requirements="$1"
    [ -f "${requirements}" ] || return 0
    if [ "${BLOG_SKIP_PIP:-}" = "1" ]; then
        echo "→ Skipping Python dependencies (BLOG_SKIP_PIP=1)."
        return 0
    fi
    if ! python3 -m pip --version &>/dev/null; then
        echo "→ Skipping Python dependencies: pip is not available for $(command -v python3)."
        echo "  Install them later in a virtual environment (see below)."
        print_venv_help
        return 0
    fi
    echo "→ Installing Python dependencies..."
    local pip_args=(--quiet -r "${requirements}")
    local in_venv=0
    if python3 -c 'import sys; raise SystemExit(0 if sys.prefix != sys.base_prefix else 1)' >/dev/null 2>&1; then
        in_venv=1
    else
        pip_args=(--user "${pip_args[@]}")
    fi
    local pip_log
    pip_log="$(mktemp -t ai-blog-writer-skills-pip-XXXXXX.log)"
    if python3 -m pip install "${pip_args[@]}" 2>"${pip_log}"; then
        rm -f "${pip_log}"
        if [ "${in_venv}" = "0" ]; then
            echo "  Installed into your user site-packages (pip --user), not system-wide."
        fi
        return 0
    fi
    echo "  WARNING: pip install failed. The skills are installed; only the optional Python extras are missing."
    echo "  Log: ${pip_log}"
    echo "  First error: $(head -n1 "${pip_log}" 2>/dev/null || echo '(empty)')"
    if grep -qi "externally-managed-environment" "${pip_log}" 2>/dev/null; then
        echo "  This Python is externally managed (PEP 668), so pip refuses to install into it."
    fi
    print_venv_help
}

print_venv_help() {
    echo "  Install the extras in a virtual environment instead (never with sudo):"
    echo "    python3 -m venv ~/.ai-blog-writer-skills-venv"
    echo "    ~/.ai-blog-writer-skills-venv/bin/python -m pip install -r requirements.txt"
    echo "  Run the helper scripts with ~/.ai-blog-writer-skills-venv/bin/python, or activate it first."
    echo "  To skip this step on later runs: BLOG_SKIP_PIP=1 ./install.sh"
}

main() {
    local SKILLS_HOME="${BLOG_SKILLS_HOME:-${HOME}/.ai-blog-writer-skills}"
    local SKILL_DIR="${SKILLS_HOME}/skills"
    local PROFILE_DIR="${SKILLS_HOME}"
    local MANIFEST="${PROFILE_DIR}/ai-blog-writer-skills-manifest.txt"
    local SCRIPT_DIR
    local FORCE_ADOPT=0

    echo ""
    echo "  ╔══════════════════════════════════════╗"
    echo "  ║         ai-blog-writer-skills Installer        ║"
    echo "  ║  Blog Content Engine ║"
    echo "  ╚══════════════════════════════════════╝"
    echo ""
    echo "  Release: ${BLOG_VERSION}"
    echo ""

    if [ -f "${BASH_SOURCE[0]:-}" ] && [ -d "$(dirname "${BASH_SOURCE[0]}")/skills/blog" ]; then
        SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    else
        local repo="${BLOG_REPO:-xiaohongaiweno/my-workspace}"
        local ref="${BLOG_REF:-main}"
        local url="${BLOG_URL:-https://github.com/${repo}.git}"
        # Same rules as install.ps1: refuse values git could read as options or
        # alternate transports, and refs that are not plain branch/tag/SHA names.
        if ! printf '%s' "${repo}" | LC_ALL=C grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9._-]+$'; then
            echo "ERROR: BLOG_REPO must look like owner/name (got '${repo}')." >&2
            return 1
        fi
        if ! printf '%s' "${ref}" | LC_ALL=C grep -Eq '^[A-Za-z0-9][A-Za-z0-9._/+@-]*$' \
            || [[ "${ref}" == *..* || "${ref}" == */ || "${ref}" == *.lock ]]; then
            echo "ERROR: BLOG_REF must be a commit SHA, tag or branch name (got '${ref}')." >&2
            return 1
        fi
        if [[ "${url}" == -* || "${url}" == ext::* || "${url}" == fd::* ]] || printf '%s' "${url}" | LC_ALL=C grep -q '[[:cntrl:]]'; then
            echo "ERROR: BLOG_URL must be a normal git URL (got an unsafe value)." >&2
            return 1
        fi
        echo "→ Cloning ai-blog-writer-skills from ${repo} (${ref})..."
        TEMP_DIR="$(mktemp -d)"
        trap 'rm -rf "${TEMP_DIR}"' EXIT
        if ! command -v git &>/dev/null; then
            echo "ERROR: git is required to download the installer payload. Install git, or clone the repository yourself, check out the release, and run ./install.sh from the checkout." >&2
            return 1
        fi
        if ! git clone --depth 1 --branch "${ref}" -- "${url}" "${TEMP_DIR}/ai-blog-writer-skills" 2>/dev/null; then
            rm -rf "${TEMP_DIR}/ai-blog-writer-skills"
            if ! git clone -- "${url}" "${TEMP_DIR}/ai-blog-writer-skills" 2>/dev/null \
                || ! git -C "${TEMP_DIR}/ai-blog-writer-skills" checkout --detach "${ref}" >/dev/null 2>&1; then
                echo "ERROR: could not fetch ${url} at ref '${ref}'. Check the network, the repository name and that the ref exists, or clone the repository yourself, check out the ref, and run ./install.sh from the checkout." >&2
                return 1
            fi
        fi
        SCRIPT_DIR="${TEMP_DIR}/ai-blog-writer-skills"
        echo "  + checked out $(git -C "${SCRIPT_DIR}" rev-parse --short HEAD)"
        if [ "${ref}" = "main" ]; then
            echo "  Tip: set BLOG_REF to a full commit SHA (preferred) or a release tag for a pinned install."
            echo "  The revision cloned here supplies the installer that runs next; the wrapper's own digest does not cover it."
        fi
        local selected_installer="${SCRIPT_DIR}/install.sh"
        if [ -L "${selected_installer}" ] || [ ! -f "${selected_installer}" ]; then
            echo "ERROR: selected checkout does not contain a regular install.sh: ${selected_installer}" >&2
            return 1
        fi
        # The selected revision owns its payload layout and installation
        # behavior. This keeps advertised pinned refs compatible when an older
        # release predates the current ownership engine.
        bash "${selected_installer}" "$@"
        return
    fi

    # Options are validated here, by the revision that actually runs, so a
    # newer wrapper can forward options that an older release does not know.
    local arg
    for arg in "$@"; do
        case "${arg}" in
            --force-adopt) FORCE_ADOPT=1 ;;
            -h|--help)
                sed -n '/^# Verified local install:/,/^$/p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
                return 0
                ;;
            *)
                echo "ERROR: unknown option: ${arg} (supported: --force-adopt, --help)" >&2
                return 2
                ;;
        esac
    done

    if ! command -v python3 &>/dev/null; then
        echo "ERROR: python3 3.11+ is required for ownership-safe installation, and python3 was not found on PATH." >&2
        print_python_help >&2
        return 1
    fi
    if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
        local python3_version python3_path
        python3_version="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null || echo unknown)"
        python3_path="$(command -v python3)"
        echo "ERROR: python3 ${python3_version} (${python3_path}) found; python3 3.11+ is required for ownership-safe installation." >&2
        print_python_help >&2
        return 1
    fi

    if [ -L "${PROFILE_DIR}" ]; then
        echo "ERROR: refusing symlinked install profile: ${PROFILE_DIR}" >&2
        return 1
    fi
    INSTALL_STATS_FILE="$(mktemp -t ai-blog-writer-skills-install-stats.XXXXXX)"
    trap 'if [ -n "${INSTALL_STATS_FILE}" ]; then rm -f "${INSTALL_STATS_FILE}"; fi; if [ -n "${TEMP_DIR}" ]; then rm -rf "${TEMP_DIR}"; fi' EXIT
    install_payload "${SCRIPT_DIR}" "${PROFILE_DIR}" "${MANIFEST}" "${INSTALL_STATS_FILE}" "${FORCE_ADOPT}"

    local sub_skill_count agent_count root_script_count
    read -r sub_skill_count agent_count root_script_count < <(
        python3 - "${INSTALL_STATS_FILE}" <<'PY'
import json
import sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
print(data["sub_skill_count"], data["agent_count"], data["root_script_count"])
PY
    )

    install_python_dependencies "${SCRIPT_DIR}/requirements.txt"

    echo ""
    echo "  ╔══════════════════════════════════════╗"
    echo "  ║       Installation Complete!         ║"
    echo "  ╚══════════════════════════════════════╝"
    echo ""
    echo "  Installed:"
    echo "    Main skill:   blog/ (orchestrator + $(count_files "${SKILL_DIR}/blog/references") references + $(count_files "${SKILL_DIR}/blog/templates") templates)"
    echo "    Sub-skills:   ${sub_skill_count} installed"
    echo "    Agents:       ${agent_count} specialists"
    echo "    Scripts:      ${root_script_count} root-level + per-skill scripts"
    echo "    Manifest:     ${MANIFEST}"
    echo ""
    echo "  Commands available:"
    print_commands "${SCRIPT_DIR}/skills/blog/SKILL.md"
    echo ""
    echo "  Optional: AI Features (same API key for both)"
    echo "    /blog image setup             Configure Gemini image generation"
    echo "    /blog audio setup             Configure Gemini TTS audio narration"
    echo "    Requires: Google AI API key (free at https://aistudio.google.com/apikey)"
    echo ""
    echo "  Reload your Agent Skills runtime to activate the new skill."
}

main "$@"
