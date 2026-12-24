// Standbilder der 3D-Bühne für Geräte ohne WebGL. Braucht Playwright: node poster.mjs
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
import { build } from 'esbuild';
const { chromium } = createRequire('/')('playwright');
process.chdir(import.meta.dirname);
const js = (await build({ stdin: { contents: "import { starteBuehne } from './src/buehne.js'; window.b = starteBuehne(document.querySelector('#h'), { ruhig: true });", resolveDir: '.' }, bundle: true, write: false, format: 'esm' })).outputFiles[0].text;
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const s = await br.newPage({ viewport: { width: 720, height: 720 } });
await s.setContent('<style>body{margin:0}#h,canvas{width:720px;height:720px;display:block}</style><div id="h"></div>');
await s.addScriptTag({ content: js, type: 'module' });
await s.waitForFunction('window.b');
for (const [n, p] of [['lampe', 0], ['schnitt', 0.3], ['bart', 0.57], ['rasur', 0.9]]) {
  const d = await s.evaluate((x) => { b.springe(x); return document.querySelector('canvas').toDataURL('image/webp', 0.74); }, p);
  writeFileSync(`src/poster/${n}.webp`, Buffer.from(d.split(',')[1], 'base64'));
}
await br.close();
