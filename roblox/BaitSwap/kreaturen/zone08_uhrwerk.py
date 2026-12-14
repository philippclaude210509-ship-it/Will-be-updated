"""Zone 8 – Clockwork Ruins (Uhrwerk-Ruinen)."""
import math
from skizze import Kreatur, SKALA
from teile import auge, seitenauge, flecken, bausch, q
from bauarten import laeufer, vogel, fluegel, zacken, krallen, braue, fangzahn

ZONE = "Zone 8 · Clockwork Ruins"
MESSING = dict(fell="messing", fell_hell="messing_hell", fell_dunkel="eisen", creme="messing_hell",
               creme_schatten="messing_dunkel", pfote="eisen", nase="eisen_dunkel")


def zahnrad(k, part, c, r, ebene="xz", farbe="zahnrad", nabe="eisen", zaehne=8, dicke=0.25, loch=True):
    """Zahnrad aus 0,25er-Klötzchen. ebene='xz' (Blick ±Y) oder 'yz' (Blick ±X) oder 'xy' (liegend)."""
    cx, cy, cz = c
    n = int(math.ceil((r + 0.5) / 0.25))
    for i in range(-n, n):
        for j in range(-n, n):
            u, v = (i + 0.5) * 0.25, (j + 0.5) * 0.25
            d = math.hypot(u, v)
            a = math.atan2(v, u)
            zahn = d <= r + 0.5 and math.cos(zaehne * a) > 0.35
            if not (d <= r or zahn):
                continue
            col = farbe
            if d < r * 0.35:
                col = nabe
                if loch and d < 0.2:
                    continue
            elif r * 0.45 < d < r * 0.7 and math.cos(4 * a) < 0.6:
                col = nabe
            u0, v0 = q(i * 0.25), q(j * 0.25)
            if ebene == "xz":
                k.b(part, (cx + u0, cx + u0 + 0.25), (cy, cy + dicke), (cz + v0, cz + v0 + 0.25), col)
            elif ebene == "yz":
                k.b(part, (cx, cx + dicke), (cy + u0, cy + u0 + 0.25), (cz + v0, cz + v0 + 0.25), col)
            else:
                k.b(part, (cx + u0, cx + u0 + 0.25), (cy + v0, cy + v0 + 0.25), (cz, cz + dicke), col)


def schluessel(k, name, c, eltern, rot, farbe="messing_hell", griff="messing"):
    """Aufzieh-Schlüssel, steckt nach +Y (hinten) heraus."""
    x, y, z = c
    k.b(name, (x - 0.25, x + 0.25), (y, y + 1.5), (z - 0.25, z + 0.25), farbe)
    k.b(name, (x - 0.25, x + 0.25), (y + 1.5, y + 2), (z - 1.5, z + 1.5), griff)
    k.b(name, (x - 0.25, x + 0.25), (y + 1.5, y + 2), (z - 1.5, z - 0.75), farbe)
    k.b(name, (x - 0.25, x + 0.25), (y + 1.5, y + 2), (z + 0.75, z + 1.5), farbe)
    k.b(name, (x - 0.5, x + 0.5), (y + 1.5, y + 2), (z - 2, z - 1.5), griff)
    k.b(name, (x - 0.5, x + 0.5), (y + 1.5, y + 2), (z + 1.5, z + 2), griff)
    k.pv(f"{name}_Pivot", (x, y, z), eltern)
    k.dreh(name, rot)


def feder(k, part, x, y, z0, z1, w=0.75, farben=("eisen", "messing_hell"), sym=False):
    """Spiralfeder um ein Bein: abwechselnde Ringe."""
    zz, i = z0, 0
    while zz < z1:
        k.b(part, (x - w, x + w), (y - w, y + w), (zz, zz + 0.25), farben[i % 2], sym=sym)
        k.b(part, (x - w + 0.25, x + w - 0.25), (y - w + 0.25, y + w - 0.25), (zz + 0.25, zz + 0.5), "eisen_dunkel", sym=sym)
        zz += 0.5
        i += 1


