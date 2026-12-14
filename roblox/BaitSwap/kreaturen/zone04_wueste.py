"""Zone 4 – Dune Canyon (Wüste)."""
from skizze import Kreatur
from teile import auge, seitenauge, flecken, bausch, q
from bauarten import skorpion, laeufer, vogel, risse, zacken

ZONE = "Zone 4 · Dune Canyon"


def sand_scorpion():
    k = Kreatur("Sand Scorpion", ZONE, "Krabbler · huscht, droht mit Stachel, zwickt",
                dict(panzer="#D9A75A", panzer_hell="#E8BF7A", panzer_dunkel="#9C7134", gold="#F2B738",
                     gift="#F2B738", gift_hell="#FFD866", auge="#FF9E1B", glanz="#FFFFFF"),
                "Sandfarbener Segmentpanzer mit dunklen Fugen und hellen Rückenplatten. Schwanz aus 5 "
                "Gliedern, jedes am Gelenk weiter nach oben gekippt (22–40°) → eingerollter Bogen über dem "
                "Rücken, goldener Giftstachel. Große Scheren (Arm + Claw, angehoben), 4 gefächerte "
                "Beinpaare mit Knick. Bernstein-Augen vorne + 2 oben.")
    skorpion(k, {})
    for y in (-0.5, 1.5, 3.5):
        k.b("Body", (-0.25, 0.25), (y - 0.25, y + 0.25), (4.25, 4.5), "gold")
    risse(k, ((-2.5, 2.5), (-4, 5.25), (2, 4)), "panzer_hell", seed=4, dichte=0.6, seiten="xXz", laenge=(2, 4))
    return k


