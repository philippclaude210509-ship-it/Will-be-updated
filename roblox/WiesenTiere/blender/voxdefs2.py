"""
Welt 5 bis 8 (Sumpf, Vulkan, Eis, Uhrwerk): Form aus den Umrissen der Vorlage (hulltiere.py),
Teile und Gelenke je Tier.
"""

import numpy as np

from hulltiere import Hull, hexpal  # noqa: F401


def tail_chain(h, f0, f1, n, z_piv, parent="Koerper", zr=(0, None)):
    """Schwanz von f0 bis f1 in n Glieder (Schwanz, Schwanz2 ...)."""
    step = (f1 - f0) / n
    prev = parent
    for i in range(n):
        a, b = int(round(f0 + i * step)), int(round(f0 + (i + 1) * step)) if i < n - 1 else None
        nm = "Schwanz" if i == 0 else f"Schwanz{i + 1}"
        zp = z_piv(a) if callable(z_piv) else z_piv
        h.part(nm, prev, (h.C, a, zp), f=(a, b), z=zr)
        prev = nm


# ================================================================== Sumpf
def mire_newt():
    h = Hull("MireNewt", 20, 3.0, back=False)
    o = [(0, 7.5), (10, 8.5), (36, 8.5), (48, 5), (61, 1.2)]
    h.top(o, z=(12, None))
    h.top(o, z=(0, 12), skip_f=((9, 20), (27, 38)))
    h.round(z=(6, None), p=2.5, nur_oben=True)
    m = h.build()
    h.legs(12, outside=8.5, pivot_c=7.5, pivot_z=9)
    h.part("Kopf", "Koerper", (h.C, 11, 12), f=(0, 11), z=(7, None))
    h.part("Maul", "Kopf", (h.C, 9, 13), f=(0, 9), z=(11, 13), only="Kopf")
    tail_chain(h, 37, 61, 2, lambda f: 11 if f < 45 else 10)
    return h.fertig()


def wisp_toad():
    h = Hull("WispToad", 16, 4.0, typ="huepfer", rob=0.4)
    h.top([(0, 7), (26, 7)], z=(0, 10), skip_f=((3, 11), (14, 26)))
    h.round(f=(0, None), z=(8, 16), p=2.5, nur_oben=True)
    h.erode(z=(17, None))
    h.cut(f=(8, None), z=(15, 17))
    m = h.build()
    h.part("Flamme", "Koerper", (h.C, 14, 17), z=(17, None))
    h.legs(10, outside=7, pivot_c=6, pivot_z=8)
    h.part("Kopf", "Koerper", (h.C, 10, 11), f=(0, 10), z=(9, 17))
    h.part("Maul", "Kopf", (h.C, 7, 12), f=(0, 7), z=(9, 12), only="Kopf")
    return h.fertig()


def shadow_alligator():
    h = Hull("ShadowAlligator", 12, 4.0, gleich=True)
    o = [(0, 3.5), (7, 4.5), (10, 5.5), (13, 6.5), (24, 6), (30, 3.5), (35, 1.5)]
    h.top(o, z=(5, None))
    h.top(o, z=(0, 5), skip_f=((10, 17), (18, 25)))
    h.top([(0, 4), (35, 4)], z=(0, 5), skip_f=((10, 16), (19, 25)))
    h.round(z=(4, None), p=2.5, nur_oben=True)
    h.restore(c=(4, 6), f=(10, None), z=(9, None))
    h.restore(c=(8, 10), f=(10, None), z=(9, None))
    m = h.build()
    h.legs(5, outside=4, pivot_c=4.5, pivot_z=5)
    h.part("Kopf", "Koerper", (h.C, 10, 7), f=(0, 10), z=(4, None))
    h.part("Maul", "Kopf", (h.C, 9, 6), f=(0, 9), z=(4, 6), only="Kopf")
    tail_chain(h, 24, 35, 3, lambda f: 7 if f < 28 else 6)
    return h.fertig()


def swamp_basilisk():
    h = Hull("SwampBasilisk", 16, 6.0, gleich=True)
    h.top([(0, 2.5), (5, 3), (6, 7), (9, 7), (10, 4.5), (20, 4), (33, 1)], z=(9, None))
    o = [(0, 3), (7, 5), (20, 5), (26, 3), (33, 1)]
    h.top(o, z=(4, 9))
    h.top(o, z=(0, 4), skip_f=((5, 12), (13, 20)))
    h.top([(0, 3.5), (33, 3.5)], z=(0, 4), skip_f=((5, 11), (14, 20)))
    h.round(f=(10, None), z=(3, 12), p=2.5, nur_oben=True)
    m = h.build()
    h.legs(4, outside=3.5, pivot_c=3.5, pivot_z=6)
    h.part("Kopf", "Koerper", (h.C, 9, 10), f=(0, 10), z=(9, None))
    h.part("Maul", "Kopf", (h.C, 4, 11), f=(0, 4), z=(9, 11), only="Kopf")
    tail_chain(h, 22, 33, 3, lambda f: 6 if f < 26 else 5)
    return h.fertig()