def gear_owl():
    k = Kreatur("Gear Owl", ZONE, "Vogel · dreht den Kopf, tickt, schlägt mit Messingflügeln",
                dict(koerper="#C8963E", kopf="#C8963E", brust="#F3E9D2", brust_schatten="#DCCDAA", tupfen="#3A3D42",
                     fluegel="#A87A2E", fluegel_hell="#C8963E", feder="#B88838", feder_spitze="#3A3D42",
                     schopf="#E8B948", schopf_hell="#3A3D42", schnabel="#3A3D42", schnabel_hell="#5A5E66",
                     schnabel_spitze="#1F2125", braue="#3A3D42", augenring="#3A3D42", auge="#FFAA1D*",
                     pupille="#FFE7A8*", glanz="#FFFFFF", fuss="#3A3D42", kralle="#1F2125",
                     messing="#C8963E", messing_hell="#E8B948", messing_dunkel="#9A6F28", eisen="#3A3D42",
                     eisen_dunkel="#24262A", zahnrad="#E8B948", ziffer="#3A3D42", zeiger="#9A2E1E", niete="#F7DA8A"),
                "Messing-Eule: Brust ist ein Ziffernblatt (Cremescheibe, 12 Ziffer-Striche, 2 Zeiger). "
                "Große leuchtend orange Augen in Eisenringen, Feder-Ohrbüschel schräg. Zahnräder an "
                "beiden Flügeln, Aufzieh-Schlüssel am Rücken (schräg). Nieten an den Panzerkanten. "
                "Kopf um 12° gedreht (Eulenblick).")
    vogel(k, dict(bw=2.75, by=(-2.5, 2.5), bz=(1.75, 7.5), hw=2.75, hy=(-2.75, 2.25), hz=(7.25, 11.5), schnabel_l=0.75,
                  ax=(0.5, 2.25), az=(8.75, 10.5), augenring=True,
                  schopf=[(-2.25, 1.75, (10, -30, 0)), (2.25, 1.75, (10, 30, 0))], schwanz_n=4, schwanz_l=2,
                  kopf_dreh=(0, 0, 12), seed=8))
    # Ziffernblatt
    y = -2.75 - 0.25
    zahnrad(k, "Body", (0, y, 4.5), 1.75, "xz", farbe="brust", nabe="brust_schatten", zaehne=12, loch=False)
    for i in range(12):
        a = i * math.pi / 6
        x, z = q(math.sin(a) * 1.5) - 0.125 + 0.125, q(math.cos(a) * 1.5) + 4.5
        k.b("Body", (q(x - 0.125), q(x - 0.125) + 0.25), (y - 0.25, y), (q(z - 0.125), q(z - 0.125) + 0.25), "ziffer")
    k.b("Body", (-0.125 - 0.125 + 0.125, 0.25), (y - 0.5, y - 0.25), (4.5, 5.75), "zeiger")
    k.b("Body", (0, 1), (y - 0.5, y - 0.25), (4.5, 4.75), "ziffer")
    k.b("Body", (-0.25, 0.5), (y - 0.75, y - 0.5), (4.25, 5), "messing_hell")
    # Zahnräder an Flügeln
    zahnrad(k, "Wing_R", (3.75, 1, 4.5), 1.25, "yz", zaehne=8)
    zahnrad(k, "Wing_L", (-4, 1, 4.5), 1.25, "yz", zaehne=8)
    # Nieten
    for z in (2.25, 4.25, 6.25):
        k.b("Body", (2.5, 2.75), (-2.75, -2.5), (z, z + 0.25), "niete", sym=True)
    schluessel(k, "Key", (0, 2.5, 5), "Root", (0, 0, 0))
    k.dreh("Key", (0, 25, 0))
    return k


