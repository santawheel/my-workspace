# Astro 与 Cloudflare Pages / Workers 部署手册

先分清自己要部署哪一种，两者的成本和复杂度差很多：

- **静态站点**：构建时就把所有页面生成好，用户访问时直接返回文件。没有运行时计算成本，最快也最省。适合内容页、工具页、文档。
- **SSR（服务端渲染，用户访问时才生成页面）**：需要每次请求都跑一遍服务端代码。适合内容依赖用户输入或登录状态的场景，成本更高，也更容易踩限额。

默认选静态。只有当某个页面真的需要"按访问者的不同状态生成不同内容"时，才把那一块改成 SSR。很多工具站其实不需要 SSR——工具本身在浏览器里跑就行了。

## A. 静态站点部署到 Cloudflare Pages

### 1. 本地确认构建

```bash
npm install
npm run build
```

Astro 默认静态输出通常位于 `dist/`，但以项目 `astro.config.*` 和 build 日志为准。

### 2. Git 集成部署

1. 将代码推送到 GitHub/GitLab。
2. Cloudflare Dashboard → Workers & Pages → Create application → Pages。
3. 连接仓库。
4. 设置构建命令，例如 `npm run build`。
5. 输出目录设置为 `dist`。
6. 选择生产分支。
7. 部署后先访问 `*.pages.dev` 域名验证。
8. 再绑定自定义域名，按控制台指引配置 DNS。

### 3. 验收

- 首页返回 200；
- 深层路由直接刷新可访问；
- CSS、JS、图片路径正确；
- canonical、sitemap、robots.txt 正确；
- HTTPS 正常；
- Search Console 中最终 URL 与 canonical 一致。

这几项为什么必须查：**首页能开不代表深层路由能开**——静态托管默认可能没有路由回退规则，用户收藏了一个内页再刷新就 404。**资源路径错了，页面结构还在，但看起来是坏的**——CSS 丢了用户立刻走。**规范网址（canonical，告诉搜索引擎这个页面的正式地址是哪个）和最终网址不一致，会把权重分散到两个地址上**。这几项在 `03-SEO与内容/05-SEO总流程与诊断.md` 里对应"抓取和收录"那一层，出问题会直接卡在第一步。

## B. Astro SSR 部署到 Cloudflare Workers

### 1. 安装适配器

```bash
npx astro add cloudflare
```

执行前先提交 Git，便于审查自动修改的配置——适配器会改你的配置文件，提交过才能一键看清它改了什么、不满意就回退。按当前 Astro Cloudflare adapter 文档配置 `output`、adapter 和平台环境。

### 2. Wrangler 配置示意

以下仅为结构示意，具体字段以当前 Astro adapter 和 Wrangler 文档为准：

```jsonc
{
  "$schema": "node_modules/wrangler/config-schema.json",
  "name": "my-astro-app",
  "main": "@astrojs/cloudflare/entrypoints/server",
  "compatibility_date": "2026-11-25",
  "assets": {
    "directory": "./dist/client"
  }
}
```

不要盲目复制示例中的 `main` 或 assets 路径到所有 Astro 版本。以 adapter 生成的配置和构建输出为准。

### 3. 本地开发与部署

```bash
npm run dev
npm run build
npx wrangler dev
npx wrangler deploy
```

如果项目脚本与默认命令不同，使用仓库 `package.json` 中的脚本。部署前先执行 `wrangler dev`，在本地跑一遍真实的本地环境——这一步能抓出"本地 npm run dev 正常、部署上去就报错"的问题，常见原因是环境变量没绑定、Node 接口不受支持、兼容性日期不匹配。线上报错再回头查，比这里多花十倍时间。

## C. 环境变量与密钥

- 非敏感配置可放在 vars；
- API token、邮件密钥、数据库密码等使用 secrets；
- 不把 `.env` 提交到 Git；
- 生产与 Preview 环境分离；
- 轮换密钥时同步更新服务端配置；
- 前端公开变量不能存放秘密。

常用命令示例：

```bash
npx wrangler secret put API_TOKEN
```

命令名称和配置方式可能随 Wrangler 版本变化，执行前查阅官方文档。

## D. 自定义域名

1. 在 Pages/Workers 项目中添加域名。
2. 按 Cloudflare 控制台要求配置 DNS。
3. 等待证书签发。
4. 检查 apex 与 www 的重定向策略。
5. 检查 HTTPS、HSTS（启用前确认所有子域名都支持 HTTPS）。
6. 检查 canonical 与 sitemap 使用最终域名。

## E. 常见故障

| 症状 | 排查 |
|---|---|
| 首页正常，深层路径 404 | 检查静态路由输出、SPA fallback、重写规则 |
| CSS/图片 404 | 检查 `base`、`site`、资源绝对/相对路径 |
| 部署成功但运行报错 | 查看 Workers Logs、兼容性日期、Node API 兼容情况 |
| `1102` / CPU 超限 | 分析同步计算、循环、压缩/解析大文件，改为异步/外部计算 |
| 环境变量 undefined | 检查绑定名称、环境范围、是否在客户端错误读取 |
| 自定义域名证书异常 | 检查 DNS 记录、代理状态、域名验证和证书状态 |

## F. 官方文档

- Astro Cloudflare：<https://docs.astro.build/en/guides/deploy/cloudflare/>
- Cloudflare Pages：<https://developers.cloudflare.com/pages/>
- Workers：<https://developers.cloudflare.com/workers/>
- Wrangler：<https://developers.cloudflare.com/workers/wrangler/>
- Secrets：<https://developers.cloudflare.com/workers/configuration/secrets/>
