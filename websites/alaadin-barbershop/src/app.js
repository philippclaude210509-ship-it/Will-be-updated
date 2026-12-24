import { DATEN } from './daten.js';
import { uhr, tagId, freieZeiten, offeneTage, oeffnung, istUnklar } from './termin.js';
import { starteBuehne } from './buehne.js';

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
  $('#bon-preis').textContent = `${wahl.leistung.preis} €`;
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

radios($('#leistungen'), 'leistung', DATEN.leistungen.map((l) => ({ wert: l.id, html: `<b>${l.name}</b><small>${l.info}, ${l.minuten}\u00a0Min.</small><strong>${l.preis} €</strong>` })), wahl.leistung.id, waehleLeistung);
const waehleWer = (id) => {
  wahl.wer = DATEN.team.find((t) => t.id === id) || null;
  const r = $(`input[name="wer"][value="${id}"]`);
  if (r) r.checked = true;
  bon();
};
radios($('#wer'), 'wer', [{ wert: 'egal', html: 'Egal' }, ...DATEN.team.map((t) => ({ wert: t.id, html: t.name }))], 'egal', waehleWer);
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
$('#heute').textContent = istUnklar(jetzt) ? 'Ob heute offen ist, erfährst du am Telefon.' : !heute ? 'Heute ist zu.' : min < heute[0] ? `Heute offen ab ${uhr(heute[0])} Uhr.` : min < heute[1] ? `Gerade offen, bis ${uhr(heute[1])} Uhr.` : 'Für heute ist Feierabend.';

// Team: ein Feld ist offen, die anderen warten schmal daneben
const personen = [...document.querySelectorAll('.person')];
const zeigePerson = (id) => personen.forEach((p) => {
  const da = p.id === `person-${id}`;
  p.classList.toggle('ist-da', da);
  $('.person__name', p).setAttribute('aria-expanded', String(da));
});
personen.forEach((p) => $('.person__name', p).addEventListener('click', () => zeigePerson(p.id.slice(7))));
zeigePerson(DATEN.team[0].id);

// Knopfleiste am Handy: nur dort, wo kein anderer Buchungsknopf zu sehen ist
const leiste = $('#leiste'), sicht = new Set();
const io = new IntersectionObserver((es) => {
  es.forEach((x) => (x.isIntersecting ? sicht.add(x.target) : sicht.delete(x.target)));
  leiste.classList.toggle('ist-da', sicht.size === 0);
}, { rootMargin: '-30% 0px' });
[$('.buehne'), $('#termin'), $('footer')].forEach((el) => io.observe(el));

// Bühne: erst wenn 3D läuft, wird aus den vier Bildern eine Scrollstrecke
const wurzel = document.documentElement, buehne = $('.buehne'), pause = $('#pause');
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
const b3d = ruhig ? null : starteBuehne($('#leinwand'));
if (b3d) {
  wurzel.classList.add('hat-3d');
  const lies = () => {
    const h = buehne.offsetHeight - innerHeight;
    b3d.setze(h > 0 ? Math.min(1, Math.max(0, (scrollY - buehne.offsetTop) / h)) : 0);
  };
  addEventListener('scroll', lies, { passive: true }); addEventListener('resize', lies); lies();
  b3d.beiStufe = (n) => { buehne.dataset.stufe = n; };
}
pause.hidden = ruhig;
pause.addEventListener('click', () => {
  const still = wurzel.classList.toggle('still');
  pause.textContent = still ? 'Bewegung an' : 'Bewegung aus';
  b3d?.halte(still);
});

// An der Lampe reiben: Rauch und eine echte Kundenstimme
const geist = $('#geist'), stimmen = DATEN.bewertungen.filter(([t]) => t.length < 100);
let nr = 0, weg = 0;
function reibe() {
  b3d?.reibe(1);
  const [t, von] = stimmen[nr++ % stimmen.length];
  geist.replaceChildren(Object.assign(document.createElement('span'), { textContent: `„${t}“` }), Object.assign(document.createElement('small'), { textContent: von }));
  geist.classList.remove('neu'); void geist.offsetWidth; geist.classList.add('neu');
}
$('#reiben').addEventListener('click', reibe);
const griff = $('#lampenfeld');
griff.addEventListener('click', reibe);
griff.addEventListener('pointermove', (e) => { weg += Math.abs(e.movementX) + Math.abs(e.movementY); if (e.pointerType === 'mouse' && weg > 1100) { weg = 0; reibe(); } });
