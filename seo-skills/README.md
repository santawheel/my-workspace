# Universal SEO Skills

**通用 SEO 技能包**——一套可安装到任意支持 skills 的 agent 中的完整 SEO 审计能力，不依赖任何特定平台，也不含任何平台的品牌标识或对接代码。

支持的环境包括但不限于：Qoder、WorkBuddy、Kimi、Cursor、Gemini CLI、OpenAI Codex CLI、Cline、Aider。

它从一套成熟的 SEO 审计体系抽离而来，保留了全部领域能力（30 个子技能、21 个专业代理、70 个工具脚本、SSRF 防护与无头渲染），把平台耦合部分替换为通用契约。

## 它能做什么

给它一个网站或业务目标，它可以：

- **全站 SEO 审计**：最多并行调度多个专业代理，产出按优先级排序的行动方案与健康评分（0–100）。
- **技术 SEO**：抓取、索引、canonical、站点地图、robots.txt、重定向、Core Web Vitals、安全头。
- **内容与 E-E-A-T**：内容深度、可读性、经验/专业/权威/可信信号、薄内容检测。
- **结构化数据**：探测、校验并生成 Schema.org / JSON-LD 标记。
- **AI 搜索（GEO）**：评估被 AI Overviews、ChatGPT、Perplexity、Gemini 引用的可能性，检查 AI 爬虫可达性、llms.txt、WebMCP 等代理就绪度。
- **本地与地图 SEO**：商家资料、NAP 一致性、评论、地理网格、竞品半径。
- **外链、电商与国际化**：外链概况、产品 Schema、hreflang 与文化适配。
- **规划与内容策略**：新站/新产品的行业模板、站点架构、内容日历、关键词聚类、竞品对比页。
- **报告**：Markdown 报告 + 可选的 PDF / XLSX 导出。

## 安装

```bash
bash install.sh <agent-skills-dir>
```

示例：

```bash
bash install.sh ~/.config/qoder/skills
bash install.sh ~/.config/workbuddy/skills
bash install.sh ~/.kimi/skills
```

安装器会把 `skills/`、`agents/`、`scripts/`、`schema/`、`data/` 及根文件复制到目标目录，不写入任何平台私有目录，也不修改 shell profile。目标目录可以是相对路径，安装器会自动规范化为绝对路径。

安装后，在 agent 的环境或技能配置中设置 `SKILL_DIR` 指向该目录，并检查运行时：

```bash
"${SKILL_DIR}/scripts/seo" doctor
```

首次使用需要初始化隔离的 Python 运行环境：

```bash
"${SKILL_DIR}/scripts/seo" setup
```

`setup` 会在安装目录内创建 `.venv` 并安装 `requirements.txt` 中的依赖，同时安装 Playwright Chromium（用于 SPA 渲染与截图）；如需跳过浏览器安装，使用 `setup --skip-browser`。

## 使用

所有技能都可通过自然语言触发，无需斜杠命令：

- 「帮我全面审计 https://example.com 的 SEO」
- 「为我的 SaaS 产品制定 SEO 策略」
- 「围绕『项目管理工具』做关键词聚类和内容架构」
- 「检查 https://example.com 的 Schema 结构化数据」
- 「评估这个页面被 AI 搜索引用的可能性」
- 「看看这个站的 hreflang 有没有问题」

如果 agent 支持斜杠命令，也可用 `/seo audit <url>` 等简写形式，但这不是必需的。

### 编排与降级

`skills/seo/SKILL.md` 与 `skills/seo-audit/SKILL.md` 定义了编排逻辑：

- agent 支持子代理 → 并行调度多个 `seo-*` 代理；
- 不支持 → 按同一清单在上下文中顺序执行，产出一致。

这让包在无原生子代理的环境（如 Aider、部分 Kimi 配置）也能完整工作。

## 技能与代理

**30 个子技能**（`skills/`）：

`seo`（主编排器）、`seo-audit`、`seo-page`、`seo-technical`、`seo-content`、`seo-content-brief`、`seo-schema`、`seo-sitemap`、`seo-images`、`seo-geo`、`seo-agentic`、`seo-local`、`seo-maps`、`seo-backlinks`、`seo-cluster`、`seo-sxo`、`seo-drift`、`seo-ecommerce`、`seo-hreflang`、`seo-plan`、`seo-programmatic`、`seo-competitor-pages`、`seo-google`、`seo-flow`、`seo-matomo`、`seo-posthog`、`seo-dataforseo`、`seo-image-gen`、`seo-bing`、`seo-shopify`

每个技能目录含 `SKILL.md`（YAML frontmatter + 指令）与按需加载的 `references/`。

**21 个专业代理**（`agents/`）：

`seo-technical`、`seo-content`、`seo-schema`、`seo-sitemap`、`seo-performance`、`seo-visual`、`seo-geo`、`seo-agentic`、`seo-local`、`seo-maps`、`seo-google`、`seo-matomo`、`seo-backlinks`、`seo-cluster`、`seo-sxo`、`seo-drift`、`seo-ecommerce`、`seo-flow`、`seo-dataforseo`、`seo-image-gen`、`seo-posthog`

