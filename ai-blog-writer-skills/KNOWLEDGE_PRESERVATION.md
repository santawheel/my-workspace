# KNOWLEDGE_PRESERVATION — 专业知识保护清单

> 目标：逐一识别原项目中所有专业能力，锁定文件与依赖，确保迁移零丢失。
> 根目录 `R = /Users/workspace/ai_workspace/my-workspace/blog-skills`；路径缩写：`SK=R/skills`、`REF=R/skills/blog/references`、`TPL=R/skills/blog/templates`、`SCR=R/scripts`、`AG=R/agents`、`BR=R/brain`。

## 1. 专业能力 → 文件映射（保护清单）

| # | 能力 | 归属文件（实际路径） | 依赖 | 可移植性 |
|---|---|---|---|---|
| 1 | 命令路由 / 平台检测 / 总编排 | `SK/blog/SKILL.md`、`REF/orchestration-details.md` | 31 子技能、23 根脚本、5 agents | 知识可移植；执行绑定宿主 |
| 2 | 写作方法论（6 支柱、answer-first） | `SK/blog/SKILL.md`、`REF/content-rules.md`、`REF/ai-slop-detection.md`、`REF/editorial-heuristics.md`、`REF/cognitive-load.md`、`SK/blog-write/SKILL.md`、`SK/blog-write/references/drafting-reference.md` | `SCR/cognitive_load.py`、`SCR/lint_prose.py`、`AG/blog-writer.md` | 规则纯知识；诊断脚本绑定执行 |
| 3 | 文章结构 / 12 类模板 | `TPL/*.md`（12）、`REF/content-templates.md`、`R/docs/TEMPLATES.md` | `SK/blog-write`、`SK/blog-outline` | 纯知识，完全可移植 |
| 4 | SEO 策略 / 页面 SEO 校验 | `SK/blog-strategy/SKILL.md`、`SK/blog-seo-check/SKILL.md`、`SK/blog-audit/SKILL.md`、`REF/google-landscape-2026.md`、`REF/internal-linking.md` | WebFetch/WebSearch、`SCR/analyze_blog.py`、`AG/blog-seo.md` | 知识可移植；实时校验绑定运行时 |
| 5 | 关键词研究 / SERP 分析 | `SK/blog-brief/SKILL.md`、`SK/blog-outline/SKILL.md`、`SK/blog-cluster/SKILL.md`、`SK/blog-google/scripts/keyword_planner.py`、`SK/blog-flow/references/prompts/find/keyword-research-prompt.md` | DataForSEO MCP / Google Ads API、`AG/blog-researcher.md` | 流程可移植；数据源绑定 API |
| 6 | 内容规划 / 编辑日历 / 主题集群 | `SK/blog-strategy/SKILL.md`、`SK/blog-calendar/SKILL.md`、`SK/blog-cluster/SKILL.md`、`SK/blog-cluster/references/{cluster-architecture,semantic-clustering,execution-workflow}.md` | 技能链 `blog-write`/`blog-chart`/`blog-image` | 知识可移植 |
| 7 | E-E-A-T | `REF/eeat-signals.md`、`SK/blog-{brief,write,geo,factcheck}/SKILL.md`、`BR/wiki/eeat/`（13 篇） | `AG/blog-reviewer.md`、`AG/blog-researcher.md` | 纯知识为主 |
| 8 | GEO / AEO / AI 引用 | `REF/geo-optimization.md`、`REF/ai-crawler-guide.md`、`SK/blog-geo/SKILL.md`、`SCR/ai_citation_score.py`、`BR/wiki/geo-aeo/`（13 篇）、`BR/schemas/geo-citation-audit-input.schema.json` | 无外部 API | 知识可移植；打分脚本绑定 Python |
| 9 | 事实核查 / 引用来源验证 | `SK/blog-factcheck/SKILL.md`、`SK/blog-notebooklm/SKILL.md`、`SK/blog-discourse/SKILL.md`、`BR/references/{source-ledger.json,claim-ledger.md,canon/*}`、`BR/wiki/sources/`（15 篇） | WebFetch；NotebookLM 需浏览器登录 | 方法可移植；抓取绑定网络 |
| 10 | 100 分质量评分 / 编辑审核 | `REF/quality-scoring.md`（30/25/15/15/15，阈值唯一真源）、`SK/blog-analyze/SKILL.md`、`SCR/analyze_blog.py`、`AG/blog-reviewer.md`、`REF/editorial-heuristics.md`、`BR/wiki/quality/`（12 篇） | reviewer blocking；P0=0 且 ≥90 才放行 | 评分表纯知识；执行绑定脚本/agent |
| 11 | 5 道交付闸门 | `REF/blog-delivery-contract.md`（权威）、`SK/blog-write/references/delivery.md`、`SCR/blog_preflight.py`、`SCR/blog_render.py`、`SCR/generate_hero.py`、`SCR/blog_hygiene.py`、`AG/blog-reviewer.md`、`REF/orchestration-details.md` | patchright/weasyprint、nonce、可信绝对脚本根 | **强工具绑定**，必须整体迁移 |
| 12 | 翻译 / 本地化 / 多语言 QA | `SK/blog-translate/SKILL.md` + `references/{translation-rules,cultural-adaptation}.md`、`SK/blog-localize/SKILL.md`、`SK/blog-locale-audit/SKILL.md`、`SK/blog-multilingual/SKILL.md`、`BR/wiki/multilingual/`（13 篇） | `AG/blog-translator.md` | 规则可移植；流程绑定 skill 链 |
| 13 | 内容更新 / 衰减治理 | `SK/blog-rewrite/SKILL.md`、`SK/blog-decay/SKILL.md`、`SK/blog-calendar/SKILL.md`、`SCR/content_decay.py`、`BR/wiki/rewriting/`（13 篇） | GSC 导出 JSON | 方法可移植；检测绑定本地文件 |
| 14 | Schema.org / JSON-LD | `SK/blog-schema/SKILL.md`、`REF/schema-stack.md`（25KB）、`SK/blog-chart/references/chart-input-schema.md`、`BR/wiki/schema/`（13 篇） | `SCR/blog_render.py` 内联 XSS-safe JSON-LD | 纯知识；渲染绑定运行时 |
| 15 | 图片 / 图表 / 视频 / 音频 | `SK/blog-image/SKILL.md` + `references/{gemini-models,mcp-route,mcp-tools,prompt-engineering-blog}.md` + `scripts/*`；`SK/blog-chart/SKILL.md` + `scripts/generate_chart_svg.py`；`REF/{visual-media,video-embeds}.md`；`SK/blog-audio/SKILL.md` + `references/{models,voices}.md` + `scripts/*`；`BR/wiki/media/`（13 篇） | Gemini API / Banana MCP / Openverse 等；图表脚本无外部依赖 | 规则可移植；生成强工具绑定 |
| 16 | 分发 / 再利用 | `REF/distribution-playbook.md`、`SK/blog-repurpose/SKILL.md`、`BR/wiki/distribution/`（12 篇） | 无外部发布（只写草稿） | 纯知识 |
| 17 | Persona / 品牌 / 风格学习 | `SK/blog-persona/SKILL.md` + `references/personas/`、`SK/blog-brand/SKILL.md`、`SK/blog-style/SKILL.md`、`SCR/style_learn.py`、`AG/blog-writer.md`、`SCR/load_untrusted_root.py` | BRAND.md / VOICE.md / DISCOURSE.md | 规范可移植；执行绑定脚本 |
| 18 | 分类法 / CMS 同步 | `SK/blog-taxonomy/SKILL.md`、`BR/wiki/deliverables/Taxonomy Governance Matrix.md` | WordPress/Shopify/Ghost/Strapi/Sanity API（默认 dry-run） | 建议可移植；同步绑定 API |
| 19 | 社媒话语研究 | `SK/blog-discourse/SKILL.md`、`SK/blog-discourse/scripts/discourse_research.py`、`SCR/discourse_research.py`、`REF/{research-quality,synthesis-contract}.md` | WebSearch | 方法可移植 |
| 20 | Google 数据接入 | `SK/blog-google/SKILL.md`、`references/{api-reference,auth-setup,rate-limits-quotas,search-currentness}.md`、`scripts/*`（13 脚本）、`assets/templates/*`（3 报告模板） | Google OAuth/API、4 级凭据、只读默认 | 强工具绑定 |
| 21 | NotebookLM 源基研究 | `SK/blog-notebooklm/SKILL.md`、`scripts/*.py`（11）、`references/{commands,troubleshooting}.md` | patchright 浏览器会话、Google cookie | 强工具绑定 |
| 22 | 安全 / 治理 / 不可信数据契约 | `SK/blog/SKILL.md` Untrusted-Data Contract、`SCR/load_untrusted_root.py`（128-bit nonce）、`SCR/check_secrets.py`、`SCR/validate_skills.py`、`SCR/validate_public_release.py`、`SCR/installer_ownership.py`、`BR/references/safety-gates.md` | 宿主工具白名单、CI | 规则可移植；强制力绑定代码 |

