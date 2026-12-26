// Playground: rip open a pack of 5 "Harrison's Art" cards.
// Drag across the pack to tear it (big flash) -> the cards rise out face down and
// flip over as one deck -> tap or drag the top card aside and it tucks in at the
// back -> after all 5 they lay out in a row with a holo shine -> "Play again".
// Every card (and the pack) gets the holo tilt when the cursor is over it.
(() => {
  const root = document.querySelector('.tcg');
  if (!root) return;
  const data = JSON.parse(document.getElementById('tcg-data').textContent);
  const stage = root.querySelector('.tcg-stage');
  const ring = root.querySelector('.tcg-ring');
  const hint = root.querySelector('.tcg-hint');
  const grid = root.querySelector('.tcg-grid');
  const again = root.querySelector('.tcg-again');
  const N = 5;
  const touch = matchMedia('(hover: none)').matches;   // phones and tablets: talk about swiping, not dragging
  const RIP_AT = 0.7;                        // how far across the pack you drag to tear it
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wait = (ms) => new Promise(r => setTimeout(r, calm ? Math.min(ms, 60) : ms));
  new Image().src = data.back;

  // ---- holo tilt, shared by the pack, the cards and the row ----
  // ---- card fronts: the art plus a trading-card overlay ----
  const esc = (t) => String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ICONS = {
    Glass: 'M12 3l7 9-7 9-7-9z', Chrome: 'M12 6a6 6 0 100 12 6 6 0 000-12z', Clay: 'M12 3l8 4.5v9L12 21l-8-4.5v-9z',
    Light: 'M12 2l2.4 7.6H22l-6.2 4.5 2.4 7.6L12 17l-6.2 4.7 2.4-7.6L2 9.6h7.6z', Space: 'M6 21V10a6 6 0 0112 0v11z',
    Nature: 'M5 19C5 9 11 4 20 4c0 9-5 15-15 15z', Drip: 'M12 3c4 5 6 8.5 6 11a6 6 0 01-12 0c0-2.5 2-6 6-11z'
  };
  const icon = (t) => `<i class="ov-ic t-${esc(t)}"><svg viewBox="0 0 24 24"><path d="${ICONS[t] || ICONS.Glass}"/></svg></i>`;
  const icons = (t, n) => Array.from({ length: n }, () => icon(t)).join('');
  const front = (c) => {
    // Animated pieces play their loop on the card (the still is its poster while it loads)
    const img = c.video
      ? `<video src="${esc(c.video)}" poster="${esc(c.src)}" muted loop playsinline autoplay preload="auto" aria-label="${esc(c.name || '')}"></video>`
      : `<img src="${esc(c.src)}" alt="${esc(c.name || '')}" decoding="async" draggable="false">`;
    // The art sits in a window a little smaller than itself, so on hover it slides
    // the other way and you see more of it, like looking through a frame
    const art = `<div class="art">${img}</div>`;
    if (!c.name) return art;
    const t = c.type || 'Glass';
    const big = Number(c.m2d) >= 100 ? 3 : 2;
    return art + `<div class="ov t-${esc(t)}">
      <div class="ov-top">
        <span class="ov-stage">${esc(t)}</span>
        <div class="ov-head"><b class="ov-name">${esc(c.name)}</b><span class="ov-hp"><small>HP</small>${esc(c.hp)}${icon(t)}</span></div>
        <span class="ov-sub">${esc(c.sub)}</span>
      </div>
      <div class="ov-bottom">
        <div class="ov-move"><div class="ov-mh">${icons(t, 1)}<b>${esc(c.m1)}</b><span>${esc(c.m1d)}</span></div><p>${esc(c.m1t)}</p></div>
        <div class="ov-move"><div class="ov-mh">${icons(t, big)}<b>${esc(c.m2)}</b><span>${esc(c.m2d)}</span></div><p>${esc(c.m2t)}</p></div>
        <div class="ov-stats"><span>weakness <em>${esc(c.weak)}</em></span><span>resistance <em>${esc(c.resist)}</em></span><span>retreat <em class="ov-dots">${'●'.repeat(Number(c.retreat) || 1)}</em></span></div>
        <div class="ov-foot"><span>Illus. Harrison Brownell</span><span>${String(c.no).padStart(2, '0')}/${data.total} ★</span></div>
      </div></div>`;
  };

  const holo = (host, tilt, allowed) => {
    const off = () => {
      host.classList.remove('is-live');
      ['--rx', '--ry', '--mx', '--my', '--sx', '--sy'].forEach(p => tilt.style.removeProperty(p));
    };
    host.addEventListener('pointermove', (e) => {
      if (allowed && !allowed()) { off(); return; }
      const r = host.getBoundingClientRect();
      const x = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width));
      const y = Math.min(1, Math.max(0, (e.clientY - r.top) / r.height));
      host.classList.add('is-live');
      tilt.style.setProperty('--rx', ((x - .5) * 26).toFixed(1) + 'deg');
      tilt.style.setProperty('--ry', ((.5 - y) * 26).toFixed(1) + 'deg');
      tilt.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
      tilt.style.setProperty('--my', (y * 100).toFixed(1) + '%');
      tilt.style.setProperty('--sx', ((x - .5) * 2).toFixed(3));
      tilt.style.setProperty('--sy', ((y - .5) * 2).toFixed(3));
    });
    host.addEventListener('pointerleave', off);
    return off;
  };

  let phase = 'pack', hand = [], els = [], order = [], seen = 0, last = new Set();
  let drag = null, cardDrag = null, flipSide = -1;

  const deal = () => {
    const fresh = data.cards.filter(c => !last.has(c.src));
    const pool = fresh.length >= N ? fresh : data.cards.slice();
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [pool[i], pool[j]] = [pool[j], pool[i]]; }
    hand = pool.slice(0, N);
    last = new Set(hand.map(c => c.src));
  };
  const setPhase = (p) => { phase = p; root.classList.toggle('is-reveal', p === 'reveal'); root.classList.toggle('is-pack', p === 'pack'); };
  const cw = () => els[0].offsetWidth;
  const stackAt = (k) => `translate3d(0, ${-k * 2}px, ${-k * 4}px)`;
  const inPack = (k) => `translate3d(0, ${cw() * .04 - k * 2}px, ${-k * 4}px) scale(.9)`;

  // ---- the pack ----
  const pack = document.createElement('div');
  pack.className = 'pack hx';
  pack.innerHTML = `<div class="pack-cue" aria-hidden="true"><span>${touch ? 'Swipe across to rip open' : 'Click and drag to rip open'}</span></div><div class="hx-t"><div class="pack-body"><div class="holo"></div><div class="glare"></div></div>` +
                   '<div class="pack-top"><div class="holo"></div></div><div class="pack-tear"><i></i></div></div>';
  stage.appendChild(pack);
  const flash = document.createElement('div');
  flash.className = 'tcg-flash';
  document.body.appendChild(flash);
  const body = pack.querySelector('.pack-body'), top = pack.querySelector('.pack-top'), tear = pack.querySelector('.pack-tear i');
  // The pack art has its own crimped seals; the strip above the tear line comes away
  const TEAR = 5;   // % from the top
  body.style.clipPath = `polygon(0% ${TEAR}%, 100% ${TEAR}%, 100% 100%, 0% 100%)`;
  top.style.clipPath = `polygon(0% 0%, 100% 0%, 100% ${TEAR}%, 0% ${TEAR}%)`;
  const packOff = holo(pack, pack.querySelector('.hx-t'), () => phase === 'pack' && !drag);

  pack.addEventListener('pointerdown', (e) => {
    if (phase !== 'pack') return;
    e.preventDefault();
    pack.setPointerCapture(e.pointerId);
    drag = { x: e.clientX, w: pack.offsetWidth, p: 0, dir: 1 };
    pack.classList.add('is-tearing');
    packOff();
    top.style.transition = 'none';
  });
  pack.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x;
    drag.dir = dx < 0 ? -1 : 1;
    drag.p = Math.min(1, Math.abs(dx) / drag.w);
    tear.style.width = (drag.p * 100) + '%';
    tear.style.left = drag.dir > 0 ? '0' : 'auto';
    tear.style.right = drag.dir > 0 ? 'auto' : '0';
    top.style.transformOrigin = drag.dir > 0 ? `100% ${TEAR}%` : `0% ${TEAR}%`;
    top.style.transform = `translateY(${-drag.p * 5}px) rotate(${drag.dir * drag.p * 9}deg)`;
    if (drag.p >= RIP_AT) { const d = drag.dir; drag = null; rip(d); }
  });
  const letGo = () => {
    if (!drag) return;
    drag = null;
    pack.classList.remove('is-tearing');
    top.style.transition = '';
    top.style.transform = '';
    tear.style.width = '0';
  };
  pack.addEventListener('pointerup', letGo);
  pack.addEventListener('pointercancel', letGo);

  const rip = async (dir) => {
    setPhase('opening');
    hint.textContent = '';
    packOff();
    const r = pack.getBoundingClientRect();
    flash.style.setProperty('--fx', (r.left + r.width / 2) + 'px');
    flash.style.setProperty('--fy', (r.top + r.height * .1) + 'px');
    flash.animate([{ opacity: 0 }, { opacity: 1, offset: .12 }, { opacity: 0 }], { duration: calm ? 300 : 1100, easing: 'ease-out' });
    tear.style.width = '100%';
    top.style.transition = '';
    top.classList.add('is-torn');
    top.style.transformOrigin = dir > 0 ? `100% ${TEAR}%` : `0% ${TEAR}%`;
    top.style.transform = `translate(${dir * r.width * .7}px, ${-r.height * .3}px) rotate(${dir * 28}deg)`;
    await wait(350);
    pack.classList.add('is-open');                                   // the wrapper drops away...
    els.forEach((el, k) => { el.style.transform = stackAt(k); });    // ...and the cards rise out, face down
    await wait(1000);
    pack.classList.add('is-gone');
    els.forEach(el => el.classList.remove('is-down'));               // flip over together, as one deck
    await wait(950);
    order = els.map((_, i) => i);
    seen = 0;
    markTop();
    setPhase('reveal');
    hint.textContent = `1 / ${N} · ${touch ? 'Tap or swipe' : 'Tap or drag'} the card aside`;
  };

  const resetPack = () => {
    pack.classList.remove('is-open', 'is-gone', 'is-tearing');
    top.classList.remove('is-torn');
    top.style.transform = ''; top.style.transition = '';
    tear.style.width = '0';
    hint.textContent = touch ? 'Swipe across the pack to rip it open' : 'Drag across the pack to rip it open';
  };

  // ---- the cards ----
  const buildCards = () => {
    ring.textContent = '';
    els = hand.map((card) => {
      const el = document.createElement('div');
      el.className = 'tc hx is-down';
      el.innerHTML = '<div class="hx-t"><div class="tc-in">' +
        `<div class="tc-face tc-front">${front(card)}<div class="holo"></div><div class="glare"></div></div>` +
        `<div class="tc-face tc-back"><img src="${data.back}" alt="" draggable="false"></div></div></div>`;
      ring.appendChild(el);
      holo(el, el.firstChild, () => phase === 'reveal' && el.classList.contains('is-top') && !(cardDrag && cardDrag.moved));
      return el;
    });
    els.forEach((el, k) => { el.style.transform = inPack(k); });
  };
  const markTop = () => els.forEach((el, i) => el.classList.toggle('is-top', i === order[0]));

  // Send the top card out to the side and tuck it in at the back of the deck
  const advance = (dir) => {
    const i = order.shift();
    order.push(i);
    const el = els[i];
    el.classList.remove('is-live', 'is-top');
    const out = dir * cw() * 1.15;
    const from = el.style.transform || stackAt(0);
    const to = stackAt(N - 1);
    el.style.transition = 'none';
    el.style.transform = to;
    const a = el.animate([
      { transform: from },
      { transform: `translate3d(${out}px, -12px, 30px) rotateZ(${dir * 10}deg)`, offset: .42 },
      { transform: `translate3d(${out * .9}px, -8px, ${-N * 4 - 40}px) rotateZ(${dir * 7}deg)`, offset: .56 },
      { transform: to }
    ], { duration: calm ? 200 : 820, easing: 'cubic-bezier(.3,.6,.3,1)' });
    a.onfinish = () => { el.style.transition = ''; };
    order.forEach((j, k) => { if (j !== i) els[j].style.transform = stackAt(k); });
    markTop();
    seen++;
    if (seen >= N) { setPhase('done'); hint.textContent = ''; setTimeout(spread, calm ? 100 : 900); }
    else hint.textContent = `${seen + 1} / ${N}`;
  };

  // Never let the browser start its own image drag (the ghost picture)
  root.addEventListener('dragstart', (e) => e.preventDefault());
  stage.addEventListener('pointerdown', (e) => {
    if (phase !== 'reveal') return;
    e.preventDefault();
    const el = els[order[0]];
    cardDrag = { x: e.clientX, y: e.clientY, el, onCard: el.contains(e.target), moved: false, dx: 0 };
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', (e) => {
    if (!cardDrag || !cardDrag.onCard) return;
    const dx = e.clientX - cardDrag.x, dy = e.clientY - cardDrag.y;
    if (!cardDrag.moved && Math.hypot(dx, dy) < 6) return;
    if (!cardDrag.moved) {
      cardDrag.moved = true;
      cardDrag.el.classList.add('is-dragging');
      cardDrag.el.classList.remove('is-live');
      cardDrag.el.style.transition = 'none';
    }
    cardDrag.dx = dx;
    cardDrag.el.style.transform = `translate3d(${dx}px, ${dy * .25}px, 10px) rotateZ(${dx / cw() * 12}deg)`;
  });
  const endCardDrag = () => {
    if (!cardDrag) return;
    const d = cardDrag; cardDrag = null;
    d.el.classList.remove('is-dragging');
    if (!d.moved) { flipSide = -flipSide; advance(flipSide); return; }  // a tap
    d.el.style.transition = '';
    if (Math.abs(d.dx) > cw() * .3) advance(Math.sign(d.dx));
    else d.el.style.transform = stackAt(0);                               // not far enough: spring back
  };
  stage.addEventListener('pointerup', endCardDrag);
  stage.addEventListener('pointercancel', () => {
    if (!cardDrag) return;
    cardDrag.el.style.transition = '';
    cardDrag.el.style.transform = stackAt(0);
    cardDrag.el.classList.remove('is-dragging');
    cardDrag = null;
  });

  // ---- the row of 5 ----
  const spread = () => {
    stage.classList.add('is-gone');
    grid.textContent = '';
    order.forEach((i, k) => {
      const c = document.createElement('div');
      c.className = 'gc hx';
      c.style.animationDelay = (k * 80) + 'ms';
      c.innerHTML = `<div class="hx-t"><div class="gc-face">${front(hand[i])}</div><div class="holo"></div><div class="glare"></div></div>`;
      holo(c, c.firstChild);
      grid.appendChild(c);
    });
    grid.hidden = false;
    again.hidden = false;
  };

  const start = () => {
    grid.hidden = true;
    again.hidden = true;
    stage.classList.remove('is-gone');
    deal();
    buildCards();
    resetPack();
    setPhase('pack');
  };
  again.addEventListener('click', start);
  addEventListener('keydown', (e) => {
    if (document.activeElement && document.activeElement.closest('a, button')) return;
    if (phase === 'pack' && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); rip(1); }
    else if (phase === 'reveal' && (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); advance(1); }
    else if (phase === 'reveal' && e.key === 'ArrowLeft') { e.preventDefault(); advance(-1); }
  });

  start();
})();
