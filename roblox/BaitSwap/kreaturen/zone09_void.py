"""Zone 9 – Void Rift (Leere-Riss). Keine Vorlagen – frei nach Spec entworfen."""
import random
from skizze import Kreatur, SKALA
from teile import auge, seitenauge, flecken, bausch, kristall, q
from bauarten import laeufer, fluegel, humanoid, risse, zacken, krallen, braue, fangzahn

ZONE = "Zone 9 · Void Rift"
DUNKEL = dict(fell="leere", fell_hell="leere_hell", fell_dunkel="leere_tief", creme="leere_hell",
              creme_schatten="leere", pfote="leere_tief", nase="leere_tief")


def sterne(k, box, farbe, seed, n, seiten="xXyYz"):
    """Einzelne leuchtende Sternpunkte auf den Flächen eines Quaders."""
    risse(k, box, farbe, seed=seed, dichte=n, seiten=seiten, laenge=(1, 1))


def rift_wolf():
    k = Kreatur("Rift Shadow Wolf", ZONE, "Vierbeiner · teleportiert, heult, Schattensprung",
                dict(leere="#191326^", leere_hell="#2A2040", leere_tief="#0E0A17", ader="#7B2CBF*", ader_hell="#A855F7*",
                     kristall="#C77DFF~", kristall_hell="#E7C6FF~", kristall_dunkel="#7B2CBF~", rauch="#3C2A5C~",
                     auge="#E0AAFF*", iris="#C77DFF*", glanz="#FFFFFF"),
                "Fast schwarzer Wolf mit leuchtend violetten Riss-Adern (Rücken, Flanken, Kopf, Beine). "
                "Amethyst-Kristalle brechen schräg aus Schultern und Rücken (durchscheinend). Zottige "
                "Halskrause und Wangenfell (schräge Platten), spitze Ohren nach hinten gelegt. Schwanz "
                "zerfasert in Schattenrauch (Glieder durchscheinend). Leuchtende Flieder-Augen.")
    laeufer(k, dict(farben=dict(DUNKEL, auge="auge", iris="iris", glanz="glanz"), bw=2.5, by=(-5, 5), bz=(5.5, 9.5),
                    lx=(1.25, 2.5), lyF=(-4.25, -3), lyB=(3.5, 4.75), pfote_h=1, hw=2.25, hy=(-8.5, -5), hz=(8.5, 12),
                    sw=1.25, sy=(-11, -8.5), sz=(8.5, 10), ox=(1, 2.25), oy=(-6, -5), oh=3, ax=(0.5, 1.5), az=(10.75, 11.5),
                    ohr_dreh=(-25, 10, 0), kopf_dreh=(-6, 0, 0),
                    schwanz=[(1, 0, 2.5, -0.5, 1.5, "leere"), (1.25, 2.5, 5, -0.75, 1.5, "leere_hell"), (1, 5, 7.5, -0.75, 1.25, "rauch")],
                    schwanz_dreh=(-25, 8, 15)))
    risse(k, ((-2.5, 2.5), (-5, 5), (5.5, 9.5)), "ader", seed=1, dichte=1.6, seiten="xXz", laenge=(4, 9))
    risse(k, ((-2.25, 2.25), (-8.5, -5), (8.5, 12)), "ader_hell", seed=2, dichte=1.5, seiten="xXz", laenge=(2, 5))
    for leg, ly in (("F", (-4.25, -3)), ("B", (3.5, 4.75))):
        risse(k, ((1.25, 2.5), ly, (1, 5)), "ader", seed=3, dichte=2, seiten="x", laenge=(3, 6))
        risse(k, ((-2.5, -1.25), ly, (1, 5)), "ader", seed=4, dichte=2, seiten="X", laenge=(3, 6))
    for i, (x, y, rot) in enumerate(((0, -3, (-15, 0, 0)), (1.25, -1.5, (-10, 30, 0)), (-1.25, -1, (-5, -32, 0)),
                                     (0.5, 1.5, (25, 12, 0)), (-0.75, 3, (30, -15, 0)))):
        kristall(k, "Body", x, y, 9.5, (2.25, 1.5, 1.5, 1.25, 1)[i], w=(1, 0.75, 0.75, 0.75, 0.5)[i], schraeg=rot)
    for i, (x, rot) in enumerate(((1.5, (15, 0, 15)), (-1.5, (15, 0, -15)), (0, (25, 0, 0)))):
        bausch(k, f"Krause#{i+1}", (x, -5.25, 9), (2, 2), "-y", "leere_hell", rot=rot, dicke=0.75)
    return k


