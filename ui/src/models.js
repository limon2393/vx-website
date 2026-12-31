import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

export const PLUM = 0x902478, MAUVE = 0xb4849c;
const S = (color, roughness = .45, metalness = 0, extra = {}) => new T.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export const M = {
  white: S(0xf4f3f5, .42), soft: S(0xe3e0e5, .6), grey: S(0xa9a4ae, .5), dark: S(0x26232a, .4), black: S(0x0b0a0c, .25),
  steel: S(0xc9ccd1, .28, .85), brushed: S(0xb4b8be, .42, .8), plum: S(PLUM, .4), red: S(0xc4232c, .4), green: S(0x2f7f6b, .45),
  glass: new T.MeshPhysicalMaterial({ color: 0x16131a, roughness: .06, metalness: .1, clearcoat: 1, transparent: true, opacity: .82 }),
  clear: new T.MeshPhysicalMaterial({ color: 0xdfe6ee, roughness: .05, transparent: true, opacity: .28, side: T.DoubleSide }),
  glow: S(0xfff4dc, .4, 0, { emissive: 0xffc861, emissiveIntensity: .75 }), led: S(0x35d07f, .4, 0, { emissive: 0x35d07f, emissiveIntensity: 1.2 }),
  screen: S(0x2a1f3a, .2, 0, { emissive: PLUM, emissiveIntensity: .55 }), rubber: S(0x1b191e, .85),
};
const add = (g, geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => {
  const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = m.receiveShadow = true; g.add(m); return m;
};
const box = (w, h, d, r = .03) => r ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)) : new T.BoxGeometry(w, h, d);
const cyl = (a, b, h, n = 48, open = false) => new T.CylinderGeometry(a, b, h, n, 1, open);
const H = Math.PI / 2;
const lathe = (pts, n = 72) => new T.LatheGeometry(pts.map(p => new T.Vector2(...p)), n);

