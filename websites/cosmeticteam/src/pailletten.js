// Wendepailletten: nach rechts streichen dreht sie um, nach links wieder zurück.
const STUFEN = 9;
const misch = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
const farbe = (liste, t) => { const x = t * (liste.length - 1), i = Math.min(liste.length - 2, Math.floor(x)); return misch(liste[i], liste[i + 1], x - i); };

function stempel(liste, d) {
  return Array.from({ length: STUFEN }, (_, i) => {
    const c = document.createElement('canvas'); c.width = c.height = d;
    const g = c.getContext('2d'), [r, gr, b] = farbe(liste, i / (STUFEN - 1)), v = g.createLinearGradient(0, 0, d, d);
    const hell = misch([r, gr, b], [255, 255, 255], 0.22), dunkel = misch([r, gr, b], [40, 10, 20], 0.16);
    v.addColorStop(0, `rgb(${hell})`); v.addColorStop(0.55, `rgb(${[r, gr, b]})`); v.addColorStop(1, `rgb(${dunkel})`);
    g.fillStyle = v; g.beginPath(); g.arc(d / 2, d / 2, d / 2 - 0.5, 0, 7); g.fill();
    return c;
  });
}

export function pailletten(flaeche, { vorn, hinten, licht = [0.6, 0.2], weich = null, ruhig = false }) {
  const g = flaeche.getContext('2d');
  let punkte = [], vornS, hintenS, b = 0, h = 0, schritt = 13, dpr = 1, laeuft = false, sichtbar = false, letzt = null, vorher = 0;
  let same = 7; const zufall = () => (same = (same * 16807) % 2147483647) / 2147483647;

  function baue() {
    const r = flaeche.getBoundingClientRect(); if (!r.width || (r.width === b && r.height === h)) return;
    b = r.width; h = r.height; same = 7; schritt = b < 500 ? 11 : 14; dpr = Math.min(devicePixelRatio || 1, 2);
    flaeche.width = b * dpr; flaeche.height = h * dpr;
    vornS = stempel(vorn, Math.ceil(schritt * 1.12 * dpr)); hintenS = stempel(hinten, Math.ceil(schritt * 1.12 * dpr));
    punkte = [];
    for (let z = 0, y = 0; y < h + schritt; z++, y += schritt * 0.87) for (let x = z % 2 ? schritt / 2 : 0; x < b + schritt; x += schritt) {
      const nah = Math.max(0, 1 - Math.hypot((x / b - licht[0]) * 1.1, (y / h - licht[1]) * 1.1) / 0.95), n = zufall();
      const ton = Math.min(1, Math.max(0, nah * 0.62 + (n - 0.5) * 0.5 + (n > 0.93 ? 0.5 : 0) + 0.12));
      let s = 1;
      if (weich === 'links') s = Math.min(1, Math.max(0, (x / b - 0.02) / 0.42 + (zufall() - 0.5) * 0.35));
      if (weich === 'oben') s = Math.min(1, Math.max(0, (y / h) / 0.32 + (zufall() - 0.5) * 0.35));
      if (s > 0.12) punkte.push({ x, y, t: Math.round(ton * (STUFEN - 1)), s, f: 0, z: 0, w: 0 });
    }
    male();
  }
  function male() {
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, b, h);
    for (const p of punkte) {
      const d = schritt * 1.06 * p.s, k = Math.max(0.08, Math.abs(Math.cos(p.f * Math.PI)));
      g.drawImage((p.f < 0.5 ? vornS : hintenS)[p.t], p.x - (d * k) / 2, p.y - d / 2, d * k, d);
    }
  }
  // Nach Zeit statt nach Bildern, damit es auf langsamen Geräten gleich lang dauert
  function takt(jetzt) {
    let rege = false; const n = vorher ? Math.min(8, (jetzt - vorher) / 16.7) : 1; vorher = jetzt;
    for (const p of punkte) {
      if (p.w > 0) { p.w -= n; rege = true; continue; }
      if (p.f !== p.z) { const s = 0.09 * n; p.f = Math.abs(p.z - p.f) <= s ? p.z : p.f + Math.sign(p.z - p.f) * s; rege = true; }
    }
    male();
    laeuft = rege && sichtbar; if (laeuft) requestAnimationFrame(takt);
  }
  const los = () => { if (!laeuft && sichtbar) { laeuft = true; vorher = 0; requestAnimationFrame(takt); } };

  function streiche(x, y, dx) {
    const rad = b < 500 ? 34 : 48, ziel = dx > 0 ? 1 : 0;
    for (const p of punkte) { const e = Math.hypot(p.x - x, p.y - y); if (e < rad && p.z !== ziel) { p.z = ziel; p.w = Math.round(e / 14); if (ruhig) { p.f = ziel; p.w = 0; } } }
    ruhig ? male() : los();
  }
  const feld = flaeche.parentElement;
  feld.addEventListener('pointermove', (e) => {
    const r = flaeche.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    if (letzt) { const dx = x - letzt[0], n = Math.max(1, Math.ceil(Math.hypot(dx, y - letzt[1]) / 24)); if (Math.abs(dx) > 0.5) for (let i = 1; i <= Math.min(n, 12); i++) streiche(letzt[0] + (dx * i) / n, letzt[1] + ((y - letzt[1]) * i) / n, dx); }
    letzt = [x, y];
  });
  feld.addEventListener('pointerleave', () => { letzt = null; });
  feld.addEventListener('pointerdown', () => { letzt = null; });

  new ResizeObserver(baue).observe(flaeche);
  let begruesst = false;
  new IntersectionObserver(([x]) => {
    sichtbar = x.isIntersecting; if (!sichtbar) return;
    baue();
    if (!begruesst && !ruhig) { begruesst = true; for (const p of punkte) { p.f = 1; p.z = 0; p.w = 14 + Math.round(((p.x / b) * 0.8 + (p.y / h) * 0.4) * 55); } }
    los();
  }, { threshold: 0.05 }).observe(flaeche);
  return { alle: (ziel) => { for (const p of punkte) { p.z = ziel; p.w = ruhig ? 0 : Math.round((p.x / b) * 30); if (ruhig) p.f = ziel; } ruhig ? male() : los(); } };
}
