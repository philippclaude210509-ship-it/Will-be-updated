import { readFileSync as lies, writeFileSync, mkdirSync, copyFileSync } from 'node:fs';
import { build } from 'esbuild';
import { DATEN } from './src/daten.js';

process.chdir(import.meta.dirname);
// `npm run build` = Vorschau zum Zeigen, `npm run live` = fertige Website im Ordner fertig/
const LIVE = process.argv[2] === 'live';
const offen = [
  ...(DATEN.oeffnungszeiten.length ? [] : ['Öffnungszeiten']),
  ...(/^(DE\d{9}|keine)$/.test(DATEN.ustId) ? [] : ['USt-IdNr. (oder „keine“)']),
  ...(DATEN.hoster ? [] : ['Hosting-Anbieter']),
  ...Object.entries(DATEN.bestaetigt).filter(([, ja]) => !ja).map(([was]) => was),
];
if (LIVE && offen.length) { console.error(`Noch nicht bereit. In src/daten.js fehlt:\n- ${offen.join('\n- ')}`); process.exit(1); }
const text = (p) => lies(p, 'utf8');
const b64 = (p) => lies(p).toString('base64');
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const euro = (s) => esc(s).replace(/ €/, '&nbsp;€');
// Der Hallmark-Vermerk muss ganz oben stehen, vor den Schriften
const [vermerk, regeln] = text('src/seite.css').split(/(?=^:root)/m);
const css = [
  vermerk.trim(),
  `@font-face { font-family: "Commissioner"; font-weight: 100 900; font-display: swap; src: url(data:font/woff2;base64,${b64('node_modules/@fontsource-variable/commissioner/files/commissioner-latin-flar-normal.woff2')}) format("woff2"); }`,
  `:root { --pailletten: url(data:image/webp;base64,${b64('src/bilder/pailletten.webp')}); }`,
  regeln,
].join('\n');
const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, define: { LIVE: String(LIVE) }, legalComments: 'inline' })).outputFiles[0].text;
const bild = (n, alt, b, h, extra = 'loading="lazy"') => `<img src="data:image/webp;base64,${b64(`src/bilder/${n}.webp`)}" alt="${esc(alt)}" width="${b}" height="${h}" ${extra}>`;

const merk = (name, preis) => `<button class="merk" type="button" data-name="${esc(name)}" data-preis="${esc(preis)}" aria-pressed="false" aria-label="${esc(name)} merken">Merken</button>`;
const behandlung = (b) => `
        <article class="behandlung"><div><h4>${esc(b.name)}</h4><p>${esc(b.text)}</p></div>
          <ul>${b.preise.map(([d, p]) => `<li><span>${esc(d)}</span><b>${euro(p)}</b>${merk(b.preise.length > 1 ? `${b.name}, ${d}` : b.name, p)}</li>`).join('')}</ul></article>`;
const klein = (g) => `
        <div class="extras"><h4>${esc(g.titel)}</h4><dl>${g.klein.map(([n, p]) => `<div><dt>${esc(n)}</dt><dd>${euro(p)}</dd></div>`).join('')}</dl></div>`;
const listen = DATEN.bereiche.map((b) => `
      <details class="bereich bereich--${b.id}" id="liste-${b.id}" name="preise"><summary>${bild(b.id, '', 420, 420)}<h3>${esc(b.name)}</h3><span class="auf">Ansehen</span><span class="zu">Schließen</span></summary><div class="bereich__in">${b.gruppen.map((g) => (g.klein ? klein(g) : g.behandlungen.map(behandlung).join(''))).join('')}
      </div></details>`).join('');

// Behandlungen mit fester Dauer, sortiert nach der Zeit, die man hat
const STUFEN = [30, 45, 60, 90];
const mitDauer = DATEN.bereiche.flatMap((b) => b.gruppen.flatMap((g) => (g.behandlungen || []).flatMap((t) => t.preise.flatMap(([d, p]) => {
  const m = d.match(/^(\d+) Minuten(?:, (.+))?$/);
  return m ? [{ min: Number(m[1]), zusatz: m[2], name: t.name, text: t.text, preis: p, merken: t.preise.length > 1 ? `${t.name}, ${d}` : t.name }] : [];
}))));
const zeitwahl = STUFEN.map((m) => `<label><input type="radio" name="minuten" value="${m}"${m === 60 ? ' checked' : ''}><span>${m}&nbsp;Min.</span></label>`).join('');
const zeitlisten = STUFEN.map((m, i) => {
  const passt = mitDauer.filter((t) => t.min <= m && t.min > (STUFEN[i - 1] ?? 0)).sort((a, b) => b.min - a.min);
  return `<div class="zeit__gruppe" data-minuten="${m}"><h3>Behandlungen mit ${passt.at(-1).min === m ? m : `${passt.at(-1).min} bis ${passt[0].min}`} Minuten</h3>${passt.map((t) => `<article class="passt"><h4>${esc(t.name)}</h4><p>${esc(t.text)}</p><p class="passt__min">${t.min} Minuten${t.zusatz ? `, ${esc(t.zusatz)}` : ''}</p><div class="passt__rechts"><span>${euro(t.preis)}</span>${merk(t.merken, t.preis)}</div></article>`).join('')}</div>`;
}).join('');

