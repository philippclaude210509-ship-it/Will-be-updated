"""Wiederverwendbare Körper-Bauarten für die Skizzen (Maße in Einheiten, Raster 0,25).

Alle Bauarten benutzen Farbschlüssel aus der Palette der Kreatur; über p["farben"] lassen
sich die Namen umbiegen. Jede Funktion legt Teile + Gelenke an und gibt wichtige Maße zurück,
damit die Kreatur danach eigene Details (Kristalle, Zahnräder, Risse …) anbauen kann.
"""
import random
import re
from teile import q, auge, seitenauge, bausch


def _f(p, name):
    return p.get("farben", {}).get(name, name)


def risse(k, box, farbe, seed=1, dichte=1.0, seiten="xyzXYZ", laenge=(4, 10)):
    """Leuchtende Risse/Adern auf den Außenflächen eines Quaders (nur Umfärben).
    seiten: x=+X, X=-X, y=+Y(hinten), Y=-Y(vorne), z=oben, Z=unten."""
    rnd = random.Random(seed)
    (x0, x1), (y0, y1), (z0, z1) = box
    flaechen = {"x": (0, x1, (1, 2)), "X": (0, x0, (1, 2)), "y": (1, y1, (0, 2)), "Y": (1, y0, (0, 2)),
                "z": (2, z1, (0, 1)), "Z": (2, z0, (0, 1))}
    lo, hi = [x0, y0, z0], [x1, y1, z1]
    for s in seiten:
        ax, wert, (a, b) = flaechen[s]
        fl = (hi[a] - lo[a]) * (hi[b] - lo[b])
        n = max(1, int(fl / 10 * dichte))
        for _ in range(n):
            pa, pb = q(rnd.uniform(lo[a], hi[a] - 0.25)), q(rnd.uniform(lo[b], hi[b] - 0.25))
            richt = rnd.choice([(1, 0), (0, 1), (-1, 0), (0, -1)])
            for _ in range(rnd.randint(*laenge)):
                c = [0, 0, 0]
                c[a], c[b] = (pa, pa + 0.25), (pb, pb + 0.25)
                c[ax] = (wert - 0.25, wert) if s.islower() else (wert, wert + 0.25)
                k.f(tuple(c[0]), tuple(c[1]), tuple(c[2]), farbe)
                if rnd.random() < 0.3:
                    richt = rnd.choice([(1, 0), (0, 1), (-1, 0), (0, -1)])
                pa = min(max(pa + richt[0] * 0.25, lo[a]), hi[a] - 0.25)
                pb = min(max(pb + richt[1] * 0.25, lo[b]), hi[b] - 0.25)


def zacken(k, part, punkte, farbe, hell=None, sym=False, dreh=(0, 0, 0)):
    """Stacheln/Zacken: punkte = [(x, y, z, breite, höhe), ...] – jede Zacke eigenes schräges Teil."""
    start = len({re.sub(r"[RL]$", "", p) for p in k.parts if p.startswith(f"{part.replace('*', '')}Zacke#")})
    for i, (x, y, z, b, h) in enumerate(punkte):
        name = f"{part.replace('*', '')}Zacke#{start + i + 1}{'*' if sym else ''}"
        k.b(name, (q(x - b / 2), q(x + b / 2)), (q(y - b / 2), q(y + b / 2)), (z, q(z + h * 0.6)), farbe, sym=sym)
        k.b(name, (q(x - b / 4), q(x + b / 4)), (q(y - b / 4), q(y + b / 4)), (q(z + h * 0.6), q(z + h)), hell or farbe, sym=sym)
        if any(dreh):
            k.dreh(name, dreh, um=(x, y, z), eltern=part, sym=sym)


def fluegel(k, name, schulter, spann=6, federn=6, laenge=(2.5, 5), farben=("fluegel", "feder", "feder_spitze"),
            hoch=25, zurueck=10, membran=False, eltern="Root"):
    """Ausgebreiteter Flügel (rechte Seite, gespiegelt): Knochen/Arm nach außen + gefächerte Federn.
    Ganzer Flügel am Pivot um 'hoch' Grad angehoben und 'zurueck' Grad nach hinten geschwenkt."""
    x, y, z = schulter
    fa, fb, fc = farben
    k.b(name, (x, x + spann), (y - 0.5, y + 0.5), (z - 0.25, z + 0.5), fa, sym=True)
    k.b(name, (x + spann - 0.5, x + spann + 0.5), (y - 0.75, y + 0.25), (z - 0.25, z + 0.5), fa, sym=True)
    for i in range(federn):
        fx = q(x + 0.5 + (spann - 0.5) * i / max(federn - 1, 1))
        L = q(laenge[0] + (laenge[1] - laenge[0]) * i / max(federn - 1, 1))
        fn = f"{name.replace('*', '')}Feder#{i+1}*"
        w = 1 if membran else 0.75
        k.b(fn, (fx - w / 2, fx + w / 2), (y, y + L), (z - 0.25 if not membran else z, z + 0.25), fb, sym=True)
        k.b(fn, (fx - w / 2, fx + w / 2), (y + L - 1, y + L), (z - 0.25 if not membran else z, z + 0.25), fc, sym=True)
        ang = -14 + i * (40 / max(federn - 1, 1))
        k.dreh(fn, (0, 0, ang), um=(fx, y, z), eltern=name, sym=True)
    k.pv(f"{name}_Pivot", (x, y, z), eltern, sym=True)
    k.dreh(name, (0, -hoch, zurueck), sym=True)


