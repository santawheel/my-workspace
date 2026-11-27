---
name: ai-blog-writer-skills
description: >
  Platform-neutral entry point for the blog writing engine: 32 skill modules,
  12 article templates, 22 professional references, 5 role-based agents and a
  5-gate delivery contract with 100-point scoring. Routes writing, rewriting,
  analysis, planning, SEO, GEO/AEO, fact-checking, schema, topic clusters,
  multilingual publishing, media and Google-data tasks to the right module.
  Works with multi-agent or single-agent runtimes. Use when the user asks to
  create, revise, analyze, plan, translate, localize, audit or repurpose blog
  content, or invokes a /blog subcommand. Do not activate merely because the
  word "blog" appears in an unrelated coding or data task.
license: MIT
metadata:
  author: AgriciDaniel
  version: "2.3.2"
---

# ai-blog-writer-skills — 平台无关写作引擎入口

本文件是**平台无关主入口**。原有专业引擎保持在 `skills/blog/SKILL.md`，其正文、22 份 references、12 套模板、31 个子技能和 5 个 Agent 提示词**均未修改**；本入口只负责把通用运行时的路径和工具声明映射到原引擎。

## 通用安装与运行协议

复制整个目录到目标 agent 的 skills 发现目录即完成安装。宿主只需读取 `SKILL.md`、能执行 Python 3.11+，并提供基本文件读写与 shell（命令行环境）能力。

1. 读取 `docs/GENERIC_PROTOCOL.md`，按其中的顺序执行。
2. 用 `python3 adapters/render.py <file> --root <install-root>` 读取任何能力文件；首次调用会自动解析并缓存 6 个 `BLOG_*` 绝对路径，源文件不被改写。
3. 用 `python3 adapters/run.py --root <install-root> -- <script> [args...]` 执行可信脚本，注入环境变量；`--` 之后的参数属于目标脚本。
4. 用 `python3 adapters/doctor.py --root <install-root>` 查看就绪状态。可选依赖缺失记 WARN（警告），不代表安装失败。

## 加载顺序（通用协议）

1. 读取 `docs/GENERIC_PROTOCOL.md` — 复制即安装、自动 bootstrap、渲染与运行桥的完整顺序。
2. 调用 `adapters/bootstrap.py --root <install-root> --format json` 解析 6 个规范变量；`adapters/resolve.py` 只是兼容包装器，旧 `--platform` 参数不再影响路径。
3. 读取 `docs/EXECUTION_PROTOCOL.md` — 统一任务执行协议（输入/目标/上下文/工具/步骤/输出/质量/失败/交接，含多 Agent 与单 Agent 两种模式）。
4. 读取 `docs/SKILL_REGISTRY.md` — 确定任务对应的子技能模块；每个模块可独立调用。
5. 读取 `roles/` 下对应角色的契约，并按 `adapters/agent-bindings.json` 选择多 Agent 或单 Agent 执行模式。
6. 用 `adapters/render.py` 读取模块原文，用 `adapters/run.py` 执行可信脚本；进入 `skills/blog/SKILL.md` 的原始编排逻辑，所有专业规则以原引擎文件为准，本入口不重写、不简化。

## 规范变量（唯一真源）

| 规范变量 | 含义 | 解析方式 |
|---|---|---|
| `BLOG_SKILL_ROOT` | 当前技能模块安装根 | `adapters/bootstrap.py` |
| `BLOG_SKILLS_DIR` | 全部技能目录的绝对根 | `adapters/bootstrap.py` |
| `BLOG_SCRIPT_DIR` | 可信脚本绝对根 | `adapters/bootstrap.py` |
| `BLOG_RUNTIME_DIR` | 持久化运行时/凭据根，位于用户主目录 | `adapters/bootstrap.py` |
| `BLOG_REFERENCE_ROOT` | 共享参考资料绝对根 | `adapters/bootstrap.py` |
| `BLOG_TEMPLATE_ROOT` | 共享模板绝对根 | `adapters/bootstrap.py` |

`adapters/variable-map.json` 只记录变量名契约，不再作为独立解析入口。原引擎文件中的 `${BLOG_SKILL_ROOT}` 等占位符在 `render.py` 的输出流中等价替换，**不改写原文件正文**。

## 命令

与 `/blog <subcommand>` 等价的 30 个命令见 `skills/blog/SKILL.md` 的 Quick Reference 与 `docs/COMMANDS.md`。路由表原样保留于 `skills/blog/SKILL.md`；本入口不复制、不缩减。

## 质量红线（不可降级）

- 5 道交付闸门顺序以 `skills/blog/references/blog-delivery-contract.md` 为唯一权威。
- 100 分评分权重以 `skills/blog/references/quality-scoring.md` 为唯一真源。
- 交付条件：总分 ≥ 90、零 P0、blocking 评审通过、nonce 绑定；最多 3 次修复迭代。

详见 `docs/EXECUTION_PROTOCOL.md` 与 `KNOWLEDGE_PRESERVATION.md`。
