"""Zone 5 – Shadow Swamp (Schattensumpf)."""
from skizze import Kreatur
from teile import auge, seitenauge, flecken, bausch, q
from bauarten import echse, risse, zacken

ZONE = "Zone 5 · Shadow Swamp"


def mire_newt():
    k = Kreatur("Mire Newt", ZONE, "Echse · kriecht, paddelt, schnappt",
                dict(haut="#4A5D23^", haut_hell="#6B8E23", haut_dunkel="#36451A", bauch="#98A66E",
                     maul="#2B3514", fleck="#2A3612", punkt="#AACC00*", kamm="#6B8E23", kamm_hell="#8AAD3A",
                     zeh="#5E7A2A", auge="#141A08", glanz="#FFFFFF"),
                "Flacher olivgrüner Molch wie die Vorlage: dunkle Flecken, leuchtende Lime-Punkte auf "
                "Rücken und Schwanz. Glubschaugen oben am Kopf. Gespreizte Beine mit Schwimmzehen (je "
                "Zeh einzeln aufgefächert). Gezackter Rückenkamm, Schwanz aus 4 Gliedern schwingt "
                "seitlich (S-Kurve: Rz −12/+15/+18/+14).")
    echse(k, dict(bw=2.25, by=(-3.5, 3.5), bz=(1, 2.75), hw=2.25, hy=(-6.5, -3.5), hz=(1, 2.75), sy=(-7.5, -6.5),
                  ax=(1.25, 2.25), az=(2.75, 3.5), ay=(-5.75, -4.75), glotz=True, bein_h=1.75, zeh="zeh",
                  schwanz=[(1.75, 2.5, 1, 2.5), (1.25, 2.5, 1, 2.25), (0.75, 2.25, 1, 2), (0.5, 2, 1.25, 1.75)],
                  schwanz_dreh=[(0, 0, -12), (0, 0, 15), (0, 0, 18), (0, 0, 14)]))
    k.f((-2.25, 2.25), (-3.5, 3.5), (2.5, 2.75), "haut_hell")
    flecken(k, "Body", [((-1.75, -0.75), (-2.5, -1.5), (2.75, 3), "fleck"), ((0.5, 1.75), (-0.5, 0.75), (2.75, 3), "fleck"),
                        ((-1.5, -0.5), (1.5, 2.5), (2.75, 3), "fleck"), ((2.25, 2.5), (-2, -1), (1.75, 2.5), "fleck"),
                        ((-2.5, -2.25), (0.5, 1.75), (1.5, 2.25), "fleck")])
    for x, y in ((-1, -0.75), (1.25, -2.25), (0, 1.25), (1.5, 2.25), (-1.75, 0.25)):
        k.b("Body", (x, x + 0.25), (y, y + 0.25), (2.75, 3), "punkt")
    for t, (x, y) in (("Tail", (0.75, 4.25)), ("Tail", (-1, 5.25)), ("Tail2", (0.5, 6.5)), ("Tail3", (-0.25, 8.75))):
        k.b(t, (x, x + 0.25), (y, y + 0.25), (2.25 if t == "Tail" else 2, 2.5 if t == "Tail" else 2.25), "punkt")
    k.b("Head", (-1, 1), (-6, -4.5), (2.75, 3), "haut_hell")
    k.b("Head", (-0.5, 0.5), (-5, -4.25), (2.75, 3), "punkt")
    zacken(k, "Body", [(0, y, 2.75, 0.5, 0.75) for y in (-2.75, -1.5, -0.25, 1, 2.25)], "kamm", "kamm_hell", dreh=(-12, 0, 0))
    zacken(k, "Tail", [(0, y, 2.5, 0.5, 0.75) for y in (4, 5.25)], "kamm", "kamm_hell", dreh=(-15, 0, 0))
    zacken(k, "Tail2", [(0, y, 2.25, 0.5, 0.5) for y in (6.5, 7.5)], "kamm", "kamm_hell", dreh=(-15, 0, 0))
    return k


