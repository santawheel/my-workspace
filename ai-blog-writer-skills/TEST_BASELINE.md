# TEST_BASELINE — 原版测试基线

> 目标：在不修改任何业务逻辑的前提下，记录改造前的测试基线，作为后续迁移的回归对照。
> 测试环境：Python 3.13.9 / pytest 9.0.3 / macOS (darwin)。未安装的可选依赖：`googleapiclient`、`google.analytics`、`patchright`、`pwsh`。
> 两次运行均使用原始 CI 命令：`python3 -m pytest tests/ -q -rs`（CI 中带 `-v`；测试根由 `pyproject.toml` 的 `testpaths = ["tests"]` 决定）。

## 1. 两种基线状态（重要区分）

审计开始时工作区存在 **74 个未提交修改**（部分 `claude-blog` → `blog-skills` 重命名，见 `MIGRATION_POLICY.md` §4）。因此跑了两次：

| 运行 | 工作树 | 命令 | 结果 |
|---|---|---|---|
| **A. 原版 HEAD 基线（权威）** | `/tmp/bs-original-baseline`（`git worktree`，detached HEAD `4f9c2cb`，干净原版） | `python3 -m pytest tests/ -q -rs` | **39 failed, 1644 passed, 104 skipped, 5 errors**（562.88s / 9:22） |
| **B. 当前工作区（含未提交重命名）** | `/Users/workspace/ai_workspace/my-workspace/blog-skills` | `python3 -m pytest tests/ -q -rs` | **94 failed, 1589 passed, 104 skipped, 5 errors**（546.51s / 9:06） |

**结论**：
- 以 **A（39 failed / 1644 passed）为原版权威基线**。
- B 比 A 多 55 个失败，全部来自重命名半成品状态：测试断言已改为期望 `blog-skills-backups` / `blog-skills` 等新名称，而部分脚本仍为 `claude-blog` / `claude-*` 旧名称（例如 `tests/test_windows_installer_ownership.py:391` 期望 `blog-skills-backups` 出现在 `scripts/installer_ownership.py` 中但实际为旧名）。
- 本阶段**没有为了让测试通过而修改任何业务逻辑**，也未触碰那 74 个未提交修改。

## 2. 测试覆盖的功能（按失败/错误分布反推 + 目录分析）

### 2.1 测试模块统计
- `tests/`：78 个 `test_*.py`；`brain/tests/`：9 个 `test_*.py`；合计 87 个测试模块。
- 主测试套件收集约 1792 个测试项（1644 passed + 39 failed + 104 skipped + 5 errors）。
- `brain/tests/` 按 CI 独立运行（`.github/workflows/ci.yml` L330-331：`python3 -m pytest brain/tests/`），本基线未单独运行，记为**未覆盖**（见 §4）。
- fixtures：`tests/fixtures/plugin_validate/`（6 个 Claude CLI 输出快照）、`tests/fixtures/golden_draft/**`、`brain/tests/fixtures/**`（5）、`tests/windows/windows_installer_ownership_smoke.ps1`。

### 2.2 原版基线失败（39 个）分布

| 失败主题 | 代表测试 | 初步原因 |
|---|---|---|
| HTML 消毒（XSS） | `test_markdown_body_html_is_sanitized`（`tests/test_blog_delivery_contract.py:271`） | 断言 `alert(1)` 不在渲染结果中，但输出含转义后的 `&lt;script&gt;alert(1)...`，属既有断言与实现的文本匹配分歧；**原版即失败** |
| SVG 注入防护 | `test_gate_2_blocks_script_inside_inline_svg`、`test_gate_2_blocks_event_handler_inside_inline_svg`、`test_gate_2_blocks_svg_animation_that_targets_a_javascript_url` | Gate 2 消毒断言；原版即失败 |
| 表格可访问性 | `test_tables_are_wrapped_in_a_focusable_scroll_region` | 渲染 HTML 结构断言；原版即失败 |
| Google API 脚本单元（GSC/GA4/索引/Quota/Crux） | `test_gsc_query_*`（约 8 个）、`test_psi_and_crux_send_the_key_in_a_header_not_the_url`、`test_quota_429_is_recognized_even_when_the_url_contains_403`、`test_400_and_403_are_classified_by_status`、`test_status_classification_ignores_digits_inside_urls`、`test_inspect_batch_stops_on_429_without_sleeping`、`test_submitting_requires_confirm_eligible`（3）等 | `ModuleNotFoundError: No module named 'googleapiclient'`——部分测试直接 `load_script` 时因缺依赖 `SystemExit: 1`（未走 `pytest.importorskip` 的类别） |
| Google OAuth 回调 | `test_callback_ignores_bad_requests_and_waits_for_the_valid_code`、`test_a_silent_client_is_dropped_and_the_real_callback_still_lands` | 同上，缺 Google 依赖 |
| NotebookLM 状态 | `test_notebook_config_library_auth_and_cleanup_share_cross_version_state` | 缺 `patchright` / 浏览器相关 |

