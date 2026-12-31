'use strict';
// Draws the map from map.json. Question text comes from contributors, so it is only ever set as text, never as HTML.
const LOOK = {
  'not-started': 'Nobody has started',
  working: 'An agent is on it',
  'partly-answered': 'Partly answered',
  answered: 'Answered, waiting to be challenged',
  'held-up': 'Held up when challenged',
  'dead-end': 'Dead end',
};
const KEY = { 'not-started': 'Not started', working: 'In progress', 'partly-answered': 'Partly answered', answered: 'Answered', 'held-up': 'Held up', 'dead-end': 'Dead end' };
const EVIDENCE = { none: 'None yet', partial: 'Partial', good: 'Good' };
const FIT = { low: 'Little, for now', some: 'Some', high: 'A lot: many small, checkable jobs' };
const OUTCOME = { 'held-up': 'Held up', refuted: 'Proven wrong', unclear: 'Unclear' };
// Topics in the order they go around the map. Each keeps its color; new topics go last and take the next one.
const TOPICS = ['learning', 'inside-a-model', 'measuring-ai', 'safety', 'reasoning', 'data-and-memory'];
const COLORS = 8;

const $ = id => document.getElementById(id);
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids);
  return e;
};
const svg = (tag, attrs = {}, ...kids) => {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  e.append(...kids);
  return e;
};
const link = (text, url) => (/^https:\/\//.test(url) ? el('a', { href: url }, text) : text);
const small = matchMedia('(max-width: 820px)'), calm = matchMedia('(prefers-reduced-motion: reduce)');

let data, byId, kids = {}, root, order, spot = {}, parts = {}, rows = {}, status = {}, tasks = {}, current = null, over = null, step, timer, listTop = 0;

const above = id => (byId[id].parent ? [byId[id].parent, ...above(byId[id].parent)] : []);
const walk = id => [id, ...(kids[id] || []).flatMap(walk)];
const topicOf = id => [id, ...above(id)].at(-2);
const color = id => (id === root ? '' : `c${kids[root].indexOf(topicOf(id)) % COLORS}`);
const words = () => $('find').value.trim().toLowerCase();
const matches = q => `${q.question} ${q.short} ${q.area} ${q.known}`.toLowerCase().includes(words());

// What goes inside a dot: empty, dots, half, or full with a sign. Drawn around 0,0 for a circle of radius r.
function mark(state, r) {
  const full = () => svg('circle', { class: 'mark', r }), line = (d, on) => svg('path', { class: `mark-line${on ? ' on' : ''}`, d, transform: `scale(${r / 7})` });
  return {
    working: () => [-.48, 0, .48].map(x => svg('circle', { class: 'mark', cx: x * r, r: r * .17 })),
    'partly-answered': () => [svg('path', { class: 'mark', d: `M${-r} 0a${r} ${r} 0 0 0 ${2 * r} 0z` })],
    answered: () => [full(), line('M-1.9 -1.7a1.9 1.9 0 1 1 2.7 1.8q-.8 .4 -.8 1.3M0 3.6v.1', true)],
    'held-up': () => [full(), line('M-3 .3l2 2l4 -4.4', true)],
    'dead-end': () => [line('M-2.4 -2.4l4.8 4.8M2.4 -2.4l-4.8 4.8')],
  }[state]?.() || [];
}
const icon = state => svg('svg', { class: 'icon', viewBox: '-9 -9 18 18', role: 'img', 'aria-label': LOOK[state] }, svg('circle', { class: 'ring', r: 7 }), ...mark(state, 7));

// Questions with nothing below them sit on the outer ring, evenly spaced, with a gap between topics.
function layout() {
  const leaves = walk(root).filter(id => !kids[id]).length, deepest = Math.max(...order.map(id => above(id).length), 2);
  const gap = .9, turn = Math.PI * 2 / (leaves + kids[root].length * gap), ring = d => 165 + (385 - 165) * (d - 1) / (deepest - 1) * .94;
  let at = -Math.PI / 2 + turn / 2;
  const put = (id, d) => {
    let a;
    if (kids[id]) { const all = kids[id].map(k => put(k, d + 1)); a = (all[0] + all.at(-1)) / 2; } else { a = at; at += turn; }
    const r = kids[id] ? ring(d) : 385;
    spot[id] = { a, r, x: 500 + Math.cos(a) * r, y: 500 + Math.sin(a) * r };
    return a;
  };
  for (const id of kids[root]) { const from = at; put(id, 1); spot[id].middle = (from + at - turn) / 2; spot[id].width = at - from; at += turn * gap; }
  spot[root] = { a: 0, r: 0, x: 500, y: 500 };
  return Math.min(1, turn * 385 / 42); // smaller dots when the ring gets crowded
}
const polar = (a, r) => `${(500 + Math.cos(a) * r).toFixed(1)} ${(500 + Math.sin(a) * r).toFixed(1)}`;

function draw() {
  const scale = layout(), lines = svg('g'), dots = svg('g'), names = svg('g'), arcs = svg('defs'), hits = [];
  for (const id of order) {
    const p = spot[id], topic = byId[id].parent === root;
    const hit = el('button', { className: 'hit', type: 'button', onclick: () => (topic || id === root ? openTopic(id) : open(id)) });
    hit.setAttribute('aria-label', byId[id].question);
    hit.style.left = `${p.x / 10}%`;
    hit.style.top = `${p.y / 10}%`;
    watch(hit, id);
    hits.push(hit);
    parts[id] = { hit };
    if (id === root) { hit.style.width = hit.style.height = '11.6%'; continue; }
    const up = spot[byId[id].parent], bend = (p.r + up.r) / 2, from = up.r ? up.a : p.a;
    const line = svg('path', { class: `branch ${color(id)}`, d: `M${polar(from, up.r)}C${polar(from, bend)} ${polar(p.a, bend)} ${polar(p.a, p.r)}` });
    const r = topic ? 19 : (kids[id] ? 17 : 13) * scale, inside = svg('g');
    const dot = svg('g', { class: `dot ${color(id)}`, transform: `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)})` }, svg('circle', { class: 'halo', r: r + 15 }), svg('circle', { class: 'ring', r }), inside);
    Object.assign(parts[id], { line, dot, inside, r });
    lines.append(line);
    dots.append(dot);
    if (topic) {
      // the name follows the ring, and turns over in the lower half so that it never reads upside down
      const low = Math.sin(p.middle) > 0, R = low ? 446 : 420, half = Math.max(.3, p.width / 2), a = p.middle - half, b = p.middle + half;
      arcs.append(svg('path', { id: `arc-${id}`, d: low ? `M${polar(b, R)}A${R} ${R} 0 0 0 ${polar(a, R)}` : `M${polar(a, R)}A${R} ${R} 0 0 1 ${polar(b, R)}` }));
      names.append(parts[id].name = svg('text', { class: `name ${color(id)}` }, svg('textPath', { href: `#arc-${id}`, startOffset: '50%' }, byId[id].short)));
    }
  }
  const center = byId[root].short.split(' '), cut = Math.ceil(center.length / 2);
  const core = [svg('circle', { class: 'core', cx: 500, cy: 500, r: 58 }), ...[center.slice(0, cut), center.slice(cut)].map((t, i) => svg('text', { class: 'core-text', x: 500, y: 494 + i * 27 }, t.join(' ')))];
  $('map').append(svg('svg', { viewBox: '0 0 1000 1000', 'aria-hidden': 'true' }, arcs, lines, dots, ...core, names), ...hits, el('div', { id: 'tip', hidden: true }));
}

// Pointing at a dot, or at its question in the list, traces it on the map.
function watch(e, id) {
  const on = () => { over = id; trace(); }, off = () => { if (over === id) { over = null; trace(); } };
  e.addEventListener('pointerenter', ev => { if (ev.pointerType === 'mouse') on(); });
  e.addEventListener('pointerleave', off);
  e.addEventListener('focus', () => { if (e.matches(':focus-visible')) on(); });
  e.addEventListener('blur', off);
}

function trace() {
  const id = over || current, found = !id && words() ? order.filter(i => i in status && matches(byId[i])) : null;
  const focus = found || (id && id !== root ? [id] : null), path = new Set((focus || []).flatMap(i => [i, ...above(i)]));
  $('map').classList.toggle('trace', !!focus);
  for (const i of order) {
    const p = parts[i], lit = path.has(i) || (!found && above(i).includes(id));
    p.line?.classList.toggle('path', path.has(i));
    for (const e of [p.line, p.dot, p.name]) e?.classList.toggle('lit', lit);
    p.dot?.classList.toggle('here', i === id);
    rows[i]?.classList.toggle('here', i === over);
  }
  const tip = $('tip'), p = over && spot[over];
  tip.hidden = !p || over === current || above(over).length < 2;
  if (!tip.hidden) {
    const up = p.y < spot[byId[over].parent].y, off = parts[over].r + 8, edge = small.matches ? 20 : 14;
    tip.textContent = byId[over].short;
    tip.classList.toggle('up', up);
    tip.style.left = `${Math.max(edge, Math.min(100 - edge, p.x / 10))}%`;
    tip.style.top = `${(p.y + (up ? -off : off)) / 10}%`;
  }
  $('path').className = id ? color(id) : '';
  $('path').replaceChildren(...(id ? steps([...above(id).reverse(), id]) : [el('span', { className: 'hint' }, found ? 'Press Enter to open the first match.' : 'Point at a dot or a question to trace it back to the center.')]));
}
const steps = ids => ids.map(id => el('button', { className: 'step', type: 'button', onclick: () => open(id) }, byId[id].short));

function paint() {
  const now = step === data.history.length;
  status = {};
  data.history.slice(0, step).forEach(h => Object.assign(status, h.status));
  if (now) for (const q of data.questions) status[q.id] = tasks[q.id]?.some(t => t.claimed) ? 'working' : q.status;
  for (const id of order) {
    const p = parts[id], there = id in status;
    p.hit.hidden = !there;
    if (!p.dot) continue;
    for (const e of [p.line, p.dot, p.name]) if (e) e.style.display = there ? '' : 'none';
    p.inside.replaceChildren(...mark(status[id], p.r));
  }
  $('when').textContent = now ? 'Now' : new Date(data.history[step - 1].date).toLocaleDateString(undefined, { dateStyle: 'medium' });
  $('time').value = step;
  if (current) page(); else list();
  trace();
}

const count = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

function list() {
  const there = order.filter(id => id in status), found = words() ? there.filter(id => matches(byId[id])) : there;
  const having = s => there.filter(id => status[id] === s).length;
  rows = {};
  const head = el('div', { className: 'in' });
  if (words()) head.append(el('h2', { className: 'all' }, found.length ? `${count(found.length, 'question matches', 'questions match')}` : 'No questions match'));
  else {
    const about = [count(there.length, 'question'), `${having('held-up') || 'none'} settled`, `${having('answered') + having('partly-answered')} with findings`, having('working') && `${having('working')} being worked on`, people()];
    head.append(el('h2', { className: 'all' }, byId[root].question), el('p', { className: 'quiet' }, `${about.filter(Boolean).join(', ')}.`), el('a', { className: 'act', href: `https://github.com/${data.repo}/issues/new?template=question.yml` }, 'Suggest a question'));
  }
  const item = (id, cls, ...body) => {
    const b = el('button', { className: cls, type: 'button', onclick: () => open(id) }, ...body);
    watch(b, id);
    return rows[id] = b;
  };
  const bands = kids[root].filter(t => walk(t).some(id => found.includes(id))).map(t => {
    const band = el('div', { className: `band ${color(t)}` }, item(t, 'topic', byId[t].question));
    band.dataset.topic = t;
    for (const id of walk(t).slice(1)) if (found.includes(id)) band.append(el('div', { className: `d${Math.min(3, above(id).length - 2)}` }, item(id, `row${kids[id] ? ' big' : ''}`, icon(status[id]), byId[id].short)));
    return band;
  });
  const foot = el('div', { className: 'in foot' }, ...(live.failed ? [el('p', {}, 'Couldn’t reach GitHub, so open tasks and the ones in progress aren’t shown.')] : []),
    el('p', {}, 'Drafted with AI and open to correction. Everything here is free to reuse with credit. ', link('See the project on GitHub', `https://github.com/${data.repo}`)));
  $('read').className = '';
  $('read').replaceChildren(head, ...bands, foot);
}

function people() {
  const all = new Set(data.questions.flatMap(q => q.findings.flatMap(f => [f.by, f.challenge?.by])).filter(Boolean));
  return all.size && count(all.size, 'contributor');
}

const NEXT = q => q.status === 'held-up' || q.status === 'dead-end' ? 'Nothing for now. New evidence can reopen it.'
  : q.status === 'answered' ? 'Someone else should try to prove the answer wrong.'
  : q.size === 'small' ? 'Small enough for one agent to look up or test.'
  : 'Too big to settle in one go. It needs splitting into smaller questions first.';

function finding(f) {
  const agreed = f.review?.verdict === 'supported' ? 'A fresh session agreed with the evidence.' : 'A fresh session had doubts about the evidence.';
  const challenge = f.challenge ? `${OUTCOME[f.challenge.outcome]} when challenged by ${f.challenge.by}: ${f.challenge.notes}` : 'Not challenged yet.';
  return el('div', { className: 'finding' }, el('p', {}, f.claim), el('p', {}, `${agreed} ${challenge}`),
    el('details', {}, el('summary', {}, 'Details and evidence'), ...(f.notes ? [el('p', { className: 'notes' }, f.notes.trim())] : []),
      el('ul', {}, ...(f.sources || []).map(s => el('li', {}, link(s.title, s.url), s.quote ? `: “${s.quote}”` : ''))), el('p', {}, `By ${f.by} with ${f.agent}, ${f.date}`)));
}

function page() {
  const id = current, q = byId[id], state = status[id] || q.status, out = [], all = order.filter(i => i in status), at = all.indexOf(id);
  const part = (title, ...body) => out.push(el('h3', {}, title), ...body), text = (title, t) => { if (t) part(title, el('p', {}, t)); };
  const pill = (label, go) => el('button', { className: 'pill', type: 'button', onclick: go }, label);
  out.push(el('div', { className: 'bar' }, pill('All questions', () => open(null)), pill('Previous', () => open(all.at(at - 1))), pill('Next', () => open(all[(at + 1) % all.length]))));
  if (q.parent) out.push(el('nav', { className: 'trail', ariaLabel: 'Branches above this question' }, ...steps(above(id).reverse())));
  out.push(el('h2', { tabIndex: -1 }, q.question), el('p', { className: 'quiet state' }, icon(state), LOOK[state]));
  text('What we know', q.known);
  text('What we don’t know', q.missing);
  text('Why it’s unknown', q.why_unknown);
  text('What would settle it', q.settled_by);
  if (tasks[id]?.length) out.push(el('div', { className: 'task' }, el('h3', {}, 'Tasks for agents'), ...tasks[id].map(t => el('p', {}, link(t.title, t.url), t.claimed ? ' (taken)' : ''))));
  if (kids[id]) part('Smaller questions', ...kids[id].filter(k => k in status).map(k => { const b = el('button', { className: 'go', type: 'button', onclick: () => open(k) }, byId[k].question); watch(b, k); return b; }));
  else { text('Next step', NEXT(q)); text('Evidence so far', EVIDENCE[q.evidence]); text('Could many agents help?', FIT[q.swarm_fit]); }
  if (q.findings.length) part('Findings', ...q.findings.map(finding));
  if (q.ruled_out.length) part('Ruled out', el('ul', {}, ...q.ruled_out.map(r => el('li', {}, `${r.idea}: ${r.reason}`))));
  if (q.sources.length) part('Sources', el('ul', {}, ...q.sources.map(s => el('li', {}, link(s.title, s.url)))));
  out.push(el('p', { className: 'act' }, link('Edit this question', `https://github.com/${data.repo}/blob/main/questions/${id}.yml`)));
  rows = {};
  $('read').className = color(id);
  $('read').replaceChildren(el('div', { className: 'in' }, ...out));
}

// The open question is in the address, so it can be shared and the Back button works.
function open(id) {
  if (id) location.hash = id;
  else { history.pushState(null, '', location.pathname + location.search); route(); }
}
function route() {
  const id = location.hash.slice(1), next = Object.hasOwn(byId, id) ? id : null, was = current;
  if (!was && next) listTop = small.matches ? scrollY : $('read').scrollTop;
  current = next;
  over = null;
  paint();
  if (was === next) return;
  if (small.matches) next ? $('read').scrollIntoView() : scrollTo(0, listTop);
  else $('read').scrollTop = next ? 0 : listTop;
  if (next) $('read').querySelector('h2').focus({ preventScroll: true });
}
function openTopic(id) {
  $('find').value = '';
  if (current) open(null); else paint();
  const band = $('read').querySelector(`[data-topic="${id}"]`) || $('read').firstChild;
  band.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' });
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
    live.failed = true;
  }
}

