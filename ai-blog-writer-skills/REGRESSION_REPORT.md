# REGRESSION_REPORT — 改造回归审计

> 审计基线：`pre-migration-baseline-20261124`（`4f9c2cb`，v2.3.2 原版，worktree `/tmp/bs-audit-baseline`）
> 新版：当前工作树（HEAD `614abca` + Task 2-4 变更 + 本次审计修复）
> 日期：2026-11-24。所有测试结果均为真实运行，未伪造。

## 1. 结论

**核心能力无丢失**。发现 1 项真实回归（`README.md` 的 `install.ps1` SHA 过期），已在本阶段修复并验证通过。原版既有失败单独记录，不算新版回归。

## 2. 完整测试套件对照

| 项目 | 原版基线 | 新版（修复前） | 新版（修复后预期） |
|---|---|---|---|
| failed | 39 | 41 | **40**（余下均为原版既有，无新增） |
| passed | 1644 | 1622 | **1623** |
| skipped | 104 | 103 | **103** |
| errors | 5 | 5 | **5** |

差异说明：
- 测试模块数减少 3 个纯 Claude 插件测试文件（`test_plugin_manifest.py`、`test_dependency_plugin_validate_tolerance.py`、`test_manifest_layout.py`）及其 6 个 CLI fixture——这些在 Task 3 已明确记录为"纯 Claude 实现，无通用业务逻辑"。
- 新增 `test_platform_neutral.py`（13）+ `test_platform_adapters.py`（25）= 38 项新测试。
- `skipped` 104→103 因删除了 1 个 Claude CLI 相关 skip 项。

## 3. 失败集合比对（文件级）

- 原版独有失败：0 项（原版 30 个唯一失败名全部仍在新版失败集合中）。
- 新版独有失败（修复前）：1 项 → `test_readme_installer_hashes_match_release_files`。
  - 严重程度：**高**（完整性校验失效，但非功能丢失）。
  - 路径：`README.md:105`（`install.ps1` SHA 为旧值 `cf58fd...`）。
  - 根因：Task 3 全局中立化改名了 `install.ps1` 内容，未同步 README 中 SHA 声明。
  - 修复：更新为 `38662c0e...`（LF 归一化后真实 SHA）。
  - 验证：单测 **1 passed**；最终全套 **40 failed / 1623 passed**，与原版失败集合比对 `comm` 结果为空 → **零回归**。
- 5 个 errors 两边完全一致（`test_recent_correct_canonical_fix_is_pending[0/7/14]`、`test_old_or_incorrect_canonical_fix_is_not_pending`），为原版既有 fixture setup 问题，**不是回归**。

## 4. 原版既有失败（单独记录，不算回归）

| 类别 | 数量 | 代表测试 | 原因 | 路径 |
|---|---|---|---|---|
| Google API 依赖缺失 | ~25 | `test_gsc_query_*`、`test_psi_and_crux_*` | 未安装 `googleapiclient` | `tests/test_google_api_errors.py` 等 |
| XSS/SVG 消毒断言 | 4 | `test_markdown_body_html_is_sanitized`、`test_gate_2_blocks_*` | 原版断言与转义输出文本匹配分歧 | `tests/test_blog_delivery_contract.py` |
| 原版 fixture setup | 5 errors | `test_recent_correct_canonical_fix_is_pending` | Git 历史 fixture 依赖 | `tests/test_blog_hygiene.py` |
| NotebookLM 浏览器 | 1 | `test_notebook_config_library_auth_and_cleanup_share_cross_version_state` | 缺 `patchright` | `tests/test_notebooklm_wave3.py` |
| 表格可访问性 | 1 | `test_tables_are_wrapped_in_a_focusable_scroll_region` | 原版渲染结构断言 | `tests/test_blog_delivery_contract.py` |

## 5. 资产回归检查

| 资产 | 原版 | 新版 | 结论 |
|---|---|---|---|
| Skills 目录/SKILL.md | 32 / 32 | 32 / 33（含 brain） | 无删除 |
| Agents（主/brain） | 5 / 15 | 5 / 15 | 无删除（brain 1 文件重命名） |
| References 文件 | 263 | 263 | 数量一致，26 个仅身份替换 |
| Templates | 12 | 12 | 2 个仅占位符替换 |
| Scripts（根） | 24 | 24 | 1 删（Claude 校验器）1 增（通用校验器） |
| Tests（tests/） | 100 文件 | 93 文件 | -9 Claude 专属 + 2 新增 |
| brain/ | 685 | 684 | 包名重构，无知识删除 |

## 6. 已修复问题清单

| # | 问题 | 严重度 | 状态 |
|---|---|---|---|
| 1 | README install.ps1 SHA 过期 | 高 | 已修复，测试通过 |

## 7. 最终判定

- 核心专业能力：全部保留（见 `KNOWLEDGE_DIFF_REPORT.md`）。
- 真实回归：1 项，已修复。
- 未验证项：真实平台内运行（无 WorkBuddy/Kimi/Qoder 客户端），不标"已验证"。
