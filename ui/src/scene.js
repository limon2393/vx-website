import * as T from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { MODELS, building, PLUM } from './models.js';
import { gphouse } from './gphouse.js';

const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
function stage(host, { fov = 28, shadow = true } = {}) {
  const r = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power', preserveDrawingBuffer: !!window.__shot });
  r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.02; r.shadowMap.enabled = shadow; r.shadowMap.type = T.PCFShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(fov, 1, .1, 100), pm = new T.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .62;
  const key = new T.DirectionalLight(0xffffff, 2.1); key.position.set(5, 9, 7); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -.0004; key.shadow.normalBias = .03; scene.add(key);
  const rim = new T.DirectionalLight(0xe6cfe2, .8); rim.position.set(-6, 4, -4); scene.add(rim);
  const c = r.domElement; c.setAttribute('aria-hidden', 'true'); host.append(c);
  return { r, scene, cam, key, c };
}
/** Draws only when something moves, and only while on screen. */
function loop(host, st, step) {
  let raf = 0, seen = true; const tick = () => { raf = 0; const more = step(); if (more !== 'rest') st.r.render(st.scene, st.cam); if (more && seen) raf = requestAnimationFrame(tick); };
  const wake = () => { if (!raf && seen) raf = requestAnimationFrame(tick); };
  const size = () => { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; st.r.setSize(w, h, false); st.cam.aspect = w / h; st.fit?.(w / h); st.cam.updateProjectionMatrix(); wake(); };
  new ResizeObserver(size).observe(host); new IntersectionObserver(e => { seen = e[0].isIntersecting; wake(); }).observe(host); size(); return wake;
}
function drag(host, el, s, wake, limits) {
  let on = null;
  el.addEventListener('pointerdown', e => { on = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); host.classList.add('is-drag'); s.touched = true; });
  el.addEventListener('pointermove', e => { if (!on) return; s.ty += (e.clientX - on[0]) * .008; if (limits.y) s.ty = Math.max(limits.y[0], Math.min(limits.y[1], s.ty)); if (e.pointerType === 'mouse') s.tx = Math.max(limits.x[0], Math.min(limits.x[1], s.tx + (e.clientY - on[1]) * .005)); on = [e.clientX, e.clientY]; wake(); });
  for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, () => { on = null; host.classList.remove('is-drag'); });
  host.addEventListener('keydown', e => { const d = { ArrowLeft: -.25, ArrowRight: .25 }[e.key]; if (d) { s.ty += d; if (limits.y) s.ty = Math.max(limits.y[0], Math.min(limits.y[1], s.ty)); s.touched = true; e.preventDefault(); wake(); } });
}
function product(host) {
  const st = stage(host), root = new T.Group(), g = MODELS[host.dataset.model](); root.add(g); st.scene.add(root);
  const b = new T.Box3().setFromObject(g), mid = b.getCenter(new T.Vector3()), sp = b.getBoundingSphere(new T.Sphere()); g.position.sub(mid);
  const R = sp.radius, floor = new T.Mesh(new T.CircleGeometry(R * 6, 48), new T.ShadowMaterial({ opacity: .16 })); floor.rotation.x = -Math.PI / 2; floor.position.y = b.min.y - mid.y - .01; floor.receiveShadow = true;
  if (!['camera', 'reader', 'light', 'fire'].includes(host.dataset.model)) st.scene.add(floor);
  Object.assign(st.key.shadow.camera, { left: -R * 1.6, right: R * 1.6, top: R * 1.6, bottom: -R * 1.6, near: .1, far: 40 }); st.key.position.set(R * 2, R * 4, R * 3.2);
  const s = { x: .2, y: -.55, tx: .2, ty: -.55 }, zoom = +(host.dataset.zoom || 1);
  st.fit = a => { const d = R / Math.sin(st.cam.fov * Math.PI / 360) / Math.min(1, a) * .96 / zoom; st.cam.position.set(0, d * .16, d); st.cam.lookAt(0, 0, 0); };
  let last = performance.now();
  const wake = loop(host, st, () => { const n = performance.now(), dt = Math.min(.05, (n - last) / 1000); last = n; if (!s.touched && !calm && !window.__shot) s.ty += dt * .28; s.y += (s.ty - s.y) * .14; s.x += (s.tx - s.x) * .14; root.rotation.set(s.x * .5, s.y, 0); return (!s.touched && !calm) || Math.abs(s.ty - s.y) + Math.abs(s.tx - s.x) > .001; });
  drag(host, st.c, s, wake, { x: [-.4, 1] }); host.classList.add('is-live');
  if (window.__shot) window.__pose = (x, y) => { s.touched = true; s.x = s.tx = x; s.y = s.ty = y; wake(); };
}
/** GP House. The camera moves round the model, so the sun and shadows stay put and nothing is redrawn while it rests. */
const VIEWS = { // turn, tilt, distance (1 = whole building), and what to look at when it is not the middle
  all: [.24, .2, 1], access: [.98, .19, .2], cctv: [-.34, .24, 1.02], fire: [.42, .1, .74, [-1.6, .3, 0]], lighting: [-.26, .1, .98], air: [-.3, .17, .94], power: [.42, .48, 1.02], kitchen: [0, .1, .2] };
