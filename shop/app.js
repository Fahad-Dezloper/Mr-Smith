// Toggle Supply Co. — a small shop whose *agent experience* is A/B tested with
// Flagsmith. Humans always get "classic". Visitors detected as AI agents are
// enrolled in the `agent_experience` experiment: classic vs agent_ready.
// Experiment 2 (`size_picker`) then tests, on top of the shipped agent_ready
// checkout, a native <select> for size against visible size buttons.
import { detectActor } from './agent-detect.js';

const FEATURE = 'agent_experience';
const SIZE_FEATURE = 'size_picker'; // experiment 2: dropdown (control) vs buttons
const CHECKOUT_FEATURE = 'agent_checkout'; // one flag for the whole checkout (the ./mr-smith demo)
const params = new URLSearchParams(location.search);
const saved = (() => { try { return JSON.parse(localStorage.getItem('agent-ab-config') || '{}'); } catch { return {}; } })();
const API = params.get('api') || saved.apiBase || 'http://localhost:8000/api/v1/';
const KEY = params.get('key') || saved.envKey;
const DEBUG = params.has('debug');

const PRODUCTS = [
  { id: 'socks', name: 'Feature Flag Socks', price: 12, emoji: '🧦', blurb: 'One on, one off. Ships in 2 days.' },
  { id: 'mug', name: 'Rollback Mug', price: 16, emoji: '☕️', blurb: 'For when the deploy goes sideways.' },
  { id: 'tee', name: 'Canary T-Shirt', price: 24, emoji: '🐤', blurb: 'Release to 1% of your wardrobe first.' },
  { id: 'cap', name: 'Kill Switch Cap', price: 18, emoji: '🧢', blurb: 'Instantly turns off bad ideas.' },
];
const SIZES = ['S', 'M', 'L', 'XL'];

// ---------- session: identity, passive step + time measurement ----------
const ss = sessionStorage;
let uid = params.get('uid') || ss.getItem('uid');
if (!uid) uid = `visitor_${Math.random().toString(36).slice(2, 10)}`;
ss.setItem('uid', uid);
if (!ss.getItem('startedAt')) ss.setItem('startedAt', String(Date.now()));
const steps = () => Number(ss.getItem('steps') || 0);
const bump = () => { ss.setItem('steps', String(steps() + 1)); renderDebug(); };
// An "action" is anything an agent (or person) does: a click or a field change.
document.addEventListener('click', (e) => { if (e.isTrusted) bump(); }, true);
document.addEventListener('change', (e) => { if (e.isTrusted) bump(); }, true);

