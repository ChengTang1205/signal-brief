/**
 * Signal Brief Real-Time Multi-Asset Market Quotes & Technicals Worker (Cloudflare Edge Cache).
 *
 * Endpoints:
 *   GET /health              -> Service status
 *   GET /quotes              -> Live 45-asset quotes + intraday sparklines + macro pulse (60s edge cache)
 *   GET /detail?symbol=NVDA  -> 1Y daily close series + 52W range + MA20/50/200 + RSI(14) + MACD + Vol20d (5m edge cache)
 */

const CACHE_TTL_SEC = 60;
const DETAIL_TTL_SEC = 300;

// Tuple: [symbol, label, kind, decimals, news_query, on_tape]
const SYMBOLS = [
  // 1. Global Indices (9)
  ["^GSPC", "标普500", "index", 1, "美股", true],
  ["^IXIC", "纳斯达克", "index", 1, "纳斯达克", true],
  ["^DJI", "道琼斯", "index", 0, "道琼斯", false],
  ["^HSI", "恒生指数", "index", 0, "港股", true],
  ["3033.HK", "恒生科技ETF", "index", 3, "港股", false],
  ["000001.SS", "上证指数", "index", 1, "A股", true],
  ["000300.SS", "沪深300", "index", 1, "A股", false],
  ["^N225", "日经225", "index", 0, "日本", false],
  ["^GDAXI", "德国DAX", "index", 0, "欧盟欧洲", false],
  // 2. AI & Global Tech Bellwethers (10)
  ["NVDA", "英伟达", "tech", 2, "英伟达", true],
  ["AAPL", "苹果", "tech", 2, "苹果", false],
  ["MSFT", "微软", "tech", 2, "微软", false],
  ["GOOGL", "谷歌", "tech", 2, "谷歌", false],
  ["AMZN", "亚马逊", "tech", 2, "亚马逊", false],
  ["META", "Meta", "tech", 2, "Meta", false],
  ["TSLA", "特斯拉", "tech", 2, "特斯拉", false],
  ["TSM", "台积电", "tech", 2, "台积电", false],
  ["SOXX", "半导体ETF", "tech", 2, "AI芯片", false],
  ["KWEB", "中概互联ETF", "tech", 2, "中概", false],
  // 3. China & HK Leaders (8)
  ["0700.HK", "腾讯控股", "cn_hk", 1, "腾讯", true],
  ["9988.HK", "阿里巴巴", "cn_hk", 1, "阿里巴巴", false],
  ["1810.HK", "小米集团", "cn_hk", 2, "小米", false],
  ["3690.HK", "美团", "cn_hk", 1, "美团", false],
  ["1211.HK", "比亚迪股份", "cn_hk", 1, "比亚迪", false],
  ["0981.HK", "中芯国际", "cn_hk", 2, "AI芯片", false],
  ["600519.SS", "贵州茅台", "cn_hk", 1, "茅台", false],
  ["300750.SZ", "宁德时代", "cn_hk", 2, "宁德时代", false],
  // 4. Macro Rates, Volatility & Dollar (6)
  ["^TNX", "美债10Y(%)", "rates", 3, "美联储", true],
  ["^TYX", "美债30Y(%)", "rates", 3, "美债", false],
  ["^FVX", "美债5Y(%)", "rates", 3, "美债", false],
  ["^IRX", "美债3M(%)", "rates", 3, "美联储", false],
  ["^VIX", "VIX恐慌", "rates", 2, "美股", true],
  ["DX-Y.NYB", "美元指数DXY", "rates", 2, "美元", false],
  // 5. Commodities & FX (8)
  ["GC=F", "COMEX黄金", "cmdty", 1, "黄金", true],
  ["SI=F", "COMEX白银", "cmdty", 2, "白银", false],
  ["BZ=F", "布伦特原油", "cmdty", 2, "原油", true],
  ["CL=F", "WTI原油", "cmdty", 2, "原油", false],
  ["HG=F", "COMEX铜", "cmdty", 3, "铜", false],
  ["CNH=X", "美元/离岸RMB", "fx", 4, "人民币", true],
  ["JPY=X", "美元/日元", "fx", 2, "日元", false],
  ["EURUSD=X", "欧元/美元", "fx", 4, "欧元", false],
  // 6. Crypto & Proxies (4)
  ["BTC-USD", "比特币 BTC", "crypto", 0, "比特币", true],
  ["ETH-USD", "以太坊 ETH", "crypto", 0, "以太坊", false],
  ["SOL-USD", "Solana SOL", "crypto", 2, "Solana", false],
  ["MSTR", "Strategy", "crypto", 2, "比特币", false],
];