def laeufer(k, p):
    """Vierbeiner (Hund, Katze, Wolf, Hirsch …)."""
    k.pv("Root", (0, 0, 0), "–")
    F = lambda n: _f(p, n)
    bw = p.get("bw", 2.5)
    by = p.get("by", (-4.5, 5))
    bz = p.get("bz", (4, 8.5))
    lx = p.get("lx", (1.25, 2.5))
    lyF, lyB = p.get("lyF", (-4, -2.75)), p.get("lyB", (3.25, 4.5))
    lz = p.get("lz", bz[0] + 0.75)
    ph = p.get("pfote_h", 1.25)
    hw = p.get("hw", 2.25)
    hy = p.get("hy", (-8, -4.25))
    hz = p.get("hz", (7.5, 11.25))
    sw = p.get("sw", 1.25)
    sy = p.get("sy", (-10, hy[0]))
    sz = p.get("sz", (hz[0], hz[0] + 1.75))
    ox, oy, oh = p.get("ox", (1, 2.5)), p.get("oy", (hy[1] - 1, hy[1])), p.get("oh", 3)
    ax, az = p.get("ax", (0.75, 1.75)), p.get("az", (hz[1] - 1.75, hz[1] - 1))
    # Beine
    for ly, n in ((lyF, "F"), (lyB, "B")):
        leg = "Leg_*" + n
        k.b(leg, lx, ly, (0, lz), F("fell"), sym=True)
        k.b(leg, lx, (ly[1] - 0.25, ly[1]), (ph, lz), F("fell_dunkel"), sym=True)
        k.b(leg, lx, ly, (0, ph), F("pfote"), sym=True)
        k.b(leg, lx, (ly[0] - 0.5, ly[0]), (0, 0.5), F("pfote"), sym=True)
        k.b(leg, (lx[0] + 0.375 - 0.125, lx[0] + 0.5), (ly[0] - 0.5, ly[0] - 0.25), (0, 0.5), F("fell_dunkel"), sym=True)
        k.b(leg, (lx[1] - 0.5, lx[1] - 0.25), (ly[0] - 0.5, ly[0] - 0.25), (0, 0.5), F("fell_dunkel"), sym=True)
    k.b("Leg_*B", (lx[0] - 0.25, lx[1] + 0.25), (lyB[0] - 0.75, lyB[1] + 0.75), (lz - 1.75, bz[0] + 1.5), F("fell"), sym=True)
    k.b("Leg_*F", (lx[0] - 0.25, lx[1] + 0.25), (lyF[0] - 0.25, lyF[1] + 0.25), (lz - 1, bz[0] + 1.5), F("fell"), sym=True)
    # Körper
    k.b("Body", (-bw, bw), by, bz, F("fell"))
    k.e((bw - 0.25, bw), by, (bz[1] - 0.25, bz[1]), sym=True)
    k.e((bw - 0.25, bw), by, (bz[0], bz[0] + 0.25), sym=True)
    k.b("Body", (-bw + 0.25, bw - 0.25), by, (bz[0], bz[0] + 0.5), F("fell_dunkel"))
    if p.get("bauch", True):
        k.b("Body", (-bw + 0.75, bw - 0.75), (by[0] + 0.5, by[1] - 3), (bz[0] - 0.25, bz[0]), F("creme"))
    if p.get("brust", True):
        k.b("Body", (-bw + 0.75, bw - 0.75), (by[0] - 0.25, by[0]), (bz[0] + 0.5, bz[1] - 0.5), F("creme"))
        bausch(k, "Brustfell#1", (0, by[0] - 0.25, bz[0] + 2), (2, 1.75), "-y", F("creme"), rot=(10, 0, 8))
    # Hals
    hals_z = (bz[1] - 2.25, hz[0] + 1.5)
    k.b("Head", (-hw + 0.75, hw - 0.75), (hy[1] - 0.5, by[0] + 2), hals_z, F("fell"))
    if p.get("brust", True):
        k.b("Head", (-hw + 1.25, hw - 1.25), (hy[1] - 0.75, hy[1] - 0.5), hals_z, F("creme"))
    # Kopf
    k.b("Head", (-hw, hw), hy, hz, F("fell"))
    k.e((hw - 0.25, hw), (hy[0], hy[0] + 0.25), hz, sym=True)
    k.b("Head", (-hw, hw), (hy[0], hy[0] + 1.75), (hz[0], hz[0] + 1.25), F("creme"))
    k.b("Head", (-hw + 0.25, hw - 0.25), (hy[1] - 0.25, hy[1]), (hz[1] - 0.5, hz[1]), F("fell_dunkel"))
    k.b("Head", (-sw, sw), sy, sz, F("creme"))
    k.b("Head", (-sw, sw), sy, (sz[1] - 0.25, sz[1]), F("fell"))
    k.b("Head", (-sw, sw), sy, (sz[0], sz[0] + 0.25), F("creme_schatten"))
    k.b("Head", (-0.75, 0.75), (sy[0] - 0.25, sy[0] + 0.5), (sz[1] - 0.75, sz[1] + 0.25), F("nase"))
    k.b("Head", (-0.25, 0.25), (sy[0] - 0.25, sy[0]), (sz[0] + 0.5, sz[1] - 0.75), F("nase"))
    k.b("Head", (-sw + 0.25, sw - 0.25), (sy[0] - 0.25, sy[0]), (sz[0] + 0.25, sz[0] + 0.5), F("nase"))
    auge(k, "Head", ax, az, hy[0], xs=hw, farben=(F("auge"), F("iris"), F("glanz")))
    k.b("Head", (ax[0] - 0.25, ax[1] + 0.25), (hy[0] - 0.25, hy[0]), (az[1], az[1] + 0.25), F("fell_dunkel"), sym=True)
    if p.get("wangen", True):
        k.b("Wangenfell#1*", (hw - 0.25, hw + 0.75), (hy[0] + 1.5, hy[0] + 3), (hz[0], hz[0] + 1.25), F("creme"), sym=True)
        k.dreh("Wangenfell#1*", (0, 15, -12), um=(hw, hy[0] + 2.25, hz[0] + 0.5), eltern="Head", sym=True)
    # Ohren
    k.b("Ear_*", ox, oy, (hz[1] - 0.25, hz[1] + oh * 0.55), F("fell"), sym=True)
    k.b("Ear_*", (ox[0] + 0.25, ox[1] - 0.25), oy, (hz[1] + oh * 0.55, hz[1] + oh * 0.85), F("fell"), sym=True)
    k.b("Ear_*", (ox[0] + 0.5, ox[1] - 0.5), oy, (hz[1] + oh * 0.85, hz[1] + oh), F(p.get("ohr_spitze", "fell_dunkel")), sym=True)
    k.b("Ear_*", (ox[0] + 0.5, ox[1] - 0.5), (oy[0] - 0.25, oy[0]), (hz[1], hz[1] + oh * 0.7), F(p.get("ohr_innen", "creme")), sym=True)
    # Schwanz
    tail = p.get("schwanz", [(1, 0, 3, -0.5, 1.75, "fell"), (1.25, 3, 5.5, -0.75, 1.75, "fell"), (1, 5.5, 7.5, -0.75, 1.25, "fell_dunkel")])
    tz = bz[1] - 1.25
    prev = "Root"
    for i, (w, y0, y1, z0, z1, c) in enumerate(tail):
        nm = "Tail" if i == 0 else f"Tail{i+1}"
        k.b(nm, (-w, w), (by[1] + y0, by[1] + y1), (tz + z0, tz + z1), F(c))
        k.pv(f"{nm}_Pivot", (0, by[1] + y0, tz + (z0 + z1) / 2), prev)
        prev = f"{nm}_Pivot"
    for nm, r in zip(["Tail", "Tail2", "Tail3", "Tail4"], p.get("schwanz_dreh", (-15, 10, 12))):
        if nm in k.parts:
            k.dreh(nm, (r, 0, 0))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, by[0] + 0.5, bz[1] - 1), "Root")
    k.pv("Ear_*_Pivot", ((ox[0] + ox[1]) / 2, (oy[0] + oy[1]) / 2, hz[1]), "Head_Pivot", sym=True)
    k.pv("Leg_*F_Pivot", ((lx[0] + lx[1]) / 2, (lyF[0] + lyF[1]) / 2, bz[0] + 1), "Root", sym=True)
    k.pv("Leg_*B_Pivot", ((lx[0] + lx[1]) / 2, (lyB[0] + lyB[1]) / 2, bz[0] + 1), "Root", sym=True)
    k.dreh("Ear_*", p.get("ohr_dreh", (-8, 12, 0)), sym=True)
    if p.get("kopf_dreh"):
        k.dreh("Head", p["kopf_dreh"])
    return dict(bw=bw, by=by, bz=bz, hw=hw, hy=hy, hz=hz, sy=sy, sz=sz)