# ================================================================== Vulkan
def ember_salamander():
    h = Hull("EmberSalamander", 12, 3.5, back=False)
    o = [(0, 4), (8, 5), (10, 7), (29, 7), (32, 4), (42, 1)]
    h.top(o, z=(4, None))
    h.top(o, z=(0, 4), skip_f=((7, 14), (19, 26)))
    h.top([(0, 5), (42, 5)], z=(0, 4), skip_f=((7, 14), (19, 26)))
    h.round(z=(3, None), p=2.5, nur_oben=True)
    h.restore(c=(8, 12), f=(10, 32), z=(9, None))
    h.cut(c=(5, 15), z=(0, 3))
    m = h.build()
    h.legs(4, outside=5, pivot_c=5, pivot_z=5)
    h.part("Kopf", "Koerper", (h.C, 9, 7), f=(0, 9), z=(3, None))
    h.part("Maul", "Kopf", (h.C, 8, 6), f=(0, 8), z=(3, 6), only="Kopf")
    tail_chain(h, 30, 42, 2, 6)
    return h.fertig()


def leg_beams(h, fs, top, knee, foot, thick, pal=None, z_piv=None, parent="Koerper", splay=1.5):
    """Gliederbeine als schräge Balken (Spinnentiere): top/knee/foot = (Abstand zur Mitte, z).
    fs = Tiefen der Beinpaare von vorne nach hinten."""
    m = h.m
    pal = pal or h.pal
    n = len(fs)
    for side, s in (("R", -1), ("L", 1)):
        for i, f in enumerate(fs):
            nm = f"Bein{i + 1}{side}"
            df = (i - (n - 1) / 2) * splay
            m.part = nm
            a = (h.C + s * top[0], f, top[1])
            b = (h.C + s * knee[0], f + df * 0.6, knee[1])
            c = (h.C + s * foot[0], f + df, foot[1])
            m.beam(a, b, thick, pal)
            m.beam(b, c, thick, pal)
            m.joint(nm, parent, (a[0], a[1], a[2] if z_piv is None else z_piv), ((i + (side == "L")) % 2) * 0.5)
    m.part = "Koerper"


def ash_scorpion():
    h = Hull("AshScorpion", 30, 6.0, typ="achtbeiner")
    C = h.C
    h.cut(f=(13, None), z=(0, 10))                 # Beine kommen als Balken
    h.top([(13, 9), (h.D, 9)], z=(9, 16))           # Rumpf hinter den Scheren
    h.top([(0, 4.5), (h.D, 4.5)], z=(16, None))     # Schwanz

    def arm(dc, f, z):  # Kopf, Scherenarm (schräg) und Schere
        if dc <= 9 and f >= 7:
            return True
        if 11 <= dc <= 25 and f <= 9 and z < 10:
            return True
        t = np.clip(((dc - 9) * 9 + (13 - f) * 7) / (9 * 9 + 7 * 7), 0, 1)
        return np.hypot(dc - (9 + 9 * t), f - (13 - 7 * t)) < 2.8 and 5 <= z < 13
    h.keep(arm, f=(0, 14))
    m = h.build()
    lo, hi = int(C - 9), int(C + 9) + 1
    h.part("SchereR", "Koerper", (C - 9, 12, 12), c=(0, lo), f=(0, 14))
    h.part("SchereL", "Koerper", (C + 9, 12, 12), c=(hi, None), f=(0, 14))
    h.part("Schwanz", "Koerper", (C, 31, 15), f=(28, None), z=(16, 22))
    h.part("Schwanz2", "Schwanz", (C, 33, 22), f=(28, None), z=(22, None))
    h.part("Schwanz3", "Schwanz2", (C, 28, 27), f=(23, 28), z=(22, None))
    h.part("Stachel", "Schwanz3", (C, 23, 26), f=(0, 23), z=(17, None))
    leg_beams(h, (15, 20, 25, 30), top=(8, 10), knee=(21, 8), foot=(16, 0.6), thick=2.4, z_piv=10, splay=3)
    return h.fertig()


