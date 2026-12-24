import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, CylinderGeometry, SphereGeometry, LatheGeometry, Vector2, SplineCurve,
  MeshPhysicalMaterial, MeshStandardMaterial, CanvasTexture, RepeatWrapping, SRGBColorSpace, ACESFilmicToneMapping,
  PMREMGenerator, DirectionalLight, Timer,
} from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

function streifen() {
  const n = 1024, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d');
  const farben = [['#b30a10', 0.25], ['#f1ebdf', 0.25], ['#12307a', 0.25], ['#f1ebdf', 0.25]];
  for (let k = -1; k < 2; k++) {
    let x = k * n;
    for (const [f, b] of farben) {
      const w = b * n;
      g.fillStyle = f;
      g.beginPath();
      g.moveTo(x, 0); g.lineTo(x + w + 1, 0); g.lineTo(x + w + 1 + n, n); g.lineTo(x + n, n);
      g.fill();
      x += w;
    }
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 8;
  t.repeat.set(1, 1.15);
  return t;
}

export function starteSaeule(huelle, knopf) {
  let r;
  try { r = new WebGLRenderer({ alpha: true, antialias: true }); } catch { knopf.hidden = true; return; }
  r.toneMapping = ACESFilmicToneMapping;
  r.toneMappingExposure = 0.92;
  const szene = new Scene();
  const pm = new PMREMGenerator(r);
  szene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
  szene.environmentIntensity = 0.55;
  const licht = new DirectionalLight(0xfff1dc, 1.7);
  licht.position.set(3, 4, 5);
  szene.add(licht);
  const kam = new PerspectiveCamera(24, 1, 0.1, 50);

  const tex = streifen();
  const chrom = new MeshStandardMaterial({ color: 0xd9d4cc, metalness: 1, roughness: 0.16 });
  const g = new Group();
  g.add(new Mesh(new CylinderGeometry(0.54, 0.54, 2.7, 96, 1, true), new MeshStandardMaterial({ map: tex, roughness: 0.42, envMapIntensity: 0.7 })));
  g.add(new Mesh(new CylinderGeometry(0.575, 0.575, 2.72, 96, 1, true), new MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.1, roughness: 0.02, metalness: 0, clearcoat: 1, envMapIntensity: 2.4, depthWrite: false })));
  const profil = [[0, 0.62], [0.2, 0.62], [0.3, 0.55], [0.42, 0.46], [0.46, 0.36], [0.6, 0.34], [0.68, 0.24], [0.68, 0.1], [0.63, 0.06], [0.63, -0.02], [0.58, -0.06], [0, -0.06]].map(([x, y]) => new Vector2(x, y)).reverse();
  const rund = new SplineCurve(profil).getPoints(90).map((p) => new Vector2(Math.max(0, p.x), p.y));
  const kappe = new LatheGeometry(rund, 128);
  const oben = new Mesh(kappe, chrom), unten = new Mesh(kappe, chrom);
  oben.position.y = 1.38;
  unten.position.y = -1.38;
  unten.rotation.x = Math.PI;
  const kugel = new Mesh(new SphereGeometry(0.33, 64, 48), new MeshPhysicalMaterial({ color: 0xf4eee2, roughness: 0.12, clearcoat: 1 }));
  kugel.position.y = 2.27;
  const knauf = new Mesh(new SphereGeometry(0.15, 48, 32), chrom);
  knauf.position.y = -2.1;
  g.add(oben, unten, kugel, knauf);
  szene.add(g);
  g.position.y = -0.18;

  const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let laeuft = !ruhig, da = false, ziehen = null, neigX = 0.1, neigZ = -0.12, soll = { x: 0.1, z: -0.12 };
  const uhr = new Timer();

  function groesse() {
    const w = huelle.clientWidth, h = huelle.clientHeight;
    if (!w || !h) return;
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    r.setSize(w, h, false);
    kam.aspect = w / h;
    // Abstand so wählen, dass die Säule in Höhe und Breite passt
    const t = Math.tan((kam.fov * Math.PI) / 360);
    kam.position.set(0, 0, Math.max(2.62 / t, 1.0 / (t * kam.aspect)));
    kam.updateProjectionMatrix();
    zeichne();
  }
  function zeichne() {
    g.rotation.x = neigX;
    g.rotation.z = neigZ;
    r.render(szene, kam);
  }
  function takt() {
    uhr.update();
    const dt = Math.min(uhr.getDelta(), 0.05);
    if (laeuft) tex.offset.y -= dt * 0.16;
    neigX += (soll.x - neigX) * Math.min(1, dt * 8);
    neigZ += (soll.z - neigZ) * Math.min(1, dt * 8);
    zeichne();
  }
  const schalte = () => {
    r.setAnimationLoop(da && (laeuft || ziehen) ? takt : null);
    knopf.textContent = laeuft ? 'Säule anhalten' : 'Säule drehen';
  };

  huelle.addEventListener('pointerdown', (e) => { ziehen = { x: e.clientX, y: e.clientY }; huelle.setPointerCapture(e.pointerId); schalte(); });
  huelle.addEventListener('pointermove', (e) => {
    if (!ziehen) return;
    tex.offset.x -= (e.clientX - ziehen.x) / 400;
    soll = { x: Math.max(-0.5, Math.min(0.6, soll.x + (e.clientY - ziehen.y) / 250)), z: Math.max(-0.45, Math.min(0.45, soll.z - (e.clientX - ziehen.x) / 500)) };
    ziehen = { x: e.clientX, y: e.clientY };
  });
  const los = () => { ziehen = null; soll = { x: 0.1, z: -0.12 }; if (!laeuft) { neigX = 0.1; neigZ = -0.12; zeichne(); } schalte(); };
  huelle.addEventListener('pointerup', los);
  huelle.addEventListener('pointercancel', los);
  knopf.addEventListener('click', () => { laeuft = !laeuft; schalte(); });
  new IntersectionObserver(([e]) => { da = e.isIntersecting; schalte(); }).observe(huelle);
  new ResizeObserver(groesse).observe(huelle);

  huelle.append(r.domElement);
  huelle.classList.add('hat-3d');
  groesse();
}
