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
    C = h.C
    q = h.quader
    # Rumpf mit hellem Bauch und Rückenkante
    q("Koerper", dc=(0, 7.0), f=(13, 40), z=(7, 19))
    q("Koerper", dc=(0, 6.0), f=(10, 38), z=(6, 9))
    q("Koerper", dc=(0, 4.0), f=(18, 36), z=(19, 20))
    # Kopf, Schnauze, Maul
    q("Kopf", dc=(0, 7.5), f=(2, 14), z=(10, 20), pivot=(C, 13, 14))
    q("Kopf", dc=(0, 6.5), f=(0, 3), z=(11, 18))
    q("Maul", dc=(0, 6.0), f=(1, 10), z=(8, 11), parent="Kopf", pivot=(C, 10, 11))
    # Gespreizte Beine: Oberarm, Unterarm, breiter Fuß
    for nm, f0, ph in (("BeinV*", 15, 0.0), ("BeinH*", 32, 0.5)):
        h.band(nm, (f0 + 3, 11), (f0 + 2, 6), 5, dc=(6.0, 9.0), dc1=(9.0, 12.5), pivot=(8, f0 + 3, 9), phase=ph)
        q(nm, dc=(9.0, 12.5), f=(f0 - 1, f0 + 4), z=(0, 5))
        q(nm, dc=(8.0, 15.0), f=(f0 - 4, f0 + 3), z=(0, 1))
    # Schwanz in zwei Gliedern
    q("Schwanz", dc=(0, 5.0), f=(40, 50), z=(8, 17), pivot=(C, 40, 13))
    q("Schwanz2", dc=(0, 4.0), f=(50, 57), z=(9, 15), parent="Schwanz", pivot=(C, 50, 12))
    q("Schwanz2", dc=(0, 2.5), f=(57, 61), z=(10, 14))
    m = h.bauen()
    m.bg_thr = 22
    return m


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
    h = Hull("ShadowAlligator", 14, 4.0)
    C = h.C
    q = h.quader
    # Rumpf mit Panzerplatten (Mittelkamm und zwei Höckerreihen)
    q("Koerper", dc=(0, 5.0), f=(12, 33), z=(5, 13))
    q("Koerper", dc=(0, 2.0), f=(12, 33), z=(13, 14))
    for f0 in range(13, 33, 3):
        q("Koerper", dc=(0, 1.0), f=(f0, f0 + 2), z=(14, 15))
        q("Koerper", dc=(2.5, 3.5), f=(f0 + 1, f0 + 2), z=(13, 14))
    # Kopf: flache lange Schnauze, Augenhöcker, Unterkiefer
    q("Kopf", dc=(0, 3.5), f=(5, 12), z=(7, 13), pivot=(C, 12, 10))
    q("Kopf", dc=(0, 3.0), f=(0, 6), z=(8, 11))
    q("Kopf", dc=(1.5, 3.5), f=(7, 10), z=(13, 14))
    q("Maul", dc=(0, 3.0), f=(1, 11), z=(6, 8), parent="Kopf", pivot=(C, 11, 8))
    # Beine seitlich, kurze Unterschenkel, breite Füße
    for nm, fu, fl, ph in (("BeinV*", (13, 17), (12, 15), 0.0), ("BeinH*", (24, 28), (22, 26), 0.5)):
        q(nm, dc=(3.5, 6.0), f=fu, z=(3, 8), pivot=(4.75, (fu[0] + fu[1]) / 2, 7), phase=ph)
        q(nm, dc=(3.5, 6.0), f=fl, z=(0, 4))
        q(nm, dc=(3.5, 6.5), f=(fl[0] - 1, fl[1] + 2), z=(0, 1))
    # Schwanz mit Höckern
    q("Schwanz", dc=(0, 4.0), f=(33, 38), z=(6, 12), pivot=(C, 33, 9))
    q("Schwanz", dc=(0, 1.0), f=(34, 36), z=(12, 13))
    q("Schwanz2", dc=(0, 3.0), f=(38, 42), z=(6, 11), parent="Schwanz", pivot=(C, 38, 8))
    q("Schwanz2", dc=(0, 1.0), f=(39, 41), z=(11, 12))
    m = h.bauen()
    m.bg_thr = 22
    return m


