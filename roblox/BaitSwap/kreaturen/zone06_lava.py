"""Zone 6 – Lava Gorge (Lavaschlucht)."""
import random
from skizze import Kreatur
from teile import auge, seitenauge, flecken, bausch, q
from bauarten import echse, skorpion, humanoid, vogel, risse, zacken

ZONE = "Zone 6 · Lava Gorge"


def flammen(k, eltern, basis, n, farben=("flamme", "flamme_hell", "funke"), seed=1, h=(1.5, 2.5), streu=0.75):
    """Flammenzungen: mehrere schräge Säulen, unten dunkel-orange, oben hell."""
    rnd = random.Random(seed)
    x0, y0, z0 = basis
    fa, fb, fc = farben
    for i in range(n):
        x, y = q(x0 + rnd.uniform(-streu, streu)), q(y0 + rnd.uniform(-streu, streu))
        hh = q(rnd.uniform(*h))
        nm = f"Flamme#{eltern}{i+1}"
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 + 0.125), (y - 0.25, y + 0.25), (z0, q(z0 + hh * 0.55)), fa)
        k.b(nm, (x - 0.25 + 0.125, x + 0.25 + 0.125), (y - 0.125 - 0.125, y + 0.125 + 0.125), (q(z0 + hh * 0.55), q(z0 + hh * 0.85)), fb)
        k.b(nm, (x, x + 0.25), (y - 0.125 - 0.125 + 0.125, y + 0.125), (q(z0 + hh * 0.85), q(z0 + hh) + 0.25), fc)
        k.dreh(nm, (rnd.uniform(-25, 10), rnd.uniform(-20, 20), 0), um=(x, y, z0), eltern=eltern)


def ember_salamander():
    k = Kreatur("Ember Salamander", ZONE, "Echse · huscht, faucht Funken",
                dict(haut="#261C1D^", haut_hell="#3A2B2A", haut_dunkel="#181112", bauch="#4A2E24", maul="#120C0C",
                     lava="#FF5500*", glut="#FF8A1F*", flamme="#FF5500*", flamme_hell="#FFB703*", funke="#FFF07C*",
                     zeh="#1A1213", auge="#FFB703*", glanz="#FFFFFF"),
                "Kohlschwarzer Salamander mit leuchtenden Lava-Rissen über Rücken, Flanken und Schwanz. "
                "Flammen-Stacheln entlang der Wirbelsäule (je eigenes Teil, nach hinten gekippt), "
                "Schwanzspitze brennt (5 Flammenzungen, schräg). Glühende Augen, dunkler Bauch mit "
                "Glut-Schimmer. Schwanz in S-Kurve.")
    echse(k, dict(bw=2.25, by=(-3.75, 3.75), bz=(1.25, 3.5), hw=2, hy=(-7, -3.75), hz=(1.25, 3.5), sy=(-8.5, -7),
                  ax=(1, 2), az=(3.25, 4), ay=(-6.5, -5.5), bein_h=2, zeh="zeh",
                  schwanz=[(1.5, 2.5, 1.25, 3.25), (1.25, 2.5, 1.25, 3), (1, 2.25, 1.25, 2.75), (0.75, 2, 1.25, 2.5)],
                  schwanz_dreh=[(0, 0, 10), (4, 0, -14), (8, 0, -16), (10, 0, 12)]))
    risse(k, ((-2.25, 2.25), (-3.75, 3.75), (1.25, 3.5)), "lava", seed=3, dichte=1.2, seiten="zxX", laenge=(4, 9))
    risse(k, ((-2, 2), (-7, -3.75), (1.25, 3.5)), "lava", seed=6, dichte=0.8, seiten="z", laenge=(3, 5))
    k.f((-1.75, 1.75), (-3.5, 3.5), (1, 1.25), "glut")
    zacken(k, "Body", [(0, y, 3.5, 0.75, 1.25) for y in (-3, -1.5, 0, 1.5, 3)], "flamme", "flamme_hell", dreh=(-22, 0, 0))
    zacken(k, "Tail", [(0, 5, 3.25, 0.5, 1)], "flamme", "flamme_hell", dreh=(-22, 0, 0))
    y = 3.75 + 2.5 + 2.5 + 2.25
    flammen(k, "Tail4", (0, y + 1, 2.5), 5, seed=4, h=(1.25, 2.5), streu=0.5)
    return k


