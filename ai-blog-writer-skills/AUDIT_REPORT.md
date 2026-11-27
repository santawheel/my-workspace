# AUDIT_REPORT — blog-skills 改造前完整审计（第一阶段）

> 审计日期：2026-11-24
> 审计对象：GitHub `AgriciDaniel/claude-blog` 的本地检出（目标改造为 `blog-skills`）
> 审计基线：Git HEAD `4f9c2cb8fd17f594e868d6c2ce0e8fb2c971f987`（v2.3.2，2026-11-03）
> 本阶段：**只审计，不改造**。六份文档均位于项目根目录，除此之外未修改任何原有文件。

---

## 0. Git 状态与保护（前置检查）

| 项目 | 结果 |
|---|---|
| 当前分支 | `main` |
| 工作区 | **不干净**：74 个未提交修改，+243 / -243 行 |
| 修改性质 | 部分 `claude-blog` → `blog-skills` 重命名（README、install/uninstall、scripts、skills SKILL.md、tests 断言等）；非本次审计产生 |
| HEAD | `4f9c2cb` Merge PR #107（blog-studio-split） |
| 标签 | 30 个：`v1.0.0` … `v2.3.2` |
| 远程 | `origin https://github.com/AgriciDaniel/claude-blog.git` |
| 保护动作 | 已创建标签 `pre-migration-baseline-20261124`、备份分支 `backup/claude-blog-original-20261124`、独立 worktree `/tmp/bs-original-baseline`（均指向原版 HEAD） |
| 未提交修改处理 | **未覆盖、未清理、未提交、未回滚**，原样保留 |

---

## 1. 原项目完整目录结构

```
blog-skills/                          (1052 files, 179 dirs, 排除 .git)
├── .claude-plugin/                   plugin.json / marketplace.json / icon.png
├── .github/
│   ├── CODEOWNERS / CODE_OF_CONDUCT.md / CONTRIBUTING.md / FUNDING.yml / SECURITY.md / SUPPORT.md
│   ├── dependabot.yml / pull_request_template.md
│   ├── ISSUE_TEMPLATE/               bug_report.yml / config.yml / feature_request.yml
│   ├── scripts/                      validate_plugin_tolerate_reserved_name.py
│   └── workflows/                    ci.yml / google-currentness.yml
├── agents/                           blog-researcher / -writer / -seo / -reviewer / -translator.md (5)
├── assets/                           17 (14 SVG, 2 GIF, 1 txt)
├── brain/                            独立自包含 Obsidian 知识库（660 files）
│   ├── AGENTS.md / CLAUDE.md / CODEX.md / GEMINI.md / SKILL.md / README.md / ...
│   ├── agents/                       15 个 curator + secretary + workflow-coverage
│   ├── assets/ / _attachments/ / data/ / docs/ / examples/sample-vault/
│   ├── claude_blog_brain/            Python 包
│   ├── references/                   source-ledger.json(301KB), claim-ledger.md, canon/, evidence/
│   ├── schemas/                      3 个 JSON Schema
│   ├── scripts/                      22 个 Python 脚本
│   ├── site/ / specs/ / tests/ / wiki/ (22 分类 hub, 284 篇)
│   └── install.sh / uninstall.sh / pyproject.toml
├── branding/                         generate_diagrams.py 等
├── data/                             legacy-install-ownership.json, google-updates.json
├── docs/                             15 份 md（ARCHITECTURE / COMMANDS / TEMPLATES / ...）
├── scripts/                          23 *.py + windows_installer_ownership.ps1
├── skills/                           32 技能目录（165 files）
│   ├── blog/                         主引擎 35 files：SKILL.md + references/(22) + templates/(12)
│   ├── blog-flow/ (37) / blog-google/ (36) / blog-notebooklm/ (20)
│   ├── blog-audio/ (14) / blog-image/ (9) / blog-chart/ (4) / blog-cluster/ (4)
│   ├── blog-translate/ (3) / blog-write/ (3) / blog-persona/ (2) / blog-discourse/ (2)
│   └── 20 个单文件技能目录（SKILL.md only）
├── tests/                            78 test_*.py + fixtures/ + windows/
├── CHANGELOG.md / CITATION.cff / CLAUDE.md / LICENSE / NOTICE / README.md
├── install.sh / install.ps1 / uninstall.sh / uninstall.ps1
└── pyproject.toml / requirements.txt / requirements.lock / uv.lock / .mcp.example.json / .pre-commit-config.yaml
```

详细资产统计见 `ASSET_INVENTORY.md`。

---

## 2. 全部资产统计（摘要）

