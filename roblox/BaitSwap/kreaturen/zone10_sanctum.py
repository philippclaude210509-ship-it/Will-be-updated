"""Zone 10 – Core Sanctum (Kern-Heiligtum)."""
import math
import random
from skizze import Kreatur, SKALA
from teile import auge, seitenauge, flecken, bausch, kristall, q
from bauarten import laeufer, fluegel, humanoid, risse, zacken, krallen, braue, fangzahn

ZONE = "Zone 10 · Core Sanctum"
OBSIDIAN = dict(fell="ruestung", fell_hell="ruestung_hell", fell_dunkel="ruestung_tief", creme="ruestung_hell",
                creme_schatten="ruestung", pfote="ruestung_tief", nase="ruestung_tief")


def ring(k, part, c, r, breite, farbe, ebene="xz", hell=None, dicke=0.5):
    cx, cy, cz = c
    n = int(math.ceil(r / 0.25)) + 1
    for i in range(-n, n):
        for j in range(-n, n):
            u, v = (i + 0.5) * 0.25, (j + 0.5) * 0.25
            d = math.hypot(u, v)
            if r - breite <= d <= r:
                col = hell if (hell and d > r - 0.3) else farbe
                u0, v0 = q(i * 0.25), q(j * 0.25)
                if ebene == "xz":
                    k.b(part, (cx + u0, cx + u0 + 0.25), (cy, cy + dicke), (cz + v0, cz + v0 + 0.25), col)
                else:
                    k.b(part, (cx + u0, cx + u0 + 0.25), (cy + v0, cy + v0 + 0.25), (cz, cz + dicke), col)


def wuerfel(k, liste, farben, seed=1, eltern="Root"):
    """Schwebende, schräg gedrehte Würfel: (x, y, z, w)."""
    rnd = random.Random(seed)
    for i, (x, y, z, w) in enumerate(liste):
        nm = f"Wuerfel#{i+1}"
        k.b(nm, (x, x + w), (y, y + w), (z, z + w), farben[0])
        k.b(nm, (x + 0.25, x + w - 0.25), (y - 0.25 + 0.25, y + w - 0.25), (z + w, z + w + 0.25) if False else (z + 0.25, z + w - 0.25), farben[0])
        k.f((x, x + w), (y, y + 0.25), (z + w / 2 - 0.125 - 0.125, z + w / 2 + 0.125), farben[1])
        k.dreh(nm, (rnd.uniform(-35, 35), rnd.uniform(-35, 35), rnd.uniform(20, 50)), um=(x + w / 2, y + w / 2, z + w / 2), eltern=eltern)


