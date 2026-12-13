import math
"""
Die vier Wiesen-Tiere, Block für Block nach den Vorlagen (vorlagen/*.jpg) aufgebaut.

Je Tier: Rastermaß der Vorlage (s = Pixel je Block) und Lage der Ansichten
(x0 = linke Kante von Spalte 0, yb = Bodenlinie), dann die Blöcke.
c = Spalte der Vorderansicht (0 = links im Bild), f = Tiefe ab vorne, z = Höhe.
"""

import os

import numpy as np
from PIL import Image

from voxmodel import View, VoxModel

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "vorlagen")


def load(name):
    p = os.path.join(REF, name + ".jpg")
    return p, np.asarray(Image.open(p).convert("RGB")).astype(float)


def mk(name, refname, W, D, H, front, side, back, crops):
    p, img = load(refname)
    m = VoxModel(name, W, D, H, {
        "front": View(img, *front), "side": View(img, *side), "back": View(img, *back)})
    m.ref_img, m.ref_crops = p, crops
    return m


def sym(m, c, f, z, pal, **kw):
    """Box plus Spiegelbild (Spalten an der Mitte gespiegelt)."""
    m.box(c, f, z, pal, **kw)
    m.box((m.W - c[1], m.W - c[0]), f, z, pal, **kw)


def legs4(m, legs, z_top):
    """Vierbeiner: legs = {name: ((c0, c1), (f0, f1), z_pivot)} -> Zellen unterhalb z_top werden zum Bein."""
    for name, (c, f, zp) in legs.items():
        m.assign(name, c, f, (0, z_top))
        diag = name in ("BeinVR", "BeinHL")
        m.joint(name, "Koerper", ((c[0] + c[1]) / 2, (f[0] + f[1]) / 2, zp), phase=0.0 if diag else 0.5)


def eyes(m, left, right, z_top, dark="#3d2519", dark2="#55331f", white="#eeeae2"):
    """Augen als 2 x 2 Blöcke: oben außen dunkel, oben innen weiß, unten dunkel."""
    m.decal("front", left, z_top, dark)
    m.decal("front", left + 1, z_top, white)
    m.decal("front", left, z_top - 1, dark2)
    m.decal("front", left + 1, z_top - 1, dark)
    m.decal("front", right, z_top, white)
    m.decal("front", right + 1, z_top, dark)
    m.decal("front", right, z_top - 1, dark)
    m.decal("front", right + 1, z_top - 1, dark2)


# ------------------------------------------------------------------ Schaf
WOOL = [("#e6e0d0", 5), ("#eee9dd", 2), ("#ddd6c4", 2)]
TAN = [("#d8b48e", 5), ("#cda67f", 2), ("#e1c29f", 2)]
HOOF = [("#6f4b33", 3), ("#7d573b", 1)]


def schaf():
    s = 11.3
    m = mk("WiesenSchaf", "schaf", 14, 22, 21,
           front=(56.1, 646, s), side=(264, 645, s), back=(552, 646, s),
           crops=[(40, 395, 232, 660), (250, 395, 525, 660), (535, 395, 725, 660), (740, 395, 985, 665)])
    m.typ = "vierbeiner"
    # Beine mit Hufen (jedes Bein ein eigenes Teil)
    for c, sd in (((3, 5), "R"), ((9, 11), "L")):
        for f, vh in (((7, 9), "V"), ((16, 18), "H")):
            m.part = "Bein" + vh + sd
            m.box(c, f, (1, 4), TAN)
            m.box(c, f, (0, 1), HOOF)
            m.joint(m.part, "Koerper", (c[0] + 1, f[0] + 1, 4.2), phase=0.0 if (vh + sd) in ("VR", "HL") else 0.5)
    m.part = "Koerper"
    # Körper
    for c in ((2, 6), (8, 12)):
        for f in ((6, 10), (15, 19)):
            m.box(c, f, (4, 5), WOOL)
    m.box((2, 12), (6, 19), (5, 6), WOOL)
    m.box((1, 13), (5, 20), (6, 15), WOOL)
    m.part = "Schwanz"
    m.box((5, 8), (20, 22), (8, 12), WOOL)  # Schwanz
    m.joint("Schwanz", "Koerper", (6.5, 20, 11.5))
    # Kopf
    m.part = "Kopf"
    m.joint("Kopf", "Koerper", (7, 8, 12))
    m.box((3, 11), (3, 10), (11, 18), TAN)  # Gesicht
    sym(m, (2, 3), (4, 10), (11, 18), WOOL)  # Wolle an den Kopfseiten
    m.box((5, 9), (0, 3), (11, 15), TAN)  # Schnauze
    m.box((3, 11), (3, 10), (18, 19), WOOL)  # Woll-Kappe
    m.box((4, 10), (3, 10), (19, 20), WOOL)
    m.box((5, 9), (4, 9), (20, 21), WOOL)
    m.box((5, 9), (2, 3), (17, 19), WOOL)  # Stirnlocke
    sym(m, (0, 3), (5, 6), (17, 19), TAN)  # Ohren
    sym(m, (1, 3), (5, 6), (16, 17), TAN)
    m.part = "Koerper"
    m.assign("Maul", (5, 9), (0, 3), (11, 12), only="Kopf")
    m.joint("Maul", "Kopf", (7, 3, 12))
    m.assign("OhrR", (0, 3), (5, 6), (16, 19), only="Kopf")
    m.assign("OhrL", (11, 14), (5, 6), (16, 19), only="Kopf")
    m.joint("OhrR", "Kopf", (3, 5.5, 17.5))
    m.joint("OhrL", "Kopf", (11, 5.5, 17.5))
    eyes(m, 3, 9, 15)
    return m


# ------------------------------------------------------------------ Hase
FUR = [("#d4b186", 6), ("#cfac81", 2), ("#d9b98f", 2)]
FUR_LIGHT = [("#ead8b8", 4), ("#e2cda9", 2), ("#f0e2c6", 1)]


def hase():
    m = mk("WiesenHase", "hase", 18, 23, 27,
           front=(153.5, 531.4, 13.2), side=(607.6, 531.4, 13.1, 13.2), back=(152.2, 961, 13.2),
           crops=[(140, 170, 405, 545), (580, 170, 920, 545), (140, 585, 410, 975), (595, 585, 905, 985)])
    m.typ = "huepfer"
    # Hinterpfoten und Keulen
    for sd, c in (("R", (2, 4)), ("L", (14, 16))):
        m.part = "BeinH" + sd
        m.box(c, (10, 17), (0, 2), FUR, back=False)
        m.box(c, (12, 18), (2, 8), FUR, back=False)
        m.joint(m.part, "Koerper", (c[0] + 1, 15, 7), phase=0.5)
    # Körper und Brust
    m.part = "Koerper"
    m.box((4, 14), (9, 19), (4, 12), FUR, back=False)
    m.box((4, 14), (4, 9), (4, 9), FUR, back=False)
    # Vorderbeine mit Pfoten
    for sd, c in (("R", (4, 7)), ("L", (11, 14))):
        m.part = "BeinV" + sd
        m.box(c, (5, 7), (2, 7), FUR, back=False)
        m.box(c, (3, 7), (0, 2), FUR_LIGHT, back=False)
        m.joint(m.part, "Koerper", (c[0] + 1.5, 6, 4))
    # Schwanz (Kreuzform von hinten)
    m.part = "Schwanz"
    m.joint("Schwanz", "Koerper", (9, 19, 7))
    m.box((8, 10), (19, 22), (4, 10), FUR_LIGHT, back=False)
    m.box((7, 11), (19, 21), (5, 9), FUR_LIGHT, back=False)
    m.box((8, 10), (22, 23), (6, 8), FUR_LIGHT, back=False)
    # Kopf, Wangen, Schnauze
    m.part = "Kopf"
    m.joint("Kopf", "Koerper", (9, 7, 10))
    m.box((4, 14), (1, 9), (9, 18), FUR, back=False)
    m.box((7, 11), (2, 8), (18, 19), FUR, back=False)
    m.box((3, 15), (1, 7), (10, 13), FUR, back=False)
    m.box((7, 11), (0, 1), (10, 13), FUR_LIGHT, back=False)
    # Ohren (stufig nach außen)
    sym(m, (4, 8), (6, 8), (18, 21), FUR, back=False)
    sym(m, (3, 7), (6, 8), (21, 25), FUR, back=False)
    sym(m, (4, 6), (6, 8), (25, 26), FUR, back=False)
    m.part = "Koerper"
    for sd in ("R", "L"):  # Vorderbeine nur unterhalb der Brust beweglich
        m.assign("Koerper", (4, 14), (4, 9), (4, 9), only="BeinV" + sd)
    m.assign("Maul", (7, 11), (0, 1), (10, 13), only="Kopf")
    m.joint("Maul", "Kopf", (9, 1, 12.5))
    m.assign("OhrR", (0, 9), (6, 8), (18, 27), only="Kopf")
    m.assign("OhrL", (9, 18), (6, 8), (18, 27), only="Kopf")
    m.assign("Kopf", (7, 11), (6, 8), (18, 19))  # Mittelstück der Stirn bleibt am Kopf
    m.joint("OhrR", "Kopf", (6, 7, 18))
    m.joint("OhrL", "Kopf", (12, 7, 18))
    eyes(m, 5, 11, 14, dark="#3a221b", dark2="#4f3024")
    return m


# ------------------------------------------------------------------ Biene
YEL = [("#e9b92c", 5), ("#e0ab22", 2), ("#f1c640", 2)]
DARK = [("#2f2621", 5), ("#3a2f28", 2), ("#262019", 2)]
WING = [("#a6dce7", 4), ("#c4edf4", 3), ("#8ccbd9", 2), ("#d8f5f8", 1)]


