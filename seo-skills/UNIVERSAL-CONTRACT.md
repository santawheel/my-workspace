# Universal Skills Contract

本包是**通用 SEO 技能包**。它不依赖任何特定 agent 平台：领域能力全部保留，平台对接代码与品牌标识已全部移除。

## 一、什么被保留了

- `skills/`：30 个子技能及其 `references/`（评分规则、质量闸门、E-E-A-T 框架、行业模板等）
- `agents/`：21 个专业审计代理（职责、模型提示、工作流）
- `scripts/`：70 个 Python 工具 + 1 个 Node 代理，含 SSRF 防护、DNS 固定、无头浏览器出口保护
- `schema/`：JSON-LD 模板

## 二、什么被移除了

| 移除项 | 原因 |
|---|---|
| 单一平台的插件根目录 / 数据目录变量 | 改用可移植的 `${SKILL_DIR}` 与 `SEO_DATA_DIR` |
| frontmatter 的 `user-invocable` / `argument-hint` / `maxTurns` / `metadata` | 平台特有字段 |
| Claude 工具名（Read/Bash/Task 等） | 改为能力描述（file-read / shell-command 等），由目标 agent 自行映射 |
| `mcp__*` 硬编码工具名 | 改为「若 MCP 可用则使用」的条件描述 |
| `hooks/` 的 PostToolUse 校验 | 改为技能内的显式自检步骤 |
| 社区推广 Footer | 非功能内容 |

## 三、通用契约（适配新 agent 只需满足这三条）

1. **技能发现**：agent 需能读取 `skills/*/SKILL.md` 的 YAML frontmatter（`name` + `description`），并根据 `description` 中的自然语言触发词激活技能。斜杠命令 `/seo ...` 仅为快捷方式，**不是必需**——所有技能均可通过自然语言触发。

2. **工具映射**：frontmatter 的 `tools` 使用能力名称。目标 agent 需把它映射到自己的工具：

   | 包内能力名 | 典型工具 |
   |---|---|
   | `file-read` / `file-write` | 文件读取/写入 |
   | `shell-command` | 命令执行 |
   | `file-search` | 文件/内容搜索 |
   | `web-fetch` | 网页抓取 |

3. **路径解析**：设置环境变量 `SKILL_DIR` 指向安装根目录。所有脚本调用形如 `${SKILL_DIR}/scripts/seo run <script.py>`。若 agent 不支持变量展开，可在安装后把 `${SKILL_DIR}` 替换为绝对路径。

## 四、子代理降级策略

`skills/seo/SKILL.md` 与 `skills/seo-audit/SKILL.md` 的编排逻辑写为：

- agent 支持子代理 → 并行调度多个 `seo-*` 代理
- 不支持 → 按同一清单在上下文中顺序执行，产出一致

这保证在 Aider、Kimi 等无原生子代理的环境也能完整工作。

## 五、安装

```bash
bash install.sh <agent-skills-dir>
# 例：bash install.sh ~/.config/qoder/skills
```

安装后不会写入任何平台私有目录，也不会修改 shell profile。

## 六、验收

```bash
python scripts/universal_check.py       # 零平台耦合检查
python scripts/portability_check.py     # frontmatter 契约检查
"${SKILL_DIR}/scripts/seo" doctor # 运行时就绪检查
```

`universal_check.py` 返回 0 表示包内不含任何平台特定标识，可直接分发到新 agent。
