# ASSET_INVENTORY — 全量资产盘点

> 审计对象：`/Users/workspace/ai_workspace/my-workspace/blog-skills`
> 审计基线：Git HEAD `4f9c2cb`（clean 原版，v2.3.2）；当前工作区另有 74 个未提交重命名修改。
> 统计口径：排除 `.git/`；包含嵌套 `brain/` 子项目。所有数字来自实际 `find` / `grep` 统计，非预设。

## 0. 仓库总体规模

| 指标 | 实际值 |
|---|---|
| 文件总数（排除 `.git`） | **1052** |
| 目录总数 | **179** |
| 提交 HEAD | `4f9c2cb8fd17f594e868d6c2ce0e8fb2c971f987`（2026-11-03，Merge PR #107） |
| 版本 | `2.3.2`（`pyproject.toml` / `.claude-plugin/plugin.json` / `CITATION.cff`） |
| 标签 | 30 个（`v1.0.0` … `v2.3.2`） |
| 远程 | `https://github.com/AgriciDaniel/claude-blog.git` |
| 当前分支 | `main` |
| 未提交修改 | 74 文件 / +243 / -243（部分 `claude-blog`→`blog-skills` 重命名） |

文件类型分布（`find` 实测，前 18 类）：

| 扩展名 | 数量 | 扩展名 | 数量 |
|---|---|---|---|
| `.md` | 580 | `.lock` | 6 |
| `.json` | 193 | `.sh` | 4 |
| `.py` | 175 | `.ps1` | 4 |
| `.txt` | 23 | `.canvas` | 4 |
| `.svg` | 18 | `.yaml` | 2 |
| `.yml` | 11 | `.toml` | 2 |
| `.html` | 8 | `.mjs` | 2 |

## 1. 顶层目录结构（原版实际）

```
blog-skills/
├── .claude-plugin/        # Claude 插件清单（plugin.json / marketplace.json / icon.png）
├── .github/               # CI、issue 模板、安全/贡献文档、validate_plugin 脚本
├── .gitattributes / .gitignore / .mcp.example.json / .pre-commit-config.yaml
├── agents/                # 5 个主 Agent
├── assets/                # 品牌/演示资产（SVG/GIF）
├── brain/                 # 内嵌自包含证据门控 Obsidian 知识库（独立子项目）
├── branding/              # 品牌图表生成脚本
├── data/                  # legacy-install-ownership.json / google-updates.json
├── docs/                  # 15 份文档
├── scripts/               # 23 个根级 Python 脚本 + 1 PowerShell
├── skills/                # 32 个技能目录（主引擎 + 31 子技能）
├── tests/                 # 78 个 test_*.py + fixtures + windows smoke
├── CHANGELOG.md / CITATION.cff / CLAUDE.md / LICENSE / NOTICE
├── install.sh / install.ps1 / uninstall.sh / uninstall.ps1
├── pyproject.toml / requirements.txt / requirements.lock / uv.lock / README.md
```

## 2. Skills 资产（核心）

**数量：33 个 `SKILL.md`（32 个在 `skills/` + 1 个 `brain/SKILL.md`）；32 个技能目录 = 1 编排器 + 31 子技能；30 个用户 `/blog` 命令。**

主引擎：`skills/blog/SKILL.md`（命令路由、平台检测、6 支柱、100 分评分、22 references、12 templates、5 agents、不可信数据契约）。

子技能目录及文件数（`find` 实测）：

| 目录 | 文件数 | 目录 | 文件数 |
|---|---|---|---|
| `skills/blog/` | 35 | `skills/blog-notebooklm/` | 20 |
| `skills/blog-flow/` | 37 | `skills/blog-audio/` | 14 |
| `skills/blog-google/` | 36 | `skills/blog-image/` | 9 |
| `skills/blog-chart/` | 4 | `skills/blog-cluster/` | 4 |
| `skills/blog-translate/` | 3 | `skills/blog-write/` | 3 |
| `skills/blog-persona/` | 2 | `skills/blog-discourse/` | 2 |
| 其余 20 个单文件子技能 | 各 1 | | |

