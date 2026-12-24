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
  // Index = Wochentag, 0 ist Sonntag. Minuten seit Mitternacht.
  zeiten: [null, [570, 1140], [570, 1140], [570, 1140], [570, 1140], [570, 1140], [540, 1020]],
  vorlaufMinuten: 60,
  tageVoraus: 14,
};