def magma_golem():
    h = Hull("MagmaGolem", 30, 10.0, typ="zweibeiner")
    C = h.C
    # Die Seitenansicht zeigt einen Schritt (Arm und Bein vorne). Für die Grundhaltung wird die Tiefe
    # deshalb aus Rumpf-, Kopf-, Arm- und Beinmaßen der Vorlage gesetzt statt aus dem Seitenumriss.
    h.occ = h.F[:, None, :].repeat(h.D, 1)

    def tiefe(dc, f, z):
        if dc > 9.5 and z < 27:                        # Arme
            return 6 <= f <= 17
        if z < 8:                                      # Beine
            return 10 <= f <= 19
        if z >= 24 and dc <= 5.5:                      # Kopf (vorgestreckt)
            return 2 <= f <= 12
        return 5 <= f <= 21 - max(0, z - 22) * 0.5     # Rumpf, oben etwas schmaler
    h.keep(tiefe)
    h.round(f=(0, None), z=(8, None), p=3, nur_oben=True)
    m = h.build()
    h.part("BeinR", "Koerper", (C - 4.5, 16, 8), c=(0, int(C)), z=(0, 8))
    h.part("BeinL", "Koerper", (C + 4.5, 16, 8), c=(int(C), None), z=(0, 8))
    m.joints["BeinL"]["phase"] = 0.5
    h.part("ArmR", "Koerper", (C - 11, 10, 24), c=(0, int(C - 9.5)), z=(0, 27))
    h.part("ArmL", "Koerper", (C + 11, 10, 24), c=(int(C + 9.5) + 1, None), z=(0, 27), phase=0.5)
    h.part("Kopf", "Koerper", (C, 7, 24), c=(int(C - 5), int(C + 5) + 1), f=(0, 11), z=(23, None))
    return h.fertig()


def ember_phoenix_chick():
    h = Hull("EmberPhoenixChick", 24, 4.0, typ="vogel", gleich=True)
    C = h.C

    def form(dc, f, z):
        if dc > 7:                       # Flügel: dünn, an der Körperseite
            return 8 <= f <= 15 and z >= 6
        if f > 15 and z < 11:            # Schwanzfedern: schmal
            return dc <= 3.5
        return True
    h.keep(form)
    h.round(f=(0, None), z=(3, None), p=3, nur_oben=True)
    m = h.build()
    h.part("FluegelR", "Koerper", (C - 7, 10, 14), c=(0, int(C - 7)))
    h.part("FluegelL", "Koerper", (C + 7, 10, 14), c=(int(C + 7) + 1, None), phase=0.0)
    h.part("BeinR", "Koerper", (C - 3, 9, 3), c=(0, int(C)), z=(0, 3))
    h.part("BeinL", "Koerper", (C + 3, 9, 3), c=(int(C), None), z=(0, 3), phase=0.5)
    h.part("Schwanz", "Koerper", (C, 16, 7), f=(16, None), z=(2, 11))
    h.part("Kopf", "Koerper", (C, 9, 15), z=(15, None))
    h.part("Schnabel", "Kopf", (C, 4, 18), f=(0, 4), z=(15, 21), only="Kopf")
    return h.fertig()


# ================================================================== Eis
def ice_penguin():
    h = Hull("IcePenguin", 26, 5.0, typ="vogel")
    C = h.C

    def form(dc, f, z):
        if dc > 8:                       # Flossen: flach an der Seite
            return 7 <= f <= 13
        if f < 3.5:                      # Schnabel
            return dc <= 2 and 14 <= z <= 19
        if f > 17:                       # Eiskristalle am Rücken, Schwanz
            return dc <= 5
        return True
    h.keep(form)
    h.round(f=(3, 18), z=(2, None), p=3, nur_oben=True)
    m = h.build()
    m.kann_fliegen = False
    m.bg_thr = 6  # heller Bauch liegt nah am Hintergrund
    h.part("FluegelR", "Koerper", (C - 8, 10, 16), c=(0, int(C - 8)))
    h.part("FluegelL", "Koerper", (C + 8, 10, 16), c=(int(C + 8) + 1, None))
    h.part("BeinR", "Koerper", (C - 4, 9, 2), c=(0, int(C)), z=(0, 2))
    h.part("BeinL", "Koerper", (C + 4, 9, 2), c=(int(C), None), z=(0, 2), phase=0.5)
    h.part("Schwanz", "Koerper", (C, 18, 5), f=(18, None), z=(0, 8))
    h.part("Kopf", "Koerper", (C, 10, 16), z=(16, None))
    h.part("Schnabel", "Kopf", (C, 4, 17), f=(0, 4), z=(14, 20), only="Kopf")
    return h.fertig()


