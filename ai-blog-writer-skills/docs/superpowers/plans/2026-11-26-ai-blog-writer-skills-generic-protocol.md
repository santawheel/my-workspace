# ai-blog-writer-skills 通用协议实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `blog-skills` 改造成 `ai-blog-writer-skills`：复制整目录到任意 agent 的 skills 发现目录即可使用，能力正文字节不变。

**Architecture:** 保留 32 技能 / 5 Agent / 5 闸门的原引擎；新增 `bootstrap.py`、`render.py`、`run.py`、`doctor.py` 四个通用部件，把宿主变量解析从"跨调用 shell export"改成"用户主目录路径清单 + 输出流替换"。删除所有平台专属入口，只保留根 `SKILL.md` 和通用协议文档。

**Tech Stack:** Python 3.11+、标准库 `pathlib` / `hashlib` / `subprocess` / `os` / `json`、pytest。无新增第三方运行时依赖。

**Spec:** `docs/superpowers/specs/2026-11-26-ai-blog-writer-skills-generic-protocol-design.md`

## Global Constraints

- 规范名必须是 `ai-blog-writer-skills`，目录、frontmatter `name`、manifest 内部 `name`、文档和断言全部同步。
- 内部变量必须保持原名：`BLOG_SKILL_ROOT`、`BLOG_SKILLS_DIR`、`BLOG_SCRIPT_DIR`、`BLOG_RUNTIME_DIR`、`BLOG_REFERENCE_ROOT`、`BLOG_TEMPLATE_ROOT`。
- 能力正文必须字节不变：`skills/**`、`agents/*.md`、`brain/wiki/**`、`brain/references/**`、`brain/specs/**`、`roles/**`、`docs/EXECUTION_PROTOCOL.md`、`docs/SKILL_REGISTRY.md`。
- 不写任何平台专属入口；不新增 Claude Code / Codex CLI / Cursor / Kimi / Qoder 的 SKILL.md 或安装 case。
- 不执行 `git commit`；用户未明确要求提交，所有变更留在工作树。
- 外层 `my-workspace/README.md` 的收录条目属于父仓库，本次不改。
- `REGRESSION_REPORT.md` 记录的 40 个既有失败保持不变，不借本次改造改能力断言。
- Python 版本下限 3.11+；缓存默认写在 `~/.ai-blog-writer-skills/runtime/`，兼容读取 `BLOG_SKILLS_HOME`。
- 上游归属仍为 Agrici Daniel；新 URL 使用父仓库远程 `https://github.com/xiaohongaiweno/my-workspace/tree/main/ai-blog-writer-skills`，不编造 `AgriciDaniel/ai-blog-writer-skills`。

## Review Focus

- **只读安装目录**：复制到的 skills 目录可能不可写；`ensure_paths()` 必须只写用户主目录缓存，不写回安装目录。测试在 Task 2。
- **旧缓存指向已搬走的安装**：路径清单可能来自旧路径；`ensure_paths()` 必须按 `install_root` 哈希分文件并校验，失效时重建。测试在 Task 2。
- **未知占位符**：能力文件里可能出现未登记的 `${BLOG_*}`；`render_text()` 必须保留原文并向 stderr 警告，不能静默替换成空串。测试在 Task 3。
- **越权脚本路径**：`run.py` 可能收到安装根之外的脚本；必须拒绝在 `scripts/`、`skills/`、`brain/scripts/` 三个可信根之外的路径。测试在 Task 4。
- **可选依赖缺失**：`doctor.py` 在没有 `googleapiclient`、`patchright`、`weasyprint` 时必须报 WARN 而不是 FAIL；安装成功不由这些依赖决定。测试在 Task 5。

---

### Task 1: 固化能力基线并改名目录

**Files:**
- Create: `docs/superpowers/baselines/2026-11-26-capability-hashes-before.json`
- Rename: `blog-skills/` → `ai-blog-writer-skills/`（在父工作区 `/Users/workspace/ai_workspace/my-workspace` 下）

**Interfaces:**
- Consumes: 当前 `blog-skills/` 目录中的能力文件。
- Produces: 相对路径 → SHA-256 的 JSON 映射；改造后必须能按同一路径集合复核零差异。

