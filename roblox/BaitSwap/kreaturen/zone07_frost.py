"""Zone 7 – Frost Peak (Frostgipfel)."""
import random
from skizze import Kreatur, SKALA
from teile import auge, seitenauge, flecken, bausch, kristall, q
from bauarten import laeufer, fluegel, risse, zacken, krallen, braue, fangzahn

ZONE = "Zone 7 · Frost Peak"
EIS = ("kristall", "kristall_hell", "kristall_dunkel")


def eiszapfen(k, part, liste, farbe, spitze):
    """Hängende Eiszapfen: (x, y, z_oben, länge)."""
    for x, y, z, L in liste:
        k.b(part, (x, x + 0.5), (y, y + 0.5), (q(z - L * 0.6), z), farbe)
        k.b(part, (x + 0.125 - 0.125, x + 0.25), (y + 0.125 - 0.125, y + 0.25), (q(z - L), q(z - L * 0.6)), spitze)


def ice_penguin():
    k = Kreatur("Ice Penguin", ZONE, "Vogel · watschelt, rutscht auf dem Bauch",
                dict(ruecken="#243B55", ruecken_hell="#33507A", ruecken_dunkel="#182A3E", bauch="#E6F4FA",
                     bauch_schatten="#C9E2EE", kristall="#7CE8FF~", kristall_hell="#C8F6FF~", kristall_dunkel="#3FB8E0~",
                     schnabel="#F28C28", schnabel_hell="#F8AD55", fuss="#F28C28", kralle="#B8601A",
                     auge="#7CE8FF*", pupille="#0E1A2A", glanz="#FFFFFF", wange="#F7B6C8"),
                "Aufrechter, rundlicher Pinguin: dunkelblauer Rücken/Kopf, weißer Bauch bis zur Kehle "
                "(Herzform um die Augen). Flossen schräg abgespreizt (je 18°), oranger Schnabel und "
                "Füße mit 3 Zehen (aufgefächert). Eiskristalle wachsen schräg aus Kopf und Rücken "
                "(durchscheinend). Hellblau leuchtende Augen, rosa Wangen.")
    # Füße
    for t, x in enumerate((0.75, 1.5, 2.25)):
        k.b(f"Zeh#{t}*", (x, x + 0.5), (-2.75, -1.25), (0, 0.5), "fuss", sym=True)
        k.b(f"Zeh#{t}*", (x, x + 0.5), (-3, -2.75), (0, 0.25), "kralle", sym=True)
        k.dreh(f"Zeh#{t}*", (0, 0, (t - 1) * 14), um=(x + 0.25, -1.25, 0), eltern="Leg_*", sym=True)
    k.b("Leg_*", (0.75, 2.5), (-1.25, 0.5), (0, 1), "fuss", sym=True)
    k.pv("Leg_*_Pivot", (1.5, -0.5, 1), "Root", sym=True)
    k.dreh("Leg_*", (0, 0, -10), sym=True)
    # Körper (rund, gestuft)
    k.b("Body", (-3, 3), (-2.5, 2.75), (1, 8), "ruecken")
    k.b("Body", (-3.5, 3.5), (-2, 2.25), (2, 7), "ruecken")
    k.b("Body", (-2.5, 2.5), (-2, 2.25), (8, 9), "ruecken")
    k.b("Body", (-2.25, 2.25), (-2.75, -2.5), (1.25, 7.5), "bauch")
    k.b("Body", (-2.75, 2.75), (-2.5, -1.75), (1.25, 7), "bauch")
    k.b("Body", (-1.75, 1.75), (-3, -2.75), (2, 6.5), "bauch")
    k.b("Body", (-2.75, 2.75), (-2.75, -2.5), (1.25, 2), "bauch_schatten")
    k.b("Body", (-3, 3), (2.75, 3.5), (1.5, 3), "ruecken_dunkel")
    k.b("Body", (-1, 1), (3.25, 4.75), (1.25, 2), "ruecken_dunkel")
    flecken(k, "Body", [((-1.5, 1.5), (2.75, 3), (5, 7), "ruecken_hell"), ((3.5, 3.75), (-1, 1.5), (4, 6), "ruecken_hell"),
                        ((-3.75, -3.5), (-0.5, 1), (3, 5), "ruecken_hell")])
    # Kopf
    k.b("Head", (-2.75, 2.75), (-2.5, 2), (9, 13), "ruecken")
    k.b("Head", (-2.25, 2.25), (-2, 1.5), (13, 13.5), "ruecken_hell")
    k.b("Head", (-2.25, 2.25), (-2.75, -2.5), (9, 11.25), "bauch")
    k.b("Head", (0.25, 2.25), (-2.75, -2.5), (11.25, 12.25), "bauch", sym=True)
    k.b("Head", (0.75, 1.75), (-3, -2.75), (11, 12), "auge", sym=True)
    k.b("Head", (1, 1.5), (-3, -2.75), (11.25, 11.75), "pupille", sym=True)
    k.b("Head", (0.75, 1), (-3, -2.75), (11.75, 12), "glanz", sym=True)
    k.b("Head", (1.75, 2.25), (-3, -2.75), (10.25, 10.75), "wange", sym=True)
    k.b("Head", (-0.75, 0.75), (-4.25, -2.75), (10, 10.75), "schnabel")
    k.b("Head", (-0.5, 0.5), (-4.75, -4.25), (10, 10.5), "schnabel")
    k.b("Head", (-0.75, 0.75), (-4.25, -2.75), (10.5, 10.75), "schnabel_hell")
    k.pv("Head_Pivot", (0, -0.25, 9), "Root")
    # Flossen
    k.b("Wing_*", (3.5, 4.25), (-1.5, 1.5), (3, 7.5), "ruecken", sym=True)
    k.b("Wing_*", (3.5, 4.25), (-1.25, 1), (2, 3), "ruecken_dunkel", sym=True)
    k.b("Wing_*", (3.5, 3.75), (-1.25, 1.25), (3.5, 7), "bauch_schatten", sym=True)
    k.pv("Wing_*_Pivot", (3.5, 0, 7.25), "Root", sym=True)
    k.dreh("Wing_*", (0, -22, 0), sym=True)
    # Kristalle
    kristall(k, "Head", 0, 0, 13.5, 2.25, w=1, farben=EIS, schraeg=(10, 0, 0))
    kristall(k, "Head", -1.25, 0.5, 13.25, 1.5, w=0.75, farben=EIS, schraeg=(18, -22, 0))
    kristall(k, "Head", 1.25, 0.5, 13.25, 1.25, w=0.75, farben=EIS, schraeg=(15, 25, 0))
    kristall(k, "Body", 0, 2.75, 6.5, 1.75, w=1, farben=EIS, schraeg=(-55, 0, 0))
    kristall(k, "Body", 1.75, 2.75, 5, 1.25, w=0.75, farben=EIS, schraeg=(-50, 25, 0))
    kristall(k, "Body", -1.5, 2.75, 4, 1, w=0.75, farben=EIS, schraeg=(-60, -20, 0))
    return k


