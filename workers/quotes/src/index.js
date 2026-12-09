/**
 * Signal Brief Real-Time Multi-Asset Market Quotes Worker (60s Cloudflare Edge Cache).
 *
 * Fetches 45 global financial instruments (Indices, AI Tech, CN/HK Leaders, Macro Rates & VIX,
 * Commodities & FX, Crypto) in just 3 parallel Yahoo Finance /v8/finance/spark batch calls
 * + Alternative.me Crypto Fear & Greed Index (4 subrequests total).
 *
 * Endpoints:
 *   GET /health  -> Service status
 *   GET /quotes  -> Live 45-asset quotes + intraday sparklines + macro pulse (cached 60s at edge)
 */

const CACHE_TTL_SEC = 60;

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

const FNG_ZH = {
  "Extreme Fear": "极度恐慌",
  Fear: "恐慌",
  Neutral: "中性",
  Greed: "贪婪",
  "Extreme Greed": "极度贪婪",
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
  for (let i = 0; i < n; i++) {
    out.push(roundNum(tail[Math.round(i * step)], d));
  }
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

async function fetchSparkBatch(chunk) {
  const syms = encodeURIComponent(chunk.map((c) => c[0]).join(","));
  const url = `https://query1.finance.yahoo.com/v8/finance/spark?symbols=${syms}&range=2d&interval=1h`;
  const resp = await fetch(url, {
    headers: {
      "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
      Accept: "application/json",
    },
    signal: AbortSignal.timeout(7000),
  });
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
    return {
      value: Number(d0.value || 0),
      label: FNG_ZH[cls] || cls,
    };
  } catch {
    return null;
  }
}

async function buildLivePayload() {
  const batches = [];
  for (let i = 0; i < SYMBOLS.length; i += 15) {
    batches.push(SYMBOLS.slice(i, i + 15));
  }
  const [batchResults, cryptoFng] = await Promise.all([
    Promise.allSettled(batches.map(fetchSparkBatch)),
    fetchCryptoFng(),
  ]);

  const rawMap = {};
  for (const r of batchResults) {
    if (r.status === "fulfilled" && r.value && typeof r.value === "object") {
      Object.assign(rawMap, r.value);
    }
  }

  const quotes = [];
  const bySym = {};
  for (const [sym, label, kind, dec, newsQ, onTape] of SYMBOLS) {
    const row = rawMap[sym];
    if (!row) continue;
    const closes = (Array.isArray(row.close) ? row.close : [])
      .map(Number)
      .filter((n) => Number.isFinite(n) && n > 0);
    const price = Number(row.fulldayPrice || (closes.length ? closes[closes.length - 1] : 0));
    const prev = Number(row.previousClose || row.chartPreviousClose || 0);
    if (!Number.isFinite(price) || price <= 0) continue;
    let pct = Number.isFinite(Number(row.fulldayChangePercent))
      ? Number(row.fulldayChangePercent)
      : prev > 0
        ? ((price - prev) / prev) * 100
        : 0;
    // Sanity fallback: if Yahoo returns fraction or stale fulldayChangePercent vs prev, prefer direct formula
    if (prev > 0) {
      pct = ((price - prev) / prev) * 100;
    }
    const item = {
      symbol: sym,
      label,
      kind,
      price: roundNum(price, dec),
      decimals: dec,
      pct: roundNum(pct, 2),
      spark: downsample(closes, dec),
      q: newsQ,
      tape: onTape,
    };
    quotes.push(item);
    bySym[sym] = item;
  }

  const pulse = {};
  if (bySym["^TNX"] && bySym["^IRX"]) {
    const spreadBp = roundNum((bySym["^TNX"].price - bySym["^IRX"].price) * 100, 1);
    pulse.spread_10y_3m_bp = spreadBp;
    pulse.inverted = spreadBp < 0;
  }
  if (bySym["^VIX"]) {
    pulse.vix = bySym["^VIX"].price;
    pulse.vix_pct = bySym["^VIX"].pct;
  }
  if (bySym["DX-Y.NYB"]) {
    pulse.dxy = bySym["DX-Y.NYB"].price;
  }
  if (cryptoFng) {
    pulse.crypto_fng = cryptoFng;
  }

  const now = new Date();
  const shanghai = new Date(now.getTime() + 8 * 3600 * 1000);
  const hh = String(shanghai.getUTCHours()).padStart(2, "0");
  const mm = String(shanghai.getUTCMinutes()).padStart(2, "0");
  return {
    ok: true,
    updated_ts: Math.floor(now.getTime() / 1000),
    updated_hhmm: `${hh}:${mm}`,
    count: quotes.length,
    quotes,
    pulse,
  };
}

export default {
  async fetch(request, env, ctx) {
    const cors = getCorsHeaders(request, env);
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: cors });
    }
    const url = new URL(request.url);
    if (url.pathname === "/health" || url.pathname === "/") {
      return new Response(
        JSON.stringify({
          ok: true,
          service: "signal-brief-quotes",
          symbols: SYMBOLS.length,
          cache_ttl_sec: CACHE_TTL_SEC,
        }),
        { status: 200, headers: { "Content-Type": "application/json; charset=utf-8", ...cors } }
      );
    }

    if (url.pathname !== "/quotes") {
      return new Response(JSON.stringify({ error: "Not Found" }), {
        status: 404,
        headers: { "Content-Type": "application/json", ...cors },
      });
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
    if (payload.count > 0) {
      ctx.waitUntil(cache.put(cacheKey, cacheResp.clone()));
    }

    const outHeaders = new Headers(cacheResp.headers);
    Object.entries(cors).forEach(([k, v]) => outHeaders.set(k, v));
    outHeaders.set("X-Quotes-Cache", "MISS");
    return new Response(body, { status: cacheResp.status, headers: outHeaders });
  },
};
