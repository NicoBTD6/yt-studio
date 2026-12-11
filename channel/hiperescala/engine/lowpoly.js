// Hiperescala · librería low-poly reutilizable (three.js)
// Personaje articulado sin rostro + poses + atrezo + efectos (ondas de sonido, partículas).
import * as THREE from "/channel/hiperescala/src/node_modules/three/build/three.module.js";

export const PAL = { navy: 0x070b1f, cyan: 0x2ee6ff, orange: 0xff7a1a, white: 0xf4f8ff, skin: 0xe8b894, hoodie: 0xff7a1a, pants: 0x24306b, npc: 0x8a93a8 };
export const lerp = (a, b, k) => a + (b - a) * k;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const rnd = (s) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export function mat(color, o = {}) {
  return new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: .8, metalness: .05, emissive: new THREE.Color(color).multiplyScalar(o.glow ?? .12), ...o.extra });
}
const M = (geo, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
export const box = (w, h, d, c, x, y, z, o) => M(new THREE.BoxGeometry(w, h, d), mat(c, o), x, y, z);

// ---------------- personaje ----------------
export function character(opt = {}) {
  const c = { skin: PAL.skin, top: PAL.hoodie, legs: PAL.pants, shoes: 0x1a1d2b, ...opt };
  const root = new THREE.Group();
  const hips = new THREE.Group(); hips.position.y = .95; root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  torso.add(M(new THREE.CylinderGeometry(.25, .2, .62, 7), mat(c.top), 0, .33, 0));
  torso.add(M(new THREE.CylinderGeometry(.21, .2, .16, 7), mat(c.legs), 0, -.02, 0));
  const head = new THREE.Group(); head.position.y = .72; torso.add(head);
  head.add(M(new THREE.IcosahedronGeometry(.21, 1), mat(c.skin), 0, .12, 0));
  head.add(M(new THREE.ConeGeometry(.035, .07, 4), mat(c.skin), 0, .11, .21)).rotation.x = Math.PI / 2;
  if (c.hair !== null) { const h = M(new THREE.IcosahedronGeometry(.215, 1), mat(c.hair ?? 0x2b211c), 0, .17, -.03); h.scale.set(1, .75, 1); head.add(h); }
  if (c.helmet) { const hm = M(new THREE.SphereGeometry(.24, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), mat(c.helmet), 0, .17, 0); head.add(hm); }
  const earMat = new THREE.MeshStandardMaterial({ color: c.skin, flatShading: true, emissive: 0x000000 });
  const ears = [-1, 1].map(s => { const e = M(new THREE.SphereGeometry(.06, 6, 4), earMat, s * .205, .11, 0); e.scale.set(.5, 1, .8); head.add(e); return e; });
  const glowMat = new THREE.MeshBasicMaterial({ color: PAL.cyan, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const glows = [-1, 1].map(s => { const g = new THREE.Mesh(new THREE.SphereGeometry(.075, 12, 8), glowMat); g.position.set(s * .21, .11, 0); head.add(g); return g; });
  const limb = (len, r, col) => { const g = new THREE.Group(); g.add(M(new THREE.CapsuleGeometry(r, len - 2 * r, 2, 6), mat(col), 0, -len / 2, 0)); return g; };
  const arm = (s) => {
    const sh = new THREE.Group(); sh.position.set(s * .3, .58, 0); torso.add(sh);
    const up = limb(.33, .075, c.top); sh.add(up);
    const el = new THREE.Group(); el.position.y = -.33; up.add(el);
    const fo = limb(.3, .065, c.top); el.add(fo);
    fo.add(M(new THREE.IcosahedronGeometry(.07, 0), mat(c.skin), 0, -.32, 0));
    return { sh, el };
  };
  const leg = (s) => {
    const hp = new THREE.Group(); hp.position.set(s * .12, -.06, 0); hips.add(hp);
    const th = limb(.45, .09, c.legs); hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -.45; th.add(kn);
    const sh = limb(.42, .08, c.legs); kn.add(sh);
    sh.add(M(new THREE.BoxGeometry(.13, .08, .26), mat(c.shoes), 0, -.44, .06));
    return { hp, kn };
  };
  const L = { arm: arm(1), leg: leg(1) }, R = { arm: arm(-1), leg: leg(-1) };
  if (c.vest) torso.add(M(new THREE.CylinderGeometry(.262, .212, .4, 7), mat(c.vest), 0, .38, 0));

  const ch = { root, hips, torso, head, L, R, ears, glows, earMat };
  ch.glow = (k) => { glowMat.opacity = .45 * k; glows.forEach(g => g.scale.setScalar(1 + k * .35)); earMat.emissive.setHex(PAL.cyan).multiplyScalar(k * .9); };
  ch.pose = (p) => applyPose(ch, p);
  ch.pose(POSES.stand());
  return ch;
}

// Pose: ángulos en radianes. a = [x(adelante/atrás), z(abrir)], codo = [x, z]
export function applyPose(ch, p) {
  ch.root.position.set(p.x ?? 0, p.y ?? 0, p.z ?? 0);
  ch.root.rotation.set(p.rx ?? 0, p.ry ?? 0, p.rz ?? 0);
  ch.hips.position.y = .95 - (p.drop ?? 0);
  ch.torso.rotation.set(p.tx ?? 0, p.ty ?? 0, p.tz ?? 0);
  ch.head.rotation.set(p.hx ?? 0, p.hy ?? 0, p.hz ?? 0);
  for (const [S, k] of [[ch.L, "l"], [ch.R, "r"]]) {
    const s = k === "l" ? 1 : -1;
    const a = p[k + "a"] ?? [0, .12], e = p[k + "e"] ?? [-.15, 0];
    S.arm.sh.rotation.set(a[0], 0, s * a[1]); S.arm.el.rotation.set(e[0], 0, s * e[1]);
    S.leg.hp.rotation.set(p[k + "h"] ?? 0, 0, s * (p[k + "hz"] ?? 0)); S.leg.kn.rotation.set(p[k + "k"] ?? 0, 0, 0);
  }
}
export const mix = (a, b, k) => { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[key] ?? (Array.isArray(b[key]) ? [0, 0] : 0), y = b[key] ?? (Array.isArray(a[key]) ? [0, 0] : 0); o[key] = Array.isArray(x) ? x.map((v, i) => lerp(v, y[i], k)) : lerp(x, y, k); } return o; };

export const POSES = {
  stand: (t = 0) => ({ tx: Math.sin(t * 1.7) * .015, hx: Math.sin(t * .9) * .03, la: [0, .12], ra: [0, .12] }),
  walk: (t, sp = 1) => { const w = Math.sin(t * 6 * sp); return { y: Math.abs(Math.cos(t * 6 * sp)) * .04, lh: w * .5, rh: -w * .5, lk: Math.max(0, -w) * .7 + .1, rk: Math.max(0, w) * .7 + .1, la: [-w * .45, .1], ra: [w * .45, .1], le: [-.3, 0], re: [-.3, 0], tx: .05 }; },
  sit: (t = 0) => ({ drop: .45, lh: -1.5, rh: -1.5, lk: 1.5, rk: 1.5, tx: Math.sin(t) * .02, la: [-.6, .1], ra: [-.6, .1], le: [-.9, 0], re: [-.9, 0] }),
  lieBack: (t = 0) => ({ rx: -Math.PI / 2, y: .25, la: [0, .25], ra: [0, .25], hx: .1 + Math.sin(t) * .02 }),
  lieBelly: (t = 0) => ({ rx: Math.PI / 2, y: .22, la: [-2.6, .5], ra: [-2.6, .5], le: [-.8, 0], re: [-.8, 0], hy: .5 }),
  coverEars: (t = 0) => ({ tx: .15, hx: .15 + Math.sin(t * 3) * .03, la: [-.3, 2.2], ra: [-.3, 2.2], le: [0, 2.3], re: [0, 2.3] }),
  fistUp: (t = 0) => ({ ra: [0, 2.95], re: [0, .15], la: [0, .15], hx: -.05 }),
  listen: (t = 0) => ({ tx: .08, hz: .25, hx: .05, ra: [-.5, 1.6], re: [0, 2.4], la: [0, .15] }),
  phone: (t = 0) => ({ hx: .35, ra: [-1.1, .2], re: [-1.3, 0], la: [-1.0, -.1], le: [-1.4, 0] }),
  shock: (t = 0) => ({ tx: -.1, hx: -.15, la: [-.4, .7], ra: [-.4, .7], le: [-1.2, 0], re: [-1.2, 0] }),
  click: (t = 0) => ({ hx: -.1 + Math.sin(t * 2) * .03, ra: [-1.3, .3], re: [-1.6, .4], la: [0, .15] }),
};

// ---------------- atrezo ----------------
export function room(w, h, d, wallC = 0x2a335c, floorC = 0x3a3046, opts = {}) {
  const g = new THREE.Group();
  g.add(box(w, .1, d, floorC, 0, -.05, 0));
  g.add(box(w, h, .1, wallC, 0, h / 2, -d / 2));
  if (opts.side !== false) g.add(box(.1, h, d, new THREE.Color(wallC).multiplyScalar(.85).getHex(), -w / 2, h / 2, 0));
  if (opts.ceiling) g.add(box(w, .1, d, wallC, 0, h, 0));
  return g;
}
export function bed() { const g = new THREE.Group(); g.add(box(1.1, .35, 2.1, 0x5a4636, 0, .18, 0)); g.add(box(1.05, .18, 2, 0xe9edf5, 0, .44, 0)); g.add(box(.7, .12, .35, 0xffffff, 0, .58, -.75)); g.add(box(1.07, .1, 1.3, 0x3d6fd0, 0, .55, .3)); g.add(box(1.1, .8, .1, 0x5a4636, 0, .5, -1.05)); return g; }
export function clock() { const g = new THREE.Group(); const f = M(new THREE.CylinderGeometry(.25, .25, .06, 16), mat(0xf4f8ff)); f.rotation.x = Math.PI / 2; g.add(f); const r = M(new THREE.TorusGeometry(.25, .03, 6, 16), mat(0x222222)); g.add(r); const hand = box(.02, .2, .02, 0x111111, 0, .09, .04); g.add(hand); const m2 = box(.025, .14, .02, 0x111111, 0, .06, .045); m2.rotation.z = -1.2; g.add(m2); g.userData.hand = hand; return g; }
export function fridge() { const g = new THREE.Group(); g.add(box(.7, 1.8, .7, 0xdfe6ee, 0, .9, 0)); g.add(box(.04, .5, .04, 0x8a93a8, .28, 1.3, .36)); g.add(box(.04, .3, .04, 0x8a93a8, .28, .6, .36)); return g; }
export function desk(chair = true) { const g = new THREE.Group(); g.add(box(1.1, .06, .6, 0xc9a77a, 0, .75, 0)); for (const x of [-.5, .5]) for (const z of [-.25, .25]) g.add(box(.05, .75, .05, 0x555c70, x, .37, z)); if (chair) { g.add(box(.45, .05, .45, 0x2e5aa8, 0, .45, .55)); g.add(box(.45, .5, .05, 0x2e5aa8, 0, .72, .78)); } return g; }
export function building(w, h, d, c = 0x2b3566, seed = 1, lit = .5) {
  const g = new THREE.Group(); g.add(box(w, h, d, c, 0, h / 2, 0));
  const wm = new THREE.MeshBasicMaterial({ color: 0xffd28a }), dm = new THREE.MeshBasicMaterial({ color: 0x1a2040 });
  for (let y = 1.2; y < h - .6; y += 1.3) for (let x = -w / 2 + .7; x < w / 2 - .4; x += 1.1) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(.55, .75), rnd(seed + x * 7 + y * 13) < lit ? wm : dm); p.position.set(x, y, d / 2 + .01); g.add(p);
  }
  return g;
}
export function car(c = 0xd94848) { const g = new THREE.Group(); g.add(box(2.2, .5, 1.1, c, 0, .45, 0)); g.add(box(1.2, .45, 1, new THREE.Color(c).multiplyScalar(.8).getHex(), -.1, .9, 0)); for (const x of [-.7, .7]) for (const z of [-.55, .55]) { const w = M(new THREE.CylinderGeometry(.22, .22, .15, 10), mat(0x111111)); w.rotation.x = Math.PI / 2; w.position.set(x, .22, z); g.add(w); } g.add(box(.05, .12, .3, 0xfff3c0, 1.1, .5, .3)); g.add(box(.05, .12, .3, 0xfff3c0, 1.1, .5, -.3)); return g; }
export function tree(s = 1) { const g = new THREE.Group(); g.add(box(.18 * s, 1.2 * s, .18 * s, 0x5a4030, 0, .6 * s, 0)); g.add(M(new THREE.IcosahedronGeometry(.7 * s, 0), mat(0x2f9e5b), 0, 1.6 * s, 0)); return g; }
export function lamp() { const g = new THREE.Group(); g.add(box(.08, 3.2, .08, 0x3a4060, 0, 1.6, 0)); g.add(box(.5, .08, .2, 0x3a4060, .2, 3.2, 0)); g.add(box(.2, .06, .14, 0xfff1b0, .38, 3.14, 0)); return g; }
export function rubble(seed = 3, n = 60, r = 4) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const a = rnd(seed + i) * Math.PI * 2, d = Math.sqrt(rnd(seed + i * 3)) * r, hgt = (1 - d / r) * 1.6;
    const b = box(.4 + rnd(i * 5) * 1.2, .15 + rnd(i * 7) * .35, .4 + rnd(i * 11) * 1.0, [0x8d8d8d, 0x9a8f80, 0x6f6a66, 0xb0a898][i % 4], Math.cos(a) * d, hgt * rnd(i * 13) + .1, Math.sin(a) * d);
    b.rotation.set(rnd(i * 17) - .5, rnd(i * 19) * 3, rnd(i * 23) - .5); g.add(b);
  }
  for (let i = 0; i < 6; i++) { const rb = box(.06, 1.6, .06, 0x7a4a2a, rnd(i * 29) * 4 - 2, .8, rnd(i * 31) * 4 - 2); rb.rotation.set(rnd(i) - .5, 0, rnd(i * 2) - .5); g.add(rb); }
  return g;
}
export function wedgeWall(w, h, step = .5, c = 0xc9cfd8) {
  const n = Math.floor(w / step) * Math.floor(h / step), geo = new THREE.ConeGeometry(step * .7, step * 1.6, 4); geo.rotateX(Math.PI / 2); geo.rotateZ(Math.PI / 4);
  const im = new THREE.InstancedMesh(geo, mat(c, { glow: .05 }), n); const m4 = new THREE.Matrix4(); let i = 0;
  for (let y = step / 2; y < h; y += step) for (let x = -w / 2 + step / 2; x < w / 2; x += step) { m4.makeRotationZ(((Math.floor(x / step) + Math.floor(y / step)) % 2) * Math.PI / 2); m4.setPosition(x, y, step * .8); im.setMatrixAt(i++, m4); }
  im.count = i; return im;
}
export function balloons() { const g = new THREE.Group(); [0xff4d6d, 0xffd166, 0x2ee6ff, 0x7bd389].forEach((c, i) => { const b = M(new THREE.SphereGeometry(.22, 10, 8), mat(c, { glow: .25 }), i * .3 - .45, 1.9 + (i % 2) * .25, 0); b.scale.y = 1.2; g.add(b); g.add(box(.01, .8, .01, 0xdddddd, i * .3 - .45, 1.4, 0)); }); return g; }

