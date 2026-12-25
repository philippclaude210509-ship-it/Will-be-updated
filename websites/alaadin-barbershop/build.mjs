import { readFileSync as lies, writeFileSync, readdirSync } from 'node:fs';
import { extname, basename } from 'node:path';
import { build } from 'esbuild';
import { DATEN } from './src/daten.js';

process.chdir(import.meta.dirname);
const text = (p) => lies(p, 'utf8');
const b64 = (p) => lies(p).toString('base64');
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

const schrift = (name, gewicht, datei) => `@font-face { font-family: "${name}"; font-weight: ${gewicht}; font-display: swap; src: url(data:font/woff2;base64,${b64(`node_modules/${datei}`)}) format("woff2"); }`;
const css = [
  text('src/stempel.css'), text('src/tokens.css'), text('src/base.css'),
  schrift('Archivo', '100 900', '@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2').replace('font-display', 'font-stretch: 62% 125%; font-display'),
  text('src/seite.css'),
].join('\n');

const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text;

const sterne = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="5 von 5 Sternen"><use href="#stern"/><use href="#stern" x="24"/><use href="#stern" x="48"/><use href="#stern" x="72"/><use href="#stern" x="96"/></svg>`;
const fuenf = [0, 24, 48, 72, 96].map((x) => `<use href="#stern" x="${x}"/>`).join('');
// 4,8 von 5: der letzte Stern ist nur zu 80 Prozent voll
const schnitt = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="4,8 von 5 Sternen"><g opacity="0.35">${fuenf}</g><clipPath id="voll"><rect width="115" height="24"/></clipPath><g clip-path="url(#voll)">${fuenf}</g></svg>`;
const zitat = ([t, von]) => `<figure>${sterne}<blockquote>„${esc(t)}“</blockquote><figcaption>${esc(von)}</figcaption></figure>`;
const bewertungen = DATEN.bewertungen.map(zitat).join('');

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

const team = DATEN.team.map((t) => {
  const f = finde(`team-${t.id}`);
  return `
      <li class="person${f ? ' person--foto' : ''}">${f ? `<div class="portrait" data-slot="${t.id}">${bild(`fotos/${f}`, t.name)}</div>` : ''}
        <h3>${esc(t.name)}</h3>
        <figure><blockquote>„${esc(t.zitate[0][0])}“</blockquote><figcaption>${esc(t.zitate[0][1])}</figcaption></figure>
        <a class="btn btn--leer" href="#termine" data-wer="${t.id}">Termin bei ${esc(t.name)}</a>
      </li>`;
}).join('');

const preise = DATEN.leistungen.map((l) => `
      <li><a href="#termine" data-leistung="${l.id}"><span class="preis__name">${esc(l.name)}</span><span class="preis__info">${esc(l.info)}, etwa ${l.minuten}&nbsp;Min.</span><span class="preis__euro">${l.preis}&nbsp;€</span></a></li>`).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), start, laden, preisbild, bildnachweis, team, preise, bewertungen, schnitt };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log(`index.html fertig, ${eigene.length} eigene(s) Foto(s)`);