def swamp_basilisk():
    h = Hull("SwampBasilisk", 18, 6.0)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: schräg vom aufgerichteten Brustkorb nach hinten unten
    b("Koerper", (11, 8), (24, 6), 6, dc=(0, 3.5))
    q("Koerper", dc=(0, 3.0), f=(8, 13), z=(4, 12))
    # Kopf mit Schnauze, Maul und breitem Halskragen
    q("Kopf", dc=(0, 2.5), f=(1, 9), z=(12, 17), pivot=(C, 9, 13))
    q("Kopf", dc=(0, 2.0), f=(0, 4), z=(12, 16))
    q("Maul", dc=(0, 2.0), f=(1, 7), z=(11, 12), parent="Kopf", pivot=(C, 7, 12))
    q("Kopf", dc=(2.5, 5.5), f=(7, 10), z=(9, 18))
    q("Kopf", dc=(0, 5.0), f=(8, 10), z=(17, 19))
    # Beine
    q("BeinV*", dc=(2.5, 6.0), f=(9, 13), z=(2, 7), pivot=(4, 11, 6), phase=0.0)
    q("BeinV*", dc=(2.5, 6.0), f=(7, 12), z=(0, 2))
    q("BeinH*", dc=(2.5, 6.0), f=(16, 21), z=(2, 8), pivot=(4, 18.5, 7), phase=0.5)
    q("BeinH*", dc=(2.5, 6.0), f=(14, 20), z=(0, 2))
    # Schwanz in zwei Gliedern
    b("Schwanz", (24, 6), (31, 4.5), 4, dc=(0, 2.0), pivot=(C, 24, 6))
    b("Schwanz2", (31, 4.5), (37, 3.5), 3, dc=(0, 1.0), parent="Schwanz", pivot=(C, 31, 4.5))
    # Rückenstacheln (gelbgrün)
    h.spikes = []
    for f0 in range(11, 35, 3):
        if f0 < 24:
            top, nm = 11 - 2 * (f0 - 11) / 13, "Koerper"
        else:
            top, nm = 8.5 - 3.5 * (f0 - 24) / 11, "Schwanz" if f0 < 31 else "Schwanz2"
        zt = int(round(top))
        hgt = 3 if f0 < 24 else 2
        q(nm, dc=(0, 0.5), f=(f0, f0 + 1), z=(zt, zt + hgt))
        h.spikes.append((nm, (int(C) - 1, int(C) + 1), (f0, f0 + 1), (zt, zt + hgt)))
    m = h.bauen()
    m.bg_thr = 22
    h.stacheln_faerben(hexpal("#b6d84a", "#9cc23a", "#d2ec6a"))
    return m


