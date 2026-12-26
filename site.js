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
    const clips = row.querySelectorAll('video.clip');
    if (clips.length > 1 && on) {
      // Rows with several clips play the next one each time they open
      const now = row.querySelector('video.clip.on');
      if (row._opened) {
        const i = [...clips].indexOf(now);
        const nxt = clips[(i + 1) % clips.length];
        // Only switch once the next clip has frames to show, so the row is never
        // black; if it isn't ready yet, the current clip plays again this time
        if (nxt.readyState >= 2) {
          now.pause(); now.classList.remove('on');
          nxt.classList.add('on'); nxt.currentTime = 0;
        } else if (nxt.preload !== 'auto') { nxt.preload = 'auto'; nxt.load(); }
      }
      row._opened = true;
      const next = clips[([...clips].indexOf(row.querySelector('video.clip.on')) + 1) % clips.length];
      if (next.preload !== 'auto') { next.preload = 'auto'; if (next.readyState === 0) next.load(); } // get the following clip ready
    }
    const v = row.querySelector('video.clip.on') || row.querySelector('video');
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
    // When nobody's hovering, the list slowly plays through every project on
    // its own (Fansville first, then down the list). Hovering takes over; when
    // the cursor leaves, the last project stays open for one beat, then the list
    // carries on down from there.
    const STEP_MS = 3000;
    let cycleTimer = 0, cycleAt = 0;
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const step = () => {
      if (!document.hidden) { activate(rows[cycleAt]); cycleAt = (cycleAt + 1) % rows.length; }
      cycleTimer = setTimeout(step, STEP_MS);
    };
    const startCycle = (delay, from = 0) => {
      clearTimeout(cycleTimer); cycleAt = from;
      if (calm) { cycleTimer = setTimeout(() => activate(rows[0]), delay); return; }   // reduced motion: just open the first one
      cycleTimer = setTimeout(step, delay);
    };
    const stopCycle = () => clearTimeout(cycleTimer);
    list.addEventListener('pointermove', (e) => { stopCycle(); pickFromPointer(e); });
    list.addEventListener('pointerenter', (e) => { stopCycle(); pickFromPointer(e); });
    const resumeCycle = () => {
      const i = current ? rows.indexOf(current) : -1;
      if (i < 0) startCycle(0);
      else if (calm) clearTimeout(cycleTimer);          // reduced motion: just stay put
      else startCycle(STEP_MS, (i + 1) % rows.length);  // hold here, then move on down
    };
    list.addEventListener('pointerleave', resumeCycle);
    list._startCycle = startCycle; list._stopCycle = stopCycle; list._resumeCycle = resumeCycle;
    startCycle(0);
    // A click anywhere in the list opens the active project
    list.addEventListener('click', (e) => {
      if (!current || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const row = e.target.closest('.row');
      if (row !== current) { e.preventDefault(); location.href = current.href; }
    });
  }
  // Keyboard users: tabbing to a row opens it
  rows.forEach(row => row.addEventListener('focus', () => activate(row)));
  list.addEventListener('focusin', () => { if (list._stopCycle) list._stopCycle(); });
  list.addEventListener('focusout', (e) => {
    if (list.contains(e.relatedTarget)) return;
    if (list._resumeCycle && !list.matches(':hover')) list._resumeCycle();
    else activate(null);
  });

  // Phones/tablets have no hover, so scrolling drives the list instead. The
  // list is sized to fit the screen and pins in place; scrolling steps through
  // the projects in order (first one open at the top, last one open at the end),
  // then the page carries on to the footer. Tapping any row, open or not, goes
  // straight to that project.
  if (!matchMedia('(hover: none)').matches) return;
  const STEP = 90; // px of scrolling per project
  const wrap = document.createElement('div');
  wrap.className = 'list-wrap';
  list.before(wrap);
  wrap.appendChild(list);
  list.classList.add('is-pinned');
  // A rail of dots down the right edge shows where you are in the list
  const rail = document.createElement('div');
  rail.className = 'list-rail';
  rail.setAttribute('aria-hidden', 'true');
  rail.innerHTML = rows.map(() => '<i></i>').join('');
  list.appendChild(rail);
  const dots = [...rail.children];
  // ...and a "Scroll" cue at the bottom of the first screen until you start
  const cue = document.createElement('div');
  cue.className = 'scroll-cue';
  cue.setAttribute('aria-hidden', 'true');
  cue.innerHTML = '<span>Scroll</span><b></b>';
  document.body.appendChild(cue);

  const layout = () => {
    // The pinned list fills the whole screen: the open row takes about a third,
    // the others share the rest, and the type is sized to the rows
    const avail = (window.visualViewport ? visualViewport.height : innerHeight) - 24;
    const openH = Math.round(Math.max(170, Math.min(avail * 0.34, innerWidth * 0.9)));
    const restRow = Math.floor((avail - openH) / (rows.length - 1)) - 1;   // 1px for each row's line
    const size = Math.max(22, Math.min(64, restRow * 0.52));
    cap = () => size;
    list.style.setProperty('--open-h', openH + 'px');
    list.style.setProperty('--row-h', restRow + 'px');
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
    cue.classList.toggle('is-gone', scrollY > 24);
    if (!(c >= 0 && f > c - 0.15 && f < c + 1.15)) {               // a little stickiness
      activate(rows[Math.max(0, Math.min(rows.length - 1, Math.floor(f)))]);
    }
    const now = rows.indexOf(current);
    dots.forEach((d, i) => d.classList.toggle('on', i === now));
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(pick); } }, { passive: true });
  addEventListener('resize', () => { layout(); pick(); });
  activate(rows[0]);
  layout();
  if (document.fonts) document.fonts.ready.then(layout);
  pick();
})();