def legs4(h, fv, fh, z_top, pivot_z, dc_min=0.0, phase=True):
    """Vier Beine als feste Tiefenbereiche (für Vorlagen, in denen der Umriss die Lücken füllt)."""
    C = h.C
    for nm, fr, side in (("BeinVR", fv, -1), ("BeinVL", fv, 1), ("BeinHR", fh, -1), ("BeinHL", fh, 1)):
        c = (0, int(C)) if side < 0 else (int(np.ceil(C)), None)
        ph = 0.0 if nm in ("BeinVR", "BeinHL") else 0.5
        h.part(nm, "Koerper", (C + side * max(dc_min, 2.0), (fr[0] + fr[1]) / 2, pivot_z), c=c, f=fr, z=(0, z_top),
               phase=ph if phase else 0.0)


def snow_leopard():
    h = Hull("SnowLeopard", 20, 6.0)
    C = h.C
    q = h.quader
    # Rumpf, Schultern, Hals, Brustfell
    q("Koerper", dc=(0, 5.5), f=(11, 31), z=(9, 17))
    q("Koerper", dc=(0, 5.5), f=(10, 16), z=(9, 18))
    q("Koerper", dc=(0, 4.5), f=(7, 12), z=(11, 18))
    q("Koerper", dc=(0, 1.5), f=(9, 12), z=(6, 10))
    # Beine (vorne Säule + Pfote, hinten Oberschenkel + Unterschenkel + Pfote)
    for nm, fr, ztop in (("BeinV*", (10, 15), 10), ("BeinH*", (25, 31), 7)):
        q(nm, dc=(1.5, 5.5), f=fr, z=(0, ztop), pivot=(3.5, (fr[0] + fr[1]) / 2, 10 if ztop == 10 else 13),
          phase=0.0 if nm.startswith("BeinV") else 0.5)
        q(nm, dc=(1.5, 5.5), f=(fr[0] - 1, fr[1] + 1), z=(0, 2))
    q("BeinH*", dc=(1.5, 5.5), f=(24, 31), z=(6, 15))
    # Kopf mit Wangenfell, Schnauze, Ohren
    q("Kopf", dc=(0, 4.5), f=(2, 10), z=(12, 20), pivot=(C, 10, 15))
    q("Kopf", dc=(0, 5.5), f=(6, 10), z=(11, 17))
    q("Kopf", dc=(0, 2.5), f=(0, 3), z=(13, 17))
    q("Ohr*", dc=(2.5, 4.5), f=(5, 8), z=(20, 22), parent="Kopf", pivot=(3.5, 6.5, 20))
    q("Maul", dc=(0, 2.5), f=(0, 4), z=(12, 13), parent="Kopf", pivot=(C, 4, 13))
    # Schwanz: geschwungen nach unten und hinten, Spitze leicht hoch
    q("Schwanz", dc=(0, 1.5), f=(30, 33), z=(10, 16), pivot=(C, 31, 14))
    q("Schwanz", dc=(0, 1.5), f=(32, 36), z=(6, 11))
    q("Schwanz", dc=(0, 1.5), f=(35, 40), z=(4, 8))
    q("Schwanz2", dc=(0, 1.5), f=(39, 43), z=(5, 9), parent="Schwanz", pivot=(C, 39, 7))
    m = h.bauen()
    m.bg_thr = 5
    return m


