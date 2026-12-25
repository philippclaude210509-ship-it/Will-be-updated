import { DATEN } from './daten.js';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Start: die Bilder kommen von beiden Seiten zum Porträt, beim Scrollen wandert der Streifen weiter
if (!ruhig) {
  const bilder = $$('#streifen img'), mitte = (bilder.length - 1) / 2;
  gsap.from(bilder, { x: (i) => (i - mitte) * 260, duration: 1.5, ease: 'expo.out' });
  gsap.to('#streifen', { xPercent: -7, ease: 'none', scrollTrigger: { trigger: '.start', start: 'top top', end: 'bottom top', scrub: 0.6 } });
}

// Wie viel Zeit haben Sie?
const zahl = $('#zahl'), stand = { min: 60 };
function zeigeZeit(min) {
  $$('.zeit__gruppe').forEach((g) => { g.hidden = Number(g.dataset.minuten) !== min; });
  gsap.to(stand, { min, duration: ruhig ? 0 : 0.7, ease: 'power3.out', overwrite: true, onUpdate: () => { zahl.textContent = Math.round(stand.min); zahl.style.backgroundPosition = `50% ${stand.min}%`; } });
  if (!ruhig) gsap.from(`.zeit__gruppe[data-minuten="${min}"] .passt`, { y: 18, opacity: 0, duration: 0.45, stagger: 0.05, ease: 'power2.out', clearProps: 'all' });
}
$$('input[name="minuten"]').forEach((i) => i.addEventListener('change', () => zeigeZeit(Number(i.value))));
zeigeZeit(Number($('input[name="minuten"]:checked').value));

// Türen: gehen einmal von selbst auf, danach per Knopf
$$('.tuer').forEach((t, i) => {
  const wand = $('.tuer__wand', t), knopf = $('.tuer__knopf', t);
  const stelle = (auf) => {
    knopf.setAttribute('aria-expanded', String(auf)); knopf.textContent = auf ? 'Tür schließen' : 'Tür öffnen'; knopf.setAttribute('aria-label', `${knopf.textContent}: ${knopf.dataset.name}`);
    gsap.to(wand, { xPercent: auf ? (i ? 101 : -101) : 0, autoAlpha: 1, duration: ruhig ? 0 : 1.3, ease: 'power3.inOut', overwrite: true });
  };
  stelle(false);
  knopf.addEventListener('click', () => { warte?.kill(); stelle(knopf.getAttribute('aria-expanded') !== 'true'); });
  const warte = ScrollTrigger.create({ trigger: t, start: 'center 62%', once: true, onEnter: () => stelle(true) });
});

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
  // In der Vorschau bleibt der Empfänger leer: WhatsApp und Mailprogramm fragen dann, an wen es gehen soll.
  const mail = e.submitter?.value === 'mail';
  const url = mail
    ? `mailto:${LIVE ? DATEN.email : ''}?subject=${encodeURIComponent('Terminanfrage')}&body=${encodeURIComponent(text)}`
    : `https://wa.me/${LIVE ? DATEN.whatsapp : ''}?text=${encodeURIComponent(text)}`;
  const link = $('#vorschau-link');
  link.href = url; link.textContent = mail ? 'E-Mail öffnen' : 'WhatsApp öffnen';
  $('#vorschau-text').textContent = text; vorschau.hidden = false; vorschau.focus();
  if (LIVE) mail ? location.assign(url) : window.open(url, '_blank', 'noopener');
});

const leiste = $('#leiste'), sicht = new Set();
const io = new IntersectionObserver((es) => { es.forEach((x) => (x.isIntersecting ? sicht.add(x.target) : sicht.delete(x.target))); leiste.classList.toggle('ist-da', sicht.size === 0); }, { rootMargin: '-30% 0px' });
[$('.start'), $('#termin'), $('#kontakt')].forEach((el) => io.observe(el));
zeigeListe();
$$('.bereich').forEach((d) => d.addEventListener('toggle', () => ScrollTrigger.refresh()));