def aether_manticore():
    k = Kreatur("Aether Manticore", ZONE, "Chimäre · pirscht, Flügelschlag, Stachelschuss",
                dict(leere="#1E1B3A^", leere_hell="#2C2852", leere_tief="#13112A", maehne="#6A4C93", maehne_hell="#8A6BB8",
                     aether="#80FFDB*", aether_hell="#C9FFF1*", stachel="#F72585*", stachel_hell="#FF7AB8*",
                     horn="#6A4C93", horn_hell="#9C82C9", membran="#2C2852~", glut="#80FFDB*",
                     auge="#B8F2FF*", iris="#80FFDB*", glanz="#FFFFFF"),
                "Löwenkörper in Nacht-Indigo, gewaltige violette Mähne aus 10 schrägen Platten um den "
                "Kopf. 2 gebogene Hörner (je 2 Glieder). Fledermaus-Flügel mit Aether-Kanten (leuchtend "
                "mint). Skorpionschwanz aus 5 Segmenten über dem Rücken eingerollt, magenta glühender "
                "Stachel. Aether-Linien auf Flanken und Beinen.")
    laeufer(k, dict(farben=dict(DUNKEL, auge="auge", iris="iris", glanz="glanz"), bw=2.75, by=(-5, 5), bz=(5.5, 10),
                    lx=(1.25, 2.75), lyF=(-4.25, -2.75), lyB=(3.25, 4.75), pfote_h=1.25, hw=2.5, hy=(-8.5, -4.75), hz=(9, 12.75),
                    sw=1.5, sy=(-10, -8.5), sz=(9, 10.75), ox=(1.5, 2.5), oy=(-5.75, -4.75), oh=1.5, ax=(0.75, 1.75),
                    az=(11.25, 12), schwanz=[(0.5, 0, 0.25, 0, 0.25, "leere")], schwanz_dreh=(0,), wangen=False))
    risse(k, ((-2.75, 2.75), (-5, 5), (5.5, 10)), "aether", seed=11, dichte=0.9, seiten="xX", laenge=(5, 10))
    # Mähne
    rnd = random.Random(4)
    for i in range(10):
        ang = -90 + i * 20
        nm = f"Maehne#{i+1}"
        L = 3 + rnd.choice([0, 0.5, 1])
        yy = -4.5 + 0.25 * i
        k.b(nm, (-1, 1), (yy, yy + 0.25), (12, 12 + L), "maehne" if i % 2 else "maehne_hell")
        k.b(nm, (-0.5, 0.5), (yy, yy + 0.25), (12 + L, 12.5 + L), "maehne_hell")
        k.dreh(nm, (-20, ang, 0), um=(0, yy, 10.5), eltern="Head")
    # Hörner
    for side, sx in (("R", 1), ("L", -1)):
        x0 = 1.25 if sx > 0 else -2
        for j, (L, rot) in enumerate(((1.75, (-35, sx * 25, 0)), (1.5, (-55, sx * 10, 0)))):
            nm = f"Horn_{side}{j+1}"
            z0 = 12.75 + j * 1.75
            k.b(nm, (x0, x0 + 0.75), (-7.25, -6.5), (z0, z0 + L), "horn" if j == 0 else "horn_hell")
            k.pv(f"{nm}_Pivot", (x0 + 0.375, -6.875, z0), "Head_Pivot" if j == 0 else f"Horn_{side}1_Pivot")
            k.dreh(nm, rot)
    # Flügel
    fluegel(k, "Wing_*", (2.75, -1, 9.5), spann=6.5, federn=5, laenge=(3, 5.5), farben=("leere_hell", "membran", "aether"),
            hoch=40, zurueck=18, membran=True)
    # Skorpionschwanz
    y, z, prev = 5, 8.5, "Root"
    for i, (w, L) in enumerate(((0.75, 2), (0.75, 2), (0.625, 1.75), (0.625, 1.75), (0.5, 1.5))):
        nm = f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z - w, z + w), "leere_hell")
        k.b(nm, (-w, w), (y + L - 0.25, y + L), (z - w, z + w), "aether")
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, ((30, 32, 36, 38, 36)[i], 0, 0))
        prev = f"{nm}_Pivot"
        y += L
    k.b("Stinger", (-0.75, 0.75), (y, y + 1.5), (z - 0.75, z + 0.75), "stachel")
    k.b("Stinger", (-0.25, 0.25), (y + 1.5, y + 2.5), (z - 0.5, z), "stachel_hell")
    for i, ang in enumerate((-50, 50)):
        nm = f"Nebenstachel#{i+1}"
        k.b(nm, (-0.25, 0.25), (y + 0.5, y + 1), (z + 0.5, z + 1.5), "stachel_hell")
        k.dreh(nm, (0, ang, 0), um=(0, y + 0.75, z + 0.5), eltern="Stinger")
    k.pv("Stinger_Pivot", (0, y, z), prev)
    k.dreh("Stinger", (30, 0, 0))
    return k