| 资产 | 数量 | 说明 |
|---|---|---|
| 主 Skill | 1 | `skills/blog/SKILL.md`（30 命令路由、6 支柱、100 分评分、5 agents） |
| 子 Skills | 31 | `skills/blog-*/SKILL.md`；32 技能目录合计 165 文件 |
| 主 Agents | 5 | `agents/blog-{researcher,writer,seo,reviewer,translator}.md` |
| Brain Agents | 15 | `brain/agents/*-curator.md` 等 |
| References | 263 文件 | 12 个 `references/` 目录；核心 22 篇在 `skills/blog/references/` |
| Templates | 75 文件 | 12 套文章模板 + brain 模板资产 |
| Python 脚本 | 175 | 根 23 + 子技能约 50 + brain 22 + 其他 |
| 测试模块 | 87 | `tests/` 78 + `brain/tests/` 9；约 1792 测试项 |
| 配置文件 | 215 | JSON/YAML/TOML/lock/cff |
| 文档 | README + CLAUDE.md + 15 docs + brain docs + CHANGELOG |
| 工作流 | 3 | `.github/workflows/ci.yml`、`google-currentness.yml`、`brain/.github/workflows/ci.yml` |
| 外部依赖 | 见 `ASSET_INVENTORY.md` §9 | Google/Gemini/NotebookLM/patchright/CMS/DataForSEO/FLOW |

---

## 3. Claude 专属依赖清单（摘要）

完整分类表、环境变量清单、frontmatter/Hooks 专项见 `CLAUDE_DEPENDENCY_MAP.md`。

- **命中规模**：`claude` 351 文件、`Claude` 165、`.claude` 83、`Claude Code` 43、`CLAUDE.md` 24、`plugin.json` 27、`Anthropic` 12。按目录：brain 260 / skills 80 / tests 42 / docs 15 / scripts 13。
- **A 类（可替换/删除）**：`.claude-plugin/*`、`CLAUDE.md`、`brain/CLAUDE.md`、install/uninstall 四脚本的 `~/.claude` 路径、`scripts/installer_ownership.py` 的文件布局耦合、`.github/scripts/validate_plugin_tolerate_reserved_name.py`、3 个插件测试、6 个 CLI fixture、字段级 `argument-hint:` / `compatibility: Requires Claude Code` / `pyproject.toml name`。
- **B 类（必须拆分）**：33 个 SKILL.md（宿主变量 `${CLAUDE_SKILL_DIR}` 出现 331 次、53 文件使用）、5 主 agent 的 `tools:` 白名单、`blog-delivery-contract.md` 的 `Task tool` 调用、`scripts/blog_preflight.py`（`CLAUDE_BLOG_REVIEW_STATE_DIR` / `CLAUDE_BLOG_TOOLS_JSON`）、`scripts/load_untrusted_root.py`（nonce 围栏）、各 runtime_paths.py、README/docs 安装段落、brain 命名、多数测试断言。
- **C 类（零修改保留）**：FLOW prompts 40 篇（含 3 个仅标题含 "Claude" 的文件）、22 references、12 templates、brain wiki/references/schemas、data/assets。
- **D 类（待研究）**：`data/legacy-install-ownership.json`、`assets/*.gif` 演示录屏、`tests/fixtures/legacy-blog-write-v2.2.0.md`、历史审计文档。
- **环境变量**：24 个 `CLAUDE_*` 变量（完整表见依赖地图 §1）；`CLAUDE_SKILL_DIR` 331 次为最高频。
- **Hooks**：未发现 Claude Hook 实现文件；`Task`/`Skill` 工具调用集中在编排与交付合同；无 `hooks.json`。

---

## 4. 通用写作引擎组成

```
skills/blog/SKILL.md（编排器）
  ├─ 30 /blog 命令 → 31 子技能（写作/改写/分析/计划/大纲/SEO/Schema/GEO/图片/音频/集群/多语言/FLOW/Google…）
  ├─ 22 references（知识层：评分真源、交付合同、GEO、E-E-A-T、研究质量、平台指南…）
  ├─ 12 templates（how-to/listicle/case-study/comparison/pillar/review/roundup/tutorial/news/data/FAQ/thought-leadership）
  ├─ 5 agents（researcher / writer / seo / reviewer(blocking) / translator）
  └─ 23 root scripts（执行层）
       └─ 5 道交付闸门 + 100 分评分（总 ≥90、P0=0）+ 3 次修复上限 + 128-bit nonce 围栏
brain/（证据门控知识库：22 分类 wiki + 来源账本 + 22 个 ingest/synthesize/render 脚本）
```

