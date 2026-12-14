"""Zone 1 – Meadow (Wiese)."""
from skizze import Kreatur

ZONE = "Zone 1 · Meadow"


def sheep():
    k = Kreatur("Sheep", ZONE, "Vierbeiner · läuft, grast, schnüffelt",
                dict(wolle="#F3EFE6", wolle_hell="#FBF9F4", wolle_mittel="#E9E3D7", wolle_schatten="#DCD4C5",
                     gesicht="#E5C59E", gesicht_schatten="#D3AE84", schnauze="#EED6B5", ohr_innen="#E8A99A",
                     nase="#6E5038", maul="#4E3828", huf="#6E5038", huf_dunkel="#523C2A",
                     auge="#1B1918", iris="#6B4530", glanz="#FFFFFF"),
                "Roblox-Klötzchen-Stil wie die Vorlage: großer Wollblock mit aufgesetzten Wollplatten "
                "in 4 Weißtönen (keine Rauschtextur, klare Flächen, Platten stehen 0,25 vor). "
                "Wolle reicht als 'Hose' über die Oberschenkel, darunter kurze hellbraune Beine mit "
                "dunklen Hufen. Kopf: Wollkappe mit Stirnfransen, vorstehende Schnauze mit Nüstern + Maul, "
                "Augen mit Iris und weißem Glanzpunkt, Ohren waagrecht mit rosa Innenseite. "
                "Schwanz flach hinten am Po. Ohren wackeln, Kopf senkt sich zum Grasen.")
    # --- Beine -------------------------------------------------------
    for y, n in (((-4.75, -3), "F"), ((3, 4.75), "B")):
        leg = "Leg_*" + n
        k.b(leg, (2, 3.75), y, (0.75, 3), "gesicht", sym=True)
        k.b(leg, (2, 3.75), (y[1] - 0.25, y[1]), (0.75, 3), "gesicht_schatten", sym=True)
        k.b(leg, (2, 3.75), y, (0, 0.75), "huf", sym=True)
        k.b(leg, (2, 3.75), y, (0, 0.25), "huf_dunkel", sym=True)
        k.b(leg, (2.75, 3), (y[0], y[0] + 0.25), (0, 0.75), "huf_dunkel", sym=True)  # Hufspalt
        # Woll-Hose
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (2.5, 4), "wolle_mittel", sym=True)
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (2.5, 2.75), "wolle_schatten", sym=True)
    # --- Körper ------------------------------------------------------
    k.b("Body", (-4.5, 4.5), (-5.5, 5.5), (3, 9.75), "wolle")
    k.b("Body", (-4, 4), (-5, 5), (2.5, 3), "wolle_schatten")
    k.b("Body", (-4, 4), (-5, 5), (9.75, 10.5), "wolle")
    k.b("Body", (-3.5, 3.5), (-6.25, -5.5), (3.5, 8.5), "wolle")      # Brustlatz
    k.b("Body", (-3.5, 3.5), (-6.25, -5.5), (3.5, 4.25), "wolle_schatten")
    k.b("Body", (-4, 4), (5.5, 6), (3.5, 9.25), "wolle")              # Po
    # abgerundete Kanten (Stufen statt scharfer Ecken)
    for sx in (1, -1):
        x = (4, 4.5) if sx > 0 else (-4.5, -4)
        k.e(x, (-5.5, -5), (3, 9.75)); k.e(x, (5, 5.5), (3, 9.75))
        k.e(x, (-5.5, 5.5), (9.25, 9.75))
    k.e((-4.5, 4.5), (-5.5, -5), (9.25, 9.75)); k.e((-4.5, 4.5), (5, 5.5), (9.25, 9.75))
    k.b("Body", (-3.5, 3.5), (-4.5, 4.5), (10.5, 10.75), "wolle")
    # Wollbüschel: unregelmäßige Klötzchen in 4 Tönen, stehen 0,25 vor
    tone = ["wolle_hell", "wolle", "wolle_mittel", "wolle_hell", "wolle_schatten", "wolle"]
    seite = [((-4.75, -3), (3.25, 5)), ((-2.75, -0.75), (3.5, 5.25)), ((-0.5, 1.75), (3.25, 4.75)), ((2, 4.5), (3.5, 5.5)),
             ((-4.25, -2.25), (5.5, 7.25)), ((-2, 0.5), (5.5, 7.5)), ((0.75, 2.5), (5, 7)), ((2.75, 4.75), (5.75, 7.5)),
             ((-4.5, -2.75), (7.5, 9)), ((-2.5, -0.5), (7.75, 9.25)), ((-0.25, 2), (7.25, 9)), ((2.25, 4.25), (7.75, 9.25))]
    for i, (y, z) in enumerate(seite):
        c = tone[(i * 5 + 2) % 6]
        if z[0] < 5:
            c = ["wolle_mittel", "wolle_schatten", "wolle_mittel", "wolle_schatten"][i % 4]
        k.b("Body", (4.5, 4.75), y, z, c, sym=True)
    oben = [((-3.25, -1.25), (-4.25, -2)), ((-1, 1), (-4.5, -2.5)), ((1.25, 3.25), (-4, -1.75)),
            ((-3.5, -1.5), (-1.5, 0.75)), ((-1.25, 0.75), (-2, 0.25)), ((1, 3.25), (-1.25, 1)),
            ((-3.25, -1), (1.25, 3.5)), ((-0.75, 1.5), (0.75, 3)), ((1.75, 3.5), (1.5, 4)), ((-2.5, 0.25), (3.75, 4.75))]
    for i, (x, y) in enumerate(oben):
        k.b("Body", x, y, (10.75, 11), tone[(i * 2 + 1) % 6] if i % 3 else "wolle_hell")
    # Platten an Brust und Po
    k.b("Body", (-2.75, -0.5), (-6.5, -6.25), (5.25, 7.5), "wolle_hell")
    k.b("Body", (-0.25, 2.5), (-6.5, -6.25), (6, 8), "wolle")
    k.b("Body", (0.5, 3), (-6.5, -6.25), (4.25, 5.75), "wolle_mittel")
    k.b("Body", (-3.25, -1), (-6.5, -6.25), (3.75, 5), "wolle_mittel")
    k.b("Body", (-3.25, -1), (6, 6.25), (4, 6.25), "wolle_mittel")
    k.b("Body", (1.5, 3.25), (6, 6.25), (6.5, 8.5), "wolle_hell")
    k.b("Body", (1, 3.5), (6, 6.25), (3.75, 5.75), "wolle_schatten")
    # --- Kopf --------------------------------------------------------
    k.b("Head", (-2.25, 2.25), (-9.25, -5.25), (6.5, 10.5), "gesicht")
    k.b("Head", (-2.25, 2.25), (-9.25, -5.25), (6.5, 7), "gesicht_schatten")
    k.b("Head", (-1.5, 1.5), (-10.25, -9.25), (6.5, 8.75), "schnauze")
    k.b("Head", (-1.5, 1.5), (-10.25, -9.25), (6.5, 6.75), "gesicht_schatten")
    k.b("Head", (-1, -0.25), (-10.25, -10), (7.75, 8.25), "nase")
    k.b("Head", (0.25, 1), (-10.25, -10), (7.75, 8.25), "nase")
    k.b("Head", (-0.25, 0.25), (-10.25, -10), (7.25, 8), "maul")
    k.b("Head", (-0.75, 0.75), (-10.25, -10), (7, 7.25), "maul")
    k.b("Head", (-1.5, 1.5), (-10.25, -9.25), (8.5, 8.75), "gesicht")
    # Augen (Front + um die Ecke)
    k.b("Head", (0.75, 2), (-9.25, -9), (8.75, 9.75), "auge", sym=True)
    k.b("Head", (1.25, 2), (-9.25, -9), (8.75, 9.25), "iris", sym=True)
    k.b("Head", (1, 1.25), (-9.25, -9), (9.5, 9.75), "glanz", sym=True)
    k.b("Head", (2, 2.25), (-9.25, -8.5), (8.75, 9.75), "auge", sym=True)
    k.b("Head", (2, 2.25), (-9, -8.75), (9.5, 9.75), "glanz", sym=True)
    # Wollkappe + Fransen
    k.b("Head", (-2.75, 2.75), (-9, -5), (10.25, 11.5), "wolle")
    k.b("Head", (-2.5, 2.5), (-9.75, -9), (10.25, 11), "wolle_hell")
    k.b("Head", (-1.5, 0), (-9.75, -9), (10, 10.25), "wolle_hell")
    k.b("Head", (1, 2), (-9.75, -9), (10, 10.25), "wolle_mittel")
    k.b("Head", (2.5, 2.75), (-8.75, -5.5), (9.25, 10.25), "wolle_mittel", sym=True)
    k.b("Head", (-1.5, 1.5), (-8.25, -6), (11.5, 12), "wolle_hell")
    k.b("Head", (0.5, 2.5), (-6, -5), (11.5, 11.75), "wolle_mittel")
    # Ohren
    k.b("Ear_*", (2.75, 4.5), (-7.75, -6.75), (9, 9.75), "gesicht", sym=True)
    k.b("Ear_*", (3, 4.25), (-8, -7.75), (9.25, 9.5), "ohr_innen", sym=True)
    k.b("Ear_*", (2.75, 4.5), (-7.75, -6.75), (9, 9.25), "gesicht_schatten", sym=True)
    # Schwanz
    k.b("Tail", (-1, 1), (6.25, 7), (5.5, 8.5), "wolle_hell")
    k.b("Tail", (-1, 1), (6.25, 7), (5.5, 6), "wolle_schatten")
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -5.5, 8.5), "Root")
    k.pv("Leg_*F_Pivot", (2.875, -3.875, 3.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (2.875, 3.875, 3.5), "Root", sym=True)
    k.pv("Ear_*_Pivot", (2.75, -7.25, 9.375), "Head_Pivot", sym=True)
    k.pv("Tail_Pivot", (0, 6.25, 8.25), "Root")
    return k


def bunny():
    k = Kreatur("Bunny", ZONE, "Hüpfer · hoppelt, schnuppert, Ohren zucken",
                dict(fell="#D8B48A", creme="#F5E6D3", rosa="#E89B9B", auge="#1B1918"),
                "Sitzende Haltung: großer Hinterschenkel, kurze Vorderbeine. Ohren lang und "
                "aufrecht mit rosa Innenfläche vorne. Hüpfen = Hinterbeine strecken, Root heben.")
    k.b("Leg_*B", (3, 4.5), (0, 4.5), (0.5, 4), "fell", sym=True)
    k.b("Leg_*B", (2.5, 4.5), (-1.5, 4), (0, 0.5), "creme", sym=True)
    k.b("Leg_*F", (1.5, 3), (-3.5, -2), (0.5, 3), "fell", sym=True)
    k.b("Leg_*F", (1.5, 3), (-4, -2), (0, 0.5), "creme", sym=True)
    k.b("Body", (-3.5, 3.5), (-3, 4.5), (1.5, 7), "fell")
    k.b("Body", (-2.5, 2.5), (-3.5, -2.5), (2, 6), "creme")
    k.b("Head", (-3, 3), (-7, -2), (5.5, 10.5), "fell")
    k.b("Head", (-1.5, 1.5), (-7.5, -6.5), (5.5, 7.5), "creme")
    k.b("Head", (-0.5, 0.5), (-8, -7.5), (7, 7.5), "rosa")
    k.b("Head", (1.5, 3), (-7, -6), (8, 9), "auge", sym=True)
    k.b("Ear_*", (0.5, 2), (-4, -3), (10.5, 15.5), "fell", sym=True)
    k.b("Ear_*", (1, 1.5), (-4, -3.5), (11, 15), "rosa", sym=True)
    k.b("Tail", (-1, 1), (4.5, 6), (3, 5), "creme")
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -3, 6.5), "Root")
    k.pv("Ear_*_Pivot", (1.25, -3.5, 10.5), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", (2.25, -2.75, 3), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (3.75, 2, 4), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 4.5, 4), "Root")
    return k


def bee():
    k = Kreatur("Bee", ZONE, "Flieger · schwebt immer, Flügel schwirren",
                dict(gelb="#F6C828", streifen="#1E1E24", fluegel="#C9F2FF~", stachel="#2C2C34"),
                "Schwebt dauerhaft: Unterkante Z = 3 (kein Bodenkontakt). Flügel sind dünne "
                "durchsichtige Platten (Alpha 0,65), Pivot an der Flügelwurzel – schnelles Schlagen "
                "um die Y-Achse. Hinterleib leicht wippen.")
    k.b("Body", (-2.5, 2.5), (-1, 6), (4, 9), "gelb")
    k.b("Body", (-2.5, 2.5), (0.5, 1.5), (4, 9), "streifen")
    k.b("Body", (-2.5, 2.5), (3, 4), (4, 9), "streifen")
    k.b("Body", (-2, 2), (-2.5, -1), (4.5, 8.5), "streifen")
    k.b("Body", (-1.5, 1.5), (6, 7), (5, 8), "gelb")
    k.b("Stinger", (-0.5, 0.5), (7, 8.5), (6, 7), "stachel")
    k.b("Head", (-2.5, 2.5), (-6, -2.5), (5, 9.5), "gelb")
    k.b("Head", (1.5, 2.5), (-6, -4.5), (7, 8.5), "streifen", sym=True)
    k.b("Head", (-1, 1), (-6, -5.5), (5.5, 6), "streifen")
    k.b("Antenna_*", (0.5, 1), (-5, -4.5), (9.5, 11.5), "streifen", sym=True)
    k.b("Antenna_*", (0.5, 1.5), (-5.5, -4.5), (11.5, 12), "streifen", sym=True)
    k.b("Wing_*", (2, 6.5), (-1.5, 2.5), (9, 9.5), "fluegel", sym=True)
    k.b("Wing_*", (2, 5), (2.5, 4.5), (9, 9.5), "fluegel", sym=True)
    for i, y in enumerate(((-2, -1.5), (0, 0.5), (2, 2.5))):
        k.b(f"Leg_*{i+1}", (1, 1.5), y, (3, 4), "streifen", sym=True)
    k.pv("Root", (0, 1, 6.5), "–")
    k.pv("Head_Pivot", (0, -2.5, 7), "Root")
    k.pv("Wing_*_Pivot", (2, 0.5, 9), "Root", sym=True)
    k.pv("Stinger_Pivot", (0, 6, 6.5), "Root")
    k.pv("Antenna_*_Pivot", (0.75, -4.75, 9.5), "Head_Pivot", sym=True)
    return k


def frog():
    k = Kreatur("Frog", ZONE, "Hüpfer · springt, bläht Kehle",
                dict(gruen="#58B947", ruecken="#3C8E32", bauch="#B8E994", auge="#FFD13B", pupille="#151515"),
                "Breiter flacher Körper, Kopf ist mit dem Körper verschmolzen (Head_Pivot nur für Nicken). "
                "Glubschaugen oben auf dem Kopf. Sprung: Hinterbeine strecken.")
    k.b("Leg_*B", (4, 5.5), (0.5, 4.5), (0.5, 3.5), "gruen", sym=True)
    k.b("Leg_*B", (4, 6.5), (-1.5, 2), (0, 0.5), "gruen", sym=True)
    k.b("Leg_*F", (3, 4.5), (-4.5, -3), (0.5, 2.5), "gruen", sym=True)
    k.b("Leg_*F", (3, 5.5), (-5.5, -3), (0, 0.5), "gruen", sym=True)
    k.b("Body", (-4, 4), (-3, 4.5), (1, 5), "gruen")
    k.b("Body", (-3.5, 3.5), (-2.5, 4.5), (4.5, 5), "ruecken")
    k.b("Body", (-3, 3), (-3.5, -2.5), (1.5, 4), "bauch")
    k.b("Body", (1, 2.5), (0, 1.5), (4.5, 5.5), "ruecken", sym=True)
    k.b("Body", (-1, 1), (2.5, 3.5), (4.5, 5.5), "ruecken")
    k.b("Head", (-4.5, 4.5), (-7.5, -2.5), (2, 5.5), "gruen")
    k.b("Head", (-4, 4), (-7.5, -3), (2, 3), "bauch")
    k.b("Head", (-4.5, 4.5), (-7.5, -2.5), (3, 3.5), "ruecken")
    k.e((-4.5, 4.5), (-7.5, -7), (3, 3.5))
    k.b("Head", (2, 4.5), (-6.5, -4), (5.5, 7.5), "auge", sym=True)
    k.b("Head", (3, 4), (-6.5, -6), (6, 7), "pupille", sym=True)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -2.5, 3.5), "Root")
    k.pv("Leg_*F_Pivot", (3.75, -3.75, 2.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (4.75, 2.5, 3.5), "Root", sym=True)
    return k


ALLE = [sheep, bunny, bee, frog]
