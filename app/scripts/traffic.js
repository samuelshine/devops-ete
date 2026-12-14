// Traffic generator: N workers vote and load the page for SECONDS; BURN_MS adds CPU work per request.
const target = process.env.TARGET || 'http://cats-vs-dogs';
const workers = Number(process.env.WORKERS || 10);
const seconds = Number(process.env.SECONDS || 120);
const burn = Number(process.env.BURN_MS || 0);
const end = Date.now() + seconds * 1000;
let ok = 0, failed = 0;
async function worker() {
  while (Date.now() < end) {
    const animal = Math.random() < 0.52 ? 'dogs' : 'cats';
    const reqs = [fetch(`${target}/api/vote`, { method: 'POST', headers: { 'Content-Type': 'application/json', Connection: 'close' }, body: JSON.stringify({ animal }) }),
                  fetch(`${target}/api/state`, { headers: { Connection: 'close' } })];
    if (burn) reqs.push(fetch(`${target}/api/burn?ms=${burn}`, { headers: { Connection: 'close' } }));
    for (const r of await Promise.allSettled(reqs)) (r.status === 'fulfilled' && r.value.ok) ? ok++ : failed++;
  }
}
const t = setInterval(() => console.log(`${new Date().toISOString()} ok=${ok} failed=${failed}`), 10000);
Promise.all(Array.from({ length: workers }, worker)).then(() => { clearInterval(t); console.log(`done: ok=${ok} failed=${failed}`); });