def brass_stag():
    k = Kreatur("Brass Automaton Stag", ZONE, "Vierbeiner · stolziert, scharrt, Dampfstoß",
                dict(messing="#C6923A", messing_hell="#E5B84B", messing_dunkel="#9A6E28", eisen="#36393F",
                     eisen_dunkel="#22242A", kupfer="#B85D3B", kupfer_hell="#D37B55", zahnrad="#E5B84B",
                     auge="#FFB319*", iris="#FF8A00*", glanz="#FFFFFF", niete="#F5D886", dampf="#E8EEF2~"),
                "Mechanischer Hirsch: Messing-Panzerplatten, Eisengelenke (dunkle Ringe an Knien und "
                "Hals), Kupfer-Platten an Brust und Flanken mit Nieten. Geweih aus Messingstangen, "
                "jede Sprosse schräg angesetzt, an den Enden kleine Zahnräder. Zahnrad an der Flanke, "
                "leuchtende Augen, Dampfwölkchen aus dem Nacken.")
    r = laeufer(k, dict(farben=dict(MESSING, auge="auge", iris="iris", glanz="glanz"), bw=2.5, by=(-4.75, 4.75), bz=(6, 10),
                        lx=(1.25, 2.25), lyF=(-4, -3), lyB=(3.25, 4.25), pfote_h=1, hw=1.75, hy=(-8, -5), hz=(11.5, 14),
                        sw=1.25, sy=(-10, -8), sz=(11.5, 13), ox=(1.75, 2.75), oy=(-5.75, -5), oh=2, ax=(0.5, 1.5),
                        az=(12.75, 13.5), ohr_dreh=(0, 55, 10), wangen=False, kopf_dreh=(-8, 0, 0),
                        schwanz=[(0.75, 0, 1.5, -0.25, 1, "messing"), (0.5, 1.5, 2.5, -0.25, 0.75, "eisen")], schwanz_dreh=(-30, -20)))
    for leg, ly in (("Leg_*F", (-4, -3)), ("Leg_*B", (3.25, 4.25))):
        for z in (2.5, 5):
            k.f((1, 2.5), (ly[0] - 0.25, ly[1] + 0.25), (z, z + 0.5), "eisen", sym=True)
    k.f((-2.5, 2.5), (-4.75, 4.75), (8, 8.25), "eisen")
    k.b("Body", (2.5, 2.75), (-3.5, 3.5), (6.75, 9.5), "kupfer", sym=True)
    k.b("Body", (2.5, 2.75), (-3.5, 3.5), (9.25, 9.5), "kupfer_hell", sym=True)
    for y in (-3.25, -1, 1.25, 3.25):
        for z in (7, 9):
            k.b("Body", (2.75, 3), (y, y + 0.25), (z, z + 0.25), "niete", sym=True)
    zahnrad(k, "Body", (3, 0, 8.25), 1.5, "yz", zaehne=10)
    k.b("Body", (-1.5, 1.5), (-5, -4.75), (6.5, 9.5), "kupfer")
    k.f((-1.25, 1.25), (-7.5, -5), (14, 14.25), "eisen")
    # Geweih
    for side, sx in (("R", 1), ("L", -1)):
        base = (sx * 1, -6.25, 14)
        nm = f"Antler_{side}"
        x0 = 0.75 if sx > 0 else -1.25
        k.b(nm, (x0, x0 + 0.5), (-6.5, -6), (14, 17.5), "messing_hell")
        k.b(nm, (x0, x0 + 0.5), (-6.5, -6), (14, 14.5), "eisen")
        k.pv(f"{nm}_Pivot", base, "Head_Pivot")
        k.dreh(nm, (8, sx * 18, 0))
        for i, (zz, L, rot) in enumerate(((15, 1.75, (-50, sx * 10, 0)), (16.25, 1.5, (-55, sx * -25, 0)), (16.75, 1.75, (20, sx * 35, 0)))):
            sn = f"Sprosse#{side}{i+1}"
            k.b(sn, (x0, x0 + 0.5), (-6.5, -6), (zz, zz + L), "messing")
            k.dreh(sn, rot, um=(x0 + 0.25, -6.25, zz), eltern=nm)
            zahnrad(k, sn, (x0 + 0.25, -6.5, zz + L + 0.5), 0.5, "xz", zaehne=6, loch=False)
        zahnrad(k, nm, (x0 + 0.25, -6.5, 18.25), 0.75, "xz", zaehne=6, loch=False)
    # Dampf
    for i, (x, y, z, w) in enumerate(((0, -3.5, 11, 0.75), (0.5, -3, 12, 1), (-0.25, -2.25, 13.25, 0.75))):
        nm = f"Dampf#{i+1}"
        k.b(nm, (x - w / 2, x + w / 2), (y - w / 2, y + w / 2), (z, z + w), "dampf")
        k.dreh(nm, (20, 15, 30), um=(x, y, z), eltern="Root")
    return k