## 2. 关键真源（一票不可改）

| 真源 | 内容 | 文件 |
|---|---|---|
| 评分权重唯一真源 | 30/25/15/15/15，阈值 ≥90、P0=0 | `skills/blog/references/quality-scoring.md` |
| 交付顺序唯一权威 | 5 闸门顺序 + canonical delivery sequence | `skills/blog/references/blog-delivery-contract.md` |
| 路由唯一权威 | 30 命令 → 31 子技能 | `skills/blog/SKILL.md` |
| 证据脊梁 | 来源层级 / 置信度 / 日期 / 限制 | `brain/references/source-ledger.json`（301KB）、`claim-ledger.md`、`canon/*` |
| Brain 规格 | 工作流 / 交付物 / refusal rules | `brain/specs/claude-blog-brain.yaml` |

## 3. 按需加载的知识层明细

`skills/blog/references/` 22 篇：`ai-crawler-guide.md`（AI 爬虫/robots）、`ai-slop-detection.md`（两层编辑体检）、`blog-delivery-contract.md`、`cognitive-load.md`、`content-rules.md`、`content-templates.md`、`cta-placement.md`、`distribution-playbook.md`、`editorial-heuristics.md`（0–4 ordinal + P0–P3）、`eeat-signals.md`、`flow-alignment.md`（5 surface）、`geo-optimization.md`、`google-landscape-2026.md`、`internal-linking.md`、`orchestration-details.md`、`platform-guides.md`（9 平台）、`quality-scoring.md`、`research-quality.md`（5 维 + 陷阱类）、`schema-stack.md`、`synthesis-contract.md`（6 LAWs）、`video-embeds.md`、`visual-media.md`。

