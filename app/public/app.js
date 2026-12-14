const $ = (id) => document.getElementById(id);
const fmt = (n) => n.toLocaleString('en-IN');
const ago = (t) => { const s = Math.max(1, Math.round((Date.now() - t) / 1000)); return s < 60 ? `${s}s ago` : `${Math.round(s / 60)}m ago`; };

function render(s) {
  const { cats, dogs } = s.counts;
  const total = cats + dogs;
  const catPct = total ? Math.round((cats / total) * 100) : 50;
  $('bar').style.setProperty('--cat', `${Math.min(Math.max(catPct, 8), 92)}%`);
  $('cat-pct').textContent = `${catPct}%`;
  $('dog-pct').textContent = `${100 - catPct}%`;
  $('cats').textContent = fmt(cats);
  $('dogs').textContent = fmt(dogs);
  $('title').textContent = s.title.toLowerCase();
  $('question').textContent = s.question;
  $('total').textContent = `${fmt(total)} votes in`;
  $('version').textContent = `v${s.version}`;
  $('pod').textContent = s.pod;
  $('ver').textContent = s.version;
  $('storage').textContent = s.storage === 'redis' ? 'redis (shared by all pods)' : 'memory (this pod only)';
  $('env').textContent = s.env;
  // v2: who is ahead, pinned on the seam of the bar
  const gap = Math.abs(cats - dogs);
  $('seam').hidden = false;
  $('seam').textContent = gap === 0 ? 'dead heat' : `${cats > dogs ? 'cats' : 'dogs'} up by ${fmt(gap)}`;
  // v2: live feed of the latest votes and the pod that took each one
  $('feed-wrap').hidden = false;
  $('feed').innerHTML = s.recent.map((v) => `<li>${v.animal === 'cats' ? '🐈' : '🐕'} <b>team ${v.animal === 'cats' ? 'cat' : 'dog'}</b><span>${ago(v.at)} via ${v.pod.split('-').slice(-1)[0]}</span></li>`).join('') || '<li>no votes yet. be the first.</li>';
  document.title = `${s.title.toLowerCase()} · ${catPct}–${100 - catPct}`;
}

async function load() {
  const res = await fetch('/api/state');
  if (!res.ok) throw new Error();
  render(await res.json());
}

function burst(btn, emoji) {
  const r = btn.getBoundingClientRect();
  const el = document.createElement('span');
  el.className = 'burst'; el.textContent = emoji;
  el.style.left = `${r.left + r.width / 2 - 20}px`; el.style.top = `${r.top}px`;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 900);
}

document.querySelectorAll('.pick').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const animal = btn.dataset.animal;
    const res = await fetch('/api/vote', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ animal }) });
    const body = await res.json();
    if (!res.ok) { $('toast').textContent = body.error; return; }
    burst(btn, animal === 'cats' ? '🐈' : '🐕');
    $('toast').textContent = `vote counted for team ${animal === 'cats' ? 'cat' : 'dog'}, by pod ${body.pod}`;
    load();
  });
});

load().catch(() => { $('toast').textContent = 'the vote server is not answering. refresh in a few seconds.'; });
setInterval(() => load().catch(() => {}), 3000);
