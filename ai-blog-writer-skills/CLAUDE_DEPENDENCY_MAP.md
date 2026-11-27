# CLAUDE_DEPENDENCY_MAP — Claude 专属依赖全仓地图

> 审计方法：文件名 + 全仓文件内容递归搜索（排除 `.git/` / `__pycache__`）。
> 搜索词：`Claude`、`claude`、`Anthropic`、`anthropic`、`.claude`、`claude-plugin`、`Claude Plugin`、`Claude Commands`、`Claude Hooks`、`Claude Agents`、`Task tool`、`Skill tool`、`CLAUDE.md`、`plugin marketplace`、`plugin install`、`CLAUDE_*` 环境变量、frontmatter 字段、安装分发机制。

## 0. 命中规模（实测）

| 搜索词 | 命中文件数 |
|---|---|
| `claude`（小写） | 351 |
| `Claude`（大写） | 165 |
| `\.claude` | 83 |
| `Claude Code` | 43 |
| `CLAUDE.md` | 24 |
| `plugin.json` | 27 |
| `Anthropic` | 12 |
| `plugin install` | 5 |
| `plugin marketplace` | 4 |
| `Task tool` | 1 |
| `Skill tool` | 1 |

按顶层目录分布（命中 `claude|anthropic` 的文件数）：`brain/` 260、`skills/` 80、`tests/` 42、`docs/` 15、`scripts/` 13、`assets/` 11、`.github/` 10、`agents/` 5、`.claude-plugin/` 2，其余根文件各 1。

**结论：Claude 依赖是横切性的，不能靠整目录删除解决；必须逐文件按 A/B/C/D 分流。**

## 1. Claude 专属环境变量（完整清单，实测出现次数）

| 变量 | 次数 | 用途 | 分类 |
|---|---|---|---|
| `CLAUDE_SKILL_DIR` | 331 | 宿主 Markdown 替换，解析 bundled 路径；53 文件使用 | B |
| `CLAUDE_BLOG_REF` | 63 | 安装 git ref | B |
| `CLAUDE_BLOG_RUNTIME_DIR` | 47 | 运行时目录 | B |
| `CLAUDE_BLOG_SCRIPTS_DIR` | 33 | 可信脚本根覆盖 | B |
| `CLAUDE_BLOG_URL` | 30 | 安装 URL | B |
| `CLAUDE_BLOG_SKIP_PIP` | 21 | 跳过 pip 安装 | B |
| `CLAUDE_BLOG_REPO` | 20 | 安装仓库 | B |
| `CLAUDE_PLUGIN_DATA` | 19 | Claude 插件数据目录 | A/B |
| `CLAUDE_BLOG_SKILLS_DIR` | 16 | skills 根 | B |
| `CLAUDE_BLOG_REVIEW_STATE_DIR` | 16 | 评审 nonce 状态目录（`scripts/blog_preflight.py`） | B |
| `CLAUDE_BLOG_FLOW_REFERENCES_DIR` | 13 | FLOW 引用目录（`scripts/sync_flow.py`） | B |
| `CLAUDE_BLOG_LOAD_UNTRUSTED_HELPER` | 7 | 不可信根围栏 helper 覆盖 | B |
| `CLAUDE_BLOG_REQUIRE_BROWSER` | 6 | 浏览器闸门开关 | B |
| `CLAUDE_DIR` | 5 | Claude 配置目录 | A |
| `CLAUDE_BLOG_VERSION` | 5 | 版本常量 | A |
| `CLAUDE_BLOG_TEST_FAIL_AFTER_DELETE` | 5 | 卸载故障注入 | B |
| `CLAUDE_BLOG_TEST_FAIL_AFTER_COPY` | 5 | 安装故障注入 | B |
| `CLAUDE_BLOG_TEST_BOOTSTRAP_GUID` | 5 | 测试隔离 | B |
| `CLAUDE_BLOG_BRAIN_INSTALL_HOME` | 5 | brain 安装测试 home | B |
| `CLAUDE_BLOG_TEST_ALLOW_ANY_BASENAME` | 3 | 测试开关（`load_untrusted_root.py`） | B |
| `CLAUDE_MD_PREFIX` | 2 | CI 前缀校验 | A |
| `CLAUDE_BLOG_TOOLS_JSON` | 1 | 运行时工具列表（`blog_preflight.py`） | B |
| `CLAUDE_BLOG_TEST_PIP_GUID` | 1 | 测试隔离 | B |

## 2. A 类 — 纯 Claude 专属实现（可替换或删除，需确认无业务嵌入）

