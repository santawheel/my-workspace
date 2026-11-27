# COMPATIBILITY.md — 通用契约与未验证边界

> 判定规则：本仓库不再维护平台专属入口，也不把离线测试说成真实客户端验证。
> 状态仅使用：`仓库内验证` / `可选能力` / `未验证`。
> 安装成功 = 复制整个 `ai-blog-writer-skills/` 目录到目标 agent 的 skills 发现目录，根 `SKILL.md` 能被读取，首次调用能自动解析绝对路径。

## 1. 通用契约：只要三条前提，不挑宿主

| 前提 | 判定 | 不满足时 |
|---|---|---|
| 能发现并读取 `SKILL.md` | 所有支持 Agent Skills 规范的运行时都应做到 | 宿主无法发现技能，另行配置 skills 目录 |
| Python 3.11+ | `adapters/doctor.py` 检查，低于下限报 FAIL | 换用满足版本的 Python，安装 Python 3.11+ |
| 文件读写与 shell（命令行环境） | `adapters/render.py` 与 `adapters/run.py` 需要 | 该宿主不在支持范围内，不做专属入口 |

这三条是通用协议的全部前提。PDF、截图、Google 数据、NotebookLM、Gemini 图像与语音都不是安装成功的前提，缺失时按第 3 节降级。

## 2. 仓库内验证的能力

| 能力 | 状态 | 证据 |
|---|---|---|
| 复制整目录到任意目标目录 | 仓库内验证 | `tests/test_generic_end_to_end.py::test_copy_folder_bootstrap_render_run_gates` |
| 首次调用自动生成路径缓存 | 仓库内验证 | `tests/test_generic_bootstrap.py` 10 个用例 |
| 输出流替换 `${BLOG_*}` 且不改源文件 | 仓库内验证 | `tests/test_generic_render.py` 8 个用例 |
| 运行桥注入环境变量并拒绝越界脚本 | 仓库内验证 | `tests/test_generic_run.py` 8 个用例 |
| 缺可选依赖时报 WARN 而不是 FAIL | 仓库内验证 | `tests/test_generic_doctor.py` 6 个用例 |
| 根入口声明新发现名 | 仓库内验证 | `tests/test_generic_protocol_docs.py` |
| 5 闸门、100 分评分、≥90 / 零 P0 / nonce 合约 | 仓库内验证（能力资产仅在授权范围内修改 Google 凭据路径） | `tests/fixtures/capability-hashes-before.json` 与复核脚本零差异；`REGRESSION_REPORT.md` |

## 3. 可选能力与降级

| 能力 | 状态 | 降级路径 |
|---|---|---|
| 写作、改写、分析、SEO 检查、事实核查、评审 | 核心能力，默认可用 | 无外部 API 依赖 |
| 联网研究（web search / web fetch） | 可选 | 由 `adapters/tool-profile.json` 声明宿主实际工具；未配置时离线输入降级 |
| Google Search Console / PageSpeed / GA4 | 可选 | 缺 `googleapiclient` 或凭据时报 WARN / 未验证 |
| PDF 与截图闸门（Gate 3） | 可选 | 缺 `patchright` / Chromium / `weasyprint` 时阻断 Gate 3，不假装通过 |
| NotebookLM 会话 | 可选 | 缺浏览器或登录态时跳过 |
| Gemini 图像与语音 | 可选 | 付费路径 opt-in；无密钥时走免费或手工路径 |

## 4. 真实宿主未验证

没有在任何真实 agent 客户端里复制安装并跑完整任务。`[待验证]`

- 不把 `tests/test_platform_adapters.py` 算作真实 WorkBuddy / CodeBuddy / Kimi / Qoder 客户端验证；该文件现只断言平台入口不存在，不执行任何任务。
- 不声称 Claude Code、Codex CLI、Cursor 通过真实安装；本版本不为它们写专属入口。
- 要在某个真实宿主上标"已验证"，需要在该宿主里实际复制目录、读取 `SKILL.md`、跑通一次完整写作任务，并记录环境、命令与结果。

## 5. 不再维护的内容

- `platforms/workbuddy/`、`platforms/kimi/`、`platforms/qoder/`、`platforms/generic/` 及其安装脚本已删除。
- 任何平台专属 frontmatter 字段（如 `context: fork`、`whenToUse`）不再写入本仓库。
- 旧的多平台官方事实表保留在 git 历史中，不再作为当前兼容性结论。

## 6. 历史文档来源

旧的平台事实研究抓取于 2026-11-24，URL 保留在 git 历史中供追溯；它们不是当前通用协议的兼容性证明。新协议只要求第 1 节的三条前提。
