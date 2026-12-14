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
    return m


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
    return m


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
    return m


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
    return m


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
}
