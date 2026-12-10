// Click any gallery image to view it full screen; Esc or click to close.
document.addEventListener('click', (e) => {
  const img = e.target.closest('.masonry img, figure.single img');
  if (!img) return;
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.95);display:flex;align-items:center;justify-content:center;z-index:99;cursor:zoom-out;padding:4vw';
  const big = document.createElement('img');
  big.src = img.src;
  big.style.cssText = 'max-width:100%;max-height:100%;object-fit:contain;border-radius:6px';
  box.appendChild(big);
  const close = () => { box.remove(); document.removeEventListener('keydown', onKey); };
  const onKey = (k) => { if (k.key === 'Escape') close(); };
  box.addEventListener('click', close);
  document.addEventListener('keydown', onKey);
  document.body.appendChild(box);
});

// ----- Work page: project list -----
(() => {
  const list = document.querySelector('.list');
  if (!list) return;
  const rows = [...list.querySelectorAll('.row')];

  // Sizing: the open title is 30% bigger than the resting ones and must still
  // fit on one line. So the resting size is the largest size that leaves room
  // for every title to grow by 30% (and never more than `cap`).
  const GROW = 1.3;
  let cap = () => Math.max(34, Math.min(88, innerWidth * 0.06));
  const fit = () => {
    if (!rows.length) return;
    const probe = document.createElement('span');
    probe.className = 'row-title';
    probe.style.cssText = 'position:absolute;visibility:hidden;transition:none;font-variation-settings:"wght" 700,"wdth" 125,"slnt" -10;font-size:100px';
    list.appendChild(probe);
    const phone = innerWidth <= 700;
    const pad = parseFloat(getComputedStyle(list).paddingLeft) * 2 + (phone ? 28 : 48);
    let biggest = Infinity;
    rows.forEach(row => {
      const meta = row.querySelector('.row-meta');
      const metaW = !phone && meta && meta.offsetWidth ? meta.offsetWidth + 24 : 0;
      probe.textContent = row.querySelector('.row-title').textContent;
      biggest = Math.min(biggest, 100 * (list.clientWidth - pad - metaW) / probe.offsetWidth);
    });
    probe.remove();
    const rest = Math.min(cap(), biggest / GROW);
    list.style.setProperty('--rest-size', rest.toFixed(1) + 'px');
  };
  if (document.fonts) document.fonts.ready.then(fit); else fit();
  addEventListener('resize', fit);

  // Clips: play while the row is open, pause otherwise
  // Clips keep playing while they fade out, and pause once they're invisible
  const FADE_MS = 1300; // a touch longer than the .row-media opacity fade
  const play = (row, on) => {
    const v = row.querySelector('video');
    if (!v) return;
    clearTimeout(v._pauseTimer);
    if (on) { const p = v.play(); if (p) p.catch(() => {}); }
    else v._pauseTimer = setTimeout(() => { if (!row.classList.contains('is-active')) v.pause(); }, FADE_MS);
  };
  let current = null;
  const activate = (row) => {
    if (row === current) return;
    if (current) { current.classList.remove('is-active'); play(current, false); }
    current = row;
    if (current) { current.classList.add('is-active'); play(current, true); }
  };

  // Desktop: the list's height is split into equal slices, one per project, and
  // the cursor's slice picks the project. Rows growing and shrinking never move
  // the target, so sliding the mouse down simply steps through the list.
  if (matchMedia('(hover: hover)').matches) {
    const pickFromPointer = (e) => {
      const top = rows[0].getBoundingClientRect().top;
      const bottom = rows[rows.length - 1].getBoundingClientRect().bottom;
      const t = (e.clientY - top) / (bottom - top);
      const f = t * rows.length;
      // A little stickiness at the edges of each slice, so it never flickers
      const c = current ? rows.indexOf(current) : -1;
      if (c >= 0 && f > c - 0.2 && f < c + 1.2) return;
      activate(rows[Math.max(0, Math.min(rows.length - 1, Math.floor(f)))]);
    };
    list.addEventListener('pointermove', pickFromPointer);
    list.addEventListener('pointerenter', pickFromPointer);
    list.addEventListener('pointerleave', () => activate(null));
    // A click anywhere in the list opens the active project
    list.addEventListener('click', (e) => {
      if (!current || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const row = e.target.closest('.row');
      if (row !== current) { e.preventDefault(); location.href = current.href; }
    });
  }
  // Keyboard users: tabbing to a row opens it
  rows.forEach(row => row.addEventListener('focus', () => activate(row)));
  list.addEventListener('focusout', (e) => { if (!list.contains(e.relatedTarget)) activate(null); });

  // Phones/tablets have no hover, so scrolling drives the list instead. The
  // list is sized to fit the screen and pins in place; scrolling steps through
  // the projects in order (first one open at the top, last one open at the end),
  // then the page carries on to the footer. Tapping any row, open or not, goes
  // straight to that project.
  if (!matchMedia('(hover: none)').matches) return;
  const STEP = 80; // px of scrolling per project
  const wrap = document.createElement('div');
  wrap.className = 'list-wrap';
  list.before(wrap);
  wrap.appendChild(list);
  list.classList.add('is-pinned');
  const layout = () => {
    // Shrink the resting rows so every row plus the open one fits on screen
    const openH = Math.min(innerWidth * 0.4, 220);
    const avail = innerHeight - 24;
    const restRow = (avail - openH) / (rows.length - 1);
    const size = Math.max(20, Math.min(48, restRow - 20));
    cap = () => size;
    list.style.setProperty('--open-h', openH.toFixed(0) + 'px');
    fit();
    wrap.style.height = (list.offsetHeight + STEP * (rows.length - 1)) + 'px';
  };
  let ticking = false;
  const pick = () => {
    ticking = false;
    const start = wrap.getBoundingClientRect().top + scrollY - 12;
    const p = Math.min(1, Math.max(0, (scrollY - start) / (STEP * (rows.length - 1))));
    const f = p * (rows.length - 1) + 0.5;
    const c = current ? rows.indexOf(current) : -1;
    if (c >= 0 && f > c - 0.15 && f < c + 1.15) return; // a little stickiness
    activate(rows[Math.max(0, Math.min(rows.length - 1, Math.floor(f)))]);
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(pick); } }, { passive: true });
  addEventListener('resize', () => { layout(); pick(); });
  activate(rows[0]);
  layout();
  if (document.fonts) document.fonts.ready.then(layout);
  pick();
})();

