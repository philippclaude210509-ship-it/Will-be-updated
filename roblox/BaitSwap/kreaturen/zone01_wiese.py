"""Zone 1 – Meadow (Wiese)."""
from skizze import Kreatur
from teile import auge, flecken, halm, bausch

ZONE = "Zone 1 · Meadow"


def sheep():
    k = Kreatur("Sheep", ZONE, "Vierbeiner · läuft, grast, schnüffelt",
                dict(wolle="#F3EFE6^", wolle_hell="#FBF9F4^", wolle_mittel="#E9E3D7^", wolle_schatten="#DCD4C5^",
                     gesicht="#E5C59E", gesicht_schatten="#D3AE84", schnauze="#EED6B5", braue="#C99B6E",
                     ohr_innen="#E8A99A", nase="#6E5038!", maul="#4E3828!", huf="#6E5038", huf_dunkel="#523C2A",
                     auge="#1B1918!", iris="#6B4530!", glanz="#FFFFFF!"),
                "Wolle mit starker Pixel-Textur (4 Weißtöne × 7 Stufen). Runder Wollkörper aus Stufen, "
                "darauf ~45 Wollbüschel, jedes leicht schräg (3–7°) angesetzt – dadurch wirkt die Wolle "
                "flauschig und unregelmäßig. Kopf in der Grundpose 6° gesenkt, Stirnlocken fallen schräg nach "
                "vorne, Ohren hängen 25° nach unten und 15° nach hinten. Schwanz steht 20° ab. Gesicht mit "
                "Brauen, Wangen, Nasenrücken, Nüstern, Maul, Augen mit Iris + Glanz. Beine: Wollhose, "
                "Knie-Manschette, Huf mit Spalt.")
    # --- Beine -------------------------------------------------------
    for y, n in (((-4.75, -3), "F"), ((3, 4.75), "B")):
        leg = "Leg_*" + n
        k.b(leg, (2, 3.75), y, (0.75, 3), "gesicht", sym=True)
        k.b(leg, (2, 3.75), (y[1] - 0.25, y[1]), (0.75, 3), "gesicht_schatten", sym=True)
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (1.5, 2), "gesicht_schatten", sym=True)  # Knie
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (0, 0.75), "huf", sym=True)
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (0, 0.25), "huf_dunkel", sym=True)
        k.b(leg, (2.75, 3), (y[0] - 0.25, y[0]), (0, 0.75), "huf_dunkel", sym=True)
        k.b(leg, (1.5, 4.25), (y[0] - 0.5, y[1] + 0.5), (2.5, 4.25), "wolle_mittel", sym=True)
        k.b(leg, (1.75, 4), (y[0] - 0.25, y[1] + 0.25), (2.25, 2.5), "wolle_schatten", sym=True)
    # --- Wollkörper (abgerundet aus Stufen) --------------------------
    k.b("Body", (-4.25, 4.25), (-5.25, 5.25), (3.25, 9.75), "wolle")
    k.b("Body", (-4.5, 4.5), (-4.5, 4.5), (3.75, 9.25), "wolle")
    k.b("Body", (-3.75, 3.75), (-5.75, 5.75), (3.75, 9.25), "wolle")
    k.b("Body", (-3.75, 3.75), (-4.5, 4.5), (2.75, 10.25), "wolle")
    k.b("Body", (-3, 3), (-3.75, 3.75), (10.25, 10.5), "wolle_hell")
    k.b("Body", (-3.25, 3.25), (-4, 4), (2.5, 2.75), "wolle_schatten")
    import random
    rnd = random.Random(7)
    tone = ["wolle", "wolle_hell", "wolle_mittel", "wolle_hell", "wolle"]
    def rw():
        return rnd.choice([-7, -5, -3, 3, 5, 7])
    nr = [0]
    def bs(c, size, n, col=None):
        nr[0] += 1
        col = col or rnd.choice(tone)
        if n[1] == "z":
            rot = (rw(), rw(), rnd.choice([0, 5, -5]))
        elif n[1] == "x":
            rot = (rnd.choice([0, 4, -4]), rw(), rw())
        else:
            rot = (rw(), rnd.choice([0, 4, -4]), rw())
        size = (size[0] + rnd.choice([-0.5, -0.25, 0, 0.25, 0.5]), size[1] + rnd.choice([-0.5, -0.25, 0, 0.25]))
        bausch(k, f"Wolle#{nr[0]}", c, size, n, col, rot=rot, dicke=rnd.choice([0.75, 1]), tief=0.5)
    for sx in (1, -1):
        for yy in (-3.75, -1.25, 1.25, 3.75):
            for zz in (4.5, 6.5, 8.5):
                if zz == 4.5 and abs(yy) > 3:
                    continue
                bs((4.5 * sx, yy + rnd.choice([-0.25, 0, 0.25]), zz), (2.25, 2), ("+x" if sx > 0 else "-x"),
                   "wolle_schatten" if zz < 5 else None)
    for xx in (-2.5, 0, 2.5):
        for yy in (-3.5, -1.25, 1, 3.25):
            bs((xx + rnd.choice([-0.25, 0, 0.25]), yy, 10.25), (2.25, 2.25), "+z", None)
    for xx in (-2.25, 0.25, 2.5):
        bs((xx, -5.75, 5.25), (2, 2), "-y")
    bs((-1, -5.75, 7.5), (2.25, 2), "-y", "wolle_hell")
    bs((1.75, -5.75, 7.75), (1.75, 1.75), "-y")
    for xx in (-2.25, 0, 2.25):
        for zz in (5, 7.5):
            bs((xx, 5.75, zz), (2, 2), "+y")
    # --- Kopf --------------------------------------------------------
    H = "Head"
    k.b(H, (-2.25, 2.25), (-9.25, -5.25), (6.5, 10.5), "gesicht")
    k.e((2, 2.25), (-9.25, -9), (6.5, 10.5), sym=True)
    k.b(H, (-2.25, 2.25), (-9, -5.25), (6.5, 7), "gesicht_schatten")
    k.b(H, (2.25, 2.5), (-8.75, -6.75), (6.75, 8.25), "gesicht", sym=True)          # Wangen
    k.b(H, (-1.5, 1.5), (-10.25, -9.25), (6.5, 8.5), "schnauze")
    k.b(H, (-1.25, 1.25), (-10.5, -10.25), (6.75, 8.25), "schnauze")
    k.b(H, (-0.75, 0.75), (-10, -9.25), (8.5, 9.25), "schnauze")                   # Nasenrücken
    k.b(H, (-1.5, 1.5), (-10.25, -9.25), (6.5, 6.75), "gesicht_schatten")
    k.b(H, (-1.25, 1.25), (-9.75, -8), (6.25, 6.5), "gesicht_schatten")             # Kinn
    k.b(H, (-1, -0.25), (-10.5, -10.25), (7.75, 8.25), "nase")
    k.b(H, (0.25, 1), (-10.5, -10.25), (7.75, 8.25), "nase")
    k.b(H, (-0.25, 0.25), (-10.5, -10.25), (7.25, 8), "maul")
    k.b(H, (-0.75, 0.75), (-10.5, -10.25), (7, 7.25), "maul")
    k.b(H, (0.75, 2), (-9.25, -9), (8.5, 9.75), "auge", sym=True)
    k.b(H, (1.25, 2), (-9.25, -9), (8.5, 9.25), "iris", sym=True)
    k.b(H, (0.75, 1), (-9.25, -9), (9.5, 9.75), "glanz", sym=True)
    k.b(H, (2, 2.25), (-9, -8.25), (8.5, 9.75), "auge", sym=True)
    k.b(H, (0.5, 2.25), (-9.5, -9), (9.75, 10.25), "braue", sym=True)               # Brauen (3D)
    # Wollkappe
    k.b(H, (-2.75, 2.75), (-8.75, -5), (10.25, 11.5), "wolle")
    k.b(H, (2.5, 2.75), (-8.5, -5.5), (9.25, 10.25), "wolle_mittel", sym=True)
    k.b("Stirnlocke#1", (-2, 0.25), (-10, -8.5), (10.25, 11.25), "wolle_hell")
    k.dreh("Stirnlocke#1", (18, 0, 6), um=(-0.75, -8.5, 11), eltern="Head")
    k.b("Stirnlocke#2", (0.25, 2.25), (-9.75, -8.5), (10.5, 11.25), "wolle")
    k.dreh("Stirnlocke#2", (12, -8, -10), um=(1.25, -8.5, 11), eltern="Head")
    k.b("Schopf#1", (-1.25, 1), (-8, -6.25), (11.25, 12.25), "wolle_hell")
    k.dreh("Schopf#1", (-8, 12, 0), um=(0, -7, 11.5), eltern="Head")
    k.b("Schopf#2", (-2.5, -0.75), (-6.75, -5.25), (11.25, 12), "wolle_mittel")
    k.dreh("Schopf#2", (6, -10, 8), um=(-1.5, -6, 11.5), eltern="Head")
    k.dreh(H, (6, 0, 0))
    # Ohren (hängend, nach hinten)
    k.b("Ear_*", (2.5, 4.75), (-7.75, -6.75), (9, 9.75), "gesicht", sym=True)
    k.b("Ear_*", (4.75, 5.25), (-7.5, -7), (9.125, 9.625), "gesicht", sym=True)
    k.b("Ear_*", (2.75, 4.5), (-8, -7.75), (9.25, 9.5), "ohr_innen", sym=True)
    k.b("Ear_*", (2.5, 4.75), (-7.75, -6.75), (9, 9.25), "gesicht_schatten", sym=True)
    k.dreh("Ear_*", (0, 25, 15), sym=True)
    # Schwanz
    k.b("Tail", (-1, 1), (6, 7), (5.5, 8.5), "wolle_hell")
    k.b("Tail", (-0.75, 0.75), (7, 7.25), (6, 8), "wolle")
    k.b("Tail", (-1, 1), (6, 7), (5.5, 6), "wolle_schatten")
    k.dreh("Tail", (20, 0, 0))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -5.5, 8.5), "Root")
    k.pv("Leg_*F_Pivot", (2.875, -3.875, 3.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (2.875, 3.875, 3.5), "Root", sym=True)
    k.pv("Ear_*_Pivot", (2.5, -7.25, 9.375), "Head_Pivot", sym=True)
    k.pv("Tail_Pivot", (0, 6, 8.25), "Root")
    return k


def bunny():
    k = Kreatur("Bunny", ZONE, "Hüpfer · hoppelt, schnuppert, Ohren zucken",
                dict(fell="#D8B48A", fell_hell="#E4C6A0", fell_schatten="#C49C70", creme="#F5E6D3",
                     creme_schatten="#E6D2B8", rosa="#E89B9B", rosa_dunkel="#D98282", maul="#8A5A4A",
                     auge="#1B1918", iris="#4A3428", glanz="#FFFFFF"),
                "Wie die Vorlage aufrecht sitzend: großer Kopf oben, kräftige Hinterschenkel, "
                "dünne gerade Vorderbeine. Creme: Schnauze/Wangen, Bauch, Pfoten, Puschelschwanz. "
                "Ohren lang mit rosa Innenfläche vorne. Hüpfen = Hinterbeine strecken, Root heben; "
                "Nase/Schnauze wackelt beim Schnuppern.")
    # Hinterbeine
    k.b("Leg_*B", (1.75, 3.75), (0, 4), (0.5, 4.25), "fell", sym=True)
    k.b("Leg_*B", (3.5, 3.75), (0.25, 3.75), (0.75, 4), "fell_hell", sym=True)
    k.b("Leg_*B", (1.75, 3.75), (3.75, 4), (0.5, 4.25), "fell_schatten", sym=True)
    k.b("Leg_*B", (1.75, 3.75), (-1.5, 4), (0, 0.75), "fell", sym=True)
    k.b("Leg_*B", (1.75, 3.75), (-1.5, -1.25), (0, 0.75), "creme", sym=True)
    k.b("Leg_*B", (2.5, 2.75), (-1.5, -1.25), (0, 0.5), "creme_schatten", sym=True)
    k.b("Leg_*B", (3, 3.25), (-1.5, -1.25), (0, 0.5), "creme_schatten", sym=True)
    # Vorderbeine
    k.b("Leg_*F", (1, 2), (-2.75, -1.75), (0.5, 4.5), "fell", sym=True)
    k.b("Leg_*F", (1, 2), (-1.75, -1.5), (0.5, 4.5), "fell_schatten", sym=True)
    k.b("Leg_*F", (1, 2), (-3, -1.75), (0, 0.5), "creme", sym=True)
    k.b("Leg_*F", (1.5, 1.75), (-3, -2.75), (0, 0.25), "creme_schatten", sym=True)
    # Körper
    k.b("Body", (-2.75, 2.75), (-2, 4), (1, 6.75), "fell")
    k.b("Body", (-2.5, 2.5), (-2, 3.25), (6.75, 8), "fell")
    k.b("Body", (-2.75, 2.75), (-1.5, 4), (1, 1.5), "fell_schatten")
    k.b("Body", (-1.75, 1.75), (-2.25, -2), (1.5, 6.75), "creme")
    k.b("Body", (-1.25, 1.25), (-2.25, -2), (1.5, 2.25), "creme_schatten")
    k.b("Body", (-2.25, -1), (3.75, 4), (5, 7.5), "fell_hell")
    flecken(k, "Body", [((2.75, 3), (-0.5, 2), (4.5, 6.5), "fell_hell"), ((2.75, 3), (1, 3.5), (2, 3), "fell_schatten")], sym=True)
    # Kopf
    k.b("Head", (-2.75, 2.75), (-4.5, 0), (7, 11.5), "fell")
    k.b("Head", (-2.5, 2.5), (-4.25, -0.25), (11.5, 11.75), "fell_hell")
    k.b("Head", (-2.75, 2.75), (-0.25, 0), (7, 11.5), "fell_schatten")
    k.b("Head", (-1.75, 1.75), (-4.75, -4.5), (7, 8.75), "creme")
    k.b("Head", (-1.25, 1.25), (-4.75, -3.5), (6.75, 7), "creme_schatten")
    k.b("Head", (2.75, 3), (-4, -2), (7.25, 8.75), "creme", sym=True)
    k.b("Head", (-0.5, 0.5), (-5, -4.75), (8.25, 8.75), "rosa")
    k.b("Head", (-0.25, 0.25), (-5, -4.75), (8, 8.25), "rosa_dunkel")
    k.b("Head", (-0.25, 0.25), (-4.75, -4.5), (7.5, 8.25), "maul")
    k.b("Head", (-0.75, 0.75), (-4.75, -4.5), (7.25, 7.5), "maul")
    k.e((-0.25, 0.25), (-4.75, -4.5), (7.25, 7.5))
    auge(k, "Head", (1, 2), (9, 10.25), -4.5, xs=2.75)
    k.b("Head", (0.75, 2.25), (-4.5, -4.25), (10.5, 10.75), "fell_schatten", sym=True)
    # Ohren
    k.b("Ear_*", (0.5, 1.75), (-1.75, -0.75), (11.5, 16.75), "fell", sym=True)
    k.b("Ear_*", (0.75, 1.5), (-1.75, -1.5), (12, 16.25), "rosa", sym=True)
    k.b("Ear_*", (0.5, 1.75), (-1, -0.75), (11.5, 16.75), "fell_schatten", sym=True)
    k.b("Ear_*", (0.75, 1.5), (-1.5, -1), (16.75, 17.25), "fell", sym=True)
    # Schwanz
    k.b("Tail", (-1, 1), (4, 5.25), (2.5, 4.5), "creme")
    k.b("Tail", (-0.75, 0.75), (5.25, 5.5), (2.75, 4.25), "creme")
    k.b("Tail", (-1, 1), (4, 5.25), (2.5, 2.75), "creme_schatten")
    # schräg angebaute Teile
    bausch(k, "Brustfell#1", (-0.5, -2.25, 5.5), (2, 1.75), "-y", "creme", rot=(8, 0, 6))
    bausch(k, "Brustfell#2", (0.75, -2.25, 3.75), (1.75, 1.5), "-y", "creme_schatten", rot=(-6, 0, -8))
    k.b("Wange#1*", (2.5, 3.5), (-4.5, -3.5), (7, 8.25), "creme", sym=True)
    k.dreh("Wange#1*", (0, -12, -10), um=(2.75, -4, 7.5), eltern="Head", sym=True)
    k.b("Schopf#1", (-0.75, 0.5), (-3.25, -1.75), (11.5, 12.5), "fell_hell")
    k.dreh("Schopf#1", (10, -18, 8), um=(0, -2.5, 11.5), eltern="Head")
    k.dreh("Ear_*", (-12, 10, 0), sym=True)
    k.dreh("Head", (0, 5, 0))
    k.dreh("Tail", (15, 0, 0))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -1.5, 7.5), "Root")
    k.pv("Ear_*_Pivot", (1.125, -1.25, 11.5), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", (1.5, -2.25, 4.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (2.75, 2, 3.75), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 4, 3.5), "Root")
    return k


def bee():
    k = Kreatur("Bee", ZONE, "Flieger · schwebt immer, Flügel schwirren",
                dict(gelb="#F6C828", gelb_hell="#FFD94A", gelb_dunkel="#DDAC12", streifen="#1E1E24",
                     streifen_hell="#33333B", fluegel="#C9F2FF~", fluegel_kante="#93D8EE~", stachel="#2C2C34",
                     auge="#1E1E24", glanz="#FFFFFF", wange="#F2A23A"),
                "Würfelkörper wie die Vorlage: vorderes Drittel gelb (Gesicht), dahinter schwarz mit "
                "zwei schmalen gelben Ringen. Augen unten an den vorderen Ecken (schwarz + weißer "
                "Glanzpunkt). Fühler nach vorne geknickt. Flügel hellblau, durchsichtig (α 0,65), "
                "Platten am Wing-Pivot 25° nach oben und 12° nach hinten gekippt. Schwebt dauerhaft (Unterkante Z = 2), Körper wippt.")
    k.b("Body", (-3, 3), (-4, 4), (3, 9), "streifen")
    k.b("Body", (-3, 3), (-4, -1), (3, 9), "gelb")
    k.b("Body", (-3, 3), (0.5, 1.25), (3, 9), "gelb")
    k.b("Body", (-3, 3), (2.5, 3.25), (3, 9), "gelb")
    k.b("Body", (-3, 3), (-4, -1), (3, 3.5), "gelb_dunkel")
    k.b("Body", (-3, 3), (-1, 0.5), (8.75, 9), "streifen_hell")
    k.b("Body", (-2.5, 0), (-4, -1.5), (8.75, 9), "gelb_hell")
    k.b("Body", (-2.75, -1.75), (-4, -3.75), (7, 8.5), "gelb_hell")
    auge(k, "Body", (1.5, 3), (3.75, 5.75), -4, xs=3, tiefe=1.25, farben=("auge", None, "glanz"), iris=False)
    k.b("Body", (0.5, 1.25), (-4, -3.75), (4.5, 5), "wange", sym=True)
    k.b("Stinger", (-0.5, 0.5), (4, 5.5), (5.5, 6.5), "stachel")
    k.b("Stinger", (-0.25, 0.25), (5.5, 6), (5.75, 6.25), "stachel")
    # Fühler
    k.b("Antenna_*", (0.75, 1.25), (-3.25, -2.75), (9, 10.5), "streifen", sym=True)
    k.b("Antenna_*", (0.75, 1.25), (-4.25, -2.75), (10.5, 11), "streifen", sym=True)
    k.b("Antenna_*", (0.75, 1.25), (-4.75, -4.25), (10, 11), "streifen", sym=True)
    # Flügel: flache Platten, im Modell am Pivot um 25° nach oben/außen gekippt
    k.b("Wing_*", (1, 6.5), (-1.25, 2.25), (9, 9.5), "fluegel", sym=True)
    k.b("Wing_*", (1, 6.5), (-1.25, -0.75), (9, 9.5), "fluegel_kante", sym=True)
    k.b("Wing_*", (6.5, 7), (-0.75, 1.75), (9, 9.5), "fluegel_kante", sym=True)
    k.e((5.5, 6.5), (1.5, 2.25), (9, 9.5), sym=True)
    k.b("Wing_*", (1, 2), (2.25, 3.25), (9, 9.5), "fluegel", sym=True)
    # Beine
    for i, y in enumerate(((-2.5, -2), (-0.25, 0.25), (2, 2.5))):
        k.b(f"Leg_*{i+1}", (1.75, 2.25), y, (2, 3), "streifen", sym=True)
        k.b(f"Leg_*{i+1}", (1.75, 2.5), (y[0] - 0.25, y[1]), (2, 2.25), "streifen", sym=True)
    # schräg angebaute Teile
    k.dreh("Wing_*", (0, -25, 12), sym=True)
    k.dreh("Antenna_*", (-10, 12, 0), sym=True)
    for i, (x, y) in enumerate(((-1.5, -3), (0.25, -2.25), (1.5, -3.25), (-0.75, -1.25))):
        k.b(f"Flaum#{i+1}", (x, x + 0.5), (y, y + 0.5), (9, 9.75), "gelb_hell")
        k.dreh(f"Flaum#{i+1}", ((-1) ** i * 15, (-1) ** (i + 1) * 20, 0), um=(x + 0.25, y + 0.25, 9))
    k.dreh("Leg_*1", (20, 0, 0), um=(2, -2.25, 3), sym=True)
    k.dreh("Leg_*3", (-20, 0, 0), um=(2, 2.25, 3), sym=True)
    k.pv("Root", (0, 0, 6), "–")
    k.pv("Wing_*_Pivot", (1, 0.375, 9), "Root", sym=True)
    k.pv("Antenna_*_Pivot", (1, -3, 9), "Root", sym=True)
    k.pv("Stinger_Pivot", (0, 4, 6), "Root")
    return k


def frog():
    k = Kreatur("Frog", ZONE, "Hüpfer · springt, bläht Kehle, quakt",
                dict(gruen="#58B947", gruen_hell="#72CC5E", ruecken="#3C8E32", ruecken_dunkel="#2F7527",
                     bauch="#B8E994", bauch_schatten="#A2D67E", wange="#E6A889", maul="#2E6B27",
                     auge="#FFD13B", auge_rand="#DDA21C", pupille="#151515", glanz="#FFFFFF"),
                "Aufrecht sitzender Frosch wie die Vorlage: breiter Kopf mit Glubschaugen oben an den "
                "Ecken, rosa Wangen, breites Lächeln, hellgrüner Bauch. Vorderbeine gerade mit "
                "gespreizten Zehen, dicke Hinterschenkel seitlich. Rücken dunkelgrün mit Flecken. "
                "Sprung: Hinterbeine strecken; Kehle (Throat) pulsiert.")
    # Hinterbeine
    k.b("Leg_*B", (2.5, 5), (-1, 3.5), (0.5, 4), "gruen", sym=True)
    k.b("Leg_*B", (4.75, 5), (-0.5, 3), (1, 3.5), "gruen_hell", sym=True)
    k.b("Leg_*B", (2.5, 5), (-1, 3.5), (3.75, 4), "ruecken", sym=True)
    k.b("Leg_*B", (3, 5.5), (-2.5, 0.5), (0, 0.5), "gruen", sym=True)
    for y in ((-3.25, -2.5), (-1.75, -1.25)):
        k.b("Leg_*B", (5.5, 6.25), y, (0, 0.25), "gruen", sym=True)
    k.b("Leg_*B", (4, 4.5), (-3.25, -2.5), (0, 0.25), "gruen", sym=True)
    flecken(k, "Leg_*B", [((5, 5.25), (0.5, 1.5), (2, 3), "ruecken_dunkel")], sym=True)
    # Vorderbeine
    k.b("Leg_*F", (2, 3), (-2.5, -1.5), (0.5, 4.5), "gruen", sym=True)
    k.b("Leg_*F", (1.75, 3.5), (-3.25, -1.5), (0, 0.5), "gruen", sym=True)
    for x, y in (((1.5, 2), (-3.75, -3.25)), ((2.5, 3), (-3.75, -3.25)), ((3.5, 4), (-3, -2.5))):
        k.b("Leg_*F", x, y, (0, 0.25), "gruen_hell", sym=True)
    # Körper
    k.b("Body", (-3, 3), (-1.5, 3.5), (0.5, 6.5), "gruen")
    k.b("Body", (-2.75, 2.75), (0, 3.5), (6.5, 7.25), "ruecken")
    k.b("Body", (-3, 3), (3.25, 3.5), (1.5, 6.5), "ruecken")
    k.b("Body", (-2, 2), (-1.75, -1.5), (1, 5.75), "bauch")
    k.b("Body", (-1.5, 1.5), (-1.75, -1.5), (1, 1.75), "bauch_schatten")
    flecken(k, "Body", [((-1.5, -0.5), (1, 2), (7.25, 7.5), "ruecken_dunkel"), ((0.75, 2), (2, 3), (7.25, 7.5), "ruecken_dunkel"),
                        ((-0.5, 0.5), (3.5, 3.75), (3, 4.25), "ruecken_dunkel")])
    flecken(k, "Body", [((3, 3.25), (0.5, 1.5), (4.5, 5.5), "ruecken_dunkel")], sym=True)
    # Kopf
    k.b("Head", (-3.75, 3.75), (-3.5, 1.5), (6, 9.5), "gruen")
    k.b("Head", (-3.5, 3.5), (-2, 1.5), (9.5, 9.75), "ruecken")
    k.b("Head", (-2.75, 2.75), (-3.75, -3.5), (6, 7), "bauch")
    k.b("Head", (-1.5, 1.5), (-3.75, -3.5), (7.25, 8.5), "gruen_hell")
    k.b("Head", (-0.75, -0.25), (-4, -3.75), (8, 8.25), "maul", sym=False)
    k.b("Head", (0.25, 0.75), (-4, -3.75), (8, 8.25), "maul")
    k.b("Head", (-2.5, 2.5), (-3.75, -3.5), (7, 7.25), "maul")
    k.b("Head", (2.5, 2.75), (-3.75, -3.5), (7.25, 7.5), "maul", sym=True)
    k.b("Head", (2.25, 3.25), (-3.75, -3.5), (7.5, 8.25), "wange", sym=True)
    k.b("Throat", (-1.75, 1.75), (-3.25, -1.75), (5.5, 6), "bauch_schatten")
    # Glubschaugen
    k.b("Head", (1.5, 3.75), (-3.5, -1), (9.5, 11), "gruen", sym=True)
    k.b("Head", (1.5, 3.75), (-3.5, -1), (11, 11.25), "ruecken", sym=True)
    k.b("Head", (1.75, 3.5), (-3.75, -3.5), (9.5, 10.75), "auge", sym=True)
    k.b("Head", (1.75, 3.5), (-3.75, -3.5), (9.5, 9.75), "auge_rand", sym=True)
    k.b("Head", (2.25, 3), (-3.75, -3.5), (9.75, 10.5), "pupille", sym=True)
    k.b("Head", (2.25, 2.5), (-3.75, -3.5), (10.25, 10.5), "glanz", sym=True)
    k.b("Head", (3.75, 4), (-3, -2), (9.75, 10.5), "auge", sym=True)
    k.b("Head", (3.75, 4), (-2.75, -2.25), (9.75, 10.25), "pupille", sym=True)
    # schräg angebaute Teile
    k.dreh("Head", (-5, 0, 0))
    k.dreh("Leg_*B", (0, 0, -12), sym=True)
    k.dreh("Leg_*F", (0, -8, 0), sym=True)
    bausch(k, "Warze#1", (-1.75, 2.25, 7.25), (1, 1), "+z", "ruecken_dunkel", rot=(10, -8, 0), dicke=0.5)
    bausch(k, "Warze#2", (1.5, 0.75, 7.25), (0.75, 0.75), "+z", "ruecken_dunkel", rot=(-8, 10, 0), dicke=0.5)
    bausch(k, "Warze#3", (3, 2.5, 3.5), (1, 0.75), "+x", "ruecken", rot=(0, 8, 10), dicke=0.5)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, 0, 6.5), "Root")
    k.pv("Throat_Pivot", (0, -2.5, 6), "Head_Pivot")
    k.pv("Leg_*F_Pivot", (2.5, -2, 4.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (3.75, 1.25, 3.75), "Root", sym=True)
    return k


ALLE = [sheep, bunny, bee, frog]