def star_chimera():
    k = Kreatur("Star Chimera", ZONE, "Chimäre · drei Köpfe brüllen, Schlangenschwanz zischt",
                dict(leere="#15132B^", leere_hell="#24204A", leere_tief="#0C0B1C", nebel="#5A189A", nebel_hell="#7B2CBF",
                     stern="#FFD6FF*", stern2="#90E0EF*", horn="#90E0EF", horn_hell="#C8F3FA", schuppe="#5A189A",
                     schuppe_hell="#7B2CBF", membran="#5A189A~", zahn="#E8E4F5!",
                     auge="#90E0EF*", iris="#FFD6FF*", glanz="#FFFFFF", auge2="#FFD6FF*"),
                "Sternennacht-Chimäre: Löwenkörper mit Nebel-Flecken und funkelnden Sternpunkten (rosa "
                "+ cyan). DREI Köpfe: Löwe in der Mitte, links ein Ziegen-Kopf mit gebogenen Hörnern, "
                "rechts ein Drachen-Kopf mit Zähnen – beide auf eigenen schräg abgewinkelten Hälsen. "
                "Kleine Nebel-Flügel. Schwanz ist eine Schlange (4 Glieder, S-Kurve) mit eigenem Kopf.")
    laeufer(k, dict(farben=dict(DUNKEL, auge="auge", iris="iris", glanz="glanz"), bw=3, by=(-5, 5), bz=(5.5, 10),
                    lx=(1.5, 3), lyF=(-4.25, -2.75), lyB=(3.25, 4.75), pfote_h=1.25, hw=2.25, hy=(-8.5, -5), hz=(9.5, 13),
                    sw=1.25, sy=(-10, -8.5), sz=(9.5, 11), ox=(1.25, 2.25), oy=(-6, -5), oh=1.5, ax=(0.5, 1.5), az=(11.75, 12.5),
                    schwanz=[(0.5, 0, 0.25, 0, 0.25, "leere")], schwanz_dreh=(0,), wangen=False))
    flecken(k, "Body", [((-2, 0.5), (-3.5, -1), (10, 10.25), "nebel"), ((0.5, 2.5), (0, 2.5), (10, 10.25), "nebel_hell"),
                        ((-2.5, -0.5), (2, 4), (10, 10.25), "nebel"), ((3, 3.25), (-3, 0), (6.5, 9), "nebel"),
                        ((-3.25, -3), (0.5, 3.5), (6.5, 9), "nebel_hell")])
    sterne(k, ((-3, 3), (-5, 5), (5.5, 10)), "stern", 1, 1.2)
    sterne(k, ((-3, 3), (-5, 5), (5.5, 10)), "stern2", 2, 1.0)
    # Ziegenkopf (links)
    k.b("NeckGoat", (-3.75, -2.25), (-6, -3.5), (8.5, 11), "leere_hell")
    k.b("HeadGoat", (-4.5, -2.25), (-8.5, -5.75), (10.5, 12.75), "leere_hell")
    k.b("HeadGoat", (-4.25, -2.5), (-9.5, -8.5), (10.5, 11.75), "leere")
    k.b("HeadGoat", (-3.75, -3), (-9, -8.5), (9.5, 10.5), "leere_tief")
    k.b("HeadGoat", (-4.75, -4.5), (-8, -7.25), (11.75, 12.25), "auge2")
    k.b("HeadGoat", (-2.25, -2), (-8, -7.25), (11.75, 12.25), "auge2")
    for j, (rot, xx) in enumerate((((-60, -20, 0), -4.25), ((-60, 20, 0), -3)) ):
        nm = f"Ziegenhorn#{j+1}"
        k.b(nm, (xx, xx + 0.5), (-6.5, -6), (12.75, 15), "horn")
        k.b(nm, (xx, xx + 0.5), (-6.5, -6), (14.5, 15), "horn_hell")
        k.dreh(nm, rot, um=(xx + 0.25, -6.25, 12.75), eltern="HeadGoat")
    k.pv("NeckGoat_Pivot", (-3, -3.75, 9), "Root")
    k.pv("HeadGoat_Pivot", (-3.25, -5.75, 11), "NeckGoat_Pivot")
    k.dreh("NeckGoat", (-20, 0, -32))
    # Drachenkopf (rechts)
    k.b("NeckDragon", (2.25, 3.75), (-6, -3.5), (8.5, 11), "schuppe")
    k.b("HeadDragon", (2.25, 4.5), (-8.5, -5.75), (10.5, 12.5), "schuppe")
    k.b("HeadDragon", (2.5, 4.25), (-10.5, -8.5), (10.5, 11.75), "schuppe")
    k.b("HeadDragon", (2.5, 4.25), (-10.5, -8.5), (10.5, 10.75), "leere_tief")
    for yy in (-10.25, -9.5, -8.75):
        k.b("HeadDragon", (2.5, 2.75), (yy, yy + 0.25), (10.25, 10.75), "zahn")
        k.b("HeadDragon", (4, 4.25), (yy, yy + 0.25), (10.25, 10.75), "zahn")
    k.b("HeadDragon", (4.5, 4.75), (-8, -7.25), (11.5, 12), "auge")
    k.b("HeadDragon", (2, 2.25), (-8, -7.25), (11.5, 12), "auge")
    zacken(k, "HeadDragon", [(3.375, -6.5, 12.5, 0.75, 1.5), (3.375, -5.5, 12.5, 0.5, 1)], "schuppe_hell", "horn", dreh=(30, 0, 0))
    k.pv("NeckDragon_Pivot", (3, -3.75, 9), "Root")
    k.pv("HeadDragon_Pivot", (3.25, -5.75, 11), "NeckDragon_Pivot")
    k.dreh("NeckDragon", (-20, 0, 32))
    # Flügel (klein)
    fluegel(k, "Wing_*", (3, 0, 9.75), spann=3.5, federn=4, laenge=(2, 3), farben=("nebel", "membran", "stern2"),
            hoch=45, zurueck=20, membran=True)
    # Schlangenschwanz
    y, z, prev = 5, 8.5, "Root"
    for i, (w, L, r) in enumerate(((0.75, 2.25, (-15, 0, 20)), (0.75, 2.25, (25, 0, -30)), (0.625, 2, (25, 0, -25)), (0.625, 2, (20, 0, 30)))):
        nm = f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z - w, z + w), "schuppe")
        k.b(nm, (-w + 0.25, w - 0.25), (y + 0.5, y + 1), (z + w, z + w + 0.25), "schuppe_hell")
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, r)
        prev = f"{nm}_Pivot"
        y += L
    k.b("SnakeHead", (-1, 1), (y, y + 2), (z - 0.75, z + 0.75), "schuppe_hell")
    k.b("SnakeHead", (-0.75, 0.75), (y + 2, y + 2.5), (z - 0.75, z + 0.25), "schuppe_hell")
    k.b("SnakeHead", (1, 1.25), (y + 1, y + 1.5), (z, z + 0.5), "auge2", sym=True)
    k.b("SnakeHead", (-0.25, 0.25), (y + 2.5, y + 3.25), (z - 0.75, z - 0.5), "stachel" if False else "stern")
    k.pv("SnakeHead_Pivot", (0, y, z), prev)
    k.dreh("SnakeHead", (-30, 0, 0))
    return k