function hero(host) {
  const st = stage(host, { fov: 24 }), b = gphouse(), { scene, r } = st, mix = T.MathUtils.lerp; scene.add(b.group); st.key.position.set(7, 13, 14); st.key.color.set(0xfff4e4);
  Object.assign(st.key.shadow.camera, { left: -14, right: 14, top: 12, bottom: -11, near: 1, far: 50 }); st.key.shadow.camera.updateProjectionMatrix(); r.shadowMap.autoUpdate = false; r.shadowMap.needsUpdate = true;
  const fill = new T.DirectionalLight(0xdfe6ff, .7); fill.position.set(-8, 6, -12); scene.add(fill);
  const lit = new T.MeshStandardMaterial({ color: 0xa8208a, roughness: .4, emissive: 0xb01a8c, emissiveIntensity: .5 }), seen = new T.MeshBasicMaterial({ color: PLUM, depthTest: false, transparent: true, opacity: .9 }), cone = new T.MeshBasicMaterial({ color: 0xc43aa6, transparent: true, opacity: .17, depthWrite: false, side: T.DoubleSide });
  const deepLit = lit.clone(); deepLit.transparent = true; deepLit.emissiveIntensity = .3; let glowMap = null; const litMap = o => glowMap ||= Object.assign(o.clone(), { emissive: new T.Color(0xc01c98), emissiveIntensity: .34 });
  for (const k in b.extra) b.extra[k].forEach(m => { m.material = m.userData.cone ? cone : seen; m.renderOrder = 5; });
  // evening: lamps, lit floors and up-lights
  const night = new T.Group(); night.position.copy(b.group.position); scene.add(night); const warm = [];
  const point = (x, y, z, i, d) => { const l = new T.PointLight(0xffd3a0, 0, d, 1.6); l.position.set(x, y, z); l.userData.i = i; night.add(l); warm.push(l); };
  point(0, 3, 0, 26, 9); point(-4.6, b.TOP + .35, .6, 14, 5); point(4.6, b.TOP + .35, .6, 14, 5); point(-3.6, 1.5, 4.6, 7, 5); point(3.6, 1.5, 4.6, 7, 5); point(0, 3.6, -2.7, 12, 5);
  for (const x of [-1, 1]) { const l = new T.SpotLight(0xffcf9e, 0, 12, .42, .7, 1.2); l.position.set(x * 7.6, .15, 4.6); l.target.position.set(x * 6.6, 5, 1.2); l.userData.i = 34; night.add(l, l.target); warm.push(l); }
  const reset = () => { document.querySelectorAll('input[name=system]').forEach(i => { i.checked = false; }); document.querySelectorAll('.sys-text p').forEach(q => { q.hidden = q.dataset.for !== 'all'; }); host.classList.remove('was-used'); go('all'); if (!calm) { moving = true; mark(); } };
  const gc = document.createElement('canvas'); gc.width = gc.height = 64; const gx = gc.getContext('2d'), gr = gx.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,226,170,1)'); gr.addColorStop(.25, 'rgba(255,200,120,.45)'); gr.addColorStop(1, 'rgba(255,180,90,0)'); gx.fillStyle = gr; gx.fillRect(0, 0, 64, 64);
  const halo = new T.SpriteMaterial({ map: new T.CanvasTexture(gc), blending: T.AdditiveBlending, depthWrite: false, transparent: true }); for (const p of b.lampAt) { const q = new T.Sprite(halo); q.position.set(...p); q.scale.setScalar(1.5); night.add(q); }
  for (const m of [b.inner, b.ceil]) m.emissive.set(0xffc27d);
  const sun = new T.Color(0xfff4e4), moon = new T.Color(0x8d9cff), glassDay = b.glass.color.clone(), hallDay = b.hall.color.clone(), glassNight = new T.Color(0xffdca6);
  const s = { y: .24, p: .2, d: 1, n: 0, g: 1, t: new T.Vector3(0, 0, 0) }, to = { y: .24, p: .2, d: 1, n: 0, g: 1, t: new T.Vector3(0, 0, 0) }; let base = 40, key = 'all', moving = !calm && !window.__shot, rest = 0, last = 0, sway = 0, steady = false, slow = 0, count = 0, level = 0; const settle = performance.now() + 3000; const pt = new Map();
  st.fit = a => { base = 57 / Math.min(a, 1.75); };
  const evening = n => { st.key.intensity = mix(2.3, .28, n); st.key.color.lerpColors(sun, moon, n); fill.intensity = mix(.7, .16, n); scene.environmentIntensity = mix(.62, .1, n); night.visible = n > .02; warm.forEach(l => l.intensity = l.userData.i * n); halo.opacity = n * .85; b.lamp.emissiveIntensity = mix(.15, 3.2, n); b.inner.emissiveIntensity = mix(0, .5, n); b.ceil.emissiveIntensity = mix(0, 1.7, n); b.glass.color.lerpColors(glassDay, glassNight, n * .85); b.hall.color.lerpColors(hallDay, glassNight, n * .6); };
  // small names on the equipment, kept on the page as text so they stay sharp
  const layer = document.createElement('div'), v = new T.Vector3(), eye = new T.Vector3(); layer.className = 'scene-names'; layer.setAttribute('aria-hidden', 'true'); if (!window.__shot) host.append(layer); let shown = [];
  const label = () => { const W = host.clientWidth, Hh = host.clientHeight, put = []; st.cam.updateMatrixWorld();
    for (const o of shown) { v.copy(o.at).add(b.group.position); eye.copy(st.cam.position).sub(v).normalize(); let ok = !o.face || eye.dot(o.face) > .12; v.project(st.cam); let x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * Hh; ok = ok && v.z < 1 && x > o.w / 2 + 6 && x < W - o.w / 2 - 6 && y > 26 && y < Hh - 60;
      if (ok) { for (let i = 0; i < put.length; i++) if (Math.abs(put[i][0] - x) < (put[i][2] + o.w) / 2 + 4 && Math.abs(put[i][1] - y) < 24) { y = put[i][1] - 25; i = -1; } put.push([x, y, o.w]); o.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`; }
      o.el.classList.toggle('is-on', ok); } };
  const place = () => { const d = base * s.d; st.cam.position.set(s.t.x + d * Math.sin(s.y) * Math.cos(s.p), s.t.y + d * Math.sin(s.p), s.t.z + d * Math.cos(s.y) * Math.cos(s.p)); st.cam.lookAt(s.t); b.glass.opacity = .3 * s.g; b.hall.opacity = .34 * s.g; label(); evening(s.n); };
  const wake = loop(host, st, () => {
    let more = 0; const now = performance.now(), dt = Math.min(.25, (now - last) / 1000), f = calm || window.__shot ? 1 : 1 - Math.exp(-dt * 5.5);
    const gone = (now - last) / 1000; if (gone > 0 && gone < 1.5 && now > settle) { if (gone >= .03 || !steady) { slow += gone; if (++count === 12) { if (slow / count > .058) { if (level < 2) { level++; st.r.setPixelRatio(level === 1 ? Math.min(devicePixelRatio || 1, 1) : .7); st.r.setSize(host.clientWidth, host.clientHeight, false); } else if (moving) { moving = false; mark(); } } slow = count = 0; } } }
    const idle = moving && !pt.size && now > rest; if (idle && steady && dt < .03) return 'rest'; last = now; // about 30 pictures a second is enough for the slow turn
    if (idle) { if (to.d > .9) to.y += dt * .13; else { sway += dt; to.y += Math.cos(sway * .5) * dt * .055; } }
    for (const k of ['y', 'p', 'd', 'n', 'g']) { s[k] += (to[k] - s[k]) * f; more += Math.abs(to[k] - s[k]); } s.t.lerp(to.t, f); more += s.t.distanceTo(to.t); place(); steady = more < .02; return moving || more > .0015; });
  const go = (k, move = true) => {
    key = k; for (const n in b.parts) { b.parts[n].forEach(m => { m.material = n === k ? (m.userData.own.map ? litMap(m.userData.own) : lit) : m.userData.own; }); b.extra[n].forEach(m => { m.visible = n === k; }); }
    for (const n in b.deep) b.deep[n].forEach((m, i) => { m.visible = n === k; if (m.material.color.getHex() === 0xe3e0e5) m.material = deepLit; });
    to.n = k === 'lighting' ? 1 : 0; to.g = k === 'access' || k === 'kitchen' ? .25 : k === 'cctv' ? .6 : 1;  host.classList.toggle('is-night', k === 'lighting');
    layer.textContent = ''; shown = (b.names[k] || []).map(o => { const el = document.createElement('span'); el.textContent = o.text; layer.append(el); return { ...o, el, w: el.offsetWidth || 60 }; });
    if (move) { rest = performance.now() + 2500; const w = VIEWS[k], q = b.spots[k]; const near = Math.round((s.y - w[0]) / (Math.PI * 2)) * Math.PI * 2; to.y = w[0] + near; to.p = w[1]; to.d = w[2]; w[3] ? to.t.set(...w[3]) : w[2] < .6 && q ? to.t.copy(q).add(b.group.position) : to.t.set(0, 0, 0); }
    wake(); };
  const spin = (dy, dp, k = 1) => { rest = performance.now() + 5000; to.y += dy; to.p = Math.max(.03, Math.min(1.25, to.p + dp)); to.d = Math.max(.2, Math.min(1.25, to.d * k)); if (to.d > .9) to.t.set(0, 0, 0); wake(); };
  let gap = 0; const el = st.c;
  el.addEventListener('pointerdown', e => { pt.set(e.pointerId, [e.clientX, e.clientY]); el.setPointerCapture(e.pointerId); host.classList.add('is-drag', 'was-used'); gap = 0; });
  el.addEventListener('pointermove', e => { const o = pt.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; pt.set(e.pointerId, [e.clientX, e.clientY]); if (pt.size === 2) { const [a, c] = [...pt.values()], g = Math.hypot(a[0] - c[0], a[1] - c[1]); if (gap) spin(0, 0, gap / g); gap = g; } else spin(-dx * .0075, dy * .005); });
  for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, e => { pt.delete(e.pointerId); gap = 0; if (!pt.size) host.classList.remove('is-drag'); });
  host.addEventListener('keydown', e => { const m = { ArrowLeft: [-.3, 0], ArrowRight: [.3, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1], '+': [0, 0, .85], '=': [0, 0, .85], '-': [0, 0, 1.18] }[e.key]; if (m && e.target === host) { spin(...m); e.preventDefault(); } });
  host.querySelectorAll('[data-move]').forEach(n => n.addEventListener('click', () => { const m = { left: [-.6, 0], right: [.6, 0], in: [0, 0, .78], out: [0, 0, 1.28] }[n.dataset.move]; if (m) { spin(...m); host.classList.add('was-used'); } else reset(); }));
  const hold = host.querySelector('.scene-hold'); function mark() { if (hold) { hold.setAttribute('aria-pressed', !moving); hold.setAttribute('aria-label', moving ? 'Stop the building turning' : 'Let the building turn'); } } hold?.addEventListener('click', () => { moving = !moving; rest = 0; last = performance.now(); mark(); wake(); }); mark();
  document.addEventListener('vx:system', e => go(e.detail)); go('all', false); place(); host.classList.add('is-live'); wake();
  if (window.__shot) { window.__go = k => go(k); window.__info = () => [r.info.render.calls, r.info.render.triangles]; window.__turn = (y, p, d) => { to.y = y; to.p = p; to.d = d; to.t.set(0, 0, 0); wake(); }; }
}
/** Three states of the same building, drawn once as pictures for the home page (never sent live). */
function phase(host) {
  const st = stage(host, { fov: 24 }), { group: g } = building(), root = new T.Group(); root.add(g); st.scene.add(root); root.rotation.y = -.5; g.updateMatrixWorld(true);
  Object.assign(st.key.shadow.camera, { left: -9, right: 9, top: 11, bottom: -9, near: 1, far: 40 }); st.key.position.set(9, 13, 11); st.scene.environmentIntensity = .5; st.key.intensity = 1.9;
  st.fit = a => { const d = 28.6; st.cam.position.set(0, d * .16, d); st.cam.lookAt(0, .75, 0); };
  const kind = host.dataset.phase, F = 2, mat = (c, r = .6, o = {}) => new T.MeshStandardMaterial({ color: c, roughness: r, ...o });
  const all = []; g.traverse(m => m.isMesh && all.push(m));
  const bb = m => { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld), k = new T.Matrix4().copy(g.matrixWorld).invert(); return b.applyMatrix4(k); };
  const tube = (a, b, r, m) => { const A = new T.Vector3(...a), B = new T.Vector3(...b), o = new T.Mesh(new T.CylinderGeometry(r, r, A.distanceTo(B), 10), m); o.position.copy(A).lerp(B, .5); o.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), B.clone().sub(A).normalize()); o.castShadow = true; g.add(o); };
  if (kind === 'design') {
    const fill = new T.MeshBasicMaterial({ color: 0x87497c, transparent: true, opacity: .55, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 });
    for (const m of all) {
      const b = bb(m), size = b.getSize(new T.Vector3()), v = Math.max(size.x, size.y, size.z); if (v < .22) { m.visible = false; continue; }
      const big = v > 4, round = m.geometry.type !== 'CylinderGeometry' && m.geometry.type !== 'IcosahedronGeometry'; m.geometry.computeBoundingBox(); const q = m.geometry.boundingBox, z = q.getSize(new T.Vector3()), c = q.getCenter(new T.Vector3());
      const box = new T.BoxGeometry(z.x, z.y, z.z); box.translate(c.x, c.y, c.z);
      const l = new T.LineSegments(new T.EdgesGeometry(round ? box : m.geometry, 35), new T.LineBasicMaterial({ color: big ? 0xffffff : 0xf6dcef, transparent: true, opacity: big ? 1 : .6 })); m.add(l); m.material = fill; m.castShadow = m.receiveShadow = false;
    }
    const dim = new T.MeshBasicMaterial({ color: 0xe59ccf }); const X = -4.35;
    tube([X, 0, 2.4], [X, 6, 2.4], .022, dim); for (let i = 0; i < 4; i++) tube([X - .16, i * F, 2.4], [X + .16, i * F, 2.4], .022, dim);
    tube([-3.6, -.12, 3.95], [3.6, -.12, 3.95], .022, dim); for (const x of [-3.6, 0, 3.6]) tube([x, -.12, 3.79], [x, -.12, 4.11], .022, dim);
  } else if (kind === 'build') {
    for (const m of all) { const b = bb(m), sz = b.getSize(new T.Vector3()), flat = sz.x > 7 && sz.z > 4, col = sz.y > 1.7 && sz.y < 2 && sz.x < .2 && sz.z < .2; m.visible = flat ? true : col ? true : b.max.y < F + .02 && b.min.x > -3.8 && b.max.x < 3.7 && b.max.z < 2.4 || (sz.y > 1.7 && b.max.y < 2 * F && sz.x > 7); }
    const steel = mat(0xd9ccd8, .4, { metalness: .3 }), pl = mat(0xc2a5bb, .8), c = mat(0xffb3e6, .45);
    for (let lv = 0; lv <= 3; lv++) for (const z of [2.65, 3.25]) { for (let i = 0; i <= 4; i++) { const x = -3.5 + i * 1.05; if (lv < 3) tube([x, -.1 + lv * F, z], [x, -.1 + (lv + 1) * F, z], .03, steel); } if (lv) tube([-3.6, lv * F - .25, z], [.8, lv * F - .25, z], .028, steel); }
    for (let lv = 1; lv <= 3; lv++) { const o = new T.Mesh(new T.BoxGeometry(4.4, .05, .56), pl); o.position.set(-1.4, lv * F - .22, 2.95); o.castShadow = o.receiveShadow = true; g.add(o); }
    for (let lv = 0; lv < 3; lv++) tube([-3.5 + lv * 1.05, -.1 + lv * F, 3.27], [-2.45 + lv * 1.05, 1.9 + lv * F, 3.27], .024, steel);
    const mx = 4.75, mz = -1.5, top = 8.5, w = .2; for (const [a, b] of [[-w, -w], [w, -w], [w, w], [-w, w]]) tube([mx + a, -.1, mz + b], [mx + a, top, mz + b], .035, c);
    for (let y = 0; y < top - .4; y += .45) { tube([mx - w, y, mz + w], [mx + w, y + .45, mz + w], .02, c); tube([mx + w, y, mz + w], [mx + w, y + .45, mz - w], .02, c); }
    for (const z of [-w, w]) tube([mx + 1.6, top, mz + z], [mx - 7.2, top, mz + z], .035, c); tube([mx + .1, top + .5, mz], [mx - 7.2, top + .28, mz], .03, c); for (let x = 0; x < 7; x += .5) { tube([mx - x, top, mz + w], [mx - x - .25, top + .45, mz], .018, c); tube([mx - x - .25, top + .45, mz], [mx - x - .5, top, mz + w], .018, c); }
    const cw = new T.Mesh(new T.BoxGeometry(.7, .6, .5), mat(0x2a2129, .6)); cw.position.set(mx + 1.3, top - .2, mz); g.add(cw);
    tube([.6, top, mz], [.6, 7.35, mz], .014, steel); const load = new T.Mesh(new T.BoxGeometry(1.7, .16, .5), c); load.position.set(.6, 7.05, mz); load.castShadow = true; g.add(load); tube([.6, 7.4, mz], [-.15, 7.12, mz], .012, steel); tube([.6, 7.4, mz], [1.35, 7.12, mz], .012, steel);
    for (let i = 0; i < 3; i++) { const o = new T.Mesh(new T.BoxGeometry(1.1, .14, .6), i % 2 ? pl : steel); o.position.set(3.4, -.05 + i * .16, 3.0); o.castShadow = true; g.add(o); }
  } else {
    const warm = mat(0xfff1d6, .4, { emissive: 0xffc56b, emissiveIntensity: 1.5 }), plum = mat(PLUM, .4, { emissive: PLUM, emissiveIntensity: .35 }), pk = mat(0xc88fb8, .5), { systems } = { systems: g.userData.systems };
    for (const k in systems) for (const m of systems[k]) m.material = k === 'lighting' ? warm : k === 'access' || k === 'fire' ? plum : k === 'cctv' ? mat(0xffffff, .4) : k === 'kitchen' ? pk : mat(0xe9dfe9, .5);
    for (let i = 0; i < 3; i++) for (const x of [-1.9, 1.6]) { const l = new T.PointLight(0xffc98a, 5, 5, 1.8); l.position.set(x, i * F + 1.35, .6); g.add(l); }
    const skin = [0xd9a98a, 0x8a5a44, 0xb98062], cloth = [PLUM, 0x2a2129, 0xf4eef4, 0xc88fb8]; [[-.6, .02, 1.5], [2.9, .02, 1.4], [-2.3, .02, -1.25], [.35, F, 1.7], [2.8, F, .4], [-1.6, F, .1], [.4, 2 * F, .2], [2.0, 2 * F, 1.6], [-2.7, 2 * F, .9]].forEach(([x, y, z], i) => { const b = new T.Mesh(new T.CapsuleGeometry(.12, .5, 6, 16), mat(cloth[i % 4], .8)), h = new T.Mesh(new T.SphereGeometry(.11, 20, 14), mat(skin[i % 3], .7)); b.position.set(x, y + .42, z); h.position.set(x, y + .92, z); b.castShadow = h.castShadow = true; g.add(b, h); });
  }
  loop(host, st, () => false); host.classList.add('is-live');
}
function start(h) { try { window.__shot && h.dataset.phase ? phase(h) : h.dataset.scene === 'building' ? hero(h) : product(h); } catch (e) { h.classList.add('no-3d'); console.warn('3D is not available here', e); } }
document.querySelectorAll('[data-scene]').forEach(start);