def sanctum_warden():
    k = Kreatur("Sanctum Warden", ZONE, "Wächter-Bestie · patrouilliert, Flügelschild, Kronen-Strahl",
                dict(ruestung="#161218^", ruestung_hell="#251E28", ruestung_tief="#0C090D", gold="#E6AF2E", gold_hell="#F7D06A",
                     gold_dunkel="#A87A14", karmin="#FF1E42*", karmin_hell="#FF7A8F*", fluegel="#3B141E", feder="#5A1C2B",
                     feder_spitze="#FF1E42*", auge="#FF1E42*", iris="#FF7A8F*", glanz="#FFFFFF"),
                "Gepanzerte geflügelte Bestie: obsidianschwarze Plattenrüstung mit Goldkanten (Beine, "
                "Rücken, Hals), Helm mit Goldkrone aus 5 Zacken (schräg nach außen) und 2 geschwungenen "
                "Hörnern. Leuchtender Karmin-Edelstein auf der Brust. Weinrote Federflügel mit glühenden "
                "Spitzen (6 Federn, aufgefächert, 30° angehoben). Schwanz mit Karmin-Klinge.")
    laeufer(k, dict(farben=dict(OBSIDIAN, auge="auge", iris="iris", glanz="glanz"), bw=3, by=(-5.5, 5.5), bz=(6, 10.5),
                    lx=(1.5, 3), lyF=(-4.75, -3.25), lyB=(3.5, 5), pfote_h=1.25, hw=2.5, hy=(-9.5, -5.5), hz=(10, 13.75),
                    sw=1.5, sy=(-11.25, -9.5), sz=(10, 11.75), ox=(1.25, 2.25), oy=(-6.5, -5.5), oh=1.75, ax=(0.75, 1.75),
                    az=(12.25, 13), wangen=False, kopf_dreh=(-6, 0, 0),
                    schwanz=[(1, 0, 3, -0.5, 1.25, "ruestung"), (0.75, 3, 6, -0.5, 1, "ruestung_hell"), (0.75, 6, 8, -0.5, 1, "karmin")],
                    schwanz_dreh=(-15, 10, 15)))
    for leg, ly in (("Leg_*F", (-4.75, -3.25)), ("Leg_*B", (3.5, 5))):
        k.f((1.5, 3), (ly[0] - 0.25, ly[1] + 0.25), (4.5, 5), "gold", sym=True)
        k.f((1.5, 3), (ly[0] - 0.5, ly[0] - 0.25), (1.25, 4.5), "gold_dunkel", sym=True)
    k.f((-3, 3), (-5.5, 5.5), (10.25, 10.5), "gold")
    k.f((-2.5, 2.5), (-5, 5), (10.25, 10.5), "ruestung_hell")
    for y in (-4, -1.5, 1, 3.5):
        k.f((-3, 3), (y, y + 0.25), (6, 10.5), "gold_dunkel")
    # Brust-Edelstein
    k.b("Body", (-1, 1), (-5.75, -5.5), (7.5, 9.5), "gold")
    k.b("Body", (-0.75, 0.75), (-6, -5.75), (7.75, 9.25), "karmin")
    k.b("Body", (-0.25, 0.25), (-6.25, -6), (8.25, 8.75), "karmin_hell")
    # Helm + Krone
    k.b("Head", (-2.75, 2.75), (-9.75, -5.25), (13.25, 13.75), "gold")
    k.b("Head", (-2.25, 2.25), (-9.5, -5.75), (13.75, 14.25), "ruestung")
    k.b("Head", (-1.75, 1.75), (-11.5, -9.5), (11.5, 11.75), "gold_dunkel")
    for i, x in enumerate((-2, -1, 0, 1, 2)):
        nm = f"Krone#{i+1}"
        h = (1.5, 2, 2.75, 2, 1.5)[i]
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 - 0.125 + 0.25), (-9.75, -9.25), (14.25, 14.25 + h), "gold")
        k.b(nm, (x - 0.125 + 0.125, x + 0.25), (-9.75, -9.25), (14.25 + h, 14.75 + h), "gold_hell")
        k.dreh(nm, (-10, (x) * 9, 0), um=(x, -9.5, 14.25), eltern="Head")
    k.b("Head", (-0.25, 0.25), (-10, -9.75), (14.75, 15.25), "karmin")
    for side, sx in (("R", 1), ("L", -1)):
        x0 = 2 if sx > 0 else -2.75
        for j, (L, rot) in enumerate(((2, (20, sx * 40, 0)), (2, (45, sx * 15, 0)))):
            nm = f"Horn_{side}{j+1}"
            z0 = 13 + j * 2
            k.b(nm, (x0, x0 + 0.75), (-7, -6.25), (z0, z0 + L), "gold_dunkel" if j == 0 else "gold")
            k.pv(f"{nm}_Pivot", (x0 + 0.375, -6.625, z0), "Head_Pivot" if j == 0 else f"Horn_{side}1_Pivot")
            k.dreh(nm, rot)
    fluegel(k, "Wing_*", (3, -2, 10), spann=7, federn=6, laenge=(3, 6.5), farben=("fluegel", "feder", "feder_spitze"),
            hoch=30, zurueck=12)
    return k