def biene():
    m = mk("WiesenBiene", "biene", 16, 18, 15,
           front=(123.8, 505, 20.3, 20.1), side=(528.2, 510, 20.7, 20.4), back=(130.5, 935, 16.26),
           crops=[(110, 190, 460, 540), (520, 190, 910, 540), (110, 570, 460, 960), (545, 570, 915, 960)])
    m.typ = "insekt"
    m.box((4, 12), (3, 16), (2, 10), DARK, top="side", back=False)  # Körper (Streifen aus der Seitenansicht)
    m.assign("Kopf", (4, 12), (3, 7), (2, 10))
    m.joint("Kopf", "Koerper", (8, 7, 5))
    for c in (5, 10):
        sd = "R" if c < 8 else "L"
        for i, f in enumerate((7, 10, 13)):
            m.part = f"Bein{i + 1}{sd}"
            m.box((c, c + 1), (f, f + 1), (0, 2), DARK, front=False, back=False, side=False)  # Beine
            m.joint(m.part, "Koerper", (c + 0.5, f + 0.5, 2), phase=((i + (sd == "L")) % 2) * 0.5)
        m.part = "Fuehler" + sd
        m.box((c, c + 1), (2, 3), (7, 9), DARK, front=False, side=False)  # Fühler
        m.box((c, c + 1), (0, 3), (9, 10), DARK, front=False, side=False)
        m.joint(m.part, "Kopf", (c + 0.5, 2.5, 7))
    m.part = "Schwanz"
    m.box((7, 9), (16, 18), (6, 7), DARK, front=False, back=False, side=False)  # Stachel
    m.joint("Schwanz", "Koerper", (8, 16, 6.5))
    # Flügel: dünne Platten, schräg nach oben-außen (ca. 25 Grad wie in der Vorlage)
    m.part = "FluegelR"
    m.slab((0, 7.5), (8.5, 13.5), 10, 0.5, 7.5, 25, wing_tex)
    m.joint("FluegelR", "Koerper", (7.5, 11, 10.25))
    m.part = "FluegelL"
    m.slab((8.5, 16), (8.5, 13.5), 10, 0.5, 8.5, 25, wing_tex)
    m.joint("FluegelL", "Koerper", (8.5, 11, 10.25))
    m.part = "Koerper"
    return m


def wing_tex(w, h):
    """Pixel-Flügel: hellblaue Fläche, dunklerer Rand, helle Glanzstreifen."""
    rng = np.random.default_rng(5)
    base = np.array([[166, 220, 231], [180, 230, 238], [152, 210, 224]])
    g = base[rng.integers(0, 3, size=(h, w))].astype(float)
    g[0, :] = g[-1, :] = [122, 188, 205]
    g[:, 0] = g[:, -1] = [122, 188, 205]
    for j in range(1, h - 1):  # zwei Glanzstreifen längs
        if j in (h // 3, h // 3 + 1):
            g[j, 2:w - 3] = [212, 243, 248]
    return g


# ------------------------------------------------------------------ Frosch
GREEN = [("#6fba4a", 5), ("#69b445", 3), ("#76c152", 2)]
GDARK = [("#5aa23a", 3), ("#4f9532", 2)]


def frosch():
    m = mk("WiesenFrosch", "frosch", 25, 20, 21,
           front=(95.5, 512.9, 14.84, 14.92), side=(610.5, 516.5, 15.0, 15.3), back=(96.2, 950, 14.82),
           crops=[(80, 195, 475, 535), (585, 195, 930, 535), (80, 600, 470, 960), (560, 600, 945, 960)])
    m.typ = "huepfer"
    # Körper mit abfallendem Rücken
    m.box((6, 19), (4, 19), (1, 10), GREEN, back=False)
    m.box((7, 18), (8, 18), (10, 12), GREEN, back=False)
    m.box((8, 17), (8, 16), (12, 14), GREEN, back=False)
    m.box((9, 16), (8, 14), (14, 15), GREEN, back=False)
    # Hinterbeine: Schenkel, Füße, Zehen
    for sd, mi in (("R", False), ("L", True)):
        def S(c):
            return (25 - c[1], 25 - c[0]) if mi else c
        m.part = "BeinH" + sd
        m.box(S((2, 6)), (12, 20), (3, 9), GREEN, back=False)
        m.box(S((1, 6)), (11, 19), (0, 2), GREEN, back=False)
        for c in (0, 2, 4):
            m.box(S((c, c + 1)), (9, 11), (0, 1), GDARK, back=False)
        m.joint(m.part, "Koerper", (S((4, 4))[0] + (1 if mi else 0), 16, 8), phase=0.5)
        # Vorderbeine schräg, mit Fuß und Zehen
        m.part = "BeinV" + sd
        m.box(S((6, 9)), (6, 9), (6, 9), GREEN, back=False)
        m.box(S((6, 9)), (5, 8), (3, 6), GREEN, back=False)
        m.box(S((6, 9)), (4, 7), (1, 3), GREEN, back=False)
        for c in (5, 7, 9):
            m.box(S((c, c + 1)), (1, 5), (0, 1), GDARK, back=False)
        m.joint(m.part, "Koerper", (17.5 if mi else 7.5, 4.5, 2.5))
    # Kopf, Kopfplatte, Augenhügel
    m.part = "Kopf"
    m.joint("Kopf", "Koerper", (12.5, 7, 10))
    m.box((5, 20), (0, 8), (9, 15), GREEN, back=False)
    m.box((10, 15), (3, 12), (15, 17), GREEN, back=False)
    sym(m, (6, 11), (2, 7), (15, 18), GREEN, back=False)
    sym(m, (7, 10), (3, 6), (18, 20), GREEN, back=False)
    m.part = "Koerper"
    for sd in ("R", "L"):  # nur Fuß und Zehen vor dem Bauch bewegen sich
        m.assign("Koerper", (6, 19), (4, 19), (1, 10), only="BeinV" + sd)
    m.assign("Maul", (5, 20), (0, 8), (9, 10), only="Kopf")
    m.joint("Maul", "Kopf", (12.5, 7.5, 10))
    return m


# ================================================================== Welt 2
# ------------------------------------------------------------------ Moos-Fuchs
ORANGE = [("#d8733b", 5), ("#cb6833", 2), ("#e2834b", 2)]
CREAM = [("#ead9c0", 4), ("#e2cfb3", 2), ("#f1e4d0", 1)]
PAW = [("#5b3a2c", 3), ("#4b3025", 2)]
MOSS = [("#7aa843", 4), ("#6b9838", 2), ("#8dbb52", 2)]
MUSH_CAP = [("#b98f72", 3), ("#a97f63", 2)]
MUSH_STEM = [("#eadfcf", 1)]


def fuchs():
    m = mk("MoosFuchs", "fuchs", 18, 39, 28,
           front=(175.8, 519.3, 11.82), side=(512.2, 519, 12.18, 11.84), back=(175.3, 955, 12.9, 13.3),
           crops=[(165, 190, 410, 530), (500, 190, 990, 530), (165, 585, 410, 975), (565, 595, 955, 955)])
    kw = dict(back=False)
    # Beine: Pfoten, Unterschenkel, Schulter / Keule
    for c in ((4, 7), (11, 14)):
        m.box(c, (8, 12), (0, 2), PAW, front=False, **kw)
        m.box(c, (9, 12), (2, 6), ORANGE, front=False, **kw)
        m.box(c, (19, 23), (0, 2), PAW, front=False, **kw)
        m.box(c, (19, 22), (2, 5), ORANGE, front=False, **kw)
    sym(m, (3, 7), (9, 13), (5, 10), ORANGE, front=False, **kw)
    sym(m, (3, 7), (18, 24), (4, 11), ORANGE, front=False, **kw)
    # Körper (Moos oben aus der Seitenansicht) und Brust
    m.box((4, 14), (8, 24), (6, 15), ORANGE, top="side", front=False, **kw)
    m.box((5, 13), (6, 8), (6, 13), CREAM, **kw)
    # Schwanz in drei Stücken nach hinten unten, Spitze hell
    m.box((6, 12), (24, 28), (7, 14), ORANGE, top="side", front=False, **kw)
    m.box((6, 12), (28, 32), (4, 12), ORANGE, top="side", front=False, **kw)
    m.box((6, 12), (32, 38), (3, 8), CREAM, top="side", front=False, **kw)
    # Kopf mit Moos-Kappe, Wangenfell, Schnauze, Nase
    m.box((3, 15), (4, 13), (13, 22), ORANGE, top="side")
    sym(m, (1, 3), (5, 9), (14, 16), CREAM, **kw)
    m.box((6, 12), (0, 4), (13, 17), CREAM, top="side", **kw)
    # Ohren mit dunklen Spitzen
    sym(m, (2, 6), (7, 10), (22, 24), ORANGE)
    sym(m, (2, 5), (8, 10), (24, 25), ORANGE)
    sym(m, (2, 4), (8, 10), (25, 27), PAW)
    # Pilze auf dem Rücken
    for c in (6, 11):
        m.box((c, c + 1), (21, 22), (15, 16), MUSH_STEM, front=False, side=False, **kw)
        m.box((c - 1, c + 2), (20, 23), (16, 17), MUSH_CAP, front=False, side=False, **kw)
    # Moos-Sprossen
    for c, f, z in ((8, 6, 22), (9, 6, 23), (5, 14, 15), (13, 17, 15), (9, 15, 15), (10, 16, 16),
                    (8, 30, 11), (10, 34, 8), (11, 35, 9)):
        m.box((c, c + 1), (f, f + 1), (z, z + 1), MOSS, front=False, side=False, **kw)
    # Bewegliche Teile
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((4, 7), (8, 12), 6), "BeinVL": ((11, 14), (8, 12), 6),
              "BeinHR": ((4, 7), (18, 24), 5.5), "BeinHL": ((11, 14), (18, 24), 5.5)}, 6)
    m.assign("Schwanz", (0, 18), (24, 32), (0, 28))
    m.assign("Schwanz2", (0, 18), (32, 39), (0, 28))
    m.joint("Schwanz", "Koerper", (9, 24, 12))
    m.joint("Schwanz2", "Schwanz", (9, 32, 8))
    m.assign("Kopf", (0, 18), (0, 13), (13, 28))
    m.joint("Kopf", "Koerper", (9, 10, 14))
    m.assign("Maul", (6, 12), (0, 4), (13, 14), only="Kopf")
    m.joint("Maul", "Kopf", (9, 4, 14))
    m.assign("OhrR", (0, 7), (7, 10), (22, 28), only="Kopf")
    m.assign("OhrL", (11, 18), (7, 10), (22, 28), only="Kopf")
    m.joint("OhrR", "Kopf", (4.5, 8.5, 22))
    m.joint("OhrL", "Kopf", (13.5, 8.5, 22))
    return m


