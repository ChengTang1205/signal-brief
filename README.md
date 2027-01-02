# 信号早报 · Signal Brief

**简体中文** · [English README](./README_EN.md) · [Compare Chinese and English news live](https://signal-brief-e8i.pages.dev/en/live/?utm_source=github_readme) · [MIT](./LICENSE)

**同一条新闻，中文标题写 14.6%，英文标题写 5.9%。它们说的是同一段时间吗？**

信号早报用 Python 将中英文 RSS 报道按事件分组。你可以对照标题、核对原文，也可以用自己的信源发布早报。

- **阅读**　[对照这两篇挖矿难度报道](https://signal-brief-e8i.pages.dev/stories/2026-12-29/ev_art_7daffca852da/?utm_source=github_readme) · [读今天的早报](https://signal-brief-e8i.pages.dev/?utm_source=github_readme)
- **试用**　[用 Python 复现 14 份营收公告分 14 组、7 篇并购报道合为 1 组](#用-python-复现) · [粘贴自己的标题](https://signal-brief-e8i.pages.dev/lab/play/?mode=own&utm_source=github_readme)
- **自建**　[三步发布网站和 RSS](#发布第一份早报) · [仅在本机预览](#1-本地体验)

## 发布第一份早报

GitHub 免费账号即可。仓库和网站都会公开。GitHub Actions 自动安装翻译依赖，无需配置 Cloudflare、邮件服务或模型密钥。

1. [从模板创建仓库](https://github.com/ChengTang1205/signal-brief/generate)，选择 **Public**，例如取名 `my-brief`。
   - **默认早报**　直接进入第 2 步。
   - **定制早报**　[打开 AI 与开发模板](https://signal-brief-e8i.pages.dev/builder/?preset=ai&utm_source=github_readme)，选择信源和关键词，点击「预览我的早报首页」。下载 `feeds.json`，替换新仓库中的 `brief_runner/feeds.json` 并提交到默认分支。请勿写入私人链接、敏感关键词或密钥。
2. 在新仓库打开 **Settings → Pages**，将 **Build and deployment → Source** 设为 **GitHub Actions**。模板已包含工作流。
3. 打开 **Actions → Build & Deploy Signal Brief → Run workflow**，选择默认分支并运行。成功后打开 `deploy` 给出的网址。

在站点地址末尾加上 `rss.xml` 即可订阅。项目站点要保留仓库名，例如 `https://YOUR-ACCOUNT.github.io/my-brief/rss.xml`。[更换信源或排查部署](#发布后按需定制)

**如何确认上线**　打开这次运行的 Summary。看到 **Verified publication** 后，点击首页和 RSS 链接检查内容。**Build only** 表示本次只构建文件，请按摘要里的链接检查 Pages 设置，再重新运行。使用 Cloudflare 单独发布时，配置好两项 Pages 密钥，并把 `SITE_BASE_URL` 设为公开站点地址。

若英文标题缺失超限，工作流会保留上一版。摘要中 `events[数字]` 表示本期新闻在 `data/latest.json` 中从零开始的位置。先看 `model-unavailable` 对应的本地模型安装日志。遇到 `fact-or-quality-check`，请核对原题中的金额、比例与译文。对能核对主体、动作和金额的简短主标题，系统会在本机额外尝试一次，无需申请新的模型密钥。

## 看去重效果

在专题来源列表下方选择「用这两条原题试试分组」，可以把两条公开原题带进实验室。先运行，再改一个地名或公司名重跑。浏览器只比较原题文字，跨语言报道可能被分开。

[用本期新闻实测](https://signal-brief-e8i.pages.dev/lab/play/?sample=edition&utm_source=github_readme_demo_zh)会从两组新闻各取两家媒体的原始标题，交错排列，展示浏览器和 Python 分组行号。点击「保存当期四条标题」和「下载配套引擎」，在同一目录运行 `python3 signal-brief-dedup.zip --file headlines.txt` 即可离线复算。样本随早报更新，报道不足时仍可用下面的归档案例。

[体验去重 · 6 条标题分 2 组](https://signal-brief-e8i.pages.dev/lab/play/?sample=quick&utm_source=github_readme_demo_zh)。第 1、3、5 条讲 Nano Banana 3，第 2、4、6 条讲 Gemini Minis。[粘贴自己的标题](https://signal-brief-e8i.pages.dev/lab/play/?mode=own&utm_source=github_readme)时，分组在浏览器内完成。也可以[用 Python 复现归档样例](#用-python-复现)。

[<img src="./docs/media/dedup-zh.gif" width="720" alt="两组归档样本回放。14 家公司的营收公告分为 14 组，同一笔并购的 7 篇报道归为 1 组。" />](https://signal-brief-e8i.pages.dev/lab/play/?sample=revenue&utm_source=github_readme)

原始归档曾把 14 家公司的公告误合并。用 Python 重新分组后，[14 份公告各自独立](https://signal-brief-e8i.pages.dev/lab/dedup/revenue/?utm_source=github_readme)，[7 篇并购报道仍在一起](https://signal-brief-e8i.pages.dev/lab/dedup/merger/?utm_source=github_readme)。这两组固定样本展示了规则如何处理相似标题。

[查看 8 组财报分组测试](docs/audits/financial-headlines.md) · [关注频道和关键词](https://signal-brief-e8i.pages.dev/?cat=following&utm_source=github_readme)

在精读面板点「追踪此事件」，首页会优先提示该事件新增的报道。也可在对读专题页直接追踪或取消。在「我的早报」可回看已保存的专题。报道拆组或无法确认对应关系时，只保留原专题链接。关注频道、关键词和自选行情后，首页优先列出至多五条相关新闻。阅读进度和偏好保存在本机。邮件目前仅开放候补登记，可通过日历、RSS 或播客追更。

## 用 Python 复现

准备好 Git 和 Python 3.10+，运行下面三行就能验证四组样本。无需安装依赖或申请 API 密钥。

```sh
git clone --depth 1 https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
python3 -m examples.verify_groups
```

在输出中看 `Revenue` 和 `Merger` 两行，分别是 14 条分 14 组、7 条分 1 组。最后一行还列出了一条需要人工复核的标题。

[Python 接口和命令行](docs/dedup-python.md) · [分组源码](./brief_runner/news_dedup_engine.py) · [回归测试](./tests/test_news_dedup_engine.py) · [反馈误分](https://github.com/ChengTang1205/signal-brief/issues/new?template=dedup.yml)

想留着这些案例和自建模板，可以给仓库点个 **Star**。

## 阅读或定制早报

**[读今天的早报](https://signal-brief-e8i.pages.dev/?utm_source=github_readme)** · [对照各家报道](https://signal-brief-e8i.pages.dev/stories/?utm_source=github_readme) · [自建早报 · 下载信源配置](https://signal-brief-e8i.pages.dev/builder/?utm_source=github_readme) · [看行情与金融工具](https://signal-brief-e8i.pages.dev/tools/?utm_source=github_readme)

[订阅每日一条对读 RSS](https://signal-brief-e8i.pages.dev/stories/daily.xml) · [开源介绍](https://signal-brief-e8i.pages.dev/open-source/?utm_source=github_readme) · [AI 论文早报](https://signal-brief-e8i.pages.dev/guides/research/?utm_source=github_readme) · [GitHub Actions 自建教程](https://signal-brief-e8i.pages.dev/guides/actions/?utm_source=github_readme)

### 给自己的新闻分组

[在浏览器里粘贴 2–100 条标题](https://signal-brief-e8i.pages.dev/lab/play/?utm_source=github_readme)，每行一条。标题留在本机，分组结果可下载。浏览器使用轻量规则，结果可能与 Python 版本不同。

**[安装独立 Python 包](docs/dedup-python.md)** · Python 3.10+，运行时只用标准库。准备一个 UTF-8 文件，每行一条标题。

```sh
python -m pip install https://github.com/ChengTang1205/signal-brief/releases/download/v1.5.0/signal_brief_dedup-0.1.2-py3-none-any.whl
signal-brief-dedup headlines.txt
```

<details>
<summary>免安装示例包与更多分组案例</summary>

[下载 Python 示例包](https://signal-brief-e8i.pages.dev/lab/dedup/signal-brief-dedup.zip)，在下载目录直接运行。需要 Python 3.10+，只用标准库，无需 API 密钥。

```bash
python3 signal-brief-dedup.zip --example revenue
python3 signal-brief-dedup.zip --example merger
```

[分组规则](https://signal-brief-e8i.pages.dev/guides/dedup/?utm_source=github_readme) · [两款产品与一篇实测](https://signal-brief-e8i.pages.dev/lab/dedup/models/?utm_source=github_readme) · [价格突破快讯](https://signal-brief-e8i.pages.dev/lab/dedup/markets/?utm_source=github_readme) · [英文交互导览](https://signal-brief-e8i.pages.dev/en/tour/?utm_source=github_readme)

[固定样本审计](./docs/audits/2026-12-dedup.md)对比了 91 对营收标题，误合并从 56 对降到 0 对。[查看回归测试](./tests/test_news_dedup_engine.py)。

</details>

### 这两条新闻，该合并吗？

[试做四道编辑题](https://signal-brief-e8i.pages.dev/lab/quiz/?utm_source=github_readme) · [Take the quiz in English](https://signal-brief-e8i.pages.dev/en/lab/quiz/?utm_source=github_readme)

同一家公司发布产品和媒体上手实测，应该放在一起吗？先做决定，再查看原始报道和 Python 分组结果。

### 用 n8n 接收早报

**[下载三个 n8n 工作流](https://signal-brief-e8i.pages.dev/n8n/?utm_source=github_readme)** · [配置说明和 JSON](integrations/n8n/) · [English setup](https://signal-brief-e8i.pages.dev/en/n8n/?utm_source=github_readme)

想收到每天早上的 AI 新闻、自选股动态或 arXiv 论文摘要？导入后先预览，再配置自己的 Telegram 机器人。三个工作流均默认停用。

**[v1.5.0](https://github.com/ChengTang1205/signal-brief/releases/tag/v1.5.0)** · 公开站配置了 **120 个信源，覆盖 13 个频道**，默认每 30 分钟调度一次。[对比英伟达、台积电和博通](https://signal-brief-e8i.pages.dev/compare/nvda-vs-tsm-vs-avgo/?range=1Y&utm_source=github_readme) · [预览 AI 论文早报](https://signal-brief-e8i.pages.dev/builder/?preset=research&utm_source=github_readme) · [英文版入口](https://signal-brief-e8i.pages.dev/en/?utm_source=github_readme) · [收听 Apple 播客](https://podcasts.apple.com/hk/podcast/id6845326834)

### 发布后按需定制

- **换信源**。用[配置器](https://signal-brief-e8i.pages.dev/builder/?utm_source=github_readme)下载配置，替换自己仓库里的 `brief_runner/feeds.json`，提交到默认分支。公开仓库里的文件人人可见，请勿写入私人订阅地址或密钥。
- **检查发布**。如果 `build` 成功但 `deploy` 被跳过，检查 [第 2 步](#发布第一份早报)的 Pages 来源，再手动运行一次。[查看详细步骤与排查方法](https://signal-brief-e8i.pages.dev/guides/actions/?utm_source=github_readme)
- **添加推送或 AI 摘要**。手动运行会发布网页，只在日志中预览消息。定时任务默认每 30 分钟调度一次，配置推送渠道后才会发送消息。[查看可选服务与推送配置](#部署与推送配置)

多源专题提供中英文独立链接和原始报道。20 组金融对比按共同交易日展示收盘价变化、最大回撤和数据日期，缺失时标明不可用。本地构建可设置 `SIGNAL_COMPARE_SNAPSHOTS=1` 生成行情快照。模板链接不包含私人信源或关键词。

<img src="./docs/screenshots/desktop-flagship.png" alt="信号早报桌面端旗舰界面：跨语种验证条、Semafor 双栏影响视角与 45 全球实时行情" width="900" />

## 界面实拍

<table>
  <tr>
    <td width="76%" valign="top">
      <img src="./docs/screenshots/asset-intelligence-drawer.png" alt="标的侧滑情报抽屉：8 周期交互走势、个股 vs 大盘叠加对比、MA20 均线与 52 周分位" />
      <p align="center"><sub><strong>标的侧滑情报抽屉</strong>：点击任意标的即看 <code>1M–全部(MAX)</code> 走势、个股与大盘区间收益对比、<code>MA20/50/200</code>、<code>RSI/MACD</code>、AI 涨跌归因与相关新闻</sub></p>
    </td>
    <td width="24%" valign="top" align="center">
      <img src="./docs/screenshots/mobile-reading.png" alt="移动端阅读体验：跨语种覆盖条、核心影响与多源视角" width="165" />
      <p align="center"><sub><strong>移动端零溢出适配</strong>：单手晨读与双人通勤播客</sub></p>
    </td>
  </tr>
</table>

---

## 核心特性一览

| 模块 | 能力亮点 |
| :--- | :--- |
| **120 源 × 13 大板块（含 NBA 与顶级深度长文池）** | 覆盖金融宏观、AI 科技、新能源智驾、开发安全（含 **GitHub Trending** & **HuggingFace Daily Papers**）、体育（含 **NBA 中文与外网 4 大专项源**）、创投出海等 13 板块；精选接入 **SemiAnalysis、Stratechery、Simon Willison、Ahead of AI、Import AI、One Useful Thing、Benedict Evans、Pragmatic Engineer、Cloudflare Blog、Martin Fowler、Marginal Revolution、阮一峰的网络日志** 等深度长文博客（7 天保鲜），支持一键 **`仅深度长文`** 筛选 |
| **跨语种去重 × Ground News × Semafor** | 本地语义与实体锚点聚类，合并重复报道并过滤广告；可视化 **「外媒 vs 中文源」跨语种覆盖条**，对前 30 条多源热点自动生成 Semafor 式 **「核心影响 ｜ 多源视角」** 结构化双栏 |
| **45 核心标的 × 60 秒刷新行情 & 全市场热力一览** | 覆盖全球股指（9）、AI 科技（10）、中港龙头（腾讯/阿里/小米/美团/比亚迪/中芯/茅台/宁德）、利率恐慌（美债 3M–30Y / VIX / DXY）、大宗外汇（8）与加密（4）；内置 **美债 10Y-3M 利差、VIX、加密情绪**、日内分时 Sparkline 与 **「全市场热力一览 & 领涨/领跌 Top 4」**，页面在前台时每 60 秒尝试刷新，报价时间取决于数据源 |
| **标的侧滑情报抽屉（8 周期 + 归一化对比 + 技术面）** | 点击标的展开：**`1M / 3M / 6M / YTD / 1Y / 3Y / 5Y / 全部(MAX)`** 交互式走势图，支持 **Compare Mode 归一化收益对比叠加**（如 `英伟达 vs 标普500`、`腾讯 vs 恒生指数`，对比区间收益差）、**52 周位置条**、**`MA20/50/200` / `RSI(14)` / `MACD` / `20 日波动率`**、**一键 AI 归因**、TradingView / Yahoo 财报直达与关联新闻 |
| **全球任意股票搜索 + 自选 AI 简报** | 在行情卡片内直接中英文搜索全球任意美/港/A 股、ETF、指数或加密资产（支持 6 位 A 股与 4 位港股代码自动补全），一键收入 **「自选」** 并 60 秒自动刷新；提供 **「一键生成自选今日 AI 简报」**，将持仓涨跌与当日相关快讯合并成 3 段式个人盘前/盘后简报 |
| **旗舰报刊门户 UI（去 AI 模板感）** | 融合 Yahoo Finance / Bloomberg 骨架与 FT 极细分割线克制审美：实景新闻封面图、Axios 今日 5 大必读条、Particle 三标签精读抽屉；右上角「设置」集成 **纯白/暖纸/暗夜三主题、黑体/宋体、国际绿涨红跌 / A 股红涨绿跌、双语显示** 及 **免登录跨设备同步码（`SB1-...`）** |
| **站内流式 AI 追问 & 双人播客 MP3** | 单篇追问 + AI 总编全局对话（Cloudflare Workers AI + 24h KV 边缘共享缓存）；每日自动合成「女主播晓晴 × 男分析师林远」双人对话 MP3 并输出合规 `podcast.xml`（含 1400×1400 封面，可直投小宇宙 / Apple Podcasts） |
| **自选关注、零账号留存与完整分发** | 免登录「我的关注」关键词与 `!屏蔽词` 过滤；支持一键 **「固定到桌面 (PWA)」** 与下载 **「08:30 每日日历提醒 (.ics)」**；`?event=<id>` 单条直达深链；一键存入 **Obsidian**；纯前端 Canvas 生成 1080px 报刊风 PNG 分享卡片；独立 Git 归档分支永久保留每日归档、20 组 `/compare/` 收益对比页与定投/复利计算器、Telegram 突发/早报推送与 13 频道 RSS |

---

### 可直接分享的 20 组热门标的对比页与金融工具
- AI 芯片对比：[NVDA vs AMD ↗](https://signal-brief-e8i.pages.dev/compare/nvda-vs-amd/?utm_source=github_readme) · [NVDA vs TSM vs AVGO ↗](https://signal-brief-e8i.pages.dev/compare/nvda-vs-tsm-vs-avgo/?utm_source=github_readme) · [TSM vs ASML ↗](https://signal-brief-e8i.pages.dev/compare/tsm-vs-asml/?utm_source=github_readme)
- 美股 ETF 与科技巨头：[SPY vs QQQ ↗](https://signal-brief-e8i.pages.dev/compare/spy-vs-qqq/?utm_source=github_readme) · [QQQ vs VOO ↗](https://signal-brief-e8i.pages.dev/compare/qqq-vs-voo/?utm_source=github_readme) · [AAPL vs MSFT ↗](https://signal-brief-e8i.pages.dev/compare/aapl-vs-msft/?utm_source=github_readme) · [TSLA vs 比亚迪 ↗](https://signal-brief-e8i.pages.dev/compare/tsla-vs-byd/?utm_source=github_readme)
- 中港 A 股与大类资产：[腾讯 vs 阿里 ↗](https://signal-brief-e8i.pages.dev/compare/0700-hk-vs-9988-hk/?utm_source=github_readme) · [茅台 vs 宁德时代 ↗](https://signal-brief-e8i.pages.dev/compare/600519-ss-vs-300750-sz/?utm_source=github_readme) · [比特币 vs 黄金 ↗](https://signal-brief-e8i.pages.dev/compare/btc-vs-gold/?utm_source=github_readme) · [标普500 vs 恒生指数 ↗](https://signal-brief-e8i.pages.dev/compare/gspc-vs-hsi/?utm_source=github_readme)
- [浏览全部 20 组对比页 + 复利/定投计算器 ↗](https://signal-brief-e8i.pages.dev/tools/?utm_source=github_readme)

---

## 1 行接入你的 AI 助手（Remote MCP / Agent Skill / 本地 Stdio）

### 方式 A：Agent Skill 一行安装（Claude Code / Cursor / Codex / Antigravity）
```bash
npx skills add ChengTang1205/signal-brief
```

### 方式 B：Remote MCP 免 Key 直连（Claude Desktop / Cursor / Windsurf / Cherry Studio）
无需安装任何依赖、无需 API Key，直接复制配置即可获得实时 **120 源全球新闻 + 45 核心资产行情 + 全球任意股票技术指标（MA/RSI/MACD/52W/YTD）**：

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
- **Raycast Script Command**（`integrations/raycast/signal-brief.sh`）：Mac 上输入 `sb NVDA` 或 `sb 0700.HK`，查看价格、52 周分位、MA20/50/200、RSI(14)、MACD 与当日匹配新闻。
- **Obsidian 每日笔记自动同步**（`integrations/obsidian/sync_daily_brief.py`）：1 行命令把今日早报摘要、核心行情与 Top 15 要闻写入你的 Obsidian Vault。

内置 **7 个只读 MCP 工具**（通过 Cloudflare Workers Service Binding 访问行情引擎）：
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
  A["120 个中英文一手源<br/>RSS + 深度长文 + NBA + GitHub + HF Papers"] --> B["GitHub Actions (每 30 分钟)<br/>跨语种去重 · 免费 Gemini · 增量精译 · 多期播客归档"]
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

## 部署与推送配置

### 1. 本地体验

本地预览可以跳过创建 GitHub 仓库和发布网站的步骤。准备好 Git、Python 3.12 和 `curl`，在 macOS 或 Linux 终端运行以下命令。抓取信源需要联网。

```bash
git clone https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install opencc-python-reimplemented
SITE_BASE_URL=http://127.0.0.1:8000 python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o brief_today.html
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

打开 [本地首页](http://127.0.0.1:8000/) 或 [本地 RSS](http://127.0.0.1:8000/rss.xml)。`--no-translate` 保留原文。按 `Ctrl+C` 停止预览。

这套命令跳过了可选的播客依赖。看到 `No module named 'edge_tts'` 时，网页和 RSS 仍可使用。若需要播客，可另装 `edge-tts`，合成时会把播客文稿发送给在线语音服务。

**启用中英翻译**时，先停止预览，再在同一终端运行以下命令。两项空值仅在本次构建时忽略已有的模型密钥。首次运行会通过 `curl` 下载并缓存模型。英译中模型不可用时会尝试在线翻译。请对照原文核实专名和数字。

```bash
python3 -m pip install ctranslate2 sentencepiece
GEMINI_API_KEY='' DEEPSEEK_API_KEY='' SITE_BASE_URL=http://127.0.0.1:8000 \
  python3 brief_runner/daily_brief.py --no-seen --app-dir dist -o brief_today.html
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

### 2. GitHub Pages 与 Cloudflare Pages

1. 按[发布第一份早报](#发布第一份早报)启用 GitHub Pages。只使用网页、RSS 和基础翻译时，下面的设置全部可以留空。
2. 如需扩展功能，在 `Settings → Secrets and variables → Actions` 按需配置。密钥放入 **Secrets**，公开设置放入 **Variables**。
   - `GEMINI_API_KEY`（可选）用于 AI 摘要、精译和多源视角对比。可在 [Google AI Studio](https://aistudio.google.com/apikey) 申请。使用前请核对自己的额度。可用变量 `GEMINI_MODEL` 更换默认模型 `gemini-3.5-flash-lite`。
   - `DEEPSEEK_API_KEY`（可选）：作为备选 OpenAI 兼容模型（未配置 `GEMINI_API_KEY` 时生效，可留空）
   - `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`（可选）用于 Cloudflare Pages。若目标项目名或分支与默认的 `signal-brief` 和 `main` 不同，先修改[工作流](.github/workflows/update-brief.yml)中的 `--project-name` 和 `--branch`。
   - `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`（可选）：启用多源突发快讯与晨报推送，当日语音生成成功后附上 MP3
   - `FEISHU_WEBHOOK_URL` / `WECOM_WEBHOOK_URL`（可选）：飞书 / 企业微信晨报卡片推送
   - Variables：`SITE_BASE_URL`（GitHub Pages 自动推导网址和项目路径，使用 Cloudflare Pages 或其他域名时请填完整站点地址）、`TELEGRAM_CHANNEL_URL`、`PODCAST_OWNER_EMAIL`
   - 自托管播客时，将 `SITE_BASE_URL` 设为自己的公开站点地址。首次发布时留空 `PODCAST_ARCHIVE_ORIGIN`。第一期上线后，可将这个 Actions 变量设为自己站点上 `podcast.xml` 所在目录的完整网址，让构建在缓存丢失时从已发布站点恢复往期音频。
   - 如果通过镜像提供音频，可将 `PODCAST_MEDIA_BASE_URL` 设为该站点的部署根地址（可含子路径）。镜像应提供同一份 `data/archive/podcast/` 目录，并对 MP3 字节范围请求返回 HTTP 206。节目主页和 RSS 仍使用 `SITE_BASE_URL`。
   - 将 Actions 变量 `INDEXNOW_ENABLED` 设为 `true` 可启用 IndexNow。GitHub Pages 自动推导网址，使用 Cloudflare 时请填写 `SITE_BASE_URL`。可选的 `INDEXNOW_KEY` 是公开的站点验证标识。部署前自动校验站点地图，部署后核对线上文件，再按每批 300 个地址通知 IndexNow。验证失败会跳过本轮通知。缓存失效时会重新分批提交全部页面。Google Search Console 需单独提交站点根目录的 `sitemap.xml`。
3. 修改设置后，重新运行 `Actions → Build & Deploy Signal Brief`，检查预览和部署结果。

香港时间 08:20–08:45 之间运行到晨报发送步骤的定时任务会尝试推送。可用 `SITE_BASE_URL=http://localhost:8000 python3 brief_runner/push_webhook.py --dry-run --data dist/data/latest.json` 本地预览。

香港时间每天 08:00 起，首个成功合成的版本成为当日播客。RSS 中每期的音频地址、标题和提要随该期保存，之后的网页刷新会继续更新文字新闻。`data/daily_brief.mp3` 始终指向最近一期录音。

### 3. 选配 Cloudflare Workers

基础版只需要静态站。启用可选服务时，先为各 Worker 设置自己的变量，再把部署后的 HTTPS 接口填到 GitHub Actions Variables。两处需要分别配置。

- 部署前，替换各 `wrangler.toml` 里的示例地址。`SITE_BASE_URL` 填完整站点地址，含项目路径。`EXTRA_ALLOWED_ORIGINS` 填浏览器来源，例如 `https://example.github.io`，多个来源用逗号分隔。
- 先部署行情 Worker，再将 MCP 的 `QUOTES_API_BASE` 指向它，并使 `QUOTES_SERVICE` 绑定与该 Worker 的服务名一致。
- 若启用定时邮件，请在订阅 Worker 中设置 `FROM_EMAIL` 和 `SIGNAL_SUBSCRIBE_URL`（如 `https://mail.example.org/subscribe`），或用 `SUBSCRIBE_ORIGIN` 指定退订服务域名（如 `https://mail.example.org`）。自建站缺少退订地址时会跳过定时邮件。

| 变量 | 填写内容 |
| --- | --- |
| `SIGNAL_AI_URL` | AI 问答地址，以 `/ask` 结尾 |
| `SIGNAL_SUBSCRIBE_URL` | 订阅地址，以 `/subscribe` 结尾 |
| `SIGNAL_PULSE_URL` | 访问统计地址，以 `/pulse` 结尾 |
| `SIGNAL_QUOTES_BASE` | 行情服务根地址 |
| `SIGNAL_MCP_URL` | MCP 接口，以 `/mcp` 结尾 |


- `workers/quotes/` — 60 秒实时 45 标的报价、全球搜股 `/search`、1Y 技术指标 `/detail` 与 `3Y/5Y/MAX` 历史 `/history`（零外部密钥） [![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/ChengTang1205/signal-brief/tree/main/workers/quotes)
- `workers/mcp/` — 公开只读 7 工具 Remote MCP Server [![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/ChengTang1205/signal-brief/tree/main/workers/mcp)
- `workers/ai_qa/` — 创建 KV Namespace 填入 `wrangler.toml` 后 `wrangler deploy`
- `workers/subscribe/` — 创建 D1 Database 执行 `schema.sql`，配置 `RESEND_API_KEY` / `STATS_ADMIN_KEY` secret 后 `wrangler deploy`

---

## MCP 目录

[![Remote MCP](https://img.shields.io/badge/Remote_MCP-免费直连_7_工具-7C3AED?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![MCP Registry](https://img.shields.io/badge/Official_MCP_Registry-已收录-111827?style=for-the-badge)](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.ChengTang1205/signal-brief)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-chengtang1205-signal-brief-e910ef23/badge.svg)](https://www.tensorblock.co/mcp/servers/github-chengtang1205-signal-brief-e910ef23)
[![Signal Brief MCP connector](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief)

## 欢迎参与共建

欢迎提交 PR 补充优质中/英文垂直信源（编辑 `brief_runner/feeds.json`）、优化跨语种聚类规则或分享你的部署案例。如果这个项目帮你省下了每天刷信息的焦虑，欢迎点一颗 **Star**！

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
