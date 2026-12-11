<div align="center">

# 信号早报 · Signal Brief

**零服务器成本、每 30 分钟实时更新的全球 116 源跨语种 AI 财经科技终端、全周期对比行情面板与双人播客**

*Yahoo Finance × Financial Times × Ground News × Semafor：免登录开箱即用，3 分钟晨读全球要闻、查任意美/港/A股 8 周期走势与技术面，并一键接入 Claude / Cursor 的 7 工具公开 Remote MCP*

[![Live Demo](https://img.shields.io/badge/在线体验_中文版-signal--brief--e8i.pages.dev-0F4C81?style=for-the-badge)](https://signal-brief-e8i.pages.dev/)
[![English UI](https://img.shields.io/badge/Live_Demo-English_UI-1D4ED8?style=for-the-badge)](https://signal-brief-e8i.pages.dev/?lang=en)
[![Use this template](https://img.shields.io/badge/3_分钟自建-Use_This_Template-16A34A?style=for-the-badge)](https://github.com/ChengTang1205/signal-brief/generate)
[![Remote MCP](https://img.shields.io/badge/Remote_MCP-免费直连_7_工具-7C3AED?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![MCP Registry](https://img.shields.io/badge/Official_MCP_Registry-已收录-111827?style=for-the-badge)](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.ChengTang1205/signal-brief)
[![Apple Podcasts](https://img.shields.io/badge/Apple_Podcasts-官方已上架-9333EA?style=for-the-badge)](https://podcasts.apple.com/hk/podcast/id6845326834)
[![License: MIT](https://img.shields.io/badge/License-MIT-B45309?style=for-the-badge)](./LICENSE)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-chengtang1205-signal-brief-e910ef23/badge.svg)](https://www.tensorblock.co/mcp/servers/github-chengtang1205-signal-brief-e910ef23)
[![Signal Brief MCP connector](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief)

[简体中文](./README.md) · [English](./README_EN.md) · [45 标的百科](https://signal-brief-e8i.pages.dev/asset/) · [30 热议实体](https://signal-brief-e8i.pages.dev/entity/) · [永久日刊归档](https://signal-brief-e8i.pages.dev/daily/index.html) · [架构博客](https://signal-brief-e8i.pages.dev/blog/) · [实时 SVG 挂件](https://signal-brief-e8i.pages.dev/widgets/) · [llms.txt](https://signal-brief-e8i.pages.dev/llms.txt)

<br />

[![Signal Brief Live Global Markets & AI Pulse](https://signal-brief-e8i.pages.dev/widgets/pulse.svg)](https://signal-brief-e8i.pages.dev/)

<sub>↑ 每 30 分钟自动刷新的实时行情与早报 SVG 挂件 — <a href="https://signal-brief-e8i.pages.dev/widgets/">1 行 Markdown 免费嵌入你的 GitHub 主页 / 博客 / Obsidian</a></sub>

<br />

<img src="./docs/screenshots/desktop-flagship.png" alt="信号早报桌面端旗舰界面：跨语种验证条、Semafor 双栏影响视角与 45 全球实时行情" width="900" />

</div>

---

## 界面实拍

<table>
  <tr>
    <td width="76%" valign="top">
      <img src="./docs/screenshots/asset-intelligence-drawer.png" alt="标的侧滑情报抽屉：8 周期交互走势、个股 vs 大盘叠加对比、MA20 均线与 52 周分位" />
      <p align="center"><sub><strong>标的侧滑情报抽屉</strong>：点击任意标的即看 <code>1M–全部(MAX)</code> 走势、个股 vs 大盘叠加对比（Alpha）、<code>MA20/50/200</code>、<code>RSI/MACD</code>、AI 涨跌归因与相关新闻</sub></p>
    </td>
    <td width="24%" valign="top" align="center">
      <img src="./docs/screenshots/mobile-reading.png" alt="移动端阅读体验：跨语种覆盖条、核心影响与多源视角" width="165" />
      <p align="center"><sub><strong>移动端零溢出适配</strong>：单手晨读与双人通勤播客</sub></p>
    </td>
  </tr>
</table>

---

## 为什么做「信号早报」？

大多数新闻聚合与看盘工具存在四个痛点：
1. **信息噪音重**：同一件大事被十几家媒体重复搬运，充斥软文与标题党；
2. **中/外媒视角割裂**：WSJ / CNBC / BBC / Hacker News / GitHub 与中文媒体的关注点存在数小时时差和叙事偏差；
3. **新闻与行情脱节**：看到突发消息想顺手看标的走势、技术面或持仓影响，要在新闻站、看盘软件和 AI 对话框之间来回切 4 个窗口；
4. **自托管门槛高**：动辄要维护 VPS 服务器或手工整理上百个 RSS 订阅源。

**信号早报（Signal Brief）**用纯 Serverless 架构（GitHub Actions + Cloudflare Pages / 4 个 Workers / D1 / KV / Workers AI）彻底零服务器运维，做到 **免登录、打开即读、每 30 分钟自动编校、3 分钟看懂全球新闻与市场**。

---

## 核心特性一览

| 模块 | 能力亮点 |
| :--- | :--- |
| **116 源 × 13 大板块（含顶级深度长文池）** | 覆盖金融宏观、AI 科技、新能源智驾、开发安全（含 **GitHub Trending** & **HuggingFace Daily Papers**）、创投出海等 13 板块；精选接入 **SemiAnalysis、Stratechery、Simon Willison、Ahead of AI、Import AI、One Useful Thing、Benedict Evans、Pragmatic Engineer、Cloudflare Blog、Martin Fowler、Marginal Revolution、阮一峰的网络日志** 等 12 个顶级长文博客（7 天保鲜），支持一键 **`仅深度长文`** 筛选 |
| **跨语种去重 × Ground News × Semafor** | 毫秒级本地语义 + 实体锚点聚类，压缩 ~50% 重复噪音并拦截软文；可视化 **「外媒 vs 中文源」跨语种覆盖条**，对前 30 条多源热点自动生成 Semafor 式 **「核心影响 ｜ 多源视角」** 结构化双栏 |
| **45 核心标的 × 60 秒实时行情 & 全市场热力一览** | 覆盖全球股指（9）、AI 科技（10）、中港龙头（腾讯/阿里/小米/美团/比亚迪/中芯/茅台/宁德）、利率恐慌（美债 3M–30Y / VIX / DXY）、大宗外汇（8）与加密（4）；内置 **美债 10Y-3M 利差、VIX、加密情绪**、日内分时 Sparkline 与 **「全市场热力一览 & 领涨/领跌 Top 4」**，60 秒边缘自动跳价 |
| **标的侧滑情报抽屉（8 周期 + 归一化对比 + 技术面）** | 点击任意标的 0ms 滑出：**`1M / 3M / 6M / YTD / 1Y / 3Y / 5Y / 全部(MAX)`** 交互式走势图，支持 **Compare Mode 归一化收益对比叠加**（如 `英伟达 vs 标普500`、`腾讯 vs 恒生指数`，实时计算超额收益 Alpha）、**52 周位置条**、**`MA20/50/200` / `RSI(14)` / `MACD` / `20 日波动率`**、**一键 AI 归因**、TradingView / Yahoo 财报直达与关联新闻 |
| **全球任意股票搜索 + 自选 AI 简报** | 在行情卡片内直接中英文搜索全球任意美/港/A 股、ETF、指数或加密资产（支持 6 位 A 股与 4 位港股代码自动补全），一键收入 **「自选」** 并 60 秒自动刷新；提供 **「一键生成自选今日 AI 简报」**，将持仓涨跌与当日相关快讯合并成 3 段式个人盘前/盘后简报 |
| **旗舰报刊门户 UI（去 AI 模板感）** | 融合 Yahoo Finance / Bloomberg 骨架与 FT 极细分割线克制审美：实景新闻封面图、Axios 今日 5 大必读条、Particle 三标签精读抽屉；右上角「设置」集成 **纯白/暖纸/暗夜三主题、黑体/宋体、国际绿涨红跌 / A 股红涨绿跌、双语显示** 及 **免登录跨设备同步码（`SB1-...`）** |
| **站内流式 AI 追问 & 双人播客 MP3** | 单篇追问 + AI 总编全局对话（Cloudflare Workers AI + 24h KV 边缘共享缓存）；每日自动合成「女主播晓晴 × 男分析师林远」双人对话 MP3 并输出合规 `podcast.xml`（含 1400×1400 封面，可直投小宇宙 / Apple Podcasts） |
| **自选关注、分享海报与完整分发** | 免登录「我的关注」关键词与 `!屏蔽词` 过滤；`?event=<id>` 单条直达深链；一键存入 **Obsidian**；纯前端 Canvas 生成 1080px 报刊风 PNG 分享卡片；Cloudflare D1 + Resend 08:00 邮件晨报、Telegram 突发/早报推送、RSS 与 `/daily/` `/weekly/` `/topic/` SEO 归档 |

---

## 3 分钟白嫖属于你的 $0 早报机器人（飞书 / 企微 / Telegram / 双人播客）

不想只看默认版本，想把 **116 源改成你自己的行业 RSS + 每天 08:30 自动推到你的飞书/企微/Telegram 群 + 自动合成双人语音播客**？全程零服务器费用：

1. 点击顶部绿色按钮 **[Use this template（一键生成你的仓库）](https://github.com/ChengTang1205/signal-brief/generate)**，在 `Settings → Pages` 将 Source 设为 **GitHub Actions**。
2. 编辑 `brief_runner/feeds.json` 增删你关注的媒体或博客（不改也能直接跑）。
3. 在 `Settings → Secrets → Actions` 按需填入任意一个推送目标即可每天自动送达：
   - 飞书群：`FEISHU_WEBHOOK_URL` ｜ 企业微信群：`WECOM_WEBHOOK_URL` ｜ Telegram 图文 + MP3：`TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`

### 可直接分享的交互对比工具链接
- AI 芯片三巨头 1 年收益对比：[NVDA vs TSM vs AVGO ↗](https://signal-brief-e8i.pages.dev/?compare=NVDA,TSM,AVGO&range=1Y)
- 中概三杰 1 年收益对比：[腾讯 vs 阿里 vs 拼多多 ↗](https://signal-brief-e8i.pages.dev/?compare=0700.HK,9988.HK,PDD&range=1Y)
- 避险资产对比：[COMEX 黄金 vs 比特币 vs 标普500 ↗](https://signal-brief-e8i.pages.dev/?compare=GC=F,BTC-USD,^GSPC&range=1Y)

---

## 1 行接入你的 AI 助手（Remote MCP / Agent Skill / 本地 Stdio）

### 方式 A：Agent Skill 一行安装（Claude Code / Cursor / Codex / Antigravity）
```bash
npx skills add ChengTang1205/signal-brief
```

### 方式 B：Remote MCP 免 Key 直连（Claude Desktop / Cursor / Windsurf / Cherry Studio）
无需安装任何依赖、无需 API Key，直接复制配置即可获得实时 **116 源全球新闻 + 45 核心资产行情 + 全球任意股票技术指标（MA/RSI/MACD/52W/YTD）**：

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```

### 方式 C：本地零依赖 Stdio MCP / Docker 运行
```bash
# 零 npm 依赖直接运行本地 stdio MCP 桥接
npx -y github:ChengTang1205/signal-brief

# 或通过 Docker 容器运行
docker build -t signal-brief-mcp https://github.com/ChengTang1205/signal-brief.git
docker run -i --rm signal-brief-mcp
```

---

## 极客效率集成（Raycast & Obsidian）

零依赖开箱即用，详见 [`integrations/README.md`](./integrations/README.md)：
- **Raycast Script Command**（`integrations/raycast/signal-brief.sh`）：Mac 上输入 `sb NVDA` 或 `sb 0700.HK`，毫秒弹出实时价、52 周分位、MA20/50/200、RSI(14)、MACD 与当日匹配新闻。
- **Obsidian 每日笔记自动同步**（`integrations/obsidian/sync_daily_brief.py`）：1 行命令把今日早报摘要、核心行情与 Top 15 要闻写入你的 Obsidian Vault。

内置 **7 个只读 MCP 工具**（通过 Cloudflare Workers Service Binding 零延迟直连行情引擎）：
- `get_top_signals` — 按 13 个领域拉取高信号去重热点（含中文精译、核心影响与多源视角对比）
- `search_signals` — 中英同义词互通检索全站 550+ 实时事件（如搜 `英伟达` 自动覆盖 `NVIDIA / NVDA`）
- `get_market_and_risk_pulse` — 获取 **45 个全球核心资产实时行情**、美债 10Y-3M 利差、VIX、加密情绪与风控温度计
- `search_market_ticker` — 中英文检索全球任意美/港/A 股、ETF、指数或加密标的（如 `拼多多`、`AMD`、`601318`、`9992.HK`）
- `get_asset_technicals` — 获取任意标的实时报价、52 周分位、YTD/1Y 收益、`MA20/50/200`、`RSI(14)`、`MACD`、波动率及今日关联新闻
- `get_entity_timeline` — 回溯任意实体（英伟达 / 美联储 / 比特币 / OpenAI 等）近 7 天演进脉络
- `get_catalyst_calendar` — 获取近期重磅财经与科技催化日程

---

## 系统架构（全栈零服务器 Serverless）

```mermaid
flowchart LR
  A["116 个中英文一手源<br/>RSS + 深度长文 + GitHub + HF Papers"] --> B["GitHub Actions (每 30 分钟)<br/>跨语种去重 · OpenCC · 增量精译 · 多期播客归档"]
  B --> C["双人对话 MP3 (edge-tts)<br/>+ 1400×1400 播客封面"]
  B --> D["静态 PWA + SEO 引擎<br/>/daily/ · /weekly/ · /topic/ · RSS · Sitemap"]
  D --> E["Cloudflare Pages / GitHub Pages<br/>全球边缘分发"]
  E --> F["CF Worker: signal-brief-ai<br/>Workers AI + KV 24h 流式追问 & 自选简报"]
  E --> Q["CF Worker: signal-brief-quotes<br/>60s 实时行情 · 全球搜股 · 3Y/5Y/MAX 历史 · 技术指标"]
  E --> G["CF Worker: signal-brief-subscribe<br/>D1 订阅库 + Resend 08:00 晨报"]
  Q -. "Service Binding" .-> H["CF Worker: signal-brief-mcp<br/>公开只读 7 工具 Remote MCP Server"]
  E --> H
  B --> I["多渠道即时推送<br/>Telegram 图文/MP3 · 飞书 · 企微"]
```

---

## 5 分钟免费自部署指南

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
   - 自托管播客时，将 `SITE_BASE_URL` 设为自己的公开站点地址。首次发布时留空 `PODCAST_ARCHIVE_ORIGIN`。第一期上线后，可将这个 Actions 变量设为自己站点上 `podcast.xml` 所在目录的完整网址，让构建在缓存丢失时从已发布站点恢复往期音频。
   - 如果通过镜像提供音频，可将 `PODCAST_MEDIA_BASE_URL` 设为该站点的部署根地址（可含子路径）。镜像应提供同一份 `data/archive/podcast/` 目录，并对 MP3 字节范围请求返回 HTTP 206。节目主页和 RSS 仍使用 `SITE_BASE_URL`。
3. 手动触发一次 `Actions → Build & Deploy Signal Brief`，约 1 分钟即可上线！

香港时间每天 08:00 起，首个成功合成的版本成为当日播客。RSS 中每期的音频地址、标题和提要随该期保存，之后的网页刷新会继续更新文字新闻。`data/daily_brief.mp3` 始终指向最近一期录音。

### 3. 可选：一键部署 4 个 Cloudflare Workers（零成本 Free Plan 即可运行）
- `workers/quotes/` — 60 秒实时 45 标的报价、全球搜股 `/search`、1Y 技术指标 `/detail` 与 `3Y/5Y/MAX` 历史 `/history`（零外部密钥） [![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/ChengTang1205/signal-brief/tree/main/workers/quotes)
- `workers/mcp/` — 公开只读 7 工具 Remote MCP Server [![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/ChengTang1205/signal-brief/tree/main/workers/mcp)
- `workers/ai_qa/` — 创建 KV Namespace 填入 `wrangler.toml` 后 `wrangler deploy`
- `workers/subscribe/` — 创建 D1 Database 执行 `schema.sql`，配置 `RESEND_API_KEY` / `STATS_ADMIN_KEY` secret 后 `wrangler deploy`

---

## 欢迎参与共建

欢迎提交 PR 补充优质中/英文垂直信源（编辑 `brief_runner/feeds.json`）、优化跨语种聚类规则或分享你的部署案例。如果这个项目帮你省下了每天刷信息的焦虑，欢迎点一颗 **Star**！

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