// ---------------- efectos ----------------
// Ondas de sonido: anillos que se expanden desde un emisor y miran a la cámara.
export class Rings {
  constructor(scene, cam) { this.scene = scene; this.cam = cam; this.em = []; }
  add(o) { // {pos:Vector3|()=>Vector3, start, end, period, speed, max, color, width, opacity}
    const e = { period: .8, speed: 2.5, max: 3, color: PAL.cyan, width: .04, opacity: .8, n: 6, ...o, meshes: [] };
    for (let i = 0; i < e.n; i++) {
      const m = new THREE.Mesh(new THREE.RingGeometry(.96, 1, 48), new THREE.MeshBasicMaterial({ color: e.color, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
      m.visible = false; this.scene.add(m); e.meshes.push(m);
    }
    this.em.push(e); return e;
  }
  update(t) {
    for (const e of this.em) {
      const on = t >= e.start && t <= e.end + e.max / e.speed;
      const pos = typeof e.pos === "function" ? e.pos(t) : e.pos;
      const k0 = Math.floor((t - e.start) / e.period);
      e.meshes.forEach((m, i) => {
        const k = k0 - i, born = e.start + k * e.period, age = t - born;
        if (!on || k < 0 || born > e.end || age < 0) { m.visible = false; return; }
        const r = .05 + age * e.speed; if (r > e.max) { m.visible = false; return; }
        m.visible = true; m.position.copy(pos); m.lookAt(this.cam.position);
        const thick = e.width / r; m.geometry.dispose(); m.geometry = new THREE.RingGeometry(Math.max(0, 1 - thick), 1, 48);
        m.scale.setScalar(r); m.material.opacity = e.opacity * (1 - r / e.max) ** 1.2;
      });
    }
  }
}

// Texto 3D simple como sprite (etiquetas que flotan sobre emisores)
export function label(text, color = "#f4f8ff", bg = "rgba(7,11,31,.85)", size = 44) {
  const c = document.createElement("canvas"); const ctx = c.getContext("2d"); ctx.font = `700 ${size}px SM, monospace`;
  const w = ctx.measureText(text).width + 40; c.width = w; c.height = size + 30;
  ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(0, 0, w, c.height, 14); ctx.fill();
  ctx.font = `700 ${size}px SM, monospace`; ctx.fillStyle = color; ctx.textBaseline = "middle"; ctx.fillText(text, 20, c.height / 2 + 2);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthTest: false, sizeAttenuation: false }));
  s.scale.set(.05 * w / c.height, .05, 1); s.renderOrder = 10; return s;
}

// Cámara por planos: shots = [{start,end, from:{p:[x,y,z], l:[x,y,z]}, to:{...}, ease}]
export function cameraAt(cam, shots, t) {
  let s = shots[0];
  for (const x of shots) if (t >= x.start) s = x;
  const k = (s.ease ?? smooth)(clamp((t - s.start) / Math.max(.001, s.end - s.start)));
  const to = s.to ?? s.from;
  const p = s.from.p.map((v, i) => lerp(v, to.p[i], k)), l = s.from.l.map((v, i) => lerp(v, to.l[i], k));
  cam.position.set(...p); cam.lookAt(...l); cam.fov = lerp(s.from.fov ?? 40, to.fov ?? s.from.fov ?? 40, k); cam.updateProjectionMatrix();
  return s;
}
