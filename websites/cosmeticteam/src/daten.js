// Alles, was das Studio später selbst ändern will, steht hier.
// Texte und Preise: www.cosmeticteam-endersbach.de, abgerufen im Dezember 2026.
export const DATEN = {
  // ---- Vom Studio ausfüllen lassen. Solange hier etwas fehlt, baut `npm run live` nicht. ----
  // Beispiel: [['Montag bis Freitag', '9:00 bis 18:00'], ['Samstag', 'geschlossen']]
  oeffnungszeiten: [],
  // USt-IdNr. (DE und 9 Ziffern). Hat das Studio keine, hier 'keine' eintragen.
  ustId: '',
  // Name und Anschrift der Firma, bei der die Website liegt, für die Datenschutzerklärung.
  hoster: '',
  // Auf true setzen, sobald das Studio es bestätigt hat.
  bestaetigt: {
    'Fotos dürfen verwendet werden, auch das Porträt': false,
    'Preise und Behandlungen sind aktuell': false,
    'Raumnamen passen zu den Fotos': false,
    'Anfragen dürfen per WhatsApp und E-Mail kommen': false,
    'Impressum und Datenschutz sind geprüft': false,
  },
  // ---- Kontakt, von der bisherigen Website ----
  domain: 'https://www.cosmeticteam-endersbach.de/',
  whatsapp: '491703421593',
  email: 'info@cosmeticteam-endersbach.de',
  // Jede Behandlung: name, text, preise als [Dauer oder Zusatz, Preis]
  bereiche: [
    { id: 'aging', name: 'Anti-Aging', gruppen: [
      { behandlungen: [
        { name: 'Soft-Needling', text: 'Neu im Studio. Verbessert die Haut punktgenau, ohne sie zu verletzen.', preise: [['60 Minuten', '159 €']] },
        { name: 'Faden-Lifting ohne Nadeln', text: 'Neu im Studio. Flüssige Seidenprotein-Fasern, schmerzlos aufgetragen.', preise: [['70 Minuten', '259 €']] },
        { name: '24/7 sono solution', text: 'Wirkstoffe von Kleanthous, abgestimmt auf Ihren Hauttyp, mit Ultraschall und Farblicht.', preise: [['60 Minuten', '139 €']] },
        { name: 'SkinTone sono beauty lifting', text: 'Regenerationskur für Gesicht, Hals, Dekolleté und Hände. Die Kur enthält Heimpflege im Wert von 230 €.', preise: [['Einzeln', '259 €'], ['Kur, 6 x 90 Minuten', '1.495 €']] },
      ] },
    ] },
    { id: 'gesicht', name: 'Gesicht', gruppen: [
      { behandlungen: [
        { name: 'Basic Gesichtsbehandlung', text: 'Reinigen, Peelen, Augenbrauen-Korrektur, Maske, Tagespflege.', preise: [['60 Minuten', 'ab 89 €']] },
        { name: 'Verwöhnbehandlung', text: 'Dazu eine entspannende Massage für Gesicht und Dekolleté.', preise: [['90 Minuten', 'ab 99 €']] },
        { name: 'Anti-Aging Express', text: 'Frischt das Hautbild zwischendurch auf, mit Ampulle und Ultraschall.', preise: [['30 Minuten', '79 €']] },
        { name: 'Green Peel', text: 'Kräuterpeeling mit 11 ausgewählten Kräutern aus biologischem Anbau.', preise: [['60 Minuten', '149 €'], ['80 Minuten, mit Hyaluron-Vlies', '169 €']] },
        { name: 'Fruchtsäure-Behandlung', text: 'Bei Akne und zur Hautauffrischung, mit Hautanalyse und Massage.', preise: [['70 Minuten', 'ab 149 €']] },
        { name: 'MAN Balance', text: 'Für Männer, mit Massage für Gesicht und Nacken.', preise: [['90 Minuten', 'ab 99 €']] },
        { name: 'Teenager-Behandlung', text: 'Reinigen, Peelen, Maske, Tagespflege.', preise: [['60 Minuten', 'ab 89 €']] },
      ] },
      { titel: 'Augen und Make-up', klein: [['Wimpernwelle', '75 €'], ['Wimpernwelle während der Behandlung', '69 €'], ['Wimpern färben', '22 €'], ['Augenbrauen färben', 'ab 22 €'], ['Augenbrauen-Korrektur', 'ab 10 €'], ['Tages-Make-up', '49 €'], ['Abend-Make-up', '59 €']] },
      { titel: 'Extras zur Behandlung', klein: [['Sauerstoff-Maske', '30 €'], ['Collagen-Vlies-Maske', '30 €'], ['Ampulle mit Ultraschall', 'ab 40 €'], ['Augenmaske', 'ab 15 €'], ['Lippenmaske', 'ab 15 €'], ['Aquabration', 'ab 20 €'], ['Ultraschall', 'ab 20 €']] },
    ] },
    { id: 'koerper', name: 'Körper, Hände, Füße', gruppen: [
      { behandlungen: [
        { name: 'Wolke 7', text: 'Fußbad, Peeling, Fußpflege, Massage und Packung.', preise: [['65 Minuten', '79 €']] },
        { name: 'Fußreflexzonen-Massage', text: 'Auf Wunsch mit Edelsteinen.', preise: [['45 Minuten', '59 €']] },
        { name: 'Basic Fußpflege', text: 'Auf Wunsch mit Lack oder French-Lack.', preise: [['30 Minuten', 'ab 52 €'], ['Mit Lack', 'ab 58 €'], ['Mit French-Lack', 'ab 63 €']] },
        { name: 'Maniküre', text: 'Basic oder mit Peeling und Paraffinbad oder Spezial-Maske.', preise: [['Basic', '35 €'], ['Basic mit Lack', 'ab 48 €'], ['45 Minuten, mit Peeling', '69 €']] },
        { name: 'Basische Figur- und Cellulitebehandlung', text: 'Mit Peeling.', preise: [['Einzeln', '52 €'], ['10er-Abo', '470 €']] },
        { name: 'Ohrkerzen', text: 'Zur Tiefenentspannung.', preise: [['30 Minuten', '35 €']] },
      ] },
      { titel: 'Haare entfernen, mit Wachs oder Sugaring', klein: [['Oberlippe', 'ab 16 €'], ['Kinn', 'ab 16 €'], ['Achseln', 'ab 19 €'], ['Bikini-Zone', 'ab 19 €'], ['Intim komplett', '39 €'], ['Beine bis Knie', 'ab 37 €'], ['Oberschenkel', 'ab 29 €'], ['Beine komplett', 'ab 52 €'], ['Brust', 'ab 39 €'], ['Rücken', 'ab 39 €'], ['Brust und Rücken', 'ab 71 €']] },
    ] },
  ],
  // Bilderstreifen im Start, das Porträt steht in der Mitte
  streifen: [
    { bild: 'empfang', b: 800, h: 533, text: 'Empfang mit Holzstapel' },
    { bild: 'birken', b: 800, h: 480, text: 'Beleuchtete Birkenstämme im Flur' },
    { bild: 'portraet', b: 800, h: 533, text: 'Lachende Frau mit langen roten Haaren am Tisch auf der Terrasse' },
    { bild: 'ruheraum', b: 800, h: 577, text: 'Behandlungsraum mit Liegestuhl' },
    { bild: 'sessel', b: 800, h: 533, text: 'Zwei graue Sessel mit Fell' },
  ],
  // Zuordnung der Raumnamen zu den Fotos ist aus der Reihenfolge der alten Galerie geschlossen, bitte bestätigen lassen.
  tueren: [
    { id: 'glueck', name: 'Glückszeit', schild: 'schildglueck', bild: 'glueckszeit', b: 800, h: 533, text: 'Liege vor dem großen Fenster' },
    { id: 'sonne', name: 'Sonnenreich', schild: 'schildsonne', bild: 'sonnenreich', b: 719, h: 600, text: 'Behandlungsstuhl im Tageslicht' },
  ],
};
