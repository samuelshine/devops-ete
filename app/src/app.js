const os = require('os');
const path = require('path');
const express = require('express');
const client = require('prom-client');
const { ANIMALS } = require('./store');

function config(env = process.env) {
  return {
    title: env.APP_TITLE || 'cats vs dogs',
    question: env.POLL_QUESTION || "the internet's oldest beef. pick a side.",
    env: env.APP_ENV || 'local',
    version: env.APP_VERSION || require('../package.json').version,
    pod: env.POD_NAME || os.hostname(),
    dbUser: env.DB_USER || null,
  };
}

function createApp(store, env = process.env) {
  const cfg = config(env);
  const app = express();
  const registry = new client.Registry();
  client.collectDefaultMetrics({ register: registry });
  registry.setDefaultLabels({ app: 'cats-vs-dogs' });

  const requests = new client.Counter({ name: 'http_requests_total', help: 'HTTP requests', labelNames: ['method', 'route', 'status'], registers: [registry] });
  const duration = new client.Histogram({ name: 'http_request_duration_seconds', help: 'HTTP request latency', labelNames: ['route'], buckets: [0.005, 0.01, 0.05, 0.1, 0.25, 0.5, 1, 2.5], registers: [registry] });
  const votes = new client.Counter({ name: 'cvd_votes_total', help: 'Votes cast through this pod', labelNames: ['animal'], registers: [registry] });
  new client.Gauge({ name: 'cvd_app_info', help: 'App version running in this pod', labelNames: ['version'], registers: [registry] }).set({ version: cfg.version }, 1);

  app.use(express.json());
  app.use((req, res, next) => {
    const end = duration.startTimer();
    res.on('finish', () => {
      const route = req.route ? req.route.path : (req.path.startsWith('/api') ? 'other' : 'static');
      requests.inc({ method: req.method, route, status: res.statusCode });
      end({ route });
    });
    res.set('X-Served-By', cfg.pod);
    next();
  });

  app.get('/healthz', (req, res) => res.json({ status: 'ok' }));
  app.get('/readyz', async (req, res) => {
    const ok = await store.ready().catch(() => false);
    res.status(ok ? 200 : 503).json({ ready: ok, storage: store.kind });
  });
  app.get('/metrics', async (req, res) => {
    res.set('Content-Type', registry.contentType);
    res.send(await registry.metrics());
  });

  app.get('/api/state', async (req, res, next) => {
    try {
      res.json({ ...cfg, storage: store.kind, counts: await store.counts(), recent: await store.recent(8) });
    } catch (e) { next(e); }
  });

  app.post('/api/vote', async (req, res, next) => {
    const animal = req.body && req.body.animal;
    if (!ANIMALS.includes(animal)) return res.status(400).json({ error: 'Vote for "cats" or "dogs".' });
    try {
      const counts = await store.vote(animal, cfg.pod);
      votes.inc({ animal });
      res.status(201).json({ counts, pod: cfg.pod });
    } catch (e) { next(e); }
  });

  // Burns CPU for the given milliseconds; used to simulate a resource problem.
  app.get('/api/burn', (req, res) => {
    const ms = Math.min(Number(req.query.ms) || 100, 2000);
    const until = Date.now() + ms;
    let x = 0;
    while (Date.now() < until) x += Math.sqrt(x + 1);
    res.json({ burnedMs: ms, pod: cfg.pod });
  });

  app.use(express.static(path.join(__dirname, '..', 'public')));

  app.use((err, req, res, _next) => {
    res.status(503).json({ error: 'Vote storage is unavailable. Try again in a moment.' });
  });
  return app;
}

module.exports = { createApp, config };