- [ ] **Step 1: 生成能力哈希基线**

在 `blog-skills/` 根目录运行以下 Python，写入 `docs/superpowers/baselines/2026-11-26-capability-hashes-before.json`：

```python
import hashlib, json
from pathlib import Path
roots = ["skills", "agents", "brain/wiki", "brain/references", "brain/specs", "roles", "docs/EXECUTION_PROTOCOL.md", "docs/SKILL_REGISTRY.md"]
out = {}
for r in roots:
    p = Path(r)
    files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
    for f in files:
        out[str(f)] = hashlib.sha256(f.read_bytes()).hexdigest()
Path("docs/superpowers/baselines").mkdir(parents=True, exist_ok=True)
Path("docs/superpowers/baselines/2026-11-26-capability-hashes-before.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
```

Expected: JSON 文件生成，条目数大于 0。

- [ ] **Step 2: 改名目录**

Run: `cd /Users/workspace/ai_workspace/my-workspace && mv blog-skills ai-blog-writer-skills`
Expected: 新目录存在；`git -C ai-blog-writer-skills status --short` 输出为空。

- [ ] **Step 3: 复核哈希**

在新目录根运行与 Step 1 相同的脚本，但输出写到 `/tmp/capability-hashes-after.json`，然后比较两份 JSON。

Expected: 两者完全相等；不等则停止并回滚文件名，不继续后续任务。

---

### Task 2: 实现 `adapters/bootstrap.py`

**Files:**
- Create: `adapters/bootstrap.py`
- Test: `tests/test_generic_bootstrap.py`

**Interfaces:**
- Consumes: 安装根 `Path`，由调用方传入；默认 runtime home 从 `AI_BLOG_WRITER_HOME` → `BLOG_SKILLS_HOME` → `~/.ai-blog-writer-skills` 解析。
- Produces:
  - `resolve_paths(install_root: Path) -> dict[str, str]`：返回 6 个 `BLOG_*` 绝对路径。
  - `cache_path(install_root: Path, runtime_home: Path | None = None) -> Path`
  - `ensure_paths(install_root: Path, runtime_home: Path | None = None) -> dict[str, str]`：读缓存或重建，返回同一 dict。
  - CLI：`python3 adapters/bootstrap.py --root <dir> [--runtime-home <dir>] [--format json|env|shell]`

- [ ] **Step 1: 写失败测试**

在 `tests/test_generic_bootstrap.py` 写 4 个测试：
1. `test_resolve_paths_returns_six_absolute_blog_variables`：断言返回 dict 的键集合等于 Global Constraints 里的 6 个名字，且每个值 `Path(v).is_absolute()`。
2. `test_cache_lands_in_runtime_home_not_install_dir`：把安装根 chmod 为 `0o555`（不支持时 skip），调用 `ensure_paths()`，断言缓存路径在传入的 `runtime_home` 下且安装根下没有新增文件。
3. `test_stale_cache_is_rebuilt_for_new_install_root`：用同一个 runtime home、两个不同临时安装根调用 `ensure_paths()`，断言生成两个不同缓存文件，且各自的 `install_root` 字段正确。
4. `test_bootstrap_cli_json_format`：用 `subprocess` 调 CLI `--format json`，断言 stdout 可 `json.loads()` 且含 6 个键。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_generic_bootstrap.py -q`
Expected: FAIL，`ModuleNotFoundError: adapters` 或函数未定义。

- [ ] **Step 3: 实现 `adapters/bootstrap.py`**

用 `hashlib.sha256(str(install_root.resolve()).encode()).hexdigest()[:12]` 作为缓存文件名的一部分；缓存 JSON 存 `schema_version`、`install_root`、`paths`；校验 5 个目录存在（`BLOG_RUNTIME_DIR` 可不存在，由缓存创建）。CLI 的 `--root` 必填且必须绝对。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_bootstrap.py -q`
Expected: PASS（4 passed，chmod 不支持时 3 passed + 1 skipped）。

---

### Task 3: 实现 `adapters/render.py`