def cactus_armadillo():
    k = Kreatur("Cactus Armadillo", ZONE, "Vierbeiner · trippelt, rollt sich ein",
                dict(kaktus="#4E944F^", kaktus_hell="#64AE5F", kaktus_dunkel="#3B7A3D", stachel="#E8DFB5!",
                     bluete="#F28482", bluete_hell="#F7A8A3", bluete_mitte="#F6D06B", haut="#D8B27E",
                     haut_hell="#E6C799", haut_dunkel="#B8915E", nase="#5A4330", auge="#1A1612", glanz="#FFFFFF"),
                "Wie die Vorlage: Rückenpanzer ist ein runder Kaktus (3 Stufen) mit senkrechten Rippen, "
                "vielen hellen Stacheln und 4 rosa Blüten oben (jede leicht schräg). Darunter "
                "sandfarbener Körper, lange Schnauze, Ohren schräg nach außen, kurze Beine mit Krallen, "
                "geringelter Schwanz (2 Glieder, nach unten).")
    for ly, n in (((-3.75, -2.25), "F"), ((2.25, 3.75), "B")):
        leg = "Leg_*" + n
        k.b(leg, (2, 3.5), ly, (0.5, 3), "haut", sym=True)
        k.b(leg, (2, 3.5), (ly[0] - 0.5, ly[1]), (0, 0.5), "haut_dunkel", sym=True)
        for x in ((2, 2.25), (2.625, 2.875), (3.25, 3.5)):
            k.b(leg, x, (ly[0] - 0.75, ly[0] - 0.5), (0, 0.25), "nase", sym=True)
        k.pv(f"{leg}_Pivot", (2.75, (ly[0] + ly[1]) / 2, 3), "Root", sym=True)
    k.b("Body", (-3.5, 3.5), (-4, 4), (1.75, 3.5), "haut")
    k.b("Body", (-3, 3), (-4.25, -4), (2, 3.25), "haut_hell")
    # Kaktus-Panzer
    k.b("Body", (-4.25, 4.25), (-4.5, 4.5), (2.75, 4.75), "kaktus")
    k.b("Body", (-3.75, 3.75), (-4, 4), (4.75, 6.5), "kaktus")
    k.b("Body", (-2.75, 2.75), (-3, 3), (6.5, 7.75), "kaktus")
    k.b("Body", (-1.5, 1.5), (-1.75, 1.75), (7.75, 8.25), "kaktus_hell")
    for x in (-3, -1.25, 0.5, 2.25):
        k.f((x, x + 0.25), (-4.5, 4.5), (2.75, 8.25), "kaktus_dunkel")
    for x in (-2.25, -0.5, 1.25, 3):
        k.f((x, x + 0.5), (-4.5, 4.5), (2.75, 8.25), "kaktus_hell")
    k.b("Body", (-4.25, 4.25), (-4.5, 4.5), (2.75, 3), "kaktus_dunkel")
    import random
    rnd = random.Random(11)
    pts = []
    for sx in (1, -1):
        for y in (-3.5, -2, -0.5, 1, 2.5, 3.75):
            for z in (3.25, 4.25, 5.5):
                xs = 4.25 if z < 4.75 else 3.75
                pts.append(((xs * sx, xs * sx + 0.25 * sx), (y, y + 0.25), (z, z + 0.25)))
    for x in (-3.25, -1.5, 0.25, 2):
        for y in (-3.5, -1.5, 0.5, 2.5):
            z = 6.5 if abs(x) > 2.5 or abs(y) > 2.5 else 7.75
            pts.append(((x, x + 0.25), (y, y + 0.25), (z, z + 0.25)))
    for x in (-3.25, -1.5, 0.25, 2):
        pts.append(((x, x + 0.25), (-4.75, -4.5), (rnd.choice([3.5, 4.25]), rnd.choice([3.5, 4.25]) + 0.25)))
        pts.append(((x, x + 0.25), (4.5, 4.75), (4, 4.25)))
    for x, y, z in pts:
        x = tuple(sorted(x))
        k.b("Body", x, y, z, "stachel")
    for i, (x, y, z, r) in enumerate(((-1, -1, 8.25, (8, -6, 0)), (1.5, 1, 8.25, (-6, 10, 0)), (-3, 2, 6.5, (0, -25, 0)), (3, -2.25, 6.5, (-8, 25, 0)))):
        nm = f"Bluete#{i+1}"
        k.b(nm, (x - 0.75, x + 0.75), (y - 0.75, y + 0.75), (z, z + 0.5), "bluete")
        k.b(nm, (x - 0.5, x + 0.5), (y - 0.5, y + 0.5), (z + 0.5, z + 1), "bluete_hell")
        k.b(nm, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (z + 0.75, z + 1.25), "bluete_mitte")
        k.b(nm, (x - 1, x - 0.75), (y - 0.25, y + 0.25), (z, z + 0.5), "bluete")
        k.b(nm, (x + 0.75, x + 1), (y - 0.25, y + 0.25), (z, z + 0.5), "bluete")
        k.dreh(nm, r, um=(x, y, z))
    # Kopf
    k.b("Head", (-1.75, 1.75), (-7, -3.75), (1.75, 4.5), "haut")
    k.b("Head", (-1.5, 1.5), (-6.5, -4), (4.5, 4.75), "haut_dunkel")
    k.b("Head", (-1, 1), (-9, -7), (2, 3.5), "haut")
    k.b("Head", (-1, 1), (-9, -7), (2, 2.25), "haut_dunkel")
    k.b("Head", (-0.75, 0.75), (-9.25, -9), (2.5, 3.5), "nase")
    k.b("Head", (-0.75, 0.75), (-7.75, -7), (3.5, 3.75), "haut_hell")
    seitenauge(k, "Head", 1.75, (-6.25, -5.5), (3.25, 4), farben=("auge", None, "glanz"))
    k.b("Head", (1.5, 1.75), (-5, -4.25), (2, 3), "haut_hell", sym=True)
    k.b("Ear_*", (1, 1.75), (-4.5, -3.75), (4.5, 6), "haut", sym=True)
    k.b("Ear_*", (1.25, 1.5), (-4.75, -4.5), (4.75, 5.75), "bluete_hell", sym=True)
    k.pv("Head_Pivot", (0, -4, 3), "Root")
    k.pv("Ear_*_Pivot", (1.375, -4.125, 4.5), "Head_Pivot", sym=True)
    k.dreh("Ear_*", (-10, 22, 0), sym=True)
    k.dreh("Head", (4, 0, 0))
    # Schwanz
    k.b("Tail", (-0.75, 0.75), (4, 6.25), (1.75, 2.75), "haut")
    for y in (4.75, 5.75):
        k.b("Tail", (-0.75, 0.75), (y, y + 0.25), (1.75, 2.75), "haut_dunkel")
    k.b("Tail2", (-0.5, 0.5), (6.25, 8.5), (1.75, 2.5), "haut")
    for y in (7, 7.75):
        k.b("Tail2", (-0.5, 0.5), (y, y + 0.25), (1.75, 2.5), "haut_dunkel")
    k.pv("Tail_Pivot", (0, 4, 2.25), "Root")
    k.pv("Tail2_Pivot", (0, 6.25, 2.125), "Tail_Pivot")
    k.dreh("Tail", (-12, 0, 0))
    k.dreh("Tail2", (-10, 0, 0))
    return k