# ------------------------------------------------------------------ Pilz-Dachs
GRAY = [("#4b5059", 5), ("#42464f", 2), ("#565b64", 2)]
DIRT = [("#5e432c", 5), ("#6b4d33", 2), ("#53412b", 2), ("#5a6a2e", 1)]
WHITE = [("#e8e1d5", 4), ("#ddd5c7", 2)]
CLAW = [("#26272b", 1)]
RED = [("#d6453a", 6), ("#c43a31", 2), ("#e05a4d", 1), ("#f3ede4", 1)]
GRASS = [("#7c9a3a", 3), ("#6a8a31", 2)]


def mushroom(m, c, f, z, w, big=False):
    """Fliegenpilz: Stiel (1-2 breit) und roter Hut mit weißen Punkten."""
    sc = (c + w // 2 - (1 if big else 0), c + w // 2 + 1)
    sf = (f + w // 2 - (1 if big else 0), f + w // 2 + 1)
    kw = dict(front=False, back=False, side=False)
    m.box(sc, sf, (z, z + 2), MUSH_STEM, **kw)
    m.box((c, c + w), (f, f + w), (z + 2, z + 4), RED, **kw)
    if big:
        m.box((c + 1, c + w - 1), (f + 1, f + w - 1), (z + 4, z + 5), RED, **kw)
    for dc, df in ((1, 1), (w - 2, w - 2), (w - 2, 1)):
        top = z + (5 if big else 4)
        cc, ff = c + dc, f + df
        if m.occ[cc, ff, top - 1] >= 0:
            m.decal("top", cc, top - 1, "#f3ede4", f=ff)


def dachs():
    m = mk("PilzDachs", "dachs", 25, 43, 26,
           front=(119.2, 510, 11.4), side=(485.8, 510, 11.52, 11.4), back=(119.2, 940, 11.4),
           crops=[(105, 210, 400, 530), (475, 210, 985, 520), (110, 615, 405, 955), (510, 590, 955, 960)])
    kw = dict(back=False)
    # Beine mit Krallen
    for c in ((4, 9), (16, 21)):
        for f in ((15, 20), (30, 36)):
            m.box(c, f, (0, 5), GRAY, **kw)
            for k in range(3):
                cc = c[0] + k * 2
                m.box((cc, cc + 1), (f[0] - 1, f[0]), (0, 1), CLAW, front=False, side=False, **kw)
    # Körper: unten grau, oben Erde mit Moos; hinten abfallend
    for f, ztop in (((15, 34), 20), ((34, 36), 17), ((36, 38), 14)):
        m.box((3, 22), f, (5, 11), GRAY, top="side", **kw)
        m.box((3, 22), f, (11, ztop), DIRT, top="side", **kw)
    # Schwanz
    m.box((10, 15), (38, 41), (8, 12), GRAY, **kw)
    m.box((11, 14), (41, 43), (7, 10), GRAY, **kw)
    # Kopf, Schnauze, Ohren
    m.box((5, 20), (5, 15), (7, 19), GRAY, top="side", **kw)
    m.box((10, 15), (0, 5), (8, 13), WHITE, top="side", **kw)
    sym(m, (6, 9), (9, 11), (19, 21), WHITE, **kw)
    # Pilze
    mushroom(m, 6, 24, 20, 6, big=True)
    mushroom(m, 15, 18, 20, 4)
    for c in (0, 21):
        m.box((c + (2 if c == 0 else 1), c + (3 if c == 0 else 2)), (23, 25), (13, 15), MUSH_STEM, side=False, **kw)
        m.box((c, c + 4), (22, 26), (15, 17), RED, side=False, **kw)
    # Gras-Sprossen
    for c, f, z in ((6, 17, 20), (7, 18, 20), (14, 16, 20), (15, 29, 20), (10, 31, 20), (18, 33, 20), (4, 27, 20)):
        m.box((c, c + 1), (f, f + 1), (z, z + 2 if c % 2 else z + 1), GRASS, front=False, side=False, **kw)
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((4, 9), (14, 20), 5), "BeinVL": ((16, 21), (14, 20), 5),
              "BeinHR": ((4, 9), (29, 36), 5), "BeinHL": ((16, 21), (29, 36), 5)}, 5)
    m.assign("Schwanz", (0, 25), (38, 43), (0, 26))
    m.joint("Schwanz", "Koerper", (12.5, 38, 11))
    m.assign("Kopf", (0, 25), (0, 15), (7, 26))
    m.joint("Kopf", "Koerper", (12.5, 13, 10))
    m.assign("Maul", (10, 15), (0, 5), (8, 9), only="Kopf")
    m.joint("Maul", "Kopf", (12.5, 5, 9))
    m.assign("OhrR", (6, 9), (9, 11), (19, 21), only="Kopf")
    m.assign("OhrL", (16, 19), (9, 11), (19, 21), only="Kopf")
    m.joint("OhrR", "Kopf", (7.5, 10, 19))
    m.joint("OhrL", "Kopf", (17.5, 10, 19))
    return m


# ------------------------------------------------------------------ Rinden-Hirsch
BARK = [("#6b4c36", 5), ("#5d4230", 2), ("#7a5a41", 2), ("#4f3828", 1)]
DEER_CREAM = [("#d8ccb0", 4), ("#cbbd9f", 2), ("#e3d9c1", 1)]
HOOF2 = [("#2f241e", 1)]
ANTLER = [("#5c4a33", 5), ("#4e3f2c", 2), ("#66523a", 2), ("#6f8f3e", 1)]
LEAF = [("#8db454", 3), ("#7aa346", 2), ("#a2c766", 1)]

# Linkes Geweih als schräge Äste: (Spalte, Tiefe, Höhe) von -> bis, abgelesen aus Vorder- und Seitenansicht
ANTLER_BEAMS = [((10.0, 9.5, 29.5), (6.5, 11.5, 33.8)),   # Hauptast unten
                ((6.5, 11.5, 33.8), (3.8, 13.5, 38.0)),   # Hauptast oben
                ((8.0, 10.5, 31.8), (8.6, 8.0, 35.2)),    # vorderer Spross
                ((5.8, 12.0, 34.6), (2.0, 12.0, 32.0)),   # äußerer unterer Spross
                ((4.6, 13.0, 36.2), (1.4, 13.0, 36.8)),   # äußerer oberer Spross
                ((5.4, 12.6, 35.6), (7.6, 13.0, 37.6))]   # innerer oberer Spross
ANTLER_LEAVES = [(8.6, 8.0, 35.2), (2.0, 12.0, 32.0), (1.4, 13.0, 36.8), (7.6, 13.0, 37.6), (3.8, 13.5, 38.0)]


def hirsch():
    m = mk("RindenHirsch", "hirsch", 23, 32, 38,
           front=(159.0, 537, 9.78), side=(563.5, 537, 9.78), back=(159.0, 960, 9.78),
           crops=[(150, 160, 395, 545), (555, 160, 890, 545), (150, 570, 395, 980), (600, 570, 875, 980)])
    kw = dict(back=False)
    # Beine mit Hufen
    for c in ((7, 10), (13, 16)):
        m.box(c, (13, 16), (1, 11), BARK, **kw)
        m.box(c, (13, 16), (0, 1), HOOF2, **kw)
        m.box(c, (27, 30), (1, 8), BARK, **kw)
        m.box(c, (27, 30), (0, 1), HOOF2, **kw)
        m.box(c, (24, 29), (7, 12), BARK, **kw)
    # Körper, Brust (Latz), Hals
    m.box((6, 17), (11, 30), (11, 21), BARK, top="side", **kw)
    m.box((8, 15), (8, 11), (12, 21), DEER_CREAM, **kw)
    m.box((8, 15), (8, 13), (19, 24), BARK, **kw)
    # Schwanz
    m.box((10, 13), (29, 32), (18, 22), DEER_CREAM, top="side", **kw)
    for c in range(9, 14):  # heller Spiegel am Hinterteil
        for z in range(14, 19):
            m.decal("back", c, z, "#d6c9ab" if (c + z) % 3 else "#cbbd9f")
    # Kopf, Schnauze, Ohren
    m.part = "Kopf"
    m.box((8, 15), (5, 11), (22, 30), BARK, top="side", **kw)
    m.box((9, 14), (1, 5), (22, 26), BARK, top="side", **kw)
    sym(m, (4, 8), (9, 11), (26, 29), BARK, **kw)
    # Geweih: schräge Äste mit Blättern an den Spitzen (beide Seiten gespiegelt)
    def mir(p):
        return (m.W - p[0], p[1], p[2])
    for a, b in ANTLER_BEAMS:
        m.beam(a, b, 1.4, ANTLER)
        m.beam(mir(a), mir(b), 1.4, ANTLER)
    for p in ANTLER_LEAVES:
        for q in (p, mir(p)):
            m.beam((q[0] - 0.9, q[1], q[2]), (q[0] + 0.9, q[1], q[2]), 1.8, LEAF)
    m.part = "Koerper"
    # Zweige mit Blättern an den Schultern
    for c, f, z, pal in ((5, 13, 18, ANTLER), (4, 13, 19, LEAF), (5, 12, 20, LEAF), (4, 14, 17, LEAF)):
        for cc in (c, m.W - 1 - c):
            m.box((cc, cc + 1), (f, f + 1), (z, z + 1), pal, front=False, side=False, **kw)
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((7, 10), (13, 16), 11), "BeinVL": ((13, 16), (13, 16), 11),
              "BeinHR": ((7, 10), (24, 30), 11), "BeinHL": ((13, 16), (24, 30), 11)}, 11)
    m.joint("Kopf", "Koerper", (11.5, 9, 22.5))
    m.assign("Schwanz", (10, 13), (29, 32), (18, 22))
    m.joint("Schwanz", "Koerper", (11.5, 29.5, 21.5))
    m.assign("Maul", (9, 14), (1, 5), (22, 23), only="Kopf")
    m.joint("Maul", "Kopf", (11.5, 5, 23))
    m.assign("OhrR", (4, 8), (9, 11), (26, 29), only="Kopf")
    m.assign("OhrL", (15, 19), (9, 11), (26, 29), only="Kopf")
    m.joint("OhrR", "Kopf", (8, 10, 27.5))
    m.joint("OhrL", "Kopf", (15, 10, 27.5))
    return m