const teil = (liste) => liste.map((r) => bild(r.bild, r.text, r.b, r.h, r.bild === 'portraet' ? 'class="mitte" fetchpriority="high"' : '')).join('');
const m = DATEN.streifen.findIndex((r) => r.bild === 'portraet');
const streifen = `<div class="streifen__seite">${teil(DATEN.streifen.slice(0, m))}</div>${teil([DATEN.streifen[m]])}<div class="streifen__seite">${teil(DATEN.streifen.slice(m + 1))}</div>`;
const tueren = DATEN.tueren.map((t) => `<figure class="tuer" id="tuer-${t.id}"><div class="tuer__raum">${bild(t.bild, t.text, t.b, t.h)}<div class="tuer__wand">${bild(t.schild, `Schriftzug ${t.name} an der Wand`, 800, 533)}</div></div><figcaption class="tuer__fuss"><div><h3>${esc(t.name)}</h3><p>${esc(t.text)}</p></div><button class="btn btn--leer tuer__knopf" type="button" aria-expanded="false" data-name="${esc(t.name)}">Tür öffnen</button></figcaption></figure>`).join('');

const teile = { css, js: js.replaceAll('</script', '<\\/script'), listen, zeitwahl, zeitlisten, streifen, tueren, terrasse: bild('terrasse', 'Holzterrasse mit Feuerkorb, Tisch und Stühlen', 800, 533), sessel: bild('sessel', 'Zwei graue Sessel mit Fell an einem runden Tisch', 800, 533) };
const fehlt = (s) => `<span class="fehlt">${s}</span>`;
const beschreibung = { '@context': 'https://schema.org', '@type': 'BeautySalon', name: 'cosmeticteam', url: DATEN.domain, telephone: '+497151906296', email: DATEN.email, image: `${DATEN.domain}teilen.jpg`, address: { '@type': 'PostalAddress', streetAddress: 'Schmiedgasse 6', postalCode: '71384', addressLocality: 'Weinstadt', addressCountry: 'DE' } };
const icon = `<link rel="icon" href="data:image/webp;base64,${b64('src/bilder/icon.webp')}">`;
Object.assign(teile, {
  klasse: LIVE ? ' class="ist-live"' : '',
  kopf: LIVE
    ? `${icon}\n<link rel="canonical" href="${DATEN.domain}">\n<meta property="og:type" content="website">\n<meta property="og:title" content="cosmeticteam in Weinstadt-Endersbach">\n<meta property="og:description" content="Kosmetik, Massage und Fußpflege. Preise ansehen und Termin anfragen.">\n<meta property="og:url" content="${DATEN.domain}">\n<meta property="og:image" content="${DATEN.domain}teilen.jpg">\n<script type="application/ld+json">${JSON.stringify(beschreibung)}</script>`
    : `${icon}\n<meta name="robots" content="noindex, nofollow">`,
  entwurf: LIVE ? '' : '<p class="entwurf">Unverbindlicher Entwurf, nicht vom Studio. Bilder und Preise stammen von der jetzigen Website.</p>\n',
  hinweis: LIVE
    ? '<h3>Bitte noch absenden</h3>\n          <p>Ihre Nachricht ist vorbereitet. Tippen Sie dort auf Senden. Falls sich nichts geöffnet hat:</p>'
    : '<h3>So kommt die Anfrage an</h3>\n          <p>Dies ist die Vorschau, es wurde nichts gesendet. Beim Öffnen wählen Sie selbst, an wen die Nachricht geht.</p>',
  zeiten: DATEN.oeffnungszeiten.length
    ? `<dl class="zeiten">${DATEN.oeffnungszeiten.map(([t, z]) => `<div><dt>${esc(t)}</dt><dd>${esc(z)}</dd></div>`).join('')}</dl>`
    : `<p>${fehlt('Öffnungszeiten fehlen noch')}</p>`,
  ust: DATEN.ustId && DATEN.ustId !== 'keine' ? `<p>USt-IdNr. ${esc(DATEN.ustId)}</p>` : '',
  datenschutz: text('src/datenschutz.html').replace('{{hoster}}', DATEN.hoster ? esc(DATEN.hoster) : fehlt('Anbieter fehlt noch')),
});
const seite = text('src/seite.html').replace(/\{\{(\w+)\}\}/g, (_, k) => { if (!(k in teile)) throw new Error(`Baustein fehlt: ${k}`); return teile[k]; });
if (LIVE) { mkdirSync('fertig', { recursive: true }); writeFileSync('fertig/index.html', seite); copyFileSync('src/bilder/teilen.jpg', 'fertig/teilen.jpg'); console.log('Fertig: Ordner fertig/ hochladen'); }
else { writeFileSync('index.html', seite); console.log(`Vorschau fertig. Vor dem Start offen:\n- ${offen.join('\n- ')}`); }