**Files:**
- Create: `adapters/render.py`
- Test: `tests/test_generic_render.py`

**Interfaces:**
- Consumes: `ensure_paths()` 返回的 paths；可选 profile dict。
- Produces:
  - `render_text(text: str, paths: dict[str, str], profile: dict | None = None) -> str`
  - CLI：`python3 adapters/render.py <file> [--root <dir>] [--profile <path>]`
  - 当 profile 存在时，输出末尾追加 `\n\n<!-- BLOG_TOOL_PROFILE\n<json>\n-->\n`。

- [ ] **Step 1: 写失败测试**

在 `tests/test_generic_render.py` 写 4 个测试：
1. `test_render_replaces_known_placeholder`：输入 `"root=${BLOG_SKILL_ROOT}"`，断言输出含 `paths["BLOG_SKILL_ROOT"]` 且不含 `${BLOG_SKILL_ROOT}`。
2. `test_render_preserves_unknown_placeholder_and_warns`：输入含 `${BLOG_UNKNOWN_X}`，断言输出保留原串，且 `caplog` 里有警告。
3. `test_render_does_not_modify_source_file`：写临时源文件，调 CLI，断言源文件字节不变。
4. `test_render_appends_tool_profile`：传入 profile dict，断言输出含 `BLOG_TOOL_PROFILE` 和 profile 中的能力名。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_generic_render.py -q`
Expected: FAIL，函数未定义。

- [ ] **Step 3: 实现 `adapters/render.py`**

只替换 `paths` 中存在的 `${KEY}`；未知 `BLOG_*` 用 `warnings.warn(..., stacklevel=2)`；CLI 从 stdin 之外的文件读取，输出到 stdout。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_render.py -q`
Expected: PASS（4 passed）。

---

### Task 4: 实现 `adapters/run.py`

**Files:**
- Create: `adapters/run.py`
- Test: `tests/test_generic_run.py`

**Interfaces:**
- Consumes: `ensure_paths()`；脚本路径与参数。
- Produces:
  - `trusted_roots(paths: dict[str, str]) -> list[Path]`：返回 `scripts`、`skills`、`brain/scripts` 三个绝对根。
  - `resolve_script(raw: str, install_root: Path, paths: dict[str, str]) -> Path`：相对路径按安装根解析；绝对路径必须位于可信根内，否则抛 `ValueError`。
  - CLI：`python3 adapters/run.py <script> [args...] [--root <dir>]`

- [ ] **Step 1: 写失败测试**

在 `tests/test_generic_run.py` 写 4 个测试：
1. `test_run_injects_blog_variables`：临时脚本打印 `os.environ["BLOG_SKILL_ROOT"]`，调 `run.py`，断言 stdout 等于 paths 中的值。
2. `test_run_rejects_script_outside_trusted_roots`：传入 `/tmp/evil.py`，断言进程退出码非 0 且 stderr 含 `outside trusted roots`。
3. `test_run_propagates_returncode`：临时脚本 `sys.exit(7)`，断言 CLI 退出码为 7。
4. `test_run_uses_install_root_for_relative_script`：传入 `scripts/analyze_blog.py --help`（或临时可信根同构脚本），断言解析到安装根下。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_generic_run.py -q`
Expected: FAIL，函数未定义。

- [ ] **Step 3: 实现 `adapters/run.py`**

用 `subprocess.run([sys.executable, str(script), *args], env={**os.environ, **paths}, cwd=str(install_root), check=False)`；不新增第三方依赖；不捕获 stdout/stderr。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_run.py -q`
Expected: PASS（4 passed）。

---

### Task 5: 实现 `adapters/doctor.py` 与工具声明

**Files:**
- Create: `adapters/doctor.py`
- Create: `adapters/tool-profile.json`
- Test: `tests/test_generic_doctor.py`

**Interfaces:**
- Consumes: `ensure_paths()`；`adapters/tool-profile.json`。
- Produces:
  - `@dataclass Check(name: str, status: str, detail: str)`，`status ∈ {OK, WARN, FAIL}`。
  - `check_all(paths: dict[str, str], install_root: Path) -> list[Check]`
  - CLI：`python3 adapters/doctor.py [--root <dir>] [--json]`
  - `tool-profile.json` 顶层键为 `schema_version`、`description`、`capabilities`；`capabilities` 覆盖 `capabilities.json` 的 12 个能力名，每个值为 `{"tool": "", "host_arguments": ""}`。

