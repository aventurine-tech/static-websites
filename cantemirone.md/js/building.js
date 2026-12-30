// The 3D model of the building in the first screen: built from plain shapes with three.js,
// turns slowly, can be dragged left and right. Loaded after the page, over a still picture.
import * as THREE from './three.module.min.js';

const NIGHT = 0x0b1016, FRAME = 0x18202e, GOLD = 0xc6a063;
const W = 36, D = 24, G = 4.6, F = 3.6, FLOORS = 5, TOP = G + F * FLOORS, ATTIC = 3.4, H = TOP + ATTIC;

function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// Glass with mullions: one canvas for the colour, one for the windows that are lit.
function glass(cols, rows, seed, lit) {
  const r = rnd(seed), cw = 64, ch = 64;
  const c = document.createElement('canvas'), e = document.createElement('canvas');
  c.width = e.width = cols * cw; c.height = e.height = rows * ch;
  const g = c.getContext('2d'), ge = e.getContext('2d');
  ge.fillStyle = '#000'; ge.fillRect(0, 0, e.width, e.height);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const v = r(), t = 0.75 + 0.25 * r();
    g.fillStyle = `rgb(${Math.round(118 * t)},${Math.round(152 * t)},${Math.round(182 * t)})`;
    g.fillRect(x * cw, y * ch, cw, ch);
    if (v < lit * 0.4) { ge.fillStyle = `rgba(232,190,120,${0.55 + 0.45 * r()})`; ge.fillRect(x * cw + 4, y * ch + 4, cw - 8, ch - 8); }
  }
  g.strokeStyle = '#0d131c'; g.lineWidth = 5;
  for (let x = 0; x <= cols; x++) { g.beginPath(); g.moveTo(x * cw, 0); g.lineTo(x * cw, c.height); g.stroke(); }
  g.lineWidth = 8;
  for (let y = 0; y <= rows; y++) { g.beginPath(); g.moveTo(0, y * ch); g.lineTo(c.width, y * ch); g.stroke(); }
  const map = new THREE.CanvasTexture(c), em = new THREE.CanvasTexture(e);
  map.colorSpace = em.colorSpace = THREE.SRGBColorSpace; map.anisotropy = em.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0.9, metalness: 1, roughness: 0.07, envMapIntensity: 1.9 });
}

function label(text, sub) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256;
  const g = c.getContext('2d');
  // logo mark: open gold C with a white ring inside
  g.save(); g.translate(34, 128 - 37 * 2.7); g.scale(2.7, 2.7); g.lineWidth = 6.5; g.lineCap = 'round';
  g.strokeStyle = '#e0b872'; g.stroke(new Path2D('M62 14A33 33 0 1 0 62 60'));
  g.strokeStyle = '#fff'; g.beginPath(); g.arc(43, 37, 15, 0, Math.PI * 2); g.stroke(); g.restore();
  const x = 252, room = 1024 - x - 24;
  g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = '5px';
  let size = 104; g.font = '800 ' + size + 'px Onest, Arial, sans-serif';
  while (g.measureText(text).width > room && size > 40) { size -= 2; g.font = '800 ' + size + 'px Onest, Arial, sans-serif'; }
  g.fillText(text, x, sub ? 100 : 128);
  if (sub) { g.font = '600 42px Onest, Arial, sans-serif'; if ('letterSpacing' in g) g.letterSpacing = '15px'; g.fillStyle = '#e6cf9f'; g.fillText(sub, x + 3, 192); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false });
}