def ash_scorpion():
    k = Kreatur("Ash Scorpion", ZONE, "Krabbler · gräbt sich ein, sticht mit Glutstachel",
                dict(panzer="#2B2524^", panzer_hell="#3D3433", panzer_dunkel="#1C1817", lava="#FF4500*",
                     gift="#FFAA00*", gift_hell="#FFE066*", auge="#FF4500*", glanz="#FFFFFF"),
                "Wie der Sand Scorpion gebaut (gleiche Gelenke), aber aschgrau-schwarz mit leuchtenden "
                "Lava-Rissen auf jedem Segment, Scheren und Schwanzgliedern. Glühender Stachel "
                "(Orange → Gelb), rot glühende Augen. Schwanz stärker eingerollt.")
    skorpion(k, {})
    risse(k, ((-2.75, 2.75), (-4, 5.25), (2, 4.25)), "lava", seed=2, dichte=1.5, seiten="zxX", laenge=(3, 8))
    for x in (3, -6):
        risse(k, ((x, x + 3), (-9.75, -7), (1.5, 4)), "lava", seed=7 + x, dichte=2, seiten="z", laenge=(3, 5))
    return k


def magma_golem():
    k = Kreatur("Magma Golem", ZONE, "Riese · stapft, schlägt auf den Boden, Glut fliegt",
                dict(stein="#2D2627^", stein_dunkel="#1E1919", stein_hell="#3F3534", lava="#FF5A00*",
                     lava_hell="#FF9A3C*", kern="#FFE066*", kern_rand="#FF8A00*", glut="#FFB347*",
                     auge="#FFE066*", glanz="#FFFFFF"),
                "Massiger Stein-Riese wie die Vorlage: breite Schultern (schräg), lange Arme mit riesigen "
                "Fäusten, kurze Beine. Überall verzweigte Lava-Risse, auf der Brust ein glühender "
                "Kern (gestuft gelb → orange). Brauen-Kante über glühenden Augen, Schulter-Brocken "
                "schräg aufgesetzt. 6 Glut-Brocken schweben um ihn (eigene Teile 'Glut#', gedreht).")
    S = humanoid(k, dict(s=1.25))
    for box, sd, se in ((((S(-4), S(4)), (S(-2.25), S(2.25)), (S(7), S(12))), 1, "YyxX"),
                        (((S(4.25), S(7)), (S(-1.75), S(1.75)), (S(3.5), S(6.5))), 2, "xYz"),
                        (((S(-7), S(-4.25)), (S(-1.75), S(1.75)), (S(3.5), S(6.5))), 3, "XYz"),
                        (((S(4.5), S(6.5)), (S(-1.25), S(1.25)), (S(6.5), S(10.5))), 4, "xY"),
                        (((S(-6.5), S(-4.5)), (S(-1.25), S(1.25)), (S(6.5), S(10.5))), 5, "XY"),
                        (((S(1), S(3.25)), (S(-1.25), S(1.25)), (S(0.75), S(5.5))), 6, "xY"),
                        (((S(-3.25), S(-1)), (S(-1.25), S(1.25)), (S(0.75), S(5.5))), 7, "XY"),
                        (((S(-1.75), S(1.75)), (S(-2.25), S(1)), (S(12), S(14.75))), 8, "z")):
        risse(k, box, "lava", seed=sd, dichte=2.8, seiten=se, laenge=(4, 9))
    # Brustkern
    y = S(-2.25)
    k.b("Body", (S(-1.5), S(1.5)), (y - 0.25, y), (S(8.5), S(11)), "kern_rand")
    k.b("Body", (S(-1), S(1)), (y - 0.5, y - 0.25), (S(9), S(10.5)), "kern")
    k.b("Body", (S(-0.5), S(0.5)), (y - 0.75, y - 0.5), (S(9.5), S(10)), "kern")
    k.f((S(-3), S(3)), (S(-2.5), S(-2.25)), (S(7.5), S(8)), "lava_hell")
    # Brauen
    k.b("Head", (S(-1.75), S(1.75)), (S(-2.75), S(-2.25)), (S(13.25), S(13.75)), "stein_dunkel")
    k.f((S(0.5), S(1.5)), (S(-2.5), S(-2.25)), (S(12.75), S(13.25)), "auge", sym=True)
    # Schulterbrocken
    for i, (x, rot) in enumerate(((S(5), (10, -20, 0)), (S(-5), (-8, 22, 0)))):
        nm = f"Brocken#{i+1}"
        k.b(nm, (x - 1, x + 1), (S(-1), S(1)), (S(13.5), S(15)), "stein_hell")
        k.b(nm, (x - 0.5, x + 0.5), (S(-0.5), S(0.5)), (S(15), S(15.75)), "stein")
        k.b(nm, (x - 1, x + 1), (S(-1), S(-0.75)), (S(13.75), S(14)), "lava")
        k.dreh(nm, rot, um=(x, 0, S(13.5)), eltern="Schulter_R" if x > 0 else "Schulter_L")
    # Glut
    rnd = random.Random(8)
    for i, (x, y, z) in enumerate(((-8, -3, 18), (7.5, -2, 20), (-6, 2.5, 21), (9, 2, 14), (-9.5, 0, 12), (3, -4, 21.5))):
        nm = f"Glut#{i+1}"
        w = (0.75, 0.5, 0.75, 0.5, 0.5, 0.75)[i]
        k.b(nm, (x, x + w), (y, y + w), (z, z + w), "glut" if i % 2 else "lava_hell")
        k.dreh(nm, (rnd.uniform(-35, 35), rnd.uniform(-35, 35), rnd.uniform(-35, 35)), um=(x, y, z), eltern="Root")
    return k


