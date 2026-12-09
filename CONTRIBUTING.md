# 参与共建 · Contributing to Signal Brief

感谢你愿意帮助改善 **信号早报（Signal Brief）**！无论你是想推荐高质量中/英文 RSS 信源、优化跨语种去重规则、还是反馈前端交互问题，都非常欢迎提 Issue 或 PR。

---

## 30 秒提交一个新 RSS 信源（最受欢迎的贡献方式）

1. 打开 [`brief_runner/feeds.json`](./brief_runner/feeds.json)。
2. 按现有格式新增一条记录：
   ```json
   {
     "name": "媒体名称",
     "url": "https://example.com/rss.xml",
     "category": "ai_tech",
     "lang": "en",
     "weight": 1.15
   }
   ```
   - `category` 可选值：`finance`、`ai_tech`、`ev_auto`、`dev_sec`、`startup`、`world`、`science`、`crypto`、`cn`、`gadgets`、`gaming`、`health`、`sports`。
   - `lang`：`en`（外文源，系统自动走双语精译）或 `zh`（中文源）。
   - `weight`：信源权重，普通媒体 `1.0`，顶级一手权威源 `1.15–1.35`。
3. 请确认该 RSS 地址无需登录且返回合法 XML/Atom，避免纯营销软文号或搬运聚合站。
4. 本地验证一次拉取无报错：
   ```bash
   python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o dist/full.html
   ```
5. 提交 Pull Request，说明信源定位与推荐理由即可！

---

## 本地调试前端与 Workers

- **主站前端模板**：编辑 [`brief_runner/flagship_index.html`](./brief_runner/flagship_index.html)（原生零依赖 HTML/CSS/JS，零构建步骤），运行 `python3 -m http.server 8000 -d dist` 即可实时预览。
- **Cloudflare Workers**：位于 `workers/` 目录下（`quotes` / `ai_qa` / `subscribe` / `mcp`），任意目录内执行 `npx wrangler dev` 即可本地联调。

---

## 行为准则与安全说明

- 请勿在 PR 或 Issue 中包含任何真实 API Key、Bot Token 或个人邮箱。
- 如发现安全漏洞或数据抓取异常，欢迎直接提交 Issue 标明复现路径。
