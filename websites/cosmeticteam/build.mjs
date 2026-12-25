import { readFileSync as lies, writeFileSync } from 'node:fs';
import { build } from 'esbuild';
import { DATEN } from './src/daten.js';

process.chdir(import.meta.dirname);
const text = (p) => lies(p, 'utf8');
const b64 = (p) => lies(p).toString('base64');
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const euro = (s) => esc(s).replace(/ €/, '&nbsp;€');
const schrift = (name, paket) => `@font-face { font-family: "${name}"; font-weight: 1 1000; font-display: swap; src: url(data:font/woff2;base64,${b64(`node_modules/@fontsource-variable/${paket}/files/${paket}-latin-wght-normal.woff2`)}) format("woff2"); }`;
const css = [text('src/stempel.css'), text('src/tokens.css'), text('src/base.css'), schrift('Ysabeau', 'ysabeau'), schrift('Ysabeau Office', 'ysabeau-office'), text('src/seite.css')].join('\n');
const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text;
const bild = (n, alt, b, h, extra = 'loading="lazy"') => `<img src="data:image/webp;base64,${b64(`src/bilder/${n}.webp`)}" alt="${esc(alt)}" width="${b}" height="${h}" ${extra}>`;

const merk = (name, preis) => `<button class="merk" type="button" data-name="${esc(name)}" data-preis="${esc(preis)}" aria-pressed="false" aria-label="${esc(name)} merken">Merken</button>`;
const behandlung = (b) => `
        <article class="behandlung"><div><h4>${esc(b.name)}</h4><p>${esc(b.text)}</p></div>
          <ul>${b.preise.map(([d, p]) => `<li><span>${esc(d)}</span><b>${euro(p)}</b>${merk(b.preise.length > 1 ? `${b.name}, ${d}` : b.name, p)}</li>`).join('')}</ul></article>`;
const klein = (g) => `
        <div class="extras"><h4>${esc(g.titel)}</h4><dl>${g.klein.map(([n, p]) => `<div><dt>${esc(n)}</dt><dd>${euro(p)}</dd></div>`).join('')}</dl></div>`;
const tabs = DATEN.bereiche.map((b, i) => `<button class="bereich bereich--${b.id}" type="button" role="tab" id="tab-${b.id}" aria-controls="liste-${b.id}" aria-selected="${i === 0}" data-bereich="${b.id}">${bild(b.id, '', 420, 420)}<span>${esc(b.name)}</span></button>`).join('');
const listen = DATEN.bereiche.map((b) => `
      <div class="liste" id="liste-${b.id}" role="tabpanel" aria-labelledby="tab-${b.id}"><h3>${esc(b.name)}</h3>${b.gruppen.map((g) => (g.klein ? klein(g) : g.behandlungen.map(behandlung).join(''))).join('')}
      </div>`).join('');
const rundgang = DATEN.rundgang.map((r) => `<figure>${bild(r.bild, r.text, r.b, r.h)}<figcaption>${esc(r.text)}</figcaption></figure>`).join('');
const gutscheine = DATEN.gutscheine.map((g) => `<option>${esc(g)}</option>`).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), portraet: bild('portraet', 'Im Studio von cosmeticteam', 800, 533, 'fetchpriority="high"'), tabs, listen, rundgang, gutscheine };
writeFileSync('index.html', text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => teile[k]));
console.log('index.html fertig');