def ember_salamander():
    h = Hull("EmberSalamander", 14, 3.5, back=False)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf
    q("Koerper", dc=(0, 7.0), f=(10, 30), z=(4, 12))
    q("Koerper", dc=(0, 6.0), f=(30, 36), z=(5, 11))
    q("Koerper", dc=(0, 4.0), f=(12, 28), z=(12, 13))
    # Kopf, Schnauze, Maul
    q("Kopf", dc=(0, 5.0), f=(2, 11), z=(6, 13), pivot=(C, 11, 9))
    q("Kopf", dc=(0, 4.0), f=(0, 3), z=(6, 11))
    q("Maul", dc=(0, 4.0), f=(1, 9), z=(5, 7), parent="Kopf", pivot=(C, 9, 7))
    # Gespreizte Beine
    for nm, f0, ph in (("BeinV*", 13, 0.0), ("BeinH*", 28, 0.5)):
        b(nm, (f0 + 1, 8), (f0, 4), 4, dc=(5.0, 7.0), dc1=(7.0, 9.0), pivot=(6, f0 + 1, 7), phase=ph)
        q(nm, dc=(6.0, 9.0), f=(f0 - 3, f0 + 1), z=(0, 4))
        q(nm, dc=(6.0, 12.0), f=(f0 - 4, f0 + 2), z=(0, 1))
    # Schwanz mit Glutspitze
    q("Schwanz", dc=(0, 4.0), f=(36, 42), z=(5, 10), pivot=(C, 36, 8))
    q("Schwanz2", dc=(0, 2.5), f=(42, 46), z=(5, 9), parent="Schwanz", pivot=(C, 42, 7))
    q("Schwanz2", dc=(0, 2.0), f=(46, 49), z=(5, 8))
    # Glut-Kamm auf dem Rücken
    h.spikes = []
    for f0, hgt in ((14, 2), (17, 2), (20, 3), (24, 2), (27, 2), (31, 2)):
        zt = 13 if f0 < 28 else 11
        nm = "Koerper"
        q(nm, dc=(0, 1.0), f=(f0, f0 + 2), z=(zt, zt + hgt))
        h.spikes.append((nm, (int(C) - 1, int(C) + 1), (f0, f0 + 2), (zt, zt + hgt)))
    m = h.bauen()
    m.bg_thr = 22
    h.stacheln_faerben(hexpal("#ff7a1a", "#ffa733", "#e2481a"))
    return m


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
    h = Hull("AshScorpion", 24, 6.0, typ="achtbeiner", rob=0.4, gleich=True)
    C = h.C
    q, b, k = h.quader, h.band, h.kette
    # Rumpf aus Panzersegmenten
    q("Koerper", dc=(0, 4.5), f=(11, 27), z=(6, 13))
    q("Koerper", dc=(0, 4.0), f=(12, 26), z=(13, 14))
    q("Koerper", dc=(0, 3.5), f=(9, 12), z=(7, 12))
    # Scheren: Arm schräg nach außen vorn, Zangenblock, zwei Finger
    b("Schere*", (11, 10), (8, 11), 3, dc=(3.5, 6.0), dc1=(6.0, 9.0), pivot=(5, 11, 10))
    q("Schere*", dc=(5.5, 13.0), f=(3, 10), z=(3, 10))
    q("Schere*", dc=(6.0, 12.0), f=(0, 3), z=(7, 10))
    q("Schere*", dc=(6.0, 12.0), f=(1, 3), z=(3, 5))
    # Vier Beinpaare: nach außen, dann nach unten
    for i, (f0, df) in enumerate(((13, -3), (17, -1), (21, 1), (25, 3))):
        nm = "Bein%d*" % (i + 1)
        q(nm, dc=(4.5, 10.5), f=(f0, f0 + 2), z=(8, 10), pivot=(4.5, f0 + 1, 9), phase=(i % 2) * 0.5)
        b(nm, (f0 + 1, 9), (f0 + 1 + df, 1), 2, dc=(9.5, 11.5), dc1=(12.5, 14.5))
    # Schwanz: hochgebogen über den Rücken, Stachel nach vorn unten
    k("Schwanz", [(C, 25, 11), (C, 28, 15), (C, 30, 19)], 2.0, pivot=(C, 25, 11))
    k("Schwanz2", [(C, 30, 19), (C, 29.5, 23), (C, 27, 25)], 2.0, parent="Schwanz", pivot=(C, 30, 19))
    k("Schwanz3", [(C, 27, 25), (C, 22, 26)], 1.75, parent="Schwanz2", pivot=(C, 27, 25))
    k("Stachel", [(C, 21, 25), (C, 19, 22), (C, 18, 20)], 1.25, parent="Schwanz3", pivot=(C, 22, 25))
    m = h.bauen()
    m.bg_thr = 22
    # Beinspitzen dunkel (in den Ansichten vom Bodenschatten verdeckt)
    DUNKEL = hexpal("#3a3234", "#4a4044", "#2e2729")
    for nm in [p for p in m.parts if p.startswith("Bein")]:
        m.part = nm
        mk = (m.plab == m.pid(nm)) & (m.occ >= 0)
        mk[:, :, 5:] = False
        m.fill(mk, DUNKEL, top="pal", front=False, back=False, side=False)
    m.part = "Koerper"
    return m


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
    m.bg_thr = 25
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
    m.bg_thr = 25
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
    m.bg_thr = 25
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
    m.bg_thr = 25
    m.kann_fliegen = True
    return m