def galaxy_colossus():
    k = Kreatur("Galaxy Colossus", ZONE, "Riese · schwebt leicht, Sternenschlag, Kristallregen",
                dict(stein="#171429^", stein_dunkel="#0E0C1C", stein_hell="#26213F", nebel="#9D4EDD", nebel_hell="#C77DFF",
                     visier="#72EFDD*", visier_hell="#D2FFF7*", kern="#9D4EDD*", kern_hell="#E0AAFF*", stern="#FFFFFF*",
                     stern2="#72EFDD*", kristall="#9D4EDD~", kristall_hell="#E0AAFF~", kristall_dunkel="#5A189A~",
                     auge="#72EFDD*", glanz="#FFFFFF"),
                "Kolossaler Humanoid aus Sternennacht: Körper übersät mit Sternpunkten und violetten "
                "Nebelflecken. Kopf mit durchgehendem leuchtenden Visier-Band, Brustkern (violett, "
                "gestuft). Kristall-Türme wachsen schräg aus Schultern und Rücken. Ringe aus Mint-Licht "
                "um Handgelenke. 4 kleine Kristallsplitter schweben um ihn.")
    S = humanoid(k, dict(s=1.3))
    for i, box in enumerate((((S(-4.5), S(4.5)), (S(-2.25), S(2.25)), (S(7), S(12.25))), ((S(1), S(3.25)), (S(-1.25), S(1.25)), (S(0.75), S(5.5))),
                             ((S(-3.25), S(-1)), (S(-1.25), S(1.25)), (S(0.75), S(5.5))), ((S(4.5), S(6.5)), (S(-1.25), S(1.25)), (S(6.5), S(10.5))),
                             ((S(-6.5), S(-4.5)), (S(-1.25), S(1.25)), (S(6.5), S(10.5))))):
        sterne(k, box, "stern", 10 + i, 1.5)
        sterne(k, box, "stern2", 20 + i, 0.8)
        risse(k, box, "nebel", seed=30 + i, dichte=0.6, laenge=(4, 8))
    # Visier
    k.f((S(-1.75), S(1.75)), (S(-2.25), S(-2)), (S(12.75), S(13.5)), "visier")
    k.b("Head", (S(-2), S(2)), (S(-2.5), S(-2.25)), (S(12.75), S(13.5)), "visier")
    k.b("Head", (S(-1.25), S(-0.5)), (S(-2.5), S(-2.25)), (S(13), S(13.25)), "visier_hell")
    k.b("Head", (S(-2), S(2)), (S(-2.5), S(1)), (S(14.75), S(15.25)), "stein_hell")
    # Kern
    y = S(-2.25)
    k.b("Body", (S(-1.5), S(1.5)), (y - 0.25, y), (S(8.5), S(11)), "kern")
    k.b("Body", (S(-0.75), S(0.75)), (y - 0.5, y - 0.25), (S(9.25), S(10.25)), "kern_hell")
    # Handgelenk-Ringe
    for side in (1, -1):
        x0, x1 = sorted((side * S(4.25), side * S(7)))
        k.b("Hand_R" if side > 0 else "Hand_L", (x0, x1), (S(-1.75), S(1.75)), (S(6.25), S(6.5)), "visier")
    # Kristalle
    for i, (part, x, y, z, h, rot) in enumerate((("Schulter_R", S(5), 0, S(13.5), 3, (5, 20, 0)), ("Schulter_R", S(5.75), S(1), S(13.5), 2, (20, 35, 0)),
                                                 ("Schulter_L", S(-5), 0, S(13.5), 3, (5, -20, 0)), ("Schulter_L", S(-5.75), S(-1), S(13.5), 1.75, (-15, -35, 0)),
                                                 ("Body", 0, S(2.25), S(10), 3.5, (-50, 0, 0)), ("Body", S(2), S(2.25), S(9), 2.5, (-55, 25, 0)),
                                                 ("Body", S(-2), S(2.25), S(9), 2.5, (-55, -25, 0)))):
        kristall(k, part, x, y, z, h, w=1.25 if h > 2.5 else 1, schraeg=rot)
    rnd = random.Random(2)
    for i, (x, y, z) in enumerate(((-10, -2, 15), (10, 1, 17), (-8, 3, 21), (8.5, -3, 22))):
        nm = f"Splitter#{i+1}"
        k.b(nm, (x, x + 0.75), (y, y + 0.75), (z, z + 1.5), "kristall")
        k.b(nm, (x + 0.25, x + 0.5), (y + 0.25, y + 0.5), (z + 1.5, z + 2), "kristall_hell")
        k.dreh(nm, (rnd.uniform(-30, 30), rnd.uniform(-30, 30), 45), um=(x, y, z), eltern="Root")
    return k