// ----- Name in the header: flips through display faces while hovered -----
(() => {
  const name = document.querySelector('.brand-name');
  if (!name || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const FACES = 5;          // matches the data-face rules in style.css
  const SPEED = 90;         // ms per face
  // Lock the box to its normal width so wider/narrower faces don't shift the nav
  const lock = () => { name.style.width = ''; name.style.width = name.getBoundingClientRect().width + 'px'; };
  if (document.fonts) document.fonts.ready.then(lock); else lock();
  addEventListener('resize', lock);
  // Load the faces up front so the first hover doesn't flash
  if (document.fonts) ['UnifrakturMaguntia', 'Uncial Antiqua', 'New Rocker', 'Kablammo', 'Palette Mosaic']
    .forEach(f => document.fonts.load(`36px "${f}"`, 'HARRISON BROWNELL').catch(() => {}));
  let timer = 0, i = 0;
  const start = () => {
    if (timer) return;
    timer = setInterval(() => { i = i % FACES + 1; name.dataset.face = i; }, SPEED);
  };
  const stop = () => { clearInterval(timer); timer = 0; i = 0; delete name.dataset.face; };
  const brand = name.closest('.brand');
  brand.addEventListener('mouseenter', start);
  brand.addEventListener('mouseleave', stop);
  brand.addEventListener('focus', start);
  brand.addEventListener('blur', stop);
})();
