// Alles, was der Laden später selbst ändern will, steht hier.
export const DATEN = {
  // Nummer im Format 49176..., dann öffnet die Anfrage WhatsApp. Leer = Entwurf, es wird nichts gesendet.
  whatsapp: '',
  // BEISPIELE: Preise und Dauer sind nicht vom Laden bestätigt.
  leistungen: [
    { id: 'schnitt', name: 'Haarschnitt', info: 'Schneiden und stylen', minuten: 30, preis: 25 },
    { id: 'bart', name: 'Bart', info: 'Trimmen und Konturen', minuten: 20, preis: 15 },
    { id: 'rasur', name: 'Rasur', info: 'Mit heißem Handtuch', minuten: 30, preis: 20 },
    { id: 'beides', name: 'Haare und Bart', info: 'Beides in einem Termin', minuten: 50, preis: 35 },
  ],
  // Beispielfotos aus src/beispielfotos. Ein eigenes Bild in fotos/ mit gleichem Namen ersetzt sie.
  beispielfotos: {
    start: { alt: 'Rasur mit dem Rasiermesser', seite: 'https://commons.wikimedia.org/wiki/File:Attractive_hairdresser_is_shaving_male_beard_with_the_knife.jpg' },
    laden: { alt: 'Haarschnitt mit Maschine und Kamm', seite: 'https://commons.wikimedia.org/wiki/File:Barber_cutting_hair_with_comb._Back_view_of_young_man_in_barber_shop.jpg' },
    preise: { alt: 'Maschinenschnitt am Hinterkopf', seite: 'https://commons.wikimedia.org/wiki/File:Barber_cutting_hair_with_comb._Back_view_of_man_in_barber_shop.jpg' },
  },
  // Vornamen stammen aus öffentlichen Kundenbewertungen. Der Laden muss bestätigen, wer heute dort arbeitet.
  // Foto dazu: fotos/team-<id>.jpg
  team: [
    { id: 'alaa', name: 'Alaa', zitate: [
      ['Alaa ist ein super Typ und ein sehr guter Friseur, schneide seit Jahren meine Haare nur bei ihm', 'kasanlim y.'],
      ['Ich bin schon seit mehreren Monaten Kunde beim Alaa. Seine Arbeit ist immer Top und bin immer zufrieden.', 'Memo W.'],
    ] },
    { id: 'musti', name: 'Musti', zitate: [
      ['Bester mann Musti bin immer gerne bei ihn', 'ALI'],
      ['Beste Frisur nur bei musti !!!!!', 'cadilak2'],
    ] },
    { id: 'saed', name: 'Saed', zitate: [['Super Personal, super Haarschnitt, fairer Preis! Saed bester Mann', 'Uchiha I.']] },
    { id: 'valeria', name: 'Valeria', zitate: [['Super Haar Schnitt ein Dankeschön an Valeria für die schöne Augenbraun', 'Angelo D.']] },
  ],
  // Echte Google-Bewertungen im Wortlaut (gelesen über friseurenet.de), teils gekürzt, Nachnamen abgekürzt.
  // Vor der Veröffentlichung mit Google abgleichen.
  bewertungen: [
    ['Reden bringt nichts. Einfach vorbei gehen und selbst erleben. Die machen einen affen zu einem Modell', 'fu ras'],
    ['Ich war mit meinem sechsjährigen Sohn dort. Spontan, ohne Termin. Er kam sofort dran und der Frisör war super nett und professionell.', 'Margarita B.'],
    ['Immer einen perfekten Schnitt!', 'Roland H.'],
    ['Von Tag 1 Kunde, fahre regelmäßig fast eine Stunde hin nur für haare, bart und Augenbrauen, was es mir definitiv Wert ist.', 'Gianni R.'],
    ['Ich bin seit Jahren Stammkunde bei diesen Jungs, das Problem ist nur, ich kann nicht alle zum Urlaub mitnehmen', 'EDO Umzüge'],
    ['Schnell und günstig. Kurze Wartezeiten. Gute Haarschnitte. Freundliches Personal.', 'Michael W.'],
    ['Bart Stutzen top und fairer Preis - auf jeden Fall wieder', 'Alexander S.'],
    ['Sehr nette Menschen, mein Sohn hat zum ersten Mal gesagt das er da unbedingt wieder hin möchte.', 'Salvatore C.'],
    ['Gute Jungs! Freundlich und beherrschen ihr Handwerk 1A. Außerdem sehr sauberer Laden.', 'Nick'],
    ['Ob Frisur oder Rasur hier wird man immer gut bedient.', 'Walter H.'],
    ['Ein gutes Händchen für Kinder. Mein Sohn geht sehr gerne zu den Jungs.', 'A. K.'],
    ['Besonders behutsam bei Kindern! Ganz toll', 'Hayat K.'],
  ],
  // Index = Wochentag, 0 ist Sonntag. Minuten seit Mitternacht.
  zeiten: [null, [570, 1140], [570, 1140], [570, 1140], [570, 1140], [570, 1140], [540, 1020]],
  // Heiligabend und Silvester sind nicht bekannt, deshalb dort keine Termine.
  unklar: ['12-24', '12-31'],
  vorlaufMinuten: 60,
  tageVoraus: 14,
};