def spring_lynx():
    k = Kreatur("Spring Lynx", ZONE, "Vierbeiner · federt, springt hoch, schnurrt (Ticken)",
                dict(messing="#C8953E", messing_hell="#E8BC4E", messing_dunkel="#9A6F28", eisen="#32363D",
                     eisen_dunkel="#1F2227", zahnrad="#E8BC4E", auge="#FFAE19*", iris="#FF7F00*", glanz="#FFFFFF",
                     niete="#F5D886", pinsel="#32363D"),
                "Messing-Luchs: Beine sind Sprungfedern (Eisen/Messing-Ringe, je Bein eine Spirale), "
                "Pfoten als Eisenkappen. Spitze Ohren mit schwarzen Pinselbüscheln (schräg), "
                "Backenbart-Platten schräg abstehend, Stummelschwanz mit Eisenspitze. Aufzieh-"
                "Schlüssel im Rücken (schräg), kleines Zahnrad an der Schulter.")
    laeufer(k, dict(farben=dict(MESSING, auge="auge", iris="iris", glanz="glanz", creme="messing_hell"), bw=2.25,
                    by=(-4, 4.25), bz=(5, 8.5), lx=(1, 2.25), lyF=(-3.5, -2.25), lyB=(2.75, 4), pfote_h=1,
                    hw=2.25, hy=(-7.25, -3.75), hz=(7.5, 10.75), sw=1.25, sy=(-8.25, -7.25), sz=(7.5, 8.75),
                    ox=(1, 2.25), oy=(-4.75, -3.75), oh=2.75, ax=(0.5, 1.5), az=(9.25, 10), ohr_spitze="eisen",
                    ohr_dreh=(0, 10, 0), schwanz=[(1, 0, 1.5, -0.5, 1, "messing"), (0.75, 1.5, 2.5, -0.5, 0.75, "eisen")],
                    schwanz_dreh=(-35, -10)))
    for leg, ly in (("Leg_*F", (-3.5, -2.25)), ("Leg_*B", (2.75, 4))):
        k.e((1, 2.25), ly, (1, 4.5), sym=True)
        feder(k, leg, 1.625, (ly[0] + ly[1]) / 2, 1, 4.5, w=0.75, sym=True)
    for i, (x, rot) in enumerate(((1.625, (-15, 0, -12)),)):
        k.b("Pinsel#1*", (1.5, 1.75), (-4.5, -4.25), (13.5, 15), "pinsel", sym=True)
        k.dreh("Pinsel#1*", rot, um=(1.625, -4.375, 13.5), eltern="Ear_*", sym=True)
    k.b("Bart#1*", (2.25, 3.75), (-6.5, -5.25), (7.5, 8), "messing_hell", sym=True)
    k.b("Bart#1*", (3.25, 3.75), (-6.5, -5.25), (7.25, 7.5), "eisen", sym=True)
    k.dreh("Bart#1*", (0, 20, -15), um=(2.25, -5.875, 7.75), eltern="Head", sym=True)
    zahnrad(k, "Body", (2.25, -2.5, 7), 1, "yz", zaehne=8)
    schluessel(k, "Key", (0, 1, 8.5), "Root", (0, 0, 0))
    k.b("Key", (-0.25, 0.25), (1, 1.25), (8.5, 9.5), "messing_hell")
    k.dreh("Key", (-90, 0, 20))
    for y in (-3, -1, 1, 3):
        k.b("Body", (2.25, 2.5), (y, y + 0.25), (5.5, 5.75), "niete", sym=True)
    return k


