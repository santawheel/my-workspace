# Astro 与 Cloudflare Pages / Workers 部署手册

先分清自己要部署哪一种，两者的成本和复杂度差很多：

- **静态站点**：构建时就把所有页面生成好，用户访问时直接返回文件。没有运行时计算成本，最快也最省。适合内容页、工具页、文档。
- **SSR（服务端渲染，用户访问时才生成页面）**：需要每次请求都跑一遍服务端代码。适合内容依赖用户输入或登录状态的场景，成本更高，也更容易踩限额。

默认选静态。只有当某个页面真的需要"按访问者的不同状态生成不同内容"时，才把那一块改成 SSR。很多工具站其实不需要 SSR——工具本身在浏览器里跑就行了。

## 静态站点上 Pages：流程八步，验收六项不能省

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

### 3. 验收六项，每项对应一种真实事故

- 首页返回 200——连不上就别谈后面；
- 深层路由直接刷新可访问；
- CSS、JS、图片路径正确；
- canonical、sitemap、robots.txt 正确；
- HTTPS 正常；
- Search Console 中最终 URL 与 canonical 一致。

这几项为什么必须查：**首页能开不代表深层路由能开**——静态托管默认可能没有路由回退规则，用户收藏了一个内页再刷新就 404。**资源路径错了，页面结构还在，但看起来是坏的**——CSS 丢了用户立刻走。**规范网址（canonical，告诉搜索引擎这个页面的正式地址是哪个）和最终网址不一致，会把权重分散到两个地址上**。这几项在 `05-SEO总流程与诊断.md` 里对应"抓取和收录"那一层，出问题会直接卡在第一步。

## SSR 上 Workers：先提交再装适配器，wrangler dev 必须跑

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

## 密钥的分界线：能进静态产物的不算密钥

- 非敏感配置可放在 vars；
- API token、邮件密钥、数据库密码等使用 secrets；
- 不把 `.env` 提交到 Git；
- 生产与 Preview 环境分离；
- 轮换密钥时同步更新服务端配置；
- 前端公开变量不能存放秘密。

判断标准一句话：**凡是出现在构建产物里的值，都要按公开信息对待。** 静态产物的 HTML、JS 是任何人都能下载读取的，里面的字符串没有秘密可言。分不清的值，按"会被公开"处理——泄露密钥的代价（轮换、排查、可能的资损）远大于多设一个 secret 的成本。

常用命令示例：

```bash
npx wrangler secret put API_TOKEN
```

命令名称和配置方式可能随 Wrangler 版本变化，执行前查阅官方文档。

## 自定义域名绑定后，验收看六个地方

1. 在 Pages/Workers 项目中添加域名。
2. 按 Cloudflare 控制台要求配置 DNS。
3. 等待证书签发。
4. 检查 apex 与 www 的重定向策略——两个地址都能开但互不跳转，权重和书签就散在两处。
5. 检查 HTTPS、HSTS（启用前确认所有子域名都支持 HTTPS）。
6. 检查 canonical 与 sitemap 使用最终域名。

这一节最常见的错不是绑不上，是绑上了没验收：域名能开，但 sitemap 里还是 `pages.dev` 地址、canonical 还指旧域名——搜索引擎照着旧地址收录，新域名的 SEO 从零开始。

## 常见故障按症状查

| 症状 | 排查 |
|---|---|
| 首页正常，深层路径 404 | 检查静态路由输出、SPA fallback、重写规则 |
| CSS/图片 404 | 检查 `base`、`site`、资源绝对/相对路径 |
| 部署成功但运行报错 | 查看 Workers Logs、兼容性日期、Node API 兼容情况 |
| `1102` / CPU 超限 | 分析同步计算、循环、压缩/解析大文件，改为异步/外部计算 |
| 环境变量 undefined | 检查绑定名称、环境范围、是否在客户端错误读取 |
| 自定义域名证书异常 | 检查 DNS 记录、代理状态、域名验证和证书状态 |

## 从本地到线上的一次完整部署

用一个假设项目走一遍。场景：一个 Astro 工具站，10 个纯静态工具页 + 1 个需要调用第三方接口的换算接口（用 Pages Functions 实现）。`[假设示例]`

