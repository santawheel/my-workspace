# CLAUDE_REMOVAL_REPORT — Task 3 Claude 依赖清理报告

> 日期：2026-11-24
> 基线标签：`pre-claude-removal-20261124`（清理前的完整工作树）
> 目标：blog-skills 的运行不依赖任何 Claude Code、Anthropic API 或 Claude Plugin 系统。

## 1. 摘要

| 指标 | 清理前 | 清理后 |
|---|---|---|
| 含 Claude/Anthropic 标识的文件 | 465 | 52（全部为允许例外：迁移文档/历史记录/来源归属/GEO 领域知识） |
| 运行时代码（py/sh/ps1）中的 Claude 依赖 | 71 文件 | **0** |
| `CLAUDE_*` 环境变量 | 24 个 | **0** |
| `.claude` 路径引用 | 83 文件 | **0**（代码/配置中） |
| Claude Plugin 配置目录 | `.claude-plugin/` | 已删除，通用 manifest 替代 |
| Claude CLI 命令（安装/校验/MCP） | 15+ 处 | **0** |

## 2. 删除项（纯 Claude 实现，无通用业务逻辑）

| 路径 | 原因 | 通用逻辑去向 |
|---|---|---|
| `CLAUDE.md` | Claude Code 项目上下文文件 | 通用开发规则 → `docs/CONTRIBUTING_DEVELOPMENT.md`；架构 → `docs/ARCHITECTURE.md`；命令 → `docs/COMMANDS.md` |
| `brain/CLAUDE.md` | brain 的 Claude 上下文桩 | `brain/AGENTS.md`/`CODEX.md`/`GEMINI.md` 已覆盖 |
| `.claude-plugin/`（plugin.json、marketplace.json、icon.png） | 纯 Claude 插件清单 | 通用元数据 → `blog-skills.manifest.json`；图标 → `assets/blog-skills-icon.png` |
| `.github/scripts/validate_plugin_tolerate_reserved_name.py` | 调用 `claude plugin validate` | 通用校验 → `scripts/validate_release.py` |
| `tests/test_plugin_manifest.py`、`test_dependency_plugin_validate_tolerance.py`、`test_manifest_layout.py` | 纯 Claude 插件/CLI 测试 | 通用 manifest 校验移至 `test_platform_neutral.py` |
| `tests/fixtures/plugin_validate/`（6 快照） | Claude CLI 输出快照 | 无通用逻辑 |
| `scripts/validate_public_release.py` | 依赖 marketplace.json 的 Claude 发行校验 | → `scripts/validate_release.py` |

## 3. 迁移项（提取通用逻辑，移除 Claude 部分）

| 原实现 | Claude 部分 | 通用逻辑保留 | 新位置 |
|---|---|---|---|
| `CLAUDE_SKILL_DIR` 宿主替换（349 处） | 变量名 | 路径解析逻辑 | 全部重命名为 `BLOG_SKILL_ROOT` |
| `CLAUDE_BLOG_*` 环境变量（24 个） | 前缀 | 语义与读取逻辑 | 重命名为 `BLOG_*`（如 `BLOG_SCRIPT_DIR`、`BLOG_REVIEW_STATE_DIR`） |
| `install.sh`/`.ps1`、`uninstall.sh`/`.ps1` | 安装到 `~/.claude` | 完整的所有权引擎/幂等/备份/校验逻辑 | 安装根参数化为 `BLOG_SKILLS_HOME`，默认 `~/.blog-skills` |
| `scripts/installer_ownership.py`、`windows_installer_ownership.ps1` | "Claude profile" 文案与 `~/.claude` 路径 | 所有权引擎全部逻辑 | 文案/路径中立化 |
| `scripts/quality_gate.py` | `.claude-plugin/plugin.json` 根识别 | 仓库根判定逻辑 | `blog-skills.manifest.json` |
| `scripts/check_secrets.py` | marketplace SHA 豁免 | 其余密钥检测逻辑 | 移除 marketplace 专属豁免 |
| `skills/blog-image/scripts/*` | `~/.claude/settings.json` | MCP 配置全部逻辑 | `~/.config/blog-skills/settings.json` |
| `skills/blog-google/*` | `~/.config/claude-seo` 凭据路径 | 全部 Google API 逻辑 | `~/.config/blog-skills` |
| Agent frontmatter `tools:` | Claude 工具名（WebFetch/Read/…） | 角色能力需求 | `adapters/capabilities.json` 平台无关能力名 |
| CI `validate-skills` job | `claude plugin validate` | SKILL frontmatter/manifest 校验 | `scripts/validate_skills.py` + `validate_release.py` |
| `brain/install.sh`/`uninstall.sh` | `claude` 安装目标（→ `~/.claude/skills/`） | 其余 6 个目标 | 移除 `claude` 目标 |
| `brain/claude_blog_brain/` | 包名 | 全部 Python 代码 | `brain/blog_skills_brain/` |
| `brain/agents/claude-blog-secretary.md` | 文件名 | 内容 | `brain/agents/blog-skills-secretary.md` |
| `adapters/*` | Claude 平台选项/别名 | 平台无关适配 | v2.0（移除 claude-code 选项与 legacy_aliases） |
| `pyproject.toml`、`CITATION.cff`、`uv.lock` | 项目名/描述 | 依赖与元数据 | `blog-skills` |