- [ ] **Step 1: 写失败测试**

在 `tests/test_generic_doctor.py` 写 4 个测试：
1. `test_missing_optional_dependency_is_warn_not_fail`：monkeypatch `importlib.util.find_spec` 对 `googleapiclient` 返回 None，断言对应 Check 是 WARN，`check_all()` 不产生 FAIL。
2. `test_invalid_tool_profile_is_fail`：写入非法 JSON 的 profile，断言存在 `status == "FAIL"` 的 Check。
3. `test_python_version_below_floor_is_fail`：monkeypatch `sys.version_info` 为 `(3, 10)`，断言出现 FAIL。
4. `test_doctor_cli_json`：调 CLI `--json`，断言输出可 `json.loads()`，且每项含 `name`、`status`、`detail`。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_generic_doctor.py -q`
Expected: FAIL，模块或 dataclass 未定义。

- [ ] **Step 3: 实现 `adapters/doctor.py` 和 `adapters/tool-profile.json`**

检查项固定为：`python`、`shell`、`paths`、`tool_profile`、`core_deps`、`optional_deps`、`renderer`。缺 `googleapiclient` / `patchright` / `weasyprint` 记 WARN；路径或 profile 非法记 FAIL。CLI 有任一 FAIL 时退出 2，否则 0。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_doctor.py -q`
Expected: PASS（4 passed）。

---

### Task 6: 新增通用协议文档并改根入口

**Files:**
- Create: `docs/GENERIC_PROTOCOL.md`
- Modify: `SKILL.md`
- Test: `tests/test_generic_protocol_docs.py`

**Interfaces:**
- Consumes: Task 2–5 的四个 CLI。
- Produces: 根入口唯一；文档写明"复制整目录 → 读 SKILL.md → render/run 自动 bootstrap → 路由模块 → gates"。

- [ ] **Step 1: 写失败测试**

在 `tests/test_generic_protocol_docs.py` 写 3 个测试：
1. `test_root_skill_name_is_new`：断言 `SKILL.md` frontmatter 含 `name: ai-blog-writer-skills`。
2. `test_root_skill_points_to_generic_protocol`：断言 `SKILL.md` 正文含 `docs/GENERIC_PROTOCOL.md`。
3. `test_root_skill_mentions_render_and_run`：断言正文同时含 `adapters/render.py` 和 `adapters/run.py`。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_generic_protocol_docs.py -q`
Expected: FAIL，断言旧 name 或缺少新字符串。

- [ ] **Step 3: 写 `docs/GENERIC_PROTOCOL.md` 并最小修改 `SKILL.md`**

新文档写清复制即安装、三条宿主前提、四个脚本的调用顺序、单 Agent 默认、多 Agent 可选、质量红线不变。`SKILL.md` 只把 `name` 改为新名，并在加载顺序前追加一段指向新协议；不改写原引擎章节。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_protocol_docs.py -q`
Expected: PASS（3 passed）。

---

### Task 7: 身份同步与旧平台入口清理

**Files:**
- Create: `ai-blog-writer-skills.manifest.json`
- Create: `blog-skills.manifest.json`（兼容别名，见 Step 3）
- Create: `platforms/README.md`（替换为通用说明）
- Delete: `platforms/workbuddy/`、`platforms/kimi/`、`platforms/qoder/`、`platforms/generic/`、`platforms/install.sh`、`platforms/package.sh`、`platforms/PACKAGE.md`
- Modify（仅身份/路径/宿主层字符串）: `AGENTS.md`、`README.md`、`pyproject.toml`、`CITATION.cff`、`install.sh`、`uninstall.sh`、`install.ps1`、`uninstall.ps1`、`scripts/installer_ownership.py`、`scripts/windows_installer_ownership.ps1`、`scripts/quality_gate.py`、`scripts/validate_release.py`、`scripts/blog_preflight.py`、`scripts/check_google_currentness.py`、`.github/workflows/ci.yml`、`adapters/variable-map.json`、`adapters/resolve.py`、`docs/INSTALLATION.md`、`docs/ARCHITECTURE.md`、`docs/PUBLISHING.md`、`docs/RELEASE_CHECKLIST.md`、`docs/TROUBLESHOOTING.md`、`docs/MCP-INTEGRATION.md`、`docs/COMMANDS.md`、`docs/CONTRIBUTORS.md`、`tests/test_version_coherence.py`、`tests/test_quality_gate.py`、`tests/test_release_safeguards.py`、`tests/test_skill_frontmatter.py`