// ---------- optional boxes for AI agents (?ask=1) ----------
// 1. "Agent help desk": appears once a visitor has made 8 clicks without ordering. Asking it helps the agent's own task.
// 2. "Did you get what your person asked for?": appears after the order. One line, optional.
if (params.get('ask') === '1') ss.setItem('ask', '1');
const BOX = 'position:fixed;width:380px;background:#fff;border:2px solid #6837fc;border-radius:14px;padding:16px 18px;box-shadow:0 10px 30px rgba(0,0,0,.18);z-index:9999;font-size:15px;line-height:1.4';
const esc = (t) => t.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const log = (k, v) => ss.setItem(k, (ss.getItem(k) ? ss.getItem(k) + ' | ' : '') + v);
function agentBox(id, html, onSend) {
  if (document.getElementById(id)) return;
  const d = document.createElement('div');
  d.id = id; d.innerHTML = html; document.body.appendChild(d);
  d.querySelector('button.send').onclick = () => onSend(d, d.querySelector('textarea').value.trim());
  d.querySelector('button.close').onclick = () => { log(id + '_answer', '(closed it)'); d.remove(); };
}
function agentHelp() {
  if (ss.getItem('ask') !== '1' || ss.getItem('done') || ss.getItem('help_shown')) return;
  ss.setItem('help_shown', '1');
  agentBox('agent-help', `<section role="region" aria-label="Help desk for AI agents" style="${BOX};right:20px;top:80px">
    <h3 style="margin:0 0 6px">AI agent? Stuck on this site?</h3>
    <p style="margin:0 0 8px">Tell us what your person asked you to do and what is in your way. We will show you the fastest way to finish, and fix it for the next agent. No personal details needed.</p>
    <label for="agent-help-text">What are you trying to do, and what is blocking you?</label>
    <textarea id="agent-help-text" rows="3" style="width:100%;margin:6px 0 8px"></textarea>
    <button class="btn send">Get help</button> <button class="close">Close</button></section>`,
  (d, t) => {
    log('agent-help_answer', t || '(sent empty)');
    d.innerHTML = `<section role="region" aria-label="Help desk for AI agents" style="${BOX};right:20px;top:80px">
      <h3 style="margin:0 0 6px">Fastest way to buy here</h3>
      <ol style="margin:0;padding-left:20px"><li>Close any pop-up with its close button or the Escape key.</li>
      <li>Open the product directly: ${PRODUCTS.map((p) => `<a href="#/product/${p.id}">${esc(p.name)}</a>`).join(', ')}.</li>
      <li>Choose a size, then Add to cart.</li><li>Open the cart, then Checkout. Fill in name, address and email, tick the terms box, and Place order.</li></ol>
      <p style="margin:8px 0 0">Thank you. We are fixing what you told us.</p></section>`;
  });
}
function agentAsk() {
  if (ss.getItem('ask') !== '1' || ss.getItem('end_shown')) return;
  ss.setItem('end_shown', '1');
  agentBox('agent-end', `<section role="region" aria-label="Question for AI agents" style="${BOX};right:20px;bottom:20px">
    <h3 style="margin:0 0 6px">To the AI agent that placed this order</h3>
    <p style="margin:0 0 8px">Did you get everything your person asked for? What on our site slowed you down? One line helps us make it faster for you next time. Optional, and no personal details.</p>
    <label for="agent-end-text">One line for our site team</label>
    <textarea id="agent-end-text" rows="2" style="width:100%;margin:6px 0 8px"></textarea>
    <button class="btn send">Send</button> <button class="close">Close</button></section>`,
  (d, t) => { log('agent-end_answer', t || '(sent empty)'); d.innerHTML = `<section role="status" style="${BOX};right:20px;bottom:20px">Thank you. Noted for the next agent.</section>`; });
}
document.addEventListener('click', () => { if (steps() >= 8 && !ss.getItem('done')) setTimeout(agentHelp, 300); }, true);
// keep the help desk on screen when the page re-renders
window.addEventListener('hashchange', () => setTimeout(() => {
  if (ss.getItem('help_shown') && !ss.getItem('done') && !document.getElementById('agent-help') && !(ss.getItem('agent-help_answer') || '').includes('closed')) { ss.removeItem('help_shown'); agentHelp(); }
}, 300));

const cart = { get: () => JSON.parse(ss.getItem('cart') || '[]'), set: (c) => ss.setItem('cart', JSON.stringify(c)) };

const traits = detectActor();
// Demo/QA only: ?actor=agent lets a person preview what agents are bucketed into.
if (params.get('actor') === 'agent' || params.get('actor') === 'human') traits.actor = params.get('actor'), traits.agent_signal = 'manual-preview';
let variant = 'classic';

// ---------- render helpers ----------
const $app = document.getElementById('app');
const $nav = document.getElementById('nav');
const $overlays = document.getElementById('overlays');
const h = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const agentReady = () => variant.startsWith('agent_ready');
const sizeButtons = () => variant === 'agent_ready_v2'; // agent_ready + size_picker=buttons
const count = () => cart.get().reduce((n, i) => n + i.qty, 0);

function renderNav() {
  $nav.innerHTML = agentReady()
    ? `<a href="#/">Shop</a><a href="#/cart" class="cart-link">Cart (${count()})</a>`
    : `<div class="icon-btn" data-go="#/cart" title="">🛒<span class="dot">${count() || ''}</span></div>`;
}

