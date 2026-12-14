"""
Baukasten für Tiere aus Vorlagen mit vier Ansichten (Welt 5 bis 8):
Die Klötzchenform ist die Schnittmenge der Umrisse aus Vorder- und Seitenansicht
(jede Zelle muss in beiden Ansichten zum Tier gehören). Was so nicht eindeutig ist
(Schwanz- und Schnauzenbreite, Flügel), wird je Tier mit einem Grundriss (top) oder
eigenen Teilen nachgebessert. Farben kommen wie bei allen Tieren aus den Ansichten.
"""

import math

import numpy as np
from scipy import ndimage as ndi

from voxmodel import View, VoxModel
from vorlage_ansichten import views


def cellmask(mask, x0, yb, s, ncols, nrows, thr=0.5):
    out = np.zeros((ncols, nrows), bool)
    for c in range(ncols):
        xa, xb = x0 + c * s, x0 + (c + 1) * s
        for z in range(nrows):
            ya, yb2 = yb - (z + 1) * s, yb - z * s
            sub = mask[max(int(round(ya)), 0):max(int(round(yb2)), 0), max(int(round(xa)), 0):max(int(round(xb)), 0)]
            out[c, z] = sub.size > 0 and sub.mean() > thr
    return out


def palette_from(a, mask):
    px = a[mask]
    lum = px.sum(1)
    pal = []
    for q, w in ((0.25, 2), (0.5, 5), (0.75, 2)):
        v = np.quantile(lum, q)
        sel = np.abs(lum - v) < 25
        col = np.median(px[sel], 0) if sel.any() else np.median(px, 0)
        pal.append(("#%02x%02x%02x" % tuple(int(x) for x in col), w))
    return pal


def hexpal(*cols):
    return [(c, w) for c, w in zip(cols, (5, 3, 2, 1))]


