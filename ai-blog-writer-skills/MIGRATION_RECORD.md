# MIGRATION_RECORD — 第二阶段迁移记录（可追溯）

> 阶段：Task 2 抽离平台无关写作引擎。
> 原则：**所有原有专业资产原样保留**，只新增平台无关入口、执行协议、角色契约与适配层。
> 基线：Git HEAD `614abca`（含第一阶段 6 份审计文档与已提交的重命名改动）。`git status` 仅出现本阶段新增文件（见下）。

## 1. 变更总览（可追溯）

| 类别 | 数量 | 路径 | 处置 |
|---|---|---|---|
| 新增：平台无关入口 | 2 | `SKILL.md`、`AGENTS.md` | 新增 |
| 新增：统一执行协议 | 1 | `docs/EXECUTION_PROTOCOL.md` | 新增 |
| 新增：模块注册表 | 1 | `docs/SKILL_REGISTRY.md` | 新增 |
| 新增：平台适配指南 | 1 | `docs/PLATFORM_ADAPTERS.md` | 新增 |
| 新增：适配层 | 5 | `adapters/README.md`、`variable-map.json`、`capabilities.json`、`agent-bindings.json`、`resolve.py` | 新增 |
| 新增：角色契约 | 5 | `roles/blog-{researcher,writer,seo,reviewer,translator}.md` | 新增 |
| 新增：测试 | 1 | `tests/test_platform_neutral.py` | 新增 |
| 修改原有文件 | **0** | — | 无 |

`git status --porcelain` 实际输出（全部为 `??`，即新增；无 ` M` 修改、无 ` D` 删除）：

```
?? AGENTS.md
?? SKILL.md
?? adapters/
?? docs/EXECUTION_PROTOCOL.md
?? docs/PLATFORM_ADAPTERS.md
?? docs/SKILL_REGISTRY.md
?? roles/
?? tests/test_platform_neutral.py
```

## 2. 资产去向对照（对照 ASSET_INVENTORY.md / KNOWLEDGE_PRESERVATION.md）

| 原始资产 | 数量 | 去向 | 标记 | 说明 |
|---|---|---|---|---|
| `skills/blog/SKILL.md`（主引擎） | 1 | 原位 | **原样保留** | 30 命令路由、评分、编排逻辑零修改 |
| 31 个子技能 `skills/blog-*/SKILL.md` | 31 | 原位；登记于 `docs/SKILL_REGISTRY.md` | **原样保留** | 每个仍可独立调用；未合并、未删减 |
| `skills/blog/references/**` | 22 篇核心 + 其他目录合计 263 文件 | 原位 | **原样保留** | 含质量/闸门/GEO/E-E-A-T 真源 |
| `skills/blog/templates/**` | 12 套 | 原位 | **原样保留** | 模板正文零修改 |
| `agents/*.md`（5 主角色） | 5 | 原位；新增 `roles/*.md` 作为平台无关契约 | **拆分**（指令与调度分离） | 原始提示词未修改；把"调度方式"抽到 `adapters/agent-bindings.json` |
| `brain/agents/*.md` | 15 | 原位 | **原样保留** | brain 子项目不参与本阶段 |
| `scripts/*.py` | 23 | 原位 | **原样保留** | 业务逻辑零修改；仅由新适配层解析路径 |
| 子技能 scripts / brain scripts | 约 72 | 原位 | **原样保留** | — |
| `tests/` 原有测试 | 78 模块 | 原位 | **原样保留** | 新增独立测试文件；未改任何原断言 |
| `brain/**`（660 文件） | 全部 | 原位 | **原样保留** | 多平台入口已存在，不重复改造 |
| `docs/` 原有 15 文档 | 15 | 原位 | **原样保留** | 新增 3 份解耦文档 |
| `.claude-plugin/`、`CLAUDE.md`、install/uninstall | — | 原位 | **原样保留（兼容层）** | Claude Code 兼容入口不删除 |
| `data/`、`assets/`、`branding/`、配置文件 | — | 原位 | **原样保留** | — |
| 5 道闸门 / 100 分评分 / blocking reviewer / nonce | — | 在 `blog-delivery-contract.md` 与脚本中原位 | **原样保留** | 新协议只引用、不改写 |
| 24 个 `CLAUDE_*` 环境变量 | — | 旧代码继续读取；新层用规范名 | **替换（适配层）** | `adapters/variable-map.json` 建立别名映射；未批量替换原字符串 |
| `Task` / `Skill` 工具调用 | — | 原 SKILL.md 中保留 | **拆分** | `adapters/capabilities.json` + `agent-bindings.json` 定义多/单 Agent 等价调度 |
| `${CLAUDE_SKILL_DIR}` 宿主替换 | 53 文件 | 原文件保留 | **拆分（加载时注入）** | `adapters/resolve.py` 输出规范绝对路径；不改写知识正文 |
| D 类待研究资产（gif 演示、legacy ownership json、旧 fixture、审计文档） | — | 原位 | **待处理** | 不影响本阶段功能；留待第三阶段决策 |

## 3. 新增层职责边界

| 新增文件 | 解决的 Claude 耦合 | 等价实现 |
|---|---|---|
| `SKILL.md` / `AGENTS.md` | 入口依赖 `.claude-plugin/` 与 `CLAUDE.md` | 平台无关入口，frontmatter 无 `argument-hint`/`compatibility` |
| `docs/EXECUTION_PROTOCOL.md` | 调度方式隐含在 Claude 编排中 | 九要素协议 + 多/单 Agent 双模式 |
| `docs/SKILL_REGISTRY.md` | 子技能依赖 Claude 路由 | 模块注册表，每个可独立调用 |
| `docs/PLATFORM_ADAPTERS.md` | 安装/调用说明绑定 Claude | 四平台加载与降级指引 |
| `adapters/variable-map.json` | `CLAUDE_*` 变量名 | 规范名 + 别名映射 |
| `adapters/capabilities.json` | `tools:` 白名单写死 Claude 工具 | 能力名抽象 + 平台映射 |
| `adapters/agent-bindings.json` | `Task` 派发与角色耦合 | 多 Agent 绑定 + 单 Agent 顺序 |
| `adapters/resolve.py` | 路径解析依赖宿主 `${CLAUDE_SKILL_DIR}` | 只读解析器，拒绝非绝对路径 |
| `roles/*.md` | Agent 执行指令与调度混合 | 平台无关契约；指向原文全文 |
| `tests/test_platform_neutral.py` | — | 验证新增层完整性 |

## 4. 不降低质量的证据

- 原始 `agents/blog-reviewer.md` 的 100 分表、P0 定义、`BLOCKING:` 判定、nonce 规则未改一字。
- `docs/EXECUTION_PROTOCOL.md` §5.3 明确：单 Agent 模式必须执行全部 5 个角色，输出 `[ROLE:]`/`[HANDOFF:]`，不得跳过研究/写作/SEO/评审/翻译。
- `adapters/agent-bindings.json` 的 reviewer 绑定含 `blocking: true`、`minimum_score: 90`、`zero_p0: true`。
- `docs/PLATFORM_ADAPTERS.md` 降级表明确：`shell`/`code_exec` 缺失时闸门**阻断**，不得静默跳过。
- 完整测试基线待 `DIFF_REPORT.md` 记录；未修改任何原测试或业务逻辑以制造通过。

## 5. 验证方法

```bash
git status --porcelain                 # 只看新增文件
git diff --name-only HEAD -- skills agents scripts brain   # 必须为空
python3 -m pytest tests/test_platform_neutral.py -q
python3 -m pytest tests/ -q -rs        # 与 TEST_BASELINE.md 对比
```
