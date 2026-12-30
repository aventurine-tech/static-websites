// The 3D model of the building in the first screen: built from plain shapes with three.js,
// turns slowly, can be dragged left and right. Loaded after the page, over a still picture.
import * as THREE from './three.module.min.js';

// Day or night: the page decides (class "day" on <html>, set by the time in Chișinău).
const DAY = document.documentElement.classList.contains('day');
// the night colours of the ground, greenery and stone, and what they become by day
const DAYC = { 0x12181f: 0x9c9f97, 0x171c23: 0x4d5258, 0x1b2129: 0x62676d, 0x565d66: 0xbcc0c3, 0x21382a: 0x2f6638, 0x2b4631: 0x47864a, 0x2a2119: 0x5c4634, 0x2a313b: 0x9a9fa5, 0x1b2028: 0x71767c, 0x8d8372: 0xcfc4ae, 0xa39883: 0xddd3bf };
const dn = c => (DAY && DAYC[c]) || c;
const NIGHT = 0x0b1016, FRAME = 0x18202e, GOLD = 0xc6a063;
const W = 36, D = 24, G = 4.6, F = 3.6, FLOORS = 5, TOP = G + F * FLOORS, ATTIC = 3.4, H = TOP + ATTIC;

function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// Glass curtain wall: one canvas for the colour, one for the rooms that are lit.
// Every floor is a tall pane with a short pane above it, as on the real facade.
function glass(cols, rows, seed, lit, o = {}) {
  const r = rnd(seed), cw = 64, ch = 96, transom = o.transom !== false;
  const c = document.createElement('canvas'), e = document.createElement('canvas');
  c.width = e.width = cols * cw; c.height = e.height = rows * ch;
  const g = c.getContext('2d'), ge = e.getContext('2d');
  ge.fillStyle = '#000'; ge.fillRect(0, 0, e.width, e.height);
  for (let y = 0; y < rows; y++) {
    let room = 0, on = false, tone = 1;
    for (let x = 0; x < cols; x++) {
      if (room <= 0) { room = 1 + Math.floor(r() * 3); on = r() < (DAY ? lit * 0.3 : lit); tone = 0.6 + 0.4 * r(); }
      room--;
      const t = 0.78 + 0.22 * r();
      g.fillStyle = `rgb(${Math.round(96 * t)},${Math.round(150 * t)},${Math.round(168 * t)})`;
      g.fillRect(x * cw, y * ch, cw, ch);
      if (on) {
        ge.fillStyle = `rgba(236,196,128,${tone})`; ge.fillRect(x * cw, y * ch + 6, cw, ch - 12);
        if (r() < 0.35) { ge.fillStyle = 'rgba(0,0,0,.45)'; ge.fillRect(x * cw, y * ch + 6, cw, (ch - 12) * (0.25 + 0.4 * r())); }   // blinds
      }
    }
  }
  const lines = k => { k.strokeStyle = '#0a1018';
    k.lineWidth = 5; for (let x = 0; x <= cols; x++) { k.beginPath(); k.moveTo(x * cw, 0); k.lineTo(x * cw, c.height); k.stroke(); }
    for (let y = 0; y <= rows; y++) { k.lineWidth = 11; k.beginPath(); k.moveTo(0, y * ch); k.lineTo(c.width, y * ch); k.stroke();
      if (transom && y < rows) { k.lineWidth = 3; k.beginPath(); k.moveTo(0, y * ch + ch * 0.3); k.lineTo(c.width, y * ch + ch * 0.3); k.stroke(); } } };
  lines(g); lines(ge);
  const map = new THREE.CanvasTexture(c), em = new THREE.CanvasTexture(e);
  map.colorSpace = em.colorSpace = THREE.SRGBColorSpace; map.anisotropy = em.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: DAY ? 0.22 : 0.95, metalness: DAY ? 0.92 : 1, roughness: 0.07, envMapIntensity: DAY ? 1.15 : 1.9, side: o.side || THREE.FrontSide });
}

// A picture drawn on a canvas, as a material that is not affected by the lights.
function drawn(w, h, paint, lit = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return lit ? new THREE.MeshBasicMaterial({ map: t, toneMapped: false }) : new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 });
}
function mark(g, x, y, k) {
  g.save(); g.translate(x, y); g.scale(k, k); g.lineWidth = 6.5; g.lineCap = 'round';
  g.strokeStyle = '#e0b872'; g.stroke(new Path2D('M62 14A33 33 0 1 0 62 60'));
  g.strokeStyle = '#fff'; g.beginPath(); g.arc(43, 37, 15, 0, Math.PI * 2); g.stroke(); g.restore();
}