OWL = [("#8a6a4f", 5), ("#7a5a41", 3), ("#9a7a5c", 2)]
OWL_CREAM = [("#dccbaf", 4), ("#cfbb9c", 2), ("#e6d8bf", 1)]
OWL_DARK = [("#4a3628", 3), ("#3d2c20", 2)]
WOOD = [("#a07c4c", 4), ("#8f6d42", 2), ("#b08a56", 2)]
FOOT = [("#e1b22f", 4), ("#d29f22", 2)]
TALON = [("#5a4a3c", 1)]
BEAK = [("#7d6450", 3), ("#6e5644", 1)]
TAIL = [("#6e5240", 3), ("#5f4535", 2), ("#7d5f49", 1)]
# Flügel in der Seitenansicht als Vieleck (Tiefe f, Höhe z)
LEAF_DARK = [("#4f7a2c", 3), ("#5e8a35", 2)]
OWL_WING = [(5, 15.3), (11.2, 19.2), (15.7, 18.6), (21, 7.2), (16.4, 5.1), (12.1, 6.6), (7.9, 8.4)]


def inside(poly, x, y):
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def eule():
    m = mk("WaldEule", "eule", 22, 25, 32,
           front=(154.3, 548.5, 10.9, 10.88), side=(626.1, 543.3, 10.9, 10.88), back=(154.3, 954.5, 10.9, 10.88),
           crops=[(140, 195, 410, 560), (615, 195, 915, 560), (140, 600, 410, 975), (605, 600, 905, 975)])
    m.typ = "vogel"
    # Ast (eigene Deko-Datei, damit die Eule laufen und fliegen kann)
    m.part = "Ast"
    m.deco.add("Ast")
    m.box((2, 20), (6, 13), (0, 3), WOOD, top="side")
    # Füße mit Krallen vorne
    for c, sd in (((5, 9), "R"), ((13, 17), "L")):
        m.part = "Bein" + sd
        m.box(c, (6, 12), (3, 4), FOOT, top="side")
        for tc in (c[0], c[1] - 1):
            m.box((tc, tc + 1), (5, 6), (3, 4), FOOT)
            m.box((tc, tc + 1), (4, 5), (3, 4), TALON)
        m.joint(m.part, "Koerper", ((c[0] + c[1]) / 2, 9, 4.5), phase=0.0 if sd == "R" else 0.5)
    m.part = "Koerper"
    # Bauchunterseite / Beine
    m.box((5, 17), (7, 13), (4, 5), OWL_DARK)
    # Körper (vorne gewölbt)
    for (z0, z1), f0 in (((5, 7), 6), ((7, 9), 4), ((9, 11), 3), ((11, 17), 2), ((17, 19), 3)):
        cc = (5, 17) if z0 == 5 else (4, 18)
        m.box(cc, (f0, 15), (z0, z1), OWL, top="side")
    # Kopf
    m.part = "Kopf"
    m.joint("Kopf", "Koerper", (11, 9, 19))
    m.box((3, 19), (1, 16), (19, 26), OWL, top="side")
    m.box((3, 19), (2, 15), (26, 27), OWL, top="side")
    m.box((4, 18), (3, 15), (27, 28), OWL, top="side")
    m.box((7, 15), (7, 14), (28, 29), OWL, top="side")
    # Federohren
    sym(m, (2, 7), (4, 9), (28, 29), OWL, top="side")
    sym(m, (3, 6), (5, 9), (29, 30), OWL, top="side")
    sym(m, (2, 4), (5, 9), (30, 31), OWL, top="side")
    # Schnabel
    m.part = "Schnabel"
    m.box((10, 12), (0, 1), (18, 22), BEAK, top="side")
    m.joint("Schnabel", "Kopf", (11, 1, 21.5))
    # Flügel (Treppenform aus der Seitenansicht), außen mit Moos
    for sd, c in (("R", (1, 4)), ("L", (18, 21))):
        m.part = "Fluegel" + sd
        for f in range(m.D):
            for z in range(m.H):
                if inside(OWL_WING, f + 0.5, z + 0.5):
                    m.box(c, (f, f + 1), (z, z + 1), OWL, top="side")
        m.joint(m.part, "Koerper", (4 if sd == "R" else 18, 12, 18.5))
    # dünne Blätter außen am Flügel
    for (a, b) in (((0.9, 10.5, 18.0), (0.2, 11.5, 13.0)), ((0.9, 12.5, 16.0), (0.1, 13.5, 11.5))):
        for mir in (False, True):
            m.part = "FluegelL" if mir else "FluegelR"
            pa = (m.W - a[0], a[1], a[2]) if mir else a
            pb = (m.W - b[0], b[1], b[2]) if mir else b
            m.beam(pa, pb, 0.6, LEAF_DARK)
    # Schwanzfedern (schräg nach hinten unten)
    m.part = "Schwanz"
    for c in (9.6, 11.0, 12.4):
        m.beam((c, 17.0, 7.2), (c, 23.6 + (c - 11) * 0.3, 2.2), 1.4, TAIL)
    m.joint("Schwanz", "Koerper", (11, 16, 7.5))
    m.part = "Koerper"
    return m


# ---------------- Welt 3 ----------------
CRYSTAL = [("#cfe8f0", 8), ("#c2e1ec", 2), ("#e2f3f8", 1)]
CRYSTAL_BLUE = [("#4f9be6", 8), ("#3f8ad8", 2), ("#76b6f0", 1)]


def crystal(m, base, tip, thick, pal=CRYSTAL, solid=False):
    """Kristall: dicker Schaft von base nach tip plus spitzes Ende."""
    b, t = np.array(base, float), np.array(tip, float)
    u = t - b
    if solid:
        pal = [(m.rng.choices([c for c, _ in pal], [w for _, w in pal])[0], 1)]
    m.beam(tuple(b), tuple(t), thick, pal)
    m.beam(tuple(t - u * 0.02), tuple(t + u / np.linalg.norm(u) * thick * 0.6), thick * 0.55, pal)


SHELL = [("#a9aaa6", 5), ("#b9bab5", 3), ("#9a9b97", 2), ("#c6d3d6", 1)]
SKIN = [("#5fa59a", 5), ("#4f9488", 3), ("#6fb3a8", 2)]
TOE = [("#b8c4bf", 3), ("#a9b6b1", 1)]
PLASTRON = [("#b49a6a", 4), ("#a58b5d", 2), ("#c2a877", 1)]


def top_outline(m, c, f, z, color="#6d7270"):
    """Dunkle Fuge am Rand einer Panzerstufe (Oberseite der Blöcke in Höhe z)."""
    for ci in range(c[0], c[1]):
        for fi in range(f[0], f[1]):
            if ci in (c[0], c[1] - 1) or fi in (f[0], f[1] - 1):
                m.decal("top", ci, z, color, f=fi)


def schildkroete():
    m = mk("QuarzSchildkroete", "schildkroete", 30, 48, 31,
           front=(117, 527, 10, 9.6), side=(510, 520, 9.6), back=(129.5, 947, 10.2, 9.8),
           crops=[(105, 225, 450, 540), (500, 220, 985, 530), (105, 625, 460, 960), (535, 595, 965, 965)])
    # Beine mit hellen Zehen
    for c in ((1, 9), (21, 29)):
        m.box(c, (12, 20), (2, 12), SKIN, back=False)
        m.box(c, (11, 20), (0, 2), TOE, back=False)
        m.box(c, (32, 41), (2, 10), SKIN, top="side", back=False)
        m.box(c, (31, 41), (0, 2), TOE, back=False)
    # Körper unter dem Panzer, Bauchpanzer
    m.box((6, 24), (14, 40), (5, 9), SKIN)
    m.box((3, 27), (12, 41), (7, 11), PLASTRON, top="side")
    # Panzer: Rand und gestufte Kuppel
    m.box((0, 30), (13, 43), (11, 16), SHELL)
    m.box((1, 29), (12, 42), (16, 20), SHELL)
    m.box((3, 27), (13, 41), (20, 23), SHELL)
    m.box((6, 24), (16, 38), (23, 25), SHELL)
    m.box((10, 20), (20, 32), (25, 28), SHELL)
    for c, f, z in (((0, 30), (13, 43), 15), ((1, 29), (12, 42), 19), ((3, 27), (13, 41), 22),
                    ((6, 24), (16, 38), 24), ((10, 20), (20, 32), 27)):
        top_outline(m, c, f, z)
    for f in range(20, 32):  # Mittellinie quer über die obere Platte
        if f == 26:
            for c in range(10, 20):
                m.decal("top", c, 27, "#6d7270", f=f)
    # Schwanz
    m.box((13, 17), (40, 45), (9, 13), SKIN, top="side")
    m.box((14, 16), (45, 48), (10, 12), SKIN, top="side")
    # Hals und Kopf
    m.box((11, 19), (8, 16), (10, 17), SKIN, top="side")
    m.box((10, 20), (0, 11), (11, 20), SKIN, top="side")
    # Quarz-Kristalle links und rechts auf dem Panzer
    for s in (1, -1):
        cx = 15 + s * 10.5
        crystal(m, (cx - s * 1.0, 19, 21), (cx + s * 2.0, 17, 27.5), 3.4)
        crystal(m, (cx + s * 0.5, 22, 20), (cx + s * 3.8, 21, 23.5), 2.2)
        crystal(m, (cx - s * 1.0, 33, 21), (cx + s * 2.0, 35.5, 28.5), 3.6)
        crystal(m, (cx + s * 0.5, 30, 20), (cx + s * 3.8, 30, 23.5), 2.2)
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((1, 9), (11, 20), 5), "BeinVL": ((21, 29), (11, 20), 5),
              "BeinHR": ((1, 9), (31, 41), 5), "BeinHL": ((21, 29), (31, 41), 5)}, 5)
    for n, cz, cu, f in (("BeinVR", (1, 6), (1, 3), (11, 20)), ("BeinVL", (24, 29), (27, 29), (11, 20)),
                         ("BeinHR", (1, 6), (1, 3), (31, 41)), ("BeinHL", (24, 29), (27, 29), (31, 41))):
        m.assign(n, cz, f, (5, 7))   # Bein oben bis unter den Panzer, ohne Bauchpanzer
        m.assign(n, cu, f, (7, 12))
        m.joints[n]["pivot"] = (m.joints[n]["pivot"][0], m.joints[n]["pivot"][1], 9.0)
    m.assign("Schwanz", (13, 17), (43, 48), (9, 13))
    m.assign("Schwanz", (13, 17), (41, 43), (9, 11))
    m.joint("Schwanz", "Koerper", (15, 42, 11))
    m.assign("Kopf", (0, 30), (0, 12), (9, 31))
    m.joint("Kopf", "Koerper", (15, 11, 13))
    m.assign("Maul", (10, 20), (0, 5), (11, 12), only="Kopf")
    m.joint("Maul", "Kopf", (15, 5, 12))
    return m