def void_serpent():
    k = Kreatur("Void Serpent", ZONE, "Schlange · windet sich, bäumt sich auf, Runenstrahl",
                dict(schuppe="#141017^", schuppe_hell="#221A26", schuppe_tief="#0A080C", rune="#FF1744*", rune_hell="#FF8197*",
                     flosse="#8A1128", flosse_hell="#B51C3A", bauch="#2A1320", horn="#2A1320", horn_hell="#8A1128",
                     zahn="#E8DCDC!", maul="#FF1744*", wuerfel="#2A1320", wuerfel_rune="#FF1744*",
                     auge="#FF1744*", glanz="#FFFFFF"),
                "Riesige schwarze Schlange, am Boden zu einer Spirale gewunden (8 Glieder, je 40° "
                "gedreht), Vorderteil aufgebäumt (3 Halsglieder steigen schräg). Jedes Segment trägt "
                "eine leuchtende Karmin-Rune und eine gezackte Rückenflosse (dunkelrot, schräg). Drachen"
                "kopf mit 4 Hörnern, Zähnen und glühendem Maul. 5 Runen-Würfel schweben um sie.")
    # Spirale: Kette aus Segmenten, jedes um Z gedreht
    y, prev = 0, "Root"
    segs = [(1.75, 3), (1.75, 3), (1.75, 3), (1.75, 3), (1.75, 3), (1.75, 3), (1.75, 3), (1.75, 3)]
    for i, (w, L) in enumerate(segs):
        nm = f"Seg{i+1}"
        k.b(nm, (-w, w), (y, y + L), (0, 2 * w), "schuppe")
        k.b(nm, (-w + 0.25, w - 0.25), (y, y + L), (0, 0.25), "bauch")
        k.b(nm, (-w, w), (y + L - 0.25, y + L), (0, 2 * w), "schuppe_tief")
        k.f((w - 0.25, w), (y + 0.75, y + 2.25), (1, 2.5), "rune", sym=True)
        k.f((w - 0.25, w), (y + 1.25, y + 1.75), (1.5, 2), "rune_hell", sym=True)
        zacken(k, nm, [(0, y + 1.5, 2 * w, 1, 1.5)], "flosse", "flosse_hell", dreh=(-25, 0, 0))
        k.pv(f"{nm}_Pivot", (0, y, w), prev)
        k.dreh(nm, (0, 0, 0 if i == 0 else -40))
        prev = f"{nm}_Pivot"
        y += L
    # Vorderteil aufgebäumt (ab Seg1 nach vorne -Y)
    y, z, prev = 0, 1.75, "Root"
    for i, (w, L, rx) in enumerate(((1.75, 3, -45), (1.5, 3, -35), (1.25, 2.5, 30))):
        nm = f"Neck{i+1}"
        k.b(nm, (-w, w), (y - L, y), (z - w, z + w), "schuppe" if i % 2 == 0 else "schuppe_hell")
        k.b(nm, (-w + 0.25, w - 0.25), (y - L, y), (z - w - 0.25, z - w), "bauch")
        k.f((w - 0.25, w), (y - 2, y - 1), (z - 0.5, z + 0.5), "rune", sym=True)
        zacken(k, nm, [(0, y - L / 2, z + w, 1, 1.25)], "flosse", "flosse_hell", dreh=(30, 0, 0))
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, (rx, 0, 0))
        prev = f"{nm}_Pivot"
        y -= L
    # Kopf
    k.b("Head", (-1.75, 1.75), (y - 3.5, y), (z - 1.25, z + 1.25), "schuppe")
    k.b("Head", (-1.5, 1.5), (y - 5, y - 3.5), (z - 1.25, z + 0.5), "schuppe")
    k.b("Head", (-1.25, 1.25), (y - 5, y - 1), (z - 1.25, z - 0.75), "maul")
    k.b("Head", (-1.5, 1.5), (y - 5, y - 1), (z - 1.5, z - 1.25), "schuppe_hell")
    for yy in (y - 4.75, y - 4, y - 3.25):
        k.b("Head", (1.25, 1.5), (yy, yy + 0.25), (z - 1, z - 0.5), "zahn", sym=True)
    k.b("Head", (1.75, 2), (y - 3, y - 2), (z + 0.25, z + 0.75), "auge", sym=True)
    k.b("Head", (1.25, 2), (y - 3.25, y - 1.75), (z + 0.75, z + 1), "schuppe_tief", sym=True)
    k.pv("Head_Pivot", (0, y, z), prev)
    k.dreh("Head", (-10, 0, 0))
    for i, (x, rot, L) in enumerate(((1, (55, 20, 0), 2.5), (1.5, (70, 40, 0), 1.5))):
        nm = f"Horn#{i+1}*"
        k.b(nm, (x - 0.25, x + 0.25 + 0.25), (y - 1.5, y - 0.75), (z + 1.25, z + 1.25 + L * 0.6), "horn", sym=True)
        k.b(nm, (x, x + 0.25), (y - 1.25, y - 1), (z + 1.25 + L * 0.6, z + 1.25 + L), "horn_hell", sym=True)
        k.dreh(nm, rot, um=(x, y - 1.125, z + 1.25), eltern="Head", sym=True)
    wuerfel(k, [(-8, -10, 9, 1.5), (6, -12, 11, 1.25), (-6, 4, 7, 1), (8, 2, 6, 1.5), (0, -6, 13, 1)],
            ("wuerfel", "wuerfel_rune"), seed=3)
    return k


