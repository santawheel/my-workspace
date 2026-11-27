# my-workspace

![my-workspace — Agent Skills 精选集](https://img.shields.io/badge/Agent_Skills-精选集-blue?style=for-the-badge)

[![Stars](https://img.shields.io/github/stars/xiaohongaiweno/my-workspace?style=for-the-badge&logo=github&label=Stars&color=2563eb)](https://github.com/xiaohongaiweno/my-workspace/stargazers)
[![Forks](https://img.shields.io/github/forks/xiaohongaiweno/my-workspace?style=for-the-badge&logo=github&label=Forks&color=0891b2)](https://github.com/xiaohongaiweno/my-workspace/forks)
[![Last Commit](https://img.shields.io/github/last-commit/xiaohongaiweno/my-workspace?style=for-the-badge&color=475569)](https://github.com/xiaohongaiweno/my-workspace/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> 一个持续整理的 **Agent Skills 精选集**：收录经过实际使用验证、可直接复用的 Skill，覆盖自进化、研发协作、前端设计、质量审查、规划方法论等场景。拿来即用，也可按需裁剪。

兼容 **Claude Code、Codex CLI、Cursor** 及任何读取 `SKILL.md` 的平台。

## 这个仓库是干什么的

这里收集日常开发与研究中真正用得上、并经反复打磨的 Agent Skill。每个 Skill 都是一个自包含目录：

- 一份 `SKILL.md`，说明它**何时触发、怎么执行、产出什么**；
- 按需附带脚本、模板、参考资料等配套文件；
- 遵循通用的 Skill 约定，兼容主流 Agent 平台。

目标是沉淀"可复用的能力"，而不是一次性的提示词片段。

## Skill 清单

按用途分为十类：前九类为主力收录，第十类为社区补充。

### 一、Agent 元能力（自进化 / 技能工程）

> 不解决具体业务，解决"Agent 自己怎么变强"。

| 名称 | 定位 |
|---|---|
| [`self-improving-agent`](https://github.com/zhaono1/agent-playbook) | 基础自进化：记录执行全流程、错误归因、生成复用策略，闭环反馈避免重复犯错 |
| [`Capability Evolver`](https://github.com/EvoMap/evolver) | 进阶自进化：主动探测能力边界与短板，拆解失败模式并生成优化策略，属元学习级 |
| [`Skill Creator`](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | 技能全生命周期：需求定义 → 草稿 → 测试用例 → 评估 → 迭代，带成功率/延迟/Token 对比实验 |
| [`find-skills`](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | 技能发现与安装，依托 `skills` CLI 接入开放生态，搜索/安装/管理技能包 |

### 二、信息获取

| 名称 | 定位 |
|---|---|
| [`Tavily Search`](https://github.com/tavily-ai/skills/tree/main/skills/core/tavily-search) | 高精度智能搜索：隔离上下文污染、筛选优质数据源、结构化返回并控 Token，替代盲搜 |

### 三、研发流程与 Git 协作

| 名称 | 定位 |
|---|---|
| [`gh-cli`](https://github.com/github/awesome-copilot) | Git 集成：Issue 管理、PR 审查、代码提交与分支管理，贯穿研发全流程 |
| [`git-commit`](https://github.com/github/awesome-copilot/tree/main/skills/git-commit) | 提交自动化：按 Conventional Commits 分析 diff 生成 type/scope/description，支持智能分组暂存 |
| [`update-docs`](https://github.com/vercel/next.js/tree/canary/.agents/skills/update-docs) | 文档同步引导式工作流：按源码变更更新/创建文档，为 PR 审查时的文档完整性检查而设计 |
| [`fullstack-developer`](https://github.com/Shubhamsaboo/awesome-llm-apps) | 全栈专家角色：JS/TS 技术栈，React(Next.js) + Node.js + 主流数据库（原技能目录已迁移，暂链接来源仓库） |

### 四、前端设计与实现

| 名称 | 定位 |
|---|---|
| [`frontend-design`](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | UI 生成：一键产出符合 Tailwind 规范、适配 Vercel 部署的生产级组件与页面 |
| [`ui-ux-pro-max`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 极致用户体验的进阶之选（UI UX Pro Max 前端页面设计） |
| [`vercel-react-best-practices`](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices) | React 性能与工程规范，精准定位渲染性能瓶颈，前端必装 |
| [`better-auth-best-practices`](https://github.com/better-auth/skills) | 认证与安全最佳实践 |

### 五、质量保障与审查

| 名称 | 定位 |
|---|---|
| [`code-reviewer`](https://github.com/google-gemini/gemini-cli/tree/main/.gemini/skills/code-reviewer) | 全维度代码审查：可读性、性能、安全、规范、架构 |
| [`web-design-guidelines`](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | UI 代码审核：基于 Vercel Web Interface Guidelines，覆盖设计规范、a11y、UX，以 `file:line` 精准定位，每次拉取最新规范 |
| [`webapp-testing`](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | 端到端测试：Python + Playwright，自动起停前后端、DOM 检查、截图、日志捕获，"先探测再执行" |
| [`seo-audit`](https://github.com/coreyhaines31/marketingskills) | 网站体检，不懂技术也能用，可替代部分顾问工作 |

### 六、规划与设计方法论

| 名称 | 定位 |
|---|---|
| [`Superpowers`](https://github.com/obra/superpowers) | 强制设计先行：实现前完成需求澄清、方案对比、设计验证，分步引导并沉淀文档 |
| [`OthmanAdi/planning-with-files`](https://github.com/OthmanAdi/planning-with-files) | 把规划变成文件系统：持久化 markdown 规划，提供 `/plan` 等命令式交互，支持多 IDE（含 Copilot hooks） |

### 七、浏览器自动化

| 名称 | 定位 |
|---|---|
| [`agent-browser`](https://github.com/vercel-labs/agent-browser) | 给 AI 装上"手"，解放重复性"点点点"操作 |

### 八、内容写作、润色与 SEO

| 名称 | 定位 |
|---|---|
| [`blader/humanizer`](https://github.com/blader/humanizer) | 英文写作去 AI 痕迹：按 26 类模式标记并改写，不改原意、不绕过 AI 检测器，支持粘贴文本 / 文件 / 嵌入三种模式；MIT |
| [`op7418/Humanizer-zh`](https://github.com/op7418/Humanizer-zh) | Humanizer 汉化版：中文空话、重复、模板化表达编辑，31 个检查点分 A–F 六类，信息保真优先、保留作者声音；MIT |
| [`AgriciDaniel/claude-seo`](https://github.com/AgriciDaniel/claude-seo) | Claude Code SEO 审计插件：技术 SEO、Core Web Vitals、内容质量 / E-E-A-T、Schema.org、AI 搜索引用（GEO）、本地与电商 SEO；29 个子技能 + 20 个专精 agent，MIT；插件元数据版本 2.6.2 |
| [`AgriciDaniel/claude-blog`](https://github.com/AgriciDaniel/claude-blog) | Claude Code 博客写作插件：先检索分级来源再写作，独立 reviewer 百分制评分（低于 90 或有 P0 即阻断）与五道交付闸门；32 个技能 + 5 个 agent + 30 个 `/blog` 命令，支持多语言 hreflang、事实核查、GEO/AEO，MIT；插件元数据版本 2.3.2 |

### 九、技能仓库来源（合集，非单一技能）

| 名称 | 定位 |
|---|---|
| [`anthropics/skills`](https://github.com/anthropics/skills) | Anthropic 官方技能库 |
| [`vercel-labs/agent-skills`](https://github.com/vercel-labs/agent-skills) | Vercel 工程团队经验包，agent 可在合适任务中自动引用其规则（React/Next 性能、UI 规范等） |
| [`mattpocock/skills`](https://github.com/mattpocock/skills) | 工程经验拆成小而可组合的技能，不强制每个任务走同一套流程 |
| [`jimliu/baoyu-skills`](https://github.com/jimliu/baoyu-skills) | 来自 AI 社区博主宝玉老师的技能集 |
| [`cloudflare/skills`](https://github.com/cloudflare/skills) | Cloudflare 官方技能集 |
| [`janestreet/agent_skills`](https://github.com/janestreet/agent_skills) | Jane Street 官方技能合集，目前收录 `socratic-tutor`（苏格拉底式私人导师：诊断 → 0-5 级技能地图 → 单步提问 → 间隔复习 → 结业测评） |

### 十、其他补充收录

| 名称 | 定位 |
|---|---|
| [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) | 通过追问澄清需求 |
| [`tdd`](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) | 测试驱动开发 |
| [`architecture-diagram-skill`](https://github.com/konraddzbik/architecture-diagram-skill) | 专门生成可点击、可播放软件架构图的 Agent Skill |
| [`anatomy`](https://github.com/wheresryan22/anatomy) | 把抽象技术概念具象成一台可运转、可交互的虚拟机械机器，用零件运动还原原理本身 |
| [`diagram-design`](https://github.com/cathrynlavery/diagram-design) | 面向内容创作者的图表设计 Skill |
| [`Claude SEO` / SEO 相关](https://github.com/AgriciDaniel/claude-seo) | SEO 场景技能（与上文 `seo-audit` 同属 SEO 方向） |
| [`i have adhd skill`](https://github.com/ayghri/i-have-adhd) | ADHD 主题 Skill（说明待补充） |
| [`Ponytail skill`](https://github.com/DietrichGebert/ponytail) | 社区 Skill（说明待补充） |
| [`marketing skill`](https://github.com/coreyhaines31/marketingskills) | 营销主题 Skill（说明待补充） |
| [`Impeccable`](https://github.com/pbakaus/impeccable) | 社区 Skill（说明待补充） |
| [`Hallmark`](https://github.com/Nutlope/hallmark) | 社区 Skill（说明待补充） |

## 一句话安装

使用 [`skills` CLI](https://github.com/vercel-labs/skills) 按仓库地址安装，例如：

```bash
npx skills add https://github.com/cloudflare/skills
```

可安装清单（按仓库地址替换上面的 URL）：

```text
self-improving-agent、Capability Evolver、Skill Creator、find-skills、Tavily Search、
gh-cli、git-commit、update-docs、fullstack-developer、
frontend-design、ui-ux-pro-max、vercel-react-best-practices、better-auth-best-practices、
code-reviewer、web-design-guidelines、webapp-testing、seo-audit、
Superpowers、OthmanAdi/planning-with-files、agent-browser、
blader/humanizer、op7418/Humanizer-zh、
AgriciDaniel/claude-seo、AgriciDaniel/claude-blog、
anthropics/skills、vercel-labs/agent-skills、mattpocock/skills、jimliu/baoyu-skills、
cloudflare/skills、janestreet/agent_skills
```

> 注：名称到仓库地址的映射以各 Skill 官方说明为准；`owner/repo` 形式的名称可直接拼接为 `https://github.com/owner/repo`。

## 快速开始

克隆仓库：

```bash
git clone https://github.com/xiaohongaiweno/my-workspace.git
```

按需把某个 Skill 目录复制到你所用工具的 skills 目录，例如：

```bash
# Claude Code
cp -r my-workspace/<skill-name> ~/.claude/skills/

# Codex / 其他读取 SKILL.md 的平台
cp -r my-workspace/<skill-name> ~/.codex/skills/
```

也可以直接把整个仓库作为 Skill 源，按工具文档配置加载路径。

## 目录结构

```text
my-workspace/
├── README.md            # 本说明
├── LICENSE              # MIT 许可证
└── <skill-name>/        # 单个 Skill（自包含）
    ├── SKILL.md         # 触发条件与工作流
    ├── scripts/         # 配套脚本（可选）
    └── references/      # 参考资料（可选）
```

## 贡献

欢迎提交好用的 Skill：

1. Fork 本仓库并新建分支；
2. 按上面的结构添加一个自包含的 Skill 目录，并在对应分类表格中登记；
3. 提交 Pull Request，简要说明它的用途与验证场景。

## 许可证

[MIT](LICENSE)
