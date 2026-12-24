// 3D-Bühne: Wunderlampe, Rauch und die drei Werkzeuge, die beim Scrollen daraus aufsteigen.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, InstancedMesh, Matrix4, LatheGeometry, TubeGeometry, TorusGeometry, SphereGeometry, CylinderGeometry, BoxGeometry, ExtrudeGeometry,
  Shape, Vector2, Vector3, SplineCurve, CatmullRomCurve3, Color, MeshStandardMaterial, MeshPhysicalMaterial, MeshBasicMaterial, ShaderMaterial, BufferGeometry, BufferAttribute, Points,
  CanvasTexture, ACESFilmicToneMapping, PMREMGenerator, DirectionalLight, PointLight, BackSide, DoubleSide, Timer,
} from 'three';

const klemm = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const weich = (a, b, x) => { const t = klemm((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;

// Studio aus Lichtflächen, damit Messing und Stahl etwas zu spiegeln haben
function studio(r) {
  const s = new Scene();
  // Verlauf statt Schwarz: sonst spiegeln flache Klingen nur Dunkelheit
  s.add(new Mesh(new SphereGeometry(20, 48, 32), new ShaderMaterial({ side: BackSide,
    vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 d; void main(){
      float vorn = smoothstep(-0.2, 0.9, d.z), band = smoothstep(-0.55, 0.65, d.y + 0.55 * d.x);
      vec3 f = mix(vec3(0.03, 0.05, 0.05), vec3(0.95, 0.93, 0.88), band * (0.2 + 0.68 * vorn));
      f += vec3(1.3, 1.2, 1.0) * smoothstep(0.1, 0.0, abs(d.y + 0.55 * d.x - 0.12)) * vorn;
      gl_FragColor = vec4(f, 1.0); }` })));
  const flaeche = (farbe, kraft, w, h, x, y, z) => {
    const m = new Mesh(new BoxGeometry(w, h, 0.1), new MeshBasicMaterial({ color: new Color(farbe).multiplyScalar(kraft) }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  flaeche('#fff3dc', 9, 9, 2.2, 0, 11, 3);
  flaeche('#ffffff', 7, 1.6, 10, -10, 2, 6);
  flaeche('#ffd9a0', 6, 2.4, 9, 11, 1, 3);
  flaeche('#ff5c86', 4, 6, 1.4, 5, -7, 8);
  flaeche('#46d6c0', 3.4, 5, 5, -8, -3, -9);
  flaeche('#ffffff', 5, 7, 0.5, 2, 3, 12);
  const p = new PMREMGenerator(r);
  const t = p.fromScene(s, 0.012).texture;
  p.dispose();
  return t;
}

function schlauch(punkte, radius, n = 90, seiten = 32) {
  const k = new CatmullRomCurve3(punkte.map((p) => new Vector3(...p)));
  const g = new TubeGeometry(k, n, 1, seiten, false), a = g.attributes.position, c = new Vector3(), v = new Vector3();
  for (let i = 0; i <= n; i++) {
    k.getPointAt(i / n, c);
    for (let j = 0; j <= seiten; j++) {
      const q = i * (seiten + 1) + j;
      v.fromBufferAttribute(a, q).sub(c).multiplyScalar(radius(i / n)).add(c);
      a.setXYZ(q, v.x, v.y, v.z);
    }
  }
  return g;
}

function dreh(profil, seiten = 160, rillen = 0, von = 0, bis = 0) {
  const pts = new SplineCurve(profil.map(([x, y]) => new Vector2(x, y))).getPoints(110).map((p) => new Vector2(Math.max(0.0001, p.x), p.y));
  const g = new LatheGeometry(pts, seiten), a = g.attributes.position;
  if (rillen) {
    for (let i = 0; i < a.count; i++) {
      const x = a.getX(i), y = a.getY(i), z = a.getZ(i);
      const f = weich(von, von + 0.16, y) * (1 - weich(bis - 0.16, bis, y));
      const s = 1 + 0.05 * f * (Math.abs(Math.cos((Math.atan2(z, x) * rillen) / 2)) - 0.6);
      a.setXYZ(i, x * s, y, z * s);
    }
    g.computeVertexNormals();
    // Naht glätten
    const n = g.attributes.normal, m = pts.length;
    for (let j = 0; j < m; j++) { const b = seiten * m + j; const v = new Vector3().fromBufferAttribute(n, j).add(new Vector3().fromBufferAttribute(n, b)).normalize(); n.setXYZ(j, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z); }
  }
  return g;
}

const platte = (punkte, tiefe, fase = 0.02) => {
  const s = new Shape();
  punkte.forEach((p, i) => (i === 0 ? s.moveTo(...p) : p.length === 2 ? s.lineTo(...p) : s.quadraticCurveTo(...p)));
  const g = new ExtrudeGeometry(s, { depth: tiefe, bevelEnabled: true, bevelSize: fase, bevelThickness: fase, bevelSegments: 4, curveSegments: 40 });
  g.translate(0, 0, -tiefe / 2);
  return g;
};

function baueLampe(messing, kupfer) {
  const g = new Group();
  const koerper = new Mesh(dreh([[0, -0.98], [0.6, -0.98], [0.68, -0.93], [0.6, -0.86], [0.34, -0.76], [0.22, -0.66], [0.26, -0.58], [0.62, -0.47], [1.05, -0.24], [1.22, 0.02], [1.1, 0.25], [0.8, 0.4], [0.56, 0.46], [0.5, 0.52]], 240, 22, -0.5, 0.36), messing);
  koerper.scale.z = 0.86;
  const kragen = new Mesh(new TorusGeometry(0.53, 0.055, 24, 96), kupfer);
  kragen.rotation.x = Math.PI / 2; kragen.position.y = 0.5; kragen.scale.y = 0.9;
  const deckel = new Mesh(dreh([[0.5, 0.52], [0.47, 0.62], [0.33, 0.76], [0.15, 0.85], [0.08, 0.92], [0.07, 0.98], [0.15, 1.06], [0.16, 1.14], [0.08, 1.24], [0.02, 1.38], [0, 1.4]], 120), messing);
  const tuelle = new Mesh(schlauch([[0.35, -0.05, 0], [1.15, -0.1, 0], [1.72, 0.1, 0], [2.05, 0.5, 0], [2.42, 0.76, 0], [2.72, 0.82, 0]], (u) => 0.4 * (1 - u) ** 1.6 + 0.125 + 0.09 * weich(0.8, 1, u)), messing);
  const lippe = new Mesh(new TorusGeometry(0.215, 0.04, 20, 60), kupfer);
  lippe.position.set(2.72, 0.82, 0); lippe.rotation.y = Math.PI / 2; lippe.rotation.x = 0; lippe.rotation.z = 0;
  const loch = new Mesh(new SphereGeometry(0.2, 32, 16), new MeshBasicMaterial({ color: 0x140a04 }));
  loch.position.set(2.69, 0.82, 0); loch.scale.x = 0.15;
  const henkel = new Mesh(schlauch([[-0.98, 0.18, 0], [-1.5, 0.62, 0], [-2.05, 0.6, 0], [-2.2, 0.12, 0], [-1.85, -0.28, 0], [-1.4, -0.22, 0], [-1.05, -0.2, 0]], (u) => 0.085 + 0.05 * Math.sin(u * Math.PI), 120), messing);
  const daumen = new Mesh(schlauch([[-2.02, 0.62, 0], [-2.3, 0.9, 0], [-2.62, 0.86, 0], [-2.6, 0.62, 0], [-2.44, 0.64, 0]], (u) => 0.1 * (1 - u) + 0.03), messing);
  g.add(koerper, kragen, deckel, tuelle, lippe, loch, henkel, daumen);
  g.userData.spitze = new Vector3(2.76, 0.86, 0);
  return g;
}

function baueSchere(stahl, messing) {
  const g = new Group();
  const klinge = platte([[-0.13, -0.32], [-0.17, 0.25], [-0.12, 1.3, 0.05, 2.35], [0.12, 1.4, 0.13, 0.3], [0.12, -0.32]], 0.05, 0.022);
  const haelften = [1, -1].map((s) => {
    const h = new Group(), t = new Group();
    t.add(new Mesh(klinge, stahl));
    t.add(new Mesh(schlauch([[0, -0.2, 0], [0.02, -0.7, 0], [0.16, -1.15, 0], [0.33, -1.42, 0]], (u) => 0.12 - 0.04 * u, 50, 24), stahl));
    const ring = new Mesh(new TorusGeometry(0.36, 0.075, 28, 90), messing);
    ring.position.set(0.5, -1.74, 0); ring.scale.set(0.88, 1.12, 1);
    t.add(ring);
    if (s === 1) t.add(new Mesh(schlauch([[0.76, -2.0, 0], [0.98, -2.2, 0], [1.2, -2.18, 0]], (u) => 0.07 - 0.025 * u, 30, 20), messing));
    t.scale.x = s; h.add(t); h.position.z = s * 0.05; g.add(h);
    return h;
  });
  const schraube = new Mesh(dreh([[0, 0.1], [0.08, 0.1], [0.12, 0.05], [0.13, 0]], 48), messing);
  schraube.rotation.x = Math.PI / 2; schraube.position.z = 0.08; g.add(schraube);
  g.userData.bewege = (t) => { const w = 0.05 + 0.3 * (0.5 + 0.5 * Math.sin(t)); haelften[0].rotation.z = w; haelften[1].rotation.z = -w; };
  return g;
}

function baueTrimmer(stahl, messing, lack) {
  const g = new Group();
  const form = platte([[-0.42, -1.75], [-0.5, -0.4, -0.55, 0.7], [-0.56, 1.05, -0.46, 1.12], [0.46, 1.12], [0.56, 1.05, 0.55, 0.7], [0.5, -0.4, 0.42, -1.75], [0.36, -2.05, 0, -2.05], [-0.36, -2.05, -0.42, -1.75]], 0.42, 0.13);
  g.add(new Mesh(form, lack));
  const blende = new Mesh(platte([[-0.3, -1.5], [-0.36, -0.2, -0.38, 0.55], [0, 0.78, 0.38, 0.55], [0.36, -0.2, 0.3, -1.5], [0, -1.78, -0.3, -1.5]], 0.03, 0.02), messing);
  blende.position.z = 0.35; g.add(blende);
  const knopf = new Mesh(platte([[-0.1, -0.24], [-0.1, 0.24], [0, 0.34, 0.1, 0.24], [0.1, -0.24], [0, -0.34, -0.1, -0.24]], 0.07, 0.03), lack);
  knopf.position.set(0, -0.3, 0.42); g.add(knopf);
  const kopf = new Mesh(platte([[-0.5, 1.2], [-0.62, 1.55], [0.62, 1.55], [0.5, 1.2]], 0.24, 0.03), stahl); g.add(kopf);
  const n = 21, z = new InstancedMesh(new CylinderGeometry(0.008, 0.024, 0.24, 10), stahl, n * 2), z2 = new Matrix4();
  for (let i = 0; i < n; i++) for (const k of [0, 1]) z.setMatrixAt(i * 2 + k, z2.makeTranslation(-0.6 + (1.2 * i) / (n - 1), 1.68, k ? 0.1 : -0.02));
  g.add(z);
  g.userData.bewege = (t) => { z.position.x = Math.sin(t * 40) * 0.012; };
  return g;
}

function baueMesser(stahl, messing, griff) {
  const g = new Group(), blatt = new Group();
  blatt.add(new Mesh(platte([[-0.12, 0], [-0.13, 0.55], [-0.34, 0.72], [-0.36, 2.5], [-0.3, 2.66, -0.1, 2.66], [0.12, 2.66], [0.2, 2.6, 0.2, 2.45], [0.19, 0.7], [0.12, 0.5], [0.11, 0]], 0.03, 0.03), stahl));
  blatt.add(new Mesh(schlauch([[0, 0.05, 0], [0.02, -0.25, 0], [0.16, -0.52, 0], [0.34, -0.62, 0]], (u) => 0.1 - 0.06 * u, 40, 20), stahl));
  const schale = platte([[-0.15, 0.18], [-0.24, -1.2, -0.12, -2.3], [-0.06, -2.62, 0.16, -2.55], [0.34, -2.4, 0.2, -1.9], [0.1, -1, 0.15, 0.18], [0, 0.32, -0.15, 0.18]], 0.05, 0.035);
  for (const s of [1, -1]) { const m = new Mesh(schale, griff); m.position.z = s * 0.12; g.add(m); }
  for (const [x, y] of [[0, 0], [0.06, -2.2]]) { const n = new Mesh(new CylinderGeometry(0.065, 0.065, 0.42, 32), messing); n.rotation.x = Math.PI / 2; n.position.set(x, y, 0); g.add(n); }
  g.add(blatt);
  g.userData.bewege = (t, auf) => { blatt.rotation.z = mix(-Math.PI * 0.96, -0.62, auf); };
  return g;
}

function puff() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d');
  let s = 7; const z = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 46; i++) {
    const w = z() * 6.28, d = z() * 34, r = 12 + z() * 22, px = 64 + Math.cos(w) * d, py = 64 + Math.sin(w) * d;
    const g = x.createRadialGradient(px, py, 0, px, py, r);
    g.addColorStop(0, `rgba(255,255,255,${0.1 + z() * 0.12})`); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  }
  return new CanvasTexture(c);
}

function baueRauch(anzahl) {
  const g = new BufferGeometry(), a = new Float32Array(anzahl * 4);
  for (let i = 0; i < a.length; i++) a[i] = Math.random();
  g.setAttribute('position', new BufferAttribute(new Float32Array(anzahl * 3), 3));
  g.setAttribute('zufall', new BufferAttribute(a, 4));
  const m = new ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { t: { value: 0 }, start: { value: new Vector3() }, ziel: { value: new Vector3() }, weite: { value: 1 }, stoss: { value: 0 }, dichte: { value: 1 }, px: { value: 1 }, bild: { value: puff() }, a: { value: new Color() }, b: { value: new Color() } },
    vertexShader: `
      attribute vec4 zufall; uniform float t, weite, stoss, px; uniform vec3 start, ziel; varying float v, dreh, hell;
      void main() {
        float l = fract(zufall.x + t * (0.05 + 0.03 * zufall.y)); v = l; dreh = zufall.z * 6.28 + t * (zufall.w - 0.5) * 0.7; hell = zufall.w;
        vec3 knick = vec3(mix(start.x, ziel.x, 0.15) + 0.5 * weite, mix(start.y, ziel.y, 0.55), 0.0);
        vec3 p = mix(mix(start, knick, l), mix(knick, ziel, l), l);
        float r = (0.04 + 0.95 * pow(l, 1.25)) * weite * (1.0 + stoss * 0.9);
        float w = zufall.y * 6.28 + l * 5.0 + t * 0.35;
        p += vec3(cos(w) * r * (0.35 + zufall.z), sin(w * 1.3) * r * 0.4, sin(w) * r * 0.5);
        p.x += sin(l * 6.0 - t * 0.9) * 0.22 * l * weite;
        vec4 q = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q;
        gl_PointSize = px * weite * (0.22 + 1.9 * l) * (1.0 + 0.5 * stoss) / -q.z;
      }`,
    fragmentShader: `
      uniform sampler2D bild; uniform vec3 a, b; uniform float dichte, stoss; varying float v, dreh, hell;
      void main() {
        vec2 u = gl_PointCoord - 0.5; float c = cos(dreh), s = sin(dreh); u = vec2(c * u.x - s * u.y, s * u.x + c * u.y);
        if (dot(u, u) > 0.25) discard;
        float k = texture2D(bild, u + 0.5).a * smoothstep(0.25, 0.1, dot(u, u));
        float al = k * smoothstep(0.0, 0.06, v) * (1.0 - smoothstep(0.55, 1.0, v)) * dichte * (0.34 + 0.4 * stoss);
        vec3 f = mix(a, b, smoothstep(0.05, 0.75, v)) * (0.78 + 0.5 * hell);
        gl_FragColor = vec4(f, al);
        #include <colorspace_fragment>
      }`,
  });
  const p = new Points(g, m); p.frustumCulled = false; return p;
}

// farben: je Stufe [unten, oben] für den Rauch
const RAUCH = [['#ffb03b', '#e2386a'], ['#fff2cf', '#f2623f'], ['#ffc46b', '#7a1140'], ['#ffffff', '#3fb3a6']].map((p) => p.map((f) => new Color(f)));

export function starteBuehne(huelle, { ruhig = false } = {}) {
  let r;
  try { r = new WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'high-performance' }); } catch { return null; }
  r.toneMapping = ACESFilmicToneMapping; r.toneMappingExposure = 1.02;
  const szene = new Scene(), kam = new PerspectiveCamera(30, 1, 0.1, 60);
  szene.environment = studio(r);
  const licht = new DirectionalLight(0xfff0d8, 1.6); licht.position.set(-3, 5, 6); szene.add(licht);
  const glut = new PointLight(0xff7a3c, 0, 7, 1.6); szene.add(glut);
  const messing = new MeshStandardMaterial({ color: 0xeaa93f, metalness: 1, roughness: 0.2, side: DoubleSide });
  const kupfer = new MeshStandardMaterial({ color: 0xd9683a, metalness: 1, roughness: 0.24 });
  const stahl = new MeshStandardMaterial({ color: 0xdfe6e6, metalness: 1, roughness: 0.15 });
  const lack = new MeshPhysicalMaterial({ color: 0x0b3b38, metalness: 0.1, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.08 });
  const griff = new MeshPhysicalMaterial({ color: 0xc01f52, metalness: 0, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05 });
  const lampe = baueLampe(messing, kupfer);
  const dinge = [baueSchere(stahl, messing), baueTrimmer(stahl, messing, lack), baueMesser(stahl, messing, griff)];
  const klein = matchMedia('(max-width: 40rem)').matches;
  const rauch = baueRauch(klein ? 170 : 300);
  szene.add(lampe, rauch, ...dinge);

  let ziel = 0, p = 0, da = true, stoss = 0, reib = 0, hw = 1, hh = 1, zeit = ruhig ? 9 : 0;
  const maus = { x: 0, y: 0, sx: 0, sy: 0 }, uhr = new Timer(), v = new Vector3(), u = rauch.material.uniforms;

  function stelle(dt) {
    const hoch = hw < hh, e = weich(0.1, 0.25, p);
    const ls = hoch ? Math.min(hw * 0.345, hh * 0.21) : Math.min(0.98, hw * 0.2);
    const wackel = Math.sin(zeit * 38) * 0.05 * reib;
    lampe.position.set(mix(hoch ? -hw * 0.05 : -ls * 0.45, hoch ? -ls * 1.1 : -ls * 1.5, e), mix(hoch ? -hh * 0.2 : -hh * 0.45, -hh - ls * (hoch ? 1.5 : 0.75), e) + Math.sin(zeit * 1.1) * 0.05, 0);
    lampe.scale.setScalar(ls);
    lampe.rotation.set(0.16 + maus.sy * 0.12, -0.32 + maus.sx * 0.45 + p * 1.5 + wackel, wackel + 0.04 * Math.sin(zeit * 0.8));
    lampe.updateMatrixWorld();
    v.copy(lampe.userData.spitze).applyMatrix4(lampe.matrixWorld);
    u.start.value.copy(v);
    u.ziel.value.set(mix(hoch ? hw * 0.1 : -hw * 0.12, 0, e), mix(hh * (hoch ? 0.95 : 1.05), hh * 0.55, e), -0.6);
    u.weite.value = (hoch ? 0.62 : 1) * mix(1, 1.25, e) * hh / 3.2;
    u.stoss.value = stoss; u.t.value = zeit; u.dichte.value = mix(1, 0.46, e);
    glut.position.copy(v).add({ x: 0, y: 0.3, z: 0.7 }); glut.intensity = 5 + stoss * 40;
    let stufe = 0;
    dinge.forEach((d, i) => {
      const a = 0.16 + i * 0.27, l = (p - a) / 0.27;
      const rein = weich(0, 0.32, l), raus = i === 2 ? 0 : weich(0.8, 1.06, l);
      d.visible = l > 0 && raus < 1;
      if (l > 0.1) stufe = i + 1;
      if (!d.visible) return;
      const g = (hoch ? hw * 0.37 : hh * 0.35) * [1, 0.98, 0.86][i] * (0.15 + 0.85 * rein) * (1 - raus * 0.8);
      d.scale.setScalar(g);
      d.position.set(mix(v.x, 0, rein), mix(v.y, hh * (hoch ? 0.2 : [0.02, 0.06, 0.02][i]), rein) + raus * hh * 1.7 + Math.sin(zeit * 0.9 + i) * 0.06, 0.6);
      d.rotation.set(0.1 + maus.sy * 0.3, -0.5 + klemm(l, 0, 1.2) * 1.1 + maus.sx * 0.6 + (1 - rein) * 4, [-0.42, 0.34, 0.5][i] + (1 - rein) * 1.6);
      d.userData.bewege(zeit * 2.4 + l * 9, weich(0.15, 0.6, l));
    });
    const [ra, rb] = RAUCH[stufe], k = Math.min(1, dt * 5);
    u.a.value.lerp(ra, k); u.b.value.lerp(rb, k);
    return stufe;
  }
  u.a.value.copy(RAUCH[0][0]); u.b.value.copy(RAUCH[0][1]);

  // Schafft das Gerät keine 28 Bilder pro Sekunde, wird die Auflösung in zwei Schritten kleiner
  let schaerfe = 1, langsam = 0;
  let letzte = -1, beiStufe = () => {};
  function bild(dt) {
    const s = stelle(dt);
    if (s !== letzte) { letzte = s; beiStufe(s); }
    r.render(szene, kam);
  }
  function takt() {
    uhr.update();
    const roh = uhr.getDelta(), dt = Math.min(roh, 0.05);
    langsam = roh > 0.036 && roh < 1 ? langsam + 1 : Math.max(0, langsam - 2);
    if (langsam > 40 && schaerfe > 0.5) { schaerfe -= 0.25; langsam = 0; groesse(); }
    zeit += dt * (1 + stoss * 1.6);
    p += (ziel - p) * Math.min(1, dt * 7);
    stoss *= Math.exp(-dt * 1.1); reib *= Math.exp(-dt * 3.5);
    maus.sx += (maus.x - maus.sx) * Math.min(1, dt * 4); maus.sy += (maus.y - maus.sy) * Math.min(1, dt * 4);
    bild(dt);
  }
  function groesse() {
    const w = huelle.clientWidth, h = huelle.clientHeight;
    if (!w || !h) return;
    r.setPixelRatio(Math.min(devicePixelRatio, klein ? 1.75 : 2) * schaerfe); r.setSize(w, h, false);
    kam.aspect = w / h; kam.position.set(0, 0, 12); kam.updateProjectionMatrix();
    hh = 12 * Math.tan(Math.PI / 12); hw = hh * kam.aspect;
    u.px.value = (h * r.getPixelRatio()) / (2 * Math.tan(Math.PI / 12));
    bild(1);
  }
  const an = () => r.setAnimationLoop(da && !ruhig ? takt : null);
  new IntersectionObserver(([x]) => { da = x.isIntersecting; an(); }).observe(huelle);
  new ResizeObserver(groesse).observe(huelle);
  if (matchMedia('(hover: hover)').matches) addEventListener('pointermove', (x) => { maus.x = (x.clientX / innerWidth) * 2 - 1; maus.y = (x.clientY / innerHeight) * 2 - 1; }, { passive: true });
  huelle.append(r.domElement);
  groesse();
  return {
    setze(x) { ziel = x; if (ruhig) { p = x; bild(1); } },
    springe(x) { ziel = p = x; bild(1); },
    reibe(kraft = 1) { stoss = Math.min(1.4, stoss + kraft); reib = Math.min(1, reib + kraft); if (ruhig) bild(1); },
    halte(an_) { ruhig = an_; an(); },
    set beiStufe(f) { beiStufe = f; if (letzte >= 0) f(letzte); },
  };
}