function label(text, sub) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 680;
  const g = c.getContext('2d');
  mark(g, 512 - 39 * 4.6, 18, 4.6);
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = '5px';
  let size = 150; g.font = '800 ' + size + 'px Onest, Arial, sans-serif';
  while (g.measureText(text).width > 990 && size > 40) { size -= 2; g.font = '800 ' + size + 'px Onest, Arial, sans-serif'; }
  g.fillText(text, 512 + 2, 470);
  if (sub) { g.font = '600 58px Onest, Arial, sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '20px'; g.fillStyle = '#e6cf9f'; g.fillText(sub, 512 + 10, 610); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false });
}

function sky() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256;
  const g = c.getContext('2d'), k = g.createLinearGradient(0, 0, 0, 256);
  if (DAY) { k.addColorStop(0, '#2a68b4'); k.addColorStop(0.3, '#5d9bd8'); k.addColorStop(0.46, '#9fc8ec'); k.addColorStop(0.505, '#d3e5f3'); k.addColorStop(0.56, '#8d9499'); k.addColorStop(1, '#5d6368'); }
  else { k.addColorStop(0, '#0d1826'); k.addColorStop(0.3, '#2c4a6e'); k.addColorStop(0.46, '#8f9cb0'); k.addColorStop(0.505, '#f0c894'); k.addColorStop(0.56, '#2a2f37'); k.addColorStop(1, '#07090c'); }
  g.fillStyle = k; g.fillRect(0, 0, 512, 256);
  if (DAY) {   // a few clouds, so that the glass has something to reflect
    const r = rnd(5);
    for (let i = 0; i < 26; i++) { const x = r() * 512, y = 30 + r() * 80, w = 30 + r() * 60, cl = g.createRadialGradient(x, y, 0, x, y, w); cl.addColorStop(0, 'rgba(255,255,255,.8)'); cl.addColorStop(1, 'rgba(255,255,255,0)');
      g.save(); g.translate(0, y); g.scale(1, 0.32); g.translate(0, -y); g.fillStyle = cl; g.fillRect(x - w, y - w, w * 2, w * 2); g.restore(); }
  }
  const s = g.createRadialGradient(150, DAY ? 70 : 122, 0, 150, DAY ? 70 : 122, DAY ? 60 : 110);
  s.addColorStop(0, DAY ? 'rgba(255,250,235,1)' : 'rgba(255,214,150,.95)'); s.addColorStop(1, 'rgba(255,214,150,0)');
  g.fillStyle = s; g.fillRect(0, 0, 512, 256);
  const t = new THREE.CanvasTexture(c); t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function building() {
  const b = new THREE.Group();
  const frame = new THREE.MeshStandardMaterial({ color: FRAME, metalness: 0.6, roughness: 0.32, side: THREE.DoubleSide });
  const stone = new THREE.MeshStandardMaterial({ color: dn(0x2a313b), roughness: 0.85 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x9aa6b2, metalness: 0.9, roughness: 0.3 });
  const gold = new THREE.MeshStandardMaterial({ color: GOLD, metalness: 1, roughness: 0.28, emissive: GOLD, emissiveIntensity: DAY ? 0.05 : 0.3 });
  const put = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; b.add(o); return o; };
  const box = (w, h, d, x, y, z, m = frame) => put(new THREE.BoxGeometry(w, h, d), m, x, y, z);
  const pane = (w, h, x, y, z, ry, m) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.y = ry; b.add(o); return o; };
  const cyl = (r, h, x, y, z, m, seg = 40, open = false, from = 0, len = Math.PI * 2) => put(new THREE.CylinderGeometry(r, r, h, seg, 1, open, from, len), m, x, y, z);

  box(W, H, D, 0, H / 2, 0);
  const mid = G + (TOP - G) / 2, hh = TOP - G - 0.5, fz = D / 2 + 0.06, sx = W / 2 + 0.06, ay = TOP + ATTIC / 2;
  const yb = G + 1.1, yt = G + F * 4 - 0.3;      // the bowed bay is one floor lower than the wings

  // FRONT: two flat glass wings and the bowed glass bay between them
  for (const s of [-1, 1]) {
    pane(5.8, hh, s * 13.8, mid, fz, 0, glass(4, FLOORS, 11 + s, 0.22));
    box(0.4, yt - G + 0.9, 0.35, s * 10.55, (yt + G) / 2 + 0.45, D / 2 + 0.12);          // piers beside the bay
    pane(3.0, 1.9, s * 13.6, ay + 0.1, fz, 0, glass(3, 1, 80 + s, 0.4, { transom: false }));   // top floor windows, in groups as on the real facade
    pane(5.5, 1.9, s * 6.8, ay + 0.1, fz, 0, glass(5, 1, 84 + s, 0.45, { transom: false }));
    pane(5.6, 1.9, s * 6.8, yt + 2.15, fz, 0, glass(5, 1, 86 + s, 0.4, { transom: false }));   // the row right above the brow of the bay
  }
  const c = 20, sag = 2.4, R = (c * c / 4 + sag * sag) / (2 * sag), a = Math.asin(c / 2 / R), cz = D / 2 + sag - R;
  const arc = (r, h, y, m, open = false) => cyl(r, h, 0, y, cz, m, 56, open, -a - 0.014, 2 * a + 0.028);
  cyl(R, yt - yb, 0, (yt + yb) / 2, cz, glass(13, 4, 5, 0.26), 56, true, -a, 2 * a);
  for (let k = 1; k < 4; k++) arc(R + 0.05, 0.16, yb + (yt - yb) / 4 * k, frame, true);   // floor lines of the bay
  arc(R + 0.55, 1.0, yt + 0.5, frame); arc(R + 1.0, 0.22, yt + 1.05, frame);          // heavy brow above the bay
  arc(R + 1.05, 0.1, yt + 1.2, gold, true);
  pane(5.6, 1.9, 0, yt + 2.15, fz, 0, glass(5, 1, 88, 0.35, { transom: false }));
  arc(R + 0.4, 1.1, G + 0.55, frame); arc(R + 1.5, 0.28, G + 0.05, frame);            // band and canopy below it
  arc(R + 1.55, 0.1, G + 0.24, gold, true);
  pane(5.5, 3.65, 0, ay - 0.62, fz + 0.03, 0, label('CANTEMIR ONE', 'BUSINESS CENTER'));

  // ground floor of the front: shop windows and the entrance
  for (const s of [-1, 1]) pane(6.6, G - 1.5, s * 13.4, G / 2 + 0.2, fz, 0, glass(5, 1, 90 + s, 0.75, { transom: false }));
  const doors = drawn(1024, 384, (g, w, h) => {
    const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#f6d49a'); k.addColorStop(1, '#d9a45c'); g.fillStyle = k; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,240,205,.55)'; for (let i = 0; i < 6; i++) g.fillRect(40 + i * 170, 30, 90, 14);          // ceiling lights
    g.fillStyle = 'rgba(90,60,30,.35)'; g.fillRect(0, h * 0.62, w, h * 0.1);                                           // reception desk
    g.strokeStyle = '#141b26'; g.lineWidth = 10; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * w / 8, 0); g.lineTo(i * w / 8, h); g.stroke(); }
    g.lineWidth = 12; g.beginPath(); g.moveTo(0, h * 0.24); g.lineTo(w, h * 0.24); g.stroke(); g.strokeRect(0, 0, w, h);
    g.fillStyle = '#141b26'; for (const i of [3, 4, 5]) g.fillRect(i * w / 8 - 22 + (i === 4 ? 0 : i < 4 ? 30 : -30), h * 0.55, 8, 60);   // door handles
  });
  pane(10, G - 0.9, 0, G / 2 - 0.05, fz + 1.0, 0, doors);
  for (const x of [-5.2, 5.2]) box(0.5, G - 0.3, 1.6, x, G / 2 - 0.1, fz + 0.75);
  // plinth, steps with handrails, planters
  box(W + 6, 1.3, D + 7, 0, 0.63, 1, stone);
  const pz = 1 + (D + 7) / 2;
  for (let i = 0; i < 6; i++) box(13, 0.22, 0.72, 0, 1.19 - i * 0.2166, pz + 0.36 + i * 0.72, stone);
  const run = 6 * 0.72, rise = 1.3, len = Math.hypot(run, rise), tilt = Math.atan2(rise, run);
  for (const x of [-6.4, 0, 6.4]) {
    for (const d of [0, 0.42]) { const hr = box(0.07, 0.07, len, x, 0.65 + 0.95 - d, pz + run / 2, steel); hr.rotation.x = tilt; }
    for (let i = 0; i <= 3; i++) box(0.07, 0.95, 0.07, x, 1.3 - rise * i / 3 + 0.47, pz + run * i / 3, steel);
  }
  for (const s of [-1, 1]) { box(9.5, 0.9, 3, s * 12, 0.45, pz + 1.5, stone); box(9.9, 0.12, 3.4, s * 12, 0.93, pz + 1.5, frame); }

  // SIDES: glass bay at the front, a stack of rounded balconies, a round glass tower at the back
  for (const s of [-1, 1]) {
    const ry = s * Math.PI / 2, half = s > 0 ? 0 : Math.PI;
    pane(6.8, hh, s * sx, mid, 7.6, ry, glass(4, FLOORS, 30 + s, 0.2));
    pane(6.8, 1.9, s * sx, ay, 7.6, ry, glass(5, 1, 50 + s, 0.35, { transom: false }));
    pane(6.8, G - 1.5, s * sx, G / 2 + 0.2, 7.6, ry, glass(5, 1, 60 + s, 0.6, { transom: false }));
    pane(5, hh, s * sx, mid, 0.4, ry, glass(3, FLOORS, 40 + s, 0.32));
    for (let k = 0; k < FLOORS; k++) {
      const y = G + 0.25 + F * k;
      cyl(2.7, 0.26, s * W / 2, y, 0.4, frame, 28, false, half, Math.PI);             // slab
      cyl(2.7, 1.05, s * W / 2, y + 0.65, 0.4, frame, 28, true, half, Math.PI);       // solid curved front
      cyl(2.74, 0.06, s * W / 2, y + 1.2, 0.4, steel, 28, true, half, Math.PI);       // handrail
    }
    const tx = s * (W / 2 - 0.5), tz = -D / 2 + 4.7, tr = 4.5;
    cyl(tr, hh, tx, mid, tz, glass(16, FLOORS, 44 + s, 0.22), 48, true);
    for (let k = 0; k <= FLOORS; k++) cyl(tr + 0.07, k % FLOORS ? 0.18 : 0.5, tx, G + 0.25 + hh / FLOORS * k, tz, frame, 48, true);
    cyl(tr + 0.1, G + 0.5, tx, (G + 0.5) / 2, tz, frame, 48);
    cyl(tr + 0.3, 1.5, tx, TOP + 0.5, tz, frame, 48); cyl(tr + 0.36, 0.1, tx, TOP + 1.28, tz, gold, 48, true);
  }
  // back
  pane(W - 4, hh, 0, mid, -fz, Math.PI, glass(16, FLOORS, 70, 0.14));
  pane(W - 4, 1.9, 0, ay, -fz, Math.PI, glass(18, 1, 71, 0.2, { transom: false }));

  // ROOF: parapet, rail, raised helipad, stair head, air units, antennas
  box(W + 0.6, 0.5, D + 0.6, 0, H + 0.25, 0);
  box(W + 1.7, 0.16, D + 1.7, 0, H + 0.55, 0); box(W + 1.1, 0.3, D + 1.1, 0, H + 0.34, 0);
  const ry0 = H + 0.6;
  for (const [w, d, x, z] of [[W, 0.07, 0, D / 2], [W, 0.07, 0, -D / 2], [0.07, D, W / 2, 0], [0.07, D, -W / 2, 0]]) for (const y of [1.05, 0.55]) box(w, 0.06, d, x, ry0 + y, z, steel);
  for (let i = 0; i <= 18; i++) for (const z of [D / 2, -D / 2]) box(0.06, 1.05, 0.06, -W / 2 + i * 2, ry0 + 0.52, z, steel);
  for (let i = 1; i < 12; i++) for (const x of [W / 2, -W / 2]) box(0.06, 1.05, 0.06, x, ry0 + 0.52, -D / 2 + i * 2, steel);
  const unitm = new THREE.MeshStandardMaterial({ color: 0x59636e, metalness: 0.5, roughness: 0.5 }), lampm = new THREE.MeshBasicMaterial({ color: 0xffd9a0, toneMapped: false });
  const padGreen = new THREE.MeshBasicMaterial({ color: 0x7dffb0, toneMapped: false }), sockm = new THREE.MeshStandardMaterial({ color: 0xd8572c, roughness: 0.8 });
  // helipad: a round platform with the H, a ring of lights and a wind sock
  const hp = drawn(512, 512, (g) => { g.fillStyle = '#39424e'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#e9c98a'; g.lineWidth = 16; g.beginPath(); g.arc(256, 256, 214, 0, 7); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 5; g.beginPath(); g.arc(256, 256, 150, 0, 7); g.stroke();
    g.fillStyle = '#f4f1ea'; g.font = '700 230px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('H', 256, 268); }, false);
  // the pad is a wide round platform raised above the roof, as in the aerial photo
  const hx = -3, hz = 0.8, hr = 9, hy = H + 2.2;
  cyl(hr, 0.4, hx, hy - 0.2, hz, unitm, 56); cyl(hr - 1.2, 1.5, hx, H + 1.3, hz, frame, 40);
  const padTop = new THREE.Mesh(new THREE.CircleGeometry(hr, 56), hp); padTop.rotation.x = -Math.PI / 2; padTop.position.set(hx, hy + 0.02, hz); padTop.receiveShadow = true; b.add(padTop);
  for (let i = 0; i < 16; i++) { const t = i / 16 * Math.PI * 2; box(0.2, 0.12, 0.2, hx + Math.sin(t) * (hr - 0.25), hy + 0.08, hz + Math.cos(t) * (hr - 0.25), i % 2 ? padGreen : lampm); }
  for (let i = 0; i < 5; i++) box(1.4, 0.16, 0.34, hx + hr + 0.2 + i * 0.34, hy - 0.2 - i * 0.3, hz - 4.5, unitm).rotation.y = Math.PI / 2;   // steps up to the pad
  cyl(0.05, 3.4, 12.5, H + 2.3, 9.6, steel, 6); const sock = put(new THREE.ConeGeometry(0.28, 1.3, 10), sockm, 13.2, H + 3.85, 9.6); sock.rotation.z = Math.PI / 2;
  box(7, 2.8, 6.4, 12, H + 1.9, -6.4); box(7.4, 0.2, 6.8, 12, H + 3.4, -6.4); box(3.2, 1.2, 3, 13, H + 4.1, -7);
  for (const [x, z] of [[15.6, 8.6], [15.6, 6.4], [15.6, 4.2], [15.6, 2], [15.6, -0.2]]) { box(1.8, 1.1, 1.3, x, H + 1.1, z, unitm); cyl(0.45, 0.06, x, H + 1.68, z, frame, 16); }
  for (const [x, hgt] of [[-9, 2.6], [-5, 2], [-1, 3], [6, 2.2], [10, 2.8]]) { cyl(0.05, hgt, x, H + 0.6 + hgt / 2, D / 2 - 0.9, steel, 6); box(0.9, 0.04, 0.04, x, H + 0.6 + hgt - 0.2, D / 2 - 0.9, steel); box(0.6, 0.04, 0.04, x, H + 0.6 + hgt - 0.55, D / 2 - 0.9, steel); }
  return b;
}

// A simple car: body, cabin, wheels, lights. Returned so that some of them can drive.
function car(color, withLights) {
  withLights = withLights && !DAY;
  const g = new THREE.Group();
  const paint = new THREE.MeshStandardMaterial({ color, metalness: 0.7, roughness: 0.32 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x0c1016, metalness: 0.9, roughness: 0.15 });
  const part = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; g.add(o); return o; };
  part(new THREE.BoxGeometry(1.85, 0.62, 4.4), paint, 0, 0.62, 0);
  part(new THREE.BoxGeometry(1.7, 0.12, 4.2), dark, 0, 0.28, 0);
  const cab = part(new THREE.CylinderGeometry(1.02, 1.28, 0.56, 4, 1), dark, 0, 1.2, -0.2); cab.rotation.y = Math.PI / 4; cab.scale.set(0.93, 1, 1.75);
  part(new THREE.BoxGeometry(1.3, 0.06, 2.4), paint, 0, 1.49, -0.2);
  for (const x of [-0.93, 0.93]) for (const z of [-1.4, 1.4]) { const w = part(new THREE.CylinderGeometry(0.36, 0.36, 0.24, 14), dark, x, 0.36, z); w.rotation.z = Math.PI / 2; }
  const head = new THREE.MeshBasicMaterial({ color: withLights ? 0xfff1cf : 0x8f979f, toneMapped: false }), tail = new THREE.MeshBasicMaterial({ color: withLights ? 0xff3b2f : 0x5a1512, toneMapped: false });
  for (const x of [-0.62, 0.62]) { part(new THREE.BoxGeometry(0.4, 0.14, 0.05), head, x, 0.72, 2.21); part(new THREE.BoxGeometry(0.4, 0.12, 0.05), tail, x, 0.76, -2.21); }
  if (withLights) { const beam = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 7), new THREE.MeshBasicMaterial({ color: 0xffe2a8, transparent: true, opacity: 0.1, depthWrite: false })); beam.rotation.x = -Math.PI / 2; beam.position.set(0, 0.07, 5.8); g.add(beam); }
  return g;
}