function sky() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256;
  const g = c.getContext('2d'), k = g.createLinearGradient(0, 0, 0, 256);
  k.addColorStop(0, '#0d1826'); k.addColorStop(0.3, '#2c4a6e'); k.addColorStop(0.46, '#8f9cb0'); k.addColorStop(0.505, '#f0c894');
  k.addColorStop(0.56, '#2a2f37'); k.addColorStop(1, '#07090c');
  g.fillStyle = k; g.fillRect(0, 0, 512, 256);
  const s = g.createRadialGradient(150, 122, 0, 150, 122, 110);
  s.addColorStop(0, 'rgba(255,214,150,.95)'); s.addColorStop(1, 'rgba(255,214,150,0)');
  g.fillStyle = s; g.fillRect(0, 0, 512, 256);
  const t = new THREE.CanvasTexture(c); t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function building() {
  const b = new THREE.Group();
  const frame = new THREE.MeshStandardMaterial({ color: FRAME, metalness: 0.55, roughness: 0.38 });
  const stone = new THREE.MeshStandardMaterial({ color: 0x2a313b, roughness: 0.85 });
  const box = (w, h, d, x, y, z, m = frame) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; b.add(o); return o; };
  const pane = (w, h, x, y, z, ry, m) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.y = ry; b.add(o); return o; };

  box(W, H, D, 0, H / 2, 0);
  const mid = G + (TOP - G) / 2, hh = TOP - G - 0.5, fz = D / 2 + 0.06, sx = W / 2 + 0.06;
  // front: two glass wings and the curved middle bay
  for (const s of [-1, 1]) pane(7.4, hh, s * 13.1, mid, fz, 0, glass(5, FLOORS, 11 + s, 0.16));
  const c = 17, sag = 1.9, R = (c * c / 4 + sag * sag) / (2 * sag), a = Math.asin(c / 2 / R), cz = D / 2 + sag - R;
  const bay = new THREE.Mesh(new THREE.CylinderGeometry(R, R, hh - 1.6, 48, 1, true, -a, 2 * a), glass(12, FLOORS, 5, 0.2));
  bay.position.set(0, mid, cz); bay.castShadow = true; b.add(bay);
  for (const [y, h, o] of [[TOP - 0.55, 1.1, 0.45], [G + 0.55, 1.1, 0.3]]) {
    const band = new THREE.Mesh(new THREE.CylinderGeometry(R + o, R + o, h, 48, 1, false, -a - 0.012, 2 * a + 0.024), frame);
    band.position.set(0, y, cz); band.castShadow = true; b.add(band);
  }
  const line = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.5, R + 0.5, 0.12, 48, 1, true, -a - 0.012, 2 * a + 0.024), new THREE.MeshStandardMaterial({ color: GOLD, metalness: 1, roughness: 0.25, emissive: GOLD, emissiveIntensity: 0.35 }));
  line.position.set(0, TOP + 0.02, cz); b.add(line);
  // sides and back
  for (const s of [-1, 1]) {
    for (const z of [-7.4, 0, 7.4]) pane(6.6, hh, s * sx, mid, z, s * Math.PI / 2, glass(4, FLOORS, 30 + z + s, 0.12));
    pane(21, 2, s * sx, TOP + ATTIC / 2, 0, s * Math.PI / 2, glass(14, 1, 50 + s, 0.25));
    pane(21, G - 1.4, s * sx, G / 2 + 0.1, 0, s * Math.PI / 2, glass(10, 1, 60 + s, 0.3));
  }
  pane(W - 3, H - 2, 0, H / 2 + 0.4, -fz, Math.PI, glass(18, 7, 70, 0.08));
  // attic floor: strips of windows and the name
  for (const x of [-13.1, 13.1]) pane(7.4, 2, x, TOP + ATTIC / 2, fz, 0, glass(5, 1, 80 + x, 0.3));
  pane(13, 3.25, 0, TOP + ATTIC / 2 + 0.05, fz + 0.02, 0, label('CANTEMIR ONE', 'BUSINESS CENTER'));
  // ground floor: glass, entrance, canopy, steps
  for (const s of [-1, 1]) pane(11.5, G - 1.4, s * 11.6, G / 2 + 0.1, fz, 0, glass(6, 1, 90 + s, 0.45));
  const door = new THREE.Mesh(new THREE.PlaneGeometry(10, G - 1), new THREE.MeshBasicMaterial({ color: 0xf0c98c, toneMapped: false }));
  door.position.set(0, G / 2 - 0.1, fz + 1.2); b.add(door);
  for (const x of [-5.2, -1.75, 1.75, 5.2]) box(0.28, G - 0.6, 0.3, x, G / 2 - 0.3, fz + 1.3);
  box(13, 0.35, 4.4, 0, G - 0.2, D / 2 + 2.2);
  box(13.4, 0.1, 4.6, 0, G, D / 2 + 2.2, new THREE.MeshStandardMaterial({ color: GOLD, metalness: 1, roughness: 0.3 }));
  for (let i = 0; i < 6; i++) box(15 + i * 1.1, 0.22, 0.75, 0, 1.2 - i * 0.22, D / 2 + 3.2 + i * 0.75, stone);
  box(W + 6, 1.3, D + 7, 0, 0.65 - 0.02, 1, stone);
  // roof: parapet, rail, helipad, stair head
  box(W + 0.5, 0.5, D + 0.5, 0, H + 0.25, 0);
  const rail = new THREE.MeshStandardMaterial({ color: 0x8b98a5, metalness: 0.9, roughness: 0.3 });
  for (const [w, d, x, z] of [[W, 0.07, 0, D / 2], [W, 0.07, 0, -D / 2], [0.07, D, W / 2, 0], [0.07, D, -W / 2, 0]]) box(w, 0.07, d, x, H + 1.5, z, rail);
  for (let i = 0; i <= 18; i++) { box(0.06, 1, 0.06, -W / 2 + i * 2, H + 1, D / 2, rail); box(0.06, 1, 0.06, -W / 2 + i * 2, H + 1, -D / 2, rail); }
  const hc = document.createElement('canvas'); hc.width = hc.height = 512; const g = hc.getContext('2d');
  g.fillStyle = '#3a424d'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill();
  g.strokeStyle = '#e6cf9f'; g.lineWidth = 16; g.beginPath(); g.arc(256, 256, 208, 0, 7); g.stroke();
  g.fillStyle = '#f4f1ea'; g.font = '700 250px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('H', 256, 268);
  const ht = new THREE.CanvasTexture(hc); ht.colorSpace = THREE.SRGBColorSpace;
  const pad = new THREE.Mesh(new THREE.CircleGeometry(7.5, 48), new THREE.MeshStandardMaterial({ map: ht, roughness: 0.8, transparent: true }));
  pad.rotation.x = -Math.PI / 2; pad.position.set(-3, H + 0.53, 0); b.add(pad);
  box(6, 2.6, 5, 12.5, H + 1.8, -6.5);
  return b;
}

