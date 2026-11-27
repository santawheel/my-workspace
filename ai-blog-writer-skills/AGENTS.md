# ai-blog-writer-skills — Agent 总入口（平台无关）

供加载项目级 `AGENTS.md` 的运行时使用。规范入口是根目录 `SKILL.md`；本文件提供角色与调度总览。

## 阅读顺序

1. `SKILL.md` — 平台无关主入口与变量规范。
2. `docs/EXECUTION_PROTOCOL.md` — 统一执行协议（九项要素 + 两种模式）。
3. `adapters/agent-bindings.json` — 角色调度绑定（多 Agent / 单 Agent）。
4. `roles/` — 5 个角色的平台无关执行契约。
5. `agents/` — 5 个角色的**原始完整提示词**（原样保留，执行时必须读取全文）。
6. `docs/SKILL_REGISTRY.md` — 31 个可独立调用的子技能模块。
7. `skills/blog/SKILL.md` — 原引擎编排逻辑（原样保留）。
8. `docs/PLATFORM_ADAPTERS.md` — 通用运行时适配指引（不针对具体 agent 维护入口）。

## 角色（职责与原提示词）

| 角色 | 契约（平台无关） | 原始完整指令（不可简化） |
|---|---|---|
| blog-researcher | `roles/blog-researcher.md` | `agents/blog-researcher.md` |
| blog-writer | `roles/blog-writer.md` | `agents/blog-writer.md` |
| blog-seo | `roles/blog-seo.md` | `agents/blog-seo.md` |
| blog-reviewer | `roles/blog-reviewer.md` | `agents/blog-reviewer.md` |
| blog-translator | `roles/blog-translator.md` | `agents/blog-translator.md` |

原始指令中的时代/平台专属表述（如 `WebFetch`、`Read`、`effort:`）由 `adapters/capabilities.json` 映射为平台能力；**提示词的规则、评分表、输出格式原样执行**。

## 两种执行模式

- **多 Agent 模式**：按 `adapters/agent-bindings.json` 的 `multi-agent.bindings` 派生子 Agent，每个子 Agent 读取自己的完整原始指令。
- **单 Agent 模式**：主 Agent 按 `single-agent.sequence` 顺序扮演全部角色，每个阶段输出必须带角色标记，按交接规范传递；**不得因缺少子 Agent 而跳过研究、写作、SEO、评审、翻译等任何专业步骤**。

## 不可变约束

- 不修改 `skills/**/references/**`、`skills/blog/templates/**`、`agents/*.md`、`scripts/*.py`、`brain/**` 的专业内容。
- 评审是 blocking gate，不是建议；C 类通用知识零修改。
- 遇到无法映射的平台能力，按 `docs/EXECUTION_PROTOCOL.md` 的失败处理走降级路径并记录，不得静默跳过。
- 编辑风格诊断是建议性的，not authorship detection；不参与评分、不阻断交付。
