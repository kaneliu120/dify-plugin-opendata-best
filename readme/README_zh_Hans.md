# OpenData Best Dify 插件

为 Dify 智能体、Chatflow 和工作流提供结构化的公开网页数据。

OpenData Best 把 181 个公开网页数据源（321 个接口，2026 年 12 月的数字，实时清单见 https://ai.opendata.best/packs）统一成一个 API：电商平台（Amazon、Walmart、eBay、Etsy、Shopee、Mercado Libre 等）、旅行与酒店（Booking.com、Agoda、Airbnb、Expedia）、招聘网站（Indeed、Glassdoor、Seek）、房产门户（Zillow、Rightmove、Idealista）、本地商家目录（Google Maps、Yelp、Kompass、ThomasNet）、活动票务与外卖平台。每行就是一个实体：一个商品、一条房源、一个职位、一家酒店或一家商家。

- 源码：https://github.com/kaneliu120/dify-plugin-opendata-best
- 服务：https://shop.opendata.best
- 联系：kane@opendata.best

## 工具

| 工具 | 功能 | 费用 |
|---|---|---|
| 检索数据源 `search_sources` | 按站点或类别关键词查找数据源 | 免费 |
| 查看数据源详情 `describe_source` | 端点、输入参数、示例、每行价格、行数上限 | 免费 |
| 执行数据提取 `run_extraction` | 从一个数据源端点获取数据行 | 按交付行计费 |
| 读取任务结果 `get_job_results` | 读取长任务剩余的行，重复读取免费 | 按新行计费 |
| 账户余额与用量 `get_account_usage` | 钱包余额、冻结金额、近 24 小时行数 | 免费 |

## 配置

1. 在 [shop.opendata.best](https://shop.opendata.best) 注册并生成 API 密钥（以 `odk_` 开头），新账户附带少量免费试用额度。
2. 在 Dify 的「插件」页面安装 OpenData Best（来自 Marketplace、本 GitHub 仓库，或上传 [最新 Release](https://github.com/kaneliu120/dify-plugin-opendata-best/releases/latest) 中的 `.difypkg`）。
3. 打开插件，点击「授权」，填入 API 密钥。校验使用免费的 `get_account_usage`，不会产生费用。

插件只访问一个固定 HTTPS 端点 `https://ai.opendata.best/mcp`，自托管 Dify 需要允许访问 `ai.opendata.best`。

## 计费

按用量计费：每个交付的行从预付钱包扣费（默认每行 0.005 美元，各数据源价格见 `describe_source`）。零行、参数错误、数据源失败和超时均不收费。插件本身免费开源（MIT）。

## 数据政策

OpenData Best 只提供网站上公开可访问的数据，在适用法律、robots.txt 指令和网站服务条款允许的范围内获取，不绕过访问控制、验证码或认证系统。详见 [Data Collection Compliance](https://kaneliu120.github.io/opendata-best-docs/compliance/) 与 [PRIVACY.md](../PRIVACY.md)。