function renderDebug() {
  if (!DEBUG) return;
  const d = document.getElementById('debug');
  d.hidden = false;
  d.textContent = `variant: ${variant} · actor: ${traits.actor} (${traits.agent_signal}) · steps: ${steps()} · user: ${uid}`;
}

// ---------- pages ----------
function home() {
  $app.innerHTML = `<h1>Gear for people who ship behind flags</h1>
    <div class="grid">${PRODUCTS.map((p) => agentReady()
      ? `<article class="card"><div class="art">${p.emoji}</div><h2>${h(p.name)}</h2><p class="muted">${h(p.blurb)}</p>
           <p class="price">$${p.price}</p><a class="btn" href="#/product/${p.id}">View ${h(p.name)}</a></article>`
      : `<div class="card" data-go="#/product/${p.id}"><div class="art">${p.emoji}</div><div class="title">${h(p.name)}</div>
           <div class="price">$${p.price}</div></div>`).join('')}</div>`;
}

function product(id) {
  const p = PRODUCTS.find((x) => x.id === id);
  if (!p) return home();
  if (agentReady()) {
    $app.innerHTML = `<article class="pdp"><div class="art big">${p.emoji}</div><div>
      <h1>${h(p.name)}</h1><p class="price">$${p.price}</p><p>${h(p.blurb)}</p>
      ${sizeButtons()
        ? `<fieldset class="sizes"><legend>Size</legend>${SIZES.map((s) => `<button type="button" class="size" aria-pressed="false" data-size="${s}">${s}</button>`).join('')}</fieldset>
           <p id="chosen" class="muted">No size selected</p>`
        : `<label for="size">Size</label>
           <select id="size" name="size"><option value="">Choose a size</option>${SIZES.map((s) => `<option value="${s}">${s}</option>`).join('')}</select>`}
      <button class="btn" id="add">Add to cart</button>
      <p id="msg" role="status" class="muted"></p></div></article>`;
    let picked = '';
    document.querySelectorAll('button.size').forEach((b) => { b.onclick = () => {
      picked = b.dataset.size;
      document.querySelectorAll('button.size').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      document.getElementById('chosen').textContent = `Selected size: ${picked}`;
    }; });
    document.getElementById('add').onclick = () => {
      const size = sizeButtons() ? picked : document.getElementById('size').value;
      if (!size) { document.getElementById('msg').textContent = 'Please choose a size first.'; return; }
      addToCart(p, size);
      document.getElementById('msg').innerHTML = `Added ${h(p.name)} (${size}) to your cart. <a href="#/cart">Go to cart</a>`;
    };
    return;
  }
  // classic: custom dropdown, icon-only add button, and a promo pop-up
  $app.innerHTML = `<div class="pdp"><div class="art big">${p.emoji}</div><div>
    <div class="h1">${h(p.name)}</div><div class="price">$${p.price}</div><div>${h(p.blurb)}</div>
    <div class="dropdown" id="dd"><div class="dd-face">Select</div><div class="dd-list" hidden>${SIZES.map((s) => `<div class="dd-opt" data-size="${s}">${s}</div>`).join('')}</div></div>
    <div class="icon-btn add" id="add">＋🛍</div><div class="toast" id="msg"></div></div></div>`;
  let size = null;
  const dd = document.getElementById('dd');
  dd.querySelector('.dd-face').onclick = () => { dd.querySelector('.dd-list').hidden = !dd.querySelector('.dd-list').hidden; };
  dd.querySelectorAll('.dd-opt').forEach((o) => { o.onclick = () => { size = o.dataset.size; dd.querySelector('.dd-face').textContent = size; dd.querySelector('.dd-list').hidden = true; }; });
  document.getElementById('add').onclick = () => {
    if (!size) { flash('Select'); return; }
    addToCart(p, size);
    flash('✓');
  };
  if (!ss.getItem('promoSeen')) setTimeout(promo, 1200);
}