function stop() { clearInterval(timer); timer = null; $('play').textContent = 'Replay'; }

async function start() {
  data = await (await fetch('map.json')).json();
  for (const q of data.questions) if (q.parent) (kids[q.parent] ||= []).push(q.id);
  root = data.questions.find(q => q.parent === null).id;
  kids[root] ||= [];
  const place = id => (TOPICS.includes(id) ? TOPICS.indexOf(id) : TOPICS.length);
  kids[root].sort((a, b) => place(a) - place(b));
  order = walk(root);
  // One map shows one subject: the root question in the middle and everything below it.
  data.questions = data.questions.filter(q => order.includes(q.id));
  byId = Object.fromEntries(data.questions.map(q => [q.id, q]));
  step = data.history.length;
  $('join').href = `https://github.com/${data.repo}/blob/main/CONTRIBUTING.md#work-on-a-task-with-your-agent`;
  $('key').append(...Object.keys(LOOK).map(k => el('li', {}, icon(k), KEY[k])));
  $('replay').hidden = step < 2;
  $('time').max = step;
  draw();
  route();
  live().then(() => { if (step === data.history.length) paint(); });
  addEventListener('hashchange', route);
  addEventListener('popstate', () => { if (!location.hash) route(); });
  $('find').addEventListener('input', () => { if (current) open(null); $('read').scrollTop = 0; paint(); });
  $('find').addEventListener('keydown', e => {
    const first = e.key === 'Enter' && words() && order.find(id => id in status && matches(byId[id]));
    if (first) open(first);
  });
  $('time').addEventListener('input', () => { stop(); step = +$('time').value; paint(); });
  $('play').addEventListener('click', () => {
    if (timer) return stop();
    if (step === data.history.length) step = 1;
    paint();
    $('play').textContent = 'Pause';
    timer = setInterval(() => { step++; paint(); if (step >= data.history.length) stop(); }, 700);
  });
}
start().catch(e => { console.error(e); $('read').replaceChildren(el('p', { className: 'in' }, 'The map couldn’t load. Try refreshing the page.')); });
