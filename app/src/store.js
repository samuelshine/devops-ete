// Vote storage. Uses Redis when REDIS_HOST is set (shared by all pods),
// otherwise keeps votes in this pod's memory.
const { createClient } = require('redis');

const ANIMALS = ['cats', 'dogs'];

function memoryStore() {
  const votes = { cats: 0, dogs: 0 };
  const recent = [];
  return {
    kind: 'memory',
    async ready() { return true; },
    async vote(animal, pod) {
      votes[animal] += 1;
      recent.unshift({ animal, pod, at: Date.now() });
      recent.length = Math.min(recent.length, 50);
      return { ...votes };
    },
    async counts() { return { ...votes }; },
    async recent(n = 10) { return recent.slice(0, n); },
    async close() {},
  };
}

function redisStore({ host, port, password }) {
  const client = createClient({ socket: { host, port: Number(port || 6379), reconnectStrategy: (n) => Math.min(n * 200, 3000) }, password });
  client.on('error', () => {}); // readiness probe reports the state
  const connecting = client.connect().catch(() => {});
  return {
    kind: 'redis',
    client,
    async ready() { await connecting; return client.isReady && (await client.ping()) === 'PONG'; },
    async vote(animal, pod) {
      await client.multi()
        .hIncrBy('votes', animal, 1)
        .lPush('recent', JSON.stringify({ animal, pod, at: Date.now() }))
        .exec();
      return this.counts();
    },
    async counts() {
      const h = await client.hGetAll('votes');
      return { cats: Number(h.cats || 0), dogs: Number(h.dogs || 0) };
    },
    async recent(n = 10) { return (await client.lRange('recent', 0, n - 1)).map((s) => JSON.parse(s)); },
    async close() { await client.quit().catch(() => {}); },
  };
}

function createStore(env = process.env) {
  return env.REDIS_HOST
    ? redisStore({ host: env.REDIS_HOST, port: env.REDIS_PORT, password: env.REDIS_PASSWORD })
    : memoryStore();
}

module.exports = { ANIMALS, createStore, memoryStore };
