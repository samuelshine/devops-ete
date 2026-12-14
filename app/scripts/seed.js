// One-time Job: loads the launch poll results into Redis (skips if votes already exist).
const { createStore } = require('../src/store');
(async () => {
  const store = createStore();
  if (!(await store.ready())) throw new Error('Redis not reachable');
  const c = store.client;
  const created = await c.hSetNX('votes', 'cats', String(process.env.SEED_CATS || 120));
  await c.hSetNX('votes', 'dogs', String(process.env.SEED_DOGS || 95));
  console.log(created ? 'seeded launch results' : 'votes already present, nothing to seed', await store.counts());
  await store.close();
})().catch((e) => { console.error('seed failed:', e.message); process.exit(1); });
