# Next.js 与 Vercel 部署手册

Vercel 和 Next.js 是一家人，部署体验是所有平台里最顺的——框架能力开箱即用，不用自己配构建和路由。代价是你会深度绑定这个平台，而且默认用的 Hobby 计划明确限制非商业用途。

**所以先做一件事**：确认这个项目是不是商业用途。只要它打算收费、挂广告、或者本质上是商业产品，就不能因为"现在还没收入"而默认自己属于非商业。条款原文在最后一节，做决定前读一遍。

## 1. 部署前准备

- Next.js 项目本地可运行；
- `package.json` 中 build 脚本正确；
- Git 仓库已提交；
- 环境变量按 Development / Preview / Production 分开；
- 检查文件系统写入、长任务、原生依赖和运行时限制；
- 明确项目是否商业用途，避免误用 Hobby。

## 2. Git 集成

1. 登录 Vercel；
2. Import Git Repository；
3. 选择项目根目录；
4. 检查 Framework Preset；
5. 检查 Build Command、Output Directory（通常使用框架默认值）；
6. 添加环境变量；
7. 部署；
8. 验证生产域名和 Preview 域名。

## 3. Preview 工作流

推荐流程：
- 功能分支提交；
- 自动生成 Preview Deployment；
- 在 Preview 环境验证；
- 合并到生产分支；
- 生产部署；
- 验证关键路径；
- 如异常，回滚到上一个已知正常部署。

Preview 环境不得连接生产支付密钥或生产用户数据库，除非明确设计并有访问控制。原因很实际：Preview 域名是公开的，任何人猜到地址就能访问；一旦里面连着生产支付或真实用户数据，等于把钥匙放在门垫底下。测试支付和生产支付必须隔离，这是 `05-收款与合规` 那一组的前提。

## 4. 环境变量

在 Project Settings → Environment Variables 中按环境设置。变更环境变量后，通常需要重新部署才能让新值进入构建/运行环境。不要把私钥命名为 `NEXT_PUBLIC_*`，因为这类变量会暴露给浏览器。

## 5. 生产环境检查

- 登录、注册、支付、邮件回调；
- API route / server action；
- 图片优化和文件上传；
- Cron、队列、长任务；
- 访问日志与错误监控；
- 速率限制和滥用防护；
- 依赖服务的费用和限额；
- 数据库迁移与备份。

## 6. 重要限制与商业使用

Vercel 官方 Hobby 计划说明：Hobby 适用于个人项目，且限制为个人非商业使用。官方条款也保留对 Hobby 项目采取限制或终止措施的权利。若产品以盈利为目的，不能因为目前收入为零就自行推定一定属于非商业使用；应按官方定义和具体用途确认。商业项目应评估 Pro 等适用计划或其他平台。

官方：
- <https://vercel.com/docs/plans/hobby>
- <https://vercel.com/legal/terms>
- <https://vercel.com/docs/limits/fair-use-guidelines>
- <https://vercel.com/docs/deployments/overview>
- <https://vercel.com/docs/environment-variables>