def wisp_toad():
    k = Kreatur("Wisp Toad", ZONE, "Kröte · hüpft, bläht sich, Irrlicht schwebt",
                dict(haut="#2F4538^", haut_hell="#3E5A49", warze="#1E2D24", warze_hell="#4D6B57",
                     bauch="#6B7F70", bauch_hell="#8A9C8E", maul="#18231C", auge="#64FFDA*", pupille="#0E1A16",
                     glanz="#FFFFFF", orb="#64FFDA*", orb_kern="#E0FFF7*", flamme="#2BD9B0*~", zeh="#26382D"),
                "Breite dunkelgrüne Kröte, sitzend. Warzen in 2 Tönen, heller Bauch, Kehlsack. Große "
                "leuchtende Türkis-Augen oben auf dem Kopf (Augenhöcker). Hinterbeine seitlich "
                "eingeknickt, Vorderbeine nach außen gedreht. Über dem Kopf schwebt das Irrlicht "
                "(eigenes Teil 'Wisp', nicht verbunden): Kugel mit hellem Kern + 4 schräge Flammenzungen.")
    # Körper
    k.b("Body", (-3.5, 3.5), (-3, 3.5), (1, 4.5), "haut")
    k.b("Body", (-3, 3), (-2.5, 3), (4.5, 5.25), "haut")
    k.b("Body", (-3.75, 3.75), (-2, 3), (1.5, 3.75), "haut")
    k.b("Body", (-2.75, 2.75), (-3.25, 2.5), (0.75, 2.75), "bauch")
    k.b("Body", (-2, 2), (-3.5, -3), (1.25, 2.5), "bauch_hell")
    # Kopf (vorne, breit)
    k.b("Head", (-3.25, 3.25), (-5.75, -2.5), (2.25, 5), "haut")
    k.b("Head", (-3, 3), (-6, -5.75), (2.5, 4.5), "haut_hell")
    k.b("Head", (-3, 3), (-6, -3), (2.25, 2.5), "maul")
    k.b("Head", (-2.75, 2.75), (-5.75, -3), (1.75, 2.25), "bauch")
    k.b("Head", (-2.5, 2.5), (-6, -5.75), (3.25, 3.5), "maul")
    k.b("Head", (1.25, 3), (-5.25, -3.25), (5, 6.25), "haut", sym=True)
    k.b("Head", (1.5, 3.25), (-5.5, -3.75), (5.25, 6.5), "auge", sym=True)
    k.b("Head", (2, 2.75), (-5.5, -5.25), (5.5, 6.25), "pupille", sym=True)
    k.b("Head", (1.5, 1.75), (-5.5, -5.25), (6.25, 6.5), "glanz", sym=True)
    k.b("Head", (1.25, 3.25), (-5.25, -3.5), (6.5, 6.75), "warze", sym=True)
    k.b("Head", (0.25, 0.5), (-6, -5.75), (4, 4.25), "warze", sym=True)
    k.pv("Head_Pivot", (0, -2.5, 3.5), "Root")
    # Warzen
    for i, (x, y, z) in enumerate(((-2, -1.5, 5.25), (1.25, 0, 5.25), (-0.5, 1.75, 5.25), (2.25, 2, 4.5), (-3, 0.5, 4.5),
                                   (3.75, 0, 2.75), (-3.75, 1.75, 3), (0.25, -1, 5.25), (-1.5, 2.75, 4.75))):
        c = "warze" if i % 2 else "warze_hell"
        k.b("Body", (x, x + 0.5), (y, y + 0.5), (z, z + 0.25), c)
    flecken(k, "Body", [((-1.5, 0), (-1, 0.5), (5.25, 5.5), "warze"), ((0.75, 2), (1.5, 2.5), (5.25, 5.5), "warze")])
    # Hinterbeine
    k.b("Leg_*B", (3, 5.5), (0, 3.5), (0.5, 3), "haut", sym=True)
    k.b("Leg_*B", (3.25, 5.25), (0.25, 3.25), (2.75, 3.25), "haut_hell", sym=True)
    k.b("Leg_*B", (3.5, 5.75), (-2, 0.5), (0, 0.75), "haut", sym=True)
    for t, x in enumerate((3.75, 4.5, 5.25)):
        k.b(f"Zeh#B{t}*", (x, x + 0.5), (-3, -1.75), (0, 0.25), "zeh", sym=True)
        k.dreh(f"Zeh#B{t}*", (0, 0, (t - 1) * 16), um=(x + 0.25, -1.75, 0), eltern="Leg_*B", sym=True)
    k.pv("Leg_*B_Pivot", (3.25, 2, 2.5), "Root", sym=True)
    k.dreh("Leg_*B", (0, 0, 10), sym=True)
    # Vorderbeine
    k.b("Leg_*F", (2.5, 3.5), (-3.5, -2.5), (0.5, 3), "haut", sym=True)
    k.b("Leg_*F", (2.25, 4), (-4, -2.25), (0, 0.5), "haut", sym=True)
    for t, x in enumerate((2.25, 3, 3.75)):
        k.b(f"Zeh#F{t}*", (x, x + 0.25), (-4.75, -4), (0, 0.25), "zeh", sym=True)
        k.dreh(f"Zeh#F{t}*", (0, 0, (t - 1) * 18), um=(x + 0.125, -4, 0), eltern="Leg_*F", sym=True)
    k.pv("Leg_*F_Pivot", (3, -3, 3), "Root", sym=True)
    k.dreh("Leg_*F", (0, 8, -12), sym=True)
    # Irrlicht
    k.b("Wisp", (-1.25, 1.25), (-4.75, -2.25), (9, 11.5), "orb")
    k.b("Wisp", (-1.5, 1.5), (-4.5, -2.5), (9.25, 11.25), "orb")
    k.b("Wisp", (-1, 1), (-5, -2), (9.25, 11.25), "orb")
    k.b("Wisp", (-0.5, 0.5), (-4, -3), (9.75, 10.75), "orb_kern")
    k.b("Wisp", (-0.5, 0.5), (-5.25, -5), (9.75, 10.75), "orb_kern")
    for i, (x, y, r) in enumerate(((0, -3.5, (0, 0, 0)), (-0.75, -3, (-15, -18, 0)), (0.75, -4, (15, 20, 0)), (0.25, -2.75, (-25, 8, 0)))):
        nm = f"Flamme#{i+1}"
        h = (2, 1.5, 1.25, 1)[i]
        k.b(nm, (x - 0.5, x + 0.5), (y - 0.5, y + 0.5), (11.25, 11.25 + h), "flamme")
        k.b(nm, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (11.25 + h, 11.75 + h), "orb")
        k.dreh(nm, r, um=(x, y, 11.25), eltern="Wisp")
    k.pv("Wisp_Pivot", (0, -3.5, 10.25), "Root")
    k.dreh("Wisp", (0, 0, 12))
    return k