def astral_leviathan():
    k = Kreatur("Astral Leviathan", ZONE, "Schwebender Wal · gleitet durch die Luft, verschlingt Licht",
                dict(haut="#17131E^", haut_hell="#241D2E", haut_tief="#0D0A12", bauch="#2A2030", bauch_rille="#C92A42",
                     kristall="#FF3355~", kristall_hell="#FF8FA3~", kristall_dunkel="#C92A42~", maul="#FF6B81*",
                     maul_tief="#FF3355*", zahn="#F2E6E8!", flosse="#241D2E", flosse_kante="#C92A42",
                     auge="#FF3355*", glanz="#FFFFFF", splitter="#FF3355*"),
                "Schwebender Leere-Wal (Körper beginnt 4 Einheiten über dem Boden). Dunkler Körper "
                "mit karminroten Bauchrillen, leuchtendes offenes Maul mit Zahnreihen. Karmin-"
                "Kristallsplitter brechen schräg aus dem Rücken (7 Stück). Brustflossen schräg nach "
                "unten-außen, Rückenflosse, Schwanz aus 3 Gliedern mit breiter Fluke (schwingt nach "
                "oben). 6 Splitter schweben um ihn.")
    Z = 4
    k.b("Body", (-3.5, 3.5), (-6, 4), (Z, Z + 6), "haut")
    k.b("Body", (-3, 3), (-7.5, -6), (Z + 0.5, Z + 5.5), "haut")
    k.b("Body", (-3, 3), (-8.5, -7.5), (Z + 1, Z + 5), "haut")
    k.b("Body", (-3, 3), (-6, 4), (Z + 6, Z + 6.5), "haut_hell")
    k.b("Body", (-2.75, 2.75), (-8.5, 3.5), (Z - 0.25, Z + 0.5), "bauch")
    for x in (-2, -1, 0, 1, 2):
        k.f((x, x + 0.25), (-8.5, 3.5), (Z - 0.25, Z), "bauch_rille")
    # Maul
    k.b("Body", (-2.75, 2.75), (-8.75, -8.5), (Z + 1.25, Z + 2.75), "maul")
    k.b("Body", (-2.25, 2.25), (-8.75, -8.5), (Z + 1.75, Z + 2.25), "maul_tief")
    for x in (-2.5, -1.5, -0.5, 0.5, 1.5):
        k.b("Body", (x + 0.25, x + 0.5), (-9, -8.75), (Z + 2.25, Z + 2.75), "zahn")
        k.b("Body", (x + 0.75, x + 1), (-9, -8.75), (Z + 1.25, Z + 1.75), "zahn")
    k.f((3.25, 3.5), (-7, -2), (Z + 1.5, Z + 2.5), "maul", sym=True)
    seitenauge(k, "Body", 3.5, (-5.5, -4.25), (Z + 3.75, Z + 4.75), farben=("auge", None, "glanz"))
    k.b("Body", (3.25, 3.75), (-5.75, -4), (Z + 4.75, Z + 5), "haut_tief", sym=True)
    # Rückenkristalle
    for i, (x, y, h, rot) in enumerate(((0, -4, 3, (-15, 0, 0)), (1.75, -2, 2, (-5, 30, 0)), (-1.5, -1.5, 2.25, (-10, -28, 0)),
                                        (0, 0, 3.5, (20, 0, 0)), (2, 2, 1.75, (25, 25, 0)), (-2, 2.5, 1.5, (25, -30, 0)), (0, 3, 1.5, (40, 0, 0)))):
        kristall(k, "Body", x, y, Z + 6.5, h, w=1 if h > 2 else 0.75, schraeg=rot)
    # Brustflossen
    k.b("Fin_*", (3.5, 7), (-4, -1.5), (Z + 1.5, Z + 2), "flosse", sym=True)
    k.b("Fin_*", (6, 7.5), (-3, -0.75), (Z + 1.5, Z + 2), "flosse_kante", sym=True)
    k.pv("Fin_*_Pivot", (3.5, -2.75, Z + 1.75), "Root", sym=True)
    k.dreh("Fin_*", (0, 30, 20), sym=True)
    # Schwanz
    y, z, prev = 4, Z + 3.25, "Root"
    for i, (w, h, L, r) in enumerate(((3, 2.5, 3, (8, 0, 0)), (2.25, 2, 3, (12, 0, 0)), (1.5, 1.5, 2.5, (15, 0, 0)))):
        nm = f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z - h, z + h), "haut")
        k.b(nm, (-w + 0.25, w - 0.25), (y, y + L), (z - h - 0.25, z - h), "bauch")
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, r)
        prev = f"{nm}_Pivot"
        y += L
    k.b("Fluke", (-5, 5), (y, y + 2.5), (z - 0.5, z + 0.5), "haut")
    k.b("Fluke", (-5, 5), (y + 2.25, y + 2.5), (z - 0.5, z + 0.5), "flosse_kante")
    k.e((-5, -3.5), (y, y + 1), (z - 0.5, z + 0.5))
    k.e((3.5, 5), (y, y + 1), (z - 0.5, z + 0.5))
    k.pv("Fluke_Pivot", (0, y, z), prev)
    k.dreh("Fluke", (12, 0, 0))
    # Rückenflosse
    k.b("Rueckenflosse", (-0.25, 0.25), (1, 3.5), (Z + 6.5, Z + 8.5), "flosse")
    k.b("Rueckenflosse", (-0.25, 0.25), (2.5, 3.5), (Z + 8.5, Z + 9), "flosse_kante")
    k.dreh("Rueckenflosse", (-25, 0, 0), um=(0, 2.25, Z + 6.5), eltern="Root")
    rnd = random.Random(9)
    for i, (x, y, zz) in enumerate(((-7, -6, 12), (7, -3, 13.5), (-6.5, 4, 14), (6, 6, 11), (0, -11, 9), (-8, 0, 5))):
        nm = f"Splitter#{i+1}"
        k.b(nm, (x, x + 0.5), (y, y + 0.5), (zz, zz + 1.25), "splitter")
        k.b(nm, (x + 0.125 - 0.125, x + 0.25), (y + 0.125 - 0.125, y + 0.25), (zz + 1.25, zz + 1.75), "kristall_hell")
        k.dreh(nm, (rnd.uniform(-35, 35), rnd.uniform(-35, 35), 30), um=(x, y, zz), eltern="Root")
    return k