def glacier_mammoth():
    h = Hull("GlacierMammoth", 30, 12.0)
    C = h.C
    q = h.quader
    # Rumpf mit Buckel und Fell-Fransen
    q("Koerper", dc=(0, 9.5), f=(19, 42), z=(9, 24))
    q("Koerper", dc=(0, 8.5), f=(20, 35), z=(24, 29))
    q("Koerper", dc=(0, 8.5), f=(35, 42), z=(24, 25))
    q("Koerper", dc=(0, 9.5), f=(26, 34), z=(7, 9))
    # Beine (Säulen)
    q("BeinV*", dc=(2.5, 8.5), f=(19, 26), z=(0, 9), pivot=(5.5, 22.5, 10), phase=0.0)
    q("BeinH*", dc=(2.5, 8.5), f=(34, 41), z=(0, 9), pivot=(5.5, 37.5, 10), phase=0.5)
    # Kopf, Stirn, große Ohren
    q("Kopf", dc=(0, 5.5), f=(10, 20), z=(15, 29), pivot=(C, 18, 20))
    q("Kopf", dc=(0, 4.5), f=(9, 11), z=(17, 25))
    q("Ohr*", dc=(5.5, 9.5), f=(16, 19), z=(16, 27), parent="Kopf", pivot=(5.5, 17.5, 24))
    # Rüssel in zwei Gliedern
    q("Ruessel", dc=(0, 2.5), f=(10, 13), z=(9, 16), parent="Kopf", pivot=(C, 11.5, 16))
    q("Ruessel2", dc=(0, 2.5), f=(10, 14), z=(4, 9), parent="Ruessel", pivot=(C, 12, 9))
    q("Ruessel2", dc=(0, 2.5), f=(13, 16), z=(3, 6))
    # Schwanz
    q("Schwanz", dc=(0, 1.5), f=(42, 45), z=(7, 12), pivot=(C, 42, 12))
    m = h.bauen()
    m.bg_thr = 8
    # Stoßzähne (geschwungene Eisbalken) am Kopf
    m.part = "Kopf"
    TUSK = hexpal("#9fdcf2", "#c8efff", "#6fb9dc")
    for s in (-1, 1):
        a = (C + s * 4.5, 12.5, 12.5)
        b = (C + s * 9.5, 5.0, 11.0)
        c2 = (C + s * 11.5, 1.5, 15.0)
        e = (C + s * 11.5, 2.0, 21.0)
        m.beam(a, b, 2.4, TUSK)
        m.beam(b, c2, 2.4, TUSK)
        m.beam(c2, e, 2.2, TUSK)
    m.part = "Koerper"
    return m


def polar_wyvern():
    h = Hull("PolarWyvern", 30, 9.0, typ="vogel")
    C = h.C
    q, b = h.quader, h.band
    # Rumpf (schräg aufgerichtet), Brust, Bauch
    q("Koerper", dc=(0, 5.5), f=(12, 20), z=(10, 20))
    q("Koerper", dc=(0, 6.5), f=(13, 18), z=(15, 20))
    b("Koerper", (16, 15), (25, 9), 7, dc=(0, 5.0))
    q("Koerper", dc=(0, 3.5), f=(14, 19), z=(6, 10))
    # Hals und Kopf mit Schnauze, Hörnern, Stacheln
    b("Hals", (14, 19), (10, 25), 4, dc=(0, 3.0), pivot=(C, 14, 19))
    q("Kopf", dc=(0, 4.0), f=(4, 12), z=(21, 28), parent="Hals", pivot=(C, 10, 24))
    q("Kopf", dc=(0, 3.0), f=(0, 5), z=(20, 26))
    q("Maul", dc=(0, 3.0), f=(0, 6), z=(20, 22), parent="Kopf", pivot=(C, 6, 22))
    b("Horn*", (9, 27), (12, 33), 1.6, dc=(2.5, 4.5), parent="Kopf", pivot=(3.5, 10, 27))
    q("Kopf", dc=(0, 1.0), f=(7, 10), z=(28, 30))
    # Flügel = Arme: Oberarm nach außen, Flughaut als schräges Band, Krallen am Boden
    b("Fluegel*", (15, 17), (14, 20), 3, dc=(5.5, 9.5), dc1=(12.5, 16.5), pivot=(6, 15, 18))
    b("Fluegel*", (10, 4), (33, 21), 6, dc=(9.5, 13.5), dc1=(13.5, 17.5))
    b("Fluegel*", (14, 19), (10, 2), 2.5, dc=(13.5, 16.5), dc1=(11.5, 14.5))
    q("Fluegel*", dc=(11.5, 14.5), f=(8, 12), z=(0, 2))
    # Hinterbeine: Oberschenkel, Unterschenkel, Fuß
    q("BeinR", dc=None, c=(int(C - 7.5), int(C - 3.5)), f=(19, 26), z=(4, 11), pivot=(C - 5.5, 22, 10))
    q("BeinL", dc=None, c=(int(C + 3.5), int(C + 7.5)), f=(19, 26), z=(4, 11), pivot=(C + 5.5, 22, 10), phase=0.5)
    for nm, cr in (("BeinR", (int(C - 7.5), int(C - 3.5))), ("BeinL", (int(C + 3.5), int(C + 7.5)))):
        q(nm, c=cr, f=(18, 22), z=(0, 5))
        q(nm, c=cr, f=(14, 23), z=(0, 2))
    # Schwanz mit Eisspitze
    b("Schwanz", (25, 10), (34, 7), 3.5, dc=(0, 2.0), pivot=(C, 25, 10))
    b("Schwanz2", (34, 7), (46, 5), 2.5, dc=(0, 1.5), parent="Schwanz", pivot=(C, 34, 7))
    m = h.bauen()
    m.bg_thr = 8
    return m