def shadow_alligator():
    k = Kreatur("Shadow Alligator", ZONE, "Echse · lauert, schnappt, Todesrolle",
                dict(haut="#23202B^", haut_hell="#3A324A", schuppe="#3A324A", schuppe_hell="#4E4462",
                     bauch="#8E867A", bauch_hell="#A39B8E", maul="#5A1F3A", zahn="#E4DED0!", zeh="#1A1720",
                     auge="#B565FF*", glanz="#F0DDFF", ader="#7A3FC0*"),
                "Lang und flach, purpur-schwarz. Reihen von Rückenschuppen (Zacken, je leicht nach hinten "
                "gekippt) über Rücken und Schwanz, schwache violette Glimm-Adern. Lange Schnauze mit "
                "Zahnreihe auf beiden Seiten, rosa-dunkles Maul. Leuchtend lila Augen auf Höckern. "
                "Schwanz aus 5 Gliedern leicht seitlich geschwungen.")
    r = echse(k, dict(bw=2.75, by=(-5, 5), bz=(1.25, 3.5), hw=2.5, hy=(-9, -5), hz=(1.25, 3.75), sy=(-13, -9),
                      ax=(1.5, 2.5), az=(3.75, 4.5), ay=(-8.5, -7.25), zaehne=True, bein_h=2, zeh="zeh",
                      schwanz=[(2.25, 3, 1.25, 3.25), (1.75, 3, 1.25, 3), (1.25, 2.75, 1.25, 2.75), (0.75, 2.5, 1.25, 2.25), (0.5, 2, 1.25, 2)],
                      schwanz_dreh=[(0, 0, 6), (0, 0, 9), (0, 0, 10), (0, 0, 8), (0, 0, 6)]))
    k.b("Head", (-1.75, 1.75), (-13, -9), (2.25, 2.75), "haut")
    k.b("Head", (-1, 1), (-13.25, -12.75), (2.5, 3), "haut_hell")
    k.b("Head", (0.5, 0.75), (-13.25, -13), (2.75, 3), "maul", sym=True)
    k.b("Head", (-1.5, 1.5), (-8.75, -5.25), (3.75, 4), "schuppe")
    pts = []
    for y in (-4.25, -2.75, -1.25, 0.25, 1.75, 3.25):
        pts += [(0.75, y, 3.5, 0.75, 0.75), (-0.75, y, 3.5, 0.75, 0.75), (2, y + 0.5, 3.25, 0.5, 0.5), (-2, y + 0.5, 3.25, 0.5, 0.5)]
    zacken(k, "Body", pts, "schuppe", "schuppe_hell", dreh=(-10, 0, 0))
    y = 5
    for i, (nm, L, z1) in enumerate((("Tail", 3, 3.25), ("Tail2", 3, 3), ("Tail3", 2.75, 2.75), ("Tail4", 2.5, 2.25))):
        zacken(k, nm, [(0.5, y + 0.75, z1, 0.5, 0.75 - 0.1 * i), (-0.5, y + 0.75, z1, 0.5, 0.75 - 0.1 * i),
                       (0, y + L - 0.75, z1, 0.5, 0.75 - 0.1 * i)], "schuppe", "schuppe_hell", dreh=(-14, 0, 0))
        y += L
    risse(k, ((-2.75, 2.75), (-5, 5), (1.25, 3.5)), "ader", seed=5, dichte=0.35, seiten="xX", laenge=(3, 6))
    k.f((-2.75, 2.75), (-5, 5), (1.75, 2), "haut_hell")
    return k


