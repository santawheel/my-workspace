# Release Checklist

Use this before publishing a ai-blog-writer-skills release.

## Versioning
- [ ] Version is coherent in `ai-blog-writer-skills.manifest.json`, `pyproject.toml`, `README.md`, and `CHANGELOG.md`.
- [ ] `CHANGELOG.md` has a dated section for the release.
- [ ] README install examples point at the intended repo and release ref.
- [ ] Installer hashes in README match the committed `install.sh` and `install.ps1`.

## Validation
- [ ] `python3 scripts/lint_prose.py` passes.
- [ ] `python3 -m pytest tests/ -q` passes when scripts or tests changed.
- [ ] `python3 scripts/validate_release.py --root .` passes.
- [ ] CI is green on the protected branch.

## Installer Smoke Test
- [ ] Unix installer works in a temporary `HOME`.
- [ ] Windows installer works in a temporary profile.
- [ ] Nested skill payloads are present after install, including FLOW prompt references and Google report templates.
- [ ] Unix and Windows uninstall remove only paths from the ai-blog-writer-skills manifest or package allowlist.
- [ ] Shared credentials under `~/.config/ai-blog-writer-skills` are not deleted by uninstall.

## Publishing
- [ ] Marketplace metadata points at the intended owner and repository.
- [ ] Release notes include security or audit remediation highlights.
- [ ] Create and push the release tag only after all checks pass.
