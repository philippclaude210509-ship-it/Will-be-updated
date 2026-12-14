"""Zone 2 – Mossy Forest (Moos-Wald)."""
from skizze import Kreatur
from teile import auge, seitenauge, pilz, halm, flecken, bausch

ZONE = "Zone 2 · Mossy Forest"


def moss_fox():
    k = Kreatur("Moss Fox", ZONE, "Vierbeiner · schleicht, schnüffelt, Schwanz wedelt",
                dict(orange="#D96B27", orange_hell="#E8843C", orange_dunkel="#B9561C", creme="#F4E7D3",
                     creme_schatten="#E2D0B6", moos="#5D9C3E", moos_hell="#7DB654", moos_dunkel="#467D2D",
                     pfote="#2E241E", nase="#1E1714", auge="#181512", iris="#3A2A1E", glanz="#FFFFFF",
                     stiel="#EFE6D6", kappe="#C84B31", kappe_dunkel="#A63A24", punkt="#FFF6EA"),
                "Wie die Vorlage: großer Kopf mit spitzen Ohren (dunkle Spitzen), cremefarbene "
                "Schnauze, Wangen und Brust, dunkle 'Stiefel' an den Pfoten. Moosdecke auf Rücken, "
                "Kopf und Schwanz mit Grashalmen und kleinen roten Pilzen. Buschiger Schwanz: "
                "orange → Moosring → creme Spitze. Schwanz aus 2 Segmenten (Tail, Tail2).")
    # Beine
    for y, n in (((-4, -2.75), "F"), ((3.25, 4.5), "B")):
        leg = "Leg_*" + n
        k.b(leg, (1.25, 2.5), y, (1, 4.5), "orange", sym=True)
        k.b(leg, (1.25, 2.5), (y[1] - 0.25, y[1]), (1, 4.5), "orange_dunkel", sym=True)
        k.b(leg, (1.25, 2.5), y, (0, 1.75), "pfote", sym=True)
        k.b(leg, (1.25, 2.5), (y[0] - 0.5, y[0]), (0, 0.5), "pfote", sym=True)
    k.b("Leg_*B", (1, 2.75), (2.5, 5.25), (3.5, 5.5), "orange", sym=True)
    k.b("Leg_*F", (1, 2.75), (-4.25, -2.5), (4, 5.5), "orange", sym=True)
    # Körper
    k.b("Body", (-2.75, 2.75), (-4.5, 5.25), (4.25, 8.5), "orange")
    k.b("Body", (-2.75, 2.75), (-4.5, 5.25), (4.25, 4.75), "orange_dunkel")
    k.b("Body", (-2, 2), (-4.75, -4.5), (4.5, 8.25), "creme")
    k.b("Body", (-1.75, 1.75), (-4, 1), (4, 4.25), "creme")
    # Moosdecke
    k.b("Body", (-2.5, 2.5), (-2.5, 4.5), (8.5, 8.75), "moos")
    flecken(k, "Body", [((-2, -0.5), (-1.5, 0.5), (8.75, 9), "moos_hell"), ((0.5, 2), (1.5, 3.5), (8.75, 9), "moos_dunkel"),
                        ((-1.5, 0), (3, 4.25), (8.75, 9), "moos_hell")])
    flecken(k, "Body", [((2.75, 3), (-2, 4), (7.5, 8.75), "moos"), ((2.75, 3), (-1, 0.5), (6.25, 7.5), "moos"),
                        ((2.75, 3), (2, 3.25), (5.75, 7.5), "moos_dunkel"), ((2.75, 3), (-3.5, -2.5), (5, 6), "moos_hell")], sym=True)
    pilz(k, "Body", 1.25, 3, 8.75, r=0.5, h=0.75, schraeg=(10, 15, 0))
    pilz(k, "Body", -1.5, -1.75, 8.75, r=0.5, h=0.5, schraeg=(-12, -10, 0))
    halm(k, "Body", 0.25, 0.75, 8.75, 1.5, "moos_hell", "moos", schraeg=(15, 20, 0))
    halm(k, "Body", -2.25, 2.5, 8.75, 1.25, "moos", "moos_hell", schraeg=(-10, -25, 0))
    halm(k, "Body", 3, 1, 7.5, 1, "moos_hell", sym=True)
    # Kopf
    k.b("Head", (-3.25, 3.25), (-8, -3.5), (7.5, 12.25), "orange")
    k.b("Head", (-3.25, 3.25), (-8, -6), (7.5, 9), "creme")
    k.b("Head", (3.25, 3.5), (-6.75, -4.5), (7.5, 9.5), "creme", sym=True)
    k.b("Head", (-1.5, 1.5), (-10, -8), (7.5, 9.25), "creme")
    k.b("Head", (-1.5, 1.5), (-10, -8), (7.5, 7.75), "creme_schatten")
    k.b("Head", (-1.5, 1.5), (-10, -8), (9.25, 9.5), "orange")
    k.b("Head", (-0.75, 0.75), (-10.25, -9.75), (8.75, 9.75), "nase")
    k.b("Head", (-0.25, 0.25), (-10.25, -10), (8, 8.75), "nase")
    k.b("Head", (-1, 1), (-10.25, -10), (7.75, 8), "nase")
    auge(k, "Head", (1, 2), (9.75, 10.75), -8, xs=3.25)
    k.b("Head", (-2.5, 1.5), (-6.5, -4), (12.25, 12.5), "moos")
    k.b("Head", (-1.75, -0.5), (-6, -5), (12.5, 12.75), "moos_hell")
    halm(k, "Head", -1, -5.25, 12.5, 1.25, "moos_hell", "moos", schraeg=(-20, -15, 0))
    # Ohren
    k.b("Ear_*", (1.25, 3), (-5.5, -4.5), (12.25, 14), "orange", sym=True)
    k.b("Ear_*", (1.5, 2.75), (-5.5, -4.5), (14, 15), "orange", sym=True)
    k.b("Ear_*", (1.75, 2.5), (-5.5, -4.5), (15, 16), "pfote", sym=True)
    k.b("Ear_*", (1.75, 2.5), (-5.75, -5.5), (12.5, 14.5), "creme", sym=True)
    # Schwanz
    k.b("Tail", (-1.25, 1.25), (5.25, 8.5), (6, 8.5), "orange")
    k.b("Tail", (-1.25, 1.25), (5.25, 8.5), (8.5, 8.75), "moos")
    k.b("Tail2", (-1.5, 1.5), (8.5, 10.5), (5, 8.25), "moos")
    k.b("Tail2", (-1.5, 1.5), (8.75, 9.5), (8.25, 8.5), "moos_hell")
    halm(k, "Tail2", 0.5, 9.5, 8.25, 1, "moos_hell", "moos", schraeg=(20, 15, 0))
    k.b("Tail2", (-1.25, 1.25), (10.5, 12.5), (4.75, 7.5), "creme")
    k.b("Tail2", (-0.75, 0.75), (12.5, 13), (5.25, 7), "creme")
    k.b("Tail2", (-1.25, 1.25), (10.5, 12.5), (4.75, 5), "creme_schatten")
    # schräg angebaute Teile
    k.dreh("Ear_*", (-8, 12, 0), sym=True)
    k.dreh("Head", (-3, 6, 0))
    k.dreh("Tail", (-10, 0, 0))
    k.dreh("Tail2", (18, 0, 0))
    bausch(k, "Brustfell#1", (-0.75, -4.75, 6.5), (2, 1.75), "-y", "creme", rot=(10, 0, 8))
    bausch(k, "Brustfell#2", (0.75, -4.75, 5), (1.75, 1.5), "-y", "creme_schatten", rot=(-8, 0, -6))
    k.b("Wangenfell#1*", (3, 4), (-6.75, -5.25), (7.5, 8.75), "creme", sym=True)
    k.dreh("Wangenfell#1*", (0, 15, -12), um=(3.25, -6, 8), eltern="Head", sym=True)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -4, 9), "Root")
    k.pv("Ear_*_Pivot", (2.125, -5, 12.25), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", (1.875, -3.375, 5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (1.875, 3.875, 5), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 5.25, 7.5), "Root")
    k.pv("Tail2_Pivot", (0, 8.5, 7), "Tail_Pivot")
    return k


def mushroom_badger():
    k = Kreatur("Mushroom Badger", ZONE, "Vierbeiner · trottet, gräbt, schnüffelt",
                dict(grau="#3B3E45", grau_hell="#52565F", grau_dunkel="#2A2C31", creme="#EFECE6",
                     creme_schatten="#D8D4CB", erde="#5C4733", erde_dunkel="#47372A", moos="#586E3B",
                     moos_hell="#6F8B48", stiel="#F5F2EB", kappe="#D93829", kappe_dunkel="#B32B1E",
                     punkt="#FFFFFF", nase="#141414", auge="#141414", glanz="#FFFFFF", kralle="#CFC8BA"),
                "Niedriger breiter Körper wie die Vorlage. Kopf grau mit weißem Mittelstreifen "
                "über Stirn bis Nacken, weiße Wangen, schwarze Augenbänder. Rücken trägt eine "
                "Erd-/Moosschicht mit 5 roten Fliegenpilzen (2 davon seitlich). Kurze dunkle Beine "
                "mit hellen Krallen, kurzer grauer Schwanz.")
    for y, n in (((-4.75, -2.75), "F"), ((3.25, 5.25), "B")):
        leg = "Leg_*" + n
        k.b(leg, (2.25, 4), y, (0.5, 3.5), "grau_dunkel", sym=True)
        k.b(leg, (2.25, 4), (y[0] - 0.5, y[1]), (0, 0.5), "grau_dunkel", sym=True)
        for x in ((2.5, 2.75), (3, 3.25), (3.5, 3.75)):
            k.b(leg, x, (y[0] - 0.75, y[0] - 0.5), (0, 0.25), "kralle", sym=True)
    k.b("Body", (-4.25, 4.25), (-5, 6), (2.5, 7.25), "grau")
    k.b("Body", (-4.25, 4.25), (-5, 6), (2.5, 3), "grau_dunkel")
    flecken(k, "Body", [((4.25, 4.5), (-3, 0), (3.5, 5.5), "grau_hell"), ((4.25, 4.5), (2, 4.5), (3.25, 5), "grau_hell")], sym=True)
    # Erd-/Moosschicht
    k.b("Body", (-4.5, 4.5), (-4.5, 6.25), (7, 8.25), "erde")
    k.b("Body", (-4.5, 4.5), (-4.5, 6.25), (7, 7.25), "erde_dunkel")
    flecken(k, "Body", [((4.25, 4.75), (-4, -1.5), (6.25, 7.5), "moos"), ((4.25, 4.75), (2, 5), (6.5, 7.5), "moos"),
                        ((4.5, 4.75), (-1, 1.5), (7.25, 8), "moos_hell")], sym=True)
    flecken(k, "Body", [((-4, -1), (-4, -1.5), (8.25, 8.5), "moos"), ((0.5, 4), (0, 3), (8.25, 8.5), "moos"),
                        ((-3, 0), (3, 5.75), (8.25, 8.5), "moos_hell"), ((1, 3), (-4, -2.5), (8.25, 8.5), "moos_hell"),
                        ((-0.5, 0.5), (6.25, 6.5), (6, 8), "moos")])
    pilz(k, "Body", -2, -2.75, 8.5, r=0.75, h=1, schraeg=(-12, -10, 0))
    pilz(k, "Body", 2.25, 1.5, 8.5, r=1, h=1.25, schraeg=(6, 12, 0))
    pilz(k, "Body", -1, 3.5, 8.5, r=0.75, h=0.75, schraeg=(15, -6, 0))
    halm(k, "Body", 0.5, -1.25, 8.5, 1, "moos_hell", "moos", schraeg=(-15, 20, 0))
    halm(k, "Body", -3.5, 1, 8.5, 1.25, "moos_hell", "moos", schraeg=(10, -25, 0))
    # seitliche Pilze (waagrecht aus der Flanke)
    k.b("Body", (4.25, 5.25), (-0.75, -0.25), (5.25, 5.75), "stiel", sym=True)
    k.b("Body", (5.25, 5.75), (-1.5, 0.5), (4.5, 6.5), "kappe", sym=True)
    k.b("Body", (5.75, 6), (-1.25, 0.25), (4.75, 6.25), "kappe", sym=True)
    k.b("Body", (5.75, 6), (-0.75, -0.5), (5.75, 6), "punkt", sym=True)
    k.b("Body", (5.75, 6), (-0.25, 0), (4.75, 5), "punkt", sym=True)
    # Kopf
    k.b("Head", (-3, 3), (-9, -4.5), (3.25, 7.25), "grau")
    k.b("Head", (-3, 3), (-9, -6.25), (3.25, 5), "creme")
    k.b("Head", (-1, 1), (-9.25, -4.5), (4.75, 7.5), "creme")
    k.b("Head", (1, 3), (-9.25, -9), (5, 7.25), "grau_dunkel", sym=True)
    auge(k, "Head", (1.25, 2), (5.5, 6.5), -9.25, xs=3, iris=False)
    k.b("Head", (-1.5, 1.5), (-11, -9), (3.25, 5.25), "creme")
    k.b("Head", (-1.5, 1.5), (-11, -9), (3.25, 3.5), "creme_schatten")
    k.b("Head", (-0.75, 0.75), (-11.25, -10.75), (4.5, 5.5), "nase")
    k.b("Head", (-0.5, 0.5), (-11.25, -11), (3.75, 4), "nase")
    k.b("Ear_*", (2.25, 3.5), (-6, -5.25), (7.25, 8), "grau", sym=True)
    k.b("Ear_*", (2.5, 3.5), (-6.25, -6), (7.5, 8), "creme", sym=True)
    # Schwanz
    k.b("Tail", (-0.75, 0.75), (6, 8), (4.25, 5.75), "grau_hell")
    k.b("Tail", (-0.5, 0.5), (8, 8.75), (4, 5), "grau_hell")
    # schräg angebaute Teile
    k.dreh("Head", (4, 0, 0))
    k.dreh("Ear_*", (0, 15, 10), sym=True)
    k.dreh("Tail", (20, 0, 0))
    bausch(k, "Wangenfell#1", (3, -7.5, 4), (1.5, 1.25), "+x", "creme", rot=(0, 10, -12))
    bausch(k, "Wangenfell#2", (-3, -7.5, 4), (1.5, 1.25), "-x", "creme", rot=(0, -10, 12))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, -5, 5.25), "Root")
    k.pv("Ear_*_Pivot", (2.875, -5.625, 7.25), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", (3.125, -3.75, 3.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (3.125, 4.25, 3.5), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 6, 5), "Root")
    return k


def bark_stag():
    k = Kreatur("Bark Stag", ZONE, "Vierbeiner · schreitet, äst, Kopf hebt sich",
                dict(fell="#6E472B", fell_hell="#86593A", fell_dunkel="#5A3922", bauch="#D8C3A5",
                     bauch_schatten="#C3AD8C", geweih="#8C6239", geweih_dunkel="#6E4C2B", blatt="#4E9F3D",
                     blatt_hell="#6DBF52", moos="#5A8F3A", huf="#382A1E", nase="#2A1E16", auge="#1A1410",
                     iris="#3A2618", glanz="#FFFFFF", ohr_innen="#C9A889"),
                "Schlank und hochbeinig wie die Vorlage. Rindenbraunes Fell mit Moosflecken und "
                "Blätterbüscheln an den Schultern. Creme: Kehle, Brust, Bauch, Schwanz-Unterseite. "
                "Geweih aus Ästen mit grünen Blattspitzen (je Seite 4 Enden). Augen seitlich. "
                "Hals als eigenes Gelenk (Neck) für Äsen/Kopf-Heben.")
    for y, n in (((-5, -4), "F"), ((4, 5), "B")):
        leg = "Leg_*" + n
        k.b(leg, (1, 2), y, (0.75, 7), "fell", sym=True)
        k.b(leg, (1, 2), (y[1] - 0.25, y[1]), (0.75, 7), "fell_dunkel", sym=True)
        k.b(leg, (1, 2), y, (3.25, 3.75), "fell_dunkel", sym=True)
        k.b(leg, (1, 2), y, (0, 0.75), "huf", sym=True)
    k.b("Leg_*B", (0.75, 2.25), (3.5, 6), (5.5, 8.75), "fell", sym=True)
    k.b("Leg_*F", (0.75, 2.25), (-5.5, -3.5), (6, 8.75), "fell", sym=True)
    # Körper
    k.b("Body", (-2.25, 2.25), (-5.5, 6), (7, 11), "fell")
    k.b("Body", (-1.5, 1.5), (-4.5, 5), (6.75, 7.25), "bauch")
    k.b("Body", (-2.25, 2.25), (-5.5, 6), (7, 7.75), "bauch")
    k.b("Body", (-1.75, 1.75), (-5.75, -5.5), (7.25, 10.5), "bauch")
    flecken(k, "Body", [((-1.75, 0.5), (-2, 1), (11, 11.25), "moos"), ((0, 2), (2.5, 4.5), (11, 11.25), "moos"),
                        ((-1, 1), (5, 6), (11, 11.25), "fell_hell")])
    flecken(k, "Body", [((2.25, 2.5), (-1.5, 1), (9, 10.75), "moos"), ((2.25, 2.5), (2.5, 4.5), (8, 9.5), "fell_hell"),
                        ((2.25, 2.5), (-4.5, -3), (9.5, 10.75), "moos"), ((2.25, 2.5), (0.5, 2), (7.75, 8.75), "fell_dunkel")], sym=True)
    k.b("Body", (2.25, 3), (-4.5, -3.5), (9.75, 10.5), "blatt", sym=True)
    k.b("Body", (3, 3.5), (-4.25, -3.75), (10.25, 10.75), "blatt_hell", sym=True)
    k.b("Body", (2.5, 3.25), (-3.25, -2.5), (10.5, 11.25), "blatt", sym=True)
    # Hals
    k.b("Neck", (-1.5, 1.5), (-7.5, -4.5), (9.5, 14), "fell")
    k.b("Neck", (-1, 1), (-7.75, -7.5), (9.5, 13.5), "bauch")
    k.b("Neck", (-1.25, 1.25), (-6, -4.75), (14, 14.25), "moos")
    # Kopf
    k.b("Head", (-1.75, 1.75), (-9, -6), (13.5, 16.5), "fell")
    k.b("Head", (-1.75, 1.75), (-9, -6), (13.5, 14), "bauch")
    k.b("Head", (-1.25, 1.25), (-11, -9), (13.5, 15.25), "fell_hell")
    k.b("Head", (-1.25, 1.25), (-11, -9), (13.5, 13.75), "bauch")
    k.b("Head", (-0.75, 0.75), (-11.25, -11), (14.25, 15), "nase")
    k.b("Head", (-0.75, 0.75), (-11.25, -10.5), (15, 15.25), "nase")
    seitenauge(k, "Head", 1.75, (-8.75, -7.75), (15, 15.75))
    k.b("Head", (-0.5, 0.5), (-9.25, -9), (15.5, 16.5), "fell_dunkel")
    k.b("Ear_*", (1.75, 3.25), (-7, -6.25), (15.5, 16.25), "fell", sym=True)
    k.b("Ear_*", (2, 3), (-7.25, -7), (15.75, 16), "ohr_innen", sym=True)
    # Geweih (je Seite)
    G = [((0.75, 1.25), (-7.25, -6.75), (16.5, 18), "geweih"),
         ((1.25, 2.75), (-7.25, -6.75), (17.5, 18), "geweih"),
         ((2.5, 3), (-7.25, -6.75), (18, 21), "geweih"),
         ((3, 4.25), (-7.25, -6.75), (19.25, 19.75), "geweih"),
         ((1.5, 2.5), (-7.25, -6.75), (19.75, 20.25), "geweih"),
         ((1.5, 2), (-7.25, -6.75), (20.25, 21.75), "geweih"),
         ((2.5, 3), (-6.75, -5.5), (20.5, 21), "geweih_dunkel"),
         ((2.5, 3), (-7.25, -6.75), (18, 18.5), "geweih_dunkel")]
    for x, y, z, c in G:
        k.b("Antler_*", x, y, z, c, sym=True)
    for x, y, z in (((2.25, 3.25), (-7.5, -6.5), (21, 22)), ((4.25, 5), (-7.25, -6.5), (19.25, 20.25)),
                    ((1.25, 2.25), (-7.5, -6.5), (21.75, 22.5)), ((2.5, 3.25), (-5.5, -4.75), (20.25, 21.25))):
        k.b("Antler_*", x, y, z, "blatt", sym=True)
        k.b("Antler_*", (x[0], x[0] + 0.5), y, (z[1], z[1] + 0.25), "blatt_hell", sym=True)
    # Schwanz
    k.b("Tail", (-0.75, 0.75), (6, 7), (9.5, 11), "fell_hell")
    k.b("Tail", (-0.75, 0.75), (6, 7), (9.5, 10), "bauch")
    # schräg angebaute Teile
    k.dreh("Neck", (8, 0, 0))
    k.dreh("Head", (-4, 0, 0))
    k.dreh("Antler_*", (-12, 12, 0), sym=True)
    k.dreh("Ear_*", (0, 22, 10), sym=True)
    k.dreh("Tail", (25, 0, 0))
    for i, (y, z, r) in enumerate(((-3.75, 10.25, (20, 25, 0)), (-2.75, 10.75, (-15, 30, 10)))):
        k.b(f"Blatt#{i+1}*", (2.25, 3.25), (y - 0.5, y + 0.5), (z, z + 0.75), "blatt_hell" if i else "blatt", sym=True)
        k.dreh(f"Blatt#{i+1}*", r, um=(2.25, y, z), sym=True)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Neck_Pivot", (0, -5, 11), "Root")
    k.pv("Head_Pivot", (0, -7, 14.5), "Neck_Pivot")
    k.pv("Antler_*_Pivot", (1, -7, 16.5), "Head_Pivot", sym=True)
    k.pv("Ear_*_Pivot", (1.75, -6.625, 15.875), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", (1.5, -4.5, 8.5), "Root", sym=True)
    k.pv("Leg_*B_Pivot", (1.5, 4.75, 8.5), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 6, 10.5), "Root")
    return k


def forest_owl():
    k = Kreatur("Forest Owl", ZONE, "Vogel · fliegt, landet, dreht Kopf",
                dict(braun="#7C5836", braun_hell="#94704A", fluegel="#4E3722", fluegel_hell="#664A2E",
                     gesicht="#EFE3CE", gesicht_schatten="#DCCCB0", moos="#58993E", moos_hell="#77B556",
                     auge="#F5B82E", auge_rand="#3A2A1C", pupille="#141414", glanz="#FFFFFF",
                     schnabel="#B8864B", schnabel_dunkel="#946A36", krallen="#E2B23C"),
                "Aufrechte Eule wie die Vorlage: großer Kopf mit Federohren, heller Gesichtsschleier, "
                "riesige gelbe Augen mit dunklem Ring, Hakenschnabel. Helle Brust mit braunen "
                "Winkel-Tupfen. Flügel dunkelbraun mit Moosbüscheln, Schwanzfedern hinten. Gelbe Füße. "
                "Fliegt (Wing-Pivots oben an der Schulter), Kopf kann sich drehen.")
    for s in (1,):
        k.b("Foot_*", (0.75, 2.25), (-1.5, 0.25), (0, 0.75), "krallen", sym=True)
        for x in ((0.75, 1), (1.375, 1.625), (2, 2.25)):
            pass
    for x in ((0.75, 1.0), (1.25, 1.5), (2, 2.25)):
        k.b("Foot_*", x, (-1.75, -1.5), (0, 0.5), "schnabel_dunkel", sym=True)
    # Körper
    k.b("Body", (-3, 3), (-2.5, 2.5), (0.75, 7.5), "braun")
    k.b("Body", (-2.25, 2.25), (-2.75, -2.5), (1, 7.25), "gesicht")
    for z in (2, 3.5, 5):
        for x0 in (-1.5, 0, 1.5) if z != 3.5 else (-0.75, 0.75):
            k.b("Body", (x0 - 0.25, x0 + 0.25), (-2.75, -2.5), (z, z + 0.25), "braun_hell")
            k.b("Body", (x0 - 0.5, x0 - 0.25), (-2.75, -2.5), (z + 0.25, z + 0.5), "braun_hell")
            k.b("Body", (x0 + 0.25, x0 + 0.5), (-2.75, -2.5), (z + 0.25, z + 0.5), "braun_hell")
    k.b("Body", (-3, 3), (-2.5, 2.5), (0.75, 1.25), "fluegel")
    flecken(k, "Body", [((-2, -0.5), (2.5, 2.75), (2, 3.5), "braun_hell"), ((0.5, 2), (2.5, 2.75), (4.5, 6), "braun_hell")])
    # Kopf
    k.b("Head", (-3.5, 3.5), (-3, 3), (7.5, 12.5), "braun")
    k.b("Head", (-3.25, 3.25), (-3.25, -3), (8, 12), "gesicht")
    k.b("Head", (-3.25, 3.25), (-3.25, -3), (8, 8.25), "gesicht_schatten")
    k.b("Head", (-0.5, 0.5), (-3.25, -3), (10.5, 12), "braun")
    k.b("Head", (-1, 1), (-3.25, -3), (11.5, 12), "braun")
    k.b("Head", (0.75, 3), (-3.5, -3.25), (8.75, 11.25), "auge_rand", sym=True)
    k.b("Head", (1, 2.75), (-3.5, -3.25), (9, 11), "auge", sym=True)
    k.b("Head", (1.5, 2.25), (-3.5, -3.25), (9.5, 10.5), "pupille", sym=True)
    k.b("Head", (1.5, 1.75), (-3.5, -3.25), (10.25, 10.5), "glanz", sym=True)
    k.b("Head", (-0.5, 0.5), (-3.75, -3.25), (8.75, 10.25), "schnabel")
    k.b("Head", (-0.25, 0.25), (-3.75, -3.5), (8.25, 8.75), "schnabel_dunkel")
    flecken(k, "Head", [((-2, 0), (-1.5, 0.5), (12.5, 12.75), "braun_hell"), ((0.75, 2.5), (0.75, 2.5), (12.5, 12.75), "braun_hell"),
                        ((-1.5, 1.5), (3, 3.25), (9, 11.5), "braun_hell")])
    k.b("Federohr_*", (2.5, 3.5), (-1, 0.5), (12.25, 13.5), "braun", sym=True)
    k.b("Federohr_*", (3, 3.75), (-1, 0.5), (13.5, 14.25), "fluegel", sym=True)
    k.pv("Federohr_*_Pivot", (3, -0.25, 12.5), "Head_Pivot", sym=True)
    # Flügel
    k.b("Wing_*", (3, 3.75), (-2, 2.5), (2, 7.75), "fluegel", sym=True)
    k.b("Wing_*", (3, 3.75), (0.5, 3), (1, 2), "fluegel", sym=True)
    k.b("Wing_*", (3.75, 4), (-1.5, 2.25), (5.5, 6), "fluegel_hell", sym=True)
    k.b("Wing_*", (3.75, 4), (-1, 2.25), (3.75, 4.25), "fluegel_hell", sym=True)
    k.b("Wing_*", (3.75, 4), (0, 2.75), (2, 2.5), "fluegel_hell", sym=True)
    k.b("Wing_*", (3.75, 4.25), (-1.25, 0.5), (6, 7.25), "moos", sym=True)
    k.b("Wing_*", (4, 4.5), (-0.75, 0), (6.75, 7.5), "moos_hell", sym=True)
    k.b("Wing_*", (3.75, 4.25), (0.75, 2), (4.25, 5.25), "moos", sym=True)
    # Schwanz
    k.b("Tail", (-1.5, 1.5), (2.5, 3.5), (0.5, 3), "fluegel")
    k.b("Tail", (-1, 1), (3.5, 4), (0.25, 1.75), "fluegel_hell")
    # schräg angebaute Teile
    k.dreh("Federohr_*", (-8, 18, 0), sym=True)
    k.dreh("Head", (0, 8, 0))
    k.dreh("Wing_*", (0, -6, 0), sym=True)
    k.dreh("Tail", (-12, 0, 0))
    for i, (x, z, r) in enumerate(((-1.25, 6.25, (10, 0, 8)), (1, 4.5, (8, 0, -10)), (-0.25, 2.75, (6, 0, 6)))):
        bausch(k, f"Brustfeder#{i+1}", (x, -2.75, z), (1.75, 1.25), "-y", "gesicht_schatten", rot=r, dicke=0.5)
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, 0, 7.5), "Root")
    k.pv("Wing_*_Pivot", (3, 0, 7.5), "Root", sym=True)
    k.pv("Foot_*_Pivot", (1.5, -0.5, 0.75), "Root", sym=True)
    k.pv("Tail_Pivot", (0, 2.5, 2.5), "Root")
    return k


ALLE = [moss_fox, mushroom_badger, bark_stag, forest_owl]
