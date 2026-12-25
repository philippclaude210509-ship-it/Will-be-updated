// Eigene Schrift für den Namen: Strichstärke bleibt gleich, nur die Länge ändert sich, wie bei Haaren.
const S = 9, h = S / 2, R = 6, LUECKE = 3.5;
const breite = { A: 26, L: 21, D: 26, I: 9, N: 28, M: 38, U: 26, S: 25, T: 23, E: 20, V: 30, R: 26 };
const bogen = (x, y, richtung = 1) => `A${R} ${R} 0 0 ${richtung} ${x} ${y}`;

// Linie (l) und Fläche (f) eines Buchstabens in der Höhe H, Ursprung links oben
function form(c, H) {
  const w = breite[c], m = H / 2, u = H - h;
  switch (c) {
    case 'A': return { l: `M${h} ${H}V${h + R}${bogen(h + R, h)}H${w - h - R}${bogen(w - h, h + R)}V${H}M${h} ${H * 0.6}H${w - h}` };
    case 'L': return { l: `M${h} 0V${u}H${w}` };
    case 'D': return { l: `M${h} ${h}H${w - h - R}${bogen(w - h, h + R)}V${u - R}${bogen(w - h - R, u)}H${h}Z` };
    case 'I': return { l: `M${h} 0V${H}` };
    case 'N': return { l: `M${h} 0V${H}M${w - h} 0V${H}`, f: `M0 0H10.5L${w} ${H}H${w - 10.5}Z` };
    case 'M': { const d = H * 0.72; return { l: `M${h} 0V${H}M${w - h} 0V${H}`, f: `M0 0H10L19 ${d * 0.72}L28 0H38L23.5 ${d}H14.5Z` }; }
    case 'U': return { l: `M${h} 0V${u - R}${bogen(h + R, u, 0)}H${w - h - R}${bogen(w - h, u - R, 0)}V0` };
    case 'S': { const t = Math.max(0, m - 2 * R - h) * 0.4; return { l: `M${w - h} ${h + R + t}V${h + R}${bogen(w - h - R, h, 0)}H${h + R}${bogen(h, h + R, 0)}V${m - R}${bogen(h + R, m, 0)}H${w - h - R}${bogen(w - h, m + R)}V${u - R}${bogen(w - h - R, u)}H${h + R}${bogen(h, u - R)}V${u - R - t}` }; }
    case 'T': return { l: `M0 ${h}H${w}M${w / 2} 0V${H}` };
    case 'E': return { l: `M${w} ${h}H${h}V${u}H${w}M${h} ${m}H${w - 1.5}` };
    case 'V': return { f: `M0 0H8.4L15 ${H * 0.6}L21.6 0H30L19 ${H}H11Z` };
    case 'R': return { l: `M${h} ${H}V${h}H${w - h - R}${bogen(w - h, h + R)}V${m - R}${bogen(w - h - R, m)}H${h}M${w - h - R} ${m}${bogen(w - h, m + R)}V${H}` };
  }
  throw new Error(`Buchstabe fehlt: ${c}`);
}

export const rund = (d) => d.replace(/\d+\.\d+/g, (n) => String(Math.round(n * 100) / 100));
export function wort(name) {
  let x = 0;
  const zeichen = [...name.toUpperCase()].map((c) => { const z = { c, x, w: breite[c] }; x += breite[c] + LUECKE; return z; });
  return { zeichen, breite: x - LUECKE };
}
export const pfade = (c, H) => { const { l = '', f = '' } = form(c, H); return { l: rund(l), f: rund(f) }; };

// Fertiges SVG für den Bau der Seite. Ohne JavaScript bleibt genau dieses Bild stehen.
export function svg(name, H, klasse) {
  const w = wort(name);
  const teile = w.zeichen.map(({ c, x }) => { const p = pfade(c, H); return `<g transform="translate(${x})"><path class="l" d="${p.l}"/>${p.f ? `<path class="f" d="${p.f}"/>` : ''}</g>`; }).join('');
  return `<svg class="${klasse}" viewBox="0 0 ${w.breite} ${H}" data-name="${name}" data-h="${H}" aria-hidden="true" focusable="false">${teile}</svg>`;
}