# ======================================================================
# Gefährliche Version: größer + Angriffs-Details
# ======================================================================
SKALA.update({"Rift Shadow Wolf": 1.45, "Aether Manticore": 1.45, "Star Chimera": 1.45, "Galaxy Colossus": 1.3})


def kiefer(k, y0, y1, x, z, farbe, zahn, glut, pivot_y, oeffnen=22, teile_von="Head_Pivot"):
    """Unterkiefer als eigenes Teil (offenes Maul) mit Zähnen nach oben und glühendem Rachen."""
    k.b("Jaw", (-x, x), (y0, y1), (z - 0.75, z), farbe)
    k.b("Jaw", (-x + 0.25, x - 0.25), (y0 + 0.25, y1), (z, z + 0.25), glut)
    for yy in [y0 + 0.25 + 0.75 * i for i in range(int((y1 - y0 - 0.5) / 0.75) + 1)]:
        k.b("Jaw", (x - 0.25, x), (yy, yy + 0.25), (z, z + 0.5), zahn, sym=True)
    k.pv("Jaw_Pivot", (0, pivot_y, z - 0.25), teile_von)
    k.dreh("Jaw", (oeffnen, 0, 0))


def _wolf_plus(k):
    k.farbe("zahn", "#ECE4FF!"); k.farbe("kralle", "#C77DFF~"); k.farbe("rachen", "#A855F7*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Weit aufgerissenes Maul (Unterkiefer als eigenes Gelenk 'Jaw', "
                "22° offen) mit Reißzähnen und glühendem Rachen, Zorn-Brauen, Amethyst-Krallen, "
                "Kristall-Dornenkamm über Nacken und Rücken.")
    fangzahn(k, "Head", 0.5, -10.75, 8.5, 1.25, "zahn", breite=0.5)
    kiefer(k, -10.75, -8, 1, 8.25, "leere", "zahn", "rachen", -8)
    braue(k, "Head", (0.25, 2), -8.5, 11.5, "leere_tief", winkel=28, dicke=0.75)
    for leg, ly in (("Leg_*F", -4.25), ("Leg_*B", 3.5)):
        krallen(k, leg, (1.25, 1.75, 2.25), ly - 0.5, 0, "kralle", laenge=1, breite=0.25, neig=30)
    zacken(k, "Body", [(0, y, 9.5, 0.75, 1.75) for y in (-4.25, 2, 3.75)], "kristall", "kristall_hell", dreh=(-30, 0, 0))
    zacken(k, "Head", [(0, -6.25, 12, 0.75, 1.5), (0, -5.25, 12, 0.5, 1)], "kristall", "kristall_hell", dreh=(-40, 0, 0))