def gear_owl():
    h = Hull("GearOwl", 30, 7.0, typ="vogel")
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: Brustplatte vorn, Bauch unten schmaler
    q("Koerper", dc=(0, 6.5), f=(3, 18), z=(7, 19))
    q("Koerper", dc=(0, 5.5), f=(4, 16), z=(4, 7))
    q("Koerper", dc=(0, 5.0), f=(2, 4), z=(8, 18))
    # Kopf: Block mit Brillen-Augen, Schnabel, Ohrbüscheln
    q("Kopf", dc=(0, 7.5), f=(2, 14), z=(19, 28), pivot=(C, 9, 19))
    q("Kopf", dc=(0, 6.5), f=(3, 13), z=(28, 29))
    q("Kopf", dc=(1.0, 5.5), f=(0, 2), z=(20, 25))
    q("Kopf", dc=(0, 1.0), f=(0, 2), z=(17, 21))
    q("Kopf", dc=(5.5, 9.5), f=(6, 9), z=(28, 30))
    q("Kopf", dc=(7.5, 10.5), f=(6, 9), z=(30, 31))
    # Flügel: dicke Zahnrad-Platten seitlich
    q("Fluegel*", dc=(6.5, 10.5), f=(5, 17), z=(6, 19), pivot=(6.5, 9, 18))
    q("Fluegel*", dc=(6.5, 9.5), f=(8, 18), z=(4, 6))
    # Beine und Krallenfüße
    q("Bein*", dc=(3.5, 5.5), f=(10, 13), z=(2, 5), pivot=(4.5, 11.5, 5))
    q("Bein*", dc=(2.5, 6.5), f=(8, 14), z=(0, 2))
    for d0 in (2.5, 4.0, 5.5):
        q("Bein*", dc=(d0, d0 + 1), f=(5, 8), z=(0, 1))
    # Schwanz: schräge Federbalken nach hinten unten
    b("Schwanz", (16, 12), (26, 3), 3, dc=(0, 3.5), pivot=(C, 16, 12))
    # Aufzieh-Schlüssel am Rücken
    q("Schluessel", dc=(0, 0.5), f=(17, 20), z=(14, 16), pivot=(C, 18, 15))
    q("Schluessel", dc=(0, 0.5), f=(19, 23), z=(15, 22))
    m = h.bauen()
    m.bg_thr = 8
    return m


def brass_automaton_stag():
    h = Hull("BrassAutomatonStag", 34, 9.0)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf mit Zahnrad-Schulter vorne und Hüftplatte hinten
    q("Koerper", dc=(0, 5.5), f=(10, 30), z=(10, 19))
    q("Koerper", dc=(0, 6.5), f=(10, 16), z=(11, 18))
    q("Koerper", dc=(0, 6.5), f=(23, 30), z=(10, 18))
    q("Koerper", dc=(0, 4.5), f=(9, 11), z=(10, 19))
    # Hals schräg nach vorn oben
    b("Hals", (12, 18), (7, 24), 5, dc=(0, 2.5), pivot=(C, 12, 19))
    # Kopf, Schnauze, Ohren
    q("Kopf", dc=(0, 3.0), f=(3, 9), z=(20, 27), parent="Hals", pivot=(C, 8, 22))
    q("Kopf", dc=(0, 2.0), f=(0, 4), z=(20, 24))
    q("Ohr*", dc=(3.0, 6.0), f=(6, 8), z=(24, 26), parent="Kopf", pivot=(3.0, 7, 25))
    # Geweih: Hauptstange nach außen oben, Sprossen, Zahnräder
    q("Geweih*", dc=(2.0, 3.0), f=(8, 9), z=(26, 27), parent="Kopf", pivot=(2.5, 8.5, 26))
    q("Geweih*", dc=(4.5, 7.5), f=(9, 11), z=(27, 30))
    q("Geweih*", dc=(8.0, 11.0), f=(7, 9), z=(29, 32))
    # Beine: vorne gerade Säulen, hinten Oberschenkel + Unterschenkel, Hufe
    q("BeinV*", dc=(2.0, 5.0), f=(11, 14), z=(2, 11), pivot=(3.5, 12.5, 11), phase=0.0)
    q("BeinV*", dc=(2.0, 5.0), f=(10, 15), z=(0, 2))
    q("BeinH*", dc=(2.0, 5.0), f=(24, 30), z=(6, 11), pivot=(3.5, 27, 11), phase=0.5)
    q("BeinH*", dc=(2.0, 5.0), f=(25, 29), z=(2, 6))
    q("BeinH*", dc=(2.0, 5.0), f=(24, 30), z=(0, 2))
    # Schwanz und Aufzieh-Schlüssel
    q("Schwanz", dc=(0, 1.0), f=(30, 32), z=(14, 19), pivot=(C, 30, 18))
    q("Schluessel", dc=(0, 1.0), f=(15, 16), z=(19, 21), pivot=(C, 15.5, 19))
    q("Schluessel", dc=(0, 1.0), f=(14, 17), z=(21, 23))
    m = h.bauen()
    m.bg_thr = 8
    # Geweih-Stangen und Sprossen als dünne Messingbalken
    BRASS = hexpal("#d9a441", "#b8862f", "#f0c560")
    for s, nm in ((-1, "GeweihR"), (1, "GeweihL")):
        m.part = nm
        P = lambda dc, f, z: (C + s * dc, f, z)
        stem = [P(2.5, 8.5, 26), P(4.5, 8.5, 29), P(6.5, 8.0, 32), P(8.0, 7.5, 35)]
        for u, v in zip(stem, stem[1:]):
            m.beam(u, v, 1.3, BRASS, solid=True)
        m.beam(P(3.0, 8.5, 25.5), P(6.0, 8.5, 25.5), 1.1, BRASS, solid=True)
        m.beam(P(6.5, 8.0, 31.5), P(7.5, 5.5, 31.5), 1.1, BRASS, solid=True)
        m.beam(P(7.5, 5.5, 31.5), P(7.5, 5.5, 34.0), 1.1, BRASS, solid=True)
        m.beam(P(4.5, 8.5, 29.5), P(4.5, 11.5, 30.5), 1.1, BRASS, solid=True)
        m.beam(P(4.5, 11.5, 30.5), P(4.5, 11.5, 36.0), 1.1, BRASS, solid=True)
    # Hufe dunkelgrau (statt Schattenfarbe vom Boden)
    HUF = hexpal("#4a4d55", "#5c606a", "#3a3c42")
    for nm in ("BeinVR", "BeinVL", "BeinHR", "BeinHL"):
        m.part = nm
        mk = (m.plab == m.pid(nm)) & (m.occ >= 0)
        mk[:, :, 2:] = False
        m.fill(mk, HUF, top="pal", front=False, back=False, side=False)
    m.part = "Koerper"
    return m