def echse(k, p):
    """Echse/Molch/Krokodil: flacher Körper, gespreizte Beine, langer Schwanz aus Segmenten."""
    k.pv("Root", (0, 0, 0), "–")
    F = lambda n: _f(p, n)
    bw, by, bz = p.get("bw", 2.5), p.get("by", (-4, 4)), p.get("bz", (1.5, 4))
    hw, hy, hz = p.get("hw", 2.25), p.get("hy", (-7.5, -3.75)), p.get("hz", (1.75, 4))
    sy = p.get("sy", (hy[0] - 1.5, hy[0]))
    k.b("Body", (-bw, bw), by, bz, F("haut"))
    k.e((bw - 0.25, bw), by, (bz[1] - 0.25, bz[1]), sym=True)
    k.b("Body", (-bw + 0.5, bw - 0.5), (by[0] + 0.25, by[1] - 0.25), (bz[0] - 0.25, bz[0] + 0.25), F("bauch"))
    k.b("Body", (-bw, bw), by, (bz[0], bz[0] + 0.5), F("bauch"))
    # Kopf
    k.b("Head", (-hw, hw), hy, hz, F("haut"))
    k.b("Head", (-hw + 0.25, hw - 0.25), (sy[0], hy[0] + 0.5), (hz[0], hz[0] + (hz[1] - hz[0]) * 0.75), F("haut"))
    k.b("Head", (-hw + 0.25, hw - 0.25), (sy[0], hy[1]), (hz[0], hz[0] + 0.5), F("bauch"))
    k.b("Head", (-hw + 0.25, hw - 0.25), (sy[0], hy[1] - 0.5), (hz[0] + 0.5, hz[0] + 0.75), F("maul"))
    k.b("Head", (-0.75, -0.25), (sy[0], sy[0] + 0.25), (hz[0] + (hz[1] - hz[0]) * 0.5, hz[0] + (hz[1] - hz[0]) * 0.5 + 0.25), F("maul"))
    k.b("Head", (0.25, 0.75), (sy[0], sy[0] + 0.25), (hz[0] + (hz[1] - hz[0]) * 0.5, hz[0] + (hz[1] - hz[0]) * 0.5 + 0.25), F("maul"))
    ex = p.get("ax", (hw - 1, hw))
    ez = p.get("az", (hz[1] - 0.5, hz[1] + 0.5))
    ey = p.get("ay", (hy[0] + 1, hy[0] + 2))
    k.b("Head", ex, ey, ez, F("haut"), sym=True)
    k.b("Head", (ex[1] - 0.25, ex[1] + 0.25 if p.get("glotz", False) else ex[1]), (ey[0] + 0.25, ey[1] - 0.25), (ez[0], ez[1] - 0.25), F("auge"), sym=True)
    k.b("Head", (ex[0], ex[1]), (ey[0] - 0.25, ey[0]), (ez[0], ez[1] - 0.25), F("auge"), sym=True)
    k.b("Head", (ex[1] - 0.25, ex[1]), (ey[0] + 0.25, ey[0] + 0.5), (ez[1] - 0.5, ez[1] - 0.25), F("glanz"), sym=True)
    if p.get("zaehne"):
        n = int((hy[1] - 0.5 - sy[0]) / 0.75)
        for i in range(n):
            yy = q(sy[0] + 0.25 + i * 0.75)
            k.b("Head", (hw - 0.5, hw - 0.25), (yy, yy + 0.25), (hz[0] + 0.5, hz[0] + 1), F("zahn"), sym=True)
    # Beine (gespreizt): Oberschenkel nach außen, Unterschenkel runter, Fuß mit Zehen
    lh = p.get("bein_h", bz[0] + 1)
    for ly, n in ((p.get("lyF", (by[0] + 0.75, by[0] + 2)), "F"), (p.get("lyB", (by[1] - 2, by[1] - 0.75)), "B")):
        leg = "Leg_*" + n
        k.b(leg, (bw - 0.25, bw + 1.75), ly, (lh - 0.75, lh + 0.5), F("haut"), sym=True)
        k.b(leg, (bw + 1, bw + 2), ly, (0.25, lh), F("haut"), sym=True)
        k.b(leg, (bw + 0.75, bw + 2.5), (ly[0] - 0.75, ly[1]), (0, 0.25), F("haut"), sym=True)
        for t, tx in enumerate((bw + 0.75, bw + 1.5, bw + 2.25)):
            k.b(f"Zeh#{n}{t}*", (tx, tx + 0.25), (ly[0] - 1.5, ly[0] - 0.5), (0, 0.25), F(p.get("zeh", "haut")), sym=True)
            k.dreh(f"Zeh#{n}{t}*", (0, 0, (t - 1) * 18), um=(tx + 0.125, ly[0] - 0.5, 0), eltern=leg, sym=True)
        k.pv(f"{leg}_Pivot", (bw, (ly[0] + ly[1]) / 2, lh), "Root", sym=True)
    # Schwanz
    segs = p.get("schwanz", [(1.75, 4, 1.5, 3.5), (1.25, 3.5, 1.5, 3), (0.75, 3, 1.5, 2.5), (0.5, 2.5, 1.5, 2)])
    y = by[1]
    prev = "Root"
    for i, (w, L, z0, z1) in enumerate(segs):
        nm = "Tail" if i == 0 else f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z0, z1), F("haut"))
        k.b(nm, (-w + 0.25, w - 0.25), (y, y + L), (z0 - 0.25, z0), F("bauch"))
        k.pv(f"{nm}_Pivot", (0, y, (z0 + z1) / 2), prev)
        prev = f"{nm}_Pivot"
        y += L
    for nm, r in zip(["Tail", "Tail2", "Tail3", "Tail4", "Tail5"], p.get("schwanz_dreh", (0, 0, 0, 0, 0))):
        if nm in k.parts and any(r if isinstance(r, tuple) else (r,)):
            k.dreh(nm, r if isinstance(r, tuple) else (0, 0, r))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, hy[1], (hz[0] + hz[1]) / 2), "Root")
    k.dreh("Leg_*F", (0, 0, -15), sym=True)
    k.dreh("Leg_*B", (0, 0, 15), sym=True)
    if p.get("kopf_dreh"):
        k.dreh("Head", p["kopf_dreh"])
    return dict(bw=bw, by=by, bz=bz, hw=hw, hy=hy, hz=hz, ende=y)