const SYMBOL_MAP = new Map(SYMBOLS.map((s) => [s[0], s]));

const FNG_ZH = {
  "Extreme Fear": "极度恐慌",
  Fear: "恐慌",
  Neutral: "中性",
  Greed: "贪婪",
  "Extreme Greed": "极度贪婪",
};

const UA_HDR = {
  "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
  Accept: "application/json",
};

function roundNum(val, dec) {
  const f = Math.pow(10, dec);
  return Math.round(val * f) / f;
}

function downsample(closes, dec) {
  if (!Array.isArray(closes) || closes.length < 2) return [];
  const tail = closes.slice(-24);
  const n = Math.min(14, tail.length);
  const d = Math.max(dec, 2);
  if (n === tail.length) return tail.map((v) => roundNum(v, d));
  const step = (tail.length - 1) / (n - 1);
  const out = [];
  for (let i = 0; i < n; i++) out.push(roundNum(tail[Math.round(i * step)], d));
  return out;
}

function getCorsHeaders(request, env) {
  const origin = request.headers.get("Origin") || "";
  const allowed = new Set([
    (env.SITE_BASE_URL || "https://signal-brief-e8i.pages.dev").replace(/\/+$/, ""),
    "https://signal-brief-e8i.pages.dev",
    "https://chengtang1205.github.io",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
  ]);
  for (const extra of (env.EXTRA_ALLOWED_ORIGINS || "").split(",")) {
    const clean = extra.trim().replace(/\/+$/, "");
    if (clean) allowed.add(clean);
  }
  const allowOrigin = !origin || allowed.has(origin) ? (origin || "*") : "https://signal-brief-e8i.pages.dev";
  return {
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    Vary: "Origin",
  };
}

// Technical Indicators computed cleanly from daily closes
function calcSMA(arr, period) {
  if (arr.length < period) return null;
  let sum = 0;
  for (let i = arr.length - period; i < arr.length; i++) sum += arr[i];
  return sum / period;
}

function calcEMASeries(arr, period) {
  if (arr.length < period) return [];
  const k = 2 / (period + 1);
  let ema = 0;
  for (let i = 0; i < period; i++) ema += arr[i];
  ema /= period;
  const out = [ema];
  for (let i = period; i < arr.length; i++) {
    ema = arr[i] * k + ema * (1 - k);
    out.push(ema);
  }
  return out;
}

function calcRSI14(arr) {
  if (arr.length < 15) return null;
  let gain = 0;
  let loss = 0;
  for (let i = 1; i <= 14; i++) {
    const diff = arr[i] - arr[i - 1];
    if (diff >= 0) gain += diff;
    else loss -= diff;
  }
  let avgG = gain / 14;
  let avgL = loss / 14;
  for (let i = 15; i < arr.length; i++) {
    const diff = arr[i] - arr[i - 1];
    const g = diff > 0 ? diff : 0;
    const l = diff < 0 ? -diff : 0;
    avgG = (avgG * 13 + g) / 14;
    avgL = (avgL * 13 + l) / 14;
  }
  if (avgL === 0) return 100;
  const rs = avgG / avgL;
  return 100 - 100 / (1 + rs);
}

