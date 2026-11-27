# ai-blog-writer-skills 通用协议改造设计

> 适用对象：维护这个 Agent Skills 仓库的人，以及想把整套技能复制到任意宿主 skills 发现目录的开发者。
> 不适用场景：只想给单一宿主做专属插件、打算顺手修正写作能力里的既有失败断言。
> 前置阅读：`skills/blog/SKILL.md`、`docs/EXECUTION_PROTOCOL.md`、`KNOWLEDGE_DIFF_REPORT.md`、`REGRESSION_REPORT.md`。
> 日期：2026-11-26。

## 1. 这次改造只换宿主层，写作能力一个字不改

目标是把现有工程从"平台无关协议加四套手写入口"改成"复制整目录即可被任何支持 `SKILL.md` 的智能体（agent，指能读取技能文件并调用工具的运行时）使用"。[分析判断] 依据是现有 `KNOWLEDGE_DIFF_REPORT.md` 已证明 32 个技能目录、5 个主 Agent、263 份 references、12 套模板在 `claude-blog` → `blog-skills` 迁移中保持了能力资产；失败集合与原版差集为 0，见 `REGRESSION_REPORT.md`。既然能力已经稳定，这一轮改的东西必须落在宿主层。

明确不做三件事：

- 不改 `skills/**/references/**`、`skills/blog/templates/**`、`brain/wiki/**` 的任何语义。
- 不改 100 分评分、≥90 分、zero-P0、nonce（一次性随机数）绑定、5 道交付闸门。
- 不写 Claude Code、Codex CLI、Cursor、Kimi、Qoder 各自的入口文件；用户明确选择"只做通用协议"。

成功标准只有一条：把一个目录复制到目标 agent 的 skills 发现位置后，agent 读到根 `SKILL.md`，首次调用能自动解析绝对路径，并且能跑通一个最小写作任务。PDF、截图、Google API、NotebookLM、Gemini 付费图像/语音属于可选能力，缺依赖时按现有降级逻辑处理，不否定"安装成功"。[分析判断]

## 2. 复制整目录就是安装，前提只有三条

"安装成功"在这里有具体含义，不是泛指"看起来能用"。满足以下条件才算：

| 条件 | 含义 | 为什么是必要条件 |
|---|---|---|
| 复制完整目录 | 包括 `SKILL.md`、`adapters/`、`skills/`、`agents/`、`roles/`、`scripts/`、`docs/`、`brain/` | 薄入口方案已经证明缺少引擎时 `${CODEBUDDY_SKILL_DIR}/../..` 找不到 `adapters/`，见 `platforms/workbuddy/SKILL.md:20-21` |
| 宿主能读取 `SKILL.md` | 任何 Agent Skills（代理技能规范）兼容运行时都能做到 | 这是唯一发现入口，不再有 `/plugin marketplace` 这类宿主专属命令 |
| 宿主能执行 Python 3.11+ 与 shell（命令行环境） | 用于 `render.py`、`run.py`、`doctor.py` 和闸门脚本 | `pyproject.toml:21` 与 `docs/INSTALLATION.md` 已经把 Python 3.11+ 写成前置条件；闸门脚本本身是 Python |

只读文件系统不构成阻断：路径清单写到用户主目录下的运行缓存，不写回 skill 目录。[分析判断] 这样既满足"复制即安装"，又让能力文件保持字节不变。

## 3. 四个缺口决定了现有版本还不能算通用

现状不是能力不足，而是执行链断了。[分析判断] 证据来自四组只读探查，逐条对应具体文件：