**第 1 步：定形态。** 10 个页面构建时生成（静态），1 个接口按请求执行（Function）。依据：默认静态原则——SSR 只给真正按请求生成内容的页面，这里只有一个接口需要，不值得整站上 SSR。

**第 2 步：本地构建 + 验收预演。** `npm run build` 全过，顺手检查 `astro.config` 里的 `site` 字段是不是最终域名——现在不查，第 5 步 sitemap 和 canonical 会全错。

**第 3 步：接 Git，八步部署到 Pages。** 构建命令、输出目录用默认。先在 `*.pages.dev` 域名做完整验收（六项 + 换算接口真实调用一次）。

**第 4 步：接口的环境变量用 secrets。** 第三方接口的 key 走 `wrangler secret put`，不进 `vars`、不进前端。依据：Functions 运行在服务端，key 可以放 secret；一旦误放进前端公开变量，按泄露处理——轮换 key。

**第 5 步：绑自定义域名，六个地方验收。** apex 跳 www、证书签发正常，最后逐页检查 canonical 和 sitemap 里的地址是不是最终域名。这里抓到一个错：构建时 `site` 忘了改，sitemap 里全是 `pages.dev` 地址——回改配置重新构建重发。现在抓到不算晚：域名还没对搜索引擎提交，没有产生旧地址的收录。

**第 6 步：提交 Search Console。** 提交最终域名的 sitemap。到此部署闭环。

**这条线里最关键的是第 5 步的逐项验收。** 部署流程本身很难出错——控制台会引导你；真正出事故的是"部署成功了"和"上线完成"之间的那段空档：地址不对、密钥暴露、路由 404，每一个都不会在构建日志里报错，只能靠验收清单抓出来。

## 部署失败的三个时间线

**密钥误进前端包，公开几天才发现。**

第 1 天为了图方便，把第三方接口 key 写进了前端可见的配置常量。第 2 天站点上线，一切正常。第 6 天做安全复查，才意识到这个 key 随 JS 包发给了每一个访问者，而接口账单按量计费——期间没有发生盗用是运气不是设计。第 6 天轮换 key、改用 secret、在验收清单里加"搜索构建产物里的敏感字符串"一项。

转折点在第 1 天：把"功能能跑"当成了"配置正确"。判断错误的具体形态：当时认为"key 只要不在 Git 里就安全"，漏了构建产物这个更大的暴露面。防线很简单但必须前置：能进静态产物的值按公开信息对待，密钥只走 secret。

**验收只看了首页，深层路由 404 两周没人发现。**

第 1 天部署成功，首页正常，宣布完成。第 3 天开始提交目录、发外链，外链指向内页。第 15 天查 Search Console 才发现内页全是 404——静态托管缺了路由回退规则，收藏和直达的内页全部打不开，此前提交的外链权重全部落在 404 上。

转折点在第 1 天：把"首页能开"当成了"站点能访问"。静态托管的路由回退是需要显式确认的配置项，不报错、不告警，只有逐个访问内页才能发现。验收六项里"深层路由直接刷新可访问"就是为它设的——顺序上它应该在外链和目录提交之前，做完营销动作再发现 404，前期工作一半白做。

**`site` 字段没改，SEO 从零开始。**

第 1 天在 `pages.dev` 域名上开发，`astro.config` 的 `site` 一直是预览地址。第 2 天绑了自定义域名，sitemap 和 canonical 自动带着旧地址生成了——没检查。第 4 周开始奇怪为什么收录的全是 `pages.dev` 地址，正式域名在搜索里几乎不存在。第 6 周改配置、重新生成、给旧地址批量做重定向，收录迁移又等了数周。

转折点在第 2 天：域名绑定被当成了"控制台点一下"的操作，漏了它对构建产物的连带影响——sitemap、canonical、OG 链接全部来自 `site` 配置。绑定新域名后必须重新构建并逐项检查产物里的地址，这一步在验收六项里对应最后两项。

## 官方文档

- Astro Cloudflare：<https://docs.astro.build/en/guides/deploy/cloudflare/>
- Cloudflare Pages：<https://developers.cloudflare.com/pages/>
- Workers：<https://developers.cloudflare.com/workers/>
- Wrangler：<https://developers.cloudflare.com/workers/wrangler/>
- Secrets：<https://developers.cloudflare.com/workers/configuration/secrets/>