def clockwork_griffin():
    k = Kreatur("Clockwork Griffin", ZONE, "Greif · stolziert, schlägt mit Klingenflügeln, Sturzflug",
                dict(messing="#CC993F", messing_hell="#ECC052", messing_dunkel="#9C7128", eisen="#34373E",
                     eisen_dunkel="#202227", zahnrad="#ECC052", feder="#CC993F", feder_kante="#34373E",
                     schnabel="#ECC052", schnabel_spitze="#34373E", auge="#FFB71B*", iris="#FF8A00*", glanz="#FFFFFF",
                     niete="#F7DA8A"),
                "Greif aus Messing: Löwenkörper (Laufbeine mit Eisenpfoten), Adlerkopf mit Hakenschnabel "
                "und Federkranz (5 Messingfedern schräg nach hinten). Weit ausgebreitete Klingenflügel "
                "aus 7 Messingfedern mit Eisenkanten (aufgefächert, 35° angehoben). Löwenschwanz aus "
                "3 Gliedern mit Zahnrad als Quaste.")
    laeufer(k, dict(farben=dict(MESSING, auge="auge", iris="iris", glanz="glanz"), bw=2.5, by=(-4.75, 4.75), bz=(5, 9),
                    lx=(1.25, 2.5), lyF=(-4, -2.75), lyB=(3.25, 4.5), pfote_h=1, hw=2.25, hy=(-8, -4.5), hz=(9.5, 13),
                    sw=1, sy=(-8.75, -8), sz=(10.25, 11.5), ox=(0.75, 1.75), oy=(-5, -4.5), oh=1.5,
                    ax=(0.75, 1.75), az=(11.5, 12.25), ohr_dreh=(-40, 20, 0), wangen=False,
                    schwanz=[(0.75, 0, 2.5, -0.25, 0.75, "messing"), (0.5, 2.5, 5, -0.25, 0.5, "eisen"), (0.5, 5, 6.5, -0.25, 0.5, "messing")],
                    schwanz_dreh=(-20, 15, 25)))
    # Schnabel
    k.b("Head", (-1, 1), (-10, -8.5), (10.5, 12), "schnabel")
    k.b("Head", (-0.75, 0.75), (-10.5, -9.75), (9.75, 11.75), "schnabel")
    k.b("Head", (-0.5, 0.5), (-10.75, -10.25), (9.5, 10.25), "schnabel_spitze")
    k.b("Head", (-1, 1), (-9.25, -8.5), (11.75, 12), "eisen")
    # Federkranz
    for i, x in enumerate((-1.5, -0.75, 0, 0.75, 1.5)):
        nm = f"Kranz#{i+1}"
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 - 0.125 + 0.25), (-5.75, -4.75), (12.5, 15), "messing_hell" if i % 2 else "messing")
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 - 0.125 + 0.25), (-5.75, -4.75), (14.5, 15), "eisen")
        k.dreh(nm, (55, (i - 2) * 12, 0), um=(x, -5.25, 12.5), eltern="Head")
    # Flügel
    fluegel(k, "Wing_*", (2.5, -2, 9), spann=7, federn=7, laenge=(3, 6.5), farben=("messing", "feder", "feder_kante"),
            hoch=35, zurueck=15)
    zahnrad(k, "Wing_R", (5, -2.5, 9.25), 1, "xz", zaehne=8)
    zahnrad(k, "Wing_L", (-5.25, -2.5, 9.25), 1, "xz", zaehne=8)
    zahnrad(k, "Tail3", (0, 4.75 + 6.5, 6.75), 1, "yz", zaehne=8, dicke=0.5)
    for y in (-3.5, -1.5, 0.5, 2.5):
        k.b("Body", (2.5, 2.75), (y, y + 0.25), (5.5, 5.75), "niete", sym=True)
    return k