def sanctum_warden():
    h = Hull("SanctumWarden", 30, 11.0)
    C = h.C
    q, b = h.quader, h.band
    # Rumpf, Brustpanzer, Schulterplatten, Hüfte
    q("Koerper", dc=(0, 6.0), f=(8, 29), z=(8, 17))
    q("Koerper", dc=(0, 6.5), f=(6, 14), z=(9, 21))
    q("Koerper", dc=(5.5, 8.5), f=(8, 15), z=(13, 18))
    q("Koerper", dc=(0, 6.0), f=(20, 28), z=(6, 15))
    # Mähne und Kopf mit Krone, Hörnern, Maul
    q("Koerper", dc=(0, 5.0), f=(3, 15), z=(14, 26))
    q("Kopf", dc=(0, 3.5), f=(1, 8), z=(17, 25), pivot=(C, 8, 19))
    q("Kopf", dc=(0, 2.5), f=(0, 4), z=(17, 21))
    q("Kopf", dc=(0, 2.0), f=(3, 6), z=(25, 28))
    q("Maul", dc=(0, 2.5), f=(0, 4), z=(16, 17), parent="Kopf", pivot=(C, 4, 17))
    b("Horn*", (6, 24), (8, 31), 2.2, dc=(2.5, 4.5), dc1=(3.5, 5.5), parent="Kopf", pivot=(3.5, 7, 25))
    # Flügel: Knochen nach oben, Oberkante nach hinten außen, Federn hängen nach unten
    b("Fluegel*", (14, 20), (16, 29), 3, dc=(6.0, 8.5), dc1=(8.5, 11.0), pivot=(7, 14, 20))
    b("Fluegel*", (16, 29), (27, 28), 2.5, dc=(8.5, 11.0), dc1=(14.0, 16.5))
    for i in range(5):
        k = i / 4
        b("Fluegel*", (16 + 10 * k, 28), (20 + 16 * k, 14 + 4 * k), 3,
          dc=(8.5 + 5 * k, 11.0 + 5 * k), dc1=(11.0 + 6 * k, 13.5 + 6 * k))
    # Arme mit Panzerhandschuhen und Krallen (hängen vorn seitlich)
    q("Arm*", dc=(7.0, 11.5), f=(8, 12), z=(4, 14), pivot=(9, 10, 14))
    q("Arm*", dc=(7.5, 11.0), f=(7, 11), z=(2, 4))
    # Beine
    q("BeinV*", dc=(1.5, 6.0), f=(7, 12), z=(2, 12), pivot=(4, 9.5, 12), phase=0.0)
    q("BeinV*", dc=(1.5, 6.0), f=(5, 12), z=(0, 2))
    q("BeinH*", dc=(1.5, 6.0), f=(21, 27), z=(2, 10), pivot=(4, 24, 10), phase=0.5)
    q("BeinH*", dc=(1.5, 6.0), f=(20, 27), z=(0, 2))
    # Schwanz mit Flammenspitze
    b("Schwanz", (29, 13), (33, 7), 2, dc=(0, 1.0), pivot=(C, 29, 13))
    b("Schwanz2", (33, 7), (36, 6), 2, dc=(0, 1.0), parent="Schwanz", pivot=(C, 33, 7))
    q("Schwanz2", dc=(0, 1.5), f=(35, 41), z=(5, 8))
    m = h.bauen()
    m.bg_thr = 25
    m.kann_fliegen = True
    return m


def void_serpent():
    h = Hull("VoidSerpent", 30, 9.0, typ="schlange")
    C = h.C
    q, b, k = h.quader, h.band, h.kette
    # Körper: Windung am Boden (von der Halsbasis nach links, nach hinten, nach rechts)
    k("Koerper", [(15, 10, 4), (8, 10, 4), (3, 14, 4), (4, 21, 4), (10, 25, 4), (18, 27, 4)], 3.0, stachel=(3, 3))
    # Hals: senkrecht aufgerichtet, oben leicht nach hinten
    k("Hals", [(15, 9, 7), (15, 10, 12), (15, 13, 17), (15, 15, 21)], 3.0, pivot=(C, 10, 6))
    k("Hals", [(15, 12, 10), (15, 15, 16), (15, 18, 22)], 0.5, stachel=(2, 2))
    b("Flosse*", (13, 14), (13, 20), 2, dc=(3.0, 5.0), dc1=(6.0, 8.0), parent="Hals", pivot=(3.5, 13, 15))
    # Kopf mit Hörnern und Maul
    q("Kopf", dc=(0, 4.0), f=(3, 13), z=(20, 28), parent="Hals", pivot=(C, 12, 21))
    q("Kopf", dc=(0, 2.5), f=(0, 4), z=(21, 26))
    q("Maul", dc=(0, 2.5), f=(1, 8), z=(18, 21), parent="Kopf", pivot=(C, 8, 21))
    b("Horn*", (10, 27), (13, 33), 1.6, dc=(2.0, 3.5), dc1=(3.5, 5.0), parent="Kopf", pivot=(3, 11, 27))
    # Schwanz: am Boden nach hinten rechts, dann aufgerichtet mit Stachelspitze
    k("Schwanz", [(18, 27, 4), (24, 31, 4), (26, 35, 5)], 2.5, stachel=(3, 2), pivot=(18, 27, 4))
    k("Schwanz2", [(26, 35, 5), (27, 37, 9), (27, 38, 14)], 1.5, parent="Schwanz", pivot=(26, 35, 5))
    k("Schwanz3", [(27, 38, 14), (27, 39, 19)], 1.0, parent="Schwanz2", pivot=(27, 38, 14))
    m = h.bauen()
    m.bg_thr = 25
    h.stacheln_faerben(hexpal("#c8202e", "#e0394a", "#8f1622"))
    return m