function surroundings(scene) {
  const flat = (w, d, color, x, y, z, rough = 0.95) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ color: dn(color), roughness: rough })); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); o.receiveShadow = true; scene.add(o); return o; };
  const solid = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
  const mat = (color, rough = 0.9, metal = 0) => new THREE.MeshStandardMaterial({ color: dn(color), roughness: rough, metalness: metal });
  const ground = new THREE.Mesh(new THREE.CircleGeometry(260, 64), mat(0x12181f)); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // street: road with lane marks and a crossing, kerb, pavement of tiles
  flat(340, 15, 0x171c23, 0, 0.02, 44, 0.8);
  for (let x = -150; x < 150; x += 9) flat(4, 0.2, 0x9a9fa6, x, 0.04, 44);
  for (const z of [36.7, 51.3]) flat(340, 0.16, 0x7d838b, 0, 0.04, z);
  for (let i = 0; i < 9; i++) flat(0.7, 4.6, 0xb4b9bf, 17 + i * 1.4, 0.045, 44 - 3.6 + (i % 1)), flat(0.7, 4.6, 0xb4b9bf, 17 + i * 1.4, 0.045, 44 + 3.6);
  solid(new THREE.BoxGeometry(340, 0.22, 0.4), mat(0x565d66), 0, 0.11, 36.3);
  const tiles = drawn(256, 256, (g, w, h) => { g.fillStyle = DAY ? '#aba79d' : '#262e38'; g.fillRect(0, 0, w, h); g.strokeStyle = DAY ? 'rgba(0,0,0,.16)' : 'rgba(0,0,0,.4)'; g.lineWidth = 2; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, h); g.moveTo(0, i * 32); g.lineTo(w, i * 32); g.stroke(); } }, false);
  tiles.map.wrapS = tiles.map.wrapT = THREE.RepeatWrapping; tiles.map.repeat.set(24, 5);
  const pav = new THREE.Mesh(new THREE.PlaneGeometry(110, 20), tiles); pav.rotation.x = -Math.PI / 2; pav.position.set(6, 0.03, 26.2); pav.receiveShadow = true; scene.add(pav);

  // car park on the right, with the light stone wall behind it
  flat(30, 30, 0x1b2129, 37, 0.035, 5, 0.85);
  for (let i = 0; i < 9; i++) for (const z of [-3, 11]) flat(0.14, 5.2, 0xa3abb4, 25 + i * 2.9, 0.05, z);
  const wall = mat(0x8d8372, 0.9);
  solid(new THREE.BoxGeometry(31, 2.8, 0.7), wall, 37, 1.4, -10.3); solid(new THREE.BoxGeometry(0.7, 2.8, 31), wall, 52.4, 1.4, 5); solid(new THREE.BoxGeometry(31.6, 0.16, 1), mat(0xa39883), 37, 2.86, -10.3);
  const colors = [0x2b3440, 0x9aa1a8, 0x14181d, 0x6f6252, 0xc4c8cc, 0x3b4a5c, 0x7c1f1b];
  [[26.4, -3, 0], [32.2, -3, 0], [41, -3, 0], [46.8, -3, 0], [29.3, 11, Math.PI], [38, 11, Math.PI], [43.8, 11, Math.PI]].forEach(([x, z, r], i) => { const c = car(colors[i % colors.length], false); c.position.set(x, 0.03, z); c.rotation.y = r; scene.add(c); });
  [[-33, 30.5, Math.PI / 2, 4], [-6, 30.8, Math.PI / 2, 2], [9, 30.6, -Math.PI / 2, 0]].forEach(([x, z, r, i]) => { const c = car(colors[i], false); c.position.set(x, 0.03, z); c.rotation.y = r; scene.add(c); });

  // greenery: rows of thujas at the entrance, ball shrubs along the pavement, trees around
  const leaf = mat(0x21382a, 1), leaf2 = mat(0x2b4631, 1), bark = mat(0x2a2119, 1);
  const thuja = (x, z, h, y = 0) => { solid(new THREE.ConeGeometry(h * 0.2, h, 9), leaf, x, y + h / 2 + 0.1, z); solid(new THREE.ConeGeometry(h * 0.15, h * 0.7, 9), leaf2, x, y + h * 0.62, z); };
  const ball = (x, z, r) => solid(new THREE.IcosahedronGeometry(r, 1), leaf2, x, r * 0.8 + 0.1, z);
  const tree = (x, z, k) => { solid(new THREE.CylinderGeometry(0.22 * k, 0.32 * k, 3.4 * k, 7), bark, x, 1.7 * k, z);
    for (const [dx, dy, dz, r] of [[0, 4.6, 0, 2.5], [1.5, 3.9, 0.6, 1.8], [-1.4, 4.1, -0.7, 1.9], [0.3, 5.9, -0.4, 1.7]]) solid(new THREE.IcosahedronGeometry(r * k, 1), dx > 0 ? leaf2 : leaf, x + dx * k, dy * k, z + dz * k); };
  const hs = [4.4, 3.6, 4.9, 4.0, 4.6, 3.4];
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) thuja(s * (8.2 + i * 1.55), 19, hs[i], 0.95);
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) thuja(s * (19.6 + i * 1.5), 15.6 - i * 2.4, hs[i + 2], 1.25);
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) ball(s * (9.5 + i * 2.7), 22.6, 0.85);
  for (const [x, z, k] of [[-28, 6, 0.95], [-31, -4, 1.1], [-28, -13, 1.0], [-39, 14, 1.0], [-42, 2, 1.15], [-36, 25, 0.8], [57, 22, 1.0], [58, 8, 1.25], [26, -15, 1.1], [44, -16, 1.2], [-12, -20, 1.2], [6, -21, 1.1]]) tree(x, z, k);

  // street furniture: bollards, the sign pylon with the logo, the guard booth, lamp posts
  const post = mat(0xb39a5a, 0.5, 0.6), darkm = mat(0x141a23, 0.35, 0.6), pole = mat(0x4a525b, 0.5, 0.7);
  for (let x = -24; x <= 24; x += 3) if (Math.abs(x) > 2) solid(new THREE.CylinderGeometry(0.14, 0.14, 0.95, 10), post, x, 0.5, 27.6);
  const sign = drawn(256, 1024, (g, w, h) => {
    g.fillStyle = '#10161f'; g.fillRect(0, 0, w, h); mark(g, 44, 46, 2.25);
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = '800 30px Onest, Arial, sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '2px'; g.fillText('CANTEMIR ONE', w / 2, 262);
    g.font = '600 13px Onest, Arial, sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '5px'; g.fillStyle = '#e6cf9f'; g.fillText('BUSINESS CENTER', w / 2, 290);
    const tones = ['#e9edf1', '#2f5fa8', '#e9edf1', '#c9cfd6', '#e9edf1'];
    for (let i = 0; i < 5; i++) { g.fillStyle = tones[i]; g.fillRect(26, 340 + i * 112, w - 52, 86); g.fillStyle = i === 1 ? 'rgba(255,255,255,.75)' : 'rgba(20,28,40,.55)'; g.fillRect(52, 372 + i * 112, 60 + (i * 37) % 80, 14); }
  });
  const py = solid(new THREE.BoxGeometry(2.3, 9, 0.55), [darkm, darkm, darkm, darkm, sign, sign], -26.5, 4.6, 30.5);
  solid(new THREE.BoxGeometry(2.7, 0.3, 0.9), mat(0x2a313b), -26.5, 0.15, 30.5);
  const booth = drawn(256, 256, (g, w, h) => { g.fillStyle = '#c9cdd1'; g.fillRect(0, 0, w, h); g.fillStyle = '#f2d59e'; g.fillRect(24, 60, w - 48, 110); g.strokeStyle = '#3b434c'; g.lineWidth = 8; g.strokeRect(24, 60, w - 48, 110); g.beginPath(); g.moveTo(w / 2, 60); g.lineTo(w / 2, 170); g.stroke(); });
  solid(new THREE.BoxGeometry(2.6, 2.7, 2.6), booth, -21.5, 1.4, 22.5); solid(new THREE.BoxGeometry(3.1, 0.16, 3.1), darkm, -21.5, 2.83, 22.5);
  const bulb = new THREE.MeshBasicMaterial({ color: DAY ? 0xd9dde0 : 0xffe0a6, toneMapped: false });
  for (const x of [-44, -15, 15, 44]) { solid(new THREE.CylinderGeometry(0.11, 0.16, 9.5, 8), pole, x, 4.75, 34.6); solid(new THREE.BoxGeometry(0.12, 0.12, 2.6), pole, x, 9.4, 35.8); solid(new THREE.BoxGeometry(0.5, 0.14, 0.9), bulb, x, 9.3, 36.9);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(6.5, 24), new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: DAY ? 0 : 0.07, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(x, 0.06, 37.5); scene.add(pool); }

  // neighbouring blocks of flats, as in the photos: panel blocks with rows of windows and balconies
  const r = rnd(9);
  const flats = (x, z, w, h, d, turn, wallc) => {
    const face = (cols, rows) => { const c = document.createElement('canvas'); c.width = cols * 32; c.height = rows * 40; const g = c.getContext('2d'); g.fillStyle = wallc; g.fillRect(0, 0, c.width, c.height); if (DAY) { g.fillStyle = 'rgba(232,226,212,.56)'; g.fillRect(0, 0, c.width, c.height); }
      for (let y = 0; y < rows; y++) for (let i = 0; i < cols; i++) { const bal = i % 4 === 1; g.fillStyle = r() > 0.84 ? (DAY ? '#6f8194' : `rgba(226,186,120,${0.5 + 0.5 * r()})`) : (DAY ? '#4b5b6c' : '#0d1219'); g.fillRect(i * 32 + 8, y * 40 + 9, bal ? 20 : 15, 19); if (bal) { g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(i * 32 + 3, y * 40 + 24, 27, 10); } }
      g.fillStyle = 'rgba(0,0,0,.2)'; for (let y = 1; y < rows; y++) g.fillRect(0, y * 40 - 1, c.width, 2);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.MeshStandardMaterial({ map: t, roughness: 1, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: DAY ? 0 : 0.22 }); };
    const rows = Math.round(h / 3), a = face(Math.max(3, Math.round(d / 3.2)), rows), f = face(Math.max(3, Math.round(w / 3.2)), rows), top = mat(0x1b2028);
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [a, a, top, top, f, f]); o.position.set(x, h / 2, z); o.rotation.y = turn; scene.add(o);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(w * 0.3, 2.4, d * 0.5), top); cap.position.set(x, h + 1.2, z); cap.rotation.y = turn; scene.add(cap);
  };
  flats(-70, -14, 20, 30, 56, 0.12, '#2b3037'); flats(64, -34, 30, 33, 17, -0.1, '#3d3a31'); flats(92, 2, 18, 30, 44, 0, '#35383d');
  flats(-24, -64, 52, 30, 16, 0.05, '#33383f'); flats(34, -74, 44, 36, 16, -0.05, '#3a372f'); flats(-64, -66, 20, 45, 20, 0.3, '#2f343b');

  // cars that drive along the street
  const moving = [[41, 1, 0.9, 0xc4c8cc, 0], [47, -1, 0.75, 0x2b3440, 60], [41, 1, 1.05, 0x7c1f1b, 150], [47, -1, 0.95, 0x9aa1a8, 210]].map(([z, dir, speed, color, at]) => {
    const c = car(color, true); c.rotation.y = dir * Math.PI / 2; c.position.set(0, 0.03, z); scene.add(c); return { c, dir, speed, at }; });
  return t => { for (const m of moving) { const u = ((m.at + t * m.speed * 9) % 300 + 300) % 300 - 150; m.c.position.x = m.dir * u; } };
}