function surroundings(scene) {
  const add = (geo, color, x, y, z, rough = 0.95) => { const o = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: rough })); o.position.set(x, y, z); o.receiveShadow = true; scene.add(o); return o; };
  const ground = add(new THREE.CircleGeometry(260, 64), 0x12181f, 0, 0, 0); ground.rotation.x = -Math.PI / 2;
  const road = add(new THREE.PlaneGeometry(340, 15), 0x161b22, 0, 0.02, 44); road.rotation.x = -Math.PI / 2;
  for (let x = -150; x < 150; x += 9) { const d = add(new THREE.PlaneGeometry(4, 0.22), 0x8a8f96, x, 0.04, 44); d.rotation.x = -Math.PI / 2; }
  const plaza = add(new THREE.PlaneGeometry(84, 19), 0x1b222b, 6, 0.03, 26.5); plaza.rotation.x = -Math.PI / 2;
  const lot = add(new THREE.PlaneGeometry(26, 26), 0x1a2028, 36, 0.035, 6); lot.rotation.x = -Math.PI / 2;
  for (let i = 0; i < 9; i++) for (const z of [-2, 12]) { const l = add(new THREE.PlaneGeometry(0.14, 5), 0x9aa3ad, 25 + i * 2.8, 0.05, z); l.rotation.x = -Math.PI / 2; }
  const cars = [0x2b3440, 0x8d949c, 0x1b1f25, 0x6a5a45, 0xb9bec4];
  [[26.4, -2], [32, -2], [40.4, -2], [29.2, 12], [43.2, 12], [46, -2]].forEach(([x, z], i) => {
    const car = add(new THREE.BoxGeometry(1.9, 0.8, 4.3), cars[i % 5], x, 0.6, z, 0.35); car.castShadow = true;
    const cab = add(new THREE.BoxGeometry(1.7, 0.6, 2.2), 0x10151b, x, 1.25, z - 0.2, 0.2); cab.castShadow = true;
  });
  const leaf = new THREE.MeshStandardMaterial({ color: 0x1f3327, roughness: 1 });
  const tree = (x, z, h, r, cone) => { const o = new THREE.Mesh(cone ? new THREE.ConeGeometry(r, h, 10) : new THREE.SphereGeometry(r, 12, 10), leaf); o.position.set(x, cone ? h / 2 + 0.2 : r + 0.3, z); o.castShadow = true; scene.add(o); };
  for (const x of [-21, -18.4, -15.8, -13.2, 13.2, 15.8, 18.4, 21]) tree(x, 19.5, 4.6, 1.05, true);
  for (const x of [-10.5, -8, 8, 10.5]) tree(x, 20.6, 0, 0.8, false);
  for (const [x, z, r] of [[-27, 6, 2.6], [-30, -2, 3], [-27, -10, 2.4], [52, 20, 2.6], [55, 6, 3]]) tree(x, z, 0, r, false);
  // neighbouring blocks, kept dark so the building stands out
  const blocks = [[-62, -22, 26, 30, 16], [-40, -58, 34, 27, 16], [14, -66, 46, 33, 16], [70, -52, 24, 36, 18], [92, -14, 18, 27, 30]];
  const r = rnd(9);
  for (const [x, z, w, h, d] of blocks) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d');
    g.fillStyle = '#1a212b'; g.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 10; y++) for (let i = 0; i < 24; i++) { g.fillStyle = r() > 0.9 ? 'rgba(214,176,116,.6)' : '#10161d'; g.fillRect(i * 21 + 6, y * 51 + 14, 10, 20); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ map: t, roughness: 1, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0.18 }));
    o.position.set(x, h / 2, z); scene.add(o);
  }
}

export function start(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.25;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(NIGHT); scene.fog = new THREE.Fog(NIGHT, 110, 250);
  const env = sky(); scene.environment = new THREE.PMREMGenerator(renderer).fromEquirectangular(env).texture; env.dispose();
  scene.add(new THREE.HemisphereLight(0x9fbde0, 0x10141a, 1.5));
  const sun = new THREE.DirectionalLight(0xffd9a6, 2.6); sun.position.set(-70, 46, 90); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 60, bottom: -30, near: 10, far: 260 }); sun.shadow.bias = -0.0004;
  scene.add(sun);
  const glow = new THREE.PointLight(0xffc27a, 420, 60, 2); glow.position.set(0, 3, D / 2 + 9); scene.add(glow);
  scene.add(building()); surroundings(scene);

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
    last = ts; draw();
  }
  size(); draw();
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