def spring_lynx():
    h = Hull("SpringLynx", 22, 6.5)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: Schulterplatte vorn, Hüftplatte hinten, Federn dazwischen
    q("Koerper", dc=(0, 4.5), f=(9, 30), z=(11, 19))
    q("Koerper", dc=(0, 6.5), f=(10, 17), z=(10, 18))
    q("Koerper", dc=(0, 6.5), f=(23, 30), z=(10, 18))
    q("Koerper", dc=(0, 3.5), f=(9, 12), z=(9, 13))
    q("Koerper", dc=(0, 4.0), f=(8, 13), z=(13, 19))
    # Kopf mit Backenbart, Schnauze, Ohren mit Pinseln
    q("Kopf", dc=(0, 5.0), f=(3, 9), z=(13, 20), pivot=(C, 8, 16))
    q("Kopf", dc=(0, 6.0), f=(5, 9), z=(12, 17))
    q("Kopf", dc=(0, 2.5), f=(1, 4), z=(14, 17))
    q("Kopf", dc=(0, 2.0), f=(4, 8), z=(20, 21))
    q("Maul", dc=(0, 2.5), f=(1, 5), z=(13, 14), parent="Kopf", pivot=(C, 5, 14))
    q("Ohr*", dc=(3.0, 5.5), f=(5, 7), z=(20, 24), parent="Kopf", pivot=(4, 6, 20))
    q("Ohr*", dc=(3.5, 4.5), f=(5, 6), z=(24, 26))
    # Beine: Federgelenke vorne und hinten, breite Pfoten
    q("BeinV*", dc=(3.0, 6.5), f=(13, 16), z=(5, 10), pivot=(4.5, 14.5, 10), phase=0.0)
    q("BeinV*", dc=(3.0, 6.5), f=(11, 14), z=(1, 6))
    q("BeinV*", dc=(3.0, 7.0), f=(9, 14), z=(0, 2))
    q("BeinH*", dc=(3.0, 6.5), f=(25, 29), z=(5, 10), pivot=(4.5, 27, 10), phase=0.5)
    q("BeinH*", dc=(3.0, 6.5), f=(27, 31), z=(1, 7))
    q("BeinH*", dc=(3.0, 7.0), f=(24, 30), z=(0, 2))
    # Schwanz in zwei Gliedern
    b("Schwanz", (30, 17), (33, 13), 2.5, dc=(0, 1.0), pivot=(C, 30, 17))
    b("Schwanz2", (33, 13), (36, 11), 2, dc=(0, 1.0), parent="Schwanz", pivot=(C, 33, 13))
    # Aufzieh-Schlüssel seitlich am Rumpf
    q("Schluessel", c=(14, 15), f=(19, 21), z=(10, 13), pivot=(14, 20, 11.5))
    m = h.bauen()
    m.bg_thr = 8
    return m


