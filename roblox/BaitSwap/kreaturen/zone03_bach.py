"""Zone 3 – Crystal Creek (Kristall-Bach)."""
from skizze import Kreatur
from teile import auge, seitenauge, kristall, flecken, bausch

ZONE = "Zone 3 · Crystal Creek"


def pebble_crab():
    k = Kreatur("Pebble Crab", ZONE, "Krabbler · läuft seitwärts, zwickt mit Scheren",
                dict(stein="#8E959E", stein_hell="#A9AFB7", stein_dunkel="#5C626B", stein_tief="#4A4F57",
                     bauch="#D8CEBE", bauch_schatten="#C2B6A2", kristall="#5BC0EB", kristall_hell="#A8E4FA",
                     kristall_dunkel="#3A9BCB", auge="#16181A", glanz="#FFFFFF"),
                "Gestufter Kiesel-Panzer (3 Stufen) wie die Vorlage, oben Kristallgruppen. Gesicht "
                "vorne am Panzer: Augen mit Glanz, darunter heller Mund-/Bauchbereich mit Schnute. "
                "Zwei dunkle Augenstiele hinten oben. 4 Beinpaare (je Bein: Oberteil nach außen-oben, "
                "Unterteil nach unten), große Scheren vorne mit Kristall. Läuft seitwärts (±X).")
    # Panzer (gestuft)
    k.b("Body", (-4.5, 4.5), (-3.5, 3.5), (2.75, 4.5), "stein")
    k.b("Body", (-4, 4), (-3, 3), (4.5, 5.5), "stein")
    k.b("Body", (-3, 3), (-2.25, 2.25), (5.5, 6.25), "stein_hell")
    k.b("Body", (-4.5, 4.5), (-3.5, 3.5), (2.75, 3), "stein_dunkel")
    k.b("Body", (-4, 4), (-3, 3), (4.5, 4.75), "stein_hell")
    flecken(k, "Body", [((-3.5, -1.5), (-2.5, -1), (5.5, 5.75), "stein_hell"), ((1, 3), (0.5, 2), (5.5, 5.75), "stein_dunkel"),
                        ((-2, 0), (0.5, 2), (6.25, 6.5), "stein_hell"), ((4.5, 4.75), (-1, 1.5), (3.25, 4.25), "stein_hell"),
                        ((-4.75, -4.5), (-2.5, 0), (3.25, 4.25), "stein_hell")])
    k.b("Body", (-3.5, 3.5), (-3, 3), (2, 2.75), "bauch")
    # Gesicht
    k.b("Body", (-3, 3), (-3.75, -3.5), (2.75, 4.25), "bauch")
    k.b("Body", (-3, 3), (-3.75, -3.5), (2.75, 3), "bauch_schatten")
    k.b("Body", (-1.25, 1.25), (-3.75, -3.5), (3.5, 3.75), "stein_dunkel")
    k.b("Body", (1.25, 1.5), (-3.75, -3.5), (3.25, 3.5), "stein_dunkel", sym=True)
    k.b("Body", (-0.5, 0.5), (-3.75, -3.5), (3.75, 4), "stein_dunkel")
    auge(k, "Body", (1, 2.25), (4.5, 5.5), -3.25, iris=False)
    k.b("Body", (0.75, 2.5), (-3.25, -3), (5.5, 5.75), "stein_dunkel", sym=True)
    # Augenstiele
    k.b("Eye_*", (1.5, 2), (1, 1.5), (6.25, 7.75), "auge", sym=True)
    k.b("Eye_*", (1.25, 2.25), (0.75, 1.75), (7.75, 8.25), "auge", sym=True)
    # Kristalle
    kristall(k, "Body", 0, -0.5, 6.25, 1.5, w=1, schraeg=(-8, 6, 0))
    kristall(k, "Body", -1, 0.25, 6.25, 1, w=1, schraeg=(5, -22, 0))
    kristall(k, "Body", 2, -1.25, 5.5, 1.25, w=1, schraeg=(-12, 25, 0))
    kristall(k, "Body", -2.5, -1.75, 5.5, 0.75, w=1, schraeg=(-15, -18, 0))
    kristall(k, "Body", 3.25, 1.5, 5.5, 0.75, w=0.5, schraeg=(12, 20, 0))
    # Beine: 4 Paare
    for i, y in enumerate((-2.25, -0.75, 0.75, 2.25)):
        leg = f"Leg_*{i+1}"
        out = 1.5 + 0.25 * abs(i - 1.5)
        k.b(leg, (4.25, 4.25 + out), (y - 0.375, y + 0.375), (3.5, 4.5), "stein", sym=True)
        k.b(leg, (4.25, 4.25 + out), (y - 0.375, y + 0.375), (4.25, 4.5), "stein_hell", sym=True)
        x1 = 4.25 + out
        k.b(leg, (x1, x1 + 1), (y - 0.375, y + 0.375), (0.5, 4.5), "stein", sym=True)
        k.b(leg, (x1, x1 + 1), (y - 0.375, y + 0.375), (0, 0.5), "stein_dunkel", sym=True)
        k.b(leg, (x1, x1 + 1), (y - 0.375, y + 0.375), (2.25, 2.5), "stein_dunkel", sym=True)
    # Scheren
    k.b("Arm_*", (3, 4.5), (-5, -3.25), (2.5, 3.5), "stein", sym=True)
    k.b("Claw_*", (3.25, 6.25), (-8, -5), (1.25, 4.25), "stein", sym=True)
    k.b("Claw_*", (3.25, 6.25), (-8, -5), (4, 4.25), "stein_hell", sym=True)
    k.b("Claw_*", (3.25, 6.25), (-8, -5), (1.25, 1.5), "stein_dunkel", sym=True)
    k.b("Claw_*", (3.5, 5), (-9.5, -8), (3, 4.25), "stein", sym=True)
    k.b("Claw_*", (3.5, 5), (-9.5, -8), (1.25, 2.25), "stein", sym=True)
    k.b("Claw_*", (3.5, 4), (-9.5, -9), (2.25, 3), "stein_tief", sym=True)
    k.b("Claw_*", (5, 5.75), (-9, -8), (1.5, 2.25), "stein_dunkel", sym=True)
    kristall(k, "Claw_*", 4.75, -6.5, 4.25, 0.75, w=1, sym=True)
    # schräg angebaute Teile
    for i, a in enumerate((-18, -6, 6, 18)):
        k.dreh(f"Leg_*{i+1}", (0, -8, a), sym=True)
    k.dreh("Arm_*", (0, 0, -10), sym=True)
    k.dreh("Claw_*", (-15, 0, 0), sym=True)
    k.dreh("Eye_*", (-10, 14, 0), sym=True)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Arm_*_Pivot", (3.5, -3.5, 3), "Root", sym=True)
    k.pv("Claw_*_Pivot", (4.75, -5, 2.75), "Arm_*_Pivot", sym=True)
    k.pv("Eye_*_Pivot", (1.75, 1.25, 6.25), "Root", sym=True)
    for i, y in enumerate((-2.25, -0.75, 0.75, 2.25)):
        k.pv(f"Leg_*{i+1}_Pivot", (4.25, y, 4), "Root", sym=True)
    return k