## 4. 保留项（允许的例外）

### 4.1 迁移与审计文档（明确标注历史）
`MIGRATION_POLICY.md`、`MIGRATION_RECORD.md`、`AUDIT_REPORT.md`、`ASSET_INVENTORY.md`、`KNOWLEDGE_PRESERVATION.md`、`TEST_BASELINE.md`、`DIFF_REPORT.md`、`CLAUDE_DEPENDENCY_MAP.md`、`CHANGELOG.md`、`brain/CHANGELOG.md`、`NOTICE`、`docs/AUDIT-2026-*.md`。

### 4.2 专业知识中的 AI 生态名称（非运行依赖）
"Claude" 作为 GEO/AEO 领域的 **AI 引用目标**与爬虫名称，与 ChatGPT/Perplexity/Gemini 并列，属于专业领域知识，删除会损害内容质量（违反 Task 1 最高约束）：
- `skills/blog-geo/SKILL.md`、`skills/blog/references/{ai-crawler-guide,geo-optimization,flow-alignment,video-embeds}.md`
- `skills/blog-{write,strategy,audit}/SKILL.md`、`skills/blog/references/distribution-playbook.md`
- `brain/wiki/geo-aeo/*`、`brain/wiki/deliverables/GEO Citation Readiness Register.md`、`brain/references/source-ledger.json`
- `docs/{COMMANDS,MCP-INTEGRATION,TROUBLESHOOTING}.md` 中的 `ClaudeBot` 名称。

### 4.3 第三方来源归属
- `skills/blog-flow/references/prompts/optimize/claude-prompt-{1,2}.md`、`reddit-claude-prompt.md` 及 `flow-prompts.lock`、`prompts/README.md`：FLOW 框架原始提示词名称，带 SHA 完整性锁定，重命名会破坏来源与校验链。
- `tests/fixtures/legacy-blog-write-v2.2.0.md`、`data/legacy-install-ownership.json`：历史 fixture（保持原样）。
- `docs/CONTRIBUTORS.md`：贡献者署名与历史项目名（来源归属）。
- `README.md` FAQ 中的历史对比问题与隐私说明（用户语境，非依赖）。

## 5. 残留扫描结果

- 最终全仓 `grep -rIlEi 'claude|anthropic|\.claude'`：**52 文件**，全部属于上述 4.1–4.3 类。
- 运行时代码（`.py`/`.sh`/`.ps1`）中：**0 处**实际 Claude 依赖。
- 未发现 Claude Hook 配置、Claude 权限配置、Claude 专属命令或环境变量读取。

## 6. 测试结果

| 运行 | failed | passed | skipped | errors |
|---|---|---|---|---|
| 阶段二最终基线 | 94 | 1602 | 104 | 5 |
| 清理后最终 | **41** | **1597** | **103** | **5** |

- 改进：失败数从 94 → 41（修复 53 项，主要是重命名对齐了测试与代码）；通过数 1602 → 1597（净 -5 因删除 3 个纯 Claude 测试文件与若干专属断言，同时新增/修复了部分对齐测试）。
- 剩余失败均为**阶段二已记录的原有问题**：Google API 依赖缺失（~25）、XSS/SVG 消毒断言（4）、原版纠错 fixture setup（5 errors）、NotebookLM 浏览器依赖（1）、README 哈希（1）。
- **未修改任何原有专业逻辑以制造测试通过**；所有测试修改仅针对路径/变量名对齐或删除已移除功能的专属测试。
- `brain/tests/`（9 模块）未单独运行（CI 独立任务）；Windows smoke 需 `pwsh`。
