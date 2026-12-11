import assert from "node:assert/strict";
import test from "node:test";
import worker from "../workers/ai_qa/src/index.js";

const encoder = new TextEncoder();
const content = (delta) => `data: ${JSON.stringify({ response: delta })}\n\n`;
const done = "data: [DONE]\n\n";

function stream(...parts) {
  return new ReadableStream({
    pull(controller) {
      if (!parts.length) controller.close();
      else {
        const part = parts.shift();
        if (part instanceof Error) controller.error(part);
        else controller.enqueue(encoder.encode(part));
      }
    },
  }, { highWaterMark: 0 });
}

function harness(buildStream) {
  const kvCalls = [];
  const counters = new Map();
  const runs = [];
  const tasks = [];
  const env = {
    QA_CACHE: {
      async get(key) {
        assert.match(key, /^rl:/);
        kvCalls.push(["get", key]);
        return counters.get(key);
      },
      async put(key, value) {
        assert.match(key, /^rl:/);
        kvCalls.push(["put", key]);
        counters.set(key, value);
      },
    },
    AI: {
      async run(model, args) {
        runs.push({ model, args });
        return buildStream(args);
      },
    },
  };
  const ctx = { waitUntil(promise) { tasks.push(promise); } };
  return {
    env, runs, kvCalls,
    flush() { return Promise.all(tasks.splice(0)); },
    ask(body) {
      return worker.fetch(new Request("https://example.test/ask", {
        method: "POST",
        body: JSON.stringify(body),
      }), env, ctx);
    },
  };
}

test("article and personalized responses never use shared answer entries", async () => {
  const h = harness(() => stream(content("Fresh response from the upstream mock."), done));
  const payloads = [
    { mode: "article", title: "Public event", question: "What is new?" },
    { mode: "brief", scope: "My watchlist", contextList: ["Fixture data"], question: "Summarize." },
  ];
  for (const payload of [...payloads, ...payloads]) {
    const response = await h.ask(payload);
    assert.equal(response.headers.get("Cache-Control"), "no-store");
    assert.equal(response.headers.get("X-Cache"), "BYPASS");
    assert.match(await response.text(), /Fresh response.*\n\ndata: \[DONE\]/);
  }
  await h.flush();
  assert.equal(h.runs.length, 4);
  assert.equal(h.kvCalls.length, 8);
});

test("an interrupted upstream never reports success or stores the partial answer", async () => {
  const h = harness(() => stream(content("This test answer is incomplete."), Error("fixture failure")));
  const response = await h.ask({ title: "Public event", question: "Explain it." });
  const reader = response.body.getReader();
  assert.match(new TextDecoder().decode((await reader.read()).value), /answer is incomplete/);
  await assert.rejects(reader.read(), /AI stream interrupted/);
  await h.flush();
  assert.deepEqual(h.kvCalls.map(([operation]) => operation), ["get", "put"]);
});

test("provider error frames abort output without a normal end marker", async () => {
  const h = harness(() => stream('data: {"error":{"message":"fixture failure"}}\n\n', done));
  const response = await h.ask({ title: "Public event", question: "Explain it." });
  await assert.rejects(response.text(), /AI stream interrupted/);
  await h.flush();
});

test("generation limit is still enforced with shared answers disabled", async () => {
  const h = harness(() => stream(content("Only one response."), done));
  h.env.RATE_LIMIT_PER_HOUR = "1";
  const body = { title: "Public event", question: "Explain it." };
  assert.match(await (await h.ask(body)).text(), /Only one response/);
  await h.flush();
  assert.equal((await h.ask(body)).status, 429);
  assert.equal(h.runs.length, 1);
});

test("non-object JSON receives HTTP 400 without invoking the model", async () => {
  const h = harness(() => stream());
  assert.equal((await h.ask(null)).status, 400);
  assert.equal((await h.ask([])).status, 400);
  assert.equal(h.runs.length, 0);
});
