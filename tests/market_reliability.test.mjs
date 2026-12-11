import test from "node:test";
import assert from "node:assert/strict";
import quotesWorker from "../workers/quotes/src/index.js";
import mcpWorker from "../workers/mcp/src/index.js";

const NOW = Date.UTC(2026, 11, 10, 17, 0); // December 11 in Hong Kong.
const SOURCE_TS = NOW / 1000 - 20 * 3600;
const FETCH_TS = NOW / 1000 - 19 * 3600;
const workerOrigin = "https://fixture.test";

const reply = (body, status = 200) => Response.json(body, { status });
const get = path => new Request(`${workerOrigin}${path}`);
const context = () => ({ waitUntil() {} });
const plainEnv = { SITE_BASE_URL: workerOrigin };

async function callMcp(name, args, env = plainEnv) {
  const req = new Request(`${workerOrigin}/mcp`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } }),
  });
  const res = await mcpWorker.fetch(req, env);
  const rpc = await res.json();
  assert.equal(rpc.result.isError, false, rpc.result.content[0].text);
  return JSON.parse(rpc.result.content[0].text);
}

test("quote Worker distinguishes provider observation, retrieval, and partial coverage through cache hits", async t => {
  const oldCaches = globalThis.caches;
  const responses = new Map();
  globalThis.caches = {
    default: {
      async match(req) { return responses.get(req.url)?.clone(); },
      async put(req, res) { responses.set(req.url, res.clone()); },
    },
  };
  t.after(() => { if (oldCaches === undefined) delete globalThis.caches; else globalThis.caches = oldCaches; });
  const clock = t.mock.method(Date, "now", () => NOW);
  const getProvider = t.mock.method(globalThis, "fetch", async value => {
    const url = new URL(value);
    if (url.hostname === "api.alternative.me") return reply({}, 503);
    if (url.pathname.endsWith("spark")) {
      const requested = (url.searchParams.get("symbols") || "").split(",");
      if (requested.includes("^GSPC")) {
        return reply({
          "^GSPC": { close: [100, null, 103, null, 0], timestamp: [SOURCE_TS - 3600, SOURCE_TS - 1800, SOURCE_TS, SOURCE_TS + 1800, SOURCE_TS + 3600], previousClose: 100 },
          "^IXIC": { close: [99], timestamp: [SOURCE_TS], fulldayPrice: 110, previousClose: 100 },
          "^DJI": { close: [100], timestamp: [SOURCE_TS], regularMarketTime: SOURCE_TS + 60, fulldayPrice: 110, previousClose: 100 },
        });
      }
      return reply({}, 502);
    }
    if (url.pathname.includes("/chart/")) {
      return reply({ chart: { result: [
        { meta: { regularMarketPrice: 103, regularMarketTime: SOURCE_TS }, timestamp: [SOURCE_TS - 86400, SOURCE_TS],
          indicators: { quote: [{ close: [100, 103], high: [], low: [] }] } },
      ] } });
    }
    throw new Error("unexpected upstream");
  });
  const first = await quotesWorker.fetch(get("/quotes"), plainEnv, context());
  const data = await first.json();
  assert.equal(first.status, 200);
  assert.equal(data.count, 3);
  assert.equal(data.quote_status, "partial");
  assert.ok(data.missing_symbols.includes("AAPL"));
  assert.equal(data.fetched_at, NOW / 1000);
  assert.equal(data.observed_at, SOURCE_TS + 60);
  assert.equal(data.quotes[0].observed_at, SOURCE_TS, "invalid trailing bars cannot supply the observation time");
  assert.equal(data.quotes[1].observed_at, null, "do not borrow last bar's time for a distinct quote");
  assert.equal(data.quotes[2].observed_at, SOURCE_TS + 60);
  assert.equal(data.quotes[0].stale, false, "an old provider timestamp alone is not a failed retrieval");
  const calls = getProvider.mock.callCount();
  clock.mock.mockImplementation(() => NOW + 60_000);
  const cached = await quotesWorker.fetch(get("/quotes"), plainEnv, context());
  assert.equal(cached.headers.get("X-Quotes-Cache"), "HIT");
  assert.equal((await cached.json()).quotes[0].fetched_at, NOW / 1000);
  assert.equal(getProvider.mock.callCount(), calls);
  const detail = await quotesWorker.fetch(get("/detail?symbol=AAPL"), plainEnv, context());
  const q = await detail.json();
  assert.equal(q.observed_at, SOURCE_TS);
  assert.equal(q.fetched_at, (NOW + 60_000) / 1000);
});