# ======================================================================
# Gefährliche Version: größer + Angriffs-Details
# ======================================================================
SKALA.update({"Gear Owl": 1.45, "Brass Automaton Stag": 1.4, "Spring Lynx": 1.4, "Clockwork Griffin": 1.45})
GLUT = "#FF3B1F*"


def _owl_plus(k):
    k.farbe("klinge", "#D9DDE3"); k.farbe("klinge_hell", "#F4F6F8")
    k.farbe("zeiger", GLUT); k.farbe("auge", "#FF5A1F*"); k.farbe("pupille", "#FFD08A*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Eiserne Zorn-Brauen, rot glühende Augen und Zeiger, Klingen-"
                "Schwungfedern aus Stahl, Eisen-Schulterdornen, lange Stahl-Krallen, Sägezahn-Kranz am Ziffernblatt.")
    braue(k, "Head", (0.25, 2.5), -3, 10.5, "eisen", winkel=26, dicke=0.75)
    for i, (x, rot) in enumerate(((0.75, (0, 0, 0)),)):
        pass
    k.b("Wing_*", (3.25, 3.75), (1.5, 5.5), (2, 2.5), "klinge", sym=True)
    zacken(k, "Wing_*", [(3.5, y, 2.25, 0.5, 1.25) for y in (2.5, 3.75, 5)], "klinge", "klinge_hell", sym=True, dreh=(-120, 0, 0))
    zacken(k, "Body", [(2.25, 0, 7.5, 0.75, 2.25), (2.75, 1.25, 6.5, 0.5, 1.25)], "eisen", "klinge_hell", sym=True, dreh=(-5, 40, 0))
    krallen(k, "Leg_*", (0.5, 1, 1.5), -1.5, 0, "klinge", laenge=1, breite=0.25, neig=40)
    import math as _m
    for i in range(16):
        a = i * _m.pi / 8
        x, z = round(_m.sin(a) * 2.25 * 4) / 4, round(_m.cos(a) * 2.25 * 4) / 4 + 4.5
        k.b("Body", (x - 0.25, x + 0.25), (-3.25, -3), (z - 0.25, z + 0.25), "eisen")


def _stag_plus(k):
    k.farbe("auge", "#FF3B1F*"); k.farbe("iris", "#FF9A3C*")
    k.farbe("klinge", "#D9DDE3"); k.farbe("klinge_hell", "#F4F6F8")
    k.notiz += (" | GEFÄHRLICH: 1,4× größer. Rammbock-Brustplatte mit 3 Stahldornen nach vorne, "
                "Klingen-Spitzen am Geweih, Kolben an den Beinen, Zorn-Brauen, rot glühende Augen, "
                "Schulterdornen.")
    k.b("Body", (-2.25, 2.25), (-5.25, -4.75), (6.25, 9.75), "eisen")
    zacken(k, "Body", [(-1.25, -5.25, 7, 0.75, 2), (1.25, -5.25, 7, 0.75, 2), (0, -5.25, 8.75, 1, 2.5)],
           "klinge", "klinge_hell", dreh=(90, 0, 0))
    braue(k, "Head", (0.25, 1.75), -8, 13.5, "eisen", winkel=26)
    for side in ("R", "L"):
        x0 = 0.75 if side == "R" else -1.25
        zacken(k, f"Antler_{side}", [(x0 + 0.25, -6.25, 17.5, 0.5, 1.25)], "klinge", "klinge_hell", dreh=(-20, 0, 0))
    for leg, ly in (("Leg_*F", (-4, -3)), ("Leg_*B", (3.25, 4.25))):
        k.b(leg, (1.5, 2), (ly[1], ly[1] + 0.5), (1.5, 5.5), "kupfer", sym=True)
        k.b(leg, (1.5, 2), (ly[1], ly[1] + 0.5), (3.25, 3.75), "messing_hell", sym=True)
        krallen(k, leg, (1.25, 1.75), ly[0] - 0.25, 0, "eisen", laenge=0.5, breite=0.5, neig=10)
    zacken(k, "Body", [(2, -3.5, 10, 0.75, 1.75)], "eisen", "klinge_hell", sym=True, dreh=(-15, 30, 0))


