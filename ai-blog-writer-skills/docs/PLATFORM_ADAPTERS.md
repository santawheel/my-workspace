# 通用运行时适配指南

> 本文件描述任意 agent 如何加载与调度本技能；所有写作知识、评分、闸门规则仍在原文件中，未改动。
> 各平台专属入口已删除，按“复制整目录 + 通用协议”使用。

## 通用加载流程

1. 安装：把整个 `ai-blog-writer-skills/` 目录复制到宿主的 skills 发现目录。
2. 发现入口：宿主读取根 `SKILL.md`。
3. 解析路径：首次调用 `adapters/render.py` 或 `adapters/run.py` 时自动运行 `bootstrap.py`，把 6 个 `BLOG_*` 绝对路径缓存到用户主目录。
4. 选择模式：默认 `single-agent`，按 `docs/EXECUTION_PROTOCOL.md` 顺序扮演全部 5 个角色；宿主确实有子 Agent 能力时可按 `adapters/agent-bindings.json` 走 `multi-agent`。
5. 执行任务：按 `docs/SKILL_REGISTRY.md` 找到模块，用 `render.py` 读取原文，用 `run.py` 执行脚本，再按 `blog-delivery-contract.md` 过闸门。

## 工具声明

`adapters/tool-profile.json` 是中性能力名到宿主真实工具名的声明位置。`web_search`、`web_fetch`、`subagent` 等名字来自 `adapters/capabilities.json`，本仓库不写任何平台专属工具名。profile 为空时，联网研究等能力标为未配置，不虚构结果。

## 能力缺失时的降级

| 缺失能力 | 降级 | 是否阻断 |
|---|---|---|
| `subagent` | 单 Agent 模式，全角色顺序执行 | 否 |
| `web_search` / `web_fetch` | 用户提供 SERP/来源 JSON；`DEGRADED: research-offline` | 研究质量受影响，不虚构 |
| `shell` / `code_exec` | 无法运行闸门脚本 → Gate 1/2/3/5 阻断 | 是（不得跳过） |
| `browser` | Gate 3 阻断；NotebookLM 不可用 | 按闸门规则 |
| `image_gen` / `tts` | 使用已有 hero / 跳过可选媒体 | 否（付费路径需同意） |

## 调试与验证

```bash
python3 adapters/bootstrap.py --root "$(pwd)" --format json
python3 adapters/doctor.py --root "$(pwd)"
python3 adapters/render.py skills/blog/SKILL.md --root "$(pwd)"
python3 adapters/run.py --root "$(pwd)" -- scripts/analyze_blog.py --help
```

`adapters/resolve.py` 仅为旧调用者保留，已委托 `bootstrap.py`；`--platform` 参数不再影响路径解析。