def sapphire_otter():
    k = Kreatur("Sapphire Otter", ZONE, "Vierbeiner/Schwimmer · flitzt, schwimmt, putzt sich",
                dict(fell="#6E4A32", fell_hell="#85593D", fell_dunkel="#563927", creme="#EEDCC2",
                     creme_schatten="#DBC5A4", pfote="#4A3020", saphir="#2B7FFF", saphir_hell="#74B9FF",
                     saphir_dunkel="#1D5FD0", schimmer="#74B9FF*", nase="#181818", auge="#181818",
                     glanz="#FFFFFF"),
                "Langer flacher Körper wie die Vorlage. Creme-Schnauze, -Kehle und -Brust, dunkle Nase, "
                "leuchtende blaue Schnurrhaare (Neon). Saphir-Kristallkamm auf dem Rücken (größte "
                "Kristalle über der Hüfte), kleiner Kristall auf der Stirn, blaue Splitter im Fell. "
                "Langer spitz zulaufender Schwanz aus 3 Segmenten mit kleinen Kristallen.")
    for y, n in (((-4.75, -3.5), "F"), ((3.75, 5.25), "B")):
        leg = "Leg_*" + n
        k.b(leg, (1.25, 2.5), y, (0.5, 2.75), "fell_dunkel", sym=True)
        k.b(leg, (1.25, 2.5), (y[0] - 0.5, y[1]), (0, 0.5), "pfote", sym=True)
        for x in ((1.25, 1.5), (1.75, 2), (2.25, 2.5)):
            k.b(leg, x, (y[0] - 0.75, y[0] - 0.5), (0, 0.25), "pfote", sym=True)
    k.b("Leg_*B", (1, 2.75), (3, 6), (2, 4), "fell", sym=True)
    # Körper
    k.b("Body", (-2.25, 2.25), (-5, 6), (2, 6), "fell")
    k.b("Body", (-2, 2), (-3.5, 5), (6, 6.5), "fell")
    k.b("Body", (-1.5, 1.5), (-5.25, -5), (2.5, 5.5), "creme")
    k.b("Body", (-1.5, 1.5), (-4.5, 4), (1.75, 2), "creme")
    k.b("Body", (-2.25, 2.25), (-5, 6), (2, 2.5), "fell_dunkel")
    flecken(k, "Body", [((2.25, 2.5), (-1, -0.5), (4, 4.5), "saphir"), ((2.25, 2.5), (1.5, 2), (4.75, 5.25), "saphir_hell"),
                        ((2.25, 2.5), (3, 3.5), (3.25, 3.75), "saphir"), ((2.25, 2.5), (-3, -2.5), (4.75, 5.25), "saphir_hell"),
                        ((2.25, 2.5), (0.5, 3), (2.75, 3.5), "fell_hell")], sym=True)
    # Kristallkamm
    kristall(k, "Body", 0, 1.5, 6.5, 2.25, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(6, 4, 0))
    kristall(k, "Body", -1, 2.25, 6.25, 1.5, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(8, -25, 0))
    kristall(k, "Body", 1, 0.5, 6.25, 1.75, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(-10, 22, 0))
    kristall(k, "Body", 0.25, 3.75, 6.25, 1.25, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(20, 8, 0))
    kristall(k, "Body", -0.5, -1, 6.5, 1, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(-15, -10, 0))
    kristall(k, "Body", 0.25, -2.75, 6.5, 0.5, w=0.5, farben=("saphir", "saphir_hell", "saphir_dunkel"))
    # Hals + Kopf
    k.b("Head", (-1.75, 1.75), (-6.5, -4.25), (4.5, 7.25), "fell")
    k.b("Head", (-1.25, 1.25), (-6.75, -6.5), (4.5, 6.5), "creme")
    k.b("Head", (-2, 2), (-9, -6), (5.25, 8.5), "fell")
    k.b("Head", (-2, 2), (-9, -7), (5.25, 6.25), "creme")
    k.b("Head", (-1.5, 1.5), (-10, -9), (5.25, 7), "creme")
    k.b("Head", (-1.5, 1.5), (-10, -9), (5.25, 5.5), "creme_schatten")
    k.b("Head", (-0.75, 0.75), (-10.25, -9.75), (6.5, 7.25), "nase")
    k.b("Head", (-0.25, 0.25), (-10.25, -10), (5.75, 6.5), "nase")
    auge(k, "Head", (0.75, 1.5), (7, 7.75), -9, xs=2, iris=False)
    k.b("Ear_*", (1.5, 2.25), (-6.75, -6), (8.25, 9), "fell_dunkel", sym=True)
    kristall(k, "Head", 0, -7.5, 8.5, 0.75, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"), schraeg=(-15, 0, 0))
    # Schnurrhaare (Neon)
    k.b("Head", (1.5, 3.5), (-9.75, -9.5), (6.25, 6.5), "schimmer", sym=True)
    k.b("Head", (1.5, 3.25), (-9.75, -9.5), (5.75, 6), "schimmer", sym=True)
    k.b("Head", (3.25, 3.5), (-9.75, -9.5), (5.25, 6.25), "schimmer", sym=True)
    # Schwanz
    k.b("Tail", (-1.5, 1.5), (6, 9), (2.5, 4.75), "fell")
    k.b("Tail", (-1.5, 1.5), (6, 9), (2.5, 2.75), "creme")
    k.b("Tail2", (-1.25, 1.25), (9, 12), (2, 4), "fell")
    k.b("Tail2", (-1.25, 1.25), (9, 12), (2, 2.25), "creme")
    k.b("Tail3", (-0.75, 0.75), (12, 14.5), (1.5, 3.25), "fell")
    k.b("Tail3", (-0.75, 0.75), (12, 14.5), (1.5, 1.75), "creme")
    k.b("Tail3", (-0.5, 0.5), (14.5, 15.75), (1.5, 2.5), "fell_dunkel")
    kristall(k, "Tail", 0, 7.5, 4.75, 0.75, w=1, farben=("saphir", "saphir_hell", "saphir_dunkel"))
    kristall(k, "Tail2", 0, 10.5, 4, 0.5, w=0.5, farben=("saphir", "saphir_hell", "saphir_dunkel"))
    kristall(k, "Tail3", 0, 13.25, 3.25, 0.5, w=0.5, farben=("saphir", "saphir_hell", "saphir_dunkel"))
    # schräg angebaute Teile
    k.dreh("Head", (-8, 0, 0))
    k.dreh("Tail", (-6, 0, 0))
    k.dreh("Tail2", (-6, 0, 0))
    k.dreh("Tail3", (12, 0, 0))
    bausch(k, "Brustfell#1", (0, -5.25, 4.5), (2, 1.75), "-y", "creme", rot=(10, 0, 8))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -4.5, 6), "Root")
    k.pv("Leg_*F_Pivot", (1.875, -4.125, 2.75), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (1.875, 4.5, 3.5), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 6, 3.75), "Root")
    k.pv("Tail2_Pivot", (0, 9, 3), "Tail_Pivot")
    k.pv("Tail3_Pivot", (0, 12, 2.5), "Tail2_Pivot")
    return k


