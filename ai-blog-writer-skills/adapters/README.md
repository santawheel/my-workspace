# adapters/ — 通用运行时适配层

本目录把宿主差异收敛到通用协议：路径解析、能力文件渲染、可信脚本执行、运行时体检。**这里不维护任何平台专属入口**，原专业资产（`skills/**`、`agents/*.md`、`scripts/*.py`、`brain/**`）保持原样。

## 文件

| 文件 | 用途 |
|---|---|
| `bootstrap.py` | 从安装位置解析 6 个 `BLOG_*` 绝对路径，写入用户主目录缓存；唯一路径真源 |
| `render.py` | 在输出流替换 `${BLOG_*}` 与 `${BLOG_*: -default}`，不改写源文件；附带工具声明 |
| `run.py` | 注入环境变量后执行可信脚本，拒绝可信根之外的路径 |
| `doctor.py` | 检查 Python、shell、路径、工具声明、依赖；可选依赖缺失记 WARN |
| `tool-profile.json` | 中性能力名到宿主真实工具名的声明文件，由使用者填写 |
| `capabilities.json` | 平台无关能力名与角色能力矩阵 |
| `agent-bindings.json` | 多 Agent / 单 Agent 绑定；默认单 Agent |
| `variable-map.json` | 变量名契约记录，不再作为独立解析入口 |
| `resolve.py` | 兼容包装器，委托 `bootstrap.py`；旧 `--platform` 参数被忽略 |

## 设计约束

1. **不改写原文**：`skills/*/SKILL.md` 中的占位符由 `render.py` 在输出流替换，原文件正文零修改。
2. **默认单 Agent**：通用协议不假设宿主有子 Agent 能力；多 Agent 是可选路径。
3. **工具声明由使用者提供**：不在仓库内写 Claude / Codex / Cursor 等平台工具名。
4. **安全围栏**：`run.py` 只执行 `scripts/`、`skills/`、`brain/scripts/` 内的脚本；评审闸门仍由脚本产生。

## 使用

见 `docs/GENERIC_PROTOCOL.md` 与 `docs/EXECUTION_PROTOCOL.md`。