OTTER = [("#8a6448", 5), ("#7d5940", 3), ("#966f52", 2)]
OTTER_CREAM = [("#e2cfae", 4), ("#d6c19e", 2), ("#ecdcc0", 1)]
OTTER_PAW = [("#6a4a35", 3), ("#5c3f2d", 2)]
WHISKER = [("#7cc4f0", 3), ("#5aaee8", 2)]
OTTER_BODY = [(8.7, 21.3), (12.7, 25.5), (17.5, 19.8), (40, 19.3), (40, 7.1), (16, 7.1), (15.5, 8.7)]
OTTER_TAIL = [(39, 19.3), (47, 15.5), (53, 10), (61.5, 8.4), (61.5, 5), (53, 5), (47, 5.5), (39, 7.1)]
OTTER_CRYSTALS = [(18.9, 21, 2.2), (23.3, 23.8, 2.6), (27.8, 24, 2.6), (32.2, 26.6, 3.2), (36.7, 22.4, 2.6),
                  (39.7, 18.8, 2.0), (43.3, 16, 2.0), (47.5, 12.4, 1.8), (51.4, 9.9, 1.5), (54.7, 8.8, 1.3),
                  (58.1, 7.9, 1.2)]


def otter():
    m = mk("SaphirOtter", "otter", 16, 62, 30,
           front=(160.5, 499, 9), side=(430, 499, 9), back=(160.5, 499, 9),
           crops=[(125, 225, 345, 505), (420, 225, 990, 505), (120, 575, 380, 995), (435, 600, 975, 940)])
    kw = dict(back=False)
    # Beine mit Pfoten
    for c in ((0, 5), (11, 16)):
        m.box(c, (15, 21), (2, 14), OTTER, **kw)
        m.box(c, (12, 21), (0, 2), OTTER_PAW, top="side", **kw)
        m.box(c, (31, 40), (2, 14), OTTER, **kw)
        m.box(c, (29, 40), (0, 2), OTTER_PAW, top="side", **kw)
    # Hals, Körper und Schwanz als grobe Blockstufen wie in der Vorlage
    m.box((3, 13), (8, 13), (15, 24), OTTER, **kw)
    m.box((3, 13), (11, 16), (9, 21), OTTER, **kw)
    m.box((1, 15), (15, 40), (7, 20), OTTER, **kw)
    m.box((4, 12), (40, 47), (7, 16), OTTER, **kw)
    m.box((5, 11), (47, 54), (5, 11), OTTER, top="side", **kw)
    m.box((6, 10), (54, 62), (5, 8), OTTER, top="side", **kw)
    # Kopf, Schnauze, Ohren
    m.part = "Kopf"
    m.box((2, 14), (2, 12), (19, 28), OTTER, **kw)
    m.box((4, 12), (0, 4), (17, 24), OTTER_CREAM, top="side", **kw)
    sym(m, (0, 2), (9, 12), (24, 27), OTTER, top="side", **kw)
    # Saphir auf der Stirn und Kristalle auf dem Rücken
    crystal(m, (8, 3.5, 27.5), (8, 3.5, 29.2), 2.2, CRYSTAL_BLUE)
    for f, ztop, t in OTTER_CRYSTALS:
        m.part = "Koerper" if f < 40 else ("Schwanz" if f < 50 else "Schwanz2")
        zb = max(z for z in range(m.H) if m.occ[8, int(f), z] >= 0) + 0.6
        crystal(m, (8, f, zb), (8, f + 0.3, max(ztop - t * 0.6, zb + 0.8)), t, CRYSTAL_BLUE)
    # seitliche Kristalle im großen Büschel auf dem Rücken
    for c, f, h, t, tilt in ((5.2, 30, 4.5, 2.6, -1.5), (10.8, 30, 4.5, 2.6, 1.5), (5.5, 25.5, 2.5, 2.0, -1),
                             (10.5, 26, 2.5, 2.0, 1), (6, 34.5, 2.5, 1.8, -1), (10, 34, 2.8, 1.8, 1)):
        m.part = "Koerper"
        crystal(m, (c, f, 20.4), (c + tilt, f, 20.4 + h), t, CRYSTAL_BLUE)
    # blaue Saphir-Punkte auf dem Rücken
    rnd = np.random.default_rng(7)
    for _ in range(14):
        c, f = int(rnd.integers(1, 15)), int(rnd.integers(16, 40))
        m.decal("top", c, 19, "#5aa8ea" if rnd.random() < 0.6 else "#3f8bdc", f=f)
    # Barthaare: dünne hellblaue Striche seitlich an der Schnauze
    m.part = "Kopf"
    for s in (1, -1):
        x0 = 8 + s * 4
        for dz, dc in ((22.5, 5.5), (21.3, 5.0), (20.2, 4.2)):
            m.beam((x0, 2.5, dz), (x0 + s * dc, 2.5, dz + (0.3 if dz > 22 else -0.6)), 0.45, WHISKER)
    m.part = "Koerper"
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((0, 5), (12, 21), 12), "BeinVL": ((11, 16), (12, 21), 12),
              "BeinHR": ((0, 5), (29, 40), 12), "BeinHL": ((11, 16), (29, 40), 12)}, 7)
    for n, c, f in (("BeinVR", (0, 1), (12, 21)), ("BeinVL", (15, 16), (12, 21)),
                    ("BeinHR", (0, 1), (29, 40)), ("BeinHL", (15, 16), (29, 40))):
        m.assign(n, c, f, (7, 14))
    m.assign("Schwanz", (0, 16), (40, 50), (0, 20), only="Koerper")
    m.assign("Schwanz2", (0, 16), (50, 62), (0, 20), only="Koerper")
    m.joint("Schwanz", "Koerper", (8, 40, 12))
    m.joint("Schwanz2", "Schwanz", (8, 50, 8))
    m.joint("Kopf", "Koerper", (8, 10, 20))
    m.assign("Maul", (4, 12), (0, 4), (17, 19), only="Kopf")
    m.joint("Maul", "Kopf", (8, 4, 19))
    m.assign("OhrR", (0, 2), (9, 12), (24, 27), only="Kopf")
    m.assign("OhrL", (14, 16), (9, 12), (24, 27), only="Kopf")
    m.joint("OhrR", "Kopf", (2, 10.5, 25))
    m.joint("OhrL", "Kopf", (14, 10.5, 25))
    return m


STONE = [("#9da1a5", 5), ("#aeb2b5", 3), ("#93979b", 2)]
STONE_DARK = [("#7b7f83", 3), ("#6f7377", 2)]
CRAB_TAN = [("#c9bfa9", 4), ("#bcb19a", 2)]
EYE_BLACK = [("#1f2226", 1)]


STONE_MID = [("#767a7e", 3), ("#6e7276", 2)]
STONE_LIGHT = [("#b9bdc0", 4), ("#c4c7ca", 2), ("#aeb2b5", 2)]
CRAB_CRYSTAL = [("#8fd0f4", 4), ("#a9ddf7", 3), ("#7cc2ec", 2)]


