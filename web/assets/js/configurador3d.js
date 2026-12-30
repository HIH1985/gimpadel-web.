/* Gimpadel · Configurador 3D de pistas (Berilio Pro, Berilio Panoramic, Berilio Full Panoramic)
 * Three.js r170, sin dependencias externas. Ejes: X = largo (20 m), Z = ancho (10 m), Y = alto.
 * Geometría reglamentaria: fondos 10 × 4 m (3 m cristal + 1 m malla); laterales: 2 m de cristal a 3 m + malla
 * hasta 4 m, 2 m de cristal a 2 m + malla hasta 3 m, tramo central de 12 m de malla a 3 m con dos accesos por lado.
 */
import * as THREE from './vendor/three.module.min.js';
import { OrbitControls } from './vendor/OrbitControls.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/meshopt_decoder.module.js';

const L = 20, HL = L / 2;
let W = 10, HW = W / 2;   // ancho variable: 10 m (pádel) o 6 m (individual)

export function createConfigurator(container, opts = {}) {
  const state = { cad: {}, model: 'pro', frame: '#111111', frame2: null, turf: '#0050d0', turfZone: null, turfTiles: null, clientLogo: null, size: 'doble', lights: true, lightStyle: 'auto', baculo: 'auto', branding: false, logo: null, benches: false, protections: false, night: false, lux: 0, autoRotate: true, ...opts };

  // ---------- Renderer / escena ----------
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.95;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#eef1f5');
  scene.fog = new THREE.Fog('#eef2f6', 45, 90);

  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
  camera.position.set(-19, 13, 21);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.2, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 3;
  controls.maxDistance = 55;
  controls.maxPolarAngle = Math.PI / 2.05;
  controls.autoRotate = state.autoRotate;
  controls.autoRotateSpeed = 0.6;
  controls.addEventListener('start', () => { controls.autoRotate = false; });

  // Entorno para reflejos (cielo suave degradado → PMREM): da brillo real al lacado y al vidrio
  {
    const env = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 16), col = [];
    const top = new THREE.Color('#9fbad6'), hor = new THREE.Color('#f4f6f8'), bot = new THREE.Color('#8a8f94'), c = new THREE.Color();
    for (let i = 0, p = g.attributes.position; i < p.count; i++) { const y = p.getY(i) / 50; c.copy(hor).lerp(y > 0 ? top : bot, Math.min(1, Math.abs(y) * 1.6)); col.push(c.r, c.g, c.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    env.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(4, 16, 8), new THREE.MeshBasicMaterial({ color: '#ffffff' })); sunDisc.position.set(-20, 34, 18); env.add(sunDisc);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(env, 0.02).texture; pm.dispose();
  }
  // Luces
  const hemi = new THREE.HemisphereLight('#ffffff', '#b9c4cf', 0.9); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff6ea', 2.6);
  sun.position.set(-14, 24, 12);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 14, bottom: -14, near: 1, far: 60 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  scene.add(sun);

  // Suelo
  const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ color: '#dfe3e6', roughness: 1, envMapIntensity: 0.4 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.02;
  ground.receiveShadow = true;
  scene.add(ground);
  // Solera de hormigón bajo la pista (como en obra)
  const slabMat = new THREE.MeshStandardMaterial({ color: '#c9c6c0', roughness: 0.95, envMapIntensity: 0.5, map: concreteTexture() });
  const slab = new THREE.Mesh(new THREE.BoxGeometry(L + 3, 0.12, 10 + 3.6), slabMat);
  slab.position.y = -0.065; slab.receiveShadow = true; scene.add(slab);

  // ---------- Materiales ----------
  const mats = {
    frame: new THREE.MeshStandardMaterial({ color: state.frame, metalness: 0.25, roughness: 0.38, envMapIntensity: 1.1 }),   // acero lacado en polvo
    glass: new THREE.MeshPhysicalMaterial({ color: '#e6f3f6', metalness: 0, roughness: 0.03, transparent: true, opacity: 0.16, envMapIntensity: 1.6, clearcoat: 1, clearcoatRoughness: 0.05, side: THREE.DoubleSide, depthWrite: false }),
    glassEdge: new THREE.LineBasicMaterial({ color: '#9fc3d1', transparent: true, opacity: 0.6 }),
    mesh: new THREE.MeshStandardMaterial({ map: meshTexture(), transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, color: state.frame, metalness: 0.3, roughness: 0.6 }),
    turf: new THREE.MeshStandardMaterial({ color: '#e9e9e9', roughness: 1, envMapIntensity: 0.25 }),
    pad: new THREE.MeshStandardMaterial({ color: state.turf, roughness: 1, envMapIntensity: 0.25 }),
    net: new THREE.MeshStandardMaterial({ map: netTexture(), transparent: true, alphaTest: 0.2, side: THREE.DoubleSide, color: '#222' }),
    lamp: new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#ffffff', emissiveIntensity: 1.2 }),
    lampRed: new THREE.MeshStandardMaterial({ color: '#d6283b', emissive: '#d6283b', emissiveIntensity: 0.4 }),
  };
  // Césped: textura fotográfica de la muestra real si existe (turfTiles: {hex: url}); si no, textura generada
  const tiles = {}, TILE = 0.6;   // una baldosa ≈ 0,6 m de césped
  const texLoader = new THREE.TextureLoader();
  function turfMap(hex) {
    const url = (state.turfTiles || {})[hex];
    if (!url) { const t = turfTexture(hex); t.userData.own = true; return t; }
    if (!tiles[url]) {
      const t = tiles[url] = texLoader.load(url, () => renderer.render(scene, camera));
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    }
    return tiles[url];
  }
  function applyTurf() {
    for (const m of [mats.turf, mats.pad]) if (m.map) { if (m.map.userData.own || m.map.userData.clone) m.map.dispose(); }
    const t = turfMap(state.turf), photo = !t.userData.own;
    if (photo) {
      t.repeat.set(L / TILE, W / TILE);
      const p = t.clone(); p.userData.clone = true; p.needsUpdate = false; p.repeat.set(8 / TILE, 1.6 / TILE); mats.pad.map = p; mats.pad.color.set('#e9e9e9');
    } else { mats.pad.map = null; mats.pad.color.set(state.turf); }
    mats.turf.map = t; mats.turf.needsUpdate = true; mats.pad.needsUpdate = true;
  }
  // Bicolor (panorámicas): malla y su perfilería en un segundo color
  const meshCol = () => state.frame2 || state.frame;
  mats.frame2 = mats.frame.clone(); mats.frame2.color.set(meshCol()); mats.mesh.color.set(meshCol());
  const second = (fn) => { const k = mats.frame; mats.frame = mats.frame2; fn(); mats.frame = k; };
  // Materiales para los modelos de fabricación (CAD sin normales: sombreado plano, aristas nítidas)
  mats.cadFrame = mats.frame.clone(); mats.cadFrame.flatShading = true;
  mats.cadGlass = mats.glass.clone(); mats.cadGlass.flatShading = true; mats.cadGlass.opacity = 0.1;

  // Césped de juego
  applyTurf();
  const turf = new THREE.Mesh(new THREE.PlaneGeometry(L, W), mats.turf);
  turf.rotation.x = -Math.PI / 2;
  turf.receiveShadow = true;
  scene.add(turf);

  let court = new THREE.Group();
  scene.add(court);

  // ---------- Helpers de geometría ----------
  function box(g, w, h, d, x, y, z, m = mats.frame) {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; g.add(o); return o;
  }
  // Panel vertical a lo largo de X (lado) o de Z (fondo)
  function panel(g, axis, a0, a1, fixed, y0, y1, m) {
    const len = a1 - a0, h = y1 - y0, c = (a0 + a1) / 2;
    const geo = new THREE.PlaneGeometry(len, h);
    const o = new THREE.Mesh(geo, m);
    if (axis === 'x') { o.position.set(c, (y0 + y1) / 2, fixed); }
    else { o.rotation.y = Math.PI / 2; o.position.set(fixed, (y0 + y1) / 2, c); }
    if (m === mats.mesh) { const t = m.map.clone(); t.needsUpdate = true; t.repeat.set(len / 0.2, h / 0.2); o.material = m.clone(); o.material.map = t; o.material.userData.isMesh = true; }
    g.add(o);
    if (m === mats.glass) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo), mats.glassEdge); e.position.copy(o.position); e.rotation.copy(o.rotation); g.add(e); }
    return o;
  }
  function post(g, x, z, h, s = 0.08) { return box(g, s, h, s, x, h / 2, z); }
  function railX(g, x0, x1, y, z, s = 0.06) { return box(g, x1 - x0, s, s, (x0 + x1) / 2, y, z); }
  function railZ(g, z0, z1, y, x, s = 0.06) { return box(g, s, s, z1 - z0, x, y, (z0 + z1) / 2); }

  // Recorre los 4 cuadrantes (signos de X y Z)
  const Q = [[1, 1], [1, -1], [-1, 1], [-1, -1]];

  // ---------- Elementos comunes ----------
  function common(g) { enclosure(g); netAndPads(g); }
  function enclosure(g) {
    // Cristales
    for (const sx of [1, -1]) panel(g, 'z', -HW, HW, sx * HL, 0, 3, mats.glass);           // fondos 10 × 3
    for (const [sx, sz] of Q) {
      const a = sx > 0 ? [HL - 2, HL] : [-HL, -HL + 2], b = sx > 0 ? [HL - 4, HL - 2] : [-HL + 2, -HL + 4];
      panel(g, 'x', a[0], a[1], sz * HW, 0, 3, mats.glass);                               // lateral 2 m × 3 m
      panel(g, 'x', b[0], b[1], sz * HW, 0, 2, mats.glass);                               // lateral 2 m × 2 m
      panel(g, 'x', a[0], a[1], sz * HW, 3, 4, mats.mesh);                                // malla sobre cristal 3 m
      panel(g, 'x', b[0], b[1], sz * HW, 2, 3, mats.mesh);                                // malla sobre cristal 2 m
    }
    for (const sx of [1, -1]) panel(g, 'z', -HW, HW, sx * HL, 3, 4, mats.mesh);            // malla superior fondos
    // Tramo central de malla con 2 accesos por lado (huecos en ±3…±4 m)
    for (const sz of [1, -1]) {
      for (const [a, b] of [[-6, -4], [-3, 3], [4, 6]]) panel(g, 'x', a, b, sz * HW, 0, 3, mats.mesh);
    }
  }
  function netAndPads(g) {
    // Zonas exteriores de acceso (césped fuera de pista)
    for (const sz of [1, -1]) {
      const p = new THREE.Mesh(new THREE.PlaneGeometry(8, 1.6), mats.pad);
      p.rotation.x = -Math.PI / 2; p.position.set(0, 0.005, sz * (HW + 0.8)); p.receiveShadow = true; g.add(p);
    }
    // Red y postes de red
    const net = new THREE.Mesh(new THREE.PlaneGeometry(W, 0.88), mats.net);
    net.rotation.y = Math.PI / 2; net.position.set(0, 0.44, 0); g.add(net);
    box(g, 0.02, 0.05, W, 0, 0.9, 0, new THREE.MeshStandardMaterial({ color: '#f2f2f2' }));
    for (const sz of [1, -1]) post(g, 0, sz * (HW - 0.06), 0.92, 0.07);
  }

  // Postes y barandillas del tramo de malla (comunes a los 3 modelos, cambia el grosor)
  function meshFrame(g, s) {
    second(() => { for (const sz of [1, -1]) {
      for (const x of [-6, -4, -3, 3, 4, 6]) post(g, x, sz * HW, 3, s);
      for (const x of [-2, 0, 2]) post(g, x, sz * HW, 3, s * 0.8);
      railX(g, -6, 6, 3, sz * HW, s * 0.7);
      railX(g, -6, 6, 1.0, sz * HW, s * 0.4);
    } });
  }

  // ---------- Modelo: Berilio Pro (postes cada 2 m, focos dobles en báculo recto) ----------
  function buildPro(g) {
    common(g); meshFrame(g, 0.09);
    for (const sx of [1, -1]) {
      for (let z = -HW; z <= HW + 0.01; z += 2) post(g, sx * HL, z, 4, 0.09);               // postes en fondo
      railZ(g, -HW, HW, 4, sx * HL, 0.07); railZ(g, -HW, HW, 3, sx * HL, 0.06);
      for (const sz of [1, -1]) {
        post(g, sx * (HL - 2), sz * HW, 4, 0.09); post(g, sx * (HL - 4), sz * HW, 3, 0.09);
        railX(g, Math.min(sx * HL, sx * (HL - 2)), Math.max(sx * HL, sx * (HL - 2)), 4, sz * HW, 0.07);
        railX(g, Math.min(sx * (HL - 2), sx * (HL - 4)), Math.max(sx * (HL - 2), sx * (HL - 4)), 3, sz * HW, 0.06);
      }
    }
    if (poles()) for (const [sx, sz] of Q) pickLight('pro')(g, sx * 5, sz * (HW + 0.15), sz);
  }
  function lightPro(g, x, z, sz) {
    post(g, x, z, 6.2, 0.1);
    for (const dx of [-0.25, 0.25]) {
      const head = box(g, 0.42, 0.3, 0.12, x + dx, 6.3, z - sz * 0.1);
      head.rotation.x = sz * 0.6;
      const lens = box(g, 0.34, 0.22, 0.02, x + dx, 6.27, z - sz * 0.17, mats.lamp); lens.rotation.x = sz * 0.6;
    }
  }

  // ---------- Modelo: Berilio Panoramic (cristal sin postes, viga perimetral, báculo acodado) ----------
  function buildPanoramic(g) {
    common(g); meshFrame(g, 0.09);
    for (const sx of [1, -1]) {
      railZ(g, -HW, HW, 3, sx * HL, 0.12); railZ(g, -HW, HW, 0.03, sx * HL, 0.06);          // viga 3 m + perfil inferior
      second(() => { railZ(g, -HW, HW, 4, sx * HL, 0.05);
      for (const z of [-HW, -HW / 2 - 0.5, 0, HW / 2 + 0.5, HW]) post(g, sx * HL, z, 1, 0.05).position.y = 3.5; }); // malla superior
      for (const sz of [1, -1]) {
        post(g, sx * HL, sz * HW, 4, 0.12);                                                    // pilar de esquina
        const x0 = Math.min(sx * HL, sx * (HL - 2)), x1 = Math.max(sx * HL, sx * (HL - 2));
        railX(g, x0, x1, 3, sz * HW, 0.12); second(() => { railX(g, x0, x1, 4, sz * HW, 0.05);
        post(g, sx * (HL - 2), sz * HW, 1, 0.05).position.y = 3.5; });
        railX(g, Math.min(sx * (HL - 2), sx * (HL - 4)), Math.max(sx * (HL - 2), sx * (HL - 4)), 3, sz * HW, 0.05);
        railX(g, Math.min(sx * HL, sx * (HL - 4)), Math.max(sx * HL, sx * (HL - 4)), 0.03, sz * HW, 0.06);
      }
    }
    if (poles()) for (const [sx, sz] of Q) pickLight('panoramic')(g, sx * 5, sz * (HW + 0.15), sz);
  }
  function lightCranked(g, x, z, sz) {
    const pts = [[0, 0, 0], [0, 3.6, 0], [0, 4.9, 1.0], [0, 6.2, 0.2]].map(p => new THREE.Vector3(x, p[1], z + sz * p[2]));
    tube(g, pts, 0.06, false);
    const head = box(g, 0.6, 0.06, 0.32, x, 6.25, z + sz * 0.1); head.rotation.x = -sz * 0.35;
    const lens = box(g, 0.52, 0.01, 0.26, x, 6.21, z + sz * 0.1, mats.lamp); lens.rotation.x = -sz * 0.35;
  }

  // ---------- Modelo: Berilio Full Panoramic (cristal sin postes, aletas aerodinámicas, báculo curvo con barra LED) ----------
  function buildFull(g) {
    common(g); meshFrame(g, 0.07);
    for (const sx of [1, -1]) {
      railZ(g, -HW, HW, 3, sx * HL, 0.07); second(() => { railZ(g, -HW, HW, 4, sx * HL, 0.045);
      for (const z of [-HW / 2 - 0.5, 0, HW / 2 + 0.5]) post(g, sx * HL, z, 1, 0.04).position.y = 3.5; });
      for (const sz of [1, -1]) {
        const x0 = Math.min(sx * HL, sx * (HL - 2)), x1 = Math.max(sx * HL, sx * (HL - 2));
        railX(g, x0, x1, 3, sz * HW, 0.07); second(() => railX(g, x0, x1, 4, sz * HW, 0.045));
        railX(g, Math.min(sx * (HL - 2), sx * (HL - 4)), Math.max(sx * (HL - 2), sx * (HL - 4)), 3, sz * HW, 0.045);
        fin(g, sx * HL, sz * HW, 3, 4, sx, sz);                                             // aleta de esquina con logo
        fin(g, sx * (HL - 2), sz * HW, 2, 4, sx, sz, true);                                   // aleta en el escalón
      }
    }
    if (poles()) for (const [sx, sz] of Q) pickLight('full')(g, sx * 5, sz * (HW + 0.15), sz);
  }
  function fin(g, x, z, y0, y1, sx, sz, small = false) {
    const h = y1 - y0, w = small ? 0.22 : 0.3;
    const shape = new THREE.Shape();
    shape.moveTo(0, 0); shape.quadraticCurveTo(w * 1.2, h * 0.5, 0, h); shape.lineTo(-0.05, h); shape.quadraticCurveTo(w * 0.6, h * 0.5, -0.05, 0); shape.closePath();
    const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.08, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2 });
    const o = new THREE.Mesh(geo, mats.frame);
    o.position.set(x, y0, z); o.rotation.y = Math.atan2(-sz, sx) + Math.PI / 4; o.castShadow = true; g.add(o);
    if (!small) {
      const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.6), new THREE.MeshBasicMaterial({ map: logoTexture(), transparent: true }));
      tag.position.set(0.06, h / 2, 0.1); tag.rotation.z = Math.PI / 2; o.add(tag);
    }
  }
  function lightCurved(g, x, z, sz) {
    const pts = []; for (let i = 0; i <= 20; i++) { const t = i / 20; pts.push(new THREE.Vector3(x, t * 6.4, z + sz * (Math.sin(t * Math.PI) * 0.9 - t * 0.6))); }
    tube(g, pts, 0.055, true);
    const arm = box(g, 0.75, 0.07, 0.1, x, 6.4, z - sz * 0.6);           // brazo horizontal
    ledPair(g, x, 6.435, z - sz * 0.6, sz);
    return arm;
  }
  // ---------- Modelos de fabricación (GLB generado desde el CAD de GIMPADEL) ----------
  const cad = {};
  // La Berilio Panoramic usa el CAD de la Full Panoramic con 4 pilares en las esquinas
  const cadSrc = m => (m === 'panoramic' ? 'full' : m);
  function loadCad(name) {
    const model = cadSrc(name);
    const url = state.cad[model]; if (!url || cad[model]) return;
    cad[model] = 'loading';
    const fail = () => { cad[model] = 'error'; };
    const done = (gl) => { cad[model] = gl; if (cadSrc(state.model) === model) { rebuild(); renderer.render(scene, camera); } if (opts.onCad) opts.onCad(model); };
    const viaScript = () => new Promise((res, rej) => {               // file:// no permite fetch: copia en base64
      const s = document.createElement('script'); s.src = url + '.js';
      s.onload = () => { const b = atob(window.__gimpadelGLB[model]), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); res(a.buffer); };
      s.onerror = rej; document.head.appendChild(s);
    });
    (location.protocol === 'file:' ? viaScript() : fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).catch(viaScript))
      .then(buf => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parse(buf, '', done, fail)).catch(fail);
  }
  // Báculos: recto (Berilio Pro), curvo (Berilio Panoramic, plano FC.PT.C0.1000) y en Z (Full Panoramic, el del CAD).
  // El mástil arranca a 3 m sobre el pilar; el CAD trae su báculo propio (extras.baculo) y se sustituye si se elige otro.
  const BAC_DEF = { pro: 'recto', panoramic: 'curvo', full: 'z' };
  const bacType = () => (state.baculo && state.baculo !== 'auto' ? state.baculo : BAC_DEF[state.model]);
  function mast(g, type, x, z, sz) {                                  // devuelve la z del extremo superior
    const m = mats.cadFrame, y0 = 3.03, yT = 5.955;
    box(g, 0.046, 0.75, 0.096, x, 2.68, z, m);                           // casquillo de unión mástil-pilar
    let zT = z;
    if (type === 'recto') box(g, 0.05, yT - y0, 0.1, x, (y0 + yT) / 2, z, m);
    else {
      let pts;
      if (type === 'curvo') {                                           // arco 50 × 50, R int. 2326 mm, flecha ≈ 0,53 m hacia fuera
        const R = 2.351, h = (yT - y0) / 2, ym = (y0 + yT) / 2, sag = R - Math.sqrt(R * R - h * h);
        pts = []; for (let i = 0; i <= 16; i++) { const y = y0 + (yT - y0) * i / 16; pts.push(new THREE.Vector3(x, y, z + sz * (Math.sqrt(R * R - (y - ym) ** 2) - (R - sag)))); }
      } else {                                                          // en Z (medido en el CAD de la Full): sale 0,45 m hacia fuera a 4,24 m y vuelve al eje
        pts = [[y0, 0.04], [4.2, 0.44], [4.24, 0.45], [4.28, 0.44], [yT, 0]].map(([y, d]) => new THREE.Vector3(x, y, z + sz * d));
      }
      const o = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.05), 64, 0.032, 4), m);
      o.rotation.set(0, 0, 0); o.castShadow = true; g.add(o);
    }
    box(g, 0.14, 0.008, 0.14, x, yT + 0.004, zT, m);                    // placa de unión mástil-brazo
    box(g, 0.745, 0.04, 0.1, x, 5.984, zT, m);                           // brazo portaluminarias
    return zT;
  }
  // Pista individual (20 × 6) a partir del modelo de fabricación estándar, vértice a vértice:
  // |z| ≤ 3 queda igual (los 3 vidrios centrales de 2 m de cada fondo), lo que está en el lateral (|z| ≥ 4,6)
  // se desplaza 2 m hacia dentro sin deformarse y la franja intermedia (los vidrios extremos del fondo) desaparece.
  const zMap = (z, glass) => { const a = Math.abs(z), sg = Math.sign(z), lim = glass ? 5 : 4.6;   // el vidrio extremo (3–5 m) se colapsa entero
    return a <= 3 ? z : a < lim ? sg * 3 : z - sg * 2; };
  const narrowCache = new WeakMap();
  function narrow(geo, mat, glass) {   // geometría en coordenadas de mundo, ya estrechada
    let c = narrowCache.get(geo); if (c) return c;
    const p = geo.attributes.position, out = new Float32Array(p.count * 3), v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mat); out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = zMap(v.z, glass); }
    c = new THREE.BufferGeometry(); c.setAttribute('position', new THREE.BufferAttribute(out, 3)); if (geo.index) c.setIndex(geo.index);
    narrowCache.set(geo, c); return c;
  }
  // La iluminación perimetral va sobre la propia estructura: sin báculos ni focos
  function poles() { return state.lights && state.lightStyle !== 'perimetral'; }
  function perimeter(g) {
    if (!state.lights || state.lightStyle !== 'perimetral') return;
    // línea LED perimetral elevada (≈ 6 m) suspendida sobre la pista: sólo el rectángulo, sin soportes
    const y = 6.0, hs = new THREE.MeshStandardMaterial({ color: '#2a2d33', metalness: 0.6, roughness: 0.4 }), ox = HL + 0.15, oz = HW + 0.15;
    for (const sz of [1, -1]) { box(g, 2 * ox + 0.12, 0.08, 0.12, 0, y, sz * oz, hs); box(g, 2 * ox, 0.012, 0.07, 0, y - 0.046, sz * (oz - 0.01), mats.lamp); }
    for (const sx of [1, -1]) { box(g, 0.12, 0.08, 2 * oz, sx * ox, y, 0, hs); box(g, 0.07, 0.012, 2 * oz - 0.1, sx * (ox - 0.01), y - 0.046, 0, mats.lamp); }
  }
  function buildCad(g, gl) {
    netAndPads(g);
    const dW = (10 - W) / 2;
    const bt = bacType(), own = bt === (gl.scene.userData.baculo || 'z');   // el CAD de la Pro trae el recto; el de la Full, el báculo en Z
    gl.scene.traverse(o => {
      if (!o.isMesh) return;
      const n = o.name + ' ' + (o.parent ? o.parent.name : '');
      const isGlass = /glass/.test(n), isLight = /light/.test(n);
      if (isLight && (!poles() || !own)) return;
      o.updateWorldMatrix(true, false);
      const gm = dW ? narrow(o.geometry, o.matrixWorld, isGlass) : o.geometry; gm.userData.keep = true;
      const m = new THREE.Mesh(gm, isGlass ? mats.cadGlass : mats.cadFrame);
      if (!dW) m.matrix.copy(o.matrixWorld); m.matrixAutoUpdate = false;   // escala de la cuantización meshopt
      m.castShadow = !isGlass; m.receiveShadow = true; g.add(m);
    });
    for (const p of gl.scene.userData.panels || []) {               // mallas electrosoldadas 50 × 50 mm como paneles con textura
      const d = p.max.map((v, i) => v - p.min[i]), c = p.max.map((v, i) => (v + p.min[i]) / 2);
      if (dW) { const z0 = zMap(p.min[2]), z1 = zMap(p.max[2]); d[2] = Math.abs(z1 - z0); c[2] = (z0 + z1) / 2; if (d[2] < 0.05 && d[0] < 0.05) continue; }
      const alongZ = d[0] < d[2], len = alongZ ? d[2] : d[0];
      const o = new THREE.Mesh(new THREE.PlaneGeometry(len, d[1]), mats.mesh.clone());
      const t = mats.mesh.map.clone(); t.needsUpdate = true; t.repeat.set(len / 0.1, d[1] / 0.1);
      o.material.map = t; o.material.userData.isMesh = true;
      if (alongZ) o.rotation.y = Math.PI / 2;
      o.position.set(c[0], c[1], c[2]); g.add(o);
    }
    const L = gl.scene.userData.lights || { x: 6.02, z: 5.07 };       // eje de los báculos de cada modelo
    if (poles()) for (const [sx, sz] of Q) {                    // luminarias sobre el brazo de cada báculo
      const x = sx * L.x, z0 = sz * (L.z - dW), z = own ? z0 : mast(g, bt, x, z0, sz);
      if (state.lightStyle === 'proyector') {
        for (const dx of W < 10 ? [0] : [-0.28, 0.28]) {          // 2 proyectores por báculo (8 ud); 1 en individual (4 ud)
          const h = box(g, 0.5, 0.07, 0.3, x + dx, 5.86, z - sz * 0.05); h.rotation.x = sz * 0.45;
          const l = box(g, 0.44, 0.01, 0.24, x + dx, 5.82, z - sz * 0.05, mats.lamp); l.rotation.x = sz * 0.45;
        }
      } else if (W < 10) ledLinear(g, x, 6.004 + 0.012 + LIN.H / 2 + 0.03, z, sz, 8, false);
      else ledPair(g, x, 6.004, z, sz);
    }
    if (state.model === 'panoramic') for (const [sx, sz] of Q) {       // pilares de esquina de 0 a 3 m, bajo el montante de la malla
      const p = box(g, 0.08, 3.0, 0.08, sx * 10.001, 1.5, sz * (5.011 - dW), mats.cadFrame); p.castShadow = true;
    }
  }
  // Luminaria lineal LED 240 W asimétrica (3 módulos, driver encima, lira de montaje), paralela al lateral
  // e inclinada hacia la pista dentro del rango 0–10° de la ficha técnica.
  const LIN = { L: 1.15, W: 0.13, H: 0.05 };
  let linTex = null;
  function linearTexture() {
    if (linTex) return linTex;
    const c = document.createElement('canvas'); c.width = 1024; c.height = 116; const x = c.getContext('2d');
    x.fillStyle = '#0d0d0d'; x.fillRect(0, 0, c.width, c.height);
    const mw = (c.width - 4 * 10) / 3;
    for (let m = 0; m < 3; m++) {
      const x0 = 10 + m * (mw + 10);
      x.fillStyle = '#1c2024'; x.fillRect(x0, 8, mw, c.height - 16);
      x.fillStyle = '#9aa3ab'; x.fillRect(x0 + mw / 2 - 14, 10, 28, c.height - 20);             // reflector central del módulo
      for (const half of [0, 1]) {
        const hx = x0 + 8 + half * (mw / 2 + 10), hw = mw / 2 - 26;
        for (let i = 0; i < 12; i++) for (let j = 0; j < 7; j++) {
          const cx = hx + 6 + i * (hw - 12) / 11, cy = 18 + j * (c.height - 36) / 6;
          const gr = x.createRadialGradient(cx, cy, 0, cx, cy, 5); gr.addColorStop(0, '#ffffff'); gr.addColorStop(1, 'rgba(235,242,255,0.15)');
          x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, 4.6, 0, Math.PI * 2); x.fill();
        }
      }
    }
    linTex = new THREE.CanvasTexture(c); linTex.colorSpace = THREE.SRGBColorSpace; linTex.anisotropy = 8; return linTex;
  }
  let glowTex = null;
  function glowTexture() {
    if (glowTex) return glowTex;
    const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d');
    const gr = x.createRadialGradient(128, 32, 4, 128, 32, 120); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.35, 'rgba(235,244,255,0.35)'); gr.addColorStop(1, 'rgba(235,244,255,0)');
    x.setTransform(1, 0, 0, 0.27, 0, 23); x.fillStyle = gr; x.fillRect(0, -100, 256, 300);
    glowTex = new THREE.CanvasTexture(c); return glowTex;
  }
  const black = new THREE.MeshStandardMaterial({ color: '#141414', metalness: 0.4, roughness: 0.5 });
  function ledLinear(g, x, y, z, sz, tiltDeg = 8, lira = true) {
    const f = new THREE.Group(); f.position.set(x, y, z); f.rotation.x = sz * THREE.MathUtils.degToRad(tiltDeg); g.add(f);
    const add = (geo, m, px, py, pz) => { const o = new THREE.Mesh(geo, m); o.position.set(px, py, pz); o.castShadow = true; f.add(o); return o; };
    add(new THREE.BoxGeometry(LIN.L, LIN.H, LIN.W), black, 0, 0, 0);                                    // carcasa / disipador
    const face = add(new THREE.PlaneGeometry(LIN.L - 0.02, LIN.W - 0.012),
      new THREE.MeshStandardMaterial({ map: linearTexture(), emissive: '#ffffff', emissiveMap: linearTexture(), emissiveIntensity: state.lights ? 1.6 : 0, roughness: 0.3 }), 0, -LIN.H / 2 - 0.001, 0);
    face.rotation.x = Math.PI / 2;
    add(new THREE.BoxGeometry(0.34, 0.075, 0.1), black, 0.02, LIN.H / 2 + 0.04, 0);                     // caja del driver
    add(new THREE.CylinderGeometry(0.018, 0.018, 0.012, 16), new THREE.MeshStandardMaterial({ color: '#b8bec4', metalness: 0.8, roughness: 0.3 }), 0.2, LIN.H / 2 + 0.05, 0).rotation.x = Math.PI / 2;
    if (lira) { for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.012, 0.16, 0.06), black, s * 0.23, LIN.H / 2 + 0.07, 0);   // lira de montaje
      add(new THREE.BoxGeometry(0.47, 0.012, 0.06), black, 0, LIN.H / 2 + 0.15, 0); }
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(LIN.L * 2.2, LIN.W * 4.5), new THREE.MeshBasicMaterial({ map: glowTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55 }));
    glow.rotation.x = Math.PI / 2; glow.position.y = -LIN.H / 2 - 0.004; f.add(glow);
    return f;
  }
  // Dos luminarias por báculo, en línea a lo largo del lateral y apoyadas sobre la cara superior del brazo
  function ledPair(g, x, yTop, z, sz) {
    const off = LIN.L / 2 + 0.012, y = yTop + 0.012 + LIN.H / 2 + 0.03;
    for (const s of [-1, 1]) {
      ledLinear(g, x + s * off, y, z, sz, 8, false);
      for (const bx of [0.12, 0.33]) {                                   // soportes atornillados al brazo
        box(g, 0.05, 0.008, 0.17, x + s * bx, yTop + 0.004, z, black);
        for (const t of [-1, 1]) box(g, 0.05, 0.075, 0.008, x + s * bx, yTop + 0.04, z + t * 0.082, black);
      }
    }
  }
  function pickLight(model) {
    if (state.lightStyle === 'lineal' || state.lightStyle === 'perimetral') return lightCurved;
    if (state.lightStyle === 'proyector') return model === 'pro' ? lightPro : lightCranked;
    return { pro: lightPro, panoramic: lightCranked, full: lightCurved }[model];
  }
  // Protección de la red con el logo GIMPADEL (y «TU LOGO» si el cliente añade su logo en la red)
  let logoImg = null, clientImg = null, clientSrc = null;
  function branding(g) {
    const tex = brandTexture();
    for (const sx of [1, -1]) {   // una cara a cada lado de la red, para que el logo no se vea al revés
      const band = new THREE.Mesh(new THREE.PlaneGeometry(W, 0.22), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }));
      band.rotation.y = sx * Math.PI / 2; band.position.set(sx * 0.012, 0.78, 0); g.add(band);
    }
  }
  function brandTexture() {
    const c = document.createElement('canvas'); c.width = 3750; c.height = 82; const x = c.getContext('2d');
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    const slots = [375, 1125, 1875, 2625, 3375];
    const draw = () => {
      x.fillStyle = '#0c0d10'; x.fillRect(0, 0, c.width, c.height);
      slots.forEach((cx, i) => {
        if (i % 2 === 1 && clientImg && clientImg.complete && clientImg.naturalWidth) {   // logo del cliente sobre placa blanca
          const bw = 420, bh = 70, r = 12, bx = cx - bw / 2, by = 6;
          x.fillStyle = '#ffffff'; x.beginPath(); x.roundRect ? x.roundRect(bx, by, bw, bh, r) : x.rect(bx, by, bw, bh); x.fill();
          const k = Math.min((bw - 30) / clientImg.naturalWidth, (bh - 12) / clientImg.naturalHeight), w = clientImg.naturalWidth * k, h = clientImg.naturalHeight * k;
          x.drawImage(clientImg, cx - w / 2, by + (bh - h) / 2, w, h);
        } else if (state.branding && i % 2 === 1) {
          x.fillStyle = '#ffffff'; x.font = 'bold 46px Montserrat, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('TU LOGO', cx, 43);
        } else if (logoImg && logoImg.complete && logoImg.naturalWidth) {
          const h = 62, w = h * (logoImg.naturalWidth / logoImg.naturalHeight); x.drawImage(logoImg, cx - w / 2, 10, w, h);
        } else {
          x.fillStyle = '#ffffff'; x.font = 'bold 46px Montserrat, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('GIMPADEL', cx, 43);
        }
      });
      t.needsUpdate = true;
    };
    if (state.clientLogo !== clientSrc) { clientSrc = state.clientLogo; clientImg = null; if (clientSrc) { clientImg = new Image(); clientImg.src = clientSrc; } }
    if (clientImg && !clientImg.complete) clientImg.addEventListener('load', () => { draw(); renderer.render(scene, camera); }, { once: true });
    draw();
    if (state.logo && !(logoImg && logoImg.complete)) {
      if (!logoImg) { logoImg = new Image(); logoImg.src = state.logo; }
      logoImg.addEventListener('load', draw, { once: true });
    }
    return t;
  }
  function tube(g, pts, r, smooth) {
    const curve = smooth ? new THREE.CatmullRomCurve3(pts) : new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.05);
    const o = new THREE.Mesh(new THREE.TubeGeometry(curve, 48, r, 10), mats.frame); o.castShadow = true; g.add(o); return o;
  }

  // ---------- Texturas generadas ----------
  function meshTexture() {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
    x.strokeStyle = '#fff'; x.lineWidth = 8; x.strokeRect(0, 0, 64, 64);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
  }
  function netTexture() {
    const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d');
    x.strokeStyle = '#fff'; x.lineWidth = 2; x.strokeRect(0, 0, 32, 32);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(100, 9); return t;
  }
  function concreteTexture() {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
    x.fillStyle = '#d6d3cd'; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 5000; i++) { const v = 170 + Math.random() * 70 | 0; x.fillStyle = `rgba(${v},${v - 3},${v - 8},0.35)`; x.fillRect(Math.random() * 256, Math.random() * 256, 1.5, 1.5); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(8, 5); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  function courtLines(g) {   // líneas de saque y central (5 cm), sobre cualquier césped
    const m = new THREE.MeshStandardMaterial({ color: '#f4f4f4', roughness: 0.9 });
    const add = (w, d, x, z) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.position.set(x, 0.004, z); o.receiveShadow = true; g.add(o); };
    for (const d of [-6.95, 6.95]) add(0.05, W, d, 0);
    add(13.9, 0.05, 0, 0);
    if (state.turfZone) {                                           // césped bitono: zona de saque (detrás de la línea de saque) en el tono claro
      const zm = new THREE.MeshStandardMaterial({ map: turfTexture(state.turfZone), roughness: 1, envMapIntensity: 0.25 }), d = L / 2 - 6.95;
      for (const sx of [1, -1]) { const z = new THREE.Mesh(new THREE.PlaneGeometry(d, W), zm); z.rotation.x = -Math.PI / 2; z.position.set(sx * (6.95 + d / 2), 0.002, 0); z.receiveShadow = true; g.add(z); }
    }
  }
  function turfTexture(color) {
    const k = 60, c = document.createElement('canvas'); c.width = L * k; c.height = W * k; const x = c.getContext('2d');
    x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);
    // grano del césped
    for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(0,0,0,${Math.random() * 0.05})`; x.fillRect(Math.random() * c.width, Math.random() * c.height, 2, 2); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  }
  // ---------- Equipamiento opcional: bancos y protecciones de entrada ----------
  let padMat = null, padCap = null, benchLogo = null;
  function extras(g) {
    const e = state.model === 'pro' ? 0.86 : 0.96;                   // borde del acceso central (junto a la red) en los planos
    if (state.protections) {                                        // forro acolchado azul marino con el logo repetido (como en obra)
      if (!padMat) {                                                // diseño GIMPADEL: fondo negro y un logo blanco en vertical por baldosa
        const c = document.createElement('canvas'); c.width = 256; c.height = 1024; const x = c.getContext('2d');   // baldosa 1:4
        const paint = (img) => {
          x.fillStyle = '#1b1b1c'; x.fillRect(0, 0, 256, 1024);
          x.save(); x.translate(128, 512); x.rotate(-Math.PI / 2);
          if (img) { let w = 860, h = w * img.height / img.width; if (h > 170) { h = 170; w = h * img.width / img.height; } x.drawImage(img, -w / 2, -h / 2, w, h); }   // proporción original del logo
          else { x.fillStyle = '#fff'; x.font = 'bold 120px Inter, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('GIMPADEL', 0, 0); }
          x.restore();
        };
        paint(null);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
        if (state.logo) { const im = new Image(); im.onload = () => { paint(im); t.needsUpdate = true; renderer.render(scene, camera); }; im.src = state.logo; }
        padMat = new THREE.MeshStandardMaterial({ map: t, roughness: 0.5, metalness: 0, envMapIntensity: 0.6 });
        padCap = new THREE.MeshStandardMaterial({ color: '#1b1b1c', roughness: 0.6 });
      }
      // Forro de sección redondeada (rectángulo con esquinas muy redondas), barrido a lo largo de su eje Y.
      // UV por longitud de arco: cada baldosa conserva su proporción 1:4, así el logo no se deforma; un logo en cada cara.
      const padGeo = (w, d, h, r, seg = 6) => {
        const pts = [], hw = w / 2 - r, hd = d / 2 - r;
        for (const [cx, cz, a0] of [[hw, hd, 0], [-hw, hd, Math.PI / 2], [-hw, -hd, Math.PI], [hw, -hd, 1.5 * Math.PI]])
          for (let k = 0; k <= seg; k++) { const a = a0 + k / seg * Math.PI / 2; pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]); }
        // empieza en el centro de la cara +x para que los logos queden centrados en las caras ±z
        pts.unshift([w / 2, 0]); pts.push([w / 2, 0]);
        const len = [0]; for (let k = 1; k < pts.length; k++) len.push(len[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
        const P = len[len.length - 1], tw = P / 2, th = tw * 4;
        const pos = [], uv = [], idx = [], n = pts.length;
        for (const y of [-h / 2, h / 2]) for (let k = 0; k < n; k++) { pos.push(pts[k][0], y, pts[k][1]); uv.push(len[k] / tw, (y + h / 2) / th); }
        for (let k = 0; k < n - 1; k++) idx.push(k, k + 1, k + n, k + 1, k + n + 1, k + n);
        const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
        const capG = new THREE.ShapeGeometry(new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b))));
        return [geo, capG];
      };
      const H = state.model === 'pro' ? 2.02 : 2.19, T = 0.11, D = 0.11, R = 0.045;   // altura libre del acceso medida en el CAD de cada modelo
      const pad = (len, px, py, pz, rotZ) => {
        const grp = new THREE.Group(); grp.position.set(px, py, pz); if (rotZ) grp.rotation.z = rotZ;
        const [geo, capG] = padGeo(T, D, len, R);
        const o = new THREE.Mesh(geo, padMat); o.castShadow = true; o.receiveShadow = true; grp.add(o);
        for (const sy of [1, -1]) { const cp = new THREE.Mesh(capG, padCap); cp.rotation.x = sy * Math.PI / 2; cp.position.y = sy * len / 2; grp.add(cp); }
        g.add(grp); return grp;
      };
      for (const sz of [1, -1]) {
        for (const sx of [1, -1]) pad(H, sx * e, H / 2, sz * HW);              // postes del acceso
        pad(2 * e - T, 0, H - D / 2, sz * HW, -sz * Math.PI / 2);                     // dintel entre los postes
        const nr = 0.075, nh = 1.0, circ = 2 * Math.PI * nr, tw = circ / 2;     // poste de red redondo, más fino
        const ng = new THREE.CylinderGeometry(nr, nr, nh, 32, 1, true), nu = ng.attributes.uv;
        for (let k = 0; k < nu.count; k++) nu.setXY(k, nu.getX(k) * 2 + 0.5, nu.getY(k) * nh / (tw * 4));
        const np = new THREE.Mesh(ng, padMat); np.position.set(0, nh / 2, sz * (HW - 0.06)); np.castShadow = true; g.add(np);
        const cap = new THREE.Mesh(new THREE.SphereGeometry(nr, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), padCap); cap.position.set(0, nh, sz * (HW - 0.06)); g.add(cap);
      }
    }
    if (state.benches) for (const sz of [1, -1]) for (const sx of [1, -1]) bench(g, sx * 2.9, sz * (HW + 0.85), sz);
  }
  function bench(g, x, z, sz) {                                       // banco de chapa: laterales trapezoidales, 4 lamas y travesaño
    const b = new THREE.Group(); b.position.set(x, 0, z); if (sz < 0) b.rotation.y = Math.PI; g.add(b);
    const L2 = 0.8, H = 0.45;
    const sh = new THREE.Shape(); sh.moveTo(-0.27, 0); sh.lineTo(0.27, 0); sh.lineTo(0.2, H); sh.lineTo(-0.2, H); sh.closePath();
    const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: false });
    if (!benchLogo) benchLogo = new THREE.MeshBasicMaterial({ map: logoTexture(), transparent: true, depthWrite: false, toneMapped: false });
    for (const s of [1, -1]) {
      const o = new THREE.Mesh(sg, mats.frame); o.rotation.y = Math.PI / 2; o.position.set(s * L2 - (s > 0 ? 0 : -0.012), 0, 0);
      o.castShadow = true; o.receiveShadow = true; b.add(o);
      const lg = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.075), benchLogo);
      lg.rotation.y = s * Math.PI / 2; lg.position.set(s * (L2 + 0.004), 0.2, 0); b.add(lg);
    }
    for (let i = 0; i < 4; i++) box(b, 2 * L2, 0.025, 0.075, 0, H + 0.012, -0.15 + i * 0.1);
    box(b, 2 * L2, 0.02, 0.4, 0, H - 0.012, 0);
    box(b, 2 * L2, 0.07, 0.02, 0, 0.16, 0);
  }
  function logoTexture() {
    const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d');
    x.fillStyle = '#ffffff'; x.font = 'bold 40px Inter, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillText('GIMPADEL', 128, 34);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }

  // ---------- Modo noche: la pista con su iluminación encendida ----------
  // Intensidad proporcional a los lux medios del sistema (200 W ≈ 579 lx, 240 W ≈ 697 lx, 320 W ≈ 788 lx, perimetral ≈ 1000 lx)
  function nightLights(g) {
    if (!state.night || !state.lights) return;
    const lux = state.lux || 650, k = lux / 650;
    const per = state.lightStyle === 'perimetral';
    if (!per) for (const sz of [1, -1]) for (const x of [-6, 6]) {          // un foco de cálculo por báculo (8 luminarias estándar, 4 individual)
      const sp = new THREE.SpotLight('#fff4e2', 0, 0, 1.05, 0.75, 1.6);
      sp.intensity = (W < 10 ? 135 : 190) * k;
      sp.position.set(x, 6, sz * (HW + 0.1)); sp.target.position.set(x * 0.35, 0, -sz * HW * 0.35);
      g.add(sp); g.add(sp.target);
    }
    if (per) {                                                      // líneas LED perimetrales en lo alto de la estructura
      for (const sz of [1, -1]) for (const x of [-7, 0, 7]) {
        const sp = new THREE.SpotLight('#fff4e2', 0, 0, 1.2, 0.9, 1.6);
        sp.intensity = (W < 10 ? 90 : 125) * k;
        sp.position.set(x, 5.9, sz * (HW + 0.15)); sp.target.position.set(x, 0, -sz * HW * 0.35);
        g.add(sp); g.add(sp.target);
      }
      const a = new THREE.PointLight('#fff4e2', 40 * k, 0, 1.4); a.position.set(0, 5, 0); g.add(a);
    }
  }
  let nightG = new THREE.Group();
  function refreshNight() {                                          // encender/apagar sólo cambia luces y ambiente: la pista no se reconstruye
    scene.remove(nightG); nightG = new THREE.Group(); nightLights(nightG); scene.add(nightG); applyNight();
  }
  function applyNight() {
    const n = state.night;
    scene.background.set(n ? '#1a2230' : '#eef1f5'); scene.fog.color.set(n ? '#1a2230' : '#eef2f6');   // cielo nocturno azulado: la estructura se recorta contra él
    hemi.intensity = n ? 0.3 : 0.9; sun.intensity = n ? 0 : 2.6; sun.castShadow = !n;
    scene.environmentIntensity = n ? 0.45 : 1;
    ground.material.color.set(n ? '#22262b' : '#dfe3e6');
    mats.lamp.emissiveIntensity = n && state.lights ? 8 : 1.2;
    // De noche el acero lacado (sobre todo el negro) se funde con el fondo: le damos un brillo frío suave para que la estructura se siga viendo
    for (const m of [mats.frame, mats.cadFrame, mats.frame2, mats.mesh]) if (m && m.emissive) { m.emissive.set(n ? '#5a6880' : '#000000'); m.emissiveIntensity = n ? 0.28 : 0; }
    court.traverse(o => { const m = o.material; if (m && m.userData && m.userData.isMesh && m.emissive) { m.emissive.set(n ? '#5a6880' : '#000000'); m.emissiveIntensity = n ? 0.22 : 0; } });
    renderer.toneMappingExposure = n ? 1.05 : 0.95;
  }

  // ---------- API pública ----------
  function rebuild() {
    scene.remove(court);
    court.traverse(o => { if (o.geometry && !o.geometry.userData.keep) o.geometry.dispose(); });   // la geometría del CAD se reutiliza: no se libera
    court = new THREE.Group();
    const nw = state.size === 'individual' ? 6 : 10;
    if (nw !== W) {   // cambia el ancho: rehace césped de juego y su marcado
      W = nw; HW = W / 2; slab.scale.z = (W + 3.6) / 13.6;
      turf.geometry.dispose(); turf.geometry = new THREE.PlaneGeometry(L, W);
      applyTurf();
    }
    const c = cad[cadSrc(state.model)];   // modelo de fabricación (20 × 10; en individual se adapta con zMap)
    if (c && typeof c === 'object') buildCad(court, c);
    else { ({ pro: buildPro, panoramic: buildPanoramic, full: buildFull })[state.model](court); loadCad(state.model); }
    branding(court); courtLines(court); extras(court); perimeter(court); refreshNight();
    scene.add(court);
  }
  function set(patch) {
    const prev = { ...state }; Object.assign(state, patch);
    if (patch.frame || 'frame2' in patch) { mats.frame.color.set(state.frame); mats.cadFrame.color.set(state.frame); mats.frame2.color.set(meshCol()); court.traverse(o => { if (o.material && o.material.userData.isMesh) o.material.color.set(meshCol()); }); mats.mesh.color.set(meshCol()); }
    if (patch.turf && patch.turf !== prev.turf) applyTurf();
    if (patch.model !== undefined || patch.size !== undefined || patch.lights !== undefined || patch.lightStyle !== undefined || patch.baculo !== undefined || patch.branding !== undefined || patch.clientLogo !== undefined || patch.benches !== undefined || patch.protections !== undefined || patch.turfZone !== undefined) rebuild();
    else if (patch.night !== undefined || patch.lux !== undefined) refreshNight();
    renderer.render(scene, camera); // repinta aunque el visor esté fuera de pantalla
  }
  const views = {
    perspectiva: [[-19, 13, 21], [0, 1.2, 0]],
    frontal: [[-27, 4.5, 0], [0, 2, 0]],
    cenital: [[0, 30, 0.01], [0, 0, 0]],
    jugador: [[-8.5, 1.7, 2.5], [4, 1.4, -1]],
  };
  let tween = null;
  function view(name) {
    const [p, t] = views[name]; controls.autoRotate = false;
    tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: new THREE.Vector3(...p), t1: new THREE.Vector3(...t), k: 0 };
  }
  function snapshot(maxW = 1200, white = false) {
    const bg = scene.background.clone(), fc = scene.fog.color.clone(), gv = ground.visible;
    if (white) { scene.background.set('#ffffff'); scene.fog.color.set('#ffffff'); ground.visible = false; }   // PDF: pista sobre fondo blanco
    renderer.render(scene, camera);
    const src = renderer.domElement, s = Math.min(1, maxW / src.width);
    const c = document.createElement('canvas'); c.width = src.width * s; c.height = src.height * s;
    c.getContext('2d').drawImage(src, 0, 0, c.width, c.height);
    if (white) { scene.background.copy(bg); scene.fog.color.copy(fc); ground.visible = gv; renderer.render(scene, camera); }
    return c.toDataURL('image/jpeg', 0.82);
  }

  function resize() {
    const w = container.clientWidth, h = container.clientHeight || w * 0.62;
    renderer.setSize(w, h, false); renderer.domElement.style.width = '100%'; renderer.domElement.style.height = '100%';
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(container);
  resize();

  let visible = true;
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) renderer.render(scene, camera); }).observe(container);
  renderer.setAnimationLoop(() => {
    if (!visible) return;
    if (tween) {
      const now = performance.now(); tween.k = Math.min(1, tween.k + Math.min(0.25, (now - (tween.t || now - 16)) / 900)); tween.t = now;   // ~0,9 s, independiente de los fps
      const e = 1 - Math.pow(1 - tween.k, 3);
      camera.position.lerpVectors(tween.p0, tween.p1, e); controls.target.lerpVectors(tween.t0, tween.t1, e);
      if (tween.k >= 1) tween = null;
    }
    controls.update(); renderer.render(scene, camera);
  });

  rebuild();
  return { set, view, snapshot, get state() { return { ...state }; }, get cadLoaded() { return typeof cad[cadSrc(state.model)] === 'object'; } };
}