关键真源（不可改动）：`skills/blog/references/quality-scoring.md`（评分权重）、`skills/blog/references/blog-delivery-contract.md`（5 闸门权威顺序）、`skills/blog/SKILL.md`（路由）、`brain/references/source-ledger.json`（证据脊梁）、`brain/specs/claude-blog-brain.yaml`（工作流规格）。

---

## 5. 专业知识保护清单（摘要）

22 类能力已逐一映射到文件，完整表见 `KNOWLEDGE_PRESERVATION.md`。覆盖：写作方法论、SEO、关键词/SERP、内容规划、文章结构、E-E-A-T、GEO/AEO、事实核查、引用验证、100 分质量评分、编辑审核、5 闸门交付、翻译/本地化/多语言 QA、内容更新/衰减、Schema.org、图片/图表/视频/音频、分发再利用、Persona/品牌/风格学习、分类法/CMS、社媒话语研究、Google 数据接入、NotebookLM、安全治理。

**零修改区**：22 references、12 templates、brain wiki/references/schemas、FLOW prompts、data/assets。
**连运行时代迁移区**：`blog_preflight.py`、`blog_render.py`、`generate_hero.py`、`load_untrusted_root.py` 及 Google/Gemini/NotebookLM/CMS 脚本与凭据约定。
**质量红线（迁移后必须在任何平台成立）**：总分 ≥90、P0=0、5 闸门顺序、blocking reviewer、128-bit nonce、3 次修复上限。

---

## 6. 原有测试结果

| 运行 | 结果 |
|---|---|
| **原版 HEAD（权威基线）** | **39 failed / 1644 passed / 104 skipped / 5 errors**（562.88s） |
| 当前工作区（含 74 个未提交重命名修改） | 94 failed / 1589 passed / 104 skipped / 5 errors（546.51s） |

- 测试环境：Python 3.13.9、pytest 9.0.3、macOS；缺 `patchright` / `googleapiclient` / `google.analytics` / `pwsh`（对应约 90+ skip 与部分 fail）。
- 原版 39 failed 主要是 XSS/SVG 消毒断言、Google API 脚本因缺依赖 `SystemExit`；5 errors 为 canonical-fix fixture setup。
- 当前工作区额外 55 failed 全部来自未提交的重命名半成品（测试期望新名、脚本仍为旧名），非原版缺陷。
- `brain/tests/`（9 模块）本基线未跑，CI 单独运行；Windows smoke 需 Windows 环境。
- 详见 `TEST_BASELINE.md`。本阶段未修改任何业务逻辑以使测试通过。

---

## 7. 建议的重构方案（第二阶段提案，**本阶段不执行**）

> 以下为建议，等待用户确认后才可实施。原则：只改 Claude 专属运行环境和调用机制。

**阶段 A — 基线固化与决策**
1. 请用户确认 74 个未提交重命名修改的归属（纳入迁移 or 丢弃后从原版重新起步）。
2. 以 `pre-migration-baseline-20261124` 标签为起点开新分支，不覆盖 main 历史。

**阶段 B — 清单/分发层平台化（A 类）**
3. 新建平台中立 manifest（如 `skills-manifest.json` / `AGENTS.md`），保留 `.claude-plugin/` 作为 Claude 兼容层（不删除，双轨）。
4. `install.sh` / `.ps1` 将目标目录参数化为 `${SKILLS_HOME}`，默认按平台探测（WorkBuddy / Kimi / Qoder / `.claude`）；保留 pip 安装、所有权、幂等逻辑。
5. `pyproject.toml` / `CITATION.cff` / README 的项目名与描述中立化，版本号保留。

**阶段 C — 调用层解耦（B 类，核心）**
6. 宿主变量：引入 `${SKILL_DIR}`（由各平台注入），用**薄适配层**将 `${CLAUDE_SKILL_DIR}` → `${SKILL_DIR}`；绝不改写 22 references / 12 templates / FLOW prompts 的知识正文。
7. `Task` / `Skill` 工具调用抽象为"子技能调用协议"：在 SKILL.md 中保留原派发语义，增加平台无关描述（如"delegate to sub-skill X"），由各平台 agent 自行映射。
8. Agent `tools:` 白名单保留原值作为 Claude 兼容，新增平台中立能力声明段落。
9. `CLAUDE_BLOG_*` 环境变量统一重命名为 `BLOG_SKILL_*`（或 `BLOG_*`），在 `blog_preflight.py` / `load_untrusted_root.py` / `sync_flow.py` / runtime_paths.py 中做**变量层替换**，业务函数体不动。
10. 5 闸门交付合同：保留 `blog-delivery-contract.md` 规则原文；仅把宿主路径解析（可信绝对 scripts 根、nonce 状态目录）做成平台可配置项；**blocking reviewer、≥90/P0=0、3 次修复上限不变**。