def krabbe():
    # Die Vorlage ist schräg von oben gezeichnet: Form nach Maß gebaut, Farben als Paletten,
    # Gesicht (Augen, Stiele, Mund, Bauchplatte) Pixel für Pixel gesetzt.
    m = mk("KieselKrabbe", "krabbe", 30, 26, 22,
           front=(10.3, 456, 11.1), side=(10.3, 456, 11.1), back=(66.2, 892.5, 11.1),
           crops=[(60, 225, 485, 545), (530, 230, 960, 535), (60, 630, 485, 935), (535, 610, 985, 965)])
    kw = dict(front=False, back=False, side=False)
    CC, FC = 15, 14
    # Runder, gestufter Panzer: jede Lage ist im Grundriss ein abgerundetes Rechteck
    layers = [((5, 7), 8.5, 6.5, CRAB_TAN), ((7, 8), 10.0, 7.6, STONE_MID), ((8, 10), 10.8, 8.3, STONE),
              ((10, 11), 11.5, 8.8, STONE_MID), ((11, 13), 12.0, 9.2, STONE), ((13, 14), 11.5, 8.8, STONE_MID),
              ((14, 15), 10.8, 8.3, STONE), ((15, 16), 10.0, 7.6, STONE_MID), ((16, 17), 8.5, 6.5, STONE_LIGHT)]
    for (z0, z1), rc, rf, pal in layers:
        for c in range(m.W):
            for f in range(m.D):
                if (abs(c + 0.5 - CC) / rc) ** 2.6 + (abs(f + 0.5 - FC) / rf) ** 2.6 <= 1:
                    m.box((c, c + 1), (f, f + 1), (z0, z1), pal, **kw)
    # Gesichtsplatte vorne und Bauchplatte mit Zacken
    m.box((11, 19), (4, 6), (5, 9), CRAB_TAN, **kw)
    tan, gap, dark = "#d2c8b1", "#5d6165", "#25282c"
    for c in range(11, 19):  # Bauchplatte mit zwei Zähnen (П П)
        for z in range(5, 9):
            col = gap if z <= 6 and c in (11, 14, 15, 18) else tan
            m.decal("front", c, z, col, f=4)
    for c in range(12, 18):  # Mund (leicht gebogen)
        m.decal("front", c, 10, dark)
    for c in (11, 18):
        m.decal("front", c, 10, dark)
        m.decal("front", c, 9, dark)
    m.typ = "achtbeiner"
    # Augen auf Stielen: helle Stiele im Gesicht, schwarze Augen ragen über den Panzer
    for c0, hl in ((10, 11), (18, 18)):
        m.part = "AugeR" if c0 < 15 else "AugeL"
        m.box((c0, c0 + 2), (4, 6), (14, 16), EYE_BLACK, **kw)
        m.box((c0, c0 + 2), (6, 7), (16, 18), EYE_BLACK, **kw)
        m.joint(m.part, "Koerper", (c0 + 1, 6, 14))
        m.part = "Koerper"
        m.decal("front", hl, 15, "#f4f4f4", f=4)
        for z in (12, 13):
            m.decal("front", c0 + (0 if c0 == 10 else 1), z, "#cbbfa6")
    # Scheren direkt vor dem Gesicht, mit kurzem Arm
    def claw(s):
        def C(a, b):
            return (a, b) if s > 0 else (m.W - b, m.W - a)
        m.part = "SchereR" if s > 0 else "SchereL"
        m.joint(m.part, "Koerper", (9.5 if s > 0 else m.W - 9.5, 8.5, 4))
        m.box(C(8, 11), (7, 10), (3, 5), STONE, **kw)
        m.box(C(1, 9), (3, 10), (0, 7), STONE, **kw)
        m.box(C(1, 9), (3, 10), (6, 7), STONE_LIGHT, **kw)
        m.box(C(4, 11), (0, 3), (0, 3), STONE, **kw)   # untere Zange, länger
        m.box(C(6, 9), (1, 3), (4, 6), STONE, **kw)    # obere Zange
        m.box(C(9, 11), (0, 2), (3, 4), STONE, **kw)   # Spitze der unteren Zange
    claw(1)
    claw(-1)
    m.part = "SchereR"
    crystal(m, (4, 6, 7), (3.7, 5.8, 8.8), 1.5, CRAB_CRYSTAL, solid=True)
    crystal(m, (1, 5, 4), (-0.4, 5, 4.3), 1.2, CRAB_CRYSTAL, solid=True)
    # Beine: je vier pro Seite, kräftig, rundum aufgefächert, mit dunkler Spitze
    for i, (fa, ang) in enumerate(((8.5, -40), (12, -13), (15.5, 13), (19, 40))):
        for s in (1, -1):
            r = math.radians(ang)
            dc, df = s * math.cos(r), math.sin(r)
            a0 = (CC + s * 10.5, fa, 8.5)
            m.part = f"Bein{i + 1}{'R' if s > 0 else 'L'}"
            m.joint(m.part, "Koerper", a0, phase=((i + (s < 0)) % 2) * 0.5)
            knee = (a0[0] + dc * 5.0, a0[1] + df * 5.0, 10.0)
            foot = (a0[0] + dc * 8.5, a0[1] + df * 8.5, 1.6)
            m.beam(a0, knee, 2.3, STONE)
            m.beam((knee[0], knee[1], knee[2] + 0.5), foot, 2.1, STONE)
            m.beam((foot[0], foot[1], 2.1), (foot[0], foot[1], 0), 2.15, STONE_DARK)
    m.part = "Koerper"
    # Kristalle auf dem Panzer (vorne links und rechts)
    for base, tip, t in (((10.5, 9, 16.6), (8.8, 8.4, 21), 2.4), ((12.3, 8, 16.6), (12.6, 7.8, 18.2), 1.2),
                         ((9, 11, 16.2), (8.0, 11, 18.4), 1.4), ((19.5, 9, 16.6), (20.8, 8.6, 22), 2.6),
                         ((17.8, 9.5, 16.6), (17.0, 9.2, 19.6), 1.7), ((21.2, 10.8, 16.4), (22.3, 10.8, 18.8), 1.4),
                         ((18.5, 7.2, 16.6), (18.5, 7.0, 17.8), 1.0), ((14.5, 12, 16.6), (14.5, 12, 17.6), 0.9)):
        crystal(m, base, tip, t, CRAB_CRYSTAL, solid=True)
    return m


PRISM = [("#d9eef5", 4), ("#c3e3ef", 3), ("#e7f2f8", 2), ("#c8c3ea", 1), ("#f0dbe8", 1)]
PRISM_ROD = [("#e4f0f8", 3), ("#cfc7f0", 2), ("#f3d6e6", 2), ("#bfe6ef", 2), ("#d6ecd9", 1)]
HERON_LEG = [("#93b8cb", 3), ("#86acc1", 2)]
HERON_KNEE = [("#6f93ab", 1)]
HERON_BEAK = [("#e2a646", 4), ("#eab55c", 2)]
HERON_BEAK_TIP = [("#f1d9a8", 1)]
HERON_BODY = [(19, 35), (22, 36.5), (34, 33.5), (40, 26), (36, 20.5), (20, 19.5)]
HERON_WING = [(20, 34), (23, 36.5), (36, 31.5), (46, 17), (40.5, 16.5), (30, 22), (21, 23.5)]


def reiher():
    m = mk("PrismaReiher", "reiher", 15, 47, 55,
           front=(228, 525, 7), side=(560, 529, 7), back=(228.8, 974, 7.5),
           crops=[(200, 140, 360, 535), (525, 140, 900, 535), (185, 560, 385, 985), (580, 580, 880, 985)])
    m.typ = "vogel"
    # Beine mit Kniegelenk und Zehen
    for c in ((3, 5), (10, 12)):
        m.part = "BeinR" if c[0] < 7 else "BeinL"
        m.joint(m.part, "Koerper", (c[0] + 1, 25, 19.5), phase=0.0 if c[0] < 7 else 0.5)
        m.box(c, (24, 26), (2, 20), HERON_LEG, top="side")
        m.box(c, (24, 26), (13, 15), HERON_KNEE, front=False, back=False, side=False)
        m.box(c, (23, 27), (0, 2), HERON_LEG, top="side")
        cx = (c[0] + c[1]) / 2
        for tc, tf in ((cx - 2.6, 20.5), (cx, 19.5), (cx + 2.6, 20.5), (cx, 29)):
            m.beam((cx, 25, 0.6), (tc, tf, 0.5), 1.0, HERON_LEG)
    m.part = "Koerper"
    # Körper und angelegte Flügel (Umriss aus der Seitenansicht)
    for f in range(m.D):
        for z in range(m.H):
            p = (f + 0.5, z + 0.5)
            if inside(HERON_BODY, *p):
                m.box((2, 13), (f, f + 1), (z, z + 1), PRISM, top="side")
            if inside(HERON_WING, *p):
                m.part = "FluegelR"
                m.box((0, 2), (f, f + 1), (z, z + 1), PRISM, top="side")
                m.part = "FluegelL"
                m.box((13, 15), (f, f + 1), (z, z + 1), PRISM, top="side")
                m.part = "Koerper"
                if m.occ[7, f, z] < 0:
                    m.box((2, 13), (f, f + 1), (z, z + 1), PRISM, top="side")
    m.joint("FluegelR", "Koerper", (2, 26, 34))
    m.joint("FluegelL", "Koerper", (13, 26, 34))
    # S-förmiger Hals
    m.part = "Hals"
    m.joint("Hals", "Koerper", (7.5, 16.5, 32))
    m.box((6, 9), (14, 19), (30, 37), PRISM, top="side")
    m.box((6, 9), (13, 18), (36, 41), PRISM, top="side")
    m.box((6, 9), (15, 20), (40, 44), PRISM, top="side")
    # Kopf
    m.part = "Kopf"
    m.joint("Kopf", "Hals", (7.5, 16, 43.5))
    m.box((4, 11), (11, 19), (43, 50), PRISM, top="side")
    # Schnabel: oben lang und hell an der Spitze, unten kürzer (Unterschnabel beweglich)
    m.beam((7.5, 11.5, 44.6), (7.5, 2.5, 43.7), 2.0, HERON_BEAK, solid=True)
    m.part = "Schnabel"
    m.joint("Schnabel", "Kopf", (7.5, 11.5, 43.6))
    m.beam((7.5, 11.5, 43.3), (7.5, 3.0, 42.9), 1.5, HERON_BEAK, solid=True)
    m.part = "Kopf"
    m.beam((7.5, 2.8, 43.6), (7.5, 0.0, 43.3), 1.1, HERON_BEAK_TIP, solid=True)
    # Federkrone
    for a, b, t in (((7.5, 15, 49.5), (7.5, 13.2, 54.5), 1.3), ((7.5, 17, 49.5), (7.5, 24.5, 53.5), 1.2),
                    ((6.5, 18, 48.5), (5.5, 26.5, 47.3), 1.1), ((8.5, 18, 49), (9.5, 26, 50.3), 1.1),
                    ((5, 16, 49.5), (3.8, 20.5, 52), 1.0), ((10, 16, 49.5), (11.2, 20.5, 52), 1.0)):
        m.beam(a, b, t, PRISM_ROD, solid=True)
    m.part = "Koerper"
    # hängende Brustfedern
    for c, z1 in ((5.2, 25), (6.6, 23.5), (8.4, 23.5), (9.8, 25)):
        m.beam((c, 14.8, 33), (c, 14.0, z1), 0.9, PRISM, solid=True)
    # Prisma-Federstäbe auf dem Rücken und an den Schultern
    for a, b in (((3, 27, 34.5), (2.5, 33.5, 39.5)), ((12, 27, 34.5), (12.5, 33.5, 39.5)),
                 ((7.5, 28, 34.5), (7.5, 37.5, 38.5)), ((4, 30, 33), (3.5, 40.5, 34)),
                 ((11, 30, 33), (11.5, 40.5, 34)), ((2.5, 22, 35), (1.6, 20.5, 37.3)),
                 ((12.5, 22, 35), (13.4, 20.5, 37.3))):
        m.beam(a, b, 1.2, PRISM_ROD, solid=True)
    return m


# ---------------- Wüste ----------------
JACKAL = [("#d6a86c", 5), ("#cc9c60", 3), ("#e0b77d", 2)]
JACKAL_CREAM = [("#e6d6bc", 4), ("#dccaad", 2)]
JACKAL_DARK = [("#7a5a46", 3), ("#6a4c3b", 2)]
JACKAL_SADDLE = [("#7d5d48", 4), ("#8e6a50", 2), ("#c99a62", 2)]