def clockwork_griffin():
    h = Hull("ClockworkGriffin", 30, 10.0)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: Brust mit Zahnrad-Platte, Mitte, Hüfte
    q("Koerper", dc=(0, 7.0), f=(9, 29), z=(9, 16))
    q("Koerper", dc=(0, 8.5), f=(8, 16), z=(8, 18))
    q("Koerper", dc=(0, 7.5), f=(21, 29), z=(7, 17))
    # Halskrause aus Federplatten
    q("Koerper", dc=(0, 5.5), f=(5, 14), z=(14, 23))
    q("Koerper", dc=(0, 4.0), f=(5, 9), z=(12, 14))
    # Kopf mit Hakenschnabel und Federohren
    q("Kopf", dc=(0, 4.5), f=(3, 11), z=(20, 28), pivot=(C, 9, 21))
    q("Kopf", dc=(0, 3.5), f=(6, 12), z=(28, 29))
    q("Kopf", dc=(0, 1.5), f=(1, 4), z=(20, 24))
    q("Maul", dc=(0, 1.5), f=(1, 3), z=(18, 20), parent="Kopf", pivot=(C, 3, 20))
    q("Ohr*", dc=(3.0, 5.0), f=(7, 10), z=(29, 32), parent="Kopf", pivot=(4, 8.5, 29))
    # Flügel: Schulter und vier Federbänder als Fächer nach außen, hinten und oben
    q("Fluegel*", dc=(7.5, 11.0), f=(13, 18), z=(17, 23), pivot=(9, 15.5, 20))
    for i in range(6):
        k = i / 5
        p0 = (15 + 3 * k, 24 - 8 * k)
        p1 = (35 - 10 * k, 29 - 17 * k)
        d1 = (13.0 + 3.5 * k, 16.0 + 3.5 * k)
        b("Fluegel*", p0, p1, 3, dc=(9.0, 12.0), dc1=d1)
    # Beine: Adlerkrallen vorn, Löwenbeine hinten
    q("BeinV*", dc=(3.0, 7.5), f=(9, 14), z=(2, 10), pivot=(5, 11.5, 10), phase=0.0)
    q("BeinV*", dc=(3.0, 8.0), f=(6, 12), z=(0, 2))
    q("BeinH*", dc=(3.0, 7.5), f=(23, 29), z=(4, 9), pivot=(5, 26, 9), phase=0.5)
    q("BeinH*", dc=(3.0, 7.5), f=(23, 27), z=(2, 4))
    q("BeinH*", dc=(3.0, 8.0), f=(21, 27), z=(0, 2))
    # Schwanz mit Zahnrad am Ende
    b("Schwanz", (29, 13), (33, 8), 2, dc=(0, 1.0), pivot=(C, 29, 13))
    q("Schwanz2", dc=(0, 1.0), f=(32, 35), z=(6, 8), parent="Schwanz", pivot=(C, 33, 7))
    q("Schwanz2", dc=(0, 0.5), f=(34, 38), z=(4, 9))
    # Aufzieh-Schlüssel auf dem Rücken
    q("Schluessel", dc=(0, 0.5), f=(27, 28), z=(17, 18), pivot=(C, 27.5, 17))
    q("Schluessel", dc=(0, 0.5), f=(26, 30), z=(18, 21))
    m = h.bauen()
    m.bg_thr = 8
    m.kann_fliegen = True
    return m


ANIMALS2 = {
    "MireNewt": mire_newt,
    "WispToad": wisp_toad,
    "ShadowAlligator": shadow_alligator,
    "SwampBasilisk": swamp_basilisk,
    "EmberSalamander": ember_salamander,
    "AshScorpion": ash_scorpion,
    "MagmaGolem": magma_golem,
    "EmberPhoenixChick": ember_phoenix_chick,
    "IcePenguin": ice_penguin,
    "SnowLeopard": snow_leopard,
    "GlacierMammoth": glacier_mammoth,
    "PolarWyvern": polar_wyvern,
    "GearOwl": gear_owl,
    "BrassAutomatonStag": brass_automaton_stag,
    "SpringLynx": spring_lynx,
    "ClockworkGriffin": clockwork_griffin,
}
