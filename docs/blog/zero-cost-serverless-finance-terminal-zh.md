# 零成本实战：用 GitHub Actions + 免费 Gemini + Cloudflare 搭一个 120 源双语财经情报与 MCP 终端

> 在线体验：https://signal-brief-e8i.pages.dev/ ｜ 英文入口：https://signal-brief-e8i.pages.dev/en/ ｜ 20 组标的对比工具：https://signal-brief-e8i.pages.dev/tools/ ｜ 开源地址：https://github.com/ChengTang1205/signal-brief (MIT)

大多数个人开发者在做财经或科技情报站时，很快会遇到同一堵墙：买一台云服务器 + 维护数据库 + 跑定时爬虫 + 接付费大模型 API + 套行情数据接口，还没来得及有第一个真实用户，每个月先掏出去几十美元和一堆运维精力。

**信号早报（Signal Brief `v1.4.0`）**走了一条完全相反的路：**真正 `$0/月`、零常驻服务器、纯静态 + 边缘无服务器架构**。整套系统把 120 个全球中英文一手媒体（含 NBA 与顶流深度长文）、免费 Google AI Studio（`gemini-3.5-flash-lite`）双语编校、45+ 全球核心资产实时行情与 20 组高频标的对比工具、每日双人 AI 音频播客，以及可供 Claude / Cursor 直连的 7 工具公开 Remote MCP，全部塞进了 GitHub Actions、Google AI Studio 与 Cloudflare 的免费额度里。

## 1. 整体架构：把重计算留在 Actions，把低延迟留给边缘节点

- **GitHub Actions（每 30 分钟离线编校）**：并发抓取 120 个 RSS/Atom/JSON 源，用本地语义与实体锚点去重压缩 ~50% 重复报道，生成 55 KB gzip 首屏轻载包 `latest-top.json` + 完整 `latest.json`、13 频道 RSS、不可变每日双人对话 MP3 + `podcast.xml`，以及 180+ 个静态 SEO 页面（Git 独立归档分支永久日刊、中英双语 45 标的百科、20 组 `/compare/` 对比页、30 个热议实体 7 日时间线、专属 1200×630 PNG 分享图、`llms.txt` 与 `sitemap.xml`），部署完成后自动调用 **IndexNow** 推送 Bing 与 AI 搜索。
- **Cloudflare Pages + 可安装 PWA**：直接托管零框架单文件前端 `flagship_index.html`（支持渐进式首屏加速 83%、PWA 一键固定桌面与 08:30 每日日历提醒 `.ics`）与全部静态归档。
- **Worker #1 `signal-brief-quotes`**：60 秒边缘缓存刷新 45 个核心资产报价、美债 10Y-3M 利差、VIX 与加密情绪；点击任意标的按需计算 `1M–MAX` 走势、`MA20/50/200`、`RSI(14)`、`MACD` 与 52 周分位，并支持全球任意股票/ETF 搜索。
- **Worker #2 `signal-brief-mcp`**：基于 Streamable HTTP JSON-RPC 2.0 的 7 工具免鉴权 Remote MCP，通过 Cloudflare **Service Binding** 零网络跳数直连行情 Worker，已上架官方 MCP Registry 与 Glama（Grade A）。
- **Worker #3 `signal-brief-subscribe` + Cloudflare D1**：无 Cookie、不落盘原始 IP 的第一方实时独立访客（UV）与留存转化雷达。
- **Worker #4 `signal-brief-ai-qa` + Workers AI + KV**：支撑中/英双语流式单篇追问、个股涨跌 AI 归因与自选组合简报，按语言隔离的 24h KV 共享缓存压低重复调用。

## 2. 真实成本清单

| 组件 | 费用 | 说明 |
| :--- | :--- | :--- |
| GitHub Actions + GitHub Pages | **$0 / 月** | 公开仓库免费，单次增量构建约 55–85 秒 |
| Cloudflare Pages + 4 Workers + D1 + KV | **$0 / 月** | Free Plan 每日 10 万次 Worker 请求、D1 500 万读 |
| 免费大模型编校（Google AI Studio `gemini-3.5-flash-lite`） | **$0 / 月** | 7 天增量去重缓存（热更新单次仅 ~5 次请求）；兼容 DeepSeek / OpenAI 接口，并内置本地 Argos CTranslate2 离线兜底 |
| Edge-TTS 双人播客 + 渐进式首屏 | **$0 / 月** | 双主持人神经语音合成 + 55 KB gzip `latest-top.json` 首屏秒开 |

## 3. 五个真实踩坑与解法

1. **去「AI 塑料模板感」**：抛弃暗色霓虹卡片，改用 *Yahoo Finance × Financial Times × Ground News × Semafor* 报刊骨架——实景配图、极细分割线、零 UI Emoji、黑体/宋体切换、外媒 vs 中文源覆盖条与双栏影响视角。
2. **不可变播客归档**：每日 MP3 写入带 SHA-256 指纹的不可变文件名并从线上归档冷恢复，避免覆写单集 URL 导致 Apple Podcasts 校验失败。
3. **独立 Git 归档分支永久保留日刊**：避免滚动缓存过期导致已收录日刊变 404；同时补齐 `/en/` 英文中心页、20 组 `/compare/` 高频标的对比页、Schema.org JSON-LD 与纯 Python 切片加速的 1200×630 PNG 专属分享图。
4. **第一方 D1 实时 UV 雷达**：用 `sendBeacon('/pulse')` 绕过广告拦截器，按「日期 + IP + UA + 盐值」哈希计算精准独立访客、阅读深度与跨日回访率，并支持 `?owner=1` 永久屏蔽作者本人。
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