| 实际路径 | 证据 | 处置建议 |
|---|---|---|
| `.claude-plugin/plugin.json` | `name: claude-blog` / `displayName: Claude Blog` | 重写为平台中立 manifest；保留 skills/agents 描述文本 |
| `.claude-plugin/marketplace.json` | `for Claude Code`、blog-studio git-subdir 条目 | 替换为多平台分发清单 |
| `.claude-plugin/icon.png` | 商店图标 | 保留为通用品牌资产或替换 |
| `CLAUDE.md` | `claude plugin validate` / `/plugin marketplace add` / 版本要求 | 改写为通用项目说明（如 `AGENTS.md`），保留架构/脚本表知识 |
| `brain/CLAUDE.md` | `Claude-specific note: persistent project context` | 桩文件，可降级为通用入口 |
| `install.sh` / `install.ps1` / `uninstall.sh` / `uninstall.ps1` | `~/.claude` / `$env:CLAUDE_BLOG_*` | 重写安装目标路径与变量；保留 pip/校验/幂等逻辑 |
| `scripts/installer_ownership.py` / `scripts/windows_installer_ownership.ps1` | 针对 `~/.claude` 的所有权引擎 + `CLAUDE_BLOG_TEST_*` | 路径参数化，保留所有权安全逻辑 |
| `.github/scripts/validate_plugin_tolerate_reserved_name.py` | 调用 `claude plugin validate` | 替换为通用 manifest 校验；保留容错逻辑 |
| `tests/fixtures/plugin_validate/*`（6 个快照） | Claude CLI 输出快照 | 随校验器一起替换或归档 |
| `tests/test_plugin_manifest.py`、`tests/test_manifest_layout.py`、`tests/test_dependency_plugin_validate_tolerance.py` | 纯插件清单/CLI 测试 | 改写断言目标为通用 manifest，保留测试覆盖意图 |
| `.mcp.example.json` | Claude Code 约定的 `mcpServers` | MCP 协议中立，保留内容换载体 |
| `pyproject.toml` L16/L18 | `name = "claude-blog"` / `description = "...for Claude Code"` | 字段级替换 |
| 33 个 SKILL.md 的 `argument-hint:` 字段、5 个文件的 `compatibility: Requires Claude Code` | Claude 专属 frontmatter | 字段级替换/移除（知识正文不动） |

## 3. B 类 — 混合：必须拆分（保留业务逻辑，替换 Claude 调用）

| 实际路径 | Claude 部分 | 必须保留的部分 |
|---|---|---|
| `skills/blog/SKILL.md` | `compatibility: Requires Claude Code`、`${CLAUDE_SKILL_DIR}`、`Task` 派发 | 路由表、6 支柱、评分合同、不可信数据契约、22 refs 加载清单 |
| 其余 31 个 `skills/blog-*/SKILL.md` + `brain/SKILL.md` | `argument-hint:` / `compatibility:` / `${CLAUDE_SKILL_DIR}` | 全部写作方法/规则/流程正文 |
| `agents/blog-{researcher,writer,seo,reviewer,translator}.md` | `tools:` 白名单（Read/Write/Edit/WebFetch/WebSearch）、`You have no Write tool` 等工具边界表述 | 调研/写作/评审 rubric/翻译规则全文 |
| `skills/blog/references/blog-delivery-contract.md` | `Task tool` / `${CLAUDE_SKILL_DIR}` 引用 | **5 闸门唯一权威合同**（不可改动规则） |
| `skills/blog-write/references/delivery.md` | `via Task` / `Skill tool` | 交付流程 |
| `scripts/blog_preflight.py` | `CLAUDE_BLOG_REVIEW_STATE_DIR`、`CLAUDE_BLOG_TOOLS_JSON` | 5 闸门校验、nonce、digest、3 次修复上限 |
| `scripts/load_untrusted_root.py` | `${CLAUDE_BLOG_SCRIPTS_DIR:-${CLAUDE_SKILL_DIR}/...}`、`CLAUDE_BLOG_TEST_ALLOW_ANY_BASENAME` | 128-bit nonce 围栏安全核心 |
| `scripts/sync_flow.py` / `quality_gate.py` / `validate_public_release.py` | `CLAUDE_BLOG_FLOW_REFERENCES_DIR`、`_is_claude_blog_root()`、`CLAUDE_BLOG_REF` | FLOW 同步 / 70 分门禁 / 发布校验逻辑 |
| `skills/blog-{audio,notebooklm}/scripts/runtime_paths.py`、`blog-flow/scripts/sync_flow.py`、`blog-discourse/scripts/discourse_research.py`、`blog-image/scripts/{setup_image_mcp,validate_image_setup}.py` | 宿主路径解析 | 各脚本业务功能 |
| `README.md` + `docs/{ARCHITECTURE,COMMANDS,INSTALLATION,MCP-INTEGRATION,TROUBLESHOOTING,DEMO,PUBLISHING,RELEASE_CHECKLIST,CONTRIBUTORS,AUDIT-*,TODO,PRIVACY}.md` | `/plugin install`、`claude plugin validate`、`~/.claude/skills/` | 全部架构/命令/方法文档正文 |
| `.github/{SECURITY,CONTRIBUTING,SUPPORT}.md`、`.github/ISSUE_TEMPLATE/*` | `loaded by Claude`、`claude-code-version` | 安全/贡献规则 |
| `brain/install.sh` / `brain/uninstall.sh` | `CLAUDE_BLOG_BRAIN_INSTALL_HOME` | 安装/卸载逻辑 |
| `brain/agents/claude-blog-secretary.md`、`brain/specs/claude-blog-brain.yaml`、`brain/claude_blog_brain/*`、`brain/pyproject.toml` | 产品名 `claude-blog` | brain 全部功能 |
| `tests/test_{wave3_side_effect_skills,security_guardrails,release_safeguards,editorial_contracts,installer_sync,install_input_validation,unix_installer_ownership,windows_installer_ownership,scripts_wave3_installer,install_ps1_python_detection,quality_gate,version_coherence,skill_frontmatter,blog_delivery_contract}.py`、`tests/windows/*.ps1` | 路径/工具/CLI 断言 | 测试覆盖的业务行为 |
| `CHANGELOG.md` | 历史条目中的 `Claude Code` / `claude plugin` | 变更历史本身（建议保留原文，只新增中立条目） |