def omega_titan():
    h = Hull("OmegaTitan", 30, 12.0, typ="zweibeiner")
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: Brustpanzer, Taille, Lendenplatte, Rückenring
    q("Koerper", dc=(0, 6.5), f=(4, 15), z=(16, 24))
    q("Koerper", dc=(0, 4.5), f=(5, 14), z=(9, 13))
    q("Koerper", dc=(0, 5.5), f=(5, 14), z=(13, 16))
    q("Koerper", dc=(0, 1.5), f=(3, 5), z=(7, 12))
    q("Koerper", dc=(0, 3.0), f=(15, 17), z=(17, 25))
    q("Koerper", dc=(0, 3.0), f=(17, 19), z=(18, 24))
    # Kopf mit Helm und Hörnerkrone
    q("Kopf", dc=(0, 3.5), f=(6, 13), z=(23, 28), pivot=(C, 10, 24))
    q("Kopf", dc=(0, 2.0), f=(7, 12), z=(28, 29))
    q("Horn*", dc=(3.0, 4.5), f=(8, 10), z=(27, 32), parent="Kopf", pivot=(3.5, 9, 27))
    # Arme: Schulterplatten mit Stacheln, schwere Unterarme, Fäuste
    q("Arm*", dc=(5.5, 11.0), f=(3, 15), z=(19, 25), pivot=(8.5, 9, 22), phase=0.5)
    q("Arm*", dc=(7.0, 9.0), f=(7, 10), z=(25, 31))
    q("Arm*", dc=(8.5, 11.5), f=(6, 12), z=(16, 19))
    q("Arm*", dc=(8.5, 14.5), f=(3, 11), z=(7, 16))
    q("Arm*", dc=(9.5, 13.5), f=(3, 9), z=(4, 7))
    # Beine und Füße
    q("Bein*", dc=(1.0, 6.5), f=(5, 13), z=(2, 12), pivot=(3.75, 9, 11), phase=0.0)
    q("Bein*", dc=(1.0, 7.0), f=(4, 14), z=(0, 2))
    m = h.bauen()
    m.bg_thr = 25
    return m


def astral_leviathan():
    h = Hull("AstralLeviathan", 30, 12.0, typ="fisch")
    C = h.C
    q, b = h.quader, h.band
    # Rumpf: dick vorne, nach hinten schmaler, Rückenkamm
    q("Koerper", dc=(0, 7.0), f=(10, 30), z=(12, 27))
    q("Koerper", dc=(0, 5.5), f=(30, 38), z=(14, 25))
    q("Koerper", dc=(0, 1.5), f=(15, 30), z=(27, 30))
    q("Koerper", dc=(0, 1.5), f=(18, 27), z=(30, 32))
    q("Koerper", dc=(0, 1.0), f=(22, 25), z=(32, 35))
    # Kopf mit Kristallen und weit offenem Maul
    q("Kopf", dc=(0, 6.5), f=(0, 12), z=(18, 27), pivot=(C, 12, 21))
    q("Kopf", dc=(6.5, 9.5), f=(4, 9), z=(19, 27))
    q("Kopf", dc=(7.5, 10.5), f=(5, 8), z=(27, 29))
    q("Kopf", dc=(0, 1.0), f=(3, 6), z=(26, 29))
    q("Maul", dc=(0, 6.0), f=(1, 13), z=(9, 18), parent="Kopf", pivot=(C, 12, 17))
    # Brustflossen schräg nach hinten unten außen, kleine Bauchflossen
    b("Flosse*", (15, 14), (33, 5), 3, dc=(6.5, 9.0), dc1=(19.0, 22.0), pivot=(7, 15, 14))
    b("Bauchflosse*", (25, 13), (38, 11), 2.5, dc=(6.0, 8.5), dc1=(9.0, 12.0), pivot=(6.5, 25, 13))
    # Schwanz mit Gabelflosse
    q("Schwanz", dc=(0, 3.5), f=(38, 44), z=(16, 23), pivot=(C, 38, 20))
    b("Schwanz2", (43, 21), (52, 25), 3, dc=(0, 1.0), parent="Schwanz", pivot=(C, 43, 20))
    b("Schwanz2", (43, 18), (52, 14), 3, dc=(0, 1.0))
    m = h.bauen()
    m.bg_thr = 25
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
    "SanctumWarden": sanctum_warden,
    "VoidSerpent": void_serpent,
    "OmegaTitan": omega_titan,
    "AstralLeviathan": astral_leviathan,
}