def omega_titan():
    k = Kreatur("Omega Titan", ZONE, "Endboss-Riese · schwebt, Kernstrahl, Würfel-Orbit",
                dict(stein="#141016^", stein_dunkel="#0A080B", stein_hell="#221C25", gold="#F2B729", gold_hell="#FFD86B",
                     gold_dunkel="#B5851A", kern="#FF1E38*", kern_hell="#FF8A98*", schub="#FF5400*", schub_hell="#FFB000*",
                     reaktor="#FF1E38*", wuerfel="#221C25", wuerfel_rune="#F2B729", auge="#FF1E38*", glanz="#FFFFFF"),
                "Finaler Titan: schwarzer Panzer-Mech mit Goldkanten an Schultern, Gürtel, Knien und "
                "Kopf. Krone aus 3 Gold-Hörnern (schräg), Visier-Augen rot. Großer Karmin-Kern auf der "
                "Brust (3 Stufen). Auf dem Rücken ein senkrechter Reaktor-Ring (leuchtend) mit 2 "
                "Schubdüsen darunter (orange Flammen). 6 Würfel kreisen um ihn (schräg gedreht).")
    S = humanoid(k, dict(s=1.4, farben=dict()))
    # Goldkanten
    k.f((S(-4.5), S(4.5)), (S(-2), S(2)), (S(12), S(12.25)), "gold")
    k.f((S(-3), S(3)), (S(-1.5), S(1.5)), (S(6.75), S(7)), "gold")
    k.b("Body", (S(-3.25), S(3.25)), (S(-1.75), S(1.75)), (S(6.5), S(7)), "gold")
    k.f((S(3.75), S(6.25)), (S(-2), S(2)), (S(12.75), S(13)), "gold", sym=True)
    k.f((S(4), S(6)), (S(-1.75), S(1.75)), (S(13), S(13.5)), "gold_hell", sym=True)
    k.f((S(0.75), S(3.5)), (S(-1.5), S(1.5)), (S(3), S(3.75)), "gold", sym=True)
    k.f((S(-1.75), S(1.75)), (S(-2.25), S(1)), (S(14.5), S(14.75)), "gold")
    k.f((S(0.5), S(1.5)), (S(-2.5), S(-2.25)), (S(12.75), S(13.25)), "auge", sym=True)
    k.f((S(-1.75), S(1.75)), (S(-2.5), S(-2.25)), (S(13.5), S(14)), "gold_dunkel")
    # Kern
    y = S(-2.25)
    k.b("Body", (S(-2), S(2)), (y - 0.25, y), (S(8), S(11.25)), "gold")
    k.b("Body", (S(-1.5), S(1.5)), (y - 0.5, y - 0.25), (S(8.5), S(10.75)), "kern")
    k.b("Body", (S(-0.75), S(0.75)), (y - 0.75, y - 0.5), (S(9.25), S(10)), "kern_hell")
    # Krone
    for i, (x, h, rot) in enumerate(((0, 3, (-10, 0, 0)), (S(1.25), 2.25, (-5, 30, 0)), (S(-1.25), 2.25, (-5, -30, 0)))):
        nm = f"Krone#{i+1}"
        k.b(nm, (x - 0.5, x + 0.5), (S(-1), S(-0.25)), (S(14.75), S(14.75) + h * 0.6), "gold")
        k.b(nm, (x - 0.25, x + 0.25), (S(-0.875), S(-0.375)), (S(14.75) + h * 0.6, S(14.75) + h), "gold_hell")
        k.dreh(nm, rot, um=(x, S(-0.625), S(14.75)), eltern="Head")
    # Reaktor-Ring
    ring(k, "Reactor", (0, S(2.25), S(10.5)), 4, 1, "gold_dunkel", hell="reaktor")
    k.b("Reactor", (-0.75, 0.75), (S(2.25), S(2.25) + 0.5), (S(10.5) - 0.75, S(10.5) + 0.75), "kern")
    k.pv("Reactor_Pivot", (0, S(2.25), S(10.5)), "Root")
    k.dreh("Reactor", (-12, 0, 0))
    # Schubdüsen
    for i, x in enumerate((S(2), S(-2))):
        nm = f"Duese#{i+1}"
        k.b(nm, (x - 0.75, x + 0.75), (S(2.25), S(2.25) + 1.5), (S(6.5), S(8.5)), "stein_hell")
        k.b(nm, (x - 0.5, x + 0.5), (S(2.25) + 0.25, S(2.25) + 1.25), (S(6), S(6.5)), "schub")
        k.b(nm, (x - 0.25, x + 0.25), (S(2.25) + 0.5, S(2.25) + 1), (S(4.75), S(6)), "schub_hell")
        k.dreh(nm, (-20, 0, (12 if x > 0 else -12)), um=(x, S(2.25), S(8.5)), eltern="Root")
    wuerfel(k, [(-12, -3, 14, 1.5), (11, -4, 18, 1.5), (-10, 4, 22, 1.25), (12, 3, 10, 1.25), (-13, 0, 8, 1), (1, -8, 25, 1.5)],
            ("wuerfel", "wuerfel_rune"), seed=7)
    return k