// ----- Name in the header: letters swell near the cursor and flash a colour -----
(() => {
  const name = document.querySelector('.brand-name');
  if (!name || !matchMedia('(hover: hover)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const chars = [...name.querySelectorAll('.ch:not(.sp)')];
  const REST = { wght: 700, wdth: 100 }, PEAK = { wght: 1000, wdth: 151 };
  const RADIUS = 70;        // px around the cursor that feel it
  const FADE = '2.6s';      // how long a colour takes to fade back to white
  const level = chars.map(() => 0);      // current swell 0..1 per letter
  const target = chars.map(() => 0);
  const hot = chars.map(() => false);
  // Keep the name's box at its normal width so the nav never moves
  const lock = () => { name.style.width = ''; name.style.width = name.getBoundingClientRect().width + 'px'; };
  if (document.fonts) document.fonts.ready.then(lock); else lock();
  addEventListener('resize', lock);

  // Popular Coolors palettes. Each hover picks a new one; every letter you touch
  // takes the next colour from it. Paste in your own as "hex-hex-hex-hex-hex".
  const PALETTES = [
    '264653-2a9d8f-e9c46a-f4a261-e76f51', 'e63946-f1faee-a8dadc-457b9d-1d3557',
    'ffbe0b-fb5607-ff006e-8338ec-3a86ff', 'cdb4db-ffc8dd-ffafcc-bde0fe-a2d2ff',
    '606c38-283618-fefae0-dda15e-bc6c25', '8ecae6-219ebc-023047-ffb703-fb8500',
    '003049-d62828-f77f00-fcbf49-eae2b7', 'ccd5ae-e9edc9-fefae0-faedcd-d4a373',
    '9b5de5-f15bb5-fee440-00bbf9-00f5d4', 'f72585-7209b7-3a0ca3-4361ee-4cc9f0',
    'ef476f-ffd166-06d6a0-118ab2-073b4c', '03045e-0077b6-00b4d8-90e0ef-caf0f8',
    '390099-9e0059-ff0054-ff5400-ffbd00', '70d6ff-ff70a6-ff9770-ffd670-e9ff70',
    'f94144-f3722c-f8961e-f9c74f-90be6d', '22223b-4a4e69-9a8c98-c9ada7-f2e9e4',
    '0081a7-00afb9-fdfcdc-fed9b7-f07167', 'fec5bb-fcd5ce-fae1dd-f8edeb-e8e8e4',
    '5f0f40-9a031e-fb8b24-e36414-0f4c5c', '006d77-83c5be-edf6f9-ffddd2-e29578',
    'd8f3dc-b7e4c7-95d5b2-74c69d-52b788', '2b2d42-8d99ae-edf2f4-ef233c-d90429',
    'ff595e-ffca3a-8ac926-1982c4-6a4c93', '43aa8b-577590-f9c74f-f8961e-f94144',
  ];
  const lum = (h) => { const n = parseInt(h, 16); return (0.2126 * (n >> 16) + 0.7152 * (n >> 8 & 255) + 0.0722 * (n & 255)) / 255; };
  let palette = [], pi = 0, lastP = -1;
  const newPalette = () => {
    let p; do { p = Math.floor(Math.random() * PALETTES.length); } while (p === lastP && PALETTES.length > 1);
    lastP = p;
    palette = PALETTES[p].split('-').filter(h => lum(h) > 0.22).map(h => '#' + h);   // skip colours too dark for black
    if (!palette.length) palette = ['#ffffff'];
    pi = Math.floor(Math.random() * palette.length);
  };
  newPalette();
  const flash = (el) => {
    el.style.transition = 'none';
    el.style.color = palette[pi++ % palette.length];
    void el.offsetWidth;                         // apply the colour instantly...
    el.style.transition = `color ${FADE} ease-out`;
    el.style.color = '';                         // ...then fade back to white
  };

  let raf = 0, px = null;
  const centres = () => chars.map(c => { const r = c.getBoundingClientRect(); return r.left + r.width / 2; });
  const frame = () => {
    raf = 0;
    const cx = px === null ? null : centres();
    let moving = false;
    chars.forEach((c, i) => {
      target[i] = cx === null ? 0 : Math.max(0, 1 - Math.abs(cx[i] - px) / RADIUS);
      // flash a new colour each time the cursor arrives at a letter
      if (target[i] > 0.6 && !hot[i]) { hot[i] = true; flash(c); }
      if (target[i] < 0.3) hot[i] = false;
      // swell up quickly, then relax back slowly — about as long as the colour fade
      level[i] += (target[i] - level[i]) * (target[i] > level[i] ? 0.14 : 0.03);
      if (Math.abs(target[i] - level[i]) > 0.003) moving = true; else level[i] = target[i];
      const e = level[i] * level[i] * (3 - 2 * level[i]);   // smoothstep
      c.style.fontVariationSettings = `"wght" ${(REST.wght + (PEAK.wght - REST.wght) * e).toFixed(0)}, "wdth" ${(REST.wdth + (PEAK.wdth - REST.wdth) * e).toFixed(1)}`;
    });
    if (moving) raf = requestAnimationFrame(frame);
  };
  const go = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const brand = name.closest('.brand');
  brand.addEventListener('pointerenter', newPalette);
  brand.addEventListener('pointermove', (e) => { px = e.clientX; go(); });
  brand.addEventListener('pointerleave', () => { px = null; go(); });
})();