def _manticore_plus(k):
    k.farbe("zahn", "#EAF9F5!"); k.farbe("kralle", "#80FFDB*"); k.farbe("rachen", "#F72585*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Offenes Löwenmaul (Gelenk 'Jaw') mit Säbelzähnen und "
                "magenta Rachen, Zorn-Brauen, leuchtende Aether-Krallen, Dornen auf jedem Schwanzglied, "
                "Hörner mit 3. Glied, Flügelkrallen.")
    fangzahn(k, "Head", 0.75, -10, 9, 1.75, "zahn", breite=0.5)
    kiefer(k, -10, -7.5, 1.25, 8.75, "leere", "zahn", "rachen", -7.5)
    braue(k, "Head", (0.5, 2.25), -8.5, 12, "horn", winkel=28, dicke=0.75)
    for leg, ly in (("Leg_*F", -4.25), ("Leg_*B", 3.25)):
        krallen(k, leg, (1.25, 1.75, 2.25), ly - 0.5, 0, "kralle", laenge=1, breite=0.25, neig=30)
    y = 5
    for i, L in enumerate((2, 2, 1.75, 1.75, 1.5)):
        zacken(k, f"Tail{i+1}", [(0, y + L / 2, 8.5 + (0.75, 0.75, 0.625, 0.625, 0.5)[i], 0.5, 1)], "stachel", "stachel_hell", dreh=(-30, 0, 0))
        y += L
    for side, sx in (("R", 1), ("L", -1)):
        x0 = 1.25 if sx > 0 else -2
        nm = f"Horn_{side}3"
        k.b(nm, (x0 + 0.125, x0 + 0.625), (-7.125, -6.625), (16.25, 17.75), "aether")
        k.pv(f"{nm}_Pivot", (x0 + 0.375, -6.875, 16.25), f"Horn_{side}2_Pivot")
        k.dreh(nm, (-35, 0, 0))
    k.b("Wing_*", (9, 9.75), (-2, -1.25), (9.25, 10), "aether", sym=True)