20 个单文件子技能：`blog-analyze`、`blog-audit`、`blog-brand`、`blog-brief`、`blog-calendar`、`blog-cannibalization`、`blog-decay`、`blog-factcheck`、`blog-geo`、`blog-locale-audit`、`blog-localize`、`blog-multilingual`、`blog-outline`、`blog-repurpose`、`blog-rewrite`、`blog-schema`、`blog-seo-check`、`blog-strategy`、`blog-style`、`blog-taxonomy`。

## 3. Agents

**数量：20 个 agent `.md` 文件（5 主 + 15 brain）。**

- 主 Agents：`agents/blog-researcher.md`、`agents/blog-writer.md`、`agents/blog-seo.md`、`agents/blog-reviewer.md`、`agents/blog-translator.md`
- Brain Agents（15）：`brain/agents/blog-{writing,persona,geo,monitoring,data,flow,distribution,strategy,cluster,multilingual,schema,eeat,quality}-curator.md`、`brain/agents/claude-blog-secretary.md`、`brain/agents/workflow-coverage.md`
- 每个文件带 Claude frontmatter（`name` / `description` / `tools` 白名单）。

## 4. References

**数量：263 个文件，分布于 12 个 `references/` 目录。**

目录清单（实际路径）：
`brain/references/`；
`skills/blog/references/`（22 篇核心知识）；
`skills/blog-write/references/`；
`skills/blog-audio/references/`；
`skills/blog-chart/references/`；
`skills/blog-cluster/references/`；
`skills/blog-flow/references/`（含 `prompts/**` 约 30 条 FLOW 提示词 + `flow-prompts.lock`）；
`skills/blog-google/references/`；
`skills/blog-image/references/`；
`skills/blog-notebooklm/references/`；
`skills/blog-persona/references/`；
`skills/blog-translate/references/`。

`skills/blog/references/` 22 篇：`ai-crawler-guide.md`、`ai-slop-detection.md`、`blog-delivery-contract.md`、`cognitive-load.md`、`content-rules.md`、`content-templates.md`、`cta-placement.md`、`distribution-playbook.md`、`editorial-heuristics.md`、`eeat-signals.md`、`flow-alignment.md`、`geo-optimization.md`、`google-landscape-2026.md`、`internal-linking.md`、`orchestration-details.md`、`platform-guides.md`、`quality-scoring.md`、`research-quality.md`、`schema-stack.md`、`synthesis-contract.md`、`video-embeds.md`、`visual-media.md`。

## 5. Templates

**数量：75 个文件（含 `template-brain` / `personas`），其中 12 套核心文章模板在 `skills/blog/templates/`。**

12 套模板：`how-to-guide.md`、`listicle.md`、`case-study.md`、`comparison.md`、`pillar-page.md`、`product-review.md`、`thought-leadership.md`、`roundup.md`、`tutorial.md`、`news-analysis.md`、`data-research.md`、`faq-knowledge.md`。
另有 `docs/TEMPLATES.md`（选用信号与 6 种 section marker）。

## 6. 脚本

| 类别 | 数量 | 路径 |
|---|---|---|
| 根级 Python 脚本 | 23 | `scripts/*.py`（见下） |
| Windows 脚本 | 1 | `scripts/windows_installer_ownership.ps1` |
| 子技能 Python 脚本 | 约 50 | `skills/blog-{audio,google,notebooklm,chart,image,flow,discourse}/scripts/**` |
| Brain Python 脚本 | 22 | `brain/scripts/*.py` |
| 品牌脚本 | 1 | `branding/scripts/generate_diagrams.py` |
| GitHub 脚本 | 1 | `.github/scripts/validate_plugin_tolerate_reserved_name.py` |

