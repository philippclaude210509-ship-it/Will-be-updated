import { DATEN } from './daten.js';
import { gsap } from 'gsap';
import { pfade } from './buchstaben.js';
import { uhr, tagId, freieZeiten, offeneTage, oeffnung, istUnklar } from './termin.js';

const $ = (s, r = document) => r.querySelector(s);
const jetzt = new Date();
const wahl = { leistung: DATEN.leistungen[0], wer: null, tag: null, zeit: null };
const lang = (d) => d.toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long' });

const form = $('#anfrage');
const hilfe = $('#hilfe');
const vorschau = $('#vorschau');

function radios(ziel, name, eintraege, gewaehlt, beiWahl) {
  ziel.replaceChildren(...eintraege.map(({ wert, html, label }) => {
    const l = document.createElement('label');
    l.className = 'opt';
    const i = Object.assign(document.createElement('input'), { type: 'radio', name, value: wert, checked: wert === gewaehlt });
    if (label) i.setAttribute('aria-label', label);
    i.addEventListener('change', () => beiWahl(wert));
    const s = document.createElement('span');
    s.innerHTML = html;
    l.append(i, s);
    return l;
  }));
}

function zeigeZeiten() {
  const zeiten = wahl.tag ? freieZeiten(wahl.tag, wahl.leistung.minuten, jetzt) : [];
  if (!zeiten.includes(wahl.zeit)) wahl.zeit = null;
  radios($('#zeiten'), 'zeit', zeiten.map((m) => ({ wert: String(m), html: uhr(m), label: `${uhr(m)} Uhr` })), String(wahl.zeit), (w) => { wahl.zeit = Number(w); bon(); });
}

function zeigeTage() {
  const tage = offeneTage(wahl.leistung.minuten, jetzt);
  wahl.tag = tage.find((d) => wahl.tag && tagId(d) === tagId(wahl.tag)) || tage[0];
  radios($('#tage'), 'tag', tage.map((d) => ({
    wert: tagId(d), label: lang(d),
    html: `<b>${d.getDate()}</b>${d.toLocaleDateString('de-DE', { weekday: 'short' }).replace('.', '')}, ${d.toLocaleDateString('de-DE', { month: 'short' }).replace('.', '')}`,
  })), wahl.tag && tagId(wahl.tag), (w) => { wahl.tag = tage.find((d) => tagId(d) === w); zeigeZeiten(); bon(); });
  zeigeZeiten();
}

function bon() {
  $('#bon-was').textContent = wahl.leistung.name;
  $('#bon-wer').textContent = wahl.wer ? `bei ${wahl.wer.name}` : '';
  $('#bon-tag').textContent = wahl.tag ? lang(wahl.tag) : 'Kein Tag frei';
  $('#bon-preis').textContent = `${wahl.leistung.preis}\u00a0€`;
  $('#bon-zeit').textContent = wahl.zeit === null ? 'Uhrzeit wählen' : `${uhr(wahl.zeit)} Uhr`;
  vorschau.hidden = true;
  hilfe.textContent = '';
}

function waehleLeistung(id) {
  wahl.leistung = DATEN.leistungen.find((l) => l.id === id);
  const r = $(`input[name="leistung"][value="${id}"]`);
  if (r) r.checked = true;
  zeigeTage();
  bon();
}

radios($('#leistungen'), 'leistung', DATEN.leistungen.map((l) => ({ wert: l.id, html: `<b>${l.name}</b><small>${l.minuten}\u00a0Min.</small>` })), wahl.leistung.id, waehleLeistung);
const waehleWer = (id) => {
  wahl.wer = DATEN.team.find((t) => t.id === id) || null;
  const r = $(`input[name="wer"][value="${id}"]`);
  if (r) r.checked = true;
  bon();
};
radios($('#bei-wem'), 'wer', [{ wert: 'egal', html: 'Egal' }, ...DATEN.team.map((t) => ({ wert: t.id, html: t.name }))], 'egal', waehleWer);
zeigeTage();
bon();
document.querySelectorAll('[data-wer]').forEach((a) => a.addEventListener('click', () => waehleWer(a.dataset.wer)));
document.querySelectorAll('[data-leistung]').forEach((a) => a.addEventListener('click', () => waehleLeistung(a.dataset.leistung)));

form.addEventListener('submit', (e) => {
  e.preventDefault();
  const name = form.elements.name, tel = form.elements.tel;
  const fehler = [];
  if (wahl.zeit === null) fehler.push(['Bitte wähle noch eine Uhrzeit.', $('#zeiten input')]);
  const nameOk = name.value.trim().length > 1;
  const telOk = tel.value.replace(/\D/g, '').length >= 6;
  name.toggleAttribute('aria-invalid', !nameOk);
  tel.toggleAttribute('aria-invalid', !telOk);
  if (!nameOk) fehler.push(['Bitte trag deinen Namen ein.', name]);
  if (!telOk) fehler.push(['Bitte trag eine Telefonnummer ein, unter der wir dich erreichen.', tel]);
  if (fehler.length) { hilfe.textContent = fehler[0][0]; fehler[0][1]?.focus(); return; }
  const text = `Hallo, ich hätte gern einen Termin: ${wahl.leistung.name}${wahl.wer ? ` bei ${wahl.wer.name}` : ''}, ${lang(wahl.tag)} um ${uhr(wahl.zeit)} Uhr. Name: ${name.value.trim()}, Telefon: ${tel.value.trim()}`;
  if (DATEN.whatsapp) { window.open(`https://wa.me/${DATEN.whatsapp}?text=${encodeURIComponent(text)}`, '_blank', 'noopener'); return; }
  hilfe.textContent = '';
  $('#vorschau-text').textContent = text;
  vorschau.hidden = false;
  vorschau.focus();
});