def vogel(k, p):
    """Aufrechter Vogel (Falke, Eule, Küken)."""
    k.pv("Root", (0, 0, 0), "–")
    F = lambda n: _f(p, n)
    bw, by, bz = p.get("bw", 2.5), p.get("by", (-2.25, 2.25)), p.get("bz", (2, 7))
    hw, hy, hz = p.get("hw", 2.25), p.get("hy", (-2.5, 2)), p.get("hz", (bz[1] - 0.25, bz[1] + 4))
    # Beine + Füße
    beinh = p.get("bein_h", 1)
    k.b("Leg_*", (0.75, 1.5), (-0.5, 0.25), (0.5, bz[0] + 0.5), F("fuss"), sym=True)
    k.b("Leg_*", (0.5, 1.75), (-1.25, 0.5), (0, 0.5), F("fuss"), sym=True)
    for x in ((0.5, 0.75), (1, 1.25), (1.5, 1.75)):
        k.b("Leg_*", x, (-1.5, -1.25), (0, 0.5), F("kralle"), sym=True)
    # Körper
    k.b("Body", (-bw, bw), by, bz, F("koerper"))
    k.e((bw - 0.25, bw), by, (bz[1] - 0.25, bz[1]), sym=True)
    k.e((bw - 0.25, bw), (by[0], by[0] + 0.25), bz, sym=True)
    k.b("Body", (-bw + 0.5, bw - 0.5), (by[0] - 0.25, by[0]), (bz[0] + 0.25, bz[1] - 0.5), F("brust"))
    rnd = random.Random(p.get("seed", 3))
    for z in [q(bz[0] + 0.75 + i * 1.25) for i in range(int((bz[1] - bz[0] - 1.25) / 1.25))]:
        for x0 in (-1.25, 0, 1.25):
            if abs(x0) + 0.5 < bw - 0.5 and rnd.random() < 0.8:
                k.b("Body", (x0 - 0.25, x0 + 0.25), (by[0] - 0.25, by[0]), (z, z + 0.25), F("tupfen"))
                k.b("Body", (x0 - 0.5, x0 - 0.25), (by[0] - 0.25, by[0]), (z + 0.25, z + 0.5), F("tupfen"))
                k.b("Body", (x0 + 0.25, x0 + 0.5), (by[0] - 0.25, by[0]), (z + 0.25, z + 0.5), F("tupfen"))
    for i, (x, z, r) in enumerate(((-0.75, bz[1] - 1.25, (10, 0, 8)), (0.75, bz[0] + 2, (8, 0, -10)))):
        bausch(k, f"Brustfeder#{i+1}", (x, by[0] - 0.25, z), (1.5, 1.25), "-y", F("brust_schatten"), rot=r, dicke=0.5)
    # Kopf
    k.b("Head", (-hw, hw), hy, hz, F("kopf"))
    k.e((hw - 0.25, hw), (hy[0], hy[0] + 0.25), hz, sym=True)
    k.b("Head", (-hw + 0.5, hw - 0.5), (hy[0] - 0.25, hy[0]), (hz[0] + 0.25, hz[0] + 1.75), F(p.get("kehle", "brust")))
    ax, az = p.get("ax", (0.75, 1.75)), p.get("az", (hz[1] - 2, hz[1] - 1))
    if p.get("augenring"):
        k.b("Head", (ax[0] - 0.25, ax[1] + 0.25), (hy[0] - 0.25, hy[0]), (az[0] - 0.25, az[1] + 0.25), F("augenring"), sym=True)
        k.b("Head", ax, (hy[0] - 0.5, hy[0] - 0.25), az, F("auge"), sym=True)
        k.b("Head", ((ax[0] + ax[1]) / 2 - 0.125, (ax[0] + ax[1]) / 2 + 0.375), (hy[0] - 0.5, hy[0] - 0.25), (az[0] + 0.25, az[1] - 0.25), F("pupille"), sym=True)
        k.b("Head", (ax[0], ax[0] + 0.25), (hy[0] - 0.5, hy[0] - 0.25), (az[1] - 0.25, az[1]), F("glanz"), sym=True)
    else:
        auge(k, "Head", ax, az, hy[0], xs=hw, farben=(F("auge"), None, F("glanz")), iris=False)
    k.b("Head", (ax[0] - 0.25, ax[1] + 0.5), (hy[0] - 0.25, hy[0]), (az[1], az[1] + 0.25), F("braue"), sym=True)
    # Schnabel (Haken)
    sl = p.get("schnabel_l", 1.25)
    sz0 = q(az[0] - 1)
    k.b("Head", (-0.75, 0.75), (hy[0] - sl, hy[0]), (sz0, sz0 + 1), F("schnabel"))
    k.b("Head", (-0.5, 0.5), (hy[0] - sl - 0.5, hy[0] - sl + 0.25), (sz0 - 0.5, sz0 + 0.75), F("schnabel"))
    k.b("Head", (-0.25, 0.25), (hy[0] - sl - 0.5, hy[0] - sl), (sz0 - 0.75, sz0 - 0.25), F("schnabel_spitze"))
    k.b("Head", (-0.75, 0.75), (hy[0] - sl, hy[0] - 0.25), (sz0 + 0.75, sz0 + 1), F("schnabel_hell"))
    # Haube/Schopf
    for i, (x, h, r) in enumerate(p.get("schopf", [])):
        nm = f"Schopf#{i+1}"
        k.b(nm, (x - 0.25, x + 0.25), (hy[1] - 1.5, hy[1] - 0.75), (hz[1] - 0.25, hz[1] + h), F("schopf") if i % 2 == 0 else F("schopf_hell"))
        k.dreh(nm, r, um=(x, hy[1] - 1.125, hz[1]), eltern="Head")
    # Flügel (angelegt)
    if p.get("fluegel", "angelegt") == "angelegt":
        wy = (by[0] + 0.25, by[1] + 1.5)
        k.b("Wing_*", (bw, bw + 0.75), wy, (bz[0] + 0.5, bz[1] - 0.25), F("fluegel"), sym=True)
        for i, (c, zz) in enumerate(((F("fluegel_hell"), bz[1] - 1.25), (F("feder"), bz[0] + 2.5), (F("feder_spitze"), bz[0] + 1))):
            k.b("Wing_*", (bw + 0.75, bw + 1), (wy[0] + 0.5 + i * 0.5, wy[1] + i * 0.25), (zz - 0.5, zz + 0.25), c, sym=True)
        for i in range(3):
            fn = f"Schwinge#{i+1}*"
            k.b(fn, (bw + 0.25, bw + 0.75), (wy[1] - 1.5, wy[1] + 1.5 + i * 0.5), (bz[0] + 0.25 + i * 0.5, bz[0] + 0.75 + i * 0.5), F("feder_spitze") if i == 0 else F("feder"), sym=True)
            k.dreh(fn, (-12 - i * 6, 0, 4 + i * 3), um=(bw + 0.5, wy[1] - 1.5, bz[0] + 0.5 + i * 0.5), eltern="Wing_*", sym=True)
        k.pv("Wing_*_Pivot", (bw, (by[0] + by[1]) / 2, bz[1] - 0.5), "Root", sym=True)
        k.dreh("Wing_*", (0, -5, 0), sym=True)
    # Schwanzfedern (gefächert)
    nf = p.get("schwanz_n", 5)
    tl = p.get("schwanz_l", 3)
    for i in range(nf):
        x = q(-1.25 + 2.5 * i / max(nf - 1, 1))
        nm = f"Schwanzfeder#{i+1}"
        k.b(nm, (x - 0.375 + 0.125, x + 0.375 - 0.125 + 0.25), (by[1] - 0.5, by[1] + tl), (bz[0] + 0.25, bz[0] + 0.75), F("feder") if i % 2 else F("fluegel"))
        k.b(nm, (x - 0.25, x + 0.5), (by[1] + tl - 0.75, by[1] + tl), (bz[0] + 0.25, bz[0] + 0.75), F("feder_spitze"))
        k.dreh(nm, (-25, 0, (i - (nf - 1) / 2) * 9), um=(x, by[1] - 0.5, bz[0] + 0.5))
    k.pv("Root", (0, 0, 0), "–")
    k.pv("Head_Pivot", (0, (hy[0] + hy[1]) / 2, hz[0]), "Root")
    k.pv("Leg_*_Pivot", (1.125, -0.125, bz[0] + 0.5), "Root", sym=True)
    if p.get("kopf_dreh"):
        k.dreh("Head", p["kopf_dreh"])
    return dict(bw=bw, by=by, bz=bz, hw=hw, hy=hy, hz=hz)


