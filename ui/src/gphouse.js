/* GP House, Dhaka. One unit is about 4.8 m; an office floor is .74 high. The front looks towards +z.
   The plaza is the ground floor, so the first office floor is Level 1. */
import * as T from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { M, S, add, box, cyl, H, generator, kitchen, vrf } from './models.js';

const memo = {}, Q = (c, r = .6, m = 0) => memo[[c, r, m]] ||= S(c, r, m);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function brick() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#c4a093'; x.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 16; r++) for (let i = -1; i < 5; i++) { const v = rnd() * 26 - 13; x.fillStyle = `rgb(${158 + v},${76 + v * .7},${56 + v * .6})`; x.fillRect(i * 64 + (r % 2) * 32 + 1, r * 16 + 1, 62, 14); }
  const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}
/** Joins every mesh of a group by material, so a turn of the model needs a few dozen draws instead of thousands. */
function join(from, to, one) {
  from.updateMatrixWorld(true); const bins = new Map(), inv = new T.Matrix4().copy(from.matrixWorld).invert();
  from.traverse(m => { if (!m.isMesh || Array.isArray(m.material)) return; const k = one || m.material, id = k.uuid + (m.castShadow ? 1 : 0); let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone(); for (const n in g.attributes) if (!['position', 'normal', 'uv'].includes(n)) g.deleteAttribute(n); g.clearGroups(); g.applyMatrix4(new T.Matrix4().multiplyMatrices(inv, m.matrixWorld)); if (!bins.has(id)) bins.set(id, { mat: k, cast: m.castShadow, recv: m.receiveShadow, list: [] }); bins.get(id).list.push(g); });
  const out = []; for (const b of bins.values()) { const o = new T.Mesh(mergeGeometries(b.list), b.mat); o.castShadow = b.cast; o.receiveShadow = b.recv; to.add(o); out.push(o); } return out;
}

