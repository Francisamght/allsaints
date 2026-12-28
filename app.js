// Menus, ordering and the saint popup for the home page.
const $ = id => document.getElementById(id);
const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const list = $('cards'), popup = $('popup');
const cards = [...document.querySelectorAll('.card')].map((el, i) => {
  const d = el.dataset, feasts = JSON.parse(d.feasts);
  return { el, i, slug: d.slug, name: d.name, year: +d.year, feasts, values: {
    patron: d.patron.split('|'), country: [d.country], honored: d.honored.split('|'), calling: [d.calling], era: [d.era],
    month: feasts.map(f => months[f[0] - 1]) } };
});
const bySlug = new Map(cards.map(c => [c.slug, c]));
const fields = ['patron', 'country', 'honored', 'calling', 'era', 'month'];
let order = cards, shown = cards;

const matches = (c, skip) => fields.every(f => f === skip || !$(f).value || c.values[f].includes($(f).value));

function update() {
  shown = order.filter(c => matches(c));
  const visible = new Set(shown), month = $('month').value, m = months.indexOf(month) + 1;
  for (const c of cards) {
    c.el.hidden = !visible.has(c);
    const f = (m && c.feasts.find(f => f[0] === m)) || c.feasts[0];
    if (f) c.el.querySelector('.feast').textContent = `${months[f[0] - 1]} ${f[1]}`;
  }
  // Each menu only offers choices that lead somewhere, given the other menus.
  for (const f of fields) {
    const open = new Set(cards.filter(c => matches(c, f)).flatMap(c => c.values[f]));
    for (const o of $(f).options) o.disabled = !!o.value && !open.has(o.value);
  }
  $('count').textContent = `${shown.length} saint${shown.length === 1 ? '' : 's'}${m ? ' in ' + month : ''}`;
  $('clear').hidden = fields.every(f => !$(f).value);
  saveUrl(true);
}

function sort() {
  const by = { name: (a, b) => a.name.localeCompare(b.name), year: (a, b) => a.year - b.year || a.i - b.i }[$('sort').value];
  order = by ? [...cards].sort(by) : cards;
  list.append(...order.map(c => c.el));
  update();
}

fields.forEach(f => $(f).addEventListener('change', update));
$('sort').addEventListener('change', sort);
$('clear').addEventListener('click', () => { fields.forEach(f => $(f).value = ''); update(); });

// ---- Popup. The address keeps the open saint (#joan-of-arc), so links and the back button work.
let current = null, opened = false;
const bodies = new Map();
window.saintReady = (slug, html) => { bodies.set(slug, html); if (current && current.slug === slug) render(); };

function load(c) {
  if (bodies.has(c.slug) || c.asked) return;
  c.asked = true;
  const s = document.createElement('script');
  s.src = `saints/${c.slug}.js`;
  s.onerror = () => { c.asked = false; s.remove(); if (current === c) $('popbody').textContent = 'This saint could not be loaded. Check your connection, then try again.'; };
  document.head.append(s);
}
function near(step) {
  const run = shown.includes(current) ? shown : order;
  return run[(run.indexOf(current) + step + run.length) % run.length];
}
function render() {
  const run = shown.includes(current) ? shown : order;
  popup.setAttribute('aria-label', current.name);
  $('place').textContent = `${run.indexOf(current) + 1} of ${run.length}`;
  $('popbody').innerHTML = bodies.get(current.slug) || '<p class="loading">Opening…</p>';
  popup.scrollTop = 0;
}
function show(c) {
  current = c;
  load(c); render();
  if (!popup.open) { popup.showModal(); document.documentElement.classList.add('locked'); }
  load(near(1)); load(near(-1));
}
function hide() {
  current = null;
  if (popup.open) popup.close();
  document.documentElement.classList.remove('locked');
}
function go(c) { saveUrlFor(c, popup.open); show(c); }
function step(n) { go(near(n)); }
function leave() {
  const was = current;
  if (opened) { opened = false; history.back(); } else { hide(); saveUrl(true); }
  hide();
  if (was) was.el.querySelector('a').focus({ preventScroll: true });
}
list.addEventListener('click', e => {
  const a = e.target.closest('.card a');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;   // new-tab clicks still open the full page
  e.preventDefault();
  go(bySlug.get(a.closest('.card').dataset.slug));
});
$('goto').addEventListener('change', e => { if (e.target.value) go(bySlug.get(e.target.value)); e.target.value = ''; });
$('prev').addEventListener('click', () => step(-1));
$('nextsaint').addEventListener('click', () => step(1));
$('close').addEventListener('click', leave);
popup.addEventListener('cancel', e => { e.preventDefault(); leave(); });
popup.addEventListener('click', e => { if (e.target === popup) leave(); });
popup.addEventListener('keydown', e => { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
let touch = null;
popup.addEventListener('touchstart', e => { touch = e.touches.length === 1 ? [e.touches[0].clientX, e.touches[0].clientY] : null; }, { passive: true });
popup.addEventListener('touchend', e => {
  if (!touch) return;
  const dx = e.changedTouches[0].clientX - touch[0], dy = e.changedTouches[0].clientY - touch[1];
  if (Math.abs(dx) > 70 && Math.abs(dx) > 2.5 * Math.abs(dy)) step(dx < 0 ? 1 : -1);
});

// ---- Address bar
function address(hash) {
  const p = new URLSearchParams();
  [...fields, 'sort'].forEach(f => $(f).value && p.set(f, $(f).value));
  return location.pathname + (p.size ? '?' + p : '') + (hash ? '#' + hash : '');
}
function saveUrl() { try { history.replaceState(null, '', address(current ? current.slug : '')); } catch {} }
function saveUrlFor(c, replace) {
  try {
    if (replace) history.replaceState(null, '', address(c.slug));
    else { history.pushState(null, '', address(c.slug)); opened = true; }
  } catch {}
}
function fromUrl() {
  const c = bySlug.get(decodeURIComponent(location.hash.slice(1)));
  if (c) show(c); else { opened = false; hide(); }
}
addEventListener('popstate', fromUrl);

// ---- Next feast, counted from today and wrapping into next year.
const now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
const next = cards.flatMap(c => c.feasts.map(([m, d]) => {
  let when = new Date(today.getFullYear(), m - 1, d);
  if (when < today) when = new Date(today.getFullYear() + 1, m - 1, d);
  return { c, m, d, when };
})).sort((a, b) => a.when - b.when || a.c.i - b.c.i)[0];
if (next) {
  const link = document.createElement('a');
  link.href = '#' + next.c.slug;
  link.textContent = next.c.name;
  link.addEventListener('click', e => { e.preventDefault(); go(next.c); });
  $('next').append(+next.when === +today ? 'Today’s feast: ' : 'Next feast: ', link, `, ${months[next.m - 1]} ${next.d}`);
  $('next').hidden = false;
}

const start = new URLSearchParams(location.search), first = location.hash;
[...fields, 'sort'].forEach(f => { if (start.has(f)) { $(f).value = start.get(f); if ($(f).selectedIndex < 0) $(f).value = ''; } });
current = bySlug.get(decodeURIComponent(first.slice(1))) || null;
sort();
if (current) show(current);