def snow_leopard():
    k = Kreatur("Snow Leopard", ZONE, "Vierbeiner · schleicht, springt, peitscht mit Schwanz",
                dict(fell="#E4E9EE^", fell_hell="#F4F7FA", fell_dunkel="#B9C3CD", creme="#FAFBFD", creme_schatten="#DCE3EA",
                     rosette="#5A6572", rosette_mitte="#A7B2BE", pfote="#C9D2DB", nase="#22272E",
                     auge="#6EE7FF*", iris="#2BB8D8*", glanz="#FFFFFF", innen="#E8B9C4"),
                "Grau-weiße Großkatze, geduckt. Dunkle Rosetten (Ring + hellere Mitte) auf Rücken, "
                "Flanken, Kopf und Beinen. Sehr dicker, langer Schwanz (4 Glieder, Spitze nach oben "
                "gebogen, gefleckt). Kleine runde Ohren schräg, Wangenfell, leuchtend hellblaue Augen, "
                "dunkle Nase. Kopf leicht gesenkt (Pirsch).")
    r = laeufer(k, dict(bw=2.5, by=(-5, 5), bz=(4, 7.75), lx=(1.25, 2.5), lyF=(-4.25, -3), lyB=(3.25, 4.5), pfote_h=1,
                        hw=2.5, hy=(-8.25, -4.75), hz=(6.25, 9.5), sw=1.25, sy=(-9.25, -8.25), sz=(6.25, 7.75),
                        ox=(1.25, 2.5), oy=(-5.75, -4.75), oh=1.75, ax=(0.75, 1.75), az=(8, 8.75), ohr_innen="innen",
                        ohr_spitze="rosette", ohr_dreh=(0, 20, 0), kopf_dreh=(8, 0, 0),
                        schwanz=[(1.25, 0, 3, -0.75, 1.5, "fell"), (1.5, 3, 6, -1, 1.5, "fell"), (1.5, 6, 8.5, -1, 1.5, "fell"),
                                 (1.25, 8.5, 10.5, -1, 1.25, "rosette")],
                        schwanz_dreh=(-22, -10, 14, 22)))
    ros = [(-1.75, -4), (0.25, -3), (-0.75, -1.5), (1.25, -0.5), (-1.5, 0.75), (0.5, 1.75), (-0.5, 3.25), (1.5, 3.75)]
    for x, y in ros:
        k.f((x, x + 1), (y, y + 1), (7.5, 7.75), "rosette")
        k.f((x + 0.25, x + 0.75), (y + 0.25, y + 0.75), (7.5, 7.75), "rosette_mitte")
    for y, z in ((-3.5, 6), (-1, 5), (1.25, 6.25), (3.5, 5)):
        k.f((2.25, 2.5), (y, y + 1), (z, z + 1), "rosette", sym=True)
        k.f((2.25, 2.5), (y + 0.25, y + 0.75), (z + 0.25, z + 0.75), "rosette_mitte", sym=True)
    k.f((-1, 1), (-8, -6), (9.25, 9.5), "rosette")
    k.f((-0.5, 0.5), (-7.5, -6.5), (9.25, 9.5), "rosette_mitte")
    for nm, y in (("Tail", 6), ("Tail2", 9), ("Tail3", 11.5)):
        k.f((-1.5, 1.5), (y, y + 1), (6, 8), "rosette")
    for leg, y in (("Leg_*F", -4.25), ("Leg_*B", 3.25)):
        k.f((2.25, 2.5), (y + 0.25, y + 0.75), (2, 2.5), "rosette", sym=True)
    return k


