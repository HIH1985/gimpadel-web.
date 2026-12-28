/* Gimpadel · Despiece 3D de la plataforma portátil (se carga solo al llegar a la sección).
 * Ejes: X = largo (20 m), Z = ancho (10 m), Y = alto. Retícula de 1,25 m, pies cada 2,5 m.
 * Capas: 1 estructura de aluminio · 2 fijación perimetral · 3 paneles VIROC · 4 pista de pádel.
 * Fuente: tras cambiarla, regenerar plataforma3d.bundle.js con esbuild (iife, minificado).
 */
import * as THREE from './vendor/three.module.min.js';
import { OrbitControls } from './vendor/OrbitControls.js';

const box = document.querySelector('.p3d');
if (box) init(box);

function init(box) {
  const stage = box.querySelector('.p3d-c');
  const range = box.querySelector('.p3d-sl input');
  const chips = [...box.querySelectorAll('.p3d-b')];
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.domElement.setAttribute('aria-hidden', 'true');
  stage.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 400);
  const ctl = new OrbitControls(cam, renderer.domElement);
  ctl.enableZoom = false; ctl.enablePan = false; ctl.enableDamping = true; ctl.dampingFactor = 0.08;
  ctl.minPolarAngle = 0.35; ctl.maxPolarAngle = 1.45;
  ctl.autoRotate = !matchMedia('(prefers-reduced-motion: reduce)').matches; ctl.autoRotateSpeed = 0.5;
  ctl.target.set(0, 3.4, 0);

  scene.add(new THREE.HemisphereLight(0xeef4ff, 0x40444c, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(14, 24, 10); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xbcd6ff, 0.7); fill.position.set(-16, 8, -12); scene.add(fill);

  const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.1, ...o });
  const layers = [new THREE.Group(), new THREE.Group(), new THREE.Group(), new THREE.Group()];
  layers.forEach(g => scene.add(g));
  const mats = [[], [], [], []];
  const add = (i, geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); layers[i].add(m); if (!mats[i].includes(mat)) mats[i].push(mat); return m; };
  const inst = (i, geo, mat, pos) => {
    const im = new THREE.InstancedMesh(geo, mat, pos.length), d = new THREE.Object3D();
    pos.forEach((p, k) => { d.position.set(p[0], p[1], p[2]); d.updateMatrix(); im.setMatrixAt(k, d.matrix); });
    layers[i].add(im); if (!mats[i].includes(mat)) mats[i].push(mat); return im;
  };

  // 1 · estructura de aluminio 6005 T6: pies cada 2,5 m y vigas en retícula de 1,25 m
  const alu = M(0xc9ced6, { metalness: 0.65, roughness: 0.35 });
  const FH = 0.45, BT = FH + 0.15;              // altura del pie y cara superior de las vigas
  const feet = [], plates = [];
  for (let x = -10; x <= 10.01; x += 2.5) for (let z = -5; z <= 5.01; z += 2.5) { feet.push([x, FH / 2, z]); plates.push([x, 0.006, z]); }
  inst(0, new THREE.BoxGeometry(0.093, FH, 0.093), alu, feet);
  inst(0, new THREE.BoxGeometry(0.22, 0.012, 0.22), alu, plates);
  const bz = [], bx = [];
  for (let k = 0; k <= 16; k++) bz.push([-10 + k * 1.25, BT - 0.075, 0]);
  for (let k = 0; k <= 8; k++) bx.push([0, BT - 0.075, -5 + k * 1.25]);
  inst(0, new THREE.BoxGeometry(0.055, 0.15, 10), alu, bz);
  inst(0, new THREE.BoxGeometry(20, 0.15, 0.055), alu, bx);

  // 2 · fijación perimetral de acero galvanizado y lacado
  const acero = M(0x2a2e35, { metalness: 0.45, roughness: 0.4 });
  const FT = BT + 0.022, FHh = 0.32, FW = 0.22;
  add(1, new THREE.BoxGeometry(20 + 2 * FW, FHh, FW), acero, 0, FT - FHh / 2, 5 + FW / 2);
  add(1, new THREE.BoxGeometry(20 + 2 * FW, FHh, FW), acero, 0, FT - FHh / 2, -5 - FW / 2);
  add(1, new THREE.BoxGeometry(FW, FHh, 10), acero, 10 + FW / 2, FT - FHh / 2, 0);
  add(1, new THREE.BoxGeometry(FW, FHh, 10), acero, -10 - FW / 2, FT - FHh / 2, 0);

  // 3 · paneles VIROC de 22 mm, gris cemento (1,25 × 2,5 m)
  const viroc = M(0x9a9c98, { roughness: 0.9, metalness: 0 });
  const pan = [];
  for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) pan.push([-10 + 0.625 + i * 1.25, BT + 0.011, -5 + 1.25 + j * 2.5]);
  inst(2, new THREE.BoxGeometry(1.244, 0.022, 2.494), viroc, pan);

  // 4 · pista de pádel (esquemática): césped, líneas, red, pilares, vidrio y malla
  const Y4 = FT;
  const cesped = M(0x1f5fae, { roughness: 0.95, metalness: 0 });
  add(3, new THREE.BoxGeometry(20, 0.02, 10), cesped, 0, Y4 + 0.01, 0);
  const linea = M(0xffffff, { roughness: 0.8 });
  [-6.95, 6.95].forEach(x => add(3, new THREE.BoxGeometry(0.05, 0.004, 10), linea, x, Y4 + 0.022, 0));
  add(3, new THREE.BoxGeometry(13.9, 0.004, 0.05), linea, 0, Y4 + 0.022, 0);
  const negro = M(0x15181d, { metalness: 0.4, roughness: 0.45 });
  add(3, new THREE.BoxGeometry(0.03, 0.9, 10), M(0x111111, { transparent: true, opacity: 0.55 }), 0, Y4 + 0.45, 0);
  [-5.1, 5.1].forEach(z => add(3, new THREE.BoxGeometry(0.06, 0.95, 0.06), negro, 0, Y4 + 0.475, z));
  const vidrio = new THREE.MeshPhysicalMaterial({ color: 0xcfe8f5, transparent: true, opacity: 0.22, roughness: 0.05, metalness: 0, depthWrite: false, side: THREE.DoubleSide });
  const malla = M(0x3a4048, { transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide });
  mats[3].push(vidrio, malla);
  const pil = [];
  // fondos: 3 m de vidrio + 1 m de malla
  [-10, 10].forEach(x => {
    add(3, new THREE.BoxGeometry(0.012, 3, 10), vidrio, x, Y4 + 1.5, 0);
    add(3, new THREE.BoxGeometry(0.012, 1, 10), malla, x, Y4 + 3.5, 0);
    for (let z = -5; z <= 5.01; z += 2.5) pil.push([x, z, 4]);
  });
  // laterales: 2 m de vidrio a 3 m, 2 m de vidrio a 2 m y malla central de 12 m a 3 m
  [-5, 5].forEach(z => {
    [-1, 1].forEach(s => {
      add(3, new THREE.BoxGeometry(2, 3, 0.012), vidrio, s * 9, Y4 + 1.5, z);
      add(3, new THREE.BoxGeometry(2, 1, 0.012), malla, s * 9, Y4 + 3.5, z);
      add(3, new THREE.BoxGeometry(2, 2, 0.012), vidrio, s * 7, Y4 + 1, z);
      add(3, new THREE.BoxGeometry(2, 1, 0.012), malla, s * 7, Y4 + 2.5, z);
    });
    add(3, new THREE.BoxGeometry(12, 3, 0.012), malla, 0, Y4 + 1.5, z);
    for (let x = -8; x <= 8.01; x += 2) pil.push([x, z, Math.abs(x) >= 8 ? 4 : Math.abs(x) >= 6 ? 3 : 3]);
  });
  pil.forEach(([x, z, h]) => add(3, new THREE.BoxGeometry(0.08, h, 0.08), negro, x, Y4 + h / 2, z));

  // despiece: cada capa sube por encima de la anterior
  const SUBE = [0, 1.3, 2.7, 4.4];
  let e = 0, foco = -1, need = true, vis = false, auto = true;
  function apply() {
    layers.forEach((g, i) => { g.position.y = SUBE[i] * e; });
    mats.forEach((ms, i) => ms.forEach(m => {
      const base = m.userData.o ?? (m.userData.o = m.transparent ? m.opacity : 1);
      const dim = foco >= 0 && foco !== i;
      m.transparent = dim || base < 1; m.opacity = dim ? base * 0.12 : base; m.depthWrite = !m.transparent; m.needsUpdate = true;
    }));
    need = true;
  }
  function size() {
    const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); cam.aspect = w / h;
    const far = w < 600 ? 56 : 44;
    cam.position.setFromSphericalCoords(far, 1.05, cam.position.lengthSq() ? Math.atan2(cam.position.x, cam.position.z) : 0.85);
    cam.updateProjectionMatrix(); need = true;
  }
  new ResizeObserver(size).observe(stage); size();
  ctl.addEventListener('start', () => { ctl.autoRotate = false; auto = false; });
  ctl.addEventListener('change', () => { need = true; });
  new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) { requestAnimationFrame(loop); if (auto && e === 0) intro(); } }, { threshold: 0.15 }).observe(stage);

  let t0 = 0;
  function intro() { t0 = performance.now(); }
  range.addEventListener('input', () => { t0 = 0; auto = false; e = range.value / 100; apply(); });
  chips.forEach(b => b.addEventListener('click', () => {
    const i = +b.dataset.l; foco = foco === i ? -1 : i;
    chips.forEach(c => c.setAttribute('aria-pressed', String(+c.dataset.l === foco)));
    if (foco >= 0 && e < 0.6) { e = 1; range.value = 100; }
    apply();
  }));

  function loop(now) {
    if (!vis) return;
    if (t0) { const k = Math.min(1, (now - t0 - 500) / 2200); if (k > 0) { e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; range.value = Math.round(e * 100); apply(); } if (k >= 1) t0 = 0; }
    if (ctl.update() || ctl.autoRotate) need = true;
    if (need) { renderer.render(scene, cam); need = false; }
    requestAnimationFrame(loop);
  }
  apply();
  box.classList.add('on');
}