function calcMACD(arr) {
  if (arr.length < 35) return null;
  const e12 = calcEMASeries(arr, 12);
  const e26 = calcEMASeries(arr, 26);
  // Align tails: e12 has length N-11, e26 has length N-25 -> offset 14
  const offset = e12.length - e26.length;
  const macdLine = [];
  for (let i = 0; i < e26.length; i++) {
    macdLine.push(e12[i + offset] - e26[i]);
  }
  const sigLine = calcEMASeries(macdLine, 9);
  if (!sigLine.length) return null;
  const macd = macdLine[macdLine.length - 1];
  const signal = sigLine[sigLine.length - 1];
  const hist = macd - signal;
  return { macd, signal, hist };
}

function calcVol20d(arr) {
  if (arr.length < 21) return null;
  const rets = [];
  for (let i = arr.length - 20; i < arr.length; i++) {
    if (arr[i - 1] > 0) rets.push(Math.log(arr[i] / arr[i - 1]));
  }
  if (rets.length < 10) return null;
  const mean = rets.reduce((a, b) => a + b, 0) / rets.length;
  const variance = rets.reduce((a, b) => a + (b - mean) * (b - mean), 0) / (rets.length - 1);
  return Math.sqrt(variance * 252) * 100;
}

async function buildDetailPayload(sym) {
  const cfg = SYMBOL_MAP.get(sym);
  if (!cfg) return null;
  const [, label, kind, dec, newsQ] = cfg;
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?range=1y&interval=1d`;
  const resp = await fetch(url, { headers: UA_HDR, signal: AbortSignal.timeout(7500) });
  if (!resp.ok) return null;
  const json = await resp.json();
  const r0 = json?.chart?.result?.[0];
  if (!r0) return null;

  const meta = r0.meta || {};
  const tsArr = r0.timestamp || [];
  const q0 = r0.indicators?.quote?.[0] || {};
  const closeArr = q0.close || [];
  const highArr = q0.high || [];
  const lowArr = q0.low || [];

  const series = [];
  const closes = [];
  let calcHigh52 = 0;
  let calcLow52 = Infinity;
  for (let i = 0; i < tsArr.length; i++) {
    const c = Number(closeArr[i]);
    if (!Number.isFinite(c) || c <= 0) continue;
    const h = Number(highArr[i]);
    const l = Number(lowArr[i]);
    if (Number.isFinite(h) && h > calcHigh52) calcHigh52 = h;
    if (Number.isFinite(l) && l > 0 && l < calcLow52) calcLow52 = l;
    if (c > calcHigh52) calcHigh52 = c;
    if (c < calcLow52) calcLow52 = c;
    closes.push(c);
    series.push({ t: Number(tsArr[i]), c: roundNum(c, Math.max(dec, 2)) });
  }

  const price = Number(meta.regularMarketPrice || (closes.length ? closes[closes.length - 1] : 0));
  // Never fall back to meta.chartPreviousClose on a 1y chart (that is the close 1 year ago!).
  let prev = Number(meta.previousClose || 0);
  if (!(prev > 0) && closes.length >= 2) {
    const lastTs = series[series.length - 1].t;
    const mktTs = Number(meta.regularMarketTime || lastTs);
    const sameBar = Math.abs(mktTs - lastTs) < 18 * 3600 || Math.abs(closes[closes.length - 1] - price) / Math.max(price, 1e-6) < 0.0005;
    prev = sameBar ? closes[closes.length - 2] : closes[closes.length - 1];
  }
  if (!(prev > 0)) prev = price;
  const pct = prev > 0 ? ((price - prev) / prev) * 100 : 0;

  const high52w = Number(meta.fiftyTwoWeekHigh || (calcHigh52 > 0 ? calcHigh52 : price));
  const low52w = Number(meta.fiftyTwoWeekLow || (Number.isFinite(calcLow52) ? calcLow52 : price));
  const pos52w = high52w > low52w ? Math.max(0, Math.min(100, ((price - low52w) / (high52w - low52w)) * 100)) : 50;

  const retN = (days) => {
    if (closes.length <= days) return null;
    const base = closes[closes.length - 1 - days];
    return base > 0 ? roundNum(((price - base) / base) * 100, 2) : null;
  };
  const ret1y = closes.length >= 2 && closes[0] > 0 ? roundNum(((price - closes[0]) / closes[0]) * 100, 2) : null;

  const ma20 = calcSMA(closes, 20);
  const ma50 = calcSMA(closes, 50);
  const ma200 = calcSMA(closes, 200);
  const rsi14 = calcRSI14(closes);
  const macdObj = calcMACD(closes);
  const vol20d = calcVol20d(closes);

  // Composite technical score (-4 to +4)
  let score = 0;
  let signalsCount = 0;
  if (ma20 !== null) { signalsCount++; score += price >= ma20 ? 1 : -1; }
  if (ma50 !== null) { signalsCount++; score += price >= ma50 ? 1 : -1; }
  if (ma200 !== null) { signalsCount++; score += price >= ma200 ? 1 : -1; }
  if (macdObj !== null) { signalsCount++; score += macdObj.hist >= 0 ? 1 : -1; }
  if (rsi14 !== null) {
    signalsCount++;
    if (rsi14 >= 55 && rsi14 <= 72) score += 1;
    else if (rsi14 <= 45 && rsi14 >= 28) score -= 1;
  }

  let verdict = "震荡中性";
  let verdictTone = "neutral";
  if (score >= 4) { verdict = "强势多头"; verdictTone = "bull"; }
  else if (score >= 2) { verdict = "偏多趋势"; verdictTone = "bull"; }
  else if (score <= -4) { verdict = "弱势偏空"; verdictTone = "bear"; }
  else if (score <= -2) { verdict = "短期承压"; verdictTone = "bear"; }
  if (rsi14 !== null && rsi14 < 28) { verdict = "短线超卖"; verdictTone = "warn"; }
  else if (rsi14 !== null && rsi14 > 75) { verdict = "高位超买"; verdictTone = "warn"; }

  const pctDist = (ma) => (ma && ma > 0 ? roundNum(((price - ma) / ma) * 100, 2) : null);

  return {
    ok: true,
    symbol: sym,
    label,
    long_name: meta.longName || meta.shortName || label,
    exchange: meta.fullExchangeName || meta.exchangeName || "",
    currency: meta.currency || "",
    kind,
    decimals: dec,
    q: newsQ,
    price: roundNum(price, dec),
    pct: roundNum(pct, 2),
    day_high: meta.regularMarketDayHigh ? roundNum(Number(meta.regularMarketDayHigh), dec) : null,
    day_low: meta.regularMarketDayLow ? roundNum(Number(meta.regularMarketDayLow), dec) : null,
    volume: meta.regularMarketVolume ? Number(meta.regularMarketVolume) : null,
    high_52w: roundNum(high52w, dec),
    low_52w: roundNum(low52w, dec),
    pos_52w: roundNum(pos52w, 1),
    returns: {
      w1: retN(5),
      m1: retN(21),
      m3: retN(63),
      m6: retN(126),
      y1: ret1y,
    },
    technicals: {
      verdict,
      tone: verdictTone,
      score,
      signals_count: signalsCount,
      ma20: ma20 !== null ? roundNum(ma20, dec) : null,
      ma20_dist: pctDist(ma20),
      ma50: ma50 !== null ? roundNum(ma50, dec) : null,
      ma50_dist: pctDist(ma50),
      ma200: ma200 !== null ? roundNum(ma200, dec) : null,
      ma200_dist: pctDist(ma200),
      rsi14: rsi14 !== null ? roundNum(rsi14, 1) : null,
      rsi_label: rsi14 === null ? "—" : rsi14 > 70 ? "超买区" : rsi14 < 30 ? "超卖区" : "中性区",
      macd: macdObj ? roundNum(macdObj.macd, Math.max(dec, 2)) : null,
      macd_signal: macdObj ? roundNum(macdObj.signal, Math.max(dec, 2)) : null,
      macd_hist: macdObj ? roundNum(macdObj.hist, Math.max(dec, 2)) : null,
      vol20d: vol20d !== null ? roundNum(vol20d, 1) : null,
    },
    series,
  };
}

async function fetchSparkBatch(chunk) {
  const syms = encodeURIComponent(chunk.map((c) => c[0]).join(","));
  const url = `https://query1.finance.yahoo.com/v8/finance/spark?symbols=${syms}&range=2d&interval=1h`;
  const resp = await fetch(url, { headers: UA_HDR, signal: AbortSignal.timeout(7000) });
  if (!resp.ok) return {};
  return resp.json();
}