def glacier_mammoth():
    k = Kreatur("Glacier Mammoth", ZONE, "Riese · stampft, trompetet, schiebt mit Stoßzähnen",
                dict(fell="#544742^", fell_hell="#6A5A53", fell_dunkel="#3C322E", schnee="#CFEBF7", schnee_hell="#EEF9FD",
                     schnee_schatten="#A9D2E4", kristall="#7CE8FF~", kristall_hell="#C8F6FF~", kristall_dunkel="#3FB8E0~",
                     zahn="#7CE8FF~", zahn_hell="#C8F6FF~", haut="#6B5A52", fuss="#3A302C", nagel="#BFB3A6",
                     auge="#5CE1E6*", glanz="#FFFFFF"),
                "Massiges Mammut: dunkelbraunes Zottelfell (Fransen hängen über die Beine, jede Strähne "
                "leicht schräg), oben eine dicke Schnee-/Eisschicht mit hängenden Eiszapfen und "
                "schrägen Eiskristallen. Riesige gebogene Eis-Stoßzähne (3 Glieder, nach außen und oben "
                "gekrümmt), Rüssel aus 4 Gliedern nach unten eingerollt. Leuchtende Türkis-Augen.")
    # Beine
    for ly, n in (((-5, -2.5), "F"), ((2.5, 5), "B")):
        leg = "Leg_*" + n
        k.b(leg, (2, 4.5), ly, (0.75, 6), "fell", sym=True)
        k.b(leg, (1.75, 4.75), (ly[0] - 0.25, ly[1] + 0.25), (0, 0.75), "fuss", sym=True)
        for x in (2.25, 3.25, 4.25):
            k.b(leg, (x - 0.25, x + 0.25), (ly[0] - 0.5, ly[0] - 0.25), (0, 0.5), "nagel", sym=True)
        k.pv(f"{leg}_Pivot", (3.25, (ly[0] + ly[1]) / 2, 6), "Root", sym=True)
    # Körper
    k.b("Body", (-5, 5), (-6, 6), (5, 11.5), "fell")
    k.b("Body", (-4.5, 4.5), (-5.5, 5.5), (11.5, 12.5), "fell")
    k.b("Body", (-5.25, 5.25), (-6.25, 6.25), (10.5, 12), "schnee")
    k.b("Body", (-4.75, 4.75), (-5.75, 5.75), (12, 13.25), "schnee")
    k.b("Body", (-3.5, 3.5), (-4.5, 4.5), (13.25, 14), "schnee_hell")
    k.b("Body", (-5.25, 5.25), (-6.25, 6.25), (10.5, 10.75), "schnee_schatten")
    k.b("Body", (-4, 4), (-5.5, 5.5), (4.5, 5), "fell_dunkel")
    rnd = random.Random(3)
    eis = []
    for x in (-4.75, -3, -1.25, 0.75, 2.5, 4.5):
        eis.append((x, -6.5, 10.5, rnd.choice([1, 1.5, 2])))
        eis.append((x, 6, 10.5, rnd.choice([1, 1.5])))
    for y in (-5, -2.5, 0, 2.5, 4.75):
        eis.append((5.25, y, 10.5, rnd.choice([1, 1.5, 2])))
        eis.append((-5.75, y, 10.5, rnd.choice([1, 1.5, 2])))
    eiszapfen(k, "Body", eis, "kristall", "kristall_hell")
    # Fellfransen
    for i, (y, rot) in enumerate(((-4.5, (8, 0, 0)), (-1.5, (-6, 0, 0)), (1.5, (6, 0, 0)), (4.5, (-8, 0, 0)))):
        nm = f"Franse#{i+1}*"
        k.b(nm, (4.75, 5.5), (y - 1.5, y + 1.5), (3.5, 8), "fell_dunkel" if i % 2 else "fell_hell", sym=True)
        k.b(nm, (4.75, 5.5), (y - 1, y + 1), (2.75, 3.5), "fell_dunkel", sym=True)
        k.dreh(nm, (rot[0], -6, 0), um=(5, y, 8), eltern="Body", sym=True)
    for i, x in enumerate((-3.5, -1, 1.5, 3.75)):
        nm = f"Brustfranse#{i+1}"
        k.b(nm, (x - 1, x + 1), (-6.75, -6), (3.5, 8), "fell_hell" if i % 2 else "fell_dunkel")
        k.dreh(nm, (-8, 0, (i - 1.5) * 4), um=(x, -6.25, 8), eltern="Body")
    # Kristalle auf dem Rücken
    kristall(k, "Body", 0, -1, 14, 2.5, w=1.25, farben=EIS, schraeg=(-12, 6, 0))
    kristall(k, "Body", -2, 1.5, 13.25, 1.75, w=1, farben=EIS, schraeg=(10, -24, 0))
    kristall(k, "Body", 2.25, 2.5, 13.25, 1.5, w=1, farben=EIS, schraeg=(14, 25, 0))
    kristall(k, "Body", 1.5, -3.5, 13.25, 1.25, w=0.75, farben=EIS, schraeg=(-20, 18, 0))
    # Kopf
    k.b("Head", (-3.25, 3.25), (-9.5, -5.5), (7.5, 12.5), "fell")
    k.b("Head", (-2.75, 2.75), (-9, -6), (12.5, 13.75), "schnee")
    k.b("Head", (-2.25, 2.25), (-8.5, -6.5), (13.75, 14.25), "schnee_hell")
    k.b("Head", (-2.5, 2.5), (-9.75, -9.5), (8, 11), "haut")
    auge(k, "Head", (1.75, 2.75), (10.5, 11.25), -9.75, xs=3.25, farben=("auge", None, "glanz"), iris=False)
    k.b("Head", (1.5, 3), (-10, -9.75), (11.25, 11.75), "fell_dunkel", sym=True)
    eiszapfen(k, "Head", [(-2.5, -9.5, 12.5, 1), (2, -9.5, 12.5, 1.25), (-0.25, -9.5, 12.5, 0.75)], "kristall", "kristall_hell")
    k.pv("Head_Pivot", (0, -6, 10), "Root")
    # Ohren
    k.b("Ear_*", (3.25, 4.25), (-7, -5.5), (8.5, 11.5), "fell_dunkel", sym=True)
    k.pv("Ear_*_Pivot", (3.25, -6.25, 10), "Head_Pivot", sym=True)
    k.dreh("Ear_*", (0, 15, -15), sym=True)
    # Rüssel
    z, y, prev = 8.5, -9.75, "Head_Pivot"
    for i, (w, L, rx) in enumerate(((1.25, 2, 30), (1, 2, 25), (0.75, 1.75, 30), (0.75, 1.5, -40))):
        nm = f"Trunk{i+1}"
        k.b(nm, (-w, w), (y - w, y + w), (z - L, z), "haut")
        for zz in [q(z - L + 0.5 + j * 0.75) for j in range(int(L / 0.75))]:
            k.b(nm, (-w, w), (y - w, y - w + 0.25), (zz, zz + 0.25), "fell_dunkel")
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, (rx, 0, 0))
        prev = f"{nm}_Pivot"
        z -= L
    k.b("Trunk4", (-0.75, 0.75), (y - 0.75, y + 0.75), (z - 0.25, z), "fuss")
    # Stoßzähne
    y0, z0 = -9.5, 8.5
    prev = "Head_Pivot"
    for i, (w, L, rot) in enumerate(((0.75, 2.5, (-25, 10, 15)), (0.625, 2.5, (-45, 0, 10)), (0.5, 2.25, (-55, 0, 12)))):
        nm = f"Tusk_*{i+1}"
        cx = 2
        k.b(nm, (cx - w, cx + w), (y0 - L, y0), (z0 - w, z0 + w), "zahn" if i < 2 else "zahn_hell", sym=True)
        k.b(nm, (cx - w, cx - w + 0.25), (y0 - L, y0), (z0 + w - 0.25, z0 + w), "zahn_hell", sym=True)
        k.pv(f"{nm}_Pivot", (cx, y0, z0), prev, sym=True)
        k.dreh(nm, rot, sym=True)
        prev = f"{nm}_Pivot"
        y0 -= L
    # Schwanz
    k.b("Tail", (-0.5, 0.5), (6, 7), (7, 10), "fell")
    k.b("Tail", (-0.75, 0.75), (6, 7), (5.75, 7), "fell_dunkel")
    k.pv("Tail_Pivot", (0, 6, 10), "Root")
    k.dreh("Tail", (-12, 0, 0))
    return k