function camera() {
  const g = new T.Group();
  add(g, lathe([[0, .34], [.92, .34], [1.02, .3], [1.06, .2], [1.06, -.06], [1.0, -.16], [.8, -.2], [0, -.2]]), M.white);
  add(g, new T.TorusGeometry(.8, .035, 16, 72), M.grey, 0, -.2, 0, H);
  add(g, new T.SphereGeometry(.76, 56, 28, 0, Math.PI * 2, H, H), M.glass, 0, -.2, 0);
  const eye = new T.Group(); eye.position.set(0, -.3, 0); eye.rotation.set(.75, 0, 0); g.add(eye);
  add(eye, new T.SphereGeometry(.46, 40, 24), M.dark); add(eye, cyl(.24, .27, .2), M.black, 0, 0, .42, H); add(eye, cyl(.13, .13, .03), S(0x5b2a66, .05, .6), 0, 0, .53, H);
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; add(eye, cyl(.03, .03, .04, 12), M.steel, Math.cos(a) * .35, Math.sin(a) * .35, .33, H); }
  for (const a of [0.6, 2.7, 4.8]) add(g, cyl(.035, .035, .03, 16), M.grey, Math.cos(a) * .95, .345, Math.sin(a) * .95);
  g.rotation.x = -.12; return g;
}
function reader() {
  const g = new T.Group();
  add(g, box(1.02, 1.62, .1, .1), M.soft, 0, 0, -.12);
  add(g, box(.92, 1.52, .26, .12), M.dark); add(g, box(.78, .42, .03, .05), M.black, 0, .48, .135); add(g, box(.3, .035, .02, .015), M.led, 0, .62, .155);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) add(g, box(.18, .15, .05, .035), M.grey, (c - 1) * .235, .11 - r * .2, .14);
  const card = new T.Group(); card.position.set(.72, -.02, .62); card.rotation.set(-.1, -.5, .22); g.add(card);
  add(card, box(1.05, .67, .025, .012), M.white); add(card, box(1.05, .16, .027, .005), M.plum, 0, .17, .001); add(card, box(.17, .13, .03, .01), S(0xd8b45c, .3, .8), -.3, -.04, .003);
  return g;
}
function turnstile() {
  const g = new T.Group();
  const leg = z => { add(g, box(.34, 1.5, .42, .03), M.brushed, 0, .75, z); add(g, box(.42, .04, .5, .01), M.steel, 0, .02, z); };
  leg(-.62); leg(.62); add(g, box(.36, .5, 1.72, .04), M.brushed, 0, 1.36, 0); add(g, box(.42, .07, 1.8, .03), M.steel, 0, 1.64, 0);
  add(g, box(.24, .015, .34, .02), M.black, 0, 1.682, .58); add(g, box(.1, .012, .1, .02), M.led, 0, 1.69, .62); add(g, box(.02, .1, .18, .005), M.led, .185, 1.45, -.6);
  const ax = new T.Vector3(1, -1, 0).normalize(), up = new T.Vector3(0, 1, 0), at = new T.Vector3(.2, 1.3, 0);
  const hub = add(g, cyl(.15, .12, .2), M.dark, .2, 1.3, 0); hub.quaternion.setFromUnitVectors(up, ax);
  for (let i = 0; i < 3; i++) { const d = new T.Vector3(1, 0, 0).applyAxisAngle(ax, i * Math.PI * 2 / 3), e = at.clone().addScaledVector(d, .95), m = at.clone().addScaledVector(d, .475);
    const a = add(g, cyl(.034, .034, .95, 20), M.steel, m.x, m.y, m.z); a.quaternion.setFromUnitVectors(up, d); add(g, new T.SphereGeometry(.036, 16, 12), M.steel, e.x, e.y, e.z); }
  return g;
}
function fire() {
  const g = new T.Group();
  add(g, box(1.5, 1.9, .32, .05), M.red, -.45, 0, 0); add(g, box(1.28, .78, .03, .03), M.dark, -.45, .42, .165); add(g, box(.8, .36, .02, .02), M.screen, -.6, .5, .185);
  for (let i = 0; i < 6; i++) add(g, cyl(.025, .025, .02, 14), i ? M.grey : M.led, .02, .68 - i * .1, .19, H);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) add(g, box(.15, .09, .03, .02), M.grey, -.95 + c * .21, .2 - r * .0 + (r ? -.0 : 0) - r * .11 + .0, .19);
  add(g, cyl(.045, .045, .04), M.steel, .1, -.55, .17, H); add(g, box(1.28, .02, .01, .004), M.dark, -.45, -.1, .162);
  const d = new T.Group(); d.position.set(.95, -.42, .42); d.rotation.x = .95; g.add(d);
  add(d, lathe([[0, -.1], [.56, -.1], [.58, -.02], [.55, .05], [.44, .1], [.4, .2], [.33, .3], [.15, .34], [0, .34]]), M.white); add(d, cyl(.385, .41, .07, 48, true), M.grey, 0, .2, 0); add(d, cyl(.025, .025, .03, 12), M.red, .24, .325, 0);
  return g;
}
function detector() {
  const g = new T.Group();
  for (const x of [-.78, .78]) { add(g, box(.24, 3.3, .82, .06), M.soft, x, 1.65, 0); add(g, box(.03, 3.0, .64, .01), M.white, x * .84, 1.65, 0); add(g, box(.3, .06, .92, .02), M.dark, x, .03, 0); add(g, box(.03, 2.7, .03, .01), M.plum, x * 1.165, 1.65, .28); }
  add(g, box(1.8, .42, .82, .06), M.soft, 0, 3.4, 0); add(g, box(.8, .22, .03, .02), M.black, 0, 3.4, .42); add(g, box(.42, .09, .02, .01), M.led, -.1, 3.4, .437); add(g, cyl(.035, .035, .02, 16), M.red, .28, 3.4, .437, H);
  return g;
}
function scanner() {
  const g = new T.Group();
  add(g, box(1.5, 1.5, 1.24, .06), M.white, 0, 1.12, 0); add(g, box(1.52, .1, 1.26, .02), M.plum, 0, .62, 0); add(g, box(3.9, .26, 1.0, .03), M.brushed, 0, .5, 0); add(g, box(3.86, .05, .78, .02), M.rubber, 0, .65, 0);
  for (const x of [-1, 1]) { add(g, box(.02, .72, .86, .005), M.black, x * .752, 1.04, 0); for (let i = 0; i < 9; i++) add(g, box(.016, .68, .085, .004), M.rubber, x * .768, 1.03, -.37 + i * .0925); add(g, cyl(.08, .08, .8, 28), M.steel, x * 1.9, .58, 0, H); }
  for (const x of [-1.7, -.6, .6, 1.7]) for (const z of [-.4, .4]) add(g, cyl(.04, .04, .42, 16), M.dark, x, .2, z);
  add(g, box(.66, .5, .34, .05), M.dark, -1.5, .93, 0); add(g, new T.TorusGeometry(.12, .022, 10, 28, Math.PI), M.grey, -1.5, 1.17, 0);
  const s = new T.Group(); s.position.set(.05, 2.1, .1); s.rotation.x = -.12; g.add(s); add(s, cyl(.03, .03, .4), M.dark, 0, -.1, 0); add(s, box(1.0, .6, .05, .03), M.black, 0, .3, 0); add(s, box(.9, .5, .01, .01), M.screen, 0, .3, .028);
  return g;
}
function light() {
  const g = new T.Group();
  const one = (x, y, z, r, rx, rz) => { const l = new T.Group(); l.position.set(x, y, z); l.rotation.set(rx, 0, rz); l.scale.setScalar(r); g.add(l);
    add(l, lathe([[.74, .02], [.78, .1], [.98, .1], [1.04, .05], [1.02, 0], [.8, -.02]]), M.brushed); add(l, cyl(.76, .76, .03, 64), M.glow, 0, .035, 0); add(l, lathe([[0, -.5], [.5, -.5], [.62, -.44], [.78, -.02], [0, -.02]]), M.grey);
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; add(l, box(.05, .34, .16, .01), M.dark, Math.cos(a) * .62, -.27, Math.sin(a) * .62, 0, -a + H); } };
  one(-.62, .1, 0, 1, 1.05, .22); one(.98, -.18, .5, .68, 1.2, -.2); return g;
}
function vrf() {
  const g = new T.Group();
  const unit = (x) => { add(g, box(1.3, 2.2, .96, .05), M.white, x, 1.18, 0); add(g, box(1.34, .1, 1.0, .02), M.dark, x, .06, 0);
    for (let i = 0; i < 20; i++) add(g, box(1.1, .03, .03, .006), M.grey, x, .36 + i * .07, .485); add(g, box(1.3, .02, .02, .004), M.grey, x, 1.82, .482);
    add(g, cyl(.47, .5, .16), M.soft, x, 2.34, 0); add(g, cyl(.43, .43, .02), M.black, x, 2.38, 0);
    for (let i = 0; i < 4; i++) { const b = add(g, box(.36, .015, .16, .006), M.grey, x + Math.cos(i * H) * .2, 2.395, Math.sin(i * H) * .2, .25, -i * H); b.rotation.order = 'YXZ'; }
    for (let r = 1; r < 5; r++) add(g, new T.TorusGeometry(r * .105, .008, 8, 56), M.steel, x, 2.43, 0, H); for (let i = 0; i < 4; i++) add(g, cyl(.008, .008, .9, 8), M.steel, x, 2.43, 0, H, 0, i * Math.PI / 4);
    add(g, box(.26, .09, .01, .01), M.plum, x - .42, 1.98, .482); };
  unit(-.72); unit(.72);
  for (const [z, m, r] of [[.1, S(0xc27a4a, .3, .8), .035], [-.08, M.dark, .055]]) { add(g, cyl(r, r, .5, 16), m, 1.58, .3, z, 0, 0, H); add(g, cyl(r, r, 1.0, 16), m, 1.8, .78, z); }
  return g;
}
function generator() {
  const g = new T.Group();
  add(g, box(3.9, .26, 1.24, .02), M.dark, 0, .16, 0); add(g, box(1.7, .92, .74, .05), M.green, -.35, .92, 0); add(g, box(1.5, .3, .56, .04), M.green, -.35, 1.5, 0);
  for (let i = 0; i < 6; i++) { add(g, cyl(.085, .085, .16, 20), M.steel, -.98 + i * .25, 1.7, 0); add(g, cyl(.05, .05, .34, 14), M.dark, -.98 + i * .25, 1.28, .4, H); }
  add(g, cyl(.09, .09, 1.5, 20), M.brushed, -.35, 1.3, .52, 0, 0, H); add(g, cyl(.1, .1, .8, 20), M.brushed, .4, 1.68, .52); add(g, cyl(.17, .17, .8, 28), M.brushed, .4, 2.1, .1, H); add(g, cyl(.2, .2, .24, 28), M.steel, -1.05, 1.62, .42, 0, 0, H);
  add(g, cyl(.46, .46, 1.0, 56), M.green, 1.05, .92, 0, 0, 0, H); add(g, cyl(.42, .3, .18, 56), M.dark, 1.62, .92, 0, 0, 0, -H); add(g, box(.62, .5, .62, .04), M.green, 1.12, 1.6, 0); add(g, box(.44, .3, .02, .02), M.black, 1.12, 1.62, .316); add(g, box(.24, .12, .02, .01), M.screen, 1.05, 1.66, .326);
  add(g, box(.16, 1.7, 1.26, .03), M.dark, -1.84, 1.12, 0); for (let i = 0; i < 24; i++) add(g, box(.02, 1.5, .02, .003), M.grey, -1.93, 1.12, -.56 + i * .049);
  add(g, cyl(.52, .52, .1, 40), M.dark, -1.62, 1.1, 0, 0, 0, H); for (let i = 0; i < 3; i++) add(g, box(.06, .94, .1, .02), M.grey, -1.56, 1.1, 0, i * Math.PI / 3);
  add(g, cyl(.12, .12, .4, 24), M.plum, -.1, .66, .5); add(g, cyl(.12, .12, .4, 24), M.plum, .2, .66, .5); return g;
}
function kitchen() {
  const g = new T.Group();
  add(g, box(2.5, .95, 1.2, .03), M.brushed, 0, .72, 0); add(g, box(2.56, .08, 1.26, .02), M.steel, 0, 1.22, 0); add(g, box(2.5, .85, .06, .02), M.brushed, 0, 1.68, -.58); add(g, box(2.5, .05, .4, .02), M.steel, 0, 2.08, -.42);
  for (const x of [-.6, .6]) { add(g, box(1.08, .66, .04, .03), M.steel, x, .66, .61); add(g, box(.7, .32, .02, .02), M.black, x, .7, .635); add(g, cyl(.022, .022, .86, 14), M.dark, x, .94, .69, 0, 0, H); }
  for (let i = 0; i < 6; i++) add(g, cyl(.055, .06, .07, 24), i === 1 ? M.plum : M.black, -1 + i * .4, 1.1, .64, H);
  for (const x of [-.82, 0, .82]) for (const z of [-.28, .28]) { add(g, cyl(.13, .15, .05, 28), M.black, x, 1.28, z); add(g, new T.TorusGeometry(.23, .018, 8, 36), M.dark, x, 1.32, z, H); for (let i = 0; i < 2; i++) add(g, box(.62, .025, .025, .006), M.dark, x, 1.33, z, 0, i * H + .78); }
  add(g, lathe([[0, 0], [.32, 0], [.34, .04], [.34, .42], [.36, .43], [.36, .46], [.32, .46]]), M.steel, .82, 1.35, -.28); add(g, lathe([[.35, 0], [.3, .05], [.04, .11], [.04, .16], [0, .17]]), M.steel, .82, 1.81, -.28);
  add(g, lathe([[0, 0], [.26, 0], [.38, .1], [.36, .1], [.25, .03], [0, .03]]), M.black, -.82, 1.35, .28); add(g, cyl(.025, .03, .55, 14), M.black, -1.32, 1.45, .42, 0, .3, 1.45);
  for (const x of [-1.15, 1.15]) for (const z of [-.5, .5]) add(g, cyl(.04, .03, .25, 16), M.dark, x, .12, z); return g;
}
export const MODELS = { camera, reader, turnstile, fire, detector, scanner, light, vrf, generator, kitchen };

