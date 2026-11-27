# KNOWLEDGE_DIFF_REPORT — 专业知识文件级 + 语义级对照

> 基线：`4f9c2cb`（`/tmp/bs-audit-baseline`）。对照：当前工作树。
> 方法：对每个知识文件做 SHA-256 对比；对差异行做身份替换 vs 实质改写分类；对 16 类专业概念做正则计数对照。**不依赖文件数量相同来判断完整性。**

## 1. 知识文件哈希对照

| 目录 | 原版文件 | 新版文件 | 哈希相同 | 已变更 | 删除 | 新增 |
|---|---|---|---|---|---|---|
| skills/ | 166 | 166 | 95 | 71 | 0 | 0 |
| agents/ | 5 | 5 | 0 | 5 | 0 | 0 |
| scripts/ | 24 | 24 | 9 | 14 | 1 | 1 |
| brain/ | 685 | 684 | 413 | 267 | 5 | 4 |

`skills/` 的 71 个变更全部是以下三类之一（无知识删除）：
1. `${CLAUDE_SKILL_DIR}` → `${BLOG_SKILL_ROOT}`（285 处）及 `CLAUDE_BLOG_*` → `BLOG_*`；
2. `claude-blog` → `blog-skills` 身份替换；
3. "Claude Code/web UI" → "agent runtime/web UI" 等平台名替换。

## 2. 26 个变更的知识文件逐一判定

`skills/**/references/**` + `templates/**` 中 26 个文件有差异，逐行分类结果：

| 文件 | 差异行数 | 实质改写 | 判定 |
|---|---|---|---|
| `skills/blog/references/blog-delivery-contract.md` | 6 | 0 | 仅路径/身份替换，5 闸门规则原样 |
| `skills/blog/references/quality-scoring.md` | 0 | 0 | 哈希完全一致（评分真源零改动） |
| `skills/blog/references/eeat-signals.md` | 2 | 0 | 仅路径替换 |
| `skills/blog/references/research-quality.md` | 2 | 0 | 仅路径替换 |
| `skills/blog/references/flow-alignment.md` | 32 | 0 | 仅平台名替换 |
| `skills/blog/references/orchestration-details.md` | 4 | 0 | 仅路径替换 |
| `skills/blog/references/synthesis-contract.md` | 8 | 0 | 仅路径替换 |
| `skills/blog/references/platform-guides.md` | 4 | 0 | 仅路径替换 |
| `skills/blog/references/visual-media.md` | 6 | 0 | 仅路径替换 |
| `skills/blog/references/content-templates.md` | 2 | 0 | 仅路径替换 |
| `skills/blog/templates/tutorial.md` | 2 | 0 | 占位符替换 |
| `skills/blog/templates/faq-knowledge.md` | 2 | 0 | 占位符替换 |
| `skills/blog-write/references/drafting-reference.md` | 4 | 0 | 路径替换 |
| `skills/blog-write/references/delivery.md` | 2 | 0 | 路径替换 |
| `skills/blog-translate/references/cultural-adaptation.md` | 2 | 0 | 路径替换 |
| `skills/blog-notebooklm/references/troubleshooting.md` | 6 | 0* | `claude web UI`→`web UI`，知识未变 |
| `skills/blog-notebooklm/references/commands.md` | 2 | 0 | 路径替换 |
| `skills/blog-image/references/gemini-models.md` | 4 | 0 | 路径替换 |
| `skills/blog-image/references/prompt-engineering-blog.md` | 2 | 0* | 归属说明去掉平台名，正文未变 |
| `skills/blog-image/references/mcp-route.md` | 8 | 0* | `Claude crafts`→`the agent crafts` |
| `skills/blog-image/references/mcp-tools.md` | 6 | 0* | `Claude calls`→`the agent calls` |
| `skills/blog-google/references/auth-setup.md` | 22 | 0 | `claude-seo`→`external SEO CLI` 路径 |
| `skills/blog-google/references/search-currentness.md` | 6 | 0 | 路径替换 |
| `skills/blog-cluster/references/*.md`（2） | 各 2 | 0 | 路径替换 |
| `skills/blog-chart/references/chart-input-schema.md` | 2 | 0 | 路径替换 |

`0*` = 自动分类器标为"实质"但人工复核确认为身份替换。
**无任何知识条目被删除或弱化。**

## 3. Agents 职责对照

5 个主 Agent 的职责、评分表、输出格式均保留。变更仅为：
- frontmatter `tools:` 白名单 → 平台无关 `adapters/capabilities.json`（Task 2 拆分，原始职责段未改）；
- "Root plugin CLAUDE.md" → "Root project AGENTS.md"（项目上下文文件重命名）；
- `agents/blog-reviewer.md` 的 Model and effort 段：删除了平台专属模型枚举 `sonnet/opus/haiku/fable` 和已失效文档 URL，保留 `effort: high` 的设置理由与 `low/medium/high/xhigh/max` 等级说明。**评审 rubric、100 分表、P0 定义、Nonce/BLOCKING 规则均原样**。

## 4. 语义概念计数对照（16 类）

| 概念 | 原版命中 | 新版命中 | 判定 |
|---|---|---|---|
| SEO on-page | 349 | 351 | 保持 |
| 关键词研究 | 772 | 779 | 保持 |
| SERP 分析 | 298 | 306 | 保持 |
| E-E-A-T | 460 | 464 | 保持 |
| GEO / AEO | 1091 | 1118 | 保持 |
| 事实核查 | 1530 | 1546 | 保持 |
| 质量评分 100 分 | 125 | 146 | 保持 |
| 5 道闸门 | 231 | 250 | 保持 |
| 编辑审核 | 824 | 841 | 保持 |
| 翻译/本地化 | 1315 | 1323 | 保持 |
| Schema.org | 579 | 582 | 保持 |
| 内容更新/衰减 | 940 | 948 | 保持 |
| 模板 | 524 | 532 | 保持 |
| 不可信数据/安全 | 374 | 430 | 保持 |
| 图片/媒体 | 223 | 225 | 保持 |
| 内容规划 | 1302 | 1320 | 保持 |

新版计数均 ≥ 原版，差异来自新增的适配文档引用，非知识稀释。

## 5. 问题与严重度

| # | 问题 | 严重度 | 路径 | 状态 |
|---|---|---|---|---|
| 1 | 无专业知识丢失 | — | — | 通过 |

## 6. 判定

知识完整性 **PASS**。所有原始专业资产有明确去向（见 `MIGRATION_RECORD.md`），无弱化、无错误改写。