**Interfaces:**
- Consumes: Task 6 的新 name。
- Produces: 新 manifest 为权威；旧 manifest 文件名为兼容别名；测试断言不再期待旧 name。

- [ ] **Step 1: 写失败测试**

在 `tests/test_identity_rename.py` 写 4 个测试：
1. `test_new_manifest_name`：读取 `ai-blog-writer-skills.manifest.json`，断言 `name` 和 `displayName` 都是新名。
2. `test_legacy_manifest_alias_matches_new`：读取两个 manifest，断言 `name`、`version` 相同。
3. `test_no_platform_specific_skill_entries`：断言 `platforms/` 下不存在 `workbuddy/SKILL.md`、`kimi/SKILL.md`、`qoder/SKILL.md`、`generic/SKILL.md`。
4. `test_active_scripts_have_no_old_manifest_literal_alone`：对白名单宿主层文件搜索 `blog-skills.manifest.json`，允许出现在 `blog-skills.manifest.json` 这个兼容别名文件名本身，但不允许 `"name": "blog-skills"`。
5. `test_install_script_accepts_dest`：在临时目录运行 `bash install.sh --dest <tmp>/skills/ai-blog-writer-skills --home <tmp>/home`，断言目标目录含 `SKILL.md`、`adapters/`、`skills/`，且 `<tmp>/home/runtime/` 下生成路径清单。
6. `test_uninstall_refuses_foreign_dest`：造一个没有 owner manifest 的目标目录，运行 `bash uninstall.sh --dest <dir>`，断言退出码非 0 且目录仍在。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_identity_rename.py -q`
Expected: FAIL，新 manifest 不存在或旧入口仍在。

- [ ] **Step 3: 执行身份替换**

用一个只覆盖上述白名单的 Python 脚本做精确替换：
- `blog-skills.manifest.json` → `ai-blog-writer-skills.manifest.json`（在引用处）
- `name: blog-skills` / `"name": "blog-skills"` / `"displayName": "blog-skills"` → 新名
- `~/.blog-skills` → `~/.ai-blog-writer-skills`
- `AgriciDaniel/blog-skills` → `https://github.com/xiaohongaiweno/my-workspace/tree/main/ai-blog-writer-skills` 对应的仓库/页面表述
- 不改 `CHANGELOG.md`、迁移/审计报告、`brain/.raw/**`、`data/legacy-install-ownership.json`、`skills/**`、`brain/wiki/**`

创建 `ai-blog-writer-skills.manifest.json` 为权威 manifest；创建 `blog-skills.manifest.json` 为内容等价的兼容别名并加 `"legacy_alias": true`，因为 `skills/blog/SKILL.md:217/223` 属于不可改的能力正文，仍会查找旧文件名。

- [ ] **Step 4: 把安装/卸载脚本改成通用便利工具**

`install.sh` / `install.ps1` 接受 `--dest <dir>` 与 `--home <dir>`；默认目标为 `<home>/skills/ai-blog-writer-skills`。复制整目录但排除 `.git`；复制后运行 `adapters/bootstrap.py --root <dest>` 与 `adapters/doctor.py --root <dest>`。`uninstall.sh` / `uninstall.ps1` 接受 `--dest`，仅在 owner manifest 匹配时删除，保留备份与"发现用户改过就停下"的逻辑。两者都不再出现插件市场命令。

- [ ] **Step 5: 删除平台专属目录并写通用 `platforms/README.md`**

