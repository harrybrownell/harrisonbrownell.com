// Playground: an endless, draggable wall of experiments.
// Drag or fling in any direction (it wraps forever), scroll/trackpad to pan,
// click a piece to open it big. Only on-screen thumbnails load, and video loops
// play only while visible.
(() => {
  const root = document.querySelector('.pg');
  if (!root) return;
  const world = root.querySelector('.pg-world');
  const ITEMS = JSON.parse(document.getElementById('pg-data').textContent);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const N = ITEMS.length;

  // Deterministic randomness, so the wall looks the same on every visit
  let seed = 7;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  let W = 0, H = 0, CW = 0, CH = 0, cell = 0, cellH = 0;
  let slots = [];
  let ox = 0, oy = 0, vx = 0, vy = 0;
  let dragging = false, moved = 0, lastX = 0, lastY = 0, lastT = 0, idleAt = 0;
  const mod = (a, b) => ((a % b) + b) % b;

  function layout() {
    world.textContent = '';
    W = root.clientWidth; H = root.clientHeight;
    cell = W < 700 ? 170 : 270;
    cellH = cell * 1.15;
    const cols = Math.ceil((W + cell) / cell) + 1;
    const rows = Math.max(Math.ceil((H + cellH) / cellH) + 1, Math.ceil(N / cols));
    CW = cols * cell; CH = rows * cellH;
    seed = 7;
    slots = [];
    for (let s = 0; s < cols * rows; s++) {
      const it = ITEMS[(s * 5) % N];              // a stride of 5 spreads similar pieces apart
      const c = s % cols, r = Math.floor(s / cols);
      const scale = it.k === 'e' ? 0.9 : 0.6 + rand() * 0.3;
      let w = Math.round(cell * scale);
      let h = Math.round(w * it.h / it.w);
      if (h > cellH * 0.86) { h = Math.round(cellH * 0.86); w = Math.round(h * it.w / it.h); }   // keep tall pieces in their row
      const bx = c * cell + (cell - w) / 2 + (rand() - 0.5) * cell * 0.18;
      const by = r * cellH + (c % 2 ? cellH / 2 : 0) + (cellH - h) / 2 + (rand() - 0.5) * cellH * 0.1;
      const el = document.createElement('button');
      el.type = 'button';
      el.className = 'pg-item' + (it.k === 'e' ? ' is-embed' : '');
      el.style.width = w + 'px';
      el.style.height = h + 'px';
      el.setAttribute('aria-label', it.label || 'Open this piece');
      el.dataset.i = (s * 5) % N;
      if (it.k === 'e') {
        el.innerHTML = `<span class="pg-play">▶</span><strong>${it.label}</strong><span>${it.sub}</span>`;
      } else if (it.k === 'v') {
        el.innerHTML = `<video muted loop playsinline preload="none" poster=""></video>`;
      } else {
        el.innerHTML = `<img alt="" decoding="async" draggable="false">`;
      }
      if (it.label && it.k !== 'e') el.insertAdjacentHTML('beforeend', `<em>${it.label}</em>`);
      world.appendChild(el);
      slots.push({ el, it, bx, by, w, h, loaded: false, playing: false });
    }
    render();
  }

  function render() {
    for (const s of slots) {
      const x = mod(s.bx + ox + cell, CW) - cell;
      const y = mod(s.by + oy + cellH, CH) - cellH;
      s.el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
      const near = x > -s.w - 200 && x < W + 200 && y > -s.h - 200 && y < H + 200;
      if (near && !s.loaded) {                     // load thumbnails only when they come near
        s.loaded = true;
        if (s.it.k === 'i') s.el.querySelector('img').src = s.it.t;
        if (s.it.k === 'v') { const v = s.el.querySelector('video'); v.poster = s.it.p; v.src = s.it.t; }
      }
      if (s.it.k === 'v') {
        const vis = x > -s.w && x < W && y > -s.h && y < H;
        if (vis !== s.playing) {
          s.playing = vis;
          const v = s.el.querySelector('video');
          if (vis) { const p = v.play(); if (p) p.catch(() => {}); } else v.pause();
        }
      }
    }
  }

  // Animation loop: inertia after a fling, plus a slow drift when idle
  let raf = 0;
  function tick(t) {
    raf = 0;
    if (!dragging) {
      vx *= 0.94; vy *= 0.94;
      if (Math.abs(vx) < 0.05) vx = 0;
      if (Math.abs(vy) < 0.05) vy = 0;
      const drift = !reduce && !lb.open && t - idleAt > 2500 ? 0.25 : 0;
      ox += vx - drift * 0.6; oy += vy - drift;
    }
    render();
    if (dragging || vx || vy || !reduce) raf = requestAnimationFrame(tick);
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };

  root.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    dragging = true; moved = 0; vx = vy = 0;
    lastX = e.clientX; lastY = e.clientY; lastT = performance.now();
    root.setPointerCapture(e.pointerId);
    root.classList.add('is-dragging');
    kick();
  });
  root.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - lastX, dy = e.clientY - lastY, now = performance.now();
    ox += dx; oy += dy; moved += Math.abs(dx) + Math.abs(dy);
    const dt = Math.max(1, now - lastT);
    vx = dx / dt * 16; vy = dy / dt * 16;
    lastX = e.clientX; lastY = e.clientY; lastT = now;
    idleAt = now;
  });
  const end = (e) => {
    if (!dragging) return;
    dragging = false; idleAt = performance.now();
    root.classList.remove('is-dragging');
    if (performance.now() - lastT > 80) vx = vy = 0;   // released without a flick
    if (moved < 6) {                                    // a click, not a drag
      const hit = document.elementFromPoint(e.clientX, e.clientY);
      const item = hit && hit.closest('.pg-item');
      if (item) openBox(+item.dataset.i);
    }
    kick();
  };
  root.addEventListener('pointerup', end);
  root.addEventListener('pointercancel', end);
  root.addEventListener('wheel', (e) => {
    e.preventDefault();
    ox -= e.deltaX; oy -= e.deltaY; idleAt = performance.now(); kick();
  }, { passive: false });
  // Keyboard: arrows pan the wall; Enter on a focused piece opens it
  root.addEventListener('keydown', (e) => {
    const step = 120, k = e.key;
    if (k === 'ArrowLeft') ox += step; else if (k === 'ArrowRight') ox -= step;
    else if (k === 'ArrowUp') oy += step; else if (k === 'ArrowDown') oy -= step;
    else if ((k === 'Enter' || k === ' ') && e.target.closest('.pg-item')) { e.preventDefault(); openBox(+e.target.dataset.i); return; }
    else return;
    e.preventDefault(); idleAt = performance.now(); kick();
  });

  // Lightbox
  const lb = { el: document.querySelector('.lb'), open: false, i: 0 };
  const stage = lb.el.querySelector('.lb-stage');
  const cap = lb.el.querySelector('.lb-cap');
  function show(i) {
    lb.i = mod(i, N);
    const it = ITEMS[lb.i];
    stage.textContent = '';
    if (it.k === 'e') {
      stage.innerHTML = `<div class="lb-embed"><iframe src="${it.src}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="${it.label}"></iframe></div>`;
      cap.innerHTML = `${it.label} · <a href="${it.href}" target="_blank" rel="noopener">Open in a new tab ↗</a>`;
    } else if (it.k === 'v' || it.f.endsWith('.mp4')) {
      stage.innerHTML = `<video src="${it.f}" autoplay muted loop playsinline controls></video>`;
      cap.textContent = it.label || '';
    } else {
      stage.innerHTML = `<img src="${it.f}" alt="">`;
      cap.textContent = it.label || '';
    }
    lb.el.querySelector('.lb-count').textContent = `${lb.i + 1} / ${N}`;
  }
  function openBox(i) {
    lb.open = true; lb.el.hidden = false;
    document.body.style.overflow = 'hidden';
    show(i);
    requestAnimationFrame(() => lb.el.classList.add('on'));
    lb.el.querySelector('.lb-close').focus();
  }
  function closeBox() {
    lb.open = false; lb.el.classList.remove('on');
    document.body.style.overflow = '';
    setTimeout(() => { if (!lb.open) { lb.el.hidden = true; stage.textContent = ''; } }, 250);
    idleAt = performance.now(); kick();
  }
  lb.el.querySelector('.lb-close').addEventListener('click', closeBox);
  lb.el.querySelector('.lb-prev').addEventListener('click', () => show(lb.i - 1));
  lb.el.querySelector('.lb-next').addEventListener('click', () => show(lb.i + 1));
  lb.el.addEventListener('click', (e) => { if (e.target === lb.el || e.target === stage) closeBox(); });
  addEventListener('keydown', (e) => {
    if (!lb.open) return;
    if (e.key === 'Escape') closeBox();
    else if (e.key === 'ArrowLeft') show(lb.i - 1);
    else if (e.key === 'ArrowRight') show(lb.i + 1);
  });

  // Size the wall to fill the screen under the header
  const fit = () => {
    const hdr = document.querySelector('.nav');
    root.style.height = (innerHeight - (hdr ? hdr.offsetHeight : 0)) + 'px';
    layout();
  };
  let rt = 0;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(fit, 150); });
  fit();
  idleAt = performance.now();
  kick();
})();