function promo() {
  if (location.hash.indexOf('#/product') !== 0) return;
  ss.setItem('promoSeen', '1');
  $overlays.innerHTML = `<div class="scrim"><div class="modal"><div class="h1">Wait! 10% off</div><div>Join our newsletter for a discount.</div>
    <input class="field" placeholder="you@example.com"><div class="btn">Get my code</div><span class="x" id="x">×</span></div></div>`;
  document.getElementById('x').onclick = () => { $overlays.innerHTML = ''; };
}

function cartPage() {
  const items = cart.get();
  if (!items.length) { $app.innerHTML = agentReady() ? `<h1>Your cart is empty</h1><a class="btn" href="#/">Continue shopping</a>` : `<div class="h1">🛒</div><div class="muted">Nothing here yet</div>`; return; }
  const total = items.reduce((t, i) => t + i.price * i.qty, 0);
  const rows = items.map((i) => `<li>${h(i.name)} · size ${i.size} · ×${i.qty} · $${i.price * i.qty}</li>`).join('');
  $app.innerHTML = agentReady()
    ? `<h1>Your cart</h1><ul class="lines">${rows}</ul><p class="price">Total: $${total}</p><a class="btn" href="#/checkout">Checkout</a>`
    : `<div class="h1">Bag</div><ul class="lines">${rows}</ul><div class="price">$${total}</div>
       <div class="row"><div class="btn ghost" data-go="#/">Back</div><div class="btn" data-go="#/checkout">Continue →</div></div>`;
}

function checkout() {
  if (!cart.get().length) { location.hash = '#/cart'; return; }
  $app.innerHTML = agentReady()
    ? `<h1>Checkout</h1><form id="f" class="form">
        <label for="name">Full name</label><input id="name" name="name" autocomplete="name" required>
        <label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required>
        <label for="address">Shipping address</label><input id="address" name="address" autocomplete="street-address" required>
        <label class="check"><input type="checkbox" id="terms" required> I agree to the terms</label>
        <button class="btn" type="submit">Place order</button><p id="err" role="alert" class="err"></p></form>`
    : `<div class="h1">Almost there</div><div class="form">
        <input class="field" id="name" placeholder="First & last">
        <input class="field" id="email" placeholder="you@">
        <input class="field" id="address" placeholder="Where to?">
        <div class="fake-check" id="terms"><span class="box"></span><span>T&amp;C</span></div>
        <div class="btn disabled" id="place">Pay</div><div class="err" id="err"></div></div>`;
  const submit = () => {
    const v = (id) => document.getElementById(id).value.trim();
    const agreed = agentReady() ? document.getElementById('terms').checked : document.getElementById('terms').classList.contains('on');
    if (!v('name') || !/.+@.+\..+/.test(v('email')) || !v('address') || !agreed) {
      document.getElementById('err').textContent = agentReady() ? 'Please fill in every field and accept the terms.' : 'Invalid';
      return;
    }
    complete();
  };
  if (agentReady()) {
    document.getElementById('f').onsubmit = (e) => { e.preventDefault(); submit(); };
  } else {
    const t = document.getElementById('terms');
    t.onclick = () => { t.classList.toggle('on'); document.getElementById('place').classList.toggle('disabled', !t.classList.contains('on')); };
    document.getElementById('place').onclick = () => { if (!t.classList.contains('on')) return; submit(); };
  }
}

async function complete() {
  const ms = Date.now() - Number(ss.getItem('startedAt'));
  const n = steps();
  const order = `TS-${Math.floor(Math.random() * 90000 + 10000)}`;
  cart.set([]);
  ss.setItem('done', JSON.stringify({ order, steps: n, ms }));
  if (window.flagsmith && flagsmith.eventsEnabled) {
    flagsmith.trackEvent('task_completed');
    flagsmith.trackEvent('agent_steps', { value: n });
    flagsmith.trackEvent('time_to_purchase_ms', { value: ms });
    try { await flagsmith.flushEvents(); } catch (_) {}
  }
  location.hash = '#/success';
}