# ======================================================================
# Gefährliche Version: größer + Angriffs-Details
# ======================================================================
SKALA.update({"Sanctum Warden": 1.45, "Void Serpent": 1.45, "Astral Leviathan": 1.4, "Omega Titan": 1.3})


def _warden_plus(k):
    from zone09_void import kiefer
    k.farbe("zahn", "#F2E6C8!"); k.farbe("rachen", "#FF1E42*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Offenes Maul (Gelenk 'Jaw') mit Gold-Reißzähnen und glühendem "
                "Rachen, Zorn-Braue am Helm, goldene Krallen, goldene Schulterdornen, glühender Karmin-"
                "Dornenkamm auf dem Rücken, Karmin-Klinge am Schwanz.")
    fangzahn(k, "Head", 0.75, -11.25, 10, 1.5, "zahn", breite=0.5)
    kiefer(k, -11.25, -8.5, 1.25, 9.75, "ruestung", "zahn", "rachen", -8.5)
    braue(k, "Head", (0.5, 2.5), -9.5, 13, "gold", winkel=26, dicke=0.5)
    for leg, ly in (("Leg_*F", -4.75), ("Leg_*B", 3.5)):
        krallen(k, leg, (1.5, 2, 2.5), ly - 0.5, 0, "gold", laenge=1, breite=0.25, neig=30, spitze="gold_hell")
    zacken(k, "Body", [(2.5, -4, 10.5, 1, 2.25), (2.75, -2, 10, 0.75, 1.5)], "gold", "gold_hell", sym=True, dreh=(-10, 35, 0))
    zacken(k, "Body", [(0, y, 10.5, 0.75, 1.75) for y in (-1, 1, 3, 4.75)], "ruestung", "karmin", dreh=(-30, 0, 0))
    k.b("Tail3", (-0.25, 0.25), (13.5, 16), (5.75, 7.5), "karmin")
    k.b("Tail3", (-1.25, 1.25), (13, 13.5), (6, 7), "gold")