def polar_wyvern():
    k = Kreatur("Polar Wyvern", ZONE, "Drache · gleitet, sturzflug, Frostatem",
                dict(haut="#7EC8E3~", haut_hell="#C2F0FF~", haut_dunkel="#3B6E8C", bauch="#C2F0FF", bauch_schatten="#9FDDF2",
                     membran="#A8E6F8~", membran_kante="#3B6E8C", horn="#E6FBFF", horn_dunkel="#9FDDF2",
                     kristall="#C2F0FF~", kristall_hell="#FFFFFF~", kristall_dunkel="#7EC8E3~", kralle="#2A4F66",
                     auge="#80F7FF*", glanz="#FFFFFF", maul="#1F3F55"),
                "Durchscheinender Eis-Wyvern: Kristallkörper mit dunkler Rückenkante, heller Bauch. "
                "Langer Hals (2 Glieder, nach oben geschwungen), kantiger Kopf mit 2 schrägen Hörnern + "
                "Nebenhörnern, leuchtende Augen. Große Membranflügel weit ausgebreitet (je 6 Strahlen, "
                "aufgefächert, 30° angehoben). Kräftige Hinterbeine mit Krallen, Schwanz aus 4 Gliedern "
                "mit Eiszacken, Spitze als Kristallklinge.")
    # Hinterbeine
    k.b("Leg_*", (1.75, 3.25), (0.5, 3), (2, 5.5), "haut", sym=True)
    k.b("Leg_*", (2, 3), (-0.25, 1), (0.5, 2.5), "haut_dunkel", sym=True)
    k.b("Leg_*", (1.5, 3.5), (-1.25, 1), (0, 0.5), "haut_dunkel", sym=True)
    for x in (1.5, 2.25, 3):
        k.b("Leg_*", (x, x + 0.5), (-1.75, -1.25), (0, 0.5), "kralle", sym=True)
    k.pv("Leg_*_Pivot", (2.5, 1.75, 5), "Root", sym=True)
    k.dreh("Leg_*", (-8, 0, -6), sym=True)
    # Körper
    k.b("Body", (-2.5, 2.5), (-3, 3.5), (4, 8), "haut")
    k.b("Body", (-2, 2), (-3.25, 3), (3.5, 4.25), "bauch")
    k.b("Body", (-1.75, 1.75), (-3.25, -3), (4.25, 7), "bauch")
    for z in (4.75, 5.75):
        k.b("Body", (-1.75, 1.75), (-3.5, -3.25), (z, z + 0.25), "bauch_schatten")
    k.b("Body", (-0.5, 0.5), (-3, 3.5), (8, 8.25), "haut_dunkel")
    zacken(k, "Body", [(0, y, 8.25, 0.75, 1.25) for y in (-2, -0.25, 1.5, 3)], "kristall", "kristall_hell", dreh=(-20, 0, 0))
    # Hals + Kopf
    k.b("Neck", (-1.25, 1.25), (-5, -2.5), (6.5, 9), "haut")
    k.b("Neck", (-0.75, 0.75), (-5.25, -5), (6.75, 8.5), "bauch")
    k.pv("Neck_Pivot", (0, -2.75, 7.5), "Root")
    k.dreh("Neck", (-28, 0, 0))
    k.b("Head", (-1.75, 1.75), (-9, -4.5), (8.5, 11), "haut")
    k.b("Head", (-1.5, 1.5), (-10.25, -9), (8.5, 10), "haut")
    k.b("Head", (-1.5, 1.5), (-10.25, -6), (8.5, 8.75), "maul")
    k.b("Head", (-1.25, 1.25), (-10.25, -6), (8.25, 8.5), "bauch")
    k.b("Head", (-1.75, 1.75), (-7.5, -4.5), (11, 11.25), "haut_dunkel")
    k.b("Head", (0.5, 1), (-10.5, -10.25), (9.5, 9.75), "maul", sym=True)
    seitenauge(k, "Head", 1.75, (-8, -6.75), (9.75, 10.5), farben=("auge", None, "glanz"))
    k.b("Head", (1.25, 2), (-8.25, -6.5), (10.5, 10.75), "haut_dunkel", sym=True)
    k.pv("Head_Pivot", (0, -4.75, 9.75), "Neck_Pivot")
    k.dreh("Head", (22, 0, 0))
    for i, (x, L, rot) in enumerate(((1, 3, (-55, 15, 0)), (1.5, 1.5, (-70, 40, 0)))):
        nm = f"Horn#{i+1}*"
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 + 0.125), (-6, -5.25), (11, q(11 + L * 0.6)), "horn", sym=True)
        k.b(nm, (x, x + 0.25), (-5.875 + 0.125 - 0.125, -5.375 - 0.125), (q(11 + L * 0.6), 11 + L), "horn_dunkel", sym=True)
        k.dreh(nm, rot, um=(x, -5.5, 11), eltern="Head", sym=True)
    # Flügel
    fluegel(k, "Wing_*", (2.5, 0, 7.75), spann=7, federn=6, laenge=(3, 5.5), farben=("haut", "membran", "membran_kante"),
            hoch=30, zurueck=12, membran=True)
    # Schwanz
    y, z, prev = 3.5, 6, "Root"
    for i, (w, L, r) in enumerate(((1.5, 3, (-12, 0, 0)), (1.25, 3, (-6, 0, 10)), (0.75, 2.75, (4, 0, 12)), (0.5, 2.5, (8, 0, 10)))):
        nm = "Tail" if i == 0 else f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z - w, z + w), "haut")
        k.b(nm, (-w + 0.25, w - 0.25), (y, y + L), (z - w - 0.25, z - w), "bauch")
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, r)
        zacken(k, nm, [(0, q(y + L / 2), z + w, 0.5, 1 - 0.15 * i)], "kristall", "kristall_hell", dreh=(-25, 0, 0))
        prev = f"{nm}_Pivot"
        y += L
    k.b("Tail4", (-1.5, 1.5), (y, y + 1), (z - 0.25, z + 0.25), "kristall")
    k.b("Tail4", (-0.75, 0.75), (y + 1, y + 2), (z - 0.25, z + 0.25), "kristall_hell")
    k.b("Tail4", (-0.25, 0.25), (y + 2, y + 2.5), (z - 0.25, z + 0.25), "kristall_hell")
    return k




