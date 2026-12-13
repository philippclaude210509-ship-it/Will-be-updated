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
    # Beine mit Hufen
    for c in ((3, 5), (9, 11)):
        for f in ((7, 9), (16, 18)):
            m.box(c, f, (1, 4), TAN)
            m.box(c, f, (0, 1), HOOF)
    # Körper
    for c in ((2, 6), (8, 12)):
        for f in ((6, 10), (15, 19)):
            m.box(c, f, (4, 5), WOOL)
    m.box((2, 12), (6, 19), (5, 6), WOOL)
    m.box((1, 13), (5, 20), (6, 15), WOOL)
    m.box((5, 8), (20, 22), (8, 12), WOOL)  # Schwanz
    # Kopf
    m.box((3, 11), (3, 10), (11, 18), TAN)  # Gesicht
    sym(m, (2, 3), (4, 10), (11, 18), WOOL)  # Wolle an den Kopfseiten
    m.box((5, 9), (0, 3), (11, 15), TAN)  # Schnauze
    m.box((3, 11), (3, 10), (18, 19), WOOL)  # Woll-Kappe
    m.box((4, 10), (3, 10), (19, 20), WOOL)
    m.box((5, 9), (4, 9), (20, 21), WOOL)
    m.box((5, 9), (2, 3), (17, 19), WOOL)  # Stirnlocke
    sym(m, (0, 3), (5, 6), (17, 19), TAN)  # Ohren
    sym(m, (1, 3), (5, 6), (16, 17), TAN)
    eyes(m, 3, 9, 15)
    return m


# ------------------------------------------------------------------ Hase
FUR = [("#d4b186", 6), ("#cfac81", 2), ("#d9b98f", 2)]
FUR_LIGHT = [("#ead8b8", 4), ("#e2cda9", 2), ("#f0e2c6", 1)]


def hase():
    m = mk("WiesenHase", "hase", 18, 23, 27,
           front=(153.5, 531.4, 13.2), side=(607.6, 531.4, 13.1, 13.2), back=(152.2, 961, 13.2),
           crops=[(140, 170, 405, 545), (580, 170, 920, 545), (140, 585, 410, 975), (595, 585, 905, 985)])
    # Hinterpfoten und Keulen
    sym(m, (2, 4), (10, 17), (0, 2), FUR, back=False)
    sym(m, (2, 4), (12, 18), (2, 8), FUR, back=False)
    # Körper und Brust
    m.box((4, 14), (9, 19), (4, 12), FUR, back=False)
    m.box((4, 14), (4, 9), (4, 9), FUR, back=False)
    # Vorderbeine mit Pfoten
    sym(m, (4, 7), (5, 7), (2, 7), FUR, back=False)
    sym(m, (4, 7), (3, 7), (0, 2), FUR_LIGHT, back=False)
    # Schwanz (Kreuzform von hinten)
    m.box((8, 10), (19, 22), (4, 10), FUR_LIGHT, back=False)
    m.box((7, 11), (19, 21), (5, 9), FUR_LIGHT, back=False)
    m.box((8, 10), (22, 23), (6, 8), FUR_LIGHT, back=False)
    # Kopf, Wangen, Schnauze
    m.box((4, 14), (1, 9), (9, 18), FUR, back=False)
    m.box((7, 11), (2, 8), (18, 19), FUR, back=False)
    m.box((3, 15), (1, 7), (10, 13), FUR, back=False)
    m.box((7, 11), (0, 1), (10, 13), FUR_LIGHT, back=False)
    # Ohren (stufig nach außen)
    sym(m, (4, 8), (6, 8), (18, 21), FUR, back=False)
    sym(m, (3, 7), (6, 8), (21, 25), FUR, back=False)
    sym(m, (4, 6), (6, 8), (25, 26), FUR, back=False)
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
    m.box((4, 12), (3, 16), (2, 10), DARK, top="side", back=False)  # Körper (Streifen aus der Seitenansicht)
    for c in (5, 10):
        for f in (7, 10, 13):
            m.box((c, c + 1), (f, f + 1), (0, 2), DARK, front=False, back=False, side=False)  # Beine
        m.box((c, c + 1), (2, 3), (7, 9), DARK, front=False, side=False)  # Fühler
        m.box((c, c + 1), (0, 3), (9, 10), DARK, front=False, side=False)
    m.box((7, 9), (16, 18), (6, 7), DARK, front=False, back=False, side=False)  # Stachel
    # Flügel: dünne Platten, schräg nach oben-außen (ca. 25 Grad wie in der Vorlage)
    m.slab((0, 7.5), (8.5, 13.5), 10, 0.5, 7.5, 25, wing_tex)
    m.slab((8.5, 16), (8.5, 13.5), 10, 0.5, 8.5, 25, wing_tex)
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
    # Körper mit abfallendem Rücken
    m.box((6, 19), (4, 19), (1, 10), GREEN, back=False)
    m.box((7, 18), (8, 18), (10, 12), GREEN, back=False)
    m.box((8, 17), (8, 16), (12, 14), GREEN, back=False)
    m.box((9, 16), (8, 14), (14, 15), GREEN, back=False)
    # Hinterbeine: Schenkel, Füße, Zehen
    sym(m, (2, 6), (12, 20), (3, 9), GREEN, back=False)
    sym(m, (1, 6), (11, 19), (0, 2), GREEN, back=False)
    for c in (0, 2, 4):
        sym(m, (c, c + 1), (9, 11), (0, 1), GDARK, back=False)
    # Vorderbeine schräg, mit Fuß und Zehen
    sym(m, (6, 9), (6, 9), (6, 9), GREEN, back=False)
    sym(m, (6, 9), (5, 8), (3, 6), GREEN, back=False)
    sym(m, (6, 9), (4, 7), (1, 3), GREEN, back=False)
    for c in (5, 7, 9):
        sym(m, (c, c + 1), (1, 5), (0, 1), GDARK, back=False)
    # Kopf, Kopfplatte, Augenhügel
    m.box((5, 20), (0, 8), (9, 15), GREEN, back=False)
    m.box((10, 15), (3, 12), (15, 17), GREEN, back=False)
    sym(m, (6, 11), (2, 7), (15, 18), GREEN, back=False)
    sym(m, (7, 10), (3, 6), (18, 20), GREEN, back=False)
    return m


ANIMALS = {
    "WiesenSchaf": schaf,
    "WiesenHase": hase,
    "WiesenBiene": biene,
    "WiesenFrosch": frosch,
}
