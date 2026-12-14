"""
Schrägansicht (3/4-Ansicht) der Vorlage als dritte Vorgabe:
1. Blickwinkel (Drehung theta um die Hochachse, Neigung phi von oben) und Maßstab werden so
   gesucht, dass der Umriss der Klötzchen in dieser Ansicht am besten zur Vorlage passt.
2. carve(): Klötzchen, die in der Schrägansicht außerhalb des Umrisses liegen, werden entfernt
   (so entsteht die Tiefe/Rundung, die Vorder- und Seitenansicht allein nicht zeigen).
3. colors(): Flächen, die man in der Schrägansicht sieht (vor allem die Oberseiten), bekommen
   ihre Farbe direkt aus diesem Bild.
Koordinaten: X = c - Mitte (c groß = linke Körperseite), Y = f (Tiefe ab vorne), Z = z.
"""

import math

import numpy as np
from scipy import ndimage as ndi


class QView:
    def __init__(self, img, mask, box, C):
        self.img, self.C = img, C
        x0, y0, x1, yb = box
        self.box = box
        self.mask = mask
        self.ok = False

    # ------------------------------------------------------------ Projektion
    def _uvw(self, c, f, z, th=None, ph=None):
        th = self.th if th is None else th
        ph = self.ph if ph is None else ph
        X, Y, Z = c - self.C, f, z
        st, ct, sp, cp = math.sin(th), math.cos(th), math.sin(ph), math.cos(ph)
        u = X * ct + Y * st
        d = -X * st + Y * ct
        v = Z * cp + d * sp
        w = d * cp - Z * sp          # Abstand zur Kamera (kleiner = näher)
        return u, v, w

    def proj(self, c, f, z):
        u, v, w = self._uvw(c, f, z)
        return self.ox + u * self.sx, self.oy - v * self.sy, w

    def _render(self, pts, th, ph):
        u, v, _ = self._uvw(pts[:, 0], pts[:, 1], pts[:, 2], th, ph)
        ext = 0.5 * (abs(math.cos(th)) + abs(math.sin(th)))
        ua, ub = u.min() - ext, u.max() + ext
        va, vb = v.min() - 0.5, v.max() + 0.5
        x0, y0, x1, yb = self.box
        sx, sy = (x1 - x0) / (ub - ua), (yb - y0) / (vb - va)
        s = math.sqrt(sx * sy)               # ein Maßstab für beide Richtungen (keine Verzerrung)
        sx = sy = s
        ox = (x0 + x1) / 2 - (ua + ub) / 2 * s
        oy = yb + va * s                     # Füße auf die Bodenlinie
        k = 2  # halbe Auflösung reicht für den Vergleich
        Hh, Ww = (yb - y0) // k + 1, (x1 - x0) // k + 1
        can = np.zeros((Hh, Ww), bool)
        xs = ((ox + u * sx - x0) / k).astype(int)
        ys = ((oy - v * sy - y0) / k).astype(int)
        r = max(1, int(round(0.55 * min(sx, sy) / k)))
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                xx, yy = np.clip(xs + dx, 0, Ww - 1), np.clip(ys + dy, 0, Hh - 1)
                can[yy, xx] = True
        ref = self.mask[y0:yb:k, x0:x1:k][:Hh, :Ww]
        can = can[:ref.shape[0], :ref.shape[1]]
        iou = (can & ref).sum() / max(1, (can | ref).sum())
        return iou, (sx, sy, ox, oy)

    def fit(self, occ):
        idx = np.argwhere(occ).astype(float) + 0.5
        if len(idx) > 6000:
            idx = idx[np.random.default_rng(0).choice(len(idx), 6000, replace=False)]
        best = (-1, None)
        for thd in range(25, 60, 5):
            for phd in range(8, 40, 4):
                iou, prm = self._render(idx, math.radians(thd), math.radians(phd))
                iou -= 0.002 * abs(thd - 40) + 0.002 * abs(phd - 15)  # übliche Schrägansicht bevorzugen
                if iou > best[0]:
                    best = (iou, (thd, phd, prm))
        # verfeinern
        thd, phd, _ = best[1]
        for t2 in np.arange(thd - 4, thd + 5, 2):
            for p2 in np.arange(max(8, phd - 4), phd + 5, 2):
                iou, prm = self._render(idx, math.radians(t2), math.radians(p2))
                iou -= 0.002 * abs(t2 - 40) + 0.002 * abs(p2 - 15)
                if iou > best[0]:
                    best = (iou, (t2, p2, prm))
        iou, (thd, phd, (sx, sy, ox, oy)) = best
        self.th, self.ph = math.radians(thd), math.radians(phd)
        self.sx, self.sy, self.ox, self.oy = sx, sy, ox, oy
        self.iou, self.ok = iou, True
        return iou, thd, phd

    # ------------------------------------------------------------ Schnitzen
    def carve(self, occ, tol=0.45, keep=None):
        """Entfernt Klötzchen, deren Mitte in der Schrägansicht außerhalb des Umrisses liegt.
        tol: Toleranz in Blöcken. keep: Maske von Zellen, die nie entfernt werden."""
        r = max(1, int(round(tol * min(self.sx, self.sy))))
        m = ndi.binary_dilation(self.mask, iterations=r)
        idx = np.argwhere(occ)
        x, y, _ = self.proj(idx[:, 0] + 0.5, idx[:, 1] + 0.5, idx[:, 2] + 0.5)
        xi, yi = np.clip(x.astype(int), 0, m.shape[1] - 1), np.clip(y.astype(int), 0, m.shape[0] - 1)
        out = ~m[yi, xi]
        rem = idx[out]
        n = 0
        for c, f, z in rem:
            if keep is not None and keep[c, f, z]:
                continue
            occ[c, f, z] = False
            n += 1
        return n

    # ------------------------------------------------------------ Farben
    def zbuffer(self, occ):
        """Sichtbarkeit wird per Strahl durch das Klötzchengitter geprüft (Richtung zur Kamera)."""
        self.zb = occ.copy()
        st, ct, sp, cp = math.sin(self.th), math.cos(self.th), math.sin(self.ph), math.cos(self.ph)
        self.tocam = np.array([st * cp, -ct * cp, sp])

    def visible(self, c, f, z, eps=0.02):
        occ = self.zb
        p = np.array([c, f, z], float) + self.tocam * eps
        stepv = self.tocam * 0.25
        W, D, H = occ.shape
        for _ in range(int(4 * (W + D + H))):
            p += stepv
            i, j, k = int(math.floor(p[0])), int(math.floor(p[1])), int(math.floor(p[2]))
            if not (0 <= i < W and 0 <= j < D and 0 <= k < H):
                return True
            if occ[i, j, k]:
                return False
        return True

    def sample(self, c, f, z, rad=None):
        x, y, w = self.proj(c, f, z)
        xi, yi = int(x), int(y)
        if not (0 <= yi < self.img.shape[0] and 0 <= xi < self.img.shape[1]):
            return None
        if not self.visible(c, f, z):     # verdeckt
            return None
        if not self.mask[yi, xi]:
            return None
        r = rad or max(1, int(0.18 * min(self.sx, self.sy)))
        p = self.img[max(yi - r, 0):yi + r + 1, max(xi - r, 0):xi + r + 1].reshape(-1, 3)
        return np.median(p, 0)
