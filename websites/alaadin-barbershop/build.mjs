import { readFileSync as lies, writeFileSync, readdirSync } from 'node:fs';
import { extname, basename } from 'node:path';
import { build } from 'esbuild';
import { DATEN } from './src/daten.js';
import { svg, wort } from './src/buchstaben.js';
import { uhr } from './src/termin.js';

process.chdir(import.meta.dirname);
const text = (p) => lies(p, 'utf8');
const b64 = (p) => lies(p).toString('base64');
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

const schrift = (name, gewicht, datei, breite = '') => `@font-face { font-family: "${name}"; font-weight: ${gewicht}; ${breite} font-display: swap; src: url(data:font/woff2;base64,${b64(`node_modules/@fontsource-variable/${datei}`)}) format("woff2"); }`;
// Der Hallmark-Vermerk muss ganz oben stehen, vor den Schriften
const [vermerk, regeln] = text('src/seite.css').split(/(?=^:root)/m);
const css = [
  vermerk.trim(),
  schrift('Anybody', '100 900', 'anybody/files/anybody-latin-standard-normal.woff2', 'font-stretch: 50% 150%;'),
  schrift('Public Sans', '100 900', 'public-sans/files/public-sans-latin-wght-normal.woff2'),
  regeln,
].join('\n');

const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'inline' })).outputFiles[0].text;

const zitat = ([t, von], klasse = '') => `<figure${klasse}><blockquote>„${esc(t)}“</blockquote><figcaption>${esc(von)}</figcaption></figure>`;
const hauptzitat = zitat(DATEN.bewertungen[0], ' class="bew__haupt"');
const bewertungen = DATEN.bewertungen.slice(1).map((b) => zitat(b)).join('');

// Öffnungszeiten als Balken zwischen der frühesten und der spätesten Uhrzeit
const offen = DATEN.zeiten.filter(Boolean), von = Math.min(...offen.map((z) => z[0])), bis = Math.max(...offen.map((z) => z[1]));
const prozent = (m) => `${(m / (bis - von) * 100).toFixed(1)}%`, kurz = (m) => uhr(m).replace(/^0/, '');
const woche = [1, 2, 3, 4, 5, 6, 0].map((t) => { const z = DATEN.zeiten[t]; return `<div class="woche__tag" data-tag="${t}"><div class="woche__bahn">${z ? `<div class="woche__zeit" style="--oben:${prozent(z[0] - von)};--unten:${prozent(bis - z[1])}"><span>${kurz(z[0])}</span><span>${kurz(z[1])}</span></div>` : '<div class="woche__zu">zu</div>'}</div><span class="woche__name">${['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa'][t]}</span></div>`; }).join('');

const typ = { '.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png', '.webp': 'webp' };
const eigene = readdirSync('fotos').filter((f) => typ[extname(f).toLowerCase()]);
const finde = (name) => eigene.find((f) => basename(f, extname(f)) === name);
const bild = (pfad, alt, extra = 'loading="lazy"') => `<img src="data:image/${typ[extname(pfad).toLowerCase()]};base64,${b64(pfad)}" alt="${esc(alt)}" ${extra}>`;

// Eigenes Foto des Ladens, sonst das Beispielfoto. Nur Beispielfotos brauchen den Bildnachweis.
const nachweis = [];
const foto = (name, extra) => {
  const f = finde(name), b = DATEN.beispielfotos[name];
  if (f) return bild(`fotos/${f}`, name === 'start' ? 'Alaadin Barbershop' : 'Im Alaadin Barbershop', extra);
  nachweis.push(b.seite);
  return bild(`src/beispielfotos/${name}.webp`, b.alt, extra);
};
const start = foto('start', 'fetchpriority="high"'), laden = foto('laden'), preisbild = foto('preise');
const bildnachweis = nachweis.length ? `<div><dt>Bilder</dt><dd data-credits>Beispielfotos, nicht aus dem Laden. ${nachweis.map((u, i) => `<a href="${u}">Foto ${i + 1}</a>`).join(', ')} von Nenad Stojkovic, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, verkleinert und zugeschnitten.</dd></div>` : '';

const laengstes = Math.max(...DATEN.team.map((t) => wort(t.name).breite));
const team = DATEN.team.map((t, i) => {
  const f = finde(`team-${t.id}`);
  return `
      <li class="person${i ? '' : ' ist-offen'}" style="--breite:${(wort(t.name).breite / laengstes).toFixed(4)}">
        <h3><button type="button" aria-expanded="${!i}" aria-controls="info-${t.id}"><span class="visually-hidden">${esc(t.name)}</span>${svg(t.name, i ? 38 : 110, 'wort')}</button></h3>
        <div class="person__info" id="info-${t.id}">${f ? `<div class="person__foto">${bild(`fotos/${f}`, t.name)}</div>` : ''}<figure><blockquote>„${esc(t.zitate[0][0])}“</blockquote><figcaption>${esc(t.zitate[0][1])}, bei Google</figcaption></figure><a class="btn btn--weiss" href="#termine" data-wer="${t.id}">Termin bei ${esc(t.name)}</a></div>
      </li>`;
}).join('');

const preise = DATEN.leistungen.map((l) => `
      <li><a href="#termine" data-leistung="${l.id}"><span class="preis__name">${esc(l.name)}</span><span class="preis__info">${esc(l.info)}, etwa ${l.minuten}&nbsp;Min.</span><span class="preis__euro">${l.preis}&nbsp;€</span></a></li>`).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), start, laden, preisbild, bildnachweis, team, preise, woche, hauptzitat, bewertungen, nameBreit: svg('Alaadin', 34, 'name name--breit'), nameSchmal: svg('Alaadin', 88, 'name name--schmal') };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log(`index.html fertig, ${eigene.length} eigene(s) Foto(s)`);