export function gphouse() {
  const st = new T.Group(), tex = brick(), bricks = [];             // st holds the still parts
  const sys = {}, over = {}; const box0 = (w, h, d) => new T.BoxGeometry(w, h, d);
  for (const k of ['access', 'cctv', 'fire', 'lighting', 'air', 'power', 'kitchen']) { sys[k] = new T.Group(); over[k] = new T.Group(); }
  const conc = S(0xd8d3cd, .85), pave = S(0xbfb8b4, .9), pave2 = S(0xaaa4a2, .92), step = S(0xb1a9a5, .92), roof = S(0x747b80, .55, .1), under = S(0xa3a9ac, .7), post = S(0x9fa3a5, .5, .3), white = S(0xf1f1ef, .5), leaf = S(0x5b8a48, .95), leaf2 = S(0x47753f, .95), grass = S(0x7fa062, .95), core = S(0xcfcac5, .9), mull = S(0xc9d4d1, .45, .3), wood = S(0xb9946e, .7), desk = S(0xece8e3, .6), seat = S(0x59636b, .8), road = S(0x6d6b70, .95), dark = S(0x2a2d31, .5);
  const inner = S(0xe4dfd8, .85), ceil = S(0xf4f1ec, .9);              // these glow in the evening
  const glass = new T.MeshPhysicalMaterial({ color: 0x5b9f97, roughness: .04, metalness: .15, transparent: true, opacity: .3, side: T.DoubleSide, depthWrite: false, envMapIntensity: 1.6 });
  const hall = new T.MeshPhysicalMaterial({ color: 0x3f8c86, roughness: .04, metalness: .2, transparent: true, opacity: .34, side: T.DoubleSide, depthWrite: false, envMapIntensity: 1.6 });
  const pc = document.createElement('canvas'); pc.width = 128; pc.height = 144; const px = pc.getContext('2d'); px.fillStyle = '#c9d2da'; px.fillRect(0, 0, 128, 144); for (let i = 0; i < 4; i++) for (let j = 0; j < 6; j++) { const g = px.createLinearGradient(0, j * 23, 0, j * 23 + 22); g.addColorStop(0, '#1d3f78'); g.addColorStop(1, '#12284f'); px.fillStyle = g; px.fillRect(4 + i * 30.5, 4 + j * 23, 28.5, 21); }
  const pt = new T.CanvasTexture(pc); pt.colorSpace = T.SRGBColorSpace; pt.anisotropy = 8; const solar = new T.MeshStandardMaterial({ map: pt, roughness: .22, metalness: .35 });
  const flap = new T.MeshPhysicalMaterial({ color: 0xbfe6ea, roughness: .05, transparent: true, opacity: .55, side: T.DoubleSide, depthWrite: false });
  const lamp = S(0xfff6e2, .4, 0, { emissive: 0xffd9a0, emissiveIntensity: .15 });
  const names = {}, name = (k, text, at, face) => (names[k] ||= []).push({ text, at, face }), LF = new T.Vector3(.56, 0, .83), RF = new T.Vector3(-.56, 0, .83), FRONT = new T.Vector3(0, 0, 1);
  const pane = (to, w, h, m, x, y, z, ry = 0) => { const o = add(to, new T.PlaneGeometry(w, h), m, x, y, z, 0, ry); o.castShadow = o.receiveShadow = false; return o; };
  const BASE = 1.0, FH = .74, N = 7, L = 5.3, D = 2.7, F0 = BASE + .62, TOP = F0 + N * FH, spots = [];
  const wingAt = s => { const w = new T.Group(); w.rotation.y = -s * .6; w.position.set(s * 4.55, 0, -.35); return w; };
  const person = (to, x, y, z, i, ry = 0) => { const c = [0x902478, 0x2b3a55, 0xf0ece6, 0x4d6b57, 0xb4849c, 0x3a3438][i % 6], sk = [0xc68f6d, 0x8a5a44, 0xa8734f][i % 3], g = new T.Group(); g.position.set(x, y, z); g.rotation.y = ry; to.add(g); add(g, new T.CapsuleGeometry(.04, .09, 4, 10), Q(c, .85), 0, .2, 0); for (const d of [-.018, .018]) add(g, cyl(.017, .015, .15, 8), dark, d, .075, 0); add(g, new T.SphereGeometry(.032, 12, 10), Q(sk, .7), 0, .325, 0); };
  const thin = (to, key, geo, grow, x, y, z, rx = 0, ry = 0, rz = 0) => { add(to[key], geo, M.soft, x, y, z, rx, ry, rz); const m = add(to['_' + key], geo, M.soft, x, y, z, rx, ry, rz); m.scale.set(...grow); };

  const podium = new T.Group(), under0 = new T.Group(), wall = S(0xd8d3cd, .85), top = S(0xbfb8b4, .9);
  const plant = { air: new T.Group(), power: new T.Group() };
  /* ---- ground, road, plaza and steps ---- */
  add(st, box(21, .2, 15.4, .06), S(0xb7aab8, .9), 0, -.12, .4); add(st, box0(20.6, .02, 12.2), pave, 0, -.01, -1); add(st, box0(20.6, .02, 2.5), road, 0, -.01, 6.4); add(st, box0(20.6, .06, .12), conc, 0, .02, 5.12);
  for (let i = 0; i < 9; i++) add(st, box0(1.1, .01, .06), white, -9 + i * 2.25, .005, 6.4);
  for (const s of [-1, 1]) { add(st, box0(5.2, .04, 1.9), grass, s * 7.4, .01, 3.9); add(st, box0(.5, .04, 9), grass, s * 9.9, .01, -2.3); }
  add(st, box0(19.4, .04, .7), grass, 0, .01, -6.6);
  for (const [x, z, w, d] of [[0, -7.05, 20.4, .09], [-10.2, -1, .09, 12.1], [10.2, -1, .09, 12.1], [-6.9, 5, 6.6, .09], [6.9, 5, 6.6, .09]]) { add(st, box0(w, .34, d), conc, x, .17, z); add(st, box0(w + .04, .04, d + .05), white, x, .36, z); }
  add(podium, box(16.2, BASE, 5.4, .02), wall, 0, BASE / 2, -1.5); add(podium, box(6.6, BASE, 2.2, .02), wall, 0, BASE / 2, 1.6); add(podium, box0(16.2, .03, 5.4), top, 0, BASE + .005, -1.5); add(podium, box0(6.6, .03, 2.2), top, 0, BASE + .005, 1.6);
  for (let i = 0; i < 14; i++) add(podium, box0(.012, .034, 5.9), top, -3.2 + i * .49, BASE + .005, -.2);
  for (let i = 0; i < 10; i++) add(podium, box0(1.0, .42, .04), hall, -7.2 + i * 1.6, .5, -4.22);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 12; i++) { const h = BASE - (i + 1) * .077; add(st, box0(2.5, h, .2), i % 2 ? step : conc, s * 2.05, h / 2, 2.8 + i * .2); add(st, box0(2.4, .012, .02), lamp, s * 2.05, h - .02, 2.905 + i * .2); }
    add(st, box(.2, .7, 2.5, .02), conc, s * .74, .35, 3.95); add(st, box(.3, .34, 2.3, .1), leaf, s * .74, .82, 3.9); add(st, box(.2, .5, 2.5, .02), conc, s * 3.4, .25, 3.95); add(st, box(.3, .3, 2.4, .1), leaf2, s * 3.4, .62, 3.95);
    for (const x of [1.3, 2.8]) { add(st, cyl(.012, .012, 2.55, 8), post, s * x, BASE - .12, 3.95, Math.atan2(2.4, -.92), 0, 0); for (let i = 0; i < 6; i++) add(st, cyl(.009, .009, .36, 6), post, s * x, BASE - .11 - i * .167, 2.85 + i * .44); }
  }
  add(st, box0(1.28, .03, 2.5), pave2, 0, .01, 4); add(st, box0(1.3, .9, .06), dark, 0, .47, 2.72); pane(st, 1.2, .8, hall, 0, .45, 2.77); add(st, box(1.7, .2, .5, .02), conc, 0, 1.06, 2.95); add(st, box(1.7, .16, .06, .01), white, 0, 1.24, 3.17);

  /* ---- the two wings ---- */
  const wing = s => {
    const w = wingAt(s), t = {}; st.add(w); w.updateMatrixWorld(true); const at = (x, y, z) => w.localToWorld(new T.Vector3(s * x, y, z)); const X = v => s * v; // +x is the outer end
    for (const k in sys) { t[k] = wingAt(s); sys[k].add(t[k]); t['_' + k] = wingAt(s); over[k].add(t['_' + k]); }
    add(w, box0(1.0, TOP - BASE, D - .7), core, X(-L / 2 + .75), (TOP + BASE) / 2, -.3); add(w, box0(.3, TOP - BASE, D - 1.3), core, X(L / 2 + .1), (TOP + BASE) / 2, -.55);
    for (const [bw, bd, bz] of [[.62, 1.55, D / 2 - .45], [.62, .9, -D / 2 + .3]]) { const h = TOP + .22, mk = (a, b) => { const q = tex.clone(); q.repeat.set(a / 1.1, b / 1.1); q.needsUpdate = true; return new T.MeshStandardMaterial({ map: q, roughness: .9 }); }, sd = mk(bd, h), fr = mk(bw, h), o = new T.Mesh(box0(bw, h, bd), [sd, sd, core, core, fr, fr]); o.position.set(X(L / 2 + .3), h / 2, bz); o.castShadow = o.receiveShadow = true; const hold = wingAt(s); hold.add(o); bricks.push(hold); }
    for (let i = 0; i < 5; i++) for (const z of [D / 2 - .3, -D / 2 + .3]) add(w, cyl(.085, .085, .62, 16), post, X(-L / 2 + .5 + i * 1.08), BASE + .31, z);
    pane(w, L - 1, .55, glass, X(.2), BASE + .32, -.2); add(w, box0(L - .4, .02, D - .2), ceil, 0, F0 - .06, 0);
    for (let f = 0; f <= N; f++) {
      const y = F0 + f * FH, last = f === N, off = f >= N - 1 ? .25 : 0, len = L - off * 2;
      add(w, box(len + .1, .1, D + .56, .015), conc, X(off), y, .04); if (last) break;
      add(w, box0(len - .1, .02, D - .1), inner, X(off), y + .06, 0); add(w, box0(len - .1, .015, D - .1), ceil, X(off), y + FH - .058, 0);
      const h = FH - .1, m = y + .05 + h / 2; for (const z of [D / 2 - .06, -D / 2 + .06]) { pane(w, len - .25, h, glass, X(off), m, z); for (let i = 0; i <= 12; i++) add(w, box0(.02, h, .03), mull, X(off - len / 2 + .13 + i * (len - .26) / 12), m, z); add(w, box0(len - .25, .018, .03), mull, X(off), y + .3, z); }
      pane(w, D - .2, h, glass, X(-L / 2 + .12 + off * 2), m, 0, H);
      if (s < 0 && f === 0) lobby(w, t, X, y); else for (const x of [-1.25, -.45, .35, 1.15, 1.95]) for (const z of [.75, -.15, -.95]) { if (x < -1 && z < 0) continue; add(w, box0(.5, .02, .26), desk, X(x), y + .22, z); for (const d of [-.23, .23]) add(w, box0(.015, .15, .24), post, X(x + d), y + .14, z); add(w, box0(.19, .11, .012), dark, X(x), y + .3, z - .05); add(w, box0(.13, .02, .13), seat, X(x), y + .16, z + .24); add(w, box0(.13, .14, .02), seat, X(x), y + .25, z + .31); if (rnd() > .62) person(w, X(x), y + .03, z + .24, Math.floor(rnd() * 18), Math.PI); }
      { const dx = X(-L / 2 + .9 + off * 1.2), dz = D / 2 - .63; add(w, box0(.34, .54, .02), wood, dx, y + .33, dz + .01); add(w, box0(.02, .5, .025), post, dx, y + .32, dz + .012); add(w, box0(.06, .3, .026), glass, dx + .1, y + .38, dz + .014); thin(t, 'access', box(.06, .11, .03, .01), [1.35, 1.35, 1.2], dx + .25, y + .33, dz + .025); }
      const c = y + FH - .06;
      for (const z of [D / 2 - .42, -.1, -D / 2 + .4]) add(w, box0(len - 1.7, .018, .06), lamp, X(off + .3), c - .015, z);
      thin(t, 'fire', cyl(.016, .016, len - .6, 8), [1.7, 1, 1.7], X(off), c - .05, D / 2 - .2, 0, 0, H); for (const x of [-1.4, -.3, .8, 1.9]) thin(t, 'fire', cyl(.045, .03, .04, 14), [1.4, 1.6, 1.4], X(x), c - .08, D / 2 - .2);
      thin(t, 'air', box0(len - 1.7, .09, .24), [1, .9, 1], X(off + .3), c - .07, .35); for (const x of [-.9, .3, 1.5]) thin(t, 'air', box0(.2, .02, .34), [1, 1.4, 1], X(x), c - .13, .35);
    }
    thin(t, 'fire', cyl(.04, .04, TOP - BASE, 12), [1.2, 1, 1.2], X(L / 2 - .25), (TOP + BASE) / 2, D / 2 - .2);
    const r = new T.Group(); r.position.set(X(.45), TOP + .86, .45); r.rotation.z = s * .085; r.rotation.x = .02; w.add(r); // the great roof
    add(r, box(L + 2.6, .13, D + 2.5, .03), roof, 0, 0, 0); add(r, box0(L + 2.3, .03, D + 2.2), under, 0, -.08, 0); for (const z of [1, -1]) add(r, box0(L + 2.62, .17, .05), post, 0, -.02, z * (D / 2 + 1.26));
    for (let i = 0; i <= 12; i++) add(r, box0(.03, .05, D + 2.2), post, -(L + 2.2) / 2 + i * (L + 2.2) / 12, -.12, 0); for (let i = 0; i <= 6; i++) add(r, box0(L + 2.2, .05, .03), post, 0, -.12, -(D + 2.1) / 2 + i * (D + 2.1) / 6);
    const rp = new T.Group(); t.power.add(rp); rp.position.copy(r.position); rp.rotation.copy(r.rotation); // solar panels follow the slope of the roof
    for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) { const q = new T.Group(); q.position.set(-3.2 + i * .8, .16, -1.72 + j * 1.14); q.rotation.x = .17; rp.add(q); add(q, box0(.74, .025, .84), solar, 0, 0, 0); const rf = new T.Group(); rf.position.copy(r.position); rf.rotation.copy(r.rotation); w.add(rf); for (const d of [-.3, .3]) add(rf, box0(.02, .1, .02), post, q.position.x + d, .11, q.position.z - .36); }
    for (const x of [-1.9, -.1, 1.7]) for (const z of [-.9, .95]) add(w, cyl(.07, .07, .78 + x * .085, 16), post, X(x), TOP + .37 + x * .042, z);
    for (const x of [-.95, 0, .95]) { const u = vrf(); u.scale.setScalar(.19); u.position.set(X(x), TOP + .05, .55); t.air.add(u); }
    for (const z of [D / 2 - .1, D / 2 + .32]) add(w, box0(.05, TOP - BASE + .5, .05), white, X(-L / 2 - .12), (TOP + BASE) / 2 + .25, z); for (let i = 0; i < 13; i++) add(w, box0(.035, .035, .44), white, X(-L / 2 - .12), BASE + .3 + i * .47, D / 2 + .11);
    add(w, box(L - .6, .22, .5, .03), conc, X(.2), BASE + .11, D / 2 + .62); add(w, box(L - .7, .24, .42, .1), leaf, X(.2), BASE + .3, D / 2 + .62);
    for (const x of [-1.15, .75]) { const a = new T.Group(); a.position.set(X(x), TOP + .05, -.82); t.air.add(a); add(a, box(1.5, .46, .66, .02), M.soft, 0, .25, 0); for (const d of [-.38, 0, .38]) add(a, box0(.015, .44, .67), M.grey, d, .25, 0); for (const d of [-.56, .56]) { add(a, cyl(.17, .17, .03, 24), M.dark, d, .26, .335, H); add(a, cyl(.05, .05, .04, 14), M.steel, d, .26, .345, H); } add(a, box0(.3, .3, .5), M.soft, 0, .2, .5); }
    if (s < 0) name('air', 'AHU', at(.75, TOP + .42, -.5)); else name('air', 'VRF', at(0, TOP + .42, .7));
    if (s > 0) { name('power', 'Solar panels', at(.45, TOP + 1.35, .4)); name('fire', 'Smoke detectors', at(.8, F0 + 4 * FH - .2, D / 2 - .2), RF); name('lighting', 'Office lighting', at(.4, F0 + 5 * FH - .15, D / 2), RF); }
    else { name('access', 'HID reader', at(-2.0, F0 + .42, D / 2 - .58), LF); name('fire', 'Fire riser', at(L / 2 - .25, F0 + 2 * FH, D / 2 - .1), LF); name('lighting', 'Wall lights', at(L / 2 + .3, 3, D / 2 + .4)); name('cctv', 'Floor camera', at(-L / 2 + .4, F0 + 4 * FH, D / 2 + .25), LF); }
    if (s < 0) spots.push(['access', w.localToWorld(new T.Vector3(X(-.55), F0 + .25, .4))]);
  };
  /* Level 1 of the left wing: waiting area, reception, then the flap barriers at the inner end, just before the bridge to the middle building */
  function lobby(w, t, X, y) {
    const fl = y + .07, a = t.access, B = -.98, C = .42;
    add(w, box(.24, .24, 1.15, .02), wood, X(C), fl + .12, .1); add(w, box(.32, .02, 1.22, .005), white, X(C), fl + .25, .1); add(w, box0(.02, .5, 1.3), wood, X(C + .62), fl + .28, .1); for (const z of [-.2, .35]) { add(w, box0(.012, .1, .16), dark, X(C + .05), fl + .33, z); person(w, X(C + .3), fl, z, z > 0 ? 4 : 0, -H); }
    for (let i = 0; i < 6; i++) { const z = -.98 + i * .38; add(a, box(.56, .22, .075, .02), M.soft, X(B), fl + .11, z); add(w, box(.58, .014, .08, .005), M.steel, X(B), fl + .228, z); add(w, box0(.1, .008, .045), dark, X(B + .2), fl + .238, z); add(w, box0(.03, .008, .03), M.led, X(B + .2), fl + .241, z);
      if (i < 5) for (const k of [-1, 1]) add(w, box(.008, .16, .13, 0), flap, X(B), fl + .135, z + .19 + k * .082).castShadow = false; }
    for (const [x, z, i, q] of [[-.2, .62, 1, 0], [-.42, -.25, 3, H], [B, .35, 5, H], [-1.62, 1.0, 2, H], [1.5, .75, 9, 0], [-.05, .95, 7, 1]]) person(w, X(x), fl, z, i, q);
    for (const x of [1.45, 1.95]) for (const z of [.2, -.55]) { add(w, box(.36, .07, .22, .02), seat, X(x), fl + .06, z); add(w, box(.36, .14, .05, .02), seat, X(x), fl + .12, z - .1); }
    name('access', 'Reception', w.localToWorld(new T.Vector3(X(C), fl + .42, .5)), LF); name('access', 'Flap barriers', w.localToWorld(new T.Vector3(X(B), fl + .36, .75)), LF);
  }
  wing(-1); wing(1);

  /* ---- the connecting building: glass hall with the cafeteria on the ground floor ---- */
  const HT = TOP - .35, hz = -1.75, hw = 4.3, back = -3.7;
  for (const z of [hz, back]) { pane(st, hw, HT - BASE, hall, 0, (HT + BASE) / 2, z); for (let i = 0; i <= 10; i++) add(st, box0(.028, HT - BASE, .045), mull, -hw / 2 + i * hw / 10, (HT + BASE) / 2, z); for (let i = 0; i <= 12; i++) add(st, box0(hw, .022, .035), mull, 0, BASE + i * (HT - BASE) / 12, z); }
  add(st, box(hw + 1.4, .12, 2.2, .02), conc, 0, HT + .05, (hz + back) / 2);
  for (let f = 0; f < N - 1; f++) { const y = F0 + f * FH, front = hz - .75; const d = front - back - .06; add(st, box0(hw - .06, .07, d), conc, 0, y, back + .03 + d / 2); add(st, box0(hw - .1, .012, d - .04), inner, 0, y + .042, back + .03 + d / 2); add(st, box0(hw - .1, .012, d - .04), ceil, 0, y - .042, back + .03 + d / 2); { add(st, box0(hw - .1, .012, .012), post, 0, y + .24, front); for (let i = 0; i <= 8; i++) add(st, box0(.01, .2, .01), post, -hw / 2 + .1 + i * (hw - .2) / 8, y + .14, front); } add(st, box0(3, .015, .08), lamp, 0, y - .05, back + .8); }
  for (let i = 0; i <= 12; i++) add(st, box0(.03, .05, 2.4), white, -hw / 2 + i * hw / 12, HT + .32, hz + .45); for (let i = 0; i <= 6; i++) add(st, box0(hw, .05, .03), white, 0, HT + .32, hz - .7 + i * .39);
  add(st, box(1.5, .04, .4, .01), white, 0, BASE + .64, hz + .2); add(st, box0(3.4, .02, .1), lamp, 0, HT - .1, hz - .3); thin({ fire: sys.fire, _fire: over.fire }, 'fire', cyl(.03, .03, hw, 12), [1.4, 1, 1.4], 0, HT - .2, hz - .3, 0, 0, H);
  for (let f = 0; f < N - 1; f++) { const y = F0 + f * FH; for (const x of [-1.5, 1.5]) thin({ cctv: sys.cctv, _cctv: over.cctv }, 'cctv', new T.SphereGeometry(.065, 18, 12), [1.25, 1.25, 1.25], x, y - .09, hz - .72); for (const k of [-1, 1]) { add(st, box0(.02, .52, .32), wood, k * 2.08, y + .31, back + .55); thin({ access: sys.access, _access: over.access }, 'access', box(.03, .11, .06, .01), [1.2, 1.35, 1.35], k * 2.06, y + .33, back + .85); } }
  { const y = BASE + .02, kt = sys.kitchen; add(st, box0(hw - .1, .012, 1.88), inner, 0, y + .004, (hz + back) / 2);
    for (const x of [-1.35, -.45, .45, 1.35]) { const k = kitchen(); k.scale.setScalar(.2); k.position.set(x, y, back + .3); kt.add(k); }
    add(kt, box0(3.6, .22, .18), M.soft, 0, y + .11, back + .78); add(kt, box0(3.7, .02, .25), M.soft, 0, y + .23, back + .79); add(kt, box0(3.6, .1, .34), M.soft, 0, y + .5, back + .26); for (let i = 0; i < 9; i++) add(st, box0(.26, .02, .12), M.steel, -1.5 + i * .375, y + .25, back + .79);
    for (const x of [-1.6, -.98, -.34, .34, .98, 1.6]) for (const z of [-2.42, -1.98]) { add(kt, cyl(.12, .12, .02, 28), M.soft, x, y + .19, z); add(st, cyl(.012, .02, .18, 8), post, x, y + .1, z); for (let i = 0; i < 4; i++) { const a = i * H + .78, px = x + Math.cos(a) * .17, pz = z + Math.sin(a) * .15; add(st, cyl(.042, .042, .02, 14), wood, px, y + .11, pz); add(st, cyl(.008, .008, .1, 6), post, px, y + .055, pz); if ((i + Math.round(x * 10)) % 3 === 0) person(st, px, y - .03, pz, i + Math.round(x * 7) + 20, -a); } }
    for (const x of [-1.2, -.2, .9]) person(st, x, y, back + .62, 2); for (const x of [-1.4, -.6, .2, 1.1]) person(st, x, y, back + 1.0, Math.round(x * 9) + 14, Math.PI); spots.push(['kitchen', new T.Vector3(0, y + .24, -2.4)]); }

  /* ---- cameras: steps, entrance, plaza and the whole perimeter, plus a few under the floors ---- */
  const cones = new T.Group();
  const cam = (x, y, z, yaw, { pole = 0, tilt = .42, reach = 2.4 } = {}) => {
    if (pole) { add(st, cyl(.022, .03, y, 10), post, x, y / 2, z); add(st, cyl(.06, .07, .05, 14), conc, x, .03, z); }
    const g = new T.Group(); g.position.set(x, y, z); g.rotation.set(tilt, yaw, 0, 'YXZ'); sys.cctv.add(g);
    add(g, box(.1, .09, .26, .025), M.soft, 0, 0, .12); add(g, box(.12, .012, .3, .004), M.soft, 0, .056, .135); add(g, cyl(.04, .04, .03, 18), M.soft, 0, 0, .26, H); add(g, cyl(.016, .016, .12, 8), M.soft, 0, -.06, 0);
    const k = new T.Group(); k.position.copy(g.position); k.rotation.copy(g.rotation); cones.add(k); const c = add(k, new T.ConeGeometry(reach * .38, reach, 28, 1, true), M.soft, 0, 0, .27 + reach / 2, -H); c.castShadow = c.receiveShadow = false;
  };
  for (const s of [-1, 1]) {
    cam(s * 3.75, 1.75, 5.0, s * -.75 + Math.PI, { pole: 1 }); cam(s * 1.02, 1.35, 2.62, 0, { tilt: .5, reach: 2.2 }); cam(s * 9.95, 1.7, 4.75, Math.PI + s * .8, { pole: 1 }); cam(s * 6.7, 1.7, 4.85, Math.PI, { pole: 1 });
    cam(s * 9.95, 1.7, .6, Math.PI * (s > 0 ? 1.12 : .88), { pole: 1 }); cam(s * 9.95, 1.7, -3.4, s > 0 ? .12 : -.12, { pole: 1 }); cam(s * 9.95, 1.7, -6.8, -s * .8, { pole: 1 }); cam(s * 3.6, 1.7, -6.85, -s * .5, { pole: 1 });
    cam(s * 6.2, 2.7, 2.5, s * .1, { tilt: .55, reach: 2.8 }); cam(s * 1.78, 1.5, -.28, s * -.35, { tilt: .4, reach: 1.7 });
    for (const f of [2, 4, 6]) for (const x of [-L / 2 + .4, L / 2 - .5]) { const q = wingAt(s); sys.cctv.add(q); add(q, new T.SphereGeometry(.06, 18, 12), M.soft, s * x, F0 + f * FH - .07, D / 2 + .2); }
  }
  const V = (...a) => new T.Vector3(...a); name('cctv', 'Bridge camera', V(1.5, F0 + 3 * FH + .02, hz - .6), FRONT); name('cctv', 'Step camera', V(-3.75, 1.95, 5)); name('cctv', 'Entrance camera', V(1.02, 1.55, 2.62)); name('cctv', 'Perimeter camera', V(9.95, 1.9, 4.75)); name('cctv', 'Perimeter camera', V(-9.95, 1.9, .6)); name('cctv', 'Perimeter camera', V(3.6, 1.9, -6.85), V(0, 0, -1));
  name('kitchen', 'Kitchen', V(-1.35, BASE + .52, back + .45), FRONT); name('kitchen', 'Serving counter', V(.45, BASE + .34, back + .8), FRONT); name('kitchen', 'Dining area', V(1.3, BASE + .12, -1.8), FRONT);
  name('lighting', 'Step lights', V(-2.05, .75, 3.8)); name('lighting', 'Street light', V(8.3, 1.75, 4.7));
  name('air', 'Electric chiller 1', V(-.9, .75, 1.75)); name('air', 'Electric chiller 2', V(1, .95, .45)); name('power', 'UPS', V(0, .92, .9)); name('power', 'Generator', V(8.3, 1.0, 3.6)); name('power', 'Gas turbine', V(9.1, 2.15, .3));
  spots.push(['cctv', new T.Vector3(0, 1.9, 3.6)], ['fire', new T.Vector3(-4.4, TOP - 1.2, .8)], ['air', new T.Vector3(4.4, TOP + .35, -.2)]);

  /* ---- plant yard, trees, lamp posts, cars, people ---- */
  const gen = generator(); gen.scale.setScalar(.36); gen.position.set(8.3, .02, 3.6); gen.rotation.y = .2; sys.power.add(gen); for (const x of [6.9, 6.35]) add(sys.power, box(.46, .8, .32, .02), M.soft, x, .42, 3.4); spots.push(['power', new T.Vector3(4.6, TOP + 1.35, .2)]);
  const chiller = (x, z) => { const g = new T.Group(); g.position.set(x, .06, z); plant.air.add(g); add(g, box(2.3, .06, .74, .01), M.dark, 0, .03, 0); add(g, cyl(.17, .17, 2.1, 32), M.soft, 0, .26, .17, 0, 0, H); add(g, cyl(.15, .15, 2.1, 32), M.soft, 0, .25, -.19, 0, 0, H); for (const d of [-1.07, 1.07]) { add(g, cyl(.19, .19, .05, 32), M.grey, d, .26, .17, 0, 0, H); add(g, cyl(.17, .17, .05, 32), M.grey, d, .25, -.19, 0, 0, H); } add(g, box(.7, .2, .3, .05), M.soft, -.2, .53, 0); add(g, cyl(.13, .13, .42, 28), M.soft, .38, .54, 0, 0, 0, H); add(g, box(.34, .42, .1, .02), M.grey, .82, .5, .32); add(g, box(.2, .12, .02, .005), M.screen, .82, .58, .375); for (const d of [-.85, -.68]) { add(g, cyl(.045, .045, .5, 14), M.soft, d, .6, .17); add(g, cyl(.045, .045, .9, 14), M.soft, d, .84, -.25, H); } };
  for (const k in plant) { // the basement room under the plaza, open towards whoever is looking
    const R = { side: T.BackSide }, rm = new T.Mesh(box0(3.7, .98, 2.9), S(k === 'air' ? 0xd9dee2 : 0xdcd9e0, .9, 0, R)); rm.position.set(0, .5, .95); plant[k].add(rm); const fl = add(plant[k], box0(3.68, .012, 2.88), S(0x8f949a, .9), 0, .02, .95);
    for (const [w, h, d, x, y, z] of [-1, 1].flatMap(a => [-1, 1].flatMap(c => [[3.74, .035, .035, 0, .5 + a * .49, .95 + c * 1.45], [.035, .035, 2.94, a * 1.85, .5 + c * .49, .95], [.035, 1, .035, a * 1.85, .5, .95 + c * 1.45]]))) add(plant[k], box0(w, h, d), white, x, y, z);
  }
  chiller(0, 1.65); chiller(0, .45);
  for (let i = 0; i < 6; i++) { const x = -1.2 + i * .48; add(plant.power, box(.42, .74, .5, .01), M.soft, x, .4, .7); add(plant.power, box(.24, .12, .02, .004), M.screen, x, .62, .96); add(plant.power, box0(.3, .24, .012), M.grey, x, .27, .96); add(plant.power, box0(.035, .035, .012), M.led, x + .15, .73, .96); }
  { const g = new T.Group(); g.position.set(9.1, .02, -.6); g.rotation.y = H; sys.power.add(g); // gas turbine set
    add(g, box(3.6, .14, .95, .02), M.dark, 0, .07, 0); add(g, box(1.25, .72, .84, .03), M.soft, .1, .5, 0); for (let i = 0; i < 5; i++) add(g, box0(.02, .6, .86), M.grey, -.35 + i * .22, .5, 0); add(g, cyl(.3, .3, .8, 40), M.soft, 1.2, .46, 0, 0, 0, H); add(g, cyl(.33, .33, .05, 40), M.grey, .82, .46, 0, 0, 0, H); add(g, cyl(.33, .33, .05, 40), M.grey, 1.6, .46, 0, 0, 0, H);
    add(g, box(.8, .7, .8, .02), M.soft, -.3, 1.22, 0); for (let i = 0; i < 6; i++) add(g, box0(.72, .02, .82), M.grey, -.3, .95 + i * .1, 0); add(g, cyl(.2, .32, .5, 32), M.soft, -.85, .5, 0, 0, 0, H); add(g, cyl(.2, .2, 1.7, 32), M.soft, -1.3, 1.1, 0); add(g, cyl(.23, .23, .06, 32), M.grey, -1.3, 1.95, 0); add(g, cyl(.05, .05, 1.1, 14), M.steel, .4, .22, .5, 0, 0, H); }
  const tree = (x, z, k, y = 0) => { add(st, cyl(.045 * k, .07 * k, .8 * k, 10), Q(0x6d5748, .9), x, y + .4 * k, z); for (const [a, b, c, r] of [[0, 1.12, 0, .5], [.3, .95, .16, .38], [-.28, .98, -.12, .36], [.05, 1.42, -.08, .34], [-.08, .92, .28, .34]]) add(st, new T.IcosahedronGeometry(r * k, 2), rnd() > .5 ? leaf : leaf2, x + a * k, y + b * k, z + c * k); };
  for (const [x, z, k] of [[-9, 3.9, 1.1], [-7.9, 4.3, .85], [-6.4, 3.8, 1], [-5.2, 4.35, .8], [5.2, 4.35, .85], [-9.6, -1.5, .9], [-9.6, -4.2, 1], [9.6, -5.2, .9], [-6.5, -6.4, 1], [-3.4, -6.4, .9], [3.4, -6.4, 1], [6.5, -6.4, .95]]) tree(x, z, k); tree(-1.65, .1, .42, BASE); tree(1.65, .1, .42, BASE);
  const lampAt = []; const lampPost = (x, z, y = 0) => { add(st, cyl(.02, .03, 1.5, 10), dark, x, y + .75, z); add(st, new T.SphereGeometry(.085, 18, 14), lamp, x, y + 1.55, z); lampAt.push([x, y + 1.55, z]); };
  for (const s of [-1, 1]) { lampPost(s * 4.1, 4.4); lampPost(s * 8.3, 4.7); lampPost(s * 2.9, 1.9, BASE); lampPost(s * 6, -6.2); }
  const car = (x, z, c, ry) => { const g = new T.Group(); g.position.set(x, .02, z); g.rotation.y = ry; st.add(g); const p = Q(c, .25, .4); add(g, box(.92, .16, .38, .06), p, 0, .15, 0); add(g, box(.5, .14, .33, .06), dark, -.03, .28, 0); add(g, box(.36, .02, .31, .008), p, -.03, .352, 0); for (const a of [-.28, .28]) for (const b of [-.17, .17]) add(g, cyl(.075, .075, .05, 18), dark, a, .075, b, H); for (const b of [-.12, .12]) add(g, box0(.02, .035, .07), lamp, .455, .17, b); };
  car(-5.6, 6.0, 0xf0f0f0, 0); car(3.4, 6.85, 0x902478, Math.PI); car(7.6, 6.0, 0x35506b, 0);
  for (const [x, y, z, i] of [[-2.2, .62, 3.75, 1], [-1.7, .23, 4.7, 4], [2.4, .46, 4.15, 3], [1.9, BASE + .02, 2.0, 2], [-.8, BASE + .02, 1.4, 5], [-.62, BASE + .02, 1.45, 0], [2.6, BASE + .02, .9, 7], [.25, .03, 4.6, 9], [-4.4, 0, 5.3, 8], [4.6, 0, 5.35, 10]]) person(st, x, y, z, i, i);

  /* ---- join everything ---- */
  const g = new T.Group(); join(st, g); join(podium, g); for (const b of bricks) g.add(b);
  const parts = {}, extra = {}; for (const k in sys) { parts[k] = join(sys[k], g); parts[k].forEach(m => m.userData.own = m.material); extra[k] = over[k].children.length ? join(over[k], g, M.soft) : []; }
  const shapes = join(cones, g, M.soft); shapes.forEach(m => { m.userData.cone = true; }); extra.cctv.push(...shapes); for (const k in extra) extra[k].forEach(m => { m.visible = false; m.castShadow = m.receiveShadow = false; });
  // basement plant is drawn last, over a cleared depth buffer, so it shows through the see-through podium
  const deep = {}; for (const k in plant) { deep[k] = join(plant[k], g); deep[k].forEach((m, i) => { m.visible = false; m.castShadow = m.receiveShadow = false; m.renderOrder = 20 + i; m.material = m.material.clone(); m.material.transparent = true; m.material.envMapIntensity = 1.2; if (!i) m.onBeforeRender = q => q.clearDepth(); }); }
  g.position.y = -3.1; return { names, deep, group: g, parts, extra, spots: Object.fromEntries(spots), glass, hall, inner, ceil, lamp, lampAt, TOP, BASE };
}