| 缺口 | 现状证据 | 造成的后果 |
|---|---|---|
| 发现入口只覆盖四个宿主 | `adapters/resolve.py:58-60` 与 `platforms/install.sh:24-30` 只列 workbuddy、kimi、qoder、generic | Claude Code、Codex CLI、Cursor 没有入口；用户又不要求补专属入口，所以这一层必须被通用安装取代 |
| 薄入口配置没人消费 | `platforms/install.sh:48` 写 `blog-skills.conf`，但 `platforms/*/SKILL.md` 没有读取逻辑 | 安装后 bootstrap 仍不知道引擎在哪 |
| `export` 不跨工具调用 | 四个薄入口都要求把 `resolve.py` 输出的 `export BLOG_*` 应用到当前会话 | agent 的多次文件读取、脚本执行、子 Agent 调用通常不共享一个 shell，变量会丢 |
| 占位符没有真正替换 | `skills/` 中有 234 处以上 `${BLOG_SKILL_ROOT}`，`docs/EXECUTION_PROTOCOL.md:47` 自己承认宿主不会自动替换到 references 与 agent prompt | 模型看到的是字面量 `${BLOG_SKILL_ROOT}`，不是绝对路径 |

还有一个声明层面的问题：`COMPATIBILITY.md:28-30` 把单 Agent 降级等写成"已验证"，但同文件 `:32` 与 `PLATFORM_TEST_REPORT.md:37` 都说明测试是模拟宿主变量注入。[分析判断] 新设计会把"模拟通过"和"真实宿主通过"分开写。

## 4. 通用协议由五个边界清楚的部件组成

不再给每个宿主写一份入口，而是把宿主差异收敛到五个部件。每个部件只做一件事，能独立测试。

| 部件 | 做什么 | 输入 | 输出 | 为什么不动能力正文 |
|---|---|---|---|---|
| 根 `SKILL.md` | 唯一发现入口，说明加载顺序与质量红线 | agent 读取 | 指向 `docs/GENERIC_PROTOCOL.md` | frontmatter（前置元数据）只保留 `name`、`description`、`license`，不含宿主字段 |
| `adapters/bootstrap.py` | 从自身文件位置反推安装根，解析并校验 6 个绝对路径 | 安装目录 | 用户主目录中的路径清单 JSON | 不写回 skill 目录，能力文件不被碰 |
| `adapters/render.py <file>` | 输出把 `${BLOG_*}` 替换成绝对路径后的文件内容 | 能力文件路径 + 路径清单 | stdout | 源文件只读，改写发生在输出流里 |
| `adapters/run.py <script> [args...]` | 把路径清单注入 `os.environ` 后执行可信脚本 | 脚本路径 + 参数 | 子进程结果 | 不改脚本正文，也不依赖跨调用 shell |
| `adapters/doctor.py` | 检查 Python、shell、工具声明、核心依赖、渲染器状态 | 路径清单 + 运行时环境 | 人读的诊断报告 | 体检失败不等于安装失败 |

配套两个数据文件：`adapters/tool-profile.json` 声明中性能力到宿主实际工具名的映射；`docs/GENERIC_PROTOCOL.md` 描述"读入口 → bootstrap → render → run → gates"的顺序。它们是新增文件，不改 `docs/EXECUTION_PROTOCOL.md` 正文。[分析判断]

正反对照很清楚：把 `${BLOG_SKILL_ROOT}` 改成绝对路径写回文件，短期省事，代价是安装副本与上游哈希不再一致；用 `render.py` 在读取时替换，多一层调用，但能力文件始终字节不变，升级和审计都简单。后者更值。

## 5. 从 blog-skills 到 ai-blog-writer-skills 的完整过程

**场景**：维护者手里有一份从 `AgriciDaniel/claude-blog` 移植来的工作树。它已经在 2026-11-24 完成过一次去 Claude 化改造，变成 `blog-skills`，32 个技能、5 个主 Agent、5 道闸门都保留着，但真实宿主没跑通；用户现在要的是"复制整目录到任意 agent 的 skills 目录就能用"。

**第 1 步：确认能力基线。** 依据 `KNOWLEDGE_DIFF_REPORT.md` 的 166 个 `skills/` 文件数量一致、`REGRESSION_REPORT.md` 的失败集合差集为 0。结论：这一轮没有理由碰能力正文。