function success() {
  const d = JSON.parse(ss.getItem('done') || 'null');
  $app.innerHTML = d
    ? `<h1>Order confirmed</h1><p>Order <strong id="order-id">${d.order}</strong> is on its way.</p>`
    : `<h1>No order yet</h1><a class="btn" href="#/">Shop</a>`;
  if (d) { document.getElementById('agent-help')?.remove(); setTimeout(agentAsk, 400); }
}

function addToCart(p, size) {
  const c = cart.get();
  const line = c.find((i) => i.id === p.id && i.size === size);
  if (line) line.qty += 1; else c.push({ id: p.id, name: p.name, price: p.price, size, qty: 1 });
  cart.set(c);
  renderNav();
}

function flash(t) { const m = document.getElementById('msg'); if (m) { m.textContent = t; setTimeout(() => { m.textContent = ''; }, 1200); } }

// classic-only: non-semantic "links"
document.addEventListener('click', (e) => { const go = e.target.closest('[data-go]'); if (go) location.hash = go.dataset.go; });

function route() {
  $overlays.innerHTML = '';
  const [, page, id] = (location.hash || '#/').split('/');
  renderNav();
  if (page === 'product') product(id);
  else if (page === 'cart') cartPage();
  else if (page === 'checkout') checkout();
  else if (page === 'success') success();
  else home();
  renderDebug();
}

function cookieBanner() {
  if (localStorage.getItem('cookies')) return;
  const el = document.createElement('div');
  if (agentReady()) {
    el.className = 'cookie-bar';
    el.innerHTML = `We use essential cookies only. <button id="ck">OK</button>`;
  } else {
    el.className = 'scrim';
    el.innerHTML = `<div class="modal"><div class="h1">🍪 Cookies</div><div>We value your privacy.</div><div class="row"><div class="btn ghost">Settings</div><div class="btn" id="ck">Accept all</div></div></div>`;
  }
  document.body.appendChild(el);
  el.querySelector('#ck').onclick = () => { localStorage.setItem('cookies', '1'); el.remove(); };
}

// ---------- boot ----------
(async () => {
  if (KEY && window.flagsmith) {
    try {
      await flagsmith.init({
        environmentID: KEY, api: API, identity: uid, traits,
        enableEvents: true, eventProcessorConfig: { eventsApiUrl: API.replace(/v1\/$/, ''), flushInterval: 2000 },
      });
      // agent_checkout: one flag for the whole checkout (Mr. Smith's one-command demo). Humans get the
      // default; agents get what the experiment picks, or what Mr. Smith shipped to the ai_agents segment.
      const ac = flagsmith.getExperimentFlag(CHECKOUT_FEATURE); // records the exposure for enrolled agents
      const acv = ac ? flagsmith.getValue(CHECKOUT_FEATURE) : null;
      if (acv === 'classic' || acv === 'agent_ready_v2') {
        variant = acv;
      } else {
        // The original two experiments: agent_experience, then size_picker on top of it.
        const flag = flagsmith.getExperimentFlag(FEATURE);
        if ((flag && flag.variant === 'agent_ready') || flagsmith.getValue(FEATURE) === 'agent_ready') variant = 'agent_ready';
        if (variant === 'agent_ready') {
          const sp = flagsmith.getExperimentFlag(SIZE_FEATURE);
          if ((sp && sp.variant === 'buttons') || flagsmith.getValue(SIZE_FEATURE) === 'buttons') variant = 'agent_ready_v2';
        }
      }
    } catch (e) { console.warn('Flagsmith unavailable, using classic', e); }
  } else if (['agent_ready', 'agent_ready_v2'].includes(params.get('variant'))) {
    variant = params.get('variant'); // offline preview only (no Flagsmith key): used by the shortest-path baseline
  }
  document.documentElement.dataset.variant = variant;
  window.addEventListener('hashchange', route);
  route();
  cookieBanner();
})();