/* ---------- the building on the home page ---------- */
export function building() {
  const g = new T.Group(), sys = {}; const wall = S(0xf4f0f5, .85), slab = S(0x1d1a20, .55), floor = S(0xe9e3eb, .8), line = S(0x8d8592, .6), wood = S(0xcfc3cd, .75), desk = S(0xfbf9fc, .6);
  const W = 7.2, D = 4.6, F = 2.0;
  const put = (key, make, x, y, z, s, ry = 0) => { const o = make(); o.scale.setScalar(s); o.position.set(x, y, z); o.rotation.y = ry; g.add(o); o.traverse(m => m.isMesh && (sys[key] ||= []).push(m)); return o; };
  const part = (key, geo, x, y, z, rx, ry, rz) => { const m = add(g, geo, M.soft, x, y, z, rx, ry, rz); (sys[key] ||= []).push(m); return m; };
  add(g, box(10.6, .16, 7.2, .08), S(0xcdbcd0, .9), .5, -.22, 0);
  for (let i = 0; i <= 3; i++) { add(g, box(W + .24, .13, D + .24, .03), slab, 0, i * F - .075, 0); add(g, box(W + .02, .02, D + .02, 0), i === 3 ? wall : floor, 0, i * F, 0); }
  for (let i = 0; i < 3; i++) { const y = i * F + F / 2; add(g, box(W, F - .12, .08, 0), wall, 0, y, -D / 2); add(g, box(.08, F - .12, D, 0), wall, -W / 2, y, 0);
    for (let k = 0; k < 4; k++) { add(g, box(1.1, .95, .03, .01), M.clear, -2.6 + k * 1.75, y + .08, -D / 2 + .06); add(g, box(1.18, .04, .05, .01), line, -2.6 + k * 1.75, y - .41, -D / 2 + .07); }
    add(g, cyl(.07, .07, F - .1, 20), line, W / 2 - .12, y, D / 2 - .12); add(g, cyl(.07, .07, F - .1, 20), line, 0, y, D / 2 - .12); add(g, cyl(.07, .07, F - .1, 20), line, W / 2 - .12, y, -D / 2 + .12); }
  // ground floor: entrance
  for (let i = 0; i < 4; i++) put('access', turnstile, .7 + i * .62, .02, .35, .46);
  add(g, box(1.7, .62, .5, .05), desk, -2.3, .33, -.7); add(g, box(1.78, .05, .6, .02), wall, -2.3, .66, -.7); add(g, box(.36, .24, .03, .01), M.dark, -2.5, .84, -.75); add(g, box(.9, .1, .46, .04), desk, -2.6, .24, 1.3); add(g, box(.9, .36, .1, .04), desk, -2.6, .42, 1.54);
  put('access', reader, W / 2 - .85, 1.0, -D / 2 + .12, .17);
  // first floor: office
  for (const [x, z] of [[-2.4, -.9], [-.7, -.9], [1.0, -.9], [-2.4, .9], [-.7, .9], [1.0, .9]]) { add(g, box(1.15, .05, .6, .02), desk, x, F + .5, z); for (const dx of [-.5, .5]) add(g, box(.04, .48, .5, .01), line, x + dx, F + .26, z); add(g, box(.42, .27, .03, .01), M.dark, x, F + .72, z - .12); add(g, box(.34, .06, .34, .03), wood, x, F + .32, z + .52); add(g, box(.34, .32, .05, .02), wood, x, F + .52, z + .68); }
  add(g, box(.04, 1.5, 2.6, 0), M.clear, 2.0, F + .82, -.8);
  // second floor: cafeteria
  put('kitchen', kitchen, -2.3, 2 * F + .02, -1.62, .5); put('kitchen', kitchen, -.95, 2 * F + .02, -1.62, .5); part('kitchen', box(2.7, .6, .45, .04), -1.6, 2 * F + .32, -.5); part('kitchen', box(2.8, .05, .55, .02), -1.6, 2 * F + .64, -.5); part('kitchen', box(2.4, .22, .7, .04), -1.65, 3 * F - .42, -1.7);
  for (const [x, z] of [[1.3, -1.1], [2.7, -1.1], [1.3, .7], [2.7, .7], [-1.6, 1.3]]) { add(g, cyl(.36, .36, .05, 40), wall, x, 2 * F + .5, z); add(g, cyl(.03, .05, .48, 14), line, x, 2 * F + .26, z); for (let i = 0; i < 4; i++) { const a = i * H + .78; add(g, cyl(.13, .13, .04, 24), wood, x + Math.cos(a) * .52, 2 * F + .3, z + Math.sin(a) * .52); add(g, cyl(.018, .018, .28, 8), line, x + Math.cos(a) * .52, 2 * F + .15, z + Math.sin(a) * .52); } }
  // systems running through all floors
  for (let i = 0; i < 3; i++) { const c = (i + 1) * F - .3;
    put('cctv', camera, -W / 2 + .6, c - .02, D / 2 - .5, .24); put('cctv', camera, W / 2 - .75, c - .02, .9, .24);
    for (const x of [-2.4, -.7, 1.0, 2.7]) for (const z of [-.45, 1.35]) { part('lighting', cyl(.24, .26, .07, 28), x, c - .24, z); add(g, cyl(.012, .012, .42, 6), line, x, c + .0, z); }
    part('fire', cyl(.045, .045, W - .5, 12), .1, c + .06, .75, 0, 0, H); for (const x of [-1.6, .2, 1.9]) { part('fire', cyl(.02, .02, .14, 8), x, c - .02, .75); part('fire', cyl(.11, .08, .06, 18), x, c - .1, .75); }
    part('air', box(1.5, .2, .6, .04), -1.7, c, -.6); part('air', box(1.5, .2, .6, .04), 1.75, c, -.6); }
  part('fire', cyl(.05, .05, 3 * F, 16), W / 2 - .35, 1.5 * F, .75); part('fire', box(.42, .55, .12, .03), -W / 2 + .12, .95, 1.2, 0, H);
  for (const x of [-1.6, .3]) put('air', vrf, x, 3 * F + .02, -.9, .42); part('air', cyl(.05, .05, 2.6, 12), 1.55, 3 * F + .16, -1.2, 0, 0, H);
  put('power', generator, 4.72, -.1, .2, .42, H); part('power', box(.62, 1.05, .4, .03), 4.75, .42, -1.75); part('power', box(.62, 1.05, .4, .03), 4.08, .42, -1.75);
  // parapet and front step
  add(g, box(W + .24, .3, .08, .02), wall, 0, 3 * F + .16, -D / 2 - .06); add(g, box(.08, .3, D + .2, .02), wall, -W / 2 - .06, 3 * F + .16, 0); add(g, box(2.9, .1, .9, .02), slab, 1.6, -.08, D / 2 + .5);
  for (const [x, z, s] of [[-2.6, 3.0, 1], [-1.5, 3.1, .8], [4.7, 2.8, .9]]) { add(g, cyl(.04, .05, .5, 10), line, x, .14, z); add(g, new T.IcosahedronGeometry(.42 * s, 2), S(0xb9a7b6, .95), x, .68, z); }
  g.position.y = -2.6; g.userData.systems = sys; return { group: g, systems: sys };
}
export { S, add, box, cyl, H, generator, kitchen, vrf };
