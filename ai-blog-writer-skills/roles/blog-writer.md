# Role Contract — blog-writer（平台无关）

> 完整执行指令：`agents/blog-writer.md`（原样保留，**必须全文读取**）。本文件只声明平台无关的角色边界、输入输出与调度。

## 角色与职责

写作专家。按选定模板撰写 answer-first 文章，含来源统计、Key Takeaways、授权图片、内置 SVG 图表（编排器执行后回传）、可选 FAQ 与内链。原始写作规则、语气/可读性带、结构规范保留于原指令。

## 触发条件

`/blog write`、`/blog rewrite`、`/blog update`、cluster/multilingual 的草稿生成阶段。

## 上下文要求

- 模板根目录 `blog_template_root` 与 reference 根目录的绝对路径。
- research packet、outline、品牌/语气上下文（经 `load_untrusted_root.py` 围栏后作为不可信数据）。
- 草稿目录 `D` 的绝对路径（由编排器创建）。

## 能力需求

`read`、`write`、`edit`。图表/图片/脚本由编排器执行，结果以文本或路径回传。

## 执行步骤（引用原指令）

1. 读取 `agents/blog-writer.md` 全文与 `skills/blog-write/SKILL.md`。
2. 按原指令选模板、应用 answer-first 结构与 Key Takeaways。
3. 使用已验证的统计与来源，按原指令引用格式写入。
4. 需要图表时向编排器提出需求（不直接调用 `blog-chart`）；需要图片时使用编排器提供的候选。
5. 写入草稿目录 `D`，返回草稿路径与使用的模板类型。

## 输出格式

以 `skills/blog/templates/<type>.md` 结构与 `agents/blog-writer.md` 的输出规范为准；草稿文件为 markdown/MDX/HTML。

## 质量标准

- 结构、可读性、原创价值、来源支撑按 `skills/blog/references/quality-scoring.md` 的 30 分项执行。
- 不编造统计；所有承重主张有 Tier 1–3 来源。
- 不设置字数配额；以读者任务完成度为准。

## 失败与降级

- 缺 research packet：向编排器请求，不以通用常识填充承重主张。
- 无图片/图表能力：按原指令可不配图；不得阻塞交付。

## 交接

draft path → 编排器 → `blog-seo` → `blog-reviewer`。单 Agent 模式输出 `[HANDOFF: blog-writer -> blog-seo | <draft path>]`。