## 4. C 类 — 通用写作知识（完整保留，零修改）

- `skills/blog-flow/references/prompts/**`（约 30 条 FLOW 提示词；其中 `optimize/claude-prompt-1.md`、`claude-prompt-2.md`、`reddit-claude-prompt.md` 仅**文件名/标题**含 "Claude"，正文为通用写作诊断知识，**不得改写**）。
- `skills/blog/references/**` 22 篇（GEO/E-E-A-T/模板/研究质量/分发/平台指南等）。
- `skills/blog/templates/**` 12 篇。
- `skills/blog-{seo-check,schema,geo,audit,factcheck,style,decay,brand,brief,outline,...}/SKILL.md` 规则正文。
- `brain/wiki/**`（22 分类 hub + 页）、`brain/references/**`、`brain/schemas/**`、`brain/docs/**`、`brain/AGENTS.md`、`brain/CODEX.md`、`brain/GEMINI.md`、`brain/THIRD_PARTY_NOTICES.md`。
- `data/google-updates.json`、`assets/**`、`LICENSE`、`NOTICE`、`CITATION.cff`。

## 5. D 类 — 需进一步研究（第二阶段决策前保持原状）

| 路径 | 疑问 |
|---|---|
| `data/legacy-install-ownership.json` | 95KB 历史所有权数据，需确认路径是否绑定 `~/.claude` 语义 |
| `assets/blog-command-demo.gif`、`assets/blog-write-demo.gif` | 演示录屏疑似 Claude Code UI，需决定重录/保留/删除 |
| `tests/fixtures/legacy-blog-write-v2.2.0.md` | 旧版 SKILL fixture，迁移测试是否保留旧格式待定 |
| `docs/AUDIT-2026-*.md`、`docs/AUDIT-FOLLOWUP-2026-10-07.md` | 历史审计文档含 Claude 决策记录，是否作为档案保留待定 |

## 6. Hooks / 工具调用 / frontmatter 专项

- **Hooks**：全仓未发现 Claude `PreToolUse` / `PostToolUse` / `SessionStart` 等 hook 配置文件；`.claude-plugin/` 下无 `hooks.json`。命中 "hook" 的文件实为普通文本用词（如 `skills/blog-write/references/drafting-reference.md`），不是 Claude Hook 实现。
- **Claude-only 工具调用**：`Task` / `Skill` 出现在 `skills/blog/SKILL.md`、`skills/blog/references/blog-delivery-contract.md`、`skills/blog-write/SKILL.md` 及其 `references/delivery.md`、`skills/blog-cluster/SKILL.md` 等；`Read/Write/Edit/WebFetch/WebSearch` 白名单出现在 5 个主 agent 的 `tools:` 字段。
- **frontmatter 字段**：33 SKILL.md + 5 主 agent + 15 brain agent + 1 fixture = 54 个文件带 `name:`/`description:`/`tools:`/`argument-hint:`/`compatibility:`；另约 30 个 FLOW prompt 文件带 `title:`/`description:`。
- **Slash 命令**：30 个 `/blog *` 用户命令（见 `docs/COMMANDS.md`），路由定义在 `skills/blog/SKILL.md`。
