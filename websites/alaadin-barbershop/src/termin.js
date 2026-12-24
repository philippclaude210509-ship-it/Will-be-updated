import { DATEN } from './daten.js';

const zwei = (n) => String(n).padStart(2, '0');
export const uhr = (m) => `${zwei(Math.floor(m / 60))}:${zwei(m % 60)}`;
export const tagId = (d) => `${d.getFullYear()}-${zwei(d.getMonth() + 1)}-${zwei(d.getDate())}`;
const plus = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);

// Gesetzliche Feiertage in Baden-Württemberg
export function feiertage(jahr) {
  const a = jahr % 19, b = Math.floor(jahr / 100), c = jahr % 100;
  const h = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
  const l = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - h - (c % 4)) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const s = h + l - 7 * m + 114;
  const ostern = new Date(jahr, Math.floor(s / 31) - 1, (s % 31) + 1);
  const fest = ['01-01', '01-06', '05-01', '10-03', '11-01', '12-25', '12-26'].map((t) => `${jahr}-${t}`);
  return new Set([...fest, ...[-2, 1, 39, 50, 60].map((n) => tagId(plus(ostern, n)))]);
}

export function oeffnung(d) {
  return feiertage(d.getFullYear()).has(tagId(d)) ? null : DATEN.zeiten[d.getDay()];
}

export const istUnklar = (d) => DATEN.unklar.includes(tagId(d).slice(5));

export function freieZeiten(d, minuten, jetzt) {
  if (istUnklar(d)) return [];
  const offen = oeffnung(d);
  if (!offen) return [];
  const heute = tagId(d) === tagId(jetzt);
  const frueh = heute ? jetzt.getHours() * 60 + jetzt.getMinutes() + DATEN.vorlaufMinuten : 0;
  const liste = [];
  for (let m = offen[0]; m + minuten <= offen[1]; m += 30) if (m >= frueh) liste.push(m);
  return liste;
}

export function offeneTage(minuten, jetzt) {
  const tage = [];
  for (let i = 0; i < DATEN.tageVoraus; i++) {
    const d = plus(jetzt, i);
    if (freieZeiten(d, minuten, jetzt).length) tage.push(d);
  }
  return tage;
}
