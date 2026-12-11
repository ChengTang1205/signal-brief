# 零成本实战：用 GitHub Actions + Cloudflare Pages / Workers / D1 搭一个 116 源双语财经情报与 MCP 终端

> 在线体验：https://signal-brief-e8i.pages.dev/ ｜ English UI：https://signal-brief-e8i.pages.dev/?lang=en ｜ 开源地址：https://github.com/ChengTang1205/signal-brief (MIT)

大多数个人开发者在做财经或科技情报站时，很快会遇到同一堵墙：买一台云服务器 + 维护数据库 + 跑定时爬虫 + 接大模型 API + 套行情数据接口，还没来得及有第一个真实用户，每个月先掏出去几十美元和一堆运维精力。

**信号早报（Signal Brief）**走了一条完全相反的路：**零常驻服务器、纯静态 + 边缘无服务器架构**。整套系统把 116 个全球中英文一手媒体、45 个全球核心资产实时行情与技术指标、每日双人 AI 音频播客，以及可供 Claude / Cursor 直连的 7 工具公开 Remote MCP，全部塞进了 GitHub Actions 与 Cloudflare 的免费额度里。

## 1. 整体架构：把重计算留在 Actions，把低延迟留给边缘节点

- **GitHub Actions（每 30 分钟离线编校）**：并发抓取 116 个 RSS/Atom/JSON 源，用本地语义与实体锚点去重压缩 ~50% 重复报道，生成 `latest.json`、13 频道 RSS、不可变每日双人对话 MP3 + `podcast.xml`，以及 150+ 个静态 SEO 页面（永久日刊归档、中英双语 45 标的百科、30 个热议实体 7 日时间线、专属 1200×630 PNG 分享图、`llms.txt` 与 `sitemap.xml`），部署完成后自动调用 **IndexNow** 推送 Bing 与 AI 搜索。
- **Cloudflare Pages（静态托管）**：直接托管零框架单文件前端 `flagship_index.html` 与全部静态归档。
- **Worker #1 `signal-brief-quotes`**：60 秒边缘缓存刷新 45 个核心资产报价、美债 10Y-3M 利差、VIX 与加密情绪；点击任意标的按需计算 `1M–MAX` 走势、`MA20/50/200`、`RSI(14)`、`MACD` 与 52 周分位，并支持全球任意股票/ETF 搜索。
- **Worker #2 `signal-brief-mcp`**：基于 Streamable HTTP JSON-RPC 2.0 的 7 工具免鉴权 Remote MCP，通过 Cloudflare **Service Binding** 零网络跳数直连行情 Worker，已上架官方 MCP Registry 与 Glama（Grade A）。
- **Worker #3 `signal-brief-subscribe` + Cloudflare D1**：无 Cookie、不落盘原始 IP 的第一方实时独立访客（UV）雷达与邮件订阅名单。
- **Worker #4 `signal-brief-ai-qa` + Workers AI + KV**：支撑站内流式单篇追问、个股涨跌 AI 归因与自选组合简报，24h KV 共享缓存压低重复调用。

## 2. 真实成本清单

| 组件 | 费用 | 说明 |
| :--- | :--- | :--- |
| GitHub Actions + GitHub Pages | **\$0 / 月** | 公开仓库免费，单次增量构建约 55–80 秒 |
| Cloudflare Pages + 4 Workers + D1 + KV | **\$0 / 月** | Free Plan 每日 10 万次 Worker 请求、D1 500 万读 |
| 本地 EN→ZH 翻译 + Edge-TTS 双人播客 | **\$0 / 月** | 缓存 ~79 MB CTranslate2 CPU 模型 + Edge-TTS |
| DeepSeek API（可选） | **可选** | 不配也能完整 \$0 运行；配了后为前 30 热点生成「核心影响｜多源视角」，增量缓存实测每天仅几分钱 |

## 3. 五个真实踩坑与解法

1. **去「AI 塑料模板感」**：抛弃暗色霓虹卡片，改用 *Yahoo Finance × Financial Times × Ground News × Semafor* 报刊骨架——实景配图、极细分割线、零 UI Emoji、黑体/宋体切换、外媒 vs 中文源覆盖条与双栏影响视角。
2. **不可变播客归档**：每日 MP3 写入带 SHA-256 指纹的不可变文件名并从线上归档冷恢复，避免覆写单集 URL 导致 Apple Podcasts / 小宇宙校验失败。
3. **永久保留静态日刊（不再 7 天滚动删除）**：避免搜索引擎刚收录的页面变 404；同时补齐 `/en/asset/*` 双向 `hreflang`、30 个热议实体 7 日时间线与纯 Python 切片加速的 1200×630 PNG 专属分享图（生成 46 张仅需 ~0.5 秒）。
4. **第一方 D1 实时 UV 雷达**：用 `sendBeacon('/pulse')` 绕过广告拦截器，按「日期 + IP + UA + 盐值」哈希计算精准独立访客与跨日回访率，并支持 `?owner=1` 永久屏蔽作者本人。
5. **Worker 间改用 Service Binding**：MCP Worker 直调 Quotes Worker 彻底省掉公网 TLS 握手与同域路由限制。

## 4. 1 行接入你的 AI 助手（免费免 Key）

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```