test("MCP retains original fallback quote time instead of substituting the latest brief", async t => {
  t.mock.method(globalThis, "fetch", async () => reply({
    date: "2026-12-11", generated_at: "2026-12-11 21:41", events: [], market_ticker: [
      {symbol: "^GSPC", price: 103, observed_at: SOURCE_TS, fetched_at: FETCH_TS},
      {symbol: "^IXIC", price: 112},
    ],
  }));
  const env = { ...plainEnv, QUOTES_SERVICE: { async fetch() { return reply({}, 503); } } };
  const result = await callMcp("get_market_and_risk_pulse", {}, env);
  assert.equal(result.quote_status, "stale");
  assert.equal(result.quote_source, "brief_snapshot");
  assert.equal(result.quote_fetched_at, FETCH_TS);
  assert.equal(result.market_ticker[0].observed_at, SOURCE_TS);
  assert.equal(result.market_ticker[1].fetched_at, null);
  assert.equal(result.market_ticker[1].stale, true);
  assert.notEqual(result.quotes_updated, result.generated_at);
});

test("MCP leaves quote timestamps unknown when no priced source is available", async t => {
  t.mock.method(globalThis, "fetch", async () => reply({
    date: "2026-12-11", generated_at: "2026-12-11 21:41", events: [],
  }));
  const result = await callMcp("get_market_and_risk_pulse", {}, {
    ...plainEnv, QUOTES_SERVICE: { async fetch() { return reply({}, 502); } },
  });
  assert.equal(result.quote_status, "unavailable");
  assert.equal(result.quote_source, null);
  assert.equal(result.quotes_updated, null);
  assert.equal(result.quote_fetched_at, null);
  assert.equal(result.quote_coverage.expected_count, result.quote_coverage.missing_symbols.length);
});

test("MCP keeps fresh service rows, fills missing symbols from labeled snapshots, and works when the brief is down", async t => {
  const brief = t.mock.method(globalThis, "fetch", async () => reply({
    date: "2026-12-11", events: [], market_ticker: [
      {symbol:"^GSPC", price:75, fetched_at:FETCH_TS},
      {symbol:"^IXIC", price:112, fetched_at:FETCH_TS},
    ],
  }));
  const env = { ...plainEnv, QUOTES_SERVICE: { async fetch() {
    return reply({quotes:[{symbol:"^GSPC", price:101, observed_at:SOURCE_TS, fetched_at:NOW/1000}]});
  } } };
  const mixed = await callMcp("get_market_and_risk_pulse", {}, env);
  assert.equal(mixed.quote_status, "partial");
  assert.equal(mixed.quote_source, "mixed");
  assert.deepEqual(mixed.market_ticker.map(row => [row.symbol, row.price, row.stale]), [
    ["^GSPC", 101, false], ["^IXIC", 112, true],
  ]);
  assert.equal(mixed.quote_fetched_at, NOW / 1000);
  brief.mock.mockImplementation(async () => reply({}, 502));
  const liveOnly = await callMcp("get_market_and_risk_pulse", {}, env);
  assert.equal(liveOnly.brief_status, "unavailable");
  assert.equal(liveOnly.market_ticker[0].price, 101);
});

test("HKT timeline uses compact dated output before rolling JSON and distinguishes missing, failed, empty, matching", async t => {
  t.mock.method(Date, "now", () => NOW);
  const paths = [];
  t.mock.method(globalThis, "fetch", async value => {
    const path = new URL(value).pathname;
    paths.push(path);
    if (path === "/data/latest.json") return reply({ date: "2026-12-10",events:[] });
    if (path === "/data/timeline/2026-12-09.json") return reply({date:"2026-12-09",events:[{id:"one",title:"Example report",entities:["Example"]}]});
    if (path === "/data/archive/2026-12-08.json") return reply({date:"2026-12-08",events:[]});
    if (path === "/data/timeline/2026-12-07.json") return reply({},503);
    if (path === "/data/timeline/2026-12-06.json") return reply({date:"2026-12-05",events:[]});
    return reply({},404);
  });
  const result = await callMcp("get_entity_timeline", {entity:"Example", days:7});
  assert.equal(result.days_requested, 7);
  assert.equal(result.days_scanned, 3);
  assert.equal(result.coverage_status, "partial");
  assert.deepEqual(result.scanned_dates, ["2026-12-08", "2026-12-09", "2026-12-10"]);
  assert.deepEqual(result.missing_dates, ["2026-12-05", "2026-12-11"]);
  assert.deepEqual(result.failed_dates, ["2026-12-06", "2026-12-07"]);
  assert.deepEqual(result.timeline.map(day => day.date), ["2026-12-09"]);
  assert.ok(!paths.includes("/data/archive/2026-12-09.json"));
  assert.ok(!paths.includes("/data/archive/2026-12-07.json"));
});