def schakal():
    m = mk("DuneJackal", "schakal", 14, 52, 37,
           front=(178, 539, 10), side=(445, 539, 10), back=(172.5, 985, 11, 11.05),
           crops=[(150, 170, 340, 545), (435, 170, 960, 545), (140, 580, 360, 990), (505, 585, 940, 980)])
    kw = dict(back=False)
    # Beine mit dunklen Pfoten
    for c in ((1, 5), (9, 13)):
        m.box(c, (16, 20), (2, 14), JACKAL, **kw)
        m.box(c, (15, 20), (0, 2), JACKAL_DARK, top="side", **kw)
        m.box(c, (30, 38), (12, 20), JACKAL, **kw)
        m.box(c, (34, 38), (6, 12), JACKAL, **kw)
        m.box(c, (35, 39), (2, 6), JACKAL, **kw)
        m.box(c, (33, 39), (0, 2), JACKAL_DARK, top="side", **kw)
    # Körper und Hals
    m.box((1, 13), (16, 38), (13, 24), JACKAL, back=True)
    m.box((2, 12), (18, 36), (23, 24), JACKAL_SADDLE, side=True, back=True)
    m.box((3, 11), (12, 20), (13, 22), JACKAL, top="side", **kw)
    m.box((3, 11), (11, 17), (20, 27), JACKAL_SADDLE, top="side", **kw)
    # Schwanz in Stufen nach hinten unten, dunkle Spitze
    m.box((5, 9), (37, 41), (17, 23), JACKAL_SADDLE, top="side")
    m.box((5, 9), (40, 44), (13, 19), JACKAL, top="side")
    m.box((5, 9), (43, 47), (10, 15), JACKAL, top="side")
    m.box((5, 9), (46, 51), (8, 12), JACKAL_DARK, top="side")
    # Kopf, Schnauze, Backenfell, Ohren
    m.box((2, 12), (5, 14), (22, 30), JACKAL, top="side", **kw)
    m.box((5, 9), (0, 7), (21, 26), JACKAL, top="side", **kw)
    sym(m, (0, 2), (6, 10), (22, 25), JACKAL_CREAM, **kw)
    sym(m, (1, 5), (9, 12), (30, 33), JACKAL, **kw)
    sym(m, (1, 4), (9, 12), (33, 35), JACKAL, **kw)
    sym(m, (1, 3), (9, 11), (35, 37), JACKAL_DARK, **kw)
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((1, 5), (15, 20), 13), "BeinVL": ((9, 13), (15, 20), 13),
              "BeinHR": ((1, 5), (30, 39), 12.5), "BeinHL": ((9, 13), (30, 39), 12.5)}, 13)
    m.assign("Schwanz", (0, 14), (38, 44), (8, 24))
    m.assign("Schwanz", (5, 9), (37, 38), (17, 23))
    m.assign("Schwanz2", (0, 14), (44, 52), (0, 24))
    m.joint("Schwanz", "Koerper", (7, 37.5, 21))
    m.joint("Schwanz2", "Schwanz", (7, 44, 14))
    m.assign("Kopf", (0, 14), (0, 14), (21, 37))
    m.joint("Kopf", "Koerper", (7, 12, 23))
    m.assign("Maul", (5, 9), (0, 7), (21, 22), only="Kopf")
    m.joint("Maul", "Kopf", (7, 7, 22))
    m.assign("OhrR", (0, 5), (9, 12), (30, 37), only="Kopf")
    m.assign("OhrL", (9, 14), (9, 12), (30, 37), only="Kopf")
    m.joint("OhrR", "Kopf", (3, 10.5, 30))
    m.joint("OhrL", "Kopf", (11, 10.5, 30))
    return m


CACTUS = [("#6aa84f", 5), ("#5d9a45", 3), ("#78b65a", 2)]
ARM_TAN = [("#e2b98a", 4), ("#d6ac7c", 2), ("#ebc79c", 1)]
CORAL = [("#e9775f", 4), ("#f08a70", 2), ("#d9654e", 2)]
SPINE = [("#efe2b0", 1)]


def flower(m, c, f, z, big=False):
    """Kaktusblüte: Blütenboden, Blütenblätter an Ecken und Kanten, gelbe Mitte."""
    kw = dict(front=False, back=False, side=False)
    r = 2 if big else 1
    m.box((c - r, c + r + 1), (f - r, f + r + 1), (z, z + 1), CORAL, **kw)
    m.box((c - r + 1, c + r), (f - r + 1, f + r), (z + 1, z + 2), CORAL, **kw)
    for dc, df in ((-r, -r), (r, -r), (-r, r), (r, r), (0, -r), (0, r), (-r, 0), (r, 0)):
        if big or (dc and df):
            m.box((c + dc, c + dc + 1), (f + df, f + df + 1), (z + 1, z + 3 if big else z + 2), CORAL, **kw)
    m.decal("top", c, z + 1, "#f2c94c", f=f)


def guerteltier():
    m = mk("CactusArmadillo", "guerteltier", 23, 44, 28,
           front=(135, 523, 11), side=(490, 523, 11), back=(115, 950, 12.65),
           crops=[(110, 200, 415, 535), (475, 200, 995, 535), (110, 595, 415, 965), (525, 590, 960, 955)])
    kw = dict(back=False)
    # Beine
    for c in ((4, 9), (14, 19)):
        m.box(c, (13, 19), (0, 8), ARM_TAN, top="side", **kw)
        m.box(c, (22, 29), (0, 8), ARM_TAN, top="side", **kw)
    # Bauch
    m.box((3, 20), (12, 34), (6, 9), ARM_TAN, **kw)
    # Kaktus-Panzer: gerundete Lagen
    shell = []
    for (z0, z1), rc, (f0, f1) in (((7, 9), 10.5, (12, 34)), ((9, 18), 11.5, (11, 35.5)), ((18, 20), 10.5, (12, 34.5)),
                                    ((20, 22), 9.0, (13, 33.5)), ((22, 23), 7.0, (15, 31))):
        fc, rf = (f0 + f1) / 2, (f1 - f0) / 2
        for c in range(m.W):
            for f in range(m.D):
                if (abs(c + 0.5 - 11.5) / rc) ** 4 + (abs(f + 0.5 - fc) / rf) ** 4 <= 1:
                    m.box((c, c + 1), (f, f + 1), (z0, z1), CACTUS, back=True)
                    shell.append((c, f))
    m.box((8, 15), (18, 26), (23, 24), CACTUS, back=True)
    # Schwanz
    m.box((10, 13), (32, 37), (4, 9), ARM_TAN, top="side")
    m.box((10, 13), (36, 40), (3, 7), ARM_TAN, top="side")
    m.box((10, 13), (39, 44), (3, 5), ARM_TAN, top="side")
    # Kopf mit grüner Kopfplatte, Schnauze, Ohren
    m.box((7, 16), (4, 12), (8, 17), ARM_TAN, top="side", **kw)
    m.box((9, 14), (0, 5), (8, 13), ARM_TAN, top="side", **kw)
    m.box((8, 15), (2, 6), (13, 15), CACTUS, top="side", **kw)
    sym(m, (5, 8), (8, 10), (15, 20), ARM_TAN, **kw)
    # Blüten: oben, vorne und hinten an beiden Seiten
    flower(m, 11, 22, 24, big=True)
    for c, f in ((5, 14), (17, 14), (5, 29), (17, 29)):
        zt = max(z for z in range(m.H) if m.occ[c, f, z] >= 0) + 1
        flower(m, c, f, zt)
    # Stacheln: kurze helle Stifte rundum auf dem Panzer
    rnd = np.random.default_rng(11)
    for _ in range(9):
        f, z = int(rnd.integers(13, 34)), int(rnd.integers(9, 21))
        for s in (1, -1):
            cs = [c for c in range(m.W) if m.occ[c, f, z] >= 0]
            if not cs:
                continue
            c = min(cs) if s > 0 else max(cs) + 1
            m.beam((c, f + 0.5, z + 0.5), (c - s * 1.5, f + 0.5, z + 1.0), 0.6, SPINE)
    for _ in range(6):
        c, f = int(rnd.integers(5, 18)), int(rnd.integers(15, 32))
        zt = max(z for z in range(m.H) if m.occ[c, f, z] >= 0) + 1
        m.beam((c + 0.5, f + 0.5, zt), (c + 0.5, f + 0.2, zt + 1.2), 0.55, SPINE)
    m.typ = "vierbeiner"
    legs4(m, {"BeinVR": ((4, 9), (13, 19), 6), "BeinVL": ((14, 19), (13, 19), 6),
              "BeinHR": ((4, 9), (22, 29), 6), "BeinHL": ((14, 19), (22, 29), 6)}, 6)
    m.assign("Schwanz", (10, 13), (34, 44), (3, 9))
    m.joint("Schwanz", "Koerper", (11.5, 34, 6))
    m.assign("Kopf", (0, 23), (0, 11), (8, 28))
    m.joint("Kopf", "Koerper", (11.5, 10, 10))
    m.assign("Maul", (9, 14), (0, 5), (8, 9), only="Kopf")
    m.joint("Maul", "Kopf", (11.5, 5, 9))
    m.assign("OhrR", (5, 8), (8, 10), (15, 20), only="Kopf")
    m.assign("OhrL", (15, 18), (8, 10), (15, 20), only="Kopf")
    m.joint("OhrR", "Kopf", (7, 9, 15.5))
    m.joint("OhrL", "Kopf", (16, 9, 15.5))
    return m


FALCON = [("#e0a040", 5), ("#d18b33", 3), ("#eab452", 2)]
FALCON_CREAM = [("#efe2c8", 4), ("#e5d4b5", 2)]
FALCON_TAIL = [("#e9c37a", 3), ("#d98f3a", 3), ("#f0d9a0", 2)]
SANDSTONE = [("#e8d6b0", 4), ("#dcc89f", 2), ("#efe0c0", 1)]
FALCON_LEG = [("#e8b828", 4), ("#d9a51f", 2)]
FALCON_TALON = [("#4a4440", 1)]
FALCON_WING = [(9.6, 20.8), (12.8, 24.8), (23.3, 20.5), (35, 12), (25.3, 10), (14.3, 12.5), (9.6, 17)]


