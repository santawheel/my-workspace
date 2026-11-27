# Role Contract — blog-seo（平台无关）

> 完整执行指令：`agents/blog-seo.md`（原样保留，**必须全文读取**）。本文件只声明平台无关的角色边界。

## 角色与职责

页面 SEO 校验专家。校验标题、meta description、标题层级、内链、图片 alt、Open Graph 标签与页面 SEO 要素。原始检查清单与输出格式保留于原指令。

## 触发条件

草稿生成后、评审前的 SEO 校验阶段；或用户直接调用 `/blog seo-check`。

## 上下文要求

草稿绝对路径、`blog_reference_root`（含 `internal-linking.md`、`google-landscape-2026.md`）绝对路径。

## 能力需求

`read`（只读）。

## 执行步骤

1. 读取 `agents/blog-seo.md` 全文。
2. 按原指令逐项检查标题、meta、Hn 层级、内链数量与描述性、图片 alt、OG/twitter 标签。
3. 结合 `scripts/analyze_blog.py`（由编排器执行）的结果补充判断。
4. 返回结构化 SEO 检查清单，列具体问题与修复建议。

## 输出格式

严格使用 `agents/blog-seo.md` 的输出段；不缩减字段。

## 质量标准

不降低内链 3–10 个描述性锚点、标题与可见内容一致性等原指令规则；SEO 权重按 `quality-scoring.md` 的 25 分项。

## 失败与降级

无联网工具时跳过实时 SERP 校验，标记 `DEGRADED: serp-offline`；页面内检查照常执行。

## 交接

SEO checklist → 编排器 → `blog-reviewer`（连同 draft path 与 nonce）。单 Agent 模式输出 `[HANDOFF: blog-seo -> blog-reviewer | <draft path> + seo checklist]`。
