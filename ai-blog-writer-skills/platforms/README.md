# platforms/ — 通用协议说明

这里不再为任何宿主维护专属入口。写作引擎只有一份，安装方式只有一个：**复制整个 `ai-blog-writer-skills/` 目录到目标 agent 的 skills 发现目录**。

## 宿主需要什么

- 能发现并读取根 `SKILL.md`。
- 能执行 Python 3.11+。
- 有基本文件读写与 shell（命令行环境）能力。

满足这三条即可使用完整写作、改写、分析、评审流程。Google 数据、浏览器截图、Gemini 图像与语音是可选能力，缺失时 `adapters/doctor.py` 记为 WARN（警告），不影响安装判定。

## 可选安装脚本

```bash
bash install.sh --dest <target-skills-dir>/ai-blog-writer-skills --home <runtime-home>
bash uninstall.sh --dest <target-skills-dir>/ai-blog-writer-skills
```

`--dest` 与 `--home` 都是通用参数，不带任何平台名。安装脚本复制完整目录，写入 owner 清单，然后运行 `bootstrap.py` 与 `doctor.py`。卸载脚本只在 owner 匹配时删除，并先备份。

手工复制同样有效：首次调用 `adapters/render.py` 或 `adapters/run.py` 会自动 bootstrap，把路径缓存写到 `~/.ai-blog-writer-skills/runtime/`，不写回 skill 目录。

## 运行入口

```bash
python3 adapters/doctor.py --root <install-root>
python3 adapters/render.py skills/blog/SKILL.md --root <install-root>
python3 adapters/run.py --root <install-root> -- scripts/analyze_blog.py --help
```

完整顺序见 `docs/GENERIC_PROTOCOL.md`。质量红线仍以 `skills/blog/references/blog-delivery-contract.md` 与 `skills/blog/references/quality-scoring.md` 为准。