export function start(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.25;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const env = sky();
  if (DAY) { const back = sky(); back.mapping = THREE.EquirectangularReflectionMapping; scene.background = back; scene.fog = new THREE.Fog(0xcfe0ee, 170, 460); renderer.toneMappingExposure = 0.92; }
  else { scene.background = new THREE.Color(NIGHT); scene.fog = new THREE.Fog(NIGHT, 110, 250); }
  scene.environment = new THREE.PMREMGenerator(renderer).fromEquirectangular(env).texture; env.dispose();
  scene.add(new THREE.HemisphereLight(DAY ? 0xdcebfa : 0x9fbde0, DAY ? 0x8a8d86 : 0x10141a, DAY ? 1.5 : 1.7));
  const sun = new THREE.DirectionalLight(DAY ? 0xfff4e2 : 0xffd9a6, DAY ? 3.4 : 2.6); sun.position.set(-70, DAY ? 95 : 46, 90); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 60, bottom: -30, near: 10, far: 260 }); sun.shadow.bias = -0.0004;
  scene.add(sun);
  if (!DAY) { const glow = new THREE.PointLight(0xffc27a, 420, 60, 2); glow.position.set(0, 3, D / 2 + 9); scene.add(glow); }
  scene.add(building()); const street = surroundings(scene);

  const camera = new THREE.PerspectiveCamera(30, 1, 1, 600);
  const view = { angle: -0.62, height: 15, radius: 124, shift: 0.25 };
  let auto = true, last = 0, t0 = 0, visible = true, dragging = false, px = 0;
  function size() {
    const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    const wide = w / h > 1.15;
    view.radius = wide ? 124 : 118; view.shift = wide ? 0.25 : 0;
    // the building sits to the right of the text on wide screens, in the middle on phones
    camera.setViewOffset(w, h, -w * view.shift, wide ? 0 : -h * 0.06, w, h); camera.updateProjectionMatrix();
  }
  function draw() {
    camera.position.set(Math.sin(view.angle) * view.radius, view.height, Math.cos(view.angle) * view.radius);
    camera.lookAt(0, 12.5, 0); renderer.render(scene, camera);
  }
  function tick(ts) {
    requestAnimationFrame(tick);
    if (!visible) return;
    if (auto && !dragging) { t0 += Math.min(ts - last, 50) / 1000; view.angle = -0.15 + Math.sin(t0 * 0.16 - 0.9) * 0.6; }
    last = ts; street(ts / 1000); draw();
  }
  size(); street(0); draw();
  new ResizeObserver(() => { size(); draw(); }).observe(canvas);
  if ('IntersectionObserver' in window) new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe(canvas);
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const target = canvas.parentElement;
  target.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' || e.target.closest('a,button')) return; dragging = true; px = e.clientX; });
  window.addEventListener('pointermove', e => { if (!dragging) return; view.angle -= (e.clientX - px) * 0.005; px = e.clientX; auto = false; if (still) draw(); });
  window.addEventListener('pointerup', () => { dragging = false; });
  if (!still) requestAnimationFrame(tick);
  canvas.classList.add('on');
  return { view, draw, size, camera, stop() { auto = false; } };
}

const el = document.getElementById('b3d');
if (el) {
  // the name on the facade is drawn with the site's font, so wait for it
  const font = document.fonts && document.fonts.load ? document.fonts.load('800 100px Onest', 'CANTEMIR ONE').catch(() => {}) : Promise.resolve();
  font.then(() => { try { window.b3d = start(el); } catch (err) { el.remove(); } });
}
