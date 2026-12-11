import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { DatabaseSync } from 'node:sqlite';
import worker from '../workers/subscribe/src/index.js';

const schema = readFileSync(new URL('../workers/subscribe/schema.sql', import.meta.url), 'utf8');
const migration = readFileSync(new URL('../workers/subscribe/migrations/0001_digest_deliveries.sql', import.meta.url), 'utf8');
const HOUR = 3600000;
const day = (offsetHours = 0) => new Date(Date.now() + (8 + offsetHours) * HOUR).toISOString().slice(0, 10);
function fixture() {
  const sqlite = new DatabaseSync(':memory:');
  sqlite.exec(schema);
  sqlite.exec(migration); // safe after a fresh schema too
  const DB = {
    prepare(sql) {
      const stmt = sqlite.prepare(sql);
      let args = [];
      return {
        bind(...bound) { args = bound; return this; },
        async all() { return { results: stmt.all(...args) }; },
        async run() { return { meta: stmt.run(...args) }; },
        async first() { return stmt.get(...args) ?? null; },
      };
    },
  };
  const add = (i, sentDate = null) => sqlite.prepare(
    'INSERT INTO subscribers (email, unsub_token, last_sent_date) VALUES (?,?,?)'
  ).run(`test${i}@example.test`, `sample-token-${i}`, sentDate);
  return { sqlite, add, env: { DB, RESEND_API_KEY: 'test-only' } };
}

async function schedule(env, expectedTime = Date.now()) {
  let pending;
  await worker.scheduled({ scheduledTime: expectedTime }, env, { waitUntil(p) { pending = p; } });
  return await pending;
}

function installMock(t, payload, provider) {
  t.mock.method(globalThis, 'fetch', async (url, opts) => {
    if (String(url).includes('/data/latest.json')) return Response.json(payload());
    if (String(url) === 'https://api.resend.com/emails') return provider(opts);
    throw new Error('External network disabled in test');
  });
}

test('stale and empty issues defer delivery; an obsolete cron cannot send today', async t => {
  const { sqlite, add, env } = fixture();
  add(1);
  let wrongDay = true;
  installMock(t, () => ({ date: day(wrongDay ? -24 : 0), events: wrongDay ? [{}] : [] }),
    () => assert.fail('provider must not be called'));
  assert.equal((await schedule(env))[0].deferred, true);
  wrongDay = false;
  assert.equal((await schedule(env))[0].deferred, true);
  assert.equal((await schedule(env, Date.now() - 24 * HOUR))[0].skipped, true);
  assert.equal(sqlite.prepare('SELECT COUNT(*) n FROM digest_deliveries').get().n, 0);
});

test('an ambiguous provider response retries the same body and idempotency key', async t => {
  const { sqlite, add, env } = fixture();
  add(1);
  let headline = 'first preview';
  const requests = [];
  installMock(t, () => ({ date: day(), generated_ts: Date.now() / 1000, dated_edition_available: true, publication_health: { archive_eligible: true }, daily_digest: { headline }, events: [{ title: 'fixture' }] }),
    (opts) => {
      requests.push({ key: opts.headers['Idempotency-Key'], body: opts.body });
      if (requests.length === 1) throw Error('fixture: response lost');
      return Response.json({ id: 'test-only' });
    });
  assert.equal((await schedule(env))[0].retried, 1);
  headline = 'changed preview';
  sqlite.exec('UPDATE digest_deliveries SET next_attempt_ms = 0');
  const jobs = await Promise.all([schedule(env), schedule(env)]);
  assert.equal(jobs[0][0].sent + jobs[1][0].sent, 1);
  assert.equal(requests.length, 2);
  assert.deepEqual(requests[0], requests[1]);
  const row = sqlite.prepare('SELECT status, attempts, request_body FROM digest_deliveries').get();
  assert.equal(row.status, 'sent');
  assert.equal(row.attempts, 2);
  assert.equal(row.request_body, null);
  assert.equal((await schedule(env))[0].sent, 0);
});

test('the bounded batches have no 200-ID ceiling and honor legacy send markers', async t => {
  const { add, env } = fixture();
  for (let i = 1; i <= 201; i++) add(i, i <= 200 ? day() : null);
  const sends = [];
  installMock(t, () => ({ date: day(), generated_ts: Date.now() / 1000, dated_edition_available: true, publication_health: { archive_eligible: true }, events: [{ title: 'fixture' }] }), (opts) => {
    sends.push(...JSON.parse(opts.body).to);
    return Response.json({ id: 'test-only' });
  });
  assert.equal((await schedule(env))[0].sent, 1);
  assert.deepEqual(sends, ['test201@example.test']);
});

test('transient failure has an attempt cap and leaves no email body when exhausted', async t => {
  const { sqlite, add, env } = fixture();
  add(1);
  let calls = 0;
  installMock(t, () => ({ date: day(), generated_ts: Date.now() / 1000, dated_edition_available: true, publication_health: { archive_eligible: true }, events: [{}] }), () => {
    calls++;
    return Response.json({ error: 'mock busy' }, { status: 429 });
  });
  assert.equal((await schedule(env))[0].retried, 1);
  assert.equal((await schedule(env))[0].total, 0);
  sqlite.exec('UPDATE digest_deliveries SET next_attempt_ms = 0');
  assert.equal((await schedule(env))[0].retried, 1);
  sqlite.exec('UPDATE digest_deliveries SET next_attempt_ms = 0');
  assert.equal((await schedule(env))[0].failed, 1);
  assert.equal((await schedule(env))[0].total, 0);
  assert.equal(calls, 3);
  assert.deepEqual({ ...sqlite.prepare('SELECT status, request_body FROM digest_deliveries').get() },
    { status: 'failed', request_body: null });
});