def _serpent_plus(k):
    k.farbe("glut_maul", "#FF1744*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Lange Giftzähne (2 Einheiten), Hornkrone aus 5 Dornen "
                "nach hinten, seitliche Runen-Dornen an jedem Spiralsegment, Dornen am Unterkiefer.")
    y, z = -8.5, 1.75
    fangzahn(k, "Head", 0.75, y - 5, z - 1.25, 2, "zahn", breite=0.5)
    zacken(k, "Head", [(0, y - 0.5, z + 1.25, 0.75, 2.5)], "horn", "horn_hell", dreh=(-55, 0, 0))
    zacken(k, "Head", [(1, y - 0.75, z + 1.25, 0.5, 2), (1.5, y - 2, z + 1, 0.5, 1.5)], "horn", "horn_hell", sym=True, dreh=(-50, 35, 0))
    zacken(k, "Head", [(1.25, y - 2.5, z - 1.5, 0.5, 1)], "horn", "horn_hell", sym=True, dreh=(180, 25, 0))
    for i in range(1, 9):
        yy = 3 * (i - 1) + 1.5
        zacken(k, f"Seg{i}", [(1.75, yy, 1.75, 0.5, 1)], "flosse", "rune", sym=True, dreh=(0, 75, 0))


def _leviathan_plus(k):
    Z = 4
    k.farbe("horn", "#2A1E30"); k.farbe("horn_hell", "#C92A42")
    k.notiz += (" | GEFÄHRLICH: 1,4× größer. Nasenhorn-Ramme nach vorne, lange Fangzähne, Zorn-Brauen über "
                "den Augen, Dornenreihen an beiden Flanken, Klingen an Schwanz und Fluke.")
    zacken(k, "Body", [(0, -8.5, Z + 4, 1.25, 3.5)], "horn", "horn_hell", dreh=(90, 0, 0))
    zacken(k, "Body", [(1.25, -8.5, Z + 4.5, 0.75, 1.75)], "horn", "horn_hell", sym=True, dreh=(80, 25, 0))
    fangzahn(k, "Body", 1.5, -9.25, Z + 1.75, 1.75, "zahn", breite=0.5)
    fangzahn(k, "Body", 2.25, -9, Z + 1.5, 1.25, "zahn", breite=0.5)
    nm = "Braue#Body*"
    k.b(nm, (3.5, 3.75), (-6.25, -3.75), (Z + 4.75, Z + 5.25), "haut_tief", sym=True)
    k.dreh(nm, (14, 0, 0), um=(3.6, -5, Z + 5), eltern="Body", sym=True)
    zacken(k, "Body", [(3.5, y, Z + 5.5, 0.75, 1.5) for y in (-5.5, -3, -0.5, 2)], "horn", "horn_hell", sym=True, dreh=(-10, 55, 0))
    y = 4
    for i, (nm2, L, h) in enumerate((("Tail1", 3, 2.5), ("Tail2", 3, 2), ("Tail3", 2.5, 1.5))):
        zacken(k, nm2, [(0, y + L / 2, Z + 3.25 + h, 0.75, 1.5 - 0.25 * i)], "horn", "horn_hell", dreh=(-30, 0, 0))
        y += L
    k.b("Fluke", (-5.5, -5), (y + 0.75, y + 2.5), (Z + 2.75, Z + 3.75), "flosse_kante")
    k.b("Fluke", (5, 5.5), (y + 0.75, y + 2.5), (Z + 2.75, Z + 3.75), "flosse_kante")