新 README 只写：复制整目录到目标 skills 目录；首次调用自动 bootstrap；`--dest` 是可选便利参数；不提供平台专属入口。

- [ ] **Step 6: 跑测试确认通过**

Run: `python3 -m pytest tests/test_identity_rename.py tests/test_platform_neutral.py tests/test_version_coherence.py -q`
Expected: PASS（新断言通过；既有名字断言在 Step 3 已同步）。

---

### Task 8: 重写兼容性声明

**Files:**
- Modify: `COMPATIBILITY.md`
- Test: `tests/test_compatibility_claims.py`

**Interfaces:**
- Consumes: Task 6–7 的通用协议事实。
- Produces: 状态只区分"通用契约已实现（仓库内测试）"与"真实宿主未验证"。

- [ ] **Step 1: 写失败测试**

在 `tests/test_compatibility_claims.py` 写 2 个测试：
1. `test_no_false_verified_claims`：断言 `COMPATIBILITY.md` 不出现把 workbuddy/kimi/qoder 标成真实客户端"已验证"的旧句式。
2. `test_generic_contract_documented`：断言文档含 `复制整目录`、`Python 3.11+`、`真实宿主未验证`。

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m pytest tests/test_compatibility_claims.py -q`
Expected: FAIL，旧声明仍在。

- [ ] **Step 3: 重写 `COMPATIBILITY.md`**

按"宿主要求 / 通用契约 / 可选能力 / 未验证项"四段写；删去四平台矩阵。所有离线测试结果标为"仓库内模拟验证"，不写"真实客户端已验证"。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m pytest tests/test_compatibility_claims.py -q`
Expected: PASS（2 passed）。

---

### Task 9: 端到端验收与能力零差异复核

**Files:**
- Test: `tests/test_generic_end_to_end.py`
- Reference: `docs/superpowers/baselines/2026-11-26-capability-hashes-before.json`

**Interfaces:**
- Consumes: Task 1–8 全部产物。
- Produces: 一份可复述的验收结果；不产生 commit。

- [ ] **Step 1: 写端到端测试**

在 `tests/test_generic_end_to_end.py` 写 1 个测试 `test_copy_folder_bootstrap_render_run_gates`：
1. 用 `shutil.copytree` 把当前安装根复制到 `tmp_path/agent-skills/ai-blog-writer-skills`。
2. 在副本上运行 `adapters/render.py skills/blog/SKILL.md --root <副本>`，断言输出无 `${BLOG_` 且源文件哈希未变。
3. 在副本上运行 `adapters/run.py scripts/validate_release.py --root <副本>`，断言退出码为 0 或明确已知失败，不是权限/路径错误。
4. 断言 `docs/EXECUTION_PROTOCOL.md` 中 `BLOCKING`、90、P0 三个字符串仍存在。

- [ ] **Step 2: 跑测试确认通过**

Run: `python3 -m pytest tests/test_generic_end_to_end.py -q`
Expected: PASS（1 passed）。

- [ ] **Step 3: 跑新增测试全集**

Run: `python3 -m pytest tests/test_generic_bootstrap.py tests/test_generic_render.py tests/test_generic_run.py tests/test_generic_doctor.py tests/test_generic_protocol_docs.py tests/test_identity_rename.py tests/test_compatibility_claims.py tests/test_generic_end_to_end.py -q`
Expected: 全部 PASS。

- [ ] **Step 4: 跑能力哈希对比**

用 Task 1 Step 1 的脚本对当前目录重新生成哈希到 `/tmp/capability-hashes-final.json`，与 `docs/superpowers/baselines/2026-11-26-capability-hashes-before.json` 比较。

Expected: 完全一致；不一致则停止并报告差异文件。

- [ ] **Step 5: 跑 doctor 与已知基线确认**

Run: `python3 adapters/doctor.py`
Expected: 无 FAIL；可选依赖缺失只报 WARN。

Run: `python3 -m pytest tests/ -q`
Expected: 仍存在 `REGRESSION_REPORT.md` 记录的既有失败；新增失败数为 0。报告实际数字，不把既有失败说成新回归。
