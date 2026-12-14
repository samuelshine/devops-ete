const test = require('node:test');
const assert = require('node:assert');
const { createApp } = require('../src/app');
const { memoryStore } = require('../src/store');

function start(env = {}) {
  const server = createApp(memoryStore(), { APP_VERSION: '9.9.9', POD_NAME: 'test-pod', ...env }).listen(0);
  const base = `http://127.0.0.1:${server.address().port}`;
  return { server, base };
}
const post = (url, body) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

test('health and readiness endpoints answer', async () => {
  const { server, base } = start();
  assert.strictEqual((await fetch(`${base}/healthz`)).status, 200);
  const ready = await (await fetch(`${base}/readyz`)).json();
  assert.deepStrictEqual(ready, { ready: true, storage: 'memory' });
  server.close();
});

test('votes are counted per animal', async () => {
  const { server, base } = start();
  await post(`${base}/api/vote`, { animal: 'cats' });
  await post(`${base}/api/vote`, { animal: 'cats' });
  const res = await post(`${base}/api/vote`, { animal: 'dogs' });
  assert.strictEqual(res.status, 201);
  assert.deepStrictEqual((await res.json()).counts, { cats: 2, dogs: 1 });
  server.close();
});

test('an unknown animal is rejected', async () => {
  const { server, base } = start();
  const res = await post(`${base}/api/vote`, { animal: 'hamsters' });
  assert.strictEqual(res.status, 400);
  server.close();
});

test('state shows config from the environment', async () => {
  const { server, base } = start({ APP_TITLE: 'Pet Poll', APP_ENV: 'test' });
  const s = await (await fetch(`${base}/api/state`)).json();
  assert.strictEqual(s.title, 'Pet Poll');
  assert.strictEqual(s.env, 'test');
  assert.strictEqual(s.version, '9.9.9');
  assert.strictEqual(s.pod, 'test-pod');
  server.close();
});

test('metrics endpoint exposes request and vote counters', async () => {
  const { server, base } = start();
  await post(`${base}/api/vote`, { animal: 'dogs' });
  const text = await (await fetch(`${base}/metrics`)).text();
  assert.match(text, /http_requests_total/);
  assert.match(text, /cvd_votes_total\{animal="dogs",app="cats-vs-dogs"\} 1/);
  server.close();
});

test('home page is served', async () => {
  const { server, base } = start();
  const html = await (await fetch(`${base}/`)).text();
  assert.match(html, /cats vs dogs/);
  server.close();
});
