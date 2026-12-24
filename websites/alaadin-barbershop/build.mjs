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
  schrift('Radio Canada Big', '400 700', '@fontsource-variable/radio-canada-big/files/radio-canada-big-latin-wght-normal.woff2'),
  schrift('Radio Canada', '300 700', '@fontsource-variable/radio-canada/files/radio-canada-latin-wght-normal.woff2'),
  text('src/seite.css'),
].join('\n');

const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text;

const preise = DATEN.leistungen.map((l) => `
          <tr><th scope="row">${esc(l.name)}<small>${esc(l.info)}</small></th><td>${l.minuten} Min.</td><td class="preis">${l.preis} €</td><td><a href="#termin" data-leistung="${l.id}" aria-label="Termin für ${esc(l.name)}">Termin</a></td></tr>`).join('');

const sterne = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="5 von 5 Sternen"><use href="#stern"/><use href="#stern" x="24"/><use href="#stern" x="48"/><use href="#stern" x="72"/><use href="#stern" x="96"/></svg>`;
const fuenf = [0, 24, 48, 72, 96].map((x) => `<use href="#stern" x="${x}"/>`).join('');
// 4,8 von 5: der letzte Stern ist nur zu 80 Prozent voll
const schnitt = `<svg class="sterne" viewBox="0 0 120 24" role="img" aria-label="4,8 von 5 Sternen"><g opacity="0.35">${fuenf}</g><clipPath id="voll"><rect width="115" height="24"/></clipPath><g clip-path="url(#voll)">${fuenf}</g></svg>`;
const zitat = ([t, von], extra = '') => `<figure${extra}>${sterne}<blockquote>„${esc(t)}“</blockquote><figcaption>${esc(von)}</figcaption></figure>`;
const themen = DATEN.themen.map(([id, name], i) => `<button type="button" data-thema="${id}" aria-pressed="${i === 0}">${esc(name)}</button>`).join('');
const bewertungen = DATEN.bewertungen.map((b) => `
        ${zitat(b, ` data-themen="${b[2]}"`)}`).join('');

const typ = { '.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png', '.webp': 'webp' };
const alleBilder = readdirSync('fotos').filter((f) => typ[extname(f).toLowerCase()]);
const bild = (f, alt) => `<img src="data:image/${typ[extname(f).toLowerCase()]};base64,${b64(`fotos/${f}`)}" alt="${esc(alt)}">`;
const bilder = alleBilder.filter((f) => !f.startsWith('team-')).sort().slice(0, 2);
const fotos = bilder.length ? `
  <section class="fotos${bilder.length === 1 ? ' fotos--eins' : ''}" aria-label="Fotos aus dem Laden">${bilder.map((f, i) => `
    <figure data-slot="laden-${i + 1}">${bild(f, basename(f, extname(f)).replace(/^\d+[-_ ]*/, ''))}</figure>`).join('')}
  </section>` : '';

const namen = DATEN.team.map((t, i) => `<button type="button" data-zeige="${t.id}" aria-pressed="${i === 0}">${esc(t.name)}</button>`).join('');
const personen = DATEN.team.map((t) => {
  const f = alleBilder.find((x) => x.startsWith(`team-${t.id}.`));
  return `
        <div class="person${f ? ' person--foto' : ''}" id="person-${t.id}">
          <h3>${esc(t.name)}</h3>${f ? `<div class="portrait" data-slot="${t.id}">${bild(f, t.name)}</div>` : ''}
          <div class="person__zitate">${t.zitate.map((z) => zitat(z)).join('')}</div>
          <a class="btn btn--primary" href="#termin" data-wer="${t.id}">Termin bei ${esc(t.name)}</a>
        </div>`;
}).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), preise, fotos, themen, bewertungen, namen, personen, schnitt };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log(`index.html fertig, ${bilder.length} Foto(s)`);