**第 2 步：确认失败来自宿主层。** 依据 `platforms/install.sh:34-48` 只复制 `SKILL.md` 和 conf，`resolve.py` 只打印 `export`，以及 234 处以上未替换占位符。结论：缺的是执行桥，不是知识。

**第 3 步：选择替换发生的位置。** 依据用户对"skills 能力不要去改"的硬要求，排除安装时物化改写文件的方案，选 `render.py` 输出流替换。这是整条线里最关键的一步：它同时满足"复制即安装"和"能力字节不变"，后续所有部件都围绕这个约束展开。

**第 4 步：把身份改名收敛到宿主层。** 目录、frontmatter `name`、manifest 文件名与字段、安装目录、文档、CI、测试断言统一改成 `ai-blog-writer-skills`；内部 `BLOG_*` 变量名不动，因为它们在能力文件里出现 234 次以上，改名就是改能力。

**第 5 步：验收。** 临时目录复制 → 首次调用自动 bootstrap → render 一段含占位符的能力文件 → run 一个只读脚本 → 检查 Gate 合约仍由脚本产生。哈希清单前后对比，能力正文差异必须为 0。

**这条线里最关键的是第 3 步**：如果替换发生在安装时写回文件，后面每次升级都要重新生成副本，审计也无法用哈希证明能力未变；选输出流替换，代价只是多一次 `render.py` 调用，换掉的是整条升级链的复杂度。

## 6. 身份字符串只改宿主层，内部变量保持 BLOG_*

改名不是全局字符串替换。[分析判断] 下表把"必须改"和"必须不改"分开，避免把历史记录当活跃配置。

| 类别 | 改成 | 不改的理由 |
|---|---|---|
| 目录名 | `ai-blog-writer-skills/` | 用户指定 |
| 根入口 frontmatter | `name: ai-blog-writer-skills` | 宿主发现名要与目录一致 |
| manifest（清单文件） | `ai-blog-writer-skills.manifest.json`，内部 `name` 同步 | `quality_gate.py:60`、`validate_release.py:16`、CI 都读这个名字 |
| 默认安装/运行目录 | `<home>/skills/ai-blog-writer-skills/`、`~/.ai-blog-writer-skills/` | 旧路径 `~/.blog-skills` 会误导用户；兼容读取 `BLOG_SKILLS_HOME` |
| README、pyproject、CITATION、CI、测试断言 | 新名与新路径 | 属于身份/运行信息 |
| 外层 `my-workspace/README.md` | 收录条目改成 `ai-blog-writer-skills` 与新描述 | 当前仍写 `claude-blog`，按清单找不到目录 |
| `BLOG_SKILL_ROOT` 等 6 个规范变量 | 保持原名 | 在能力文件中出现 234 次以上，改名等于改能力正文 |
| `CHANGELOG.md`、迁移/审计报告、`brain/.raw/**`、`data/legacy-install-ownership.json` | 保持原文 | 历史记录与安装器精确识别用的旧载荷，改写会破坏审计与所有权判定 |
| `ClaudeBot`、`Claude-SearchBot`、FLOW prompt 文件名 | 保持原文 | 它们是 AI 引用目标与知识内容，不是宿主依赖 |

`BLOG_*` 名字看起来像旧身份残留，实际是稳定内部契约；这一点会在新文档里写明，防止后续维护者"顺手统一命名"把能力文件改坏。

## 7. 能力文件字节不变是可以验收的

"不改能力"不能只靠承诺，要有可复核的证据。[分析判断] 实施前后各生成一次哈希清单，覆盖以下路径：

- `skills/**`
- `agents/*.md`
- `brain/wiki/**`、`brain/references/**`、`brain/specs/**`
- `roles/**`
- `docs/EXECUTION_PROTOCOL.md`、`docs/SKILL_REGISTRY.md`