def _titan_plus(k):
    s = 1.4
    S = lambda v: q(v * s)
    k.farbe("klinge", "#FF1E38*")
    k.notiz += (" | GEFÄHRLICH: insgesamt 1,4 × 1,3 ≈ 1,8× größer. Gold-Schulterdornen (3 je Seite), "
                "Stachel-Knöchel an den Fäusten, glühende Karmin-Klingen an den Unterarmen, "
                "Zorn-Visier, Gold-Knie-Dornen.")
    braue(k, "Head", (S(0), S(2)), S(-2.25), S(13.75), "gold", winkel=22, dicke=0.75)
    for side in ("R", "L"):
        sx = 1 if side == "R" else -1
        zacken(k, f"Schulter_{side}", [(sx * S(4.5), S(-1.25), S(13.5), 1, 2.5), (sx * S(5.25), 0, S(13.5), 1.25, 3.25),
                                         (sx * S(5.75), S(1.25), S(13.5), 1, 2.25)], "gold", "gold_hell", dreh=(0, sx * 25, 0))
        zacken(k, f"Hand_{side}", [(sx * S(5.25), S(-1.75), S(4.5), 0.75, 1.5), (sx * S(6.25), S(-1.75), S(4.5), 0.75, 1.5),
                                    (sx * S(5.25), S(-1.75), S(5.5), 0.75, 1.5), (sx * S(6.25), S(-1.75), S(5.5), 0.75, 1.5)],
               "gold_dunkel", "gold_hell", dreh=(90, 0, 0))
        xa = sorted((sx * S(6.5), sx * S(6.5) + sx * 0.5))
        k.b(f"Arm_{side}", tuple(xa), (S(-1), S(1)), (S(6.75), S(10.25)), "klinge")
        zacken(k, f"Leg_{side}", [(sx * S(2.125), S(-1.5), S(3.25), 0.75, 1.5)], "gold", "gold_hell", dreh=(90, 0, 0))


def _mit(f, extra):
    def g():
        k = f()
        extra(k)
        return k
    g.__name__ = f.__name__
    return g


ALLE = [_mit(sanctum_warden, _warden_plus), _mit(void_serpent, _serpent_plus),
        _mit(astral_leviathan, _leviathan_plus), _mit(omega_titan, _titan_plus)]