def skorpion(k, p):
    """Skorpion: Segmentkörper, Scheren, 4 Beinpaare, Schwanz aus 5 Gliedern über dem Rücken + Stachel."""
    k.pv("Root", (0, 0, 0), "–")
    F = lambda n: _f(p, n)
    segs = [(2.5, -4, -0.5), (2.75, -0.5, 1.5), (2.5, 1.5, 3.5), (2.25, 3.5, 5.25)]
    for i, (w, y0, y1) in enumerate(segs):
        k.b("Body", (-w, w), (y0, y1), (2, 4), F("panzer"))
        k.b("Body", (-w + 0.5, w - 0.5), (y0 + 0.25, y1 - 0.25), (4, 4.25), F("panzer_hell"))
        k.b("Body", (-w, w), (y1 - 0.25, y1), (2, 4), F("panzer_dunkel"))
        k.b("Body", (-w + 0.25, w - 0.25), (y0, y1), (1.75, 2), F("panzer_dunkel"))
    k.b("Body", (-1.75, 1.75), (-4.25, -4), (2.25, 3.75), F("panzer"))
    for x in ((0.5, 1.25), (1.5, 2)):
        k.b("Body", x, (-4.25, -4), (3, 3.5), F("auge"), sym=True)
    k.b("Body", (0.25, 0.75), (-3, -2.5), (4.25, 4.75), F("auge"), sym=True)
    k.b("Body", (-1, -0.25), (-4.75, -4), (2.25, 3), F("panzer_dunkel"))
    k.b("Body", (0.25, 1), (-4.75, -4), (2.25, 3), F("panzer_dunkel"))
    # Beine
    for i, y in enumerate((-2.75, -1, 0.75, 2.5)):
        leg = f"Leg_*{i+1}"
        k.b(leg, (2.25, 4.5), (y - 0.375, y + 0.375), (3, 4), F("panzer"), sym=True)
        k.b(leg, (4.5, 5.25), (y - 0.375, y + 0.375), (0.5, 4), F("panzer"), sym=True)
        k.b(leg, (4.5, 5.25), (y - 0.375, y + 0.375), (2, 2.25), F("panzer_dunkel"), sym=True)
        k.b(leg, (4.5, 5.25), (y - 0.375, y + 0.375), (0, 0.5), F("panzer_dunkel"), sym=True)
        k.pv(f"{leg}_Pivot", (2.5, y, 3.5), "Root", sym=True)
        k.dreh(leg, (0, -10, (-20, -7, 7, 20)[i]), sym=True)
    # Scheren
    k.b("Arm_*", (2, 4.25), (-4.5, -3.25), (2.5, 3.5), F("panzer"), sym=True)
    k.b("Arm_*", (3.5, 5), (-7, -4.5), (2.25, 3.5), F("panzer"), sym=True)
    k.b("Claw_*", (3, 6), (-9.75, -7), (1.5, 4), F("panzer"), sym=True)
    k.b("Claw_*", (3, 6), (-9.75, -7), (3.75, 4), F("panzer_hell"), sym=True)
    k.b("Claw_*", (4, 6), (-11.5, -9.75), (3, 4), F("panzer"), sym=True)
    k.b("Claw_*", (3.25, 4.5), (-11, -9.75), (1.5, 2.25), F("panzer"), sym=True)
    k.b("Claw_*", (4, 4.5), (-11.75, -11.25), (2.5, 3.25), F("panzer_dunkel"), sym=True)
    k.pv("Arm_*_Pivot", (2.25, -3.75, 3), "Root", sym=True)
    k.pv("Claw_*_Pivot", (4.25, -7, 2.75), "Arm_*_Pivot", sym=True)
    k.dreh("Arm_*", (0, 0, -12), sym=True)
    k.dreh("Claw_*", (-10, 0, 8), sym=True)
    # Schwanz: 5 Glieder + Stachel, Kette nach oben eingerollt
    y, z, prev = 5.25, 3, "Root"
    for i, (w, L) in enumerate(((1.25, 2), (1.125, 2), (1, 2), (1, 1.75), (0.875, 1.75))):
        nm = f"Tail{i+1}"
        k.b(nm, (-w, w), (y, y + L), (z - w, z + w), F("panzer"))
        k.b(nm, (-w + 0.25, w - 0.25), (y + 0.25, y + L - 0.25), (z + w, z + w + 0.25), F("panzer_hell"))
        k.b(nm, (-w, w), (y + L - 0.25, y + L), (z - w, z + w), F("panzer_dunkel"))
        k.pv(f"{nm}_Pivot", (0, y, z), prev)
        k.dreh(nm, ((22, 30, 36, 40, 38)[i], 0, 0))
        prev = f"{nm}_Pivot"
        y += L
    k.b("Stinger", (-1, 1), (y, y + 1.75), (z - 1, z + 0.75), F("gift"))
    k.b("Stinger", (-0.5, 0.5), (y + 1.75, y + 2.5), (z - 0.75, z), F("gift"))
    k.b("Stinger", (-0.25, 0.25), (y + 2.5, y + 3), (z - 1.25, z - 0.5), F("gift_hell"))
    k.pv("Stinger_Pivot", (0, y, z), prev)
    k.dreh("Stinger", (25, 0, 0))
    k.pv("Root", (0, 0, 0), "–")


