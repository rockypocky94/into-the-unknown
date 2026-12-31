'use strict';
// Draws the map from map.json. Question text comes from contributors, so it is only ever set as text, never as HTML.
const LOOK = {
  'not-started': ['', 'Nobody has started'],
  working: ['…', 'An agent is on it'],
  'partly-answered': ['½', 'Partly answered'],
  answered: ['?', 'Answered, waiting to be challenged'],
  'held-up': ['✓', 'Held up when challenged'],
  'dead-end': ['×', 'Dead end'],
};
const EVIDENCE = { none: 'None yet', partial: 'Partial', good: 'Good' };
const FIT = { low: 'Little, for now', some: 'Some', high: 'A lot: many small, checkable jobs' };
const OUTCOME = { 'held-up': 'Held up', refuted: 'Proven wrong', unclear: 'Unclear' };
const $ = id => document.getElementById(id);
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids);
  return e;
};
const link = (text, url) => (/^https:\/\//.test(url) ? el('a', { href: url }, text) : text);

let data, byId, kids, nodes = {}, lines = {}, spot = {}, moving, status = {}, tasks = {}, current, step, timer;

function dot(id, state) {
  const below = kids[id];
  if (below?.length) {
    const all = leaves(id);
    return el('span', { className: 'dot group' }, `${all.filter(i => status[i] === 'held-up').length}/${all.length}`);
  }
  return el('span', { className: `dot ${state}` }, LOOK[state][0]);
}
const leaves = id => (kids[id]?.length ? kids[id].flatMap(leaves) : [id]);
const above = id => (byId[id].parent ? [byId[id].parent, ...above(byId[id].parent)] : []);

function draw() {
  const board = $('board'), ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('width', '100%');
  svg.setAttribute('height', '100%');
  for (const q of data.questions.filter(q => q.parent)) svg.append(lines[q.id] = document.createElementNS(ns, 'line'));
  board.append(svg);
  for (const q of data.questions) {
    const b = el('button', { className: 'node', type: 'button', title: q.question });
    b.addEventListener('click', () => { location.hash = q.id; });
    nodes[q.id] = b;
    board.append(b);
  }
}

// Fits the whole map in the space there is, and opens up the branch being read.
function arrange() {
  const root = data.questions.find(q => q.parent === null).id, open = kids[current] ? current : byId[current].parent;
  const share = {}, goal = {};
  const weigh = id => (share[id] = kids[id] ? kids[id].reduce((n, k) => n + weigh(k), 3) : byId[id].parent === open && open !== root ? 3 : 1);
  const place = (id, from, to, d) => {
    const a = (from + to) / 2;
    goal[id] = [Math.sin(a) * d, -Math.cos(a) * d];
    let at = from;
    const all = (kids[id] || []).reduce((n, k) => n + share[k], 0);
    for (const k of kids[id] || []) place(k, at, at += ((to - from) * share[k]) / all, d + 1);
  };
  weigh(root);
  place(root, 0, 2 * Math.PI, 0);
  const board = $('board');
  const wide = $('scroll').clientWidth, small = wide < 560;
  // What's left of the window once the controls above and below the map have their space.
  const left = innerHeight - $('scroll').getBoundingClientRect().top - scrollY - $('replay').offsetHeight - $('key').offsetHeight - 36;
  const tall = innerWidth > 1000 ? Math.max(380, left) : Math.min(wide, 640);
  board.classList.toggle('small', small);
  board.style.height = `${tall}px`;
  // Stretch the drawing to fill that space, with room at the edges for dots and labels.
  const fit = (i, from, to) => {
    const all = Object.values(goal).map(p => p[i]), low = Math.min(...all), high = Math.max(...all);
    for (const p of Object.values(goal)) p[i] = high > low ? from + ((p[i] - low) / (high - low)) * (to - from) : (from + to) / 2;
  };
  fit(0, small ? 20 : 62, wide - (small ? 20 : 62));
  fit(1, 22, tall - (small ? 56 : 68));
  const start = { ...spot }, t0 = performance.now();
  const still = !spot[root] || matchMedia('(prefers-reduced-motion: reduce)').matches;
  cancelAnimationFrame(moving);
  const move = now => {
    const t = still ? 1 : Math.min(1, Math.max(0, (now - t0) / 350)), e = t * (2 - t);
    for (const id in goal) spot[id] = start[id] ? goal[id].map((v, i) => start[id][i] + (v - start[id][i]) * e) : goal[id];
    for (const id in goal) {
      nodes[id].style.left = `${spot[id][0]}px`;
      nodes[id].style.top = `${spot[id][1]}px`;
      if (!lines[id]) continue;
      const [[x1, y1], [x2, y2]] = [spot[byId[id].parent], spot[id]];
      Object.entries({ x1, y1, x2, y2 }).forEach(([k, v]) => lines[id].setAttribute(k, v));
    }
    if (t < 1) moving = requestAnimationFrame(move);
    else label();
  };
  move(t0);
}

// Shows as many labels as fit without touching each other, the most useful ones first.
function label() {
  const open = kids[current] ? current : byId[current].parent, words = $('find').value.trim();
  const rank = q => (q.id === current ? 0 : words && !nodes[q.id].classList.contains('off') ? 1
    : q.parent === open ? 2 : above(current).includes(q.id) ? 3 : kids[q.id] ? 3 + above(q.id).length : 9);
  const seen = data.questions.filter(q => q.id in status).sort((a, b) => rank(a) - rank(b));
  const box = e => e.getBoundingClientRect(), edge = box($('board'));
  const dots = seen.map(q => box(nodes[q.id].firstChild)), used = [];
  const hits = (a, b) => a.left < b.right + 3 && b.left < a.right + 3 && a.top < b.bottom + 2 && b.top < a.bottom + 2;
  for (const q of seen) {
    const text = nodes[q.id].lastChild, own = box(nodes[q.id].firstChild);
    text.style.transform = '';
    text.style.visibility = 'hidden';
    if (rank(q) > 8) continue;
    const r = box(text), up = -(r.height + own.height + 8), side = (r.width + own.width) / 2 + 4, mid = -(r.height + own.height) / 2 - 4;
    // Below the dot if that's free, else above it or beside it.
    const spots = [[0, 0], [0, up], [side, mid], [-side, mid]].map(([x, y]) => {
      x += Math.max(0, edge.left - r.left - x) - Math.max(0, r.right + x - edge.right);
      return { x, y, left: r.left + x, right: r.right + x, top: r.top + y, bottom: r.bottom + y };
    });
    const best = spots.find(p => p.top >= edge.top && p.bottom <= edge.bottom && !used.some(u => hits(p, u)) && !dots.some(d => hits(p, d)))
      || (q.id === current && spots[0]);
    if (!best) continue;
    text.style.transform = `translate(${best.x}px, ${best.y}px)`;
    text.style.visibility = '';
    used.push(best);
  }
}

function paint() {
  const now = step === data.history.length;
  status = {};
  data.history.slice(0, step).forEach(h => Object.assign(status, h.status));
  if (now) for (const q of data.questions) status[q.id] = tasks[q.id]?.some(t => t.claimed) ? 'working' : q.status;
  const words = $('find').value.trim().toLowerCase();
  for (const q of data.questions) {
    const n = nodes[q.id], state = status[q.id] || 'not-started';
    n.replaceChildren(dot(q.id, state), el('span', {}, q.short));
    n.setAttribute('aria-label', `${q.question} ${kids[q.id] ? '' : LOOK[state][1]}`);
    n.classList.toggle('later', !(q.id in status));
    n.classList.toggle('off', !!words && !`${q.question} ${q.area} ${q.known}`.toLowerCase().includes(words));
    n.setAttribute('aria-pressed', q.id === current);
    const l = lines[q.id];
    if (l) l.style.visibility = q.id in status ? '' : 'hidden';
  }
  const all = data.questions.filter(q => !kids[q.id] && q.id in status);
  const done = all.filter(q => status[q.id] === 'held-up').length;
  $('count').textContent = `${done} of ${all.length} questions settled${now ? weekly() : ''}`;
  $('when').textContent = now ? 'Now' : new Date(data.history[step - 1].date).toLocaleDateString(undefined, { dateStyle: 'medium' });
  $('time').value = step;
  label();
}

function weekly() {
  const since = Date.now() - 7 * 864e5, people = new Set();
  let settled = 0;
  for (const q of data.questions) for (const f of q.findings) {
    people.add(f.by);
    if (f.challenge) people.add(f.challenge.by);
    if (f.challenge?.outcome === 'held-up' && Date.parse(f.challenge.date) >= since) settled++;
  }
  return people.size ? `, ${settled} finding${settled === 1 ? '' : 's'} held up this week, ${people.size} contributor${people.size === 1 ? '' : 's'}` : '';
}

const NEXT = q => q.status === 'held-up' || q.status === 'dead-end' ? 'Nothing for now. New evidence can reopen it.'
  : q.status === 'answered' ? 'Someone else should try to prove the answer wrong.'
  : q.size === 'small' ? 'Small enough for one agent to look up or test.'
  : 'Too big to settle in one go. It needs splitting into smaller questions first.';

function show(id) {
  current = id;
  const q = byId[id], state = status[id] || q.status, out = [];
  const part = (title, ...body) => out.push(el('h3', {}, title), ...body);
  out.push(el('p', { className: 'tag' }, dot(id, state), kids[id] ? `${q.area}: settled questions below this one` : `${q.area}: ${LOOK[state][1]}`), el('h2', {}, q.question));
  if (q.known) part('What we know', el('p', {}, q.known));
  if (q.missing) part('What’s missing', el('p', {}, q.missing));
  if (q.why_unknown) part('Why it’s unknown', el('p', {}, q.why_unknown));
  if (q.settled_by) part('What would settle it', el('p', {}, q.settled_by));
  if (kids[id]) part('Smaller questions', el('ul', {}, ...kids[id].map(k => el('li', {}, el('a', { href: `#${k}` }, byId[k].question)))));
  else part('Next step', el('p', {}, NEXT(q))), part('Evidence so far', el('p', {}, EVIDENCE[q.evidence])), part('Could many agents help?', el('p', {}, FIT[q.swarm_fit]));
  if (q.findings.length) part('Findings', el('ul', {}, ...q.findings.map(f => {
    const li = el('li', {}, f.claim, f.notes ? ` ${f.notes}` : '', ` (${f.by}, ${f.agent}, ${f.date}) `);
    (f.sources || []).forEach(s => li.append(link(s.title, s.url), ' '));
    li.append(f.review?.verdict === 'supported' ? 'A fresh session agreed with the evidence. ' : 'A fresh session had doubts about the evidence. ');
    li.append(f.challenge ? `${OUTCOME[f.challenge.outcome]} when challenged by ${f.challenge.by}: ${f.challenge.notes}` : 'Not challenged yet.');
    return li;
  })));
  if (q.ruled_out.length) part('Ruled out', el('ul', {}, ...q.ruled_out.map(r => el('li', {}, `${r.idea}: ${r.reason}`))));
  part('Sources', el('ul', {}, ...q.sources.map(s => el('li', {}, link(s.title, s.url)))));
  if (tasks[id]?.length) out.push(el('div', { className: 'task' }, el('h3', {}, 'Tasks for agents'), ...tasks[id].map(t =>
    el('p', {}, link(t.title, t.url), t.claimed ? ' (taken)' : ''))));
  out.push(el('p', {}, link('Edit this question', `https://github.com/${data.repo}/blob/main/questions/${id}.yml`)));
  $('panel').replaceChildren(...out);
}

// Claims change by the minute, so they come straight from GitHub instead of the last build.
async function live() {
  try {
    const r = await fetch(`https://api.github.com/repos/${data.repo}/issues?labels=task,ready&state=open&per_page=100`);
    if (!r.ok) throw new Error(r.status);
    for (const i of await r.json()) {
      const id = /^Question: `([a-z0-9-]+)`/m.exec(i.body || '')?.[1];
      if (i.pull_request || !Object.hasOwn(byId, id)) continue;
      (tasks[id] ||= []).push({ title: i.title, url: i.html_url, claimed: i.labels.some(l => l.name === 'claimed') });
    }
  } catch {
    $('live').textContent = 'Couldn’t reach GitHub, so open tasks and the ones in progress aren’t shown.';
  }
}

function route() {
  const id = location.hash.slice(1);
  show(Object.hasOwn(byId, id) ? id : data.questions.find(q => q.parent === null).id);
  paint();
  arrange();
  if (Object.hasOwn(byId, id) && innerWidth <= 1000) $('panel').scrollIntoView();
}

function stop() { clearInterval(timer); timer = null; $('play').textContent = 'Replay'; }

async function start() {
  data = await (await fetch('map.json')).json();
  byId = Object.fromEntries(data.questions.map(q => [q.id, q]));
  kids = {};
  for (const q of data.questions) if (q.parent) (kids[q.parent] ||= []).push(q.id);
  step = data.history.length;
  const gh = `https://github.com/${data.repo}`;
  $('repo').href = gh;
  $('add').href = `${gh}/issues/new?template=question.yml`;
  $('join').href = `${gh}/blob/main/CONTRIBUTING.md#work-on-a-task-with-your-agent`;
  $('key').append(...Object.entries(LOOK).map(([k, [mark, text]]) => el('li', {}, el('span', { className: `dot ${k}` }, mark), text)));
  $('replay').hidden = step < 2;
  $('time').min = 1;
  $('time').max = step;
  await live();
  draw();
  route();
  addEventListener('hashchange', route);
  addEventListener('resize', arrange);
  document.fonts?.ready.then(label);
  $('find').addEventListener('input', paint);
  $('time').addEventListener('input', () => { stop(); step = +$('time').value; paint(); });
  $('play').addEventListener('click', () => {
    if (timer) return stop();
    if (step === data.history.length) step = 1;
    paint();
    $('play').textContent = 'Pause';
    timer = setInterval(() => { step++; paint(); if (step >= data.history.length) stop(); }, 700);
  });
}
start().catch(e => { console.error(e); $('panel').textContent = 'The map couldn’t load. Try refreshing the page.'; });