def phoenix_chick():
    k = Kreatur("Ember Phoenix Chick", ZONE, "Vogel · flattert, hüpft, sprüht Funken",
                dict(koerper="#FF4D1A", kopf="#FF4D1A", brust="#FFB703", brust_schatten="#F29A00", tupfen="#FF7A1A",
                     fluegel="#E03A12", fluegel_hell="#FF6A2A", feder="#FF7A1A", feder_spitze="#FFD23F*",
                     schopf="#FF7A1A*", schopf_hell="#FFF07C*", schnabel="#F79D1E", schnabel_hell="#FFC14D",
                     schnabel_spitze="#B85E0A", braue="#C22E0E", auge="#2A0E06", glanz="#FFFFFF",
                     fuss="#F79D1E", kralle="#7A3A0A", funke="#FFF07C*", funke2="#FFB703*"),
                "Rundes Küken (Kopf fast so groß wie der Körper), rot-orange mit gelbem Bauch. "
                "Flammen-Haube aus 5 glühenden Federn (je schräg), Flügel mit glühenden Spitzen, "
                "kurzer Fächerschwanz mit Glutspitzen. Gelber Schnabel, glänzende Knopfaugen. "
                "5 Funken schweben um den Kopf (eigene Teile 'Funke#', gedreht).")
    vogel(k, dict(bw=2.5, by=(-2.25, 2.25), bz=(1.75, 5.5), hw=2.5, hy=(-2.5, 2.25), hz=(5.25, 9.5), schnabel_l=1,
                  schopf=[(-1, 2, (30, -18, 0)), (0, 3, (35, 0, 0)), (1, 2, (30, 18, 0)), (-0.5, 1.5, (55, -8, 0)), (0.5, 1.5, (55, 8, 0))],
                  schwanz_n=5, schwanz_l=2.5, bein_h=0.75, seed=6))
    rnd = random.Random(5)
    for i, (x, y, z) in enumerate(((-3.75, -1.5, 10.5), (3.5, -2, 11.25), (-2.5, 1.5, 12.5), (2.75, 2, 9.75), (0.75, -3, 13))):
        nm = f"Funke#{i+1}"
        k.b(nm, (x, x + 0.5), (y, y + 0.5), (z, z + 0.5), "funke" if i % 2 else "funke2")
        k.dreh(nm, (rnd.uniform(-40, 40), rnd.uniform(-40, 40), 45), um=(x, y, z), eltern="Root")
    return k


ALLE = [ember_salamander, ash_scorpion, magma_golem, phoenix_chick]
