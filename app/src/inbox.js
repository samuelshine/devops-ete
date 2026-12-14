// Alert inbox: Alertmanager webhook receiver for the operations team.
// POST /alerts stores notifications, GET / shows them, GET /api/alerts returns JSON.
const express = require('express');
const app = express();
app.use(express.json({ limit: '1mb' }));
const inbox = [];
app.post('/alerts', (req, res) => {
  const n = req.body || {};
  for (const a of n.alerts || []) {
    const item = { received: new Date().toISOString(), status: a.status, name: a.labels.alertname, severity: a.labels.severity,
      summary: (a.annotations || {}).summary, description: (a.annotations || {}).description, startsAt: a.startsAt, receiver: n.receiver };
    inbox.unshift(item);
    console.log(`[${item.received}] ${item.status.toUpperCase()} ${item.name} (${item.severity}): ${item.summary}`);
  }
  inbox.length = Math.min(inbox.length, 100);
  res.sendStatus(200);
});
app.get('/api/alerts', (req, res) => res.json(inbox));
app.get('/healthz', (req, res) => res.send('ok'));
const esc = (s) => String(s || '').replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
app.get('/', (req, res) => {
  const firing = inbox.filter((a) => a.status === 'firing').length;
  res.send(`<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><title>ops alert inbox</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,800&display=swap" rel="stylesheet">
<style>body{font-family:'Bricolage Grotesque',system-ui;background:#eef0ff;color:#15131f;max-width:1000px;margin:0 auto;padding:32px 24px}
h1{font-size:3rem;letter-spacing:-.04em;margin:0}p{font-size:1.1rem}
.a{border:3px solid #15131f;border-radius:18px;background:#fff;padding:14px 18px;margin:12px 0;box-shadow:5px 5px 0 #15131f}
.s{display:inline-block;padding:2px 12px;border:3px solid #15131f;border-radius:99px;font-weight:800;margin-right:8px}
.firing .s{background:#ff7a1a;color:#fff}.resolved .s{background:#c6f432}.a b{font-size:1.2rem}.m{opacity:.65;font-size:.9rem}</style>
<h1>ops alert inbox</h1><p>notifications from alertmanager for the cats vs dogs app. ${inbox.length} received, ${firing} firing.</p>
${inbox.length ? inbox.map((a) => `<div class="a ${a.status}"><span class="s">${a.status}</span><b>${esc(a.name)}</b> <span class="m">severity ${esc(a.severity)}</span>
<div>${esc(a.summary)}</div><div class="m">${esc(a.description)}</div><div class="m">received ${a.received} via receiver ${esc(a.receiver)}</div></div>`).join('') : '<p>no alerts yet. all quiet.</p>'}`);
});
app.listen(Number(process.env.PORT || 3000), () => console.log('alert inbox listening'));
