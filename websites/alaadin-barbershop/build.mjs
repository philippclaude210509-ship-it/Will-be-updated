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
  schrift('Rakkas', 400, '@fontsource/rakkas/files/rakkas-latin-400-normal.woff2'),
  schrift('Readex Pro', '160 700', '@fontsource-variable/readex-pro/files/readex-pro-latin-wght-normal.woff2'),
  text('src/seite.css'),
].join('\n');

const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text;

const poster = (n) => `<img src="data:image/webp;base64,${b64(`src/poster/${n}.webp`)}" alt="" width="720" height="720">`;
const wuensche = DATEN.leistungen.filter((l) => l.wunsch).map((l, i) => `
      <article class="wunsch" data-nr="${i + 1}">
        <h2 class="wort">${l.wunsch.wort}</h2>
        <div class="wunsch__bild">${poster(l.id)}</div>
        <div class="wunsch__info">
          <p>${l.wunsch.satz}: ${esc(l.name)}. ${esc(l.info)}, etwa ${l.minuten} Minuten.</p>
          <p class="wunsch__preis"><b>${l.preis} €</b> Beispielpreis</p>
          <a class="btn" href="#termin" data-leistung="${l.id}">${esc(l.name)} anfragen</a>
        </div>
        <figure class="wunsch__stimme"><blockquote>„${esc(l.wunsch.zitat[0])}“</blockquote><figcaption>${esc(l.wunsch.zitat[1])}</figcaption></figure>
      </article>`).join('');

const sterne = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="5 von 5 Sternen"><use href="#stern"/><use href="#stern" x="24"/><use href="#stern" x="48"/><use href="#stern" x="72"/><use href="#stern" x="96"/></svg>`;
const fuenf = [0, 24, 48, 72, 96].map((x) => `<use href="#stern" x="${x}"/>`).join('');
// 4,8 von 5: der letzte Stern ist nur zu 80 Prozent voll
const schnitt = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="4,8 von 5 Sternen"><g opacity="0.35">${fuenf}</g><clipPath id="voll"><rect width="115" height="24"/></clipPath><g clip-path="url(#voll)">${fuenf}</g></svg>`;
const zitat = ([t, von]) => `<figure>${sterne}<blockquote>„${esc(t)}“</blockquote><figcaption>${esc(von)}</figcaption></figure>`;
const halb = Math.ceil(DATEN.bewertungen.length / 2);
// Zweiter Durchlauf nur fürs Auge, damit das Band ohne Lücke läuft
const band = (liste) => `<div class="band" tabindex="0" role="group" aria-label="Kundenstimmen"><div class="band__zug">${liste.map(zitat).join('')}</div><div class="band__zug" aria-hidden="true">${liste.map(zitat).join('')}</div></div>`;
const bewertungen = band(DATEN.bewertungen.slice(0, halb)) + band(DATEN.bewertungen.slice(halb));

const typ = { '.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png', '.webp': 'webp' };
const alleBilder = readdirSync('fotos').filter((f) => typ[extname(f).toLowerCase()]);
const bild = (f, alt) => `<img src="data:image/${typ[extname(f).toLowerCase()]};base64,${b64(`fotos/${f}`)}" alt="${esc(alt)}">`;
const bilder = alleBilder.filter((f) => !f.startsWith('team-')).sort().slice(0, 2);
const fotos = bilder.length ? `
  <section class="fotos${bilder.length === 1 ? ' fotos--eins' : ''}" aria-label="Fotos aus dem Laden">${bilder.map((f, i) => `
    <figure data-slot="laden-${i + 1}">${bild(f, basename(f, extname(f)).replace(/^\d+[-_ ]*/, ''))}</figure>`).join('')}
  </section>` : '';

const personen = DATEN.team.map((t, i) => {
  const f = alleBilder.find((x) => x.startsWith(`team-${t.id}.`));
  return `
      <div class="person${i === 0 ? ' ist-da' : ''}${f ? ' person--foto' : ''}" id="person-${t.id}">
        <h3><button type="button" class="person__name" aria-expanded="${i === 0}" aria-controls="mehr-${t.id}">${esc(t.name)}</button></h3>
        <div class="person__mehr" id="mehr-${t.id}">${f ? `<div class="portrait" data-slot="${t.id}">${bild(f, t.name)}</div>` : ''}
          <div class="person__text">${t.zitate.map(zitat).join('')}<a class="btn" href="#termin" data-wer="${t.id}">Termin bei ${esc(t.name)}</a></div>
        </div>
      </div>`;
}).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), wuensche, lampe: poster('lampe'), fotos, bewertungen, personen, schnitt };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log(`index.html fertig, ${bilder.length} Foto(s)`);