# ======================================================================
# Gefährliche Version: größer + Angriffs-Details
# ======================================================================
SKALA.update({"Ice Penguin": 1.4, "Snow Leopard": 1.4, "Glacier Mammoth": 1.35, "Polar Wyvern": 1.45})


def _penguin_plus(k):
    k.farbe("kralle", "#1C2C40")
    k.farbe("braue", "#101C2C")
    k.farbe("schnabel_spitze", "#9C4E12")
    k.notiz += (" | GEFÄHRLICH: 1,4× größer. Wütende Brauen, Hakenschnabel, Eisklingen an den Flossen, "
                "Eis-Schulterstacheln, Eis-Brustpanzer, Krallen an den Füßen.")
    braue(k, "Head", (0.5, 2.25), -2.75, 12, "braue", winkel=26)
    k.b("Head", (-0.5, 0.5), (-5, -4.75), (9.25, 10.5), "schnabel_spitze")
    k.b("Head", (-0.25, 0.25), (-5.25, -5), (9, 9.75), "schnabel_spitze")
    k.b("Wing_*", (3.5, 4.25), (-1.75, 1.75), (1.25, 3), "kristall", sym=True)
    k.b("Wing_*", (3.75, 4), (-2.5, -1.75), (1.25, 2.5), "kristall_hell", sym=True)
    zacken(k, "Wing_*", [(3.875, -1, 3.5, 0.5, 1.25), (3.875, 0.5, 3.5, 0.5, 1)], "kristall", "kristall_hell", sym=True, dreh=(0, 70, 0))
    zacken(k, "Body", [(2.25, 0.25, 8.75, 1, 2.75), (2.75, 1.5, 7.5, 0.75, 1.75)], "kristall", "kristall_hell", sym=True, dreh=(-10, 38, 0))
    k.b("Body", (-1.5, 1.5), (-3.25, -3), (2.75, 6.25), "kristall")
    k.b("Body", (-1, 1), (-3.5, -3.25), (3.5, 5.5), "kristall_hell")
    kristall(k, "Body", 0.75, 2.75, 7.75, 2.5, w=1, farben=EIS, schraeg=(-45, 15, 0))
    kristall(k, "Head", 0, -0.75, 13.5, 1.5, w=0.75, farben=EIS, schraeg=(-25, 0, 0))
    for t in range(3):
        k.b(f"Zeh#{t}*", (0.75 + 0.75 * t, 1.25 + 0.75 * t), (-3.5, -3), (0, 0.5), "kralle", sym=True)