对比结果必须为零差异。允许变化的只有：新增 `docs/GENERIC_PROTOCOL.md`、新增 `adapters/` 下四个脚本（`bootstrap.py`、`render.py`、`run.py`、`doctor.py`）与一个 profile 文件、改名 manifest、删除 `platforms/` 下的平台专属入口、以及身份/路径相关的宿主层文件。历史审计文档不纳入哈希基线，因为本次会新增迁移记录而不是重写历史。

## 8. 工具声明由使用者提供，不写平台入口

通用协议不猜宿主有什么工具。[分析判断] `adapters/tool-profile.json` 由使用者或宿主填写，把中性能力名映射到真实工具名；`BLOG_TOOLS_JSON` 仍可作为覆盖入口。`render.py` 输出 agent prompt 时附上当前 profile（工具配置），让模型知道"你环境里哪个工具对应哪种能力"。

默认执行模式是单 Agent：主 Agent 按 `docs/EXECUTION_PROTOCOL.md` 的顺序扮演全部 5 个角色，输出带 `[ROLE:]` / `[HANDOFF:]` 标记。多 Agent 仍是可选路径，由宿主自行按 `adapters/agent-bindings.json` 派生；通用层不提供任何派生实现，也不把派生能力写成某平台的 API 名。

评审仍是阻断闸门：100 分评分、≥90、zero-P0、nonce 绑定由脚本产生，不放给子 Agent 自签。这条约束来自 `SKILL.md:47-51`，属于质量红线，不随宿主变化。

## 9. 安装和卸载都按目标目录做，不需要安装脚本先跑

复制即安装的细节要写清楚，否则"安装成功"会被理解成"跑过 install.sh"。

- 复制动作由使用者完成：把整个 `ai-blog-writer-skills/` 放到目标 agent 的 skills 发现目录。
- 首次调用 `render.py` 或 `run.py` 时，脚本用 `Path(__file__).resolve()` 反推安装根，生成路径清单到 `~/.ai-blog-writer-skills/runtime/`，键为安装根的哈希；缓存失效时自动重建。
- `install.sh` / `install.ps1` 降级为可选便利工具：只负责复制到 `--dest`、跑一次 `bootstrap.py` 和 `doctor.py`，不再是安装前置条件。
- 卸载按 manifest 里的 owner 精确删除目标目录，保留现有备份与"发现被用户改过的文件就停下"的安全逻辑；不删除用户主目录里的缓存以外的东西。

## 10. 测试分两类：新增协议测试，保留基线失败

现有能力测试保持原样，包括 `REGRESSION_REPORT.md` 记录的 40 个既有失败。它们来自缺 Google 客户端库、缺浏览器、以及原版断言与渲染实现分歧；借宿主改造去改断言会破坏"能力不变"的前提。[分析判断]

新增的通用协议测试覆盖一条完整链路：

1. 复制整目录到临时目录。
2. 首次调用 `render.py`，断言生成路径清单且源文件哈希未变。
3. 渲染一个含 `${BLOG_SKILL_ROOT}` 的能力文件，断言输出里是绝对路径。
4. 用 `run.py` 执行一个只读脚本，断言脚本拿到环境变量。
5. 用 `doctor.py` 在缺可选依赖时返回明确的降级报告，而不是静默通过。
6. 断言 Gate 4 的 blocking reviewer、nonce、≥90 / zero-P0 仍由脚本合约定义。

身份相关的旧断言（`tests/test_platform_neutral.py:28` 等）同步改成新名。验收命令会在实施后真实执行并报告结果：通用协议测试、能力哈希对比、`adapters/doctor.py`、一次临时目录安装。

## 11. 信息不全或某环节出问题时怎么办

**症状：宿主不能执行 Python 或 shell。**  
怎么判断：复制后首次调用 `render.py` 直接报 `python3` 不存在，或子进程权限被拒。  
怎么做：这个宿主不在支持范围内，不给他写专属入口；改为在另一个能跑 Python 的环境里使用本技能，再同步产出文件。

