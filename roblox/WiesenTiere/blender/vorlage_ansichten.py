"""
Findet in einer Vorlage (1024 x 1024, vier Ansichten) Vorder-, Seiten-, Rück- und Schrägansicht
und liefert je Ansicht Umriss (Maske), Rahmen und Bodenlinie.
"""

import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "vorlagen")

ROW = {"ShadowAlligator", "SwampBasilisk", "EmberPhoenixChick"}  # vier Ansichten in einer Reihe
SCHATTEN = {"ShadowAlligator", "EmberSalamander", "AshScorpion", "MagmaGolem", "EmberPhoenixChick", "MireNewt", "WispToad", "SwampBasilisk"}  # grauer Bodenschatten, der nicht zum Tier gehört
HELL = {"SnowLeopard", "GlacierMammoth"}  # helle Pfoten: kein Entfernen von Bodenschatten
YMIN = {"AshScorpion": 175, "WispToad": 125, "ShadowAlligator": 300, "SwampBasilisk": 300, "EmberPhoenixChick": 300}


def load(name):
    p = os.path.join(REF, name + ".jpg")
    return p, np.asarray(Image.open(p).convert("RGB")).astype(float)


def raw_mask(a, T=40, TS=18):
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((a - bg) ** 2).sum(-1))
    sat = a.max(-1) - a.min(-1)
    m = (d > T) | ((sat > TS) & (d > 12))
    return ndi.binary_opening(m, iterations=1), bg, d, sat


def clean(m, keep=0.02):
    lab, n = ndi.label(ndi.binary_closing(m, iterations=2))
    if n == 0:
        return m
    sizes = ndi.sum(m, lab, range(1, n + 1))
    ok = [i + 1 for i, s in enumerate(sizes) if s >= keep * sizes.max()]
    return np.isin(lab, ok) & m


def gaps(proj, lo, hi, k):
    z = proj[lo:hi] == 0
    runs, i = [], 0
    while i < len(z):
        if z[i]:
            j = i
            while j < len(z) and z[j]:
                j += 1
            if i > 0 and j < len(z):
                runs.append((j - i, lo + (i + j) // 2))
            i = j
        else:
            i += 1
    runs.sort(reverse=True)
    return sorted(c for _, c in runs[:k - 1])


def views(name):
    path, a = load(name)
    m, bg, d, sat = raw_mask(a)
    m[:YMIN.get(name, 150)] = False
    if name in SCHATTEN:
        lum = a.mean(-1)
        m &= ~((lum > 85) & (lum < 225) & (sat < 16))
        m = ndi.binary_opening(m, iterations=1)
    m = clean(m)
    strict = (d > 70) | ((sat > 40) & (d > 30))  # ohne hellen Schatten (für die Bodenlinie)
    rows = np.where(m.any(1))[0]
    y0, y1 = rows[0], rows[-1] + 1
    if name in ROW:
        cuts = [0] + gaps(m.sum(0), 0, 1024, 4) + [1024]
        boxes = [(cuts[i], y0, cuts[i + 1], y1) for i in range(4)]
    else:
        ym = gaps(m.sum(1), y0, y1, 2)[0]
        boxes = []
        for ya, yb in ((y0, ym), (ym, y1)):
            xm = gaps(m[ya:yb].sum(0), 0, 1024, 2)[0]
            boxes += [(0, ya, xm, yb), (xm, ya, 1024, yb)]
    out = {}
    for nm, (xa, ya, xb, yb) in zip(("front", "side", "back", "q"), boxes):
        sub = np.zeros_like(m)
        sub[ya:yb, xa:xb] = m[ya:yb, xa:xb]
        sub = ndi.binary_fill_holes(clean(sub, 0.03))
        r = np.where(sub.any(1))[0]
        c = np.where(sub.any(0))[0]
        st = strict & sub
        cnt = st.sum(1)
        ground = int(np.where(cnt >= 3)[0][-1]) + 1
        sub[ground:] = False
        # grauer Schatten direkt am Boden (unter den Füßen): unbunte, mittelhelle Pixel entfernen
        r0 = np.where(sub.any(1))[0][0]
        band = max(4, int((ground - r0) * 0.05))
        lum, low = a.mean(-1), np.zeros_like(sub)
        low[ground - band:ground] = True
        if name not in HELL:
            sub &= ~(low & (sat < 16) & (lum > 85) & (lum < 235))
        cnt = (strict & sub).sum(1)
        ground = int(np.where(cnt >= 3)[0][-1]) + 1
        sub[ground:] = False
        out[nm] = dict(box=(int(c[0]), int(r[0]), int(c[-1]) + 1, ground), mask=sub)
    return path, a, bg, out