def _leopard_plus(k):
    k.farbe("zahn", "#F4F8FB!")
    k.farbe("kralle", "#BFF4FF~")
    k.farbe("braue", "#3A434E")
    k.farbe("kristall", "#7CE8FF~"); k.farbe("kristall_hell", "#C8F6FF~"); k.farbe("kristall_dunkel", "#3FB8E0~")
    k.notiz += (" | GEFÄHRLICH: 1,4× größer. Säbelzähne, wütende Brauen, Eiskrallen an allen Pfoten, "
                "Eiskristalle auf Schultern und Rücken, Eisklinge an der Schwanzspitze, Rücken-Eiszacken.")
    fangzahn(k, "Head", 0.5, -9.25, 6.25, 2, "zahn", breite=0.5)
    braue(k, "Head", (0.5, 2.25), -8.25, 8.75, "braue", winkel=24)
    for leg, ly in (("Leg_*F", -4.25), ("Leg_*B", 3.25)):
        krallen(k, leg, (1.25, 1.75, 2.25), ly - 0.5, 0, "kralle", laenge=0.75, breite=0.25, neig=30)
    for i, (x, y, h, rot) in enumerate(((1.75, -3.5, 2.25, (-15, 30, 0)), (-1.75, -3.25, 2, (-15, -30, 0)),
                                         (0.75, -0.5, 1.5, (20, 15, 0)), (-0.75, 1.5, 1.25, (25, -15, 0)))):
        kristall(k, "Body", x, y, 7.75, h, w=0.75, farben=EIS, schraeg=rot)
    zacken(k, "Body", [(0, y, 7.75, 0.5, 0.75) for y in (0.5, 2.5, 4)], "kristall", "kristall_hell", dreh=(-25, 0, 0))
    k.b("Tail4", (-0.25, 0.25), (15.5, 17.75), (6, 7.5), "kristall")
    k.b("Tail4", (-0.25, 0.25), (17.75, 18.5), (6.5, 7), "kristall_hell")
    k.b("Tail4", (-1, 1), (14.5, 15.5), (7.5, 7.75), "kristall")