def quartz_turtle():
    k = Kreatur("Quartz Turtle", ZONE, "Vierbeiner · stapft langsam, zieht Kopf ein",
                dict(haut="#4BA39B", haut_hell="#62B8AF", haut_dunkel="#357F78", panzer="#8F999E",
                     panzer_hell="#A8B1B5", panzer_dunkel="#6D767B", rand="#7B8489", quarz="#BCEBFF",
                     quarz_hell="#E6F8FF", quarz_dunkel="#8FCCE6", plastron="#C7B28B", plastron_dunkel="#AE976E",
                     maul="#285E58", auge="#14181A", glanz="#FFFFFF"),
                "Hohe gestufte Panzerkuppel wie die Vorlage mit sichtbaren Schildplatten (dunkle Fugen). "
                "Quarz-Kristalle an den Panzerschultern (4) und oben hinten. Darunter umlaufender "
                "Bauchpanzer-Rand. Türkiser Kopf mit dunklen Tupfen und Lächeln, dicke Stampfbeine "
                "mit Flecken und hellen Krallen, kurzer Schwanz.")
    for y, n in (((-5, -2.75), "F"), ((2.75, 5), "B")):
        leg = "Leg_*" + n
        k.b(leg, (3, 5.25), y, (0, 3.5), "haut", sym=True)
        k.b(leg, (3, 5.25), y, (0, 0.5), "haut_dunkel", sym=True)
        for yy in ((y[0], y[0] + 0.5), (y[0] + 0.875, y[0] + 1.375), (y[1] - 0.5, y[1])):
            k.b(leg, (5.25, 5.5), yy, (0, 0.5), "plastron", sym=True)
        k.b(leg, (5.25, 5.5), (y[0] + 0.5, y[0] + 1.25), (1.5, 2.25), "haut_dunkel", sym=True)
        k.b(leg, (3.5, 4.25), (y[0] - 0.25, y[0]), (2, 2.75), "haut_dunkel", sym=True)
    # Bauchpanzer-Rand
    k.b("Body", (-5, 5), (-5.75, 5.75), (2.5, 3.25), "plastron")
    k.b("Body", (-5, 5), (-5.75, 5.75), (2.5, 2.75), "plastron_dunkel")
    # Panzer
    k.b("Body", (-5.5, 5.5), (-6.25, 6.25), (3.25, 5), "rand")
    k.b("Body", (-4.75, 4.75), (-5.5, 5.5), (5, 7), "panzer")
    k.b("Body", (-4, 4), (-4.5, 4.5), (7, 8.75), "panzer")
    k.b("Body", (-2.75, 2.75), (-3.25, 3.25), (8.75, 9.75), "panzer_hell")
    k.b("Body", (-4.75, 4.75), (-5.5, 5.5), (6.75, 7), "panzer_hell")
    k.b("Body", (-4, 4), (-4.5, 4.5), (8.5, 8.75), "panzer_hell")
    # Fugen der Schildplatten
    for y in ((-2.5, -2.25), (2, 2.25)):
        k.f((-5.5, 5.5), y, (3.25, 9.75), "panzer_dunkel")
    for x in ((-2, -1.75), (1.75, 2)):
        k.f(x, (-6.25, 6.25), (5, 9.75), "panzer_dunkel")
    for y in ((-4.25, -4), (4, 4.25)):
        k.f((-5.5, 5.5), y, (3.25, 5), "panzer_dunkel")
    k.f((-5.5, 5.5), (-6.25, 6.25), (4.75, 5), "panzer_dunkel")
    # Quarz
    q3 = ("quarz", "quarz_hell", "quarz_dunkel")
    kristall(k, "Body", 4.25, -3, 6.75, 2.25, w=1, farben=q3, sym=True, schraeg=(-10, 22, 0))
    kristall(k, "Body", 4.75, -1.75, 5.5, 1.25, w=1, farben=q3, sym=True, schraeg=(5, 35, 0))
    kristall(k, "Body", 4, 3, 6.75, 1.75, w=1, farben=q3, sym=True, schraeg=(15, 20, 0))
    kristall(k, "Body", 0.75, 2.75, 9.75, 1.25, w=1, farben=q3, schraeg=(12, 10, 0))
    kristall(k, "Body", -0.75, 2.25, 9.75, 0.75, w=1, farben=q3, schraeg=(5, -18, 0))
    # Hals + Kopf
    k.b("Head", (-1.5, 1.5), (-7, -4.5), (2.75, 5.25), "haut")
    k.b("Head", (-2, 2), (-9.75, -6.5), (3, 6.5), "haut")
    k.b("Head", (-2, 2), (-9.75, -6.5), (3, 3.5), "haut_hell")
    k.b("Head", (-1.5, 1.5), (-10, -9.75), (3.25, 4.25), "haut_hell")
    k.b("Head", (-1.25, 1.25), (-10, -9.75), (3.75, 4), "maul")
    k.b("Head", (1.25, 1.5), (-10, -9.75), (4, 4.5), "maul", sym=True)
    k.b("Head", (-0.75, -0.25), (-10, -9.75), (5.25, 5.5), "maul")
    k.b("Head", (0.25, 0.75), (-10, -9.75), (5.25, 5.5), "maul")
    auge(k, "Head", (1, 1.75), (5, 5.75), -9.75, xs=2, iris=False)
    flecken(k, "Head", [((-1, 0), (-8.5, -7.5), (6.5, 6.75), "haut_dunkel"), ((0.5, 1.25), (-7.25, -6.5), (6.5, 6.75), "haut_dunkel"),
                        ((-1.5, -0.75), (-6.25, -5.5), (5.25, 5.5), "haut_dunkel")])
    k.b("Head", (2, 2.25), (-8, -7.25), (3.75, 4.5), "haut_dunkel", sym=True)
    # Schwanz
    k.b("Tail", (-0.75, 0.75), (5.75, 7.25), (2.5, 3.5), "haut")
    k.b("Tail", (-0.5, 0.5), (7.25, 8), (2.5, 3), "haut")
    # schräg angebaute Teile
    k.dreh("Head", (-8, 0, 0))
    k.dreh("Leg_*F", (0, -6, -8), sym=True)
    k.dreh("Leg_*B", (0, -6, 8), sym=True)
    k.dreh("Tail", (-15, 0, 0))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -5, 4), "Root")
    k.pv("Leg_*F_Pivot", (4.125, -3.875, 3.25), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (4.125, 3.875, 3.25), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 5.75, 3), "Root")
    return k