class Hull:
    def __init__(self, name, H, hoehe, typ="vierbeiner", thr=0.5, sym=True, pad=12, back=True, rob=0.15, gleich=False):
        """H = Blöcke für die Körperhöhe (ohne dünne Spitzen wie Flammen oder Stacheln)."""
        path, a, bg, v = views(name)
        self.a, self.v = a, v

        def scale(k):
            x0, y0, x1, yb = v[k]["box"]
            w = v[k]["mask"][y0:yb].sum(1)
            yr = y0 + int(np.where(w >= rob * w.max())[0][0])
            return (yb - yr) / H, (yb - y0)
        (sf, hf), (ss, hs), (sb, hb) = scale("front"), scale("side"), scale("back")
        if gleich:  # alle Ansichten im selben Bildmaßstab (Vorderansicht leicht von oben gezeichnet)
            sf = sb = ss
        Hg = int(math.ceil(max(hf / sf, hs / ss))) + 1
        fx0, fy0, fx1, fyb = v["front"]["box"]
        sx0, sy0, sx1, syb = v["side"]["box"]
        bx0, by0, bx1, byb = v["back"]["box"]
        W = int(round((fx1 - fx0) / sf))
        D = int(round((sx1 - sx0) / ss))
        x0f = (fx0 + fx1) / 2 - W * sf / 2
        x0b = (bx0 + bx1) / 2 - W * sb / 2
        m = VoxModel(name, W, D, Hg, {"front": View(a, x0f, fyb, sf), "side": View(a, sx0, syb, ss),
                                      "back": View(a, x0b, byb, sb)})
        m.bg = bg
        m.typ = typ
        m.px = hoehe / H
        m.ref_img = path
        m.ref_crops = []
        for k in ("front", "side", "back", "q"):
            x0, y0, x1, y1 = v[k]["box"]
            m.ref_crops.append((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, 1024), min(y1 + pad + 10, 1024)))
        self.back_ok = back
        self.m, self.W, self.D, self.H = m, W, D, Hg
        H = Hg
        F = cellmask(v["front"]["mask"], x0f, fyb, sf, W, H, thr)
        if sym:
            F = F | F[::-1]
        S = cellmask(v["side"]["mask"], sx0, syb, ss, D, H, thr)
        self.F, self.S = F, S
        m.Fmask = F
        self.occ = F[:, None, :] & S[None, :, :]
        self.pal = palette_from(a, v["front"]["mask"] | v["side"]["mask"])
        self.C = W / 2.0

    # ---------------------------------------------------------------- Form nachbessern
    def top(self, outline, z=(0, None), skip_f=()):
        """Grundriss: outline = [(f, halbe Breite), ...] (linear dazwischen), gilt für z-Bereich.
        skip_f: Tiefenbereiche, die ausgenommen sind (z. B. dort, wo Beine seitlich abstehen)."""
        fs = np.array([p[0] for p in outline], float)
        hw = np.array([p[1] for p in outline], float)
        z0, z1 = z[0], z[1] if z[1] is not None else self.H
        for f in range(self.D):
            if f + 0.5 < fs[0] or f + 0.5 > fs[-1] or any(a <= f < b for a, b in skip_f):
                continue
            h = np.interp(f + 0.5, fs, hw)
            for c in range(self.W):
                if abs(c + 0.5 - self.C) > h + 1e-6:
                    self.occ[c, f, z0:z1] = False

    def round(self, f=(0, None), z=(0, None), p=3.0, k=1.0, nur_oben=False):
        """Querschnitt je Tiefe f abrunden (Superellipse mit Exponent p): macht aus Kastenformen
        runde Körper. Gilt nur für Zellen im z-Bereich; Breite/Höhe je f aus dem, was da ist."""
        z0, z1 = z[0], z[1] if z[1] is not None else self.H
        f1 = f[1] if f[1] is not None else self.D
        for ff in range(f[0], f1):
            sl = self.occ[:, ff, z0:z1]
            idx = np.argwhere(sl)
            if len(idx) == 0:
                continue
            w = np.abs(idx[:, 0] + 0.5 - self.C).max()
            za, zb = idx[:, 1].min(), idx[:, 1].max() + 1
            zc, hz = (za + zb) / 2, (zb - za) / 2
            for c, zz in idx:
                u = abs(c + 0.5 - self.C) / w
                v = abs(zz + 0.5 - zc) / hz
                if nur_oben and zz + 0.5 < zc:
                    v = 0.0
                if u ** p + v ** p > k * (1 + 1e-6) and u > 0.35 and v > 0.35:
                    self.occ[c, ff, z0 + zz] = False

    def erode(self, z=(0, None), it=1, c=(0, None), f=(0, None)):
        """Äußere Schicht (waagerecht) im Bereich abtragen, z. B. für Leuchtsäume um Flammen."""
        sub = np.zeros_like(self.occ)
        sub[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = True
        st = np.zeros((3, 3, 3), bool)
        st[:, 1, 1] = st[1, :, 1] = True
        er = ndi.binary_erosion(self.occ, st, iterations=it)
        self.occ[sub & ~er] = False

    def restore(self, c=(0, None), f=(0, None), z=(0, None)):
        """Zellen aus der reinen Umriss-Schnittmenge (Vorder- und Seitenansicht) im Bereich wieder
        einsetzen, z. B. Rückenzacken, die das Abrunden entfernt hat."""
        full = self.F[:, None, :] & self.S[None, :, :]
        r = np.zeros_like(self.occ)
        r[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = True
        self.occ |= full & r

    def keep(self, fn, f=(0, None), z=(0, None)):
        """Im Bereich nur Zellen behalten, für die fn(abstand_zur_mitte, f, z) wahr ist."""
        z1 = z[1] if z[1] is not None else self.H
        f1 = f[1] if f[1] is not None else self.D
        for c in range(self.W):
            dc = abs(c + 0.5 - self.C)
            for ff in range(f[0], f1):
                for zz in range(z[0], z1):
                    if self.occ[c, ff, zz] and not fn(dc, ff + 0.5, zz + 0.5):
                        self.occ[c, ff, zz] = False

    def cut(self, c=(0, None), f=(0, None), z=(0, None)):
        self.occ[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = False

    def add(self, c, f, z):
        self.occ[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = True

    # ---------------------------------------------------------------- bauen
    def build(self, pal=None, top="mix"):
        m = self.m
        m.part = "Koerper"
        m.fill(self.occ.copy(), pal or self.pal, top=top, back=self.back_ok)
        return m

    def region(self, c=(0, None), f=(0, None), z=(0, None)):
        r = np.zeros_like(self.occ)
        r[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = True
        return r & (self.m.occ >= 0)

    def part(self, name, parent, pivot, c=(0, None), f=(0, None), z=(0, None), only="Koerper", phase=0.0):
        m = self.m
        r = self.region(c, f, z)
        if only:
            r &= m.plab == m.pid(only)
        if not r.any():
            print(f"  ! Teil {name} ist leer und wird weggelassen")
            return r
        m.assign_mask(name, r)
        m.joint(name, parent, pivot, phase)
        return r

    def legs(self, z_top, f=(0, None), min_cells=12, pivot_z=None, parent="Koerper", outside=None, pivot_c=None):
        """Beine = zusammenhängende Klötzchen unterhalb z_top (mit outside=hw nur außerhalb des Rumpfs
        |c - Mitte| > hw). Benennung nach Lage. pivot_c: Abstand des Gelenks von der Mitte."""
        m = self.m
        sub = (m.occ >= 0) & (m.plab == m.pid("Koerper"))
        sub[:, :, z_top:] = False
        if outside is not None:
            for c in range(self.W):
                if abs(c + 0.5 - self.C) <= outside:
                    sub[c] = False
        sub[:, :f[0], :] = False
        if f[1] is not None:
            sub[:, f[1]:, :] = False
        lab, n = ndi.label(sub)
        comps = []
        for i in range(1, n + 1):
            cm = lab == i
            if cm.sum() < min_cells:
                continue
            idx = np.argwhere(cm)
            comps.append((cm, idx[:, 0].mean() + 0.5, idx[:, 1].mean() + 0.5))
        right = sorted([x for x in comps if x[1] < self.C], key=lambda x: x[2])
        left = sorted([x for x in comps if x[1] >= self.C], key=lambda x: x[2])
        names = []
        for side, lst in (("R", right), ("L", left)):
            k = len(lst)
            for i, (cm, cc, ff) in enumerate(lst):
                if k == 1:
                    nm = "Bein" + side
                    ph = 0.0 if side == "R" else 0.5
                elif k == 2:
                    nm = "Bein" + ("V" if i == 0 else "H") + side
                    ph = 0.0 if (nm in ("BeinVR", "BeinHL")) else 0.5
                else:
                    nm = f"Bein{i + 1}{side}"
                    ph = ((i + (side == "L")) % 2) * 0.5
                m.assign_mask(nm, cm)
                pc = cc if pivot_c is None else self.C + (pivot_c if cc > self.C else -pivot_c)
                m.joint(nm, parent, (pc, ff, pivot_z if pivot_z is not None else z_top), ph)
                names.append(nm)
        return names
