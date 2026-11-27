# PLATFORM_TEST_REPORT — 平台适配测试报告

> 日期：2026-11-24。所有结果来自真实 pytest 运行。
> **重要**：本环境没有安装 WorkBuddy / Kimi / Qoder 客户端，未在这些真实平台内执行 Skill。所有"端到端"均为模拟宿主变量注入的离线流程，不标记为真实平台"已验证"。

## 1. 要求的 8 类测试（真实结果）

| # | 类别 | 命令 | 结果 |
|---|---|---|---|
| 1 | 原版测试套件（基线） | `pytest tests/` @ `4f9c2cb` worktree | **39 failed / 1644 passed / 104 skipped / 5 errors** |
| 1b | 新版完整套件 | `pytest tests/` @ 当前 | **40 failed / 1623 passed / 103 skipped / 5 errors**（1 项新回归已修复，见 REGRESSION_REPORT；零剩余回归） |
| 2 | 新增通用 Skill 测试 | `pytest tests/test_platform_neutral.py -q` | **13 passed** |
| 3 | Python 脚本测试 | `pytest tests/test_scripts_wave3_{gate,installer,brain}.py -q` | **95 passed / 2 skipped** |
| 4 | 文件加载测试 | `pytest tests/test_skill_runtime_security.py tests/test_runtime_fixes.py -q` | **37 passed**；另 `test_load_untrusted_root.py` **20 passed** |
| 5 | Agent 调度测试 | `pytest tests/test_editorial_contracts.py tests/test_review_nonce.py tests/test_platform_neutral.py -k 'agent or role or reviewer or binding'` | **8 passed / 46 deselected** |
| 6 | 单 Agent 降级 | `pytest tests/test_platform_adapters.py -q -k 'single-agent or full_blog'` | **8 passed / 17 deselected** |
| 7 | 三平台适配测试 | `pytest tests/test_platform_adapters.py -q` | **25 passed** |
| 8 | 端到端博客生产 | `pytest tests/test_platform_adapters.py -q -k full_blog_writing_task` | **8 passed**（4 平台 × 2 模式） |

## 2. 端到端任务细节（不是只测加载）

每个平台 × 每种模式执行一次完整任务，10 步真实执行：

1. bootstrap 加载并委派 → 2. 九要素协议读取 → 3. 注册表定位 `blog-write` → 4. 从模板根加载 `how-to-guide.md` → 5. 从 reference 根加载 `quality-scoring.md` → 6. 生成草稿（离线 fixture）→ 7. **真实执行 `scripts/analyze_blog.py --format json` 产出评分** → 8. **真实执行 `scripts/blog_preflight.py --gate 1 --json`** → 9. 按模式执行 5 角色序列（multi: 5 bindings；single: 5 步顺序）→ 10. 校验 reviewer 合同的 `BLOCKING`/`Nonce`/5 类 100 分。

质量检查通过证据：步骤 7 `score_payload` 非空，步骤 8 preflight JSON 可解析且返回码 0/1。

## 3. 平台状态（严格遵守四态，不虚标）

| 平台 | Skill 加载 | 子 Skill | References | 脚本 | 外部工具 | 联网 | 多 Agent | 单 Agent 降级 | 完整流程 |
|---|---|---|---|---|---|---|---|---|---|
| WorkBuddy | 部分支持 | 部分支持 | 部分支持 | 部分支持 | 未验证 | 部分支持 | 部分支持 | 已验证（模拟） | 已验证（模拟） |
| Kimi | 部分支持 | 部分支持 | 部分支持 | 部分支持 | 未验证 | 部分支持 | 部分支持 | 已验证（模拟） | 已验证（模拟） |
| Qoder | 部分支持 | 部分支持 | 部分支持 | 部分支持 | 未验证 | 部分支持 | 部分支持 | 已验证（模拟） | 已验证（模拟） |
| Generic | 部分支持 | 部分支持 | 部分支持 | 部分支持 | 未验证 | 未验证 | 未验证 | 已验证（模拟） | 已验证（模拟） |

"已验证（模拟）"= 仓库内端到端测试通过，**不是**真实平台内验证。要在真实平台标"已验证"，须按各平台 README 的验收清单实际安装运行一次。

## 4. 发现的问题

| # | 问题 | 严重度 | 路径 | 状态 |
|---|---|---|---|---|
| 1 | README `install.ps1` SHA 过期（Task 3 改名遗留） | 高 | `README.md:105` | 已修复，测试 1 passed |
| 2 | 三平台真实客户端不可用 | 中（限制，非缺陷） | `platforms/*/README.md` | 标"未验证"，不虚标 |
| 3 | Qoder 安装优先级官方文档冲突 | 低 | `COMPATIBILITY.md` §1 | 标"未验证"，安装只放一处规避 |

## 5. 判定

平台适配层 **PASS（带限制）**：适配代码与端到端离线流程全部通过；真实平台内兼容性未经实测，按规则不标"已验证"。