def _mammoth_plus(k):
    k.farbe("braue", "#2A221F")
    k.farbe("panzer", "#A9D2E4~")
    k.notiz += (" | GEFÄHRLICH: 1,35× größer. Eis-Helm mit 3 Stirnstacheln, längere Stoßzähne (4. Glied "
                "mit Spitze), Eis-Knieschoner mit Stacheln, wütende Brauen, mehr und größere Rücken-Eistürme.")
    braue(k, "Head", (1.25, 3.25), -9.75, 11.5, "braue", winkel=22, dicke=0.75)
    k.b("Head", (-3, 3), (-10, -9.5), (12.25, 13), "panzer")
    zacken(k, "Head", [(-2, -9.25, 13.75, 1, 2.5), (2, -9.25, 13.75, 1, 2.5), (0, -9, 14.25, 1.25, 3)],
           "kristall", "kristall_hell", dreh=(35, 0, 0))
    y0, prev = -16.75, "Tusk_*3_Pivot"
    k.b("Tusk_*4", (1.625, 2.375), (y0 - 1.75, y0), (8.125, 8.875), "zahn_hell", sym=True)
    k.b("Tusk_*4", (1.875, 2.125), (y0 - 2.5, y0 - 1.75), (8.375, 8.625), "zahn_hell", sym=True)
    k.pv("Tusk_*4_Pivot", (2, y0, 8.5), prev, sym=True)
    k.dreh("Tusk_*4", (-45, 0, 12), sym=True)
    for leg, ly in (("Leg_*F", -5), ("Leg_*B", 2.5)):
        k.b(leg, (2, 4.5), (ly - 0.25, ly), (1.5, 4), "panzer", sym=True)
        zacken(k, leg, [(3.25, ly - 0.25, 3.5, 0.75, 1.5)], "kristall", "kristall_hell", sym=True, dreh=(90, 0, 0))
    for i, (x, y, h, rot) in enumerate(((3, -2.5, 3, (-20, 30, 0)), (-3, -2, 3, (-20, -30, 0)), (-0.5, 3.5, 2.75, (25, -6, 0)),
                                         (3.25, 3, 2, (20, 35, 0)), (-3.25, 3.5, 2, (20, -35, 0)))):
        kristall(k, "Body", x, y, 13.25, h, w=1.25 if h > 2.5 else 1, farben=EIS, schraeg=rot)