def prism_heron():
    k = Kreatur("Prism Heron", ZONE, "Vogel · stelzt, fliegt, pickt nach Fischen",
                dict(weiss="#DCEEF8", weiss_hell="#EEF8FD", blau="#9AD0EC", blau_hell="#C2E4F5",
                     lila="#C3B1E1", lila_hell="#DACDEF", rosa="#F1C9E6", mint="#BDF0E4",
                     schnabel="#E5A93C", schnabel_dunkel="#C98B26", bein="#9AD0EC", bein_dunkel="#77B4D6",
                     auge="#141820", glanz="#FFFFFF"),
                "Hoch und schlank wie die Vorlage: lange hellblaue Stelzenbeine mit Kniegelenk und "
                "Spreizzehen, weißer Körper mit Brust-Schmuckfedern, S-förmiger Hals, langer gelber "
                "Spießschnabel, Federschopf am Hinterkopf. Flügel mit Prisma-Federn (Blau, Lila, Rosa, "
                "Mint) in Lagen. Augen seitlich. Fliegt (Wing-Pivots an der Schulter).")
    # Beine
    k.b("Leg_*", (0.75, 1.25), (-0.25, 0.25), (0.5, 8.25), "bein", sym=True)
    k.b("Leg_*", (0.5, 1.5), (-0.5, 0.5), (4, 4.75), "bein_dunkel", sym=True)
    k.b("Leg_*", (0.5, 1.5), (-0.5, 0.5), (0, 0.5), "bein_dunkel", sym=True)
    for x in ((0.25, 0.5), (0.875, 1.125), (1.5, 1.75)):
        k.b("Leg_*", x, (-2, -0.5), (0, 0.25), "bein", sym=True)
    k.b("Leg_*", (0.875, 1.125), (0.5, 1.25), (0, 0.25), "bein", sym=True)
    # Körper
    k.b("Body", (-2, 2), (-3, 4), (8, 12.25), "weiss")
    k.b("Body", (-1.75, 1.75), (-2.75, 3.5), (12.25, 12.75), "weiss_hell")
    k.b("Body", (-1.5, 1.5), (-3.25, -3), (8.5, 12), "weiss_hell")
    for i, x in enumerate((-1.25, -0.25, 0.75)):
        k.b("Body", (x, x + 0.5), (-3.5, -3.25), (7, 10.5 - (i % 2) * 0.5), "weiss_hell")
    k.b("Body", (-2, 2), (-3, 4), (8, 8.25), "blau_hell")
    # Schwanz
    k.b("Tail", (-1.5, 1.5), (4, 6.75), (8.5, 10), "blau_hell")
    k.b("Tail", (-1, 1), (6.75, 7.5), (8.25, 9.5), "lila")
    # Flügel mit Prisma-Federlagen
    k.b("Wing_*", (2, 2.5), (-2.5, 5.5), (8.5, 12.5), "blau", sym=True)
    for y, z, c in (((-2.25, 1), (10.5, 12.25), "blau_hell"), ((0, 4), (9.5, 10.5), "lila"),
                    ((1, 5.5), (8.75, 9.5), "lila_hell"), ((3, 6.25), (9.5, 10.25), "rosa"),
                    ((4, 7), (8.5, 9.25), "mint"), ((5.5, 7.75), (9.25, 9.75), "blau")):
        k.b("Wing_*", (2.5, 2.75), y, z, c, sym=True)
    for y in ((5.5, 6.25), (6.25, 7), (7, 7.75)):
        k.b("Wing_*", (2, 2.5), y, (8, 9.75 - (y[0] - 5.5) * 0.5), "lila", sym=True)
    k.b("Wing_*", (2, 2.5), (-2.5, 5.5), (12.25, 12.5), "weiss_hell", sym=True)
    # Hals (S-Kurve)
    k.b("Neck", (-0.75, 0.75), (-2.75, -1.25), (12, 14.75), "weiss")
    k.b("Neck", (-0.75, 0.75), (-3.75, -2.25), (14.5, 16.75), "weiss")
    k.b("Neck", (-0.75, 0.75), (-3, -1.5), (16.5, 18.75), "weiss")
    k.b("Neck", (-0.5, 0.5), (-3.75, -3.5), (14.75, 16.5), "weiss_hell")
    # Kopf
    k.b("Head", (-1, 1), (-4, -0.75), (18.5, 20.5), "weiss")
    k.b("Head", (-1, 1), (-4, -0.75), (20.25, 20.5), "weiss_hell")
    seitenauge(k, "Head", 1, (-3.25, -2.5), (19.5, 20.25), farben=("auge", None, "glanz"))
    k.b("Head", (-0.5, 0.5), (-8, -4), (19, 19.75), "schnabel")
    k.b("Head", (-0.5, 0.5), (-7.5, -4), (18.75, 19), "schnabel_dunkel")
    k.b("Head", (-0.25, 0.25), (-8.5, -8), (19.25, 19.5), "schnabel_dunkel")
    # schräg angebaute Teile
    k.dreh("Head", (-5, 0, 0))
    for i, (c, z, r) in enumerate((("lila", 20.25, (28, 0, 0)), ("blau", 19.75, (15, 0, 6)), ("rosa", 20.5, (42, 0, -6)))):
        k.b(f"Schopf#{i+1}", (-0.25, 0.25), (-1, 2.5), (z, z + 0.5), c)
        k.dreh(f"Schopf#{i+1}", r, um=(0, -1, z + 0.25), eltern="Head")
    for i, (y, c, r) in enumerate(((5.5, "lila", (-20, 0, 6)), (6.25, "rosa", (-28, 0, 10)), (7, "mint", (-36, 0, 14)))):
        k.b(f"Schwungfeder#{i+1}*", (2, 2.5), (y, y + 2), (8.5, 9), c, sym=True)
        k.dreh(f"Schwungfeder#{i+1}*", r, um=(2.25, y, 8.75), eltern="Wing_*", sym=True)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Leg_*_Pivot", (1, 0, 8.25), "Root", sym=True)
    k.pv("Neck_Pivot", (0, -2, 12.25), "Root")
    k.pv("Head_Pivot", (0, -2.25, 18.75), "Neck_Pivot")
    k.pv("Wing_*_Pivot", (2, -1.5, 12), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 4, 9.25), "Root")
    return k


ALLE = [pebble_crab, sapphire_otter, quartz_turtle, prism_heron]