def _chimera_plus(k):
    k.farbe("zahn", "#E8E4F5!"); k.farbe("kralle", "#90E0EF*"); k.farbe("rachen", "#FFD6FF*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Löwenkopf mit offenem Maul (Gelenk 'Jaw') und Säbelzähnen, "
                "gebogene Löwenhörner, Zorn-Brauen auf allen drei Köpfen, leuchtende Krallen, "
                "Nebel-Dornenkamm auf dem Rücken, Giftzähne am Schlangenkopf.")
    fangzahn(k, "Head", 0.5, -10, 9.5, 1.5, "zahn", breite=0.5)
    kiefer(k, -10, -7.5, 1, 9.25, "leere", "zahn", "rachen", -7.5)
    braue(k, "Head", (0.25, 2), -8.5, 12.5, "nebel", winkel=28)
    k.b("HeadGoat", (-4.75, -2), (-8.25, -7.75), (12.25, 12.75), "leere_tief")
    k.b("HeadDragon", (2, 4.75), (-8.25, -7.75), (12, 12.5), "leere_tief")
    for side, sx in (("R", 1), ("L", -1)):
        nm = f"Loewenhorn_{side}"
        x0 = 1.5 if sx > 0 else -2.25
        k.b(nm, (x0, x0 + 0.75), (-6.5, -5.75), (13, 15), "horn")
        k.b(nm, (x0 + 0.25, x0 + 0.5), (-6.375 + 0.125, -6), (15, 16), "horn_hell")
        k.pv(f"{nm}_Pivot", (x0 + 0.375, -6.125, 13), "Head_Pivot")
        k.dreh(nm, (-40, sx * 35, 0))
    for leg, ly in (("Leg_*F", -4.25), ("Leg_*B", 3.25)):
        krallen(k, leg, (1.5, 2, 2.5), ly - 0.5, 0, "kralle", laenge=1, breite=0.25, neig=30)
    zacken(k, "Body", [(0, y, 10, 0.75, 1.75) for y in (-3, -1, 1, 3)], "nebel", "stern", dreh=(-30, 0, 0))
    y = 5 + 2.25 + 2.25 + 2 + 2
    k.b("SnakeHead", (0.5, 0.75), (y + 2, y + 2.25), (7.25, 7.75), "zahn", sym=True)


def _colossus_plus(k):
    s = 1.3
    S = lambda v: q(v * s)
    k.farbe("klaue", "#72EFDD*")
    k.notiz += (" | GEFÄHRLICH: insgesamt 1,3 × 1,3 ≈ 1,7× größer. Schräg gestelltes Zorn-Visier, "
                "Kristall-Klauen an beiden Fäusten, Dornen-Schultern, Kristall-Knieschoner, "
                "größere Rückentürme.")
    braue(k, "Head", (S(0), S(2)), S(-2.25), S(13.5), "stein_hell", winkel=22, dicke=0.75)
    for side in ("R", "L"):
        sx = 1 if side == "R" else -1
        for j, x in enumerate((S(5), S(5.75), S(6.5))):
            xx = x if sx > 0 else -x - 0.75
            nm = f"Klaue#{side}{j}"
            k.b(nm, (xx, xx + 0.75), (S(-2), S(-1.5)), (S(3.5), S(3.5) + 0.75), "klaue")
            k.b(nm, (xx + 0.25, xx + 0.5), (S(-2), S(-1.75)), (S(3.5) - 1.5, S(3.5)), "klaue")
            k.dreh(nm, (-20, 0, 0), um=(xx + 0.375, S(-1.75), S(3.5)), eltern=f"Hand_{side}")
        zacken(k, f"Schulter_{side}", [(sx * S(5), S(-1), S(13.5), 1, 2.5), (sx * S(5), S(1), S(13.5), 0.75, 2)],
               "stein_dunkel", "visier", dreh=(0, sx * 25, 0))
        k.b(f"Leg_{side}", tuple(sorted((sx * S(1), sx * S(3.25)))), (S(-1.5), S(-1.25)), (S(2.75), S(4)), "kristall")
    kristall(k, "Body", S(0), S(2.5), S(11), 4.5, w=1.5, schraeg=(-40, 0, 0))


def _mit(f, extra):
    def g():
        k = f()
        extra(k)
        return k
    g.__name__ = f.__name__
    return g


ALLE = [_mit(rift_wolf, _wolf_plus), _mit(aether_manticore, _manticore_plus), _mit(star_chimera, _chimera_plus),
        _mit(galaxy_colossus, _colossus_plus)]