def dune_jackal():
    k = Kreatur("Dune Jackal", ZONE, "Vierbeiner · trabt, heult, schnüffelt",
                dict(fell="#DFA95B", fell_hell="#EBBF7C", fell_dunkel="#BF8A44", sattel="#4A3828^",
                     sattel_hell="#5E4934", creme="#F2E2C4", creme_schatten="#E0CCA6", halsband="#C93B2B",
                     perle="#F2C14E", pfote="#8A6438", nase="#241A14", auge="#FFB703", iris="#B86E00",
                     glanz="#FFFFFF"),
                "Schlank und hochbeinig wie die Vorlage. Riesige spitze Ohren (schräg nach außen) mit "
                "cremefarbener Innenseite, dunkler Sattel auf dem Rücken, cremefarbene Kehle und Brust, "
                "rotes Halsband mit goldenen Perlen. Buschiger Schwanz (3 Glieder) hängt mit dunkler "
                "Spitze nach unten. Bernsteinaugen.")
    laeufer(k, dict(bw=2.25, by=(-4.5, 4.75), bz=(5.25, 8.75), lx=(1, 2.25), lyF=(-3.75, -2.5), lyB=(3, 4.25),
                    pfote_h=0.75, hw=2, hy=(-8, -4.5), hz=(8.75, 11.75), sw=1, sy=(-10.75, -8), sz=(8.75, 10),
                    ox=(0.75, 2.25), oy=(-5.5, -4.5), oh=4.5, ax=(0.5, 1.5), az=(10.5, 11.25),
                    ohr_spitze="sattel", ohr_dreh=(-6, 16, 0), kopf_dreh=(-4, 0, 0),
                    schwanz=[(1, 0, 2.5, -0.5, 1.25, "fell"), (1.25, 2.5, 5, -0.75, 1.25, "fell"), (1, 5, 7, -0.75, 0.75, "sattel")],
                    schwanz_dreh=(-32, -10, -6)))
    k.f((-2.25, 2.25), (-2.5, 4.25), (7.25, 8.75), "sattel")
    flecken(k, "Body", [((-1.25, 0), (-2.75, -2.25), (8.75, 9), "sattel_hell"), ((0.5, 1.5), (0.5, 1.25), (8.75, 9), "sattel_hell"),
                        ((-1.5, -0.75), (2.5, 3.5), (8.75, 9), "sattel_hell")])
    k.b("Head", (-1.5, 1.5), (-5.75, -3.75), (8, 8.5), "halsband")
    for x in (-0.875, -0.125, 0.625):
        k.b("Head", (x, x + 0.25), (-6, -5.75), (7.5, 8), "perle")
    k.b("Head", (1.5, 1.75), (-5, -4.5), (7.5, 8), "perle", sym=True)
    return k


def sun_falcon():
    k = Kreatur("Sun Falcon", ZONE, "Vogel · kreist, stößt herab, landet",
                dict(koerper="#F4A226", kopf="#F4A226", brust="#F7E8CE", brust_schatten="#E8D4B0",
                     tupfen="#C86D19", fluegel="#C86D19", fluegel_hell="#F4A226", feder="#E08A1E",
                     feder_spitze="#8A4A10", schopf="#FFD166", schopf_hell="#FFE39A", schnabel="#E8B13A",
                     schnabel_hell="#F5CB62", schnabel_spitze="#5A3A1A", braue="#C86D19", auge="#1A120B",
                     glanz="#FFFFFF", fuss="#F2B230", kralle="#3A2A1A"),
                "Stolzer aufrechter Falke wie die Vorlage: Sonnen-Haube aus 5 gelben Federn, jede schräg "
                "nach hinten gestellt. Hakenschnabel gelb mit dunkler Spitze, cremefarbene Brust mit "
                "orangen Winkel-Tupfen, angelegte Flügel mit 3 schräg überstehenden Schwungfedern, "
                "gefächerter Schwanz (5 Federn, je 9° gespreizt, 25° nach unten).")
    vogel(k, dict(bw=2.25, by=(-2, 2), bz=(2, 7.5), hw=2, hy=(-2.25, 1.5), hz=(7.25, 10.75), schnabel_l=1.25,
                  schopf=[(-1, 2, (35, -12, 0)), (0, 2.75, (40, 0, 0)), (1, 2, (35, 12, 0)), (-0.5, 1.5, (60, -6, 0)), (0.5, 1.5, (60, 6, 0))],
                  schwanz_n=5, schwanz_l=4, kopf_dreh=(0, 0, -8)))
    return k


ALLE = [sand_scorpion, cactus_armadillo, dune_jackal, sun_falcon]