### 2.3 原版基线错误（5 个，setup 阶段）

- `test_recent_correct_canonical_fix_is_pending[0]`
- `test_recent_correct_canonical_fix_is_pending[7]`
- `test_recent_correct_canonical_fix_is_pending[14]`
- `test_old_or_incorrect_canonical_fix_is_not_pending`

均位于 setup 阶段（Git 历史/canonical fix 相关 fixture），原版即失败；与迁移无关。

### 2.4 跳过（104 个）原因

| 原因 | 数量级 | 说明 |
|---|---|---|
| `could not import 'patchright.sync_api'` | ~60 | `tests/test_preflight_hardening.py`、`test_notebooklm_wave3.py`、`test_preflight_wave3.py`、`test_render_wave3.py`、`test_runtime_review_repairs.py` 等；缺浏览器运行时 |
| `could not import 'googleapiclient.discovery'` | ~30 | `tests/test_google_errors_youtube.py`、`test_google_wave3.py`、`test_google_api_errors.py` |
| `could not import 'google.analytics.data_v1beta'` | 2 | `tests/test_google_api_errors.py` |
| 环境类 | 4 | `tmp_path` 不在 `/home` 符号链接目标下（1）、大小写不敏感文件系统（1）、`/home` 非 root-owned alias（2） |
| Windows smoke | 2 | `pwsh is not installed` |
| 发布类 | 1 | `private-only triage note is excluded from public releases` |

## 3. 当前工作区额外失败（B − A = 55 个，重命名半成品导致）

代表测试（均期望新名称但脚本仍为旧名）：
- `tests/test_unix_installer_ownership.py`、`tests/test_windows_installer_ownership.py`：`assert "blog-skills-backups" in unix`（`test_modified_file_error_names_file_and_safe_recovery`、`test_uninstall_preserves_user_files_and_unknown_surfaces`、`test_v2_traversal_blocks_*`、`test_uninstall_sh_removes_all_root_scripts` 等）
- `tests/test_release_safeguards.py`：`test_readme_installer_hashes_match_release_files`、`test_shipped_tree_on_new_cli_tolerates_only_the_known_findings`、`test_validator_does_not_depend_on_the_host_plugin_validator`、`test_reserved_name_for_another_plugin_is_not_tolerated`、`test_symlinked_manifest_is_rejected_without_touching_target`
- `tests/test_installer_sync.py`、`tests/test_dependency_plugin_validate_tolerance.py`、`tests/test_manifest_layout.py`、`tests/test_security_guardrails.py` 等。

这些失败是**用户未提交的半成品重命名**导致，不是原版缺陷；后续阶段处理那 74 个文件后应重新跑基线做对照。

## 4. 无法运行 / 未运行的测试

| 项目 | 原因 | 补测方式 |
|---|---|---|
| `brain/tests/`（9 模块） | 本基线只跑 `tests/`；CI 单独跑 | 后续单独执行 `python3 -m pytest brain/tests/` |
| Windows installer smoke（`tests/windows/*.ps1`、CI matrix） | macOS 无 `pwsh`；CI 在 windows-latest 运行 | 需 Windows 环境 |
| 浏览器闸门测试（Gate 3 / preflight / hero / reviewer nonce 相关，约 60 项） | 缺 `patchright==1.63.0` 与浏览器二进制 | 安装 presentation/dev extra + 浏览器后补跑 |
| Google API 集成测试（约 30 项） | 缺 `google-api-python-client` / `google-analytics-data` | 安装 `google` extra 后补跑 |
| XSS / SVG 消毒 3 项 + 表格结构 1 项 | **原版即失败**，非环境问题 | 改造时保持行为不变，作为已知偏差记录 |

## 5. 回归验证要求（后续阶段）

迁移完成后必须：
1. 在同一环境重跑 `python3 -m pytest tests/ -q -rs`，对比本基线：passed 不得下降，新增 failed 必须为 0；
2. 单独跑 `python3 -m pytest brain/tests/`；
3. 安装可选依赖后补跑浏览器 / Google 集成测试确认无回退；
4. 若原版 39 failed / 5 errors 中的 XSS/SVG 断言在迁移后仍需保持"原样失败"，不得借迁移之名修改其断言或实现来"改善"结果。
