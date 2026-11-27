# SKILL_REGISTRY — 可独立调用模块注册表

> 31 个子技能均为**独立模块**：保留各自的 `SKILL.md`、references、scripts 原文，可单独加载执行，也可由 `skills/blog/SKILL.md` 编排器组合调用。
> 本注册表只登记路径、触发条件与依赖，**不复制、不改写任何模块的技能正文**。

## 注册表

| 模块 | 路径 | 触发/用途 | 关键依赖 | 独立调用 |
|---|---|---|---|---|
| blog（编排器） | `skills/blog/SKILL.md` | 30 命令路由、6 支柱、评分、5 agents | 全部子技能、22 refs、12 tpl、scripts | 是 |
| blog-write | `skills/blog-write/SKILL.md` | 从零写新文章并过闸门 | templates、references、reviewer、scripts | 是 |
| blog-rewrite | `skills/blog-rewrite/SKILL.md` | 改写/优化已有文章 | analyze、图表、评审、scripts | 是 |
| blog-analyze | `skills/blog-analyze/SKILL.md` | 5 类 100 分打分 | `scripts/analyze_blog.py`、quality-scoring.md | 是 |
| blog-brief | `skills/blog-brief/SKILL.md` | 单篇内容 brief | research、template 选择 | 是 |
| blog-outline | `skills/blog-outline/SKILL.md` | SERP 驱动大纲 | research packet、templates | 是 |
| blog-calendar | `skills/blog-calendar/SKILL.md` | 月度/季度编辑日历 | strategy、topic 列表 | 是 |
| blog-strategy | `skills/blog-strategy/SKILL.md` | 博客定位与内容支柱 | 集群规划 | 是 |
| blog-seo-check | `skills/blog-seo-check/SKILL.md` | 写后 SEO 校验 | `agents/blog-seo.md`、analyze | 是 |
| blog-schema | `skills/blog-schema/SKILL.md` | 单篇 JSON-LD 生成 | schema-stack.md、render.py | 是 |
| blog-geo | `skills/blog-geo/SKILL.md` | AI 引用就绪审计 | `scripts/ai_citation_score.py`、ai-crawler-guide.md | 是 |
| blog-audit | `skills/blog-audit/SKILL.md` | 全站健康评估 | analyze、cannibalization、decay | 是 |
| blog-cannibalization | `skills/blog-cannibalization/SKILL.md` | 关键词重叠检测 | sentence-transformers（可选） | 是 |
| blog-factcheck | `skills/blog-factcheck/SKILL.md` | 统计与来源核验 | WebFetch、来源分层 | 是 |
| blog-persona | `skills/blog-persona/SKILL.md` | 写作人格/语气管理 | references/personas、style_learn.py | 是 |
| blog-brand | `skills/blog-brand/SKILL.md` | BRAND.md + VOICE.md 上下文 | `load_untrusted_root.py` | 是 |
| blog-discourse | `skills/blog-discourse/SKILL.md` | 近 30 天话语研究 | `scripts/discourse_research.py`、WebSearch | 是 |
| blog-taxonomy | `skills/blog-taxonomy/SKILL.md` | 标签/分类建议、审计、同步 | CMS API（默认 dry-run） | 是 |
| blog-repurpose | `skills/blog-repurpose/SKILL.md` | 多平台再利用草稿 | distribution-playbook.md | 是 |
| blog-decay | `skills/blog-decay/SKILL.md` | GSC 内容衰减检测 | `scripts/content_decay.py`、GSC 导出 | 是 |
| blog-style | `skills/blog-style/SKILL.md` | 作者语气统计学习 | `scripts/style_learn.py` | 是 |
| blog-chart | `skills/blog-chart/SKILL.md` | **内部模块**：数据→SVG 图表 | `scripts/generate_chart_svg.py` | 由编排器调用 |
| blog-image | `skills/blog-image/SKILL.md` | 生成 hero/插图/OG 图 | Gemini API / MCP；references 4 篇 | 是（付费需同意） |
| blog-audio | `skills/blog-audio/SKILL.md` | TTS 旁白生成 | Gemini TTS；references 2 篇 | 是（付费需同意） |
| blog-google | `skills/blog-google/SKILL.md` | PSI/Crux/GSC/GA4/NLP/YouTube/Keywords | Google API 凭据 4 级；scripts 13 | 是 |
| blog-notebooklm | `skills/blog-notebooklm/SKILL.md` | 源基问答 | patchright + 登录会话；scripts 11 | 是（需浏览器） |
| blog-cluster | `skills/blog-cluster/SKILL.md` | 主题集群规划 + 自动执行 | references 3 篇、blog-write | 是 |
| blog-flow | `skills/blog-flow/SKILL.md` | FLOW find/optimize/win 提示词 | references/prompts 约 30 条 | 是 |
| blog-multilingual | `skills/blog-multilingual/SKILL.md` | 一键写作+翻译+本地化+hreflang | translate、localize、write | 是 |
| blog-translate | `skills/blog-translate/SKILL.md` | SEO 优化翻译 | references 2 篇、`blog-translator` | 是 |
| blog-localize | `skills/blog-localize/SKILL.md` | 区域文化深度适配 | cultural-adaptation.md | 是 |
| blog-locale-audit | `skills/blog-locale-audit/SKILL.md` | 多语言 QA（完整性/hreflang/parity） | 只读审计 | 是 |

> 共 32 个技能目录（1 编排器 + 31 子技能）；`blog-update` 是路由别名（→ blog-rewrite），不单独占目录。

## 模块独立调用契约

1. 读取模块的 `SKILL.md` 全文，按其前置条件执行；**不加载其他模块正文**，除非该模块明确要求。
2. 通过 `adapters/variable-map.json` 解析绝对路径；脚本一律从 `BLOG_SCRIPT_DIR` 或模块 `scripts/` 的可信根执行。
3. 需要角色时按 `docs/EXECUTION_PROTOCOL.md` §5 选择多/单 Agent 模式；模块本身不关心平台。
4. 一个模块的输出若进入写作交付链，必须经 `skills/blog/references/blog-delivery-contract.md` 的 5 闸门；纯分析类模块（analyze/geo/audit/decay 等）按各自 SKILL.md 输出报告即可。
5. 不得因模块化而拆分或删除任何模块的 references/templates/scripts——它们随模块原样保留。

## 与外部知识库的关系

`brain/` 是内嵌的证据门控知识库（22 分类 wiki + source ledger + 22 脚本），不是插件交付载荷；作为可选扩展，由 `brain/SKILL.md` 与其多平台入口（`AGENTS.md` / `CODEX.md` / `GEMINI.md`）独立访问。blog-skills 引擎不依赖 brain 才能运行。