def swamp_basilisk():
    k = Kreatur("Swamp Basilisk", ZONE, "Echse · kauert, spreizt Kragen, Giftblick",
                dict(haut="#1B3B2B^", haut_hell="#26503A", haut_dunkel="#11241B", bauch="#3C5E44",
                     maul="#0B1610", kragen="#11241B", kragen_mitte="#1B3B2B", kragen_rand="#B8F227*",
                     stachel="#2A4A36", stachel_glut="#B8F227*", zahn="#D8D4C8!", zeh="#0E1E16",
                     auge="#B8F227*", glanz="#FFFFFF", ader="#8EC21A*"),
                "Geduckte Echse mit Kobra-Kragen: 7 Kragenplatten fächerförmig um den Kopf, jede schräg "
                "angebaut (Kanten leuchten chartreuse). Lange Giftzähne. Leuchtende Rückenstacheln "
                "(dunkler Fuß, glühende Spitze), schräg nach hinten. Kopf leicht angehoben (−10°), "
                "langer Schwanz aus 5 Gliedern, Spitze aufgebogen. Glimm-Adern an den Flanken.")
    echse(k, dict(bw=2.5, by=(-4, 4.5), bz=(1.75, 4.25), hw=2.25, hy=(-7.75, -4), hz=(2.25, 5), sy=(-9.5, -7.75),
                  ax=(1.25, 2.25), az=(4.25, 5), ay=(-7.25, -6.25), bein_h=2.5, zeh="zeh", kopf_dreh=(-10, 0, 0),
                  schwanz=[(1.75, 3, 1.75, 3.75), (1.25, 3, 1.75, 3.25), (1, 2.75, 1.75, 2.75), (0.75, 2.5, 1.75, 2.5), (0.5, 2, 1.75, 2.25)],
                  schwanz_dreh=[(0, 0, -6), (0, 0, -8), (6, 0, 6), (12, 0, 10), (16, 0, 12)]))
    k.f((-2.5, 2.5), (-4, 4.5), (2, 2.25), "haut_dunkel")
    k.b("Head", (1, 1.5), (-9.5, -9), (1.5, 2.5), "zahn", sym=True)
    k.b("Head", (1.25, 1.5), (-9.5, -9.25), (1.25, 1.5), "zahn", sym=True)
    k.b("Head", (-2, 2), (-9.5, -4.25), (5, 5.25), "haut_dunkel")
    k.b("Head", (-1.25, 1.25), (-7, -4.5), (5.25, 5.5), "haut_hell")
    # Kragen
    for i, ang in enumerate((-70, -45, -20, 0, 20, 45, 70)):
        nm = f"Kragen#{i+1}"
        L = 3.5 if abs(ang) < 50 else 2.75
        yy = -4.5 + 0.25 * i
        k.b(nm, (-0.75, 0.75), (yy, yy + 0.25), (5, 5 + L), "kragen")
        k.b(nm, (-0.5, 0.5), (yy, yy + 0.25), (5.5, 5 + L - 0.5), "kragen_mitte")
        k.b(nm, (-0.75, 0.75), (yy, yy + 0.25), (5 + L - 0.25, 5 + L), "kragen_rand")
        k.b(nm, (-0.75, -0.5), (yy, yy + 0.25), (5 + L - 1, 5 + L), "kragen_rand")
        k.b(nm, (0.5, 0.75), (yy, yy + 0.25), (5 + L - 1, 5 + L), "kragen_rand")
        k.dreh(nm, (-15, ang, 0), um=(0, yy + 0.125, 4), eltern="Head")
    risse(k, ((-2.5, 2.5), (-4, 4.5), (1.75, 4.25)), "ader", seed=9, dichte=0.4, seiten="xX", laenge=(3, 6))
    zacken(k, "Body", [(0, y, 4.25, 0.75, 1.5) for y in (-3, -1.5, 0, 1.5, 3)], "stachel", "stachel_glut", dreh=(-25, 0, 0))
    zacken(k, "Body", [(1.5, y, 4, 0.5, 0.75) for y in (-2.25, 0.75, 3.25)], "stachel", "stachel_glut", sym=True, dreh=(-20, 20, 0))
    zacken(k, "Tail", [(0, 5.75, 3.75, 0.75, 1.25)], "stachel", "stachel_glut", dreh=(-25, 0, 0))
    zacken(k, "Tail2", [(0, 8.75, 3.25, 0.5, 1)], "stachel", "stachel_glut", dreh=(-25, 0, 0))
    return k


ALLE = [mire_newt, wisp_toad, shadow_alligator, swamp_basilisk]