def _wyvern_plus(k):
    k.farbe("zahn", "#F2FCFF!")
    k.farbe("maul_glut", "#80F7FF*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Offenes Maul mit Zahnreihen + Fangzähnen und Frost-Glut im "
                "Rachen, Hornkrone (5 Hörner), Nackenstacheln, Flügelkrallen, Seitenstacheln am Schwanz.")
    k.b("Head", (-1.25, 1.25), (-10, -6.5), (8.75, 9), "maul_glut")
    for yy in (-10, -9.25, -8.5, -7.75, -7):
        k.b("Head", (1.25, 1.5), (yy, yy + 0.25), (8, 8.5), "zahn", sym=True)
    fangzahn(k, "Head", 0.75, -10.25, 8.5, 1.5, "zahn", breite=0.25)
    zacken(k, "Head", [(0, -4.75, 11, 0.75, 2.5)], "horn", "horn_dunkel", dreh=(-55, 0, 0))
    zacken(k, "Head", [(0.75, -5, 11, 0.5, 1.75)], "horn", "horn_dunkel", sym=True, dreh=(-50, 30, 0))
    zacken(k, "Neck", [(0, y, 9, 0.75, 1.5) for y in (-4.5, -3.25)], "kristall", "kristall_hell", dreh=(-30, 0, 0))
    k.b("Wing_*", (9.25, 10), (-1.75, -0.75), (7.5, 8.25), "horn", sym=True)
    k.b("Wing_*", (9.5, 9.75), (-2.5, -1.75), (7.75, 8), "horn_dunkel", sym=True)
    y = 3.5
    for i, (nm, L, w) in enumerate((("Tail", 3, 1.5), ("Tail2", 3, 1.25), ("Tail3", 2.75, 0.75))):
        zacken(k, nm, [(w, y + L / 2, 6, 0.5, 1.25 - 0.25 * i)], "kristall", "kristall_hell", sym=True, dreh=(0, 75, 0))
        y += L
    krallen(k, "Leg_*", (1.5, 2.25, 3), -1.25, 0, "horn", laenge=0.75, breite=0.5, neig=30)


def _mit(f, extra):
    def g():
        k = f()
        extra(k)
        return k
    g.__name__ = f.__name__
    return g


ALLE = [_mit(ice_penguin, _penguin_plus), _mit(snow_leopard, _leopard_plus),
        _mit(glacier_mammoth, _mammoth_plus), _mit(polar_wyvern, _wyvern_plus)]