const heute = oeffnung(jetzt), min = jetzt.getHours() * 60 + jetzt.getMinutes();
$('#heute').textContent = istUnklar(jetzt) ? 'Ob heute offen ist, erfährst du am Telefon.' : !heute ? (jetzt.getDay() ? 'Heute ist Feiertag und zu.' : 'Heute ist zu.') : min < heute[0] ? `Heute offen ab ${uhr(heute[0])} Uhr.` : min < heute[1] ? `Gerade offen, bis ${uhr(heute[1])} Uhr.` : 'Für heute ist Feierabend.';

if (!jetzt.getDay() || (heute && !istUnklar(jetzt))) $(`.woche__tag[data-tag="${jetzt.getDay()}"]`).classList.add('ist-heute');

// ---- Bewegung ----
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
const setze = (g, c, H) => { const p = pfade(c, H); g.children[0].setAttribute('d', p.l); g.children[1]?.setAttribute('d', p.f); };

// Start: ungleich lange Buchstaben werden von links nach rechts auf eine Länge geschnitten.
// Jeder Buchstabe wächst über das Foto hinaus nach oben, das blaue Feld hinter ihm wächst mit.
const UNGLEICH = [0.72, 0.95, 0.5, 0.84, 0.62, 1, 0.7];
function schneide() {
  const bild = [...document.querySelectorAll('.name')].find((s) => s.getClientRects().length);
  const einheit = bild.getBoundingClientRect().width / bild.viewBox.baseVal.width, H = Number(bild.dataset.h);
  const platz = ($('.start__bild').getBoundingClientRect().height - 64) / einheit;
  const teile = [...bild.children], x = teile.map((g) => g.transform.baseVal[0].matrix.e), rand = 60 / einheit;
  const plan = gsap.timeline({ delay: 0.9 });
  teile.forEach((g, i) => {
    const feld = document.createElementNS('http://www.w3.org/2000/svg', 'rect'), polster = 20 / einheit;
    const links = i ? x[i] - 1.85 : -rand, rechts = i < 6 ? x[i + 1] - 1.65 : bild.viewBox.baseVal.width + rand;
    feld.setAttribute('x', links); feld.setAttribute('width', rechts - links); bild.prepend(feld);
    const stand = { mehr: platz * UNGLEICH[i] };
    const zeichne = () => {
      setze(g, 'ALAADIN'[i], H + stand.mehr); g.setAttribute('transform', `translate(${x[i]} ${-stand.mehr})`);
      feld.setAttribute('y', -stand.mehr - polster); feld.setAttribute('height', stand.mehr + polster + 1);
    };
    zeichne();
    plan.to(stand, { mehr: 0, duration: 0.55, ease: 'expo.inOut', onUpdate: zeichne, onComplete: () => feld.remove() }, i * 0.17);
  });
}
if (!ruhig && scrollY < 80) schneide();

// Wer: der gewählte Name wird lang, die anderen kurz
const KURZ = 38, LANG = () => (innerWidth <= 640 ? 100 : 110);
const personen = [...document.querySelectorAll('.person')].map((li) => {
  const bild = $('.wort', li), name = bild.dataset.name.toUpperCase(), breite = bild.viewBox.baseVal.width, stand = { H: Number(bild.dataset.h) };
  const zeichne = () => { bild.setAttribute('viewBox', `0 0 ${breite} ${stand.H}`); [...bild.children].forEach((g, i) => setze(g, name[i], stand.H)); };
  return { li, knopf: $('button', li), stand, zeichne };
});
function oeffne(p, sofort) {
  personen.forEach((q) => {
    const an = q === p;
    q.li.classList.toggle('ist-offen', an); q.knopf.setAttribute('aria-expanded', String(an));
    gsap.to(q.stand, { H: an ? LANG() : KURZ, duration: sofort || ruhig ? 0 : 0.6, ease: 'expo.out', overwrite: true, onUpdate: q.zeichne });
  });
}
personen.forEach((p) => p.knopf.addEventListener('click', () => oeffne(p)));
oeffne(personen[0], true);

// Kopfzeile wird dunkel, sobald das Startbild vorbei ist. Die Knopfleiste am Handy fehlt dort, wo schon ein Buchungsknopf steht.
const leiste = $('#leiste'), kopf = $('.kopf'), sicht = new Set();
const io = new IntersectionObserver((es) => {
  es.forEach((x) => (x.isIntersecting ? sicht.add(x.target) : sicht.delete(x.target)));
  leiste.classList.toggle('ist-da', sicht.size === 0);
}, { rootMargin: '-30% 0px' });
[$('.start'), $('#termine'), $('#impressum')].forEach((el) => io.observe(el));
new IntersectionObserver(([x]) => kopf.classList.toggle('ist-fest', !x.isIntersecting), { rootMargin: '-64px 0px 0px' }).observe($('.start__block'));