async function fetchCryptoFng() {
  try {
    const resp = await fetch("https://api.alternative.me/fng/?limit=1", {
      headers: { "User-Agent": "Mozilla/5.0 DailySignalBrief/2.0" },
      signal: AbortSignal.timeout(4500),
    });
    if (!resp.ok) return null;
    const j = await resp.json();
    const d0 = j?.data?.[0];
    if (!d0) return null;
    const cls = String(d0.value_classification || "");
    return { value: Number(d0.value || 0), label: FNG_ZH[cls] || cls };
  } catch {
    return null;
  }
}

async function buildLivePayload() {
  const batches = [];
  for (let i = 0; i < SYMBOLS.length; i += 15) batches.push(SYMBOLS.slice(i, i + 15));
  const [batchResults, cryptoFng] = await Promise.all([
    Promise.allSettled(batches.map(fetchSparkBatch)),
    fetchCryptoFng(),
  ]);
  const rawMap = {};
  for (const r of batchResults) {
    if (r.status === "fulfilled" && r.value && typeof r.value === "object") Object.assign(rawMap, r.value);
  }
  const quotes = [];
  const bySym = {};
  for (const [sym, label, kind, dec, newsQ, onTape] of SYMBOLS) {
    const row = rawMap[sym];
    if (!row) continue;
    const closes = (Array.isArray(row.close) ? row.close : []).map(Number).filter((n) => Number.isFinite(n) && n > 0);
    const price = Number(row.fulldayPrice || (closes.length ? closes[closes.length - 1] : 0));
    const prev = Number(row.previousClose || row.chartPreviousClose || 0);
    if (!Number.isFinite(price) || price <= 0) continue;
    const pct = prev > 0 ? ((price - prev) / prev) * 100 : Number(row.fulldayChangePercent || 0);
    const item = { symbol: sym, label, kind, price: roundNum(price, dec), decimals: dec, pct: roundNum(pct, 2), spark: downsample(closes, dec), q: newsQ, tape: onTape };
    quotes.push(item);
    bySym[sym] = item;
  }
  const pulse = {};
  if (bySym["^TNX"] && bySym["^IRX"]) {
    const spreadBp = roundNum((bySym["^TNX"].price - bySym["^IRX"].price) * 100, 1);
    pulse.spread_10y_3m_bp = spreadBp;
    pulse.inverted = spreadBp < 0;
  }
  if (bySym["^VIX"]) { pulse.vix = bySym["^VIX"].price; pulse.vix_pct = bySym["^VIX"].pct; }
  if (bySym["DX-Y.NYB"]) { pulse.dxy = bySym["DX-Y.NYB"].price; }
  if (cryptoFng) { pulse.crypto_fng = cryptoFng; }
  const now = new Date();
  const sh = new Date(now.getTime() + 8 * 3600 * 1000);
  const hh = String(sh.getUTCHours()).padStart(2, "0");
  const mm = String(sh.getUTCMinutes()).padStart(2, "0");
  return { ok: true, updated_ts: Math.floor(now.getTime() / 1000), updated_hhmm: `${hh}:${mm}`, count: quotes.length, quotes, pulse };
}

