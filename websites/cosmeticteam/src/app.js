import { DATEN } from './daten.js';
import { pailletten } from './pailletten.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Farben der drei Kacheln von der bisherigen Website
const BEERE = [[92, 34, 52], [123, 61, 77], [163, 114, 126], [219, 197, 202], [255, 255, 255]];
const CHAMPAGNER = [[178, 146, 96], [196, 169, 125], [223, 198, 158], [243, 229, 203], [255, 255, 255]];
pailletten($('#pailletten-start'), { vorn: BEERE, hinten: CHAMPAGNER, licht: [0.72, 0.1], weich: matchMedia('(min-width: 60.01rem)').matches ? 'links' : null, ruhig });
const karte = pailletten($('#pailletten-karte'), { vorn: CHAMPAGNER, hinten: BEERE, licht: [0.5, 0.05], ruhig });

// Bereiche umschalten
const tabs = $$('.bereich'), listen = $$('.liste'), preise = $('#preise');
function zeige(id, fokus) {
  tabs.forEach((t) => { const an = t.dataset.bereich === id; t.setAttribute('aria-selected', String(an)); t.tabIndex = an ? 0 : -1; if (an && fokus) t.focus(); });
  listen.forEach((l) => { l.hidden = l.id !== `liste-${id}`; });
  preise.dataset.farbe = id;
}
tabs.forEach((t, i) => {
  t.addEventListener('click', () => {
    zeige(t.dataset.bereich);
    if (preise.getBoundingClientRect().top < 0) $('.bereiche__inhalt').scrollIntoView({ behavior: ruhig ? 'auto' : 'smooth' });
  });
  t.addEventListener('keydown', (e) => {
    const n = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (n) { e.preventDefault(); zeige(tabs[(i + n + tabs.length) % tabs.length].dataset.bereich, true); }
  });
});
zeige(DATEN.bereiche[0].id);

// Merkliste
const wunsch = new Map(), form = $('#anfrage'), hilfe = $('#hilfe'), vorschau = $('#vorschau');
function zeigeListe() {
  $('#gemerkt').replaceChildren(...[...wunsch].map(([k, p]) => {
    const li = document.createElement('li'), t = document.createElement('span'), pr = document.createElement('b');
    const x = Object.assign(document.createElement('button'), { type: 'button', textContent: 'Entfernen', className: 'link' });
    t.textContent = k; pr.textContent = p; x.setAttribute('aria-label', `${k} entfernen`);
    x.addEventListener('click', () => { wunsch.delete(k); zeigeListe(); $('#termin h2').focus(); });
    li.append(t, pr, x); return li;
  }));
  $('#leer').hidden = wunsch.size > 0;
  $$('.merk').forEach((b) => { const an = wunsch.has(b.dataset.name); b.setAttribute('aria-pressed', String(an)); b.textContent = an ? 'Gemerkt' : 'Merken'; });
  $$('.zahl').forEach((z) => { z.textContent = wunsch.size ? ` (${wunsch.size})` : ''; });
  vorschau.hidden = true;
}
$$('.merk').forEach((b) => b.addEventListener('click', () => { wunsch.has(b.dataset.name) ? wunsch.delete(b.dataset.name) : wunsch.set(b.dataset.name, b.dataset.preis); zeigeListe(); }));

const tag = form.elements.tag, morgen = new Date(); morgen.setDate(morgen.getDate() + 1);
tag.min = `${morgen.getFullYear()}-${String(morgen.getMonth() + 1).padStart(2, '0')}-${String(morgen.getDate()).padStart(2, '0')}`;

form.addEventListener('submit', (e) => {
  e.preventDefault();
  const { name, tel } = form.elements, fehler = [];
  const nameOk = name.value.trim().length > 1, telOk = tel.value.replace(/\D/g, '').length >= 6, tagOk = !tag.value || tag.value >= tag.min;
  name.toggleAttribute('aria-invalid', !nameOk); tel.toggleAttribute('aria-invalid', !telOk); tag.toggleAttribute('aria-invalid', !tagOk);
  if (!tagOk) fehler.push(['Bitte wählen Sie einen Tag ab morgen.', tag]);
  if (!nameOk) fehler.push(['Bitte tragen Sie Ihren Namen ein.', name]);
  if (!telOk) fehler.push(['Bitte tragen Sie eine Telefonnummer ein.', tel]);
  if (fehler.length) { hilfe.textContent = fehler[0][0]; fehler[0][1].focus(); return; }
  hilfe.textContent = '';
  const wann = tag.value ? new Date(`${tag.value}T12:00`).toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long' }) : 'Tag egal';
  const zeit = form.elements.zeit.value;
  const text = `Guten Tag, ich wünsche mir einen Termin. ${wunsch.size ? [...wunsch.keys()].join(', ') : 'Beratung'}. ${wann}${zeit === 'egal' ? '' : `, ${zeit}`}. Name: ${name.value.trim()}, Telefon: ${tel.value.trim()}`;
  if (DATEN.versand) { window.open(`https://wa.me/${DATEN.whatsapp}?text=${encodeURIComponent(text)}`, '_blank', 'noopener'); return; }
  $('#vorschau-text').textContent = text; vorschau.hidden = false; vorschau.focus();
});

// Gutschein
const fuer = $('#fuer'), wofuer = $('#wofuer');
const schreibe = () => { $('#karte-fuer').textContent = fuer.value.trim() || 'einen lieben Menschen'; $('#karte-wofuer').textContent = wofuer.value; };
fuer.addEventListener('input', schreibe); wofuer.addEventListener('change', () => { schreibe(); karte.alle(wofuer.selectedIndex % 2); }); schreibe();
$('#gutschein-form').addEventListener('submit', (e) => {
  e.preventDefault();
  wunsch.set(`Gutschein für ${wofuer.value}${fuer.value.trim() ? `, für ${fuer.value.trim()}` : ''}`, ''); zeigeListe();
  $('#termin').scrollIntoView({ behavior: ruhig ? 'auto' : 'smooth' }); $('#termin h2').focus({ preventScroll: true });
});

// Rundgang mit Knöpfen
const zug = $('#zug');
$$('[data-zug]').forEach((b) => b.addEventListener('click', () => zug.scrollBy({ left: Number(b.dataset.zug) * zug.clientWidth * 0.7, behavior: ruhig ? 'auto' : 'smooth' })));

const leiste = $('#leiste'), sicht = new Set();
const io = new IntersectionObserver((es) => { es.forEach((x) => (x.isIntersecting ? sicht.add(x.target) : sicht.delete(x.target))); leiste.classList.toggle('ist-da', sicht.size === 0); }, { rootMargin: '-30% 0px' });
[$('.start'), $('#termin'), $('#kontakt')].forEach((el) => io.observe(el));
zeigeListe();