**症状：skill 目录只读，路径清单写不进去。**  
怎么判断：`~/.ai-blog-writer-skills/runtime/` 可写但安装目录不可写。  
怎么做：这正是设计里的默认路径；确认缓存写到主目录而不是安装目录即可，不要改成写回能力文件。

**症状：路径清单指向旧安装位置。**  
怎么判断：`render.py` 输出里出现不存在的绝对路径。  
怎么做：删除主目录下的缓存文件，重新触发 bootstrap；不要手改缓存，也不要把旧路径硬编码进脚本。

**症状：缺渲染器或 Google 依赖。**  
怎么判断：`doctor.py` 报缺 `patchright` / Chromium / `googleapiclient`。  
怎么做：写作、改写、分析、评审仍可用；PDF、截图、Google 数据类功能按现有降级逻辑标记未验证。不要为了让测试变绿去改能力断言。

**症状：工具声明没填。**  
怎么判断：`tool-profile.json` 为空，模型不知道 `web_search` 对应什么。  
怎么做：默认单 Agent 模式，联网研究能力标为未配置；让使用者填 profile，不替他猜工具名。

## 12. 做错了长什么样

以下三个场景是 `[假设示例]`，不是已发生的事故；写出来是为了让实施时能认出偏航信号。

**场景一：为了"统一命名"把占位符写回文件。**

第 1 天，维护者发现装到目标目录后还有 `${BLOG_SKILL_ROOT}`，于是写脚本在安装时全局替换并写回 `skills/**`。第 3 天，写入能力文件的问题被忽略，因为测试看起来通过了。第 7 天，用户从上游拉更新，发现本地副本全是绝对路径，无法合并。第 14 天，审计要求证明能力未改，哈希对比失败，改造被回滚。

转折点在第 1 天：把"模型看到字面量"误判成"文件需要被改"。正确做法是在 `render.py` 的输出流替换，源文件保持只读。

**场景二：补平台入口补到停不下来。**

第 1 天，维护者觉得通用协议不够直观，先给 Claude Code 写一份入口。第 4 天，Codex CLI 和 Cursor 的 frontmatter 字段不一样，又各写一份。第 8 天，Kimi 和 Qoder 的旧入口还在，新旧两套入口并存，用户不知道读哪个。第 14 天，用户说"我只要复制目录"，前面的入口工作全部作废。

转折点在第 1 天：把"多 agent 可用"理解成"每个 agent 一份入口"。用户已经明确否掉这条路，正确做法是只保留根 `SKILL.md` 和 `--dest`。

**场景三：把 export 当成跨调用注入。**

第 1 天，维护者保留 `resolve.py` 输出的 `export BLOG_*=...`，要求 agent 每条命令前先 source。第 3 天，单条 Bash 调用里测试通过。第 8 天，真实任务里研究角色用文件读取工具打开 reference，看到的是字面量占位符，写作角色随后引用了错误路径。第 14 天，Gate 1 阻断，用户以为技能坏了。

转折点在第 3 天：把"一次 shell 会话里通过"当成"跨工具调用通过"。正确做法是 `render.py` 和 `run.py` 每次都从路径清单读取，不依赖会话状态。

## 13. 证据不足之处

- **真实宿主未验证**：没有在 Claude Code、Codex CLI、Cursor 等真实客户端里复制安装并跑完整任务；本设计只验证"复制 + 读 `SKILL.md` + Python/shell 可用"这条通用契约。[待验证]
- **工具映射未实测**：`tool-profile.json` 的字段还在设计阶段，能否覆盖所有宿主的实际工具调用方式尚未验证。[待验证]
- **哈希基线尚未生成**：保护清单已定义，但改造前的哈希快照要在实施开始时生成，当前没有数字可写。[待验证]
- **40 个既有失败保持原样**：其中 Google、浏览器、原版断言三类问题没有在本轮修复范围内，验收报告必须继续标明为已知失败，不能算作新改造引入。
- **外层清单同步范围**：`my-workspace/README.md` 属于父仓库，改动它要与用户确认；本设计把它列为待确认项，不默认纳入实施。
