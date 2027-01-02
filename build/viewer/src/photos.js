// Photo and model: one of the owner's photographs over the live model, drawn by a camera solved to stand where the picture was taken.
// photos/cams.json holds the cameras: pos (plan metres), yaw/pitch/roll (as cam.rotation), f = lens / picture width, aspect = height / width,
// err = median miss of the marked corners `pts` [u, v, x, y, z] in pixels at 1280, near = skip a wall the photographer stood in front of.
const CSS = `#photo,#cut2{-webkit-user-select:none;user-select:none}#photo{position:absolute;pointer-events:none}#cut2{position:absolute;touch-action:none;cursor:ew-resize}#cut2 i{position:absolute;top:0;bottom:0;width:2px;margin-left:-1px;background:#fff;box-shadow:0 0 4px #000;pointer-events:none}
#pbar{position:absolute;inset:auto 0 0;background:var(--bg);border-top:1px solid var(--ln);padding:7px 14px}#pbar .row{margin:0}#pbar input{flex:3 1 240px;width:auto}#pbar b{flex:1 1 180px}
.comparing :is(#panel,#room,#map,#mapBig,#help,#tip,#x),.shot :is(#pbar,#photo,#cut2){display:none!important}#cmps button{display:block;width:100%;margin:3px 0;text-align:left}`;
export async function photos({ $, cam, begin, end, resize }) {
  const el = (t, p, ...c) => { const e = Object.assign(document.createElement(t), p); e.append(...c); return e; }, url = c => 'photos/' + encodeURIComponent(c.file);
  const all = await fetch('photos/cams.json').then(r => r.ok ? r.json() : []).catch(() => []), has = await Promise.all(all.map(c => fetch(url(c), { method: 'HEAD' }).then(r => r.ok && !/html/.test(r.headers.get('content-type')), () => false))), list = all.filter((_, i) => has[i]);
  let c = null; $('cmpD').hidden = !list.length;
  document.head.append(el('style', { textContent: CSS }));
  const img = el('img', { id: 'photo', hidden: true, draggable: false }), line = el('i'), stage = el('div', { id: 'cut2', hidden: true }, line), title = el('b'), note = el('small');
  const range = el('input', { type: 'range', min: 0, max: 100, step: .5, ariaLabel: 'Slide to reveal the model behind the photograph', oninput: () => set(+range.value) }), B = (textContent, onclick) => el('button', { type: 'button', textContent, onclick });
  const bar = el('div', { id: 'pbar', hidden: true }, el('div', { className: 'row' }, title, 'Model', range, 'Photo', B('‹ Previous', () => step(-1)), B('Next ›', () => step(1)), B('Close', () => close())), note); document.body.append(img, stage, bar);
  function set(v) { range.value = v; img.style.clipPath = `inset(0 ${100 - v}% 0 0)`; line.style.left = v + '%'; }
  const drag = e => { const r = stage.getBoundingClientRect(); set(Math.min(100, Math.max(0, (e.clientX - r.left) / r.width * 100))); };
  stage.onpointerdown = e => { if (e.button) return; e.preventDefault(); stage.setPointerCapture(e.pointerId); drag(e); }; stage.onpointermove = e => stage.hasPointerCapture(e.pointerId) && drag(e);
  function open(n) {
    const first = !c; c = list[n]; if (!c) return; img.alt = 'Photograph: ' + c.title; img.src = url(c); title.textContent = c.title; note.textContent = `Slide, or drag across the picture, to reveal the model. Marked corners agree to ${c.err} pixels in 1280 (median).`;
    img.hidden = stage.hidden = bar.hidden = false; document.body.classList.add('comparing'); begin(c, first); resize(); set(first ? 100 : +range.value); range.focus({ preventScroll: true });
  }
  function close() { if (!c) return; c = null; img.hidden = stage.hidden = bar.hidden = true; img.removeAttribute('src'); document.body.classList.remove('comparing'); range.blur(); end(); }
  const step = n => open((list.indexOf(c) + n + list.length) % list.length);
  addEventListener('keydown', e => { if (!c) return; e.stopImmediatePropagation(); if (e.key === 'Escape') close(); }, true); // the viewer's own keys stay quiet; the slider takes the arrows
  $('cmps').append(...list.map((p, i) => B(p.title, () => open(i))));
  return {
    open, close, set, list, all, get cur() { return c; },
    size(c, w, h) { const k = Math.min(w, (h - bar.offsetHeight) / c.aspect); return [Math.round(k), Math.round(k * c.aspect)]; },
    lens(c, cv) { cam.fov = Math.atan(c.aspect / 2 / c.f) * 360 / Math.PI; cam.near = c.near || .06; const r = { left: cv.offsetLeft + 'px', top: cv.offsetTop + 'px', width: cv.offsetWidth + 'px', height: cv.offsetHeight + 'px' }; Object.assign(img.style, r); Object.assign(stage.style, r); }
  };
}