`scripts/*.py` 清单（23）：`ai_citation_score.py`、`analyze_blog.py`、`blog_hygiene.py`、`blog_preflight.py`、`blog_render.py`、`blog_studio_status.py`、`check_google_currentness.py`、`check_secrets.py`、`cognitive_load.py`、`consistency_check.py`、`content_decay.py`、`dependency_smoke.py`、`discourse_research.py`、`generate_hero.py`、`installer_ownership.py`、`lint_prose.py`、`load_untrusted_root.py`、`quality_gate.py`、`style_learn.py`、`sync_flow.py`、`sync_google_updates.py`、`validate_public_release.py`、`validate_skills.py`。

## 7. 测试用例

| 类别 | 数量 |
|---|---|
| `tests/test_*.py` | 78 |
| `brain/tests/test_*.py` | 9 |
| 合计测试模块 | 87 |
| 测试 fixtures | `tests/fixtures/**`（含 `plugin_validate/` 6 个 Claude CLI 输出快照、`golden_draft/`）、`brain/tests/fixtures/**` 5 个 |
| Windows smoke | `tests/windows/windows_installer_ownership_smoke.ps1` |

## 8. 配置与文档

- 配置文件：215 个（`.json` / `.yaml` / `.yml` / `.toml` / `.lock` / `.cff`，含 brain 数据账本）。
- 文档：`README.md`、`CLAUDE.md`、`CHANGELOG.md`、`docs/*.md`（15 份：`ARCHITECTURE.md`、`AUDIT-2026-08-25.md`、`AUDIT-2026-10-07.md`、`AUDIT-FOLLOWUP-2026-10-07.md`、`COMMANDS.md`、`CONTRIBUTORS.md`、`DEMO.md`、`INSTALLATION.md`、`MCP-INTEGRATION.md`、`PRIVACY.md`、`PUBLISHING.md`、`RELEASE_CHECKLIST.md`、`TEMPLATES.md`、`TODO.md`、`TROUBLESHOOTING.md`）、`brain/docs/*.md`。
- 工作流：3 个（`.github/workflows/ci.yml`、`.github/workflows/google-currentness.yml`、`brain/.github/workflows/ci.yml`）。
- 安装/分发：`install.sh`、`install.ps1`、`uninstall.sh`、`uninstall.ps1`、`brain/install.sh`、`brain/uninstall.sh`、`.claude-plugin/*`。
- 示例：`brain/examples/sample-vault/**`（含 wiki / sources / deliverables）、`docs/DEMO.md`、`assets/*.gif`。
- 依赖清单：`requirements.txt`、`requirements.lock`、`uv.lock`、`pyproject.toml`、子技能各自 `requirements.txt` / `requirements.lock`。

## 9. 外部依赖

- Python 核心：`textstat`、`beautifulsoup4`（必需）；
- 可选：`lxml`、`jsonschema`、`spacy`、`sentence-transformers`、`scikit-learn`、`language-tool-python`；
- Google：`requests`、`google-api-python-client`、`google-auth*`、`google-analytics-data`、`google-ads`（可选 `ads` extra）；
- 呈现：`patchright==1.63.0`、`weasyprint`、`google-genai`、`markdown`、`Pillow`；
- 开发：`pytest`、`PyYAML`、`detect-secrets` 等；
- 外部服务：Google Search Console / GA4 / PageSpeed / CrUX / YouTube / Ads API、NotebookLM（浏览器登录）、Gemini API、Banana MCP、Openverse / Unsplash / Pexels / Pixabay、DataForSEO MCP（可选付费）、FLOW 仓库（CC BY 4.0 同步内容）。

## 10. 相互依赖关系（高层）

```
/blog (orchestrator)
 ├─ 22 references + 12 templates             （知识层，零外部依赖）
 ├─ 31 sub-skills                             （方法层）
 │   ├─ blog-google / notebooklm / image / audio → 外部 API / 浏览器
 │   └─ blog-flow / cluster / translate ...   → 方法 + 技能链
 ├─ 5 agents (researcher/writer/seo/reviewer/translator)
 └─ scripts/*.py                              （执行层：评分/闸门/渲染/安全）
      └─ blog_delivery_contract（5 闸门）→ blog_preflight.py + reviewer(阻断) 
brain/ （证据门控知识库）← ingest/synthesize/render 脚本 ← specs/schemas/references
```