## 4. 脚本业务逻辑保护（23 根脚本）

- 评分：`analyze_blog.py`（5 类 100 分）、`ai_citation_score.py`（0–100 引用就绪启发式）、`cognitive_load.py`（每节概念密度）、`quality_gate.py`（pre-commit，默认 70，fail-closed）。
- 交付：`blog_preflight.py`（5 闸门 / nonce / digest / 最多 3 次修复）、`blog_render.py`（md→html→pdf，source sha256，XSS-safe JSON-LD，拒符号链接）、`generate_hero.py`（Banana MCP → Gemini → 图库 → Openverse 四级阶梯）、`blog_hygiene.py`、`blog_studio_status.py`。
- 研究/时效：`discourse_research.py`、`content_decay.py`（GSC QoQ ≥20%）、`sync_google_updates.py`、`check_google_currentness.py`。
- 风格/语言：`style_learn.py`、`lint_prose.py`。
- 同步/安全/CI：`sync_flow.py`、`load_untrusted_root.py`（128-bit nonce 围栏）、`check_secrets.py`、`consistency_check.py`、`dependency_smoke.py`、`validate_skills.py`、`validate_public_release.py`、`installer_ownership.py`。

## 5. Brain 知识库保护

- `brain/wiki/`：22 个分类 hub（`_index.md`）共 284 篇 Obsidian 双链 Markdown，分类：`briefs-outlines`(12)、`clusters`(12)、`concepts`(13)、`data-integrations`(13)、`decisions`(1)、`deliverables`(33)、`distribution`(12)、`eeat`(13)、`entities`(1)、`flow`(12)、`geo-aeo`(13)、`media`(13)、`meta`(4)、`monitoring`(13)、`multilingual`(13)、`personas`(13)、`platforms`(1)、`quality`(12)、`rewriting`(13)、`schema`(13)、`sources`(15)、`writing`(13)。
- `brain/references/`：`source-ledger.json`、`claim-ledger.md`、`CONFIDENCE_TAGS.md`、`canon/001–010*.md`、`evidence/**`、`adapter-manifest.json`、`safety-gates.md` 等。
- `brain/schemas/`：3 个 draft-07 输入契约。
- `brain/scripts/`：22 个脚本（`scaffold_vault` / `ingest_*` / `synthesize_*` / `render_*` / `lint_vault` / `audit_brain` / `source_evidence` / `verify_source_ledger` / `safe_write` / `package_release` 等），Brain 只读、不改外部系统。

## 6. 迁移保护结论

- **零修改区**：`REF/**`（22 篇）、`TPL/**`（12 篇）、`BR/wiki/**`、`BR/references/**`、`BR/schemas/**`、`SK/blog-flow/references/prompts/**`、`data/**`、`assets/**`。
- **连运行时代迁移区**：`blog_preflight.py`、`blog_render.py`、`generate_hero.py`、`load_untrusted_root.py`（安全围栏）及 Google / Gemini / NotebookLM / CMS 相关脚本与凭据约定。
- **等价于原版的质量红线**：总分 ≥ 90、P0 = 0、5 闸门顺序、blocking reviewer、128-bit nonce 围栏、3 次修复上限——这 6 项任何平台都必须实现，缺失即为降级，须在 `AUDIT_REPORT.md` 记录降级理由。