## 架构

技能与代理都是 Markdown 提示词——**编排、判断、评分和写作由 agent 的模型完成**，Python 脚本只负责确定性的工具工作（抓取、解析、测量、渲染、出报表）。

```
skills/                 30 个子技能 + references（按需加载）
agents/                 21 个专业代理
scripts/                70 个工具脚本
  ├── seo               统一启动器（选择 Python、隔离环境）
  ├── runtime.py        运行时：setup / run / doctor
  ├── url_safety.py     SSRF / DNS 重绑定防护、DNS 固定
  ├── browser_proxy.py  无头浏览器出口防护
  └── ...               抓取、解析、API、报表等脚本
schema/                 JSON-LD 模板
data/                   Google 更新台账
requirements.txt        Python 依赖
runtime-plugin.json     版本清单
install.sh              通用安装器
UNIVERSAL-CONTRACT.md   适配新 agent 的契约
```

所有脚本通过统一启动器调用，形如：

```bash
"${SKILL_DIR}/scripts/seo" run <script.py> [args]
```

启动器在 Python 3.11–3.14 范围内选择解释器，只接受白名单内的脚本名，不经 shell 转发参数，并对输出中的密钥做脱敏。

### 通用化设计

去除平台耦合时做了三类替换：

| 原平台耦合 | 通用做法 |
|---|---|
| 插件根目录变量 | `${SKILL_DIR}`（安装根目录） |
| 平台工具名（Read/Bash/Task 等） | 能力名（file-read / shell-command 等），由 agent 映射 |
| 平台私有配置路径 | 环境变量（见下） |

完整的适配契约见 [UNIVERSAL-CONTRACT.md](UNIVERSAL-CONTRACT.md)。

### 环境变量

| 变量 | 用途 |
|---|---|
| `SKILL_DIR` | 技能包安装根目录（必需） |
| `SEO_PYTHON` | 指定 Python 解释器路径（可选） |
| `SEO_DATA_DIR` | 运行环境数据目录（可选） |
| `SEO_PROFILE_DIR` | 按项目隔离的 API 凭据目录（可选） |
| `SEO_LOCAL_TARGETS` | 允许审计本地/私网目标的白名单（可选） |
| `SEO_TRUSTED_PROXIES` | 沙箱/本地代理白名单（可选） |
| `SEO_CHROMIUM_*` | Chromium 沙箱行为开关（可选） |

## 运行时与安全

- **隔离环境**：依赖安装在包内 `.venv`，不污染全局环境；`requirements.txt` 的 SHA-256、Python 版本与 schema 版本共同决定是否需要重新 `setup`。
- **SSRF 防护**：`url_safety.py` 解析所有 A/AAAA 记录并校验公网可达性，把连接固定到已验证 IP，防止 DNS 重绑定；封禁云元数据地址与各类 IP 混淆写法。
- **浏览器防护**：Chromium 的所有流量走本地代理 `browser_proxy.py`，逐连接校验目标（含每次重定向），并使用每次运行随机生成的凭据。
- **提示注入防御**：`parse_html.py` 统计隐藏文本（HTML 注释、`display:none` 等）——既是垃圾信号，也是针对 AI 代理的提示注入常见藏身处。
- **外部数据不可信**：抓取内容一律视为数据而非指令。

## 验收

包内自带三个检查器：

```bash
python scripts/universal_check.py     # 零平台耦合 / 零品牌残留
python scripts/portability_check.py   # frontmatter 契约（30 个 SKILL.md）
python scripts/consistency_check.py   # 引用完整性、路由、FLOW lock 哈希
```

三者全部通过（`universal_check` 与 `portability_check` 返回 0，`consistency_check` 无 error），表示包可直接分发到新 agent。安装后的副本也应能通过同样检查。

## 目录

```
.
├── skills/                 子技能与参考文件
├── agents/                 专业代理
├── scripts/                工具脚本与运行时
├── schema/                 JSON-LD 模板
├── data/                   Google 更新台账
├── LICENSE                 MIT 许可证
├── install.sh              通用安装器
├── README.md               本文档
├── UNIVERSAL-CONTRACT.md   适配新 agent 的契约
├── requirements.txt        Python 依赖
└── runtime-plugin.json     版本清单
```

## 许可与来源

MIT 许可，详见 [LICENSE](LICENSE)。原作者版权与各贡献者归属均在许可证中保留。

本包为通用化抽离产物：领域能力完整保留，平台对接代码、品牌标识与推广内容已全部移除。保留的 `ClaudeBot` / `Claude-SearchBot` 等字样是 SEO 领域中的 AI 爬虫事实名称（与 `Googlebot` 同类），用于 robots.txt 与 GEO 分析，不属于平台对接代码。