def falke():
    m = mk("SunFalcon", "falke", 23, 40, 37,
           front=(155.5, 533, 10), side=(562.5, 533, 10), back=(154.5, 955, 10),
           crops=[(145, 165, 420, 545), (550, 165, 960, 545), (145, 585, 420, 995), (605, 585, 940, 980)])
    m.typ = "vogel"
    # Sockel aus Sandstein (eigene Deko-Datei)
    m.part = "Sockel"
    m.deco.add("Sockel")
    m.box((2, 21), (8, 23), (0, 4), SANDSTONE, top="side")
    m.part = "Koerper"
    # Füße mit dunklen Krallen, Beine, Oberschenkel
    for c, toes in (((4, 10), (4, 7, 9)), ((13, 19), (13, 15, 18))):
        m.box(c, (10, 19), (4, 5), FALCON_LEG, top="side")
        for tc in toes:
            m.box((tc, tc + 1), (9, 10), (4, 5), FALCON_TALON, front=False, side=False, back=False)
        m.box((c[0] + 2, c[0] + 4), (19, 20), (4, 5), FALCON_TALON, front=False, side=False, back=False)
    for c in ((6, 10), (13, 17)):
        m.box(c, (13, 17), (5, 9), FALCON_LEG, top="side")
        m.box(c, (12, 20), (8, 14), FALCON, top="side")
    m.box((10, 13), (12, 20), (5, 11), FALCON, top="side")
    # Körper mit gewölbter Brust
    for (z0, z1), f0 in (((11, 14), 8), ((14, 24), 6), ((24, 27), 7)):
        m.box((6, 17), (f0, 21), (z0, z1), FALCON, top="side")
    # Kopf und Hakenschnabel
    m.box((7, 16), (3, 14), (25, 33), FALCON, top="side")
    m.box((10, 13), (0, 4), (28, 31), FALCON_LEG, top="side")
    m.box((10, 13), (0, 2), (26, 28), FALCON_LEG, top="side")
    # Federkrone
    m.part = "Kopf"
    for c in (8.5, 10.5, 12.5, 14.5):
        m.beam((c, 7.5, 32.5), (c + (c - 11.5) * 0.3, 10.5, 34.8), 1.1, FALCON, solid=True)
    for s in (1, -1):
        m.beam((11.5 + s * 4, 9, 31.5), (11.5 + s * 5.5, 12, 34), 1.1, FALCON, solid=True)
    m.part = "Koerper"
    # angelegte Flügel (Umriss aus der Seitenansicht)
    for f in range(m.D):
        for z in range(m.H):
            if inside(FALCON_WING, f + 0.5, z + 0.5):
                for sd, mi in (("R", False), ("L", True)):
                    m.part = "Fluegel" + sd
                    S = (lambda a, b: (23 - b, 23 - a)) if mi else (lambda a, b: (a, b))
                    m.box(S(2, 6), (f, f + 1), (z, z + 1), FALCON, top="side")
                    if 10 <= z < 23:
                        m.box(S(0, 2), (f, f + 1), (z, z + 1), FALCON, top="side")
                m.part = "Koerper"
    m.joint("FluegelR", "Koerper", (6, 16, 22.5))
    m.joint("FluegelL", "Koerper", (17, 16, 22.5))
    # lange Schwanzfedern, hinten aufgefächert
    for i, c in enumerate((9.2, 10.4, 11.5, 12.6, 13.8)):
        cend = 11.5 + (c - 11.5) * 1.8
        zend = (3.5, 6.5, 4.5, 7.5, 5.0)[i]
        m.part = "Schwanz"
        m.beam((c, 21, 13 - i * 0.3), (cend, 38.5 - abs(c - 11.5) * 1.2, zend), 1.3, FALCON_TAIL, solid=True)
    m.part = "Koerper"
    m.joint("Schwanz", "Koerper", (11.5, 21, 12.5))
    for sd, c in (("R", (4, 10)), ("L", (13, 19))):
        m.assign("Bein" + sd, c, (9, 21), (4, 5))
        m.assign("Bein" + sd, (c[0] + 2, c[0] + 4) if sd == "R" else (c[1] - 4, c[1] - 2), (13, 17), (5, 8))
        m.joint("Bein" + sd, "Koerper", ((c[0] + c[1]) / 2 + (0.5 if sd == "R" else -0.5), 15, 8.5),
                phase=0.0 if sd == "R" else 0.5)
    m.assign("Kopf", (0, 23), (0, 14), (25, 37))
    m.joint("Kopf", "Koerper", (11.5, 10, 26))
    m.assign("Schnabel", (10, 13), (1, 4), (28, 29), only="Kopf")
    m.joint("Schnabel", "Kopf", (11.5, 4, 29))
    return m


SAND_SC = [("#d4a663", 5), ("#c69654", 3), ("#dfb877", 2)]
SAND_SC_DARK = [("#a8793f", 3), ("#976b37", 2)]
GOLD = [("#f0b829", 4), ("#e5a51f", 2), ("#f7cc4f", 2)]


def skorpion():
    # Schräg von oben gezeichnete Vorlage: Form nach Maß (1 Block = 10 Bildpunkte der Seitenansicht),
    # Farben als Paletten, Augen und Mund als feste Farben.
    m = mk("SandScorpion", "skorpion", 32, 42, 34,
           front=(110, 520, 10), side=(530, 520, 10), back=(110, 960, 10),
           crops=[(85, 180, 460, 560), (525, 190, 950, 535), (85, 620, 460, 965), (525, 575, 960, 985)])
    kw = dict(front=False, back=False, side=False)
    C = 16
    # Körper: Kopfbrust und drei Rückensegmente
    m.box((11, 21), (12, 19), (9, 16), SAND_SC, **kw)
    m.box((12, 20), (13, 18), (16, 17), SAND_SC, **kw)
    m.box((10, 22), (19, 26), (9, 17), SAND_SC, **kw)
    m.box((11, 21), (26, 30), (10, 16), SAND_SC, **kw)
    m.box((12, 20), (30, 34), (10, 16), SAND_SC, **kw)
    for f in (19, 26, 30):  # dunkle Fugen zwischen den Segmenten
        for c in range(10, 22):
            for z in range(9, 17):
                if m.occ[c, f, z] >= 0 and m.occ[c, f - 1, z] >= 0:
                    pass
        for c in range(10, 22):
            try:
                zt = max(z for z in range(m.H) if m.occ[c, f, z] >= 0)
                m.decal("top", c, zt, "#a9814c", f=f)
            except ValueError:
                pass
    # Gesicht: goldene Augen, Mund, kleine Kieferzangen
    for c in (13, 18):
        m.decal("front", c, 13, "#f2b632", f=12)
        m.decal("front", c, 12, "#8a5a1c", f=12)
    for c in (15, 16):
        m.decal("front", c, 11, "#4a2e1a", f=12)
    for c in (13, 18):
        m.box((c, c + 1), (11, 12), (8, 10), SAND_SC_DARK, **kw)
    # Scheren mit Armen und Zangen
    for s in (1, -1):
        def X(c):
            return C + s * (c - C)
        def B(a, b):
            return (a, b) if s > 0 else (2 * C - b, 2 * C - a)
        sd = "R" if s > 0 else "L"
        m.part = "Schere" + sd
        m.joint(m.part, "Koerper", (X(11), 14, 11))
        m.box(B(2, 10), (4, 12), (2, 9), SAND_SC, **kw)
        m.beam((X(11), 14, 11), (X(7), 11, 7), 3.0, SAND_SC)
        m.beam((X(8.2), 6, 7.5), (X(9.6), 1, 7.6), 1.7, SAND_SC)
        m.beam((X(7.6), 6, 4.3), (X(9.2), 1.5, 4.0), 1.7, SAND_SC)
        # Beine: je vier, seitlich aufgefächert
        for i, (fa, ang) in enumerate(((15, -42), (19, -14), (23, 14), (27, 42))):
            r = math.radians(ang)
            dc, df = s * math.cos(r), math.sin(r)
            a0 = (C + s * 5.5, fa, 11)
            m.part = f"Bein{i + 1}{sd}"
            m.joint(m.part, "Koerper", a0, phase=((i + (s < 0)) % 2) * 0.5)
            knee = (a0[0] + dc * 5.5, a0[1] + df * 5.5, 13.0)
            foot = (a0[0] + dc * 9.5, a0[1] + df * 9.5, 0.8)
            m.beam(a0, knee, 3.0, SAND_SC)
            m.beam((knee[0], knee[1], knee[2] + 0.4), foot, 2.7, SAND_SC)
            m.beam((foot[0], foot[1], 0.7), (foot[0] + dc * 1.4, foot[1] + df * 1.4, 0.6), 1.4, SAND_SC_DARK)
    # Schwanz: Segmentkette nach oben und vorne, goldener Stachel
    m.typ = "achtbeiner"
    pts = [(32.5, 13), (36, 15.8), (38.4, 19.4), (39.4, 23.2), (38.2, 26.9), (35, 29.2)]
    for i in range(len(pts) - 1):
        (f0, z0), (f1, z1) = pts[i], pts[i + 1]
        m.part = "Schwanz" if i == 0 else f"Schwanz{i + 1}"
        m.joint(m.part, "Koerper" if i == 0 else ("Schwanz" if i == 1 else f"Schwanz{i}"), (C, f0, z0))
        u = np.array([f1 - f0, z1 - z0])
        p0, p1 = np.array([f0, z0]) + u * 0.06, np.array([f1, z1]) - u * 0.06
        m.beam((C, p0[0], p0[1]), (C, p1[0], p1[1]), 4.8 - i * 0.2, SAND_SC_DARK if i % 2 else SAND_SC)
    m.part = "Stachel"
    m.joint("Stachel", "Schwanz5", (C, 35, 29.2))
    m.beam((C, 34.6, 29.2), (C, 29.5, 28.4), 4.4, GOLD, solid=True)
    m.beam((C, 29.8, 27.6), (C, 26, 25.6), 1.5, GOLD, solid=True)
    m.part = "Koerper"
    return m


ANIMALS = {
    "WiesenSchaf": schaf,
    "WiesenHase": hase,
    "WiesenBiene": biene,
    "WiesenFrosch": frosch,
    "MoosFuchs": fuchs,
    "PilzDachs": dachs,
    "RindenHirsch": hirsch,
    "WaldEule": eule,
    "QuarzSchildkroete": schildkroete,
    "SaphirOtter": otter,
    "KieselKrabbe": krabbe,
    "PrismaReiher": reiher,
    "DuneJackal": schakal,
    "CactusArmadillo": guerteltier,
    "SunFalcon": falke,
    "SandScorpion": skorpion,
}
