// CronJob: trims the "recent votes" log so Redis does not grow forever.
const { createStore } = require('../src/store');
(async () => {
  const keep = Number(process.env.KEEP_RECENT || 20);
  const store = createStore();
  if (!(await store.ready())) throw new Error('Redis not reachable');
  const before = await store.client.lLen('recent');
  await store.client.lTrim('recent', 0, keep - 1);
  const after = await store.client.lLen('recent');
  console.log(`${new Date().toISOString()} cleanup: recent votes ${before} -> ${after} (kept newest ${keep})`);
  await store.close();
})().catch((e) => { console.error('cleanup failed:', e.message); process.exit(1); });
