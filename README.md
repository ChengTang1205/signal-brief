<div align="center">

# ⚡ 信号早报 · Signal Brief

**零服务器成本、每 30 分钟实时更新的全球 104 源跨语种 AI 情报终端与双人播客**

*中文版 Particle + Ground News：104 个中英文一手信源自动去重、中/外视角对比、站内流式 AI 总编对话、双人对话式 MP3 语音早报与公开 Remote MCP 接口*

[![Live Demo](https://img.shields.io/badge/⚡_在线体验-signal--brief--e8i.pages.dev-0284c7?style=for-the-badge)](https://signal-brief-e8i.pages.dev/)
[![Remote MCP](https://img.shields.io/badge/🔌_Remote_MCP-免费直连_5_工具-7c3aed?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![Podcast](https://img.shields.io/badge/🎙️_双人AI播客-podcast.xml-059669?style=for-the-badge)](https://signal-brief-e8i.pages.dev/podcast.xml)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](./LICENSE)

[简体中文](./README.md) · [English](./README_EN.md) · [📅 静态日刊归档](https://signal-brief-e8i.pages.dev/daily/index.html) · [📰 每周精选周刊](https://signal-brief-e8i.pages.dev/weekly/index.html) · [📬 邮件晨报样式预览](https://signal-brief-subscribe.signal-brief-ctang.workers.dev/preview)

<br />

<img src="https://signal-brief-e8i.pages.dev/og-cover.png" alt="信号早报动态封面" width="760" />

</div>

---

## 💡 为什么做「信号早报」？

大多数新闻聚合工具存在三个痛点：
1. **信息过载**：同一件大事被 15 个媒体来回搬运，全是重复标题和推广软文；
2. **语言与视角茧房**：中文媒体的关注点与 WSJ / CNBC / BBC / Hacker News / GitHub 往往存在数小时信息差和巨大视角差异；
3. **重度工具门槛高**：要么需要自己维护上百个 RSS 源，要么看懂一件事要在网页、翻译器和 AI 对话框之间来回切 4 次。

**信号早报（Signal Brief）**用纯 Serverless 架构（GitHub Actions + Cloudflare Pages / Workers / D1 / KV / Workers AI）彻底免除服务器运维，做到 **打开即读、每 30 分钟自动更新、3 分钟掌握全球高信号情报**。

---

## ✨ 核心特性一览

| 维度 | 能力亮点 |
| :--- | :--- |
| **📡 104 源 × 13 大板块** | 覆盖金融宏观、AI 科技、新能源智驾、开发安全、创投出海、全球要闻、科学医药、Web3 加密、中文商业、数码效率、游戏影音、健康长寿、体育焦点；内置 **GitHub Trending** 与 **HuggingFace Daily Papers** 一手硬核源 |
| **🧹 跨语种去重 & 软文拦截** | 毫秒级本地语义 + 实体锚点聚类，自动把中/英文多源报道折叠为单一事件并计算透明「推荐分（Signal）」，压缩 ~50% 噪音，拦截交易所推广/招聘广告 |
| **⚖️ Ground News 多源条 × Semafor 双栏** | 自动可视化「外媒 vs 中文源」跨语种覆盖比例条；针对前 30 条多源热点（优先覆盖全部跨语种事件）生成 Semafor 式「核心影响 ｜ 多源视角」结构化双栏 |
| **📈 45 标的 × 60 秒实时全球行情** | 覆盖全球股指（9）、AI 科技风向（10）、中港龙头（腾讯/阿里/小米/美团/比亚迪/中芯/茅台/宁德）、美债收益率与 VIX/DXY（6）、大宗外汇（8）与加密资产（4）；自带真实日内分时曲线、美债 10Y-3M 利差、加密恐慌贪婪指数与**点击行情联动看相关新闻**；Cloudflare Worker 60 秒边缘缓存盘中实时自动跳价 |
| **📰 旗舰报刊门户 UI（去 AI 模板感）** | 融合 Yahoo Finance / Bloomberg 骨架与 FT 极简克制质感：真实外媒新闻封面图 + 顶部真实日内分时 Sparkline 行情带 + Axios 今日 5 大必读条 + Particle 三标签精读抽屉；右上角「设置」支持纯白/暖纸/暗夜三主题、黑体/宋体与国际/A股涨跌色切换 |
| **🧠 站内免跳转流式 AI 追问** | **单篇速读抽屉追问 + AI 总编全局/单频道对话**（Cloudflare Workers AI + 24h KV 边缘共享缓存），热问题秒级缓存命中 |
| **🎙️ 双人对话式 AI 播客 MP3** | 免费微软神经网络双音色（女主播晓晴 × 男分析师林远）自动生成每日双人对谈 MP3，支持手机锁屏播放与 Apple Podcasts / 小宇宙 `podcast.xml`（含 1400×1400 方形封面） |
| **⭐ 「我的关注」自选频道 & 报刊分享卡** | 免登录本地定制关注词与 `!屏蔽词`（如 `英伟达`、`美联储`、`!体育`）；支持 `?event=<id>` 单条直达深链、一键写入 **Obsidian**、以及 1080px 报刊风摘要 PNG 分享卡片生成 |
| **📬 完整私域与 SEO 发行** | Cloudflare D1 + Resend 每日 08:00 邮件晨报；Telegram 突发多源快讯 + 08:30 图文与 MP3 推送；全量/精选/分频道 RSS；自动生成 `/daily/`、`/weekly/`、`/topic/` SEO 静态页与 `sitemap.xml` |

---

## 🔌 公开只读 Remote MCP Server（1 行接入你的 AI Agent）

想让 **Claude Desktop / Cursor / OpenClaw / Cherry Studio / Antigravity** 直接查询经过 104 源提纯后的全球高信号新闻、风险温度、7 天实体脉络与催化日程？无需 API Key，直接复制下面配置：

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```

内置 5 个只读 MCP 工具：
- `get_top_signals` — 按 13 个领域拉取高信号去重热点（含中文精译、核心影响与视角对比）
- `search_signals` — 中英同义词互通检索全站 550+ 实时事件（如搜 `英伟达` 自动覆盖 `NVIDIA / NVDA`）
- `get_market_and_risk_pulse` — 获取 9 大全球资产实时行情、风险温度计与跨领域共振
- `get_entity_timeline` — 回溯任意实体（英伟达 / 美联储 / 比特币 / OpenAI 等）近 7 天演进脉络
- `get_catalyst_calendar` — 获取近期重磅财经与科技催化日程

---

## 🏗️ 系统架构（全栈零服务器 Serverless）

```mermaid
flowchart LR
  A["104 个中英文一手源<br/>RSS + GitHub Trending + HF Papers + Yahoo 行情"] --> B["GitHub Actions (每 30 分钟)<br/>跨语种去重 · OpenCC · 增量精译 · 风险温度计"]
  B --> C["双人对话 MP3 (edge-tts)<br/>+ 1400×1400 播客封面"]
  B --> D["静态 PWA + SEO 引擎<br/>/daily/ · /weekly/ · /topic/ · RSS · Sitemap"]
  D --> E["Cloudflare Pages / GitHub Pages<br/>全球边缘分发"]
  E --> F["CF Worker: signal-brief-ai<br/>Workers AI + KV 24h 流式追问"]
  E --> G["CF Worker: signal-brief-subscribe<br/>D1 订阅库 + Resend 08:00 晨报"]
  E --> H["CF Worker: signal-brief-mcp<br/>公开只读 Remote MCP Server"]
  B --> I["多渠道即时推送<br/>Telegram 图文/MP3 · 飞书 · 企微"]
```

---

## 🚀 5 分钟免费自部署指南

### 1. 本地秒跑体验
```bash
git clone https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
pip install opencc-python-reimplemented edge-tts
python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o dist/full.html
python3 -m http.server 8000 -d dist
# 浏览器打开 http://localhost:8000
```

### 2. Fork 一键免费部署到 GitHub Pages / Cloudflare Pages
1. Fork 本仓库，在 `Settings → Pages` 将 Source 设为 **GitHub Actions**。
2. 按需在 `Settings → Secrets and variables → Actions` 配置：
   - `DEEPSEEK_API_KEY`（可选）：启用高质量中英增量精译、核心影响、多源视角对比与催化日程（不配也可零成本运行）
   - `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`（可选）：自动同步部署至 Cloudflare Pages
   - `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`（可选）：启用每 30 分钟多源突发快讯 + 每日 08:30 晨报图文与双人 MP3 语音推送
   - `FEISHU_WEBHOOK_URL` / `WECOM_WEBHOOK_URL`（可选）：飞书 / 企业微信晨报卡片推送
   - Variables：`SITE_BASE_URL`（绑定独立域名时一键替换全站链接）、`TELEGRAM_CHANNEL_URL`、`PODCAST_OWNER_EMAIL`
3. 手动触发一次 `Actions → Build & Deploy Signal Brief`，约 1 分钟即可上线！

### 3. 可选：部署 3 个 Cloudflare Workers（AI 追问 / 邮件订阅 / Remote MCP）
- `workers/ai_qa/` — 创建 KV Namespace 填入 `wrangler.toml` 后 `wrangler deploy`
- `workers/subscribe/` — 创建 D1 Database 执行 `schema.sql`，配置 `RESEND_API_KEY` secret 后 `wrangler deploy`
- `workers/mcp/` — 修改 `SITE_BASE_URL` 后直接 `wrangler deploy`

---

## 🤝 欢迎参与共建

欢迎提交 PR 补充优质中/英文垂直信源（编辑 `brief_runner/feeds.json`）、优化跨语种聚类规则或分享你的部署案例。如果这个项目帮你省下了每天刷信息的焦虑，欢迎点一颗 ⭐ **Star**！

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