def _lynx_plus(k):
    k.farbe("zahn", "#E8ECF0!"); k.farbe("klinge", "#D9DDE3"); k.farbe("klinge_hell", "#F4F6F8")
    k.farbe("auge", "#FF3B1F*"); k.farbe("iris", "#FF9A3C*")
    k.notiz += (" | GEFÄHRLICH: 1,4× größer. Stahl-Reißzähne, Klingen-Krallen an allen Pfoten, Sägeblatt-"
                "Kamm auf dem Rücken, Zorn-Brauen, rot glühende Augen, Klinge an der Schwanzspitze.")
    fangzahn(k, "Head", 0.5, -8.25, 7.5, 1.5, "zahn", breite=0.5)
    braue(k, "Head", (0.25, 2), -7.25, 10, "eisen", winkel=26)
    for leg, ly in (("Leg_*F", -3.5), ("Leg_*B", 2.75)):
        krallen(k, leg, (1, 1.5, 2), ly - 0.75, 0, "klinge", laenge=1, breite=0.25, neig=30, spitze="klinge_hell")
    zacken(k, "Body", [(0, y, 8.5, 0.75, 1.5) for y in (-2.75, -1.25, 0.25, 1.75, 3.25)], "eisen", "klinge_hell", dreh=(-30, 0, 0))
    k.b("Tail2", (-0.25, 0.25), (6.75, 8.5), (5.5, 7), "klinge")
    k.b("Tail2", (-0.25, 0.25), (8.5, 9), (6, 6.5), "klinge_hell")


def _griffin_plus(k):
    k.farbe("klinge", "#D9DDE3"); k.farbe("klinge_hell", "#F4F6F8")
    k.farbe("auge", "#FF3B1F*"); k.farbe("iris", "#FF9A3C*")
    k.notiz += (" | GEFÄHRLICH: 1,45× größer. Lange Stahl-Krallen vorne (Adlerfänge), Hakenschnabel mit "
                "Stahlspitze, Zorn-Brauen, rot glühende Augen, Klingenkrallen an den Flügelspitzen, "
                "Schulterdornen, Sägeblatt-Zahnrad am Schwanz.")
    braue(k, "Head", (0.5, 2.25), -8, 12.25, "eisen", winkel=26)
    k.b("Head", (-0.5, 0.5), (-11.25, -10.5), (9, 9.75), "klinge")
    krallen(k, "Leg_*F", (1.25, 1.75, 2.25), -4.5, 0, "klinge", laenge=1.25, breite=0.25, neig=35, spitze="klinge_hell")
    krallen(k, "Leg_*B", (1.5, 2.25), 3, 0, "eisen", laenge=0.75, breite=0.5, neig=20)
    k.b("Wing_*", (9.25, 10), (-3, -2), (8.75, 9.5), "klinge", sym=True)
    k.b("Wing_*", (9.5, 9.75), (-3.75, -3), (9, 9.25), "klinge_hell", sym=True)
    zacken(k, "Body", [(2.25, -3.5, 9, 0.75, 2), (1.5, -1.5, 9, 0.5, 1.25)], "eisen", "klinge_hell", sym=True, dreh=(-10, 30, 0))
    zahnrad(k, "Tail3", (0, 11.25, 6.75), 1.75, "yz", farbe="klinge", nabe="eisen", zaehne=10, dicke=0.25)


def _mit(f, extra):
    def g():
        k = f()
        extra(k)
        return k
    g.__name__ = f.__name__
    return g


ALLE = [_mit(gear_owl, _owl_plus), _mit(brass_stag, _stag_plus), _mit(spring_lynx, _lynx_plus),
        _mit(clockwork_griffin, _griffin_plus)]
