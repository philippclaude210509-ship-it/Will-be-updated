import { DATEN } from './daten.js';
import { uhr, tagId, freieZeiten, offeneTage, oeffnung } from './termin.js';
import { starteSaeule } from './saeule.js';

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

radios($('#leistungen'), 'leistung', DATEN.leistungen.map((l) => ({ wert: l.id, html: l.name })), wahl.leistung.id, waehleLeistung);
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
$('#heute').textContent = !heute ? 'Heute ist geschlossen.' : min < heute[0] ? `Heute ab ${uhr(heute[0])} Uhr geöffnet.` : min < heute[1] ? `Heute bis ${uhr(heute[1])} Uhr geöffnet.` : 'Für heute ist geschlossen.';

// Team: ein Name ist gewählt, die anderen bleiben als Knöpfe stehen
const namen = [...document.querySelectorAll('[data-zeige]')];
const zeigePerson = (id) => {
  namen.forEach((k) => k.setAttribute('aria-pressed', String(k.dataset.zeige === id)));
  document.querySelectorAll('.person').forEach((p) => { p.hidden = p.id !== `person-${id}`; });
};
namen.forEach((k) => k.addEventListener('click', () => zeigePerson(k.dataset.zeige)));
zeigePerson(DATEN.team[0].id);

// Bewertungen nach Thema; am Handy erst fünf, dann alle
const wand = $('#wand'), mehr = $('#mehr');
document.querySelectorAll('[data-thema]').forEach((k, _, alle) => k.addEventListener('click', () => {
  alle.forEach((x) => x.setAttribute('aria-pressed', String(x === k)));
  const t = k.dataset.thema;
  wand.querySelectorAll('figure').forEach((f) => { f.hidden = t !== 'alle' && !f.dataset.themen.split(' ').includes(t); });
  wand.classList.toggle('kurz', t === 'alle' && !mehr.dataset.offen);
  mehr.hidden = t !== 'alle' || Boolean(mehr.dataset.offen);
}));
mehr.addEventListener('click', () => { mehr.dataset.offen = '1'; wand.classList.remove('kurz'); mehr.hidden = true; const f = wand.querySelectorAll('figure')[5]; f.tabIndex = -1; f.focus({ preventScroll: true }); });

const leiste = $('#leiste');
const sicht = new Set();
const io = new IntersectionObserver((es) => {
  es.forEach((x) => (x.isIntersecting ? sicht.add(x.target) : sicht.delete(x.target)));
  leiste.classList.toggle('ist-da', sicht.size === 0);
}, { rootMargin: '-30% 0px' });
[$('.hero'), $('#termin'), $('footer')].forEach((el) => io.observe(el));

starteSaeule($('#saeule'), $('#saeule-knopf'));
