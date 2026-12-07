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