**阶段 D — 测试与文档**
11. 测试断言中的 Claude 路径/CLI 参数化；保留所有测试覆盖意图；fixtures 双轨（Claude CLI 快照归档 + 通用 manifest 快照）。
12. 文档新增"平台适配指南"，说明 WorkBuddy / Kimi / Qoder 的安装与调用映射；原 Claude 段落作为兼容章节保留。
13. 回归：重跑两次基线 + `brain/tests/`，确保 passed 不低于 1644、无新增 failed。

**阶段 E — 交付**
14. 生成迁移映射表（原路径 → 新实现），对 A/B/D 每项给出等价实现或降级说明，更新 `KNOWLEDGE_PRESERVATION.md` 状态。

---

## 8. 可能无法实现完全兼容的技术问题（诚实评估）

| # | 问题 | 影响 | 建议降级/等价机制 |
|---|---|---|---|
| 1 | **`Task` / `Skill` 子代理调度**：Claude Code 的 blocking reviewer、subagent 并行调度在非 Claude 平台没有一一对应的原语 | 5 闸门中 Gate 4（blocking reviewer）在不同平台执行方式不同 | 保留规则与 rubric 文本；在目标平台用其原生 subagent/串行复核实现"阻断"语义；若平台无 subagent，则以脚本化评分 + 人工确认替代，但需明确记录为降级 |
| 2 | **`${CLAUDE_SKILL_DIR}` Markdown 宿主替换**：这是 Claude Code 专有机制，其他平台可能不注入同名变量 | 53 个文件中的路径解析 | 做薄适配层 + 相对路径回退（从 SKILL.md 所在目录解析），并保留脚本内绝对路径校验（安全围栏不可降级） |
| 3 | **WebFetch / WebSearch 工具**：agent `tools:` 白名单中的工具名是 Claude 专有；Kimi/Qoder 的联网工具能力不一 | 调研/事实核查/话语研究 skill 的实时检索 | 保留方法论与检索 prompt，抽象"检索接口"；无联网工具时降级为"用户提供 SERP/来源 JSON"输入模式（项目已支持离线 GSC/SERP JSON 输入） |
| 4 | **图片/音频生成**：Banana MCP、Gemini API、`@ycse/nanobanana-mcp` 绑定特定运行时与付费账号 | `blog-image` / `blog-audio` 生成功能 | 文档与 4 级 hero 阶梯逻辑保留；目标平台若无 MCP，降级为 API 直连 + 图库/免费源；付费路径保持 opt-in |
| 5 | **NotebookLM 浏览器会话**：patchright + Google cookie 的登录态在 CI/受限平台难复刻 | `blog-notebooklm` 源基研究 | 保留方法；提供"导出笔记 JSON 导入"离线路径；无浏览器运行时则该 skill 标记不可用但不删除 |
| 6 | **128-bit nonce 围栏安全契约**：依赖 Claude 工具白名单 + 项目根 BRAND/VOICE/DISCOURSE 自动加载语义 | 不可信数据防护 | 规则与 `load_untrusted_root.py` 强制力必须随运行时代迁移；若平台无自动加载，改为显式声明输入文件，安全语义不降级 |
| 7 | **原版测试已有 39 failed / 5 errors**：XSS/SVG/Google 相关 | 无法承诺"全绿"基线 | 迁移对照以 `1644 passed` 为下限，不修复原版缺陷、不改动断言来制造通过 |
| 8 | **未提交的 74 个重命名修改**：与迁移目标重叠但状态半成品 | 若直接在其上开发会产生大量冲突 | 必须由用户先决策；推荐从标签基线开新分支，将该修改作为参考补丁而非基础 |
| 9 | **90+ 测试依赖可选运行时**（patchright / google-* / pwsh） | 本地无法全覆盖验证 | 以 CI matrix + 安装可选依赖补跑；记录未覆盖项，不以 skip 冒充通过 |

---

## 9. 第一阶段完成状态

- [x] Git 状态检查与保护（标签/备份分支/worktree）
- [x] 递归审计全部资产（1052 文件）
- [x] Claude 专属依赖全仓搜索与 A/B/C/D 分类
- [x] 专业知识保护清单（22 类能力）
- [x] 原版测试基线（39F/1644P/104S/5E）
- [x] 六份审计文档生成

**已停止。等待用户确认，不自动进入第二阶段。**