export default {
  async fetch(request, env, ctx) {
    const cors = getCorsHeaders(request, env);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    const url = new URL(request.url);

    if (url.pathname === "/health" || url.pathname === "/") {
      return new Response(
        JSON.stringify({ ok: true, service: "signal-brief-quotes", symbols: SYMBOLS.length, endpoints: ["/quotes", "/detail?symbol=<SYM>"] }),
        { status: 200, headers: { "Content-Type": "application/json; charset=utf-8", ...cors } }
      );
    }

    if (url.pathname === "/detail") {
      const sym = (url.searchParams.get("symbol") || "").trim();
      if (!SYMBOL_MAP.has(sym)) {
        return new Response(JSON.stringify({ error: "Unsupported symbol" }), {
          status: 400,
          headers: { "Content-Type": "application/json", ...cors },
        });
      }
      const cache = caches.default;
      const dKey = new Request(`https://signal-brief-quotes.internal/detail-v2/${encodeURIComponent(sym)}`, { method: "GET" });
      const cached = await cache.match(dKey);
      if (cached) {
        const hh = new Headers(cached.headers);
        Object.entries(cors).forEach(([k, v]) => hh.set(k, v));
        hh.set("X-Detail-Cache", "HIT");
        return new Response(cached.body, { status: cached.status, headers: hh });
      }
      const t0 = Date.now();
      const detail = await buildDetailPayload(sym);
      console.log(JSON.stringify({ event: "detail_refresh", symbol: sym, ok: Boolean(detail), ms: Date.now() - t0 }));
      if (!detail) {
        return new Response(JSON.stringify({ error: "Failed to fetch symbol history" }), {
          status: 502,
          headers: { "Content-Type": "application/json", ...cors },
        });
      }
      const body = JSON.stringify(detail);
      const cacheResp = new Response(body, {
        status: 200,
        headers: {
          "Content-Type": "application/json; charset=utf-8",
          "Cache-Control": `public, max-age=${DETAIL_TTL_SEC}, s-maxage=${DETAIL_TTL_SEC}`,
        },
      });
      ctx.waitUntil(cache.put(dKey, cacheResp.clone()));
      const outH = new Headers(cacheResp.headers);
      Object.entries(cors).forEach(([k, v]) => outH.set(k, v));
      outH.set("X-Detail-Cache", "MISS");
      return new Response(body, { status: 200, headers: outH });
    }

    if (url.pathname !== "/quotes") {
      return new Response(JSON.stringify({ error: "Not Found" }), { status: 404, headers: { "Content-Type": "application/json", ...cors } });
    }

    const forceFresh = url.searchParams.get("force") === "1";
    const cacheKey = new Request("https://signal-brief-quotes.internal/quotes-v1", { method: "GET" });
    const cache = caches.default;
    if (!forceFresh) {
      const cached = await cache.match(cacheKey);
      if (cached) {
        const hitHeaders = new Headers(cached.headers);
        Object.entries(cors).forEach(([k, v]) => hitHeaders.set(k, v));
        hitHeaders.set("X-Quotes-Cache", "HIT");
        return new Response(cached.body, { status: cached.status, headers: hitHeaders });
      }
    }

    const t0 = Date.now();
    const payload = await buildLivePayload();
    console.log(JSON.stringify({ event: "quotes_refresh", count: payload.count, ms: Date.now() - t0 }));
    const body = JSON.stringify(payload);
    const cacheResp = new Response(body, {
      status: payload.count > 0 ? 200 : 502,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": payload.count > 0 ? `public, max-age=${CACHE_TTL_SEC}, s-maxage=${CACHE_TTL_SEC}` : "no-store",
      },
    });
    if (payload.count > 0) ctx.waitUntil(cache.put(cacheKey, cacheResp.clone()));
    const outHeaders = new Headers(cacheResp.headers);
    Object.entries(cors).forEach(([k, v]) => outHeaders.set(k, v));
    outHeaders.set("X-Quotes-Cache", "MISS");
    return new Response(body, { status: cacheResp.status, headers: outHeaders });
  },
};