def humanoid(k, p):
    """Großer Zweibeiner (Golem, Koloss, Titan): Beine, breiter Torso, lange Arme mit Fäusten, kleiner Kopf."""
    k.pv("Root", (0, 0, 0), "–")
    F = lambda n: _f(p, n)
    s = p.get("s", 1.0)
    S = lambda v: q(v * s)
    # Beine
    k.b("Leg_*", (S(1), S(3.25)), (S(-1.25), S(1.25)), (S(0.75), S(5.5)), F("stein"), sym=True)
    k.b("Leg_*", (S(0.75), S(3.5)), (S(-2), S(1.5)), (0, S(1)), F("stein_dunkel"), sym=True)
    k.b("Leg_*", (S(0.75), S(3.5)), (S(-1.5), S(1.5)), (S(3), S(3.75)), F("stein_dunkel"), sym=True)
    k.pv("Leg_*_Pivot", (S(2.125), 0, S(5.5)), "Root", sym=True)
    # Becken + Torso
    k.b("Body", (S(-3), S(3)), (S(-1.5), S(1.5)), (S(5), S(7)), F("stein_dunkel"))
    k.b("Body", (S(-4), S(4)), (S(-2.25), S(2.25)), (S(7), S(12)), F("stein"))
    k.b("Body", (S(-4.5), S(4.5)), (S(-2), S(2)), (S(9), S(12.25)), F("stein"))
    k.b("Body", (S(-3), S(3)), (S(-2.5), S(-2.25)), (S(7.5), S(11.5)), F("stein_hell"))
    # Schultern
    k.b("Schulter_*", (S(3.75), S(6.25)), (S(-2), S(2)), (S(10.5), S(13)), F("stein"), sym=True)
    k.b("Schulter_*", (S(4), S(6)), (S(-1.75), S(1.75)), (S(13), S(13.5)), F("stein_hell"), sym=True)
    k.dreh("Schulter_*", (0, -8, 0), um=(S(4), 0, S(12)), sym=True)
    # Arme + Fäuste
    k.b("Arm_*", (S(4.5), S(6.5)), (S(-1.25), S(1.25)), (S(6.5), S(10.5)), F("stein"), sym=True)
    k.b("Arm_*", (S(4.25), S(6.75)), (S(-1.5), S(1.5)), (S(6.75), S(7.25)), F("stein_dunkel"), sym=True)
    k.b("Hand_*", (S(4.25), S(7)), (S(-1.75), S(1.75)), (S(3.5), S(6.5)), F("stein"), sym=True)
    k.b("Hand_*", (S(4.25), S(5)), (S(-2), S(1.5)), (S(4), S(6)), F("stein_dunkel"), sym=True)
    for zz in (S(4.25), S(5.25)):
        k.b("Hand_*", (S(4.25), S(7)), (S(-2), S(-1.75)), (zz, zz + S(0.5)), F("stein_hell"), sym=True)
    k.pv("Arm_*_Pivot", (S(5.5), 0, S(11)), "Root", sym=True)
    k.pv("Hand_*_Pivot", (S(5.5), 0, S(6.5)), "Arm_*_Pivot", sym=True)
    k.dreh("Arm_*", (-6, -8, 0), sym=True)
    k.dreh("Hand_*", (-10, 0, 0), sym=True)
    # Kopf
    k.b("Head", (S(-1.75), S(1.75)), (S(-2.25), S(1)), (S(12), S(14.75)), F("stein"))
    k.b("Head", (S(-1.75), S(1.75)), (S(-2.5), S(-2.25)), (S(13.5), S(14)), F("stein_dunkel"))
    k.b("Head", (S(0.5), S(1.5)), (S(-2.5), S(-2.25)), (S(12.75), S(13.25)), F("auge"), sym=True)
    k.pv("Head_Pivot", (0, S(-0.5), S(12)), "Root")
    k.pv("Root", (0, 0, 0), "–")
    return S


