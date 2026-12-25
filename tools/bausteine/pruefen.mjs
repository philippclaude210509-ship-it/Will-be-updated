// Prüft, ob die Bausteine nach `npm ci` funktionieren: node pruefen.mjs <Ausgabeordner>
import { build } from 'esbuild';
import { createServer } from 'node:http';
import { writeFileSync, readFileSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
const aus = path.resolve(process.argv[2] ?? '.');
process.chdir(import.meta.dirname);
await build({
  stdin: { resolveDir: '.', loader: 'jsx', contents: `
    import React from 'react'; import { createRoot } from 'react-dom/client';
    import { PredictiveArcCanvas } from '@designcodeio/threeui'; import '@designcodeio/threeui/style.css';
    import { gsap } from 'gsap'; import { ScrollTrigger } from 'gsap/ScrollTrigger';
    gsap.registerPlugin(ScrollTrigger); gsap.to('#kiste', { x: 200, duration: 0.5 });
    createRoot(document.querySelector('#drei')).render(<PredictiveArcCanvas />);` },
  bundle: true, minify: true, format: 'esm', splitting: true, outdir: path.join(aus, 'js'), entryNames: 'test', jsx: 'automatic', logLevel: 'error',
  define: { 'process.env.NODE_ENV': '"production"' },
  loader: { '.woff2': 'dataurl', '.woff': 'dataurl', '.png': 'dataurl', '.jpg': 'dataurl', '.webp': 'dataurl', '.svg': 'dataurl', '.glb': 'file' },
});
writeFileSync(path.join(aus, 'index.html'), '<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="js/test.css"><style>body{margin:0;background:#111}#kiste{width:60px;height:60px;background:#e4cda5}#drei{height:560px;position:relative}</style><div id="kiste"></div><div id="drei"></div><script type="module" src="js/test.js"></script>');
const typ = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const server = createServer((q, a) => { const f = path.join(aus, path.normalize(new URL(q.url, 'http://x').pathname).replace(/\/$/, '/index.html')); if (!existsSync(f)) return a.writeHead(404).end(); a.writeHead(200, { 'content-type': typ[path.extname(f)] ?? 'application/octet-stream' }).end(readFileSync(f)); }).listen(0, '127.0.0.1');
await new Promise((r) => server.once('listening', r));
const { chromium } = createRequire('/')('playwright');
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 640 } });
const fehler = []; p.on('pageerror', (e) => fehler.push(e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/`); await p.waitForTimeout(4000);
const [leinwand, x] = await p.evaluate(() => [document.querySelectorAll('#drei canvas').length, new DOMMatrix(getComputedStyle(document.querySelector('#kiste')).transform).e]);
await p.screenshot({ path: path.join(aus, 'bild.png') }); await b.close(); server.close();
console.log('ThreeUI:', leinwand ? 'läuft' : 'FEHLT', '| GSAP:', x === 200 ? 'läuft' : 'FEHLT', '| Fehler:', fehler);
if (!leinwand || x !== 200 || fehler.length) process.exit(1);
