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
  schrift('Anton', 400, '@fontsource/anton/files/anton-latin-400-normal.woff2'),
  schrift('Public Sans', '100 900', '@fontsource-variable/public-sans/files/public-sans-latin-wght-normal.woff2'),
  text('src/seite.css'),
].join('\n');

const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text;

const preise = DATEN.leistungen.map((l) => `
        <li><h3>${esc(l.name)}</h3><p>${esc(l.info)}, etwa ${l.minuten} Minuten</p><b>${l.preis} €</b><a href="#termin" data-leistung="${l.id}" aria-label="Termin für ${esc(l.name)}">Termin</a></li>`).join('');

const typ = { '.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png', '.webp': 'webp' };
const bilder = readdirSync('fotos').filter((f) => typ[extname(f).toLowerCase()]).sort().slice(0, 2);
const fotos = bilder.length ? `
  <section class="fotos${bilder.length === 1 ? ' fotos--eins' : ''}" aria-label="Fotos aus dem Laden">${bilder.map((f, i) => `
    <figure data-slot="laden-${i + 1}"><img src="data:image/${typ[extname(f).toLowerCase()]};base64,${b64(`fotos/${f}`)}" alt="${esc(basename(f, extname(f)).replace(/^\d+[-_ ]*/, ''))}"></figure>`).join('')}
  </section>` : '';

const teile = { css, js: js.replaceAll('</script', '<\\/script'), preise, fotos };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log(`index.html fertig, ${bilder.length} Foto(s)`);