# ----------------------------------------------------------------------
# Angriffs-Details (für die gefährlichen Kreaturen)
# ----------------------------------------------------------------------
def krallen(k, part, xs, y, z, farbe, laenge=1.0, breite=0.5, neig=35, sym=True, spitze=None):
    """Krallen vorne an einer Pfote: ragen von y nach vorne (−Y) und biegen sich nach unten."""
    for i, x in enumerate(xs):
        nm = f"Kralle#{part.replace('*', '')}{i}{'*' if sym else ''}"
        k.b(nm, (x, x + breite), (y - laenge, y), (z, z + 0.5), farbe, sym=sym)
        k.b(nm, (x + 0.125 - 0.125, x + 0.25), (y - laenge - 0.25 - 0.25, y - laenge), (z, z + 0.25), spitze or farbe, sym=sym)
        k.dreh(nm, (neig, 0, 0), um=(x + breite / 2, y, z + 0.25), eltern=part, sym=sym)


def braue(k, part, x, y, z, farbe, winkel=24, dicke=0.5, tiefe=0.5):
    """Wütende Braue über dem Auge (innen tief, außen hoch), beidseitig."""
    nm = f"Braue#{part}*"
    k.b(nm, x, (y - tiefe, y), (z, z + dicke), farbe, sym=True)
    k.dreh(nm, (0, -winkel, 0), um=((x[0] + x[1]) / 2, y, z), eltern=part, sym=True)


def fangzahn(k, part, x, y, z, laenge, farbe, spitze=None, breite=0.5):
    """Reißzahn nach unten (beidseitig): oben bei z, Länge nach unten."""
    k.b(part, (x, x + breite), (y, y + 0.5), (z - laenge * 0.7, z), farbe, sym=True)
    k.b(part, (x, x + 0.25), (y, y + 0.25), (z - laenge, z - laenge * 0.7), spitze or farbe, sym=True)
