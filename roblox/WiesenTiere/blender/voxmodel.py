"""
Voxel-Tiere nach Vorlage: einzelne Klötzchen, Farben direkt aus den Vorlage-Ansichten.

Koordinaten in Blöcken:
  c = Spalte in der Vorderansicht (0 = links im Bild = rechte Körperseite des Tiers)
  f = Tiefe ab der Schnauze (0 = ganz vorne), entspricht der Spalte in der Seitenansicht
  z = Höhe (0 = Boden)

Jede sichtbare Blockseite bekommt 2 x 2 Farbfelder (SUB), gemessen in der Vorlage:
  Vorderseite -> Vorderansicht, Rückseite -> Rückansicht, linke/rechte Seite -> Seitenansicht.
Seiten, die in der jeweiligen Ansicht verdeckt sind, und Ober-/Unterseiten bekommen
Farben aus der Palette des Blocks (oder per 'top' aus der Seitenansicht).
"""

import random

import numpy as np

SUB = 2
BG = np.array([239.0, 238.0, 233.0])
DIRS = {  # name: (achse, vorzeichen) in (c, f, z); 'front' zeigt zu kleinerem f
    "front": (1, -1), "back": (1, +1), "cpos": (0, +1), "cneg": (0, -1), "top": (2, +1), "bottom": (2, -1),
}


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


class View:
    def __init__(self, img, x0, yb, s, sy=None):
        self.img, self.x0, self.yb = img, x0, yb
        self.sx, self.sy = s, (sy or s)

    def sample(self, col, z, du, dv):
        """Farbe des Unterfelds (du, dv in 0..SUB-1) der Zelle (col, z); du läuft im Bild nach rechts."""
        k = 1.0 / SUB
        xa = self.x0 + (col + du * k + 0.2 * k) * self.sx
        xb = self.x0 + (col + du * k + 0.8 * k) * self.sx
        ya = self.yb - (z + dv * k + 0.8 * k) * self.sy
        yb = self.yb - (z + dv * k + 0.2 * k) * self.sy
        p = self.img[int(ya):int(np.ceil(yb)) + 1, int(xa):int(np.ceil(xb)) + 1].reshape(-1, 3)
        return np.median(p, axis=0)


class VoxModel:
    def __init__(self, name, W, D, H, views, seed=1):
        self.name, self.W, self.D, self.H = name, W, D, H
        self.views = views
        self.occ = np.zeros((W, D, H), dtype=np.int32) - 1  # Index der Box je Voxel
        self.boxes = []
        self.decals = {}
        self.slabs = []
        self.beams = []
        self.rng = random.Random(seed)
        # Bewegliche Teile: jedes Klötzchen gehört zu genau einem Teil (Kopf, Bein, Flügel ...)
        self.part = "Koerper"
        self.parts = ["Koerper"]
        self.plab = np.zeros((W, D, H), dtype=np.int32)
        self.joints = {}  # name: dict(parent, pivot=(c, f, z), phase)
        self.deco = set()  # Teile, die nicht zum Tier gehören (Ast, Sockel) -> eigene Datei

    def pid(self, name):
        if name not in self.parts:
            self.parts.append(name)
        return self.parts.index(name)

    def assign(self, name, c, f, z, only=None):
        """Belegte Zellen im Bereich einem Teil zuordnen (only: nur Zellen dieses Teils)."""
        sl = (slice(max(c[0], 0), c[1]), slice(max(f[0], 0), f[1]), slice(max(z[0], 0), z[1]))
        mask = self.occ[sl] >= 0
        if only is not None:
            mask &= self.plab[sl] == self.pid(only)
        self.plab[sl][mask] = self.pid(name)

    def assign_mask(self, name, mask):
        """Belegte Zellen einer 3D-Maske einem Teil zuordnen."""
        self.plab[mask & (self.occ >= 0)] = self.pid(name)

    def fill(self, mask, pal, top="pal", front=True, back=True, side=True):
        """Alle Zellen einer 3D-Maske mit einer 'Box' (gemeinsame Palette/Färberegeln) belegen."""
        i = len(self.boxes)
        self.boxes.append(dict(pal=pal, top=top, front=front, back=back, side=side, over={}))
        self.occ[mask] = i
        self.plab[mask] = self.pid(self.part)
        return i

    def joint(self, name, parent, pivot, phase=0.0):
        """Gelenk: Teil 'name' dreht sich um pivot (c, f, z in Blöcken) und hängt an 'parent'."""
        self.pid(name)
        self.joints[name] = dict(parent=parent, pivot=tuple(float(v) for v in pivot), phase=phase)

    def decal(self, d, c, z, color, f=None):
        """Feste Farbe für eine Blockseite (z. B. Augen), in Ansichts-Spalte c und Höhe z.
        Ohne f wird die vorderste Seite in Blickrichtung d gesucht."""
        if f is None:
            rng = range(self.D) if d == "front" else range(self.D - 1, -1, -1)
            f = next(i for i in rng if self.occ[c, i, z] >= 0)
        self.decals[(d, c, f, z)] = color

    def box(self, c, f, z, pal, top="pal", front=True, back=True, side=True, over=None):
        """c, f, z: (von, bis) inklusive-exklusive. pal: [(hex, gewicht)].
        front/back/side=False: diese Seiten nicht aus der Ansicht färben, sondern aus der Palette.
        over: {richtung: farbe} fest vorgegebene Farbe."""
        i = len(self.boxes)
        self.boxes.append(dict(pal=pal, top=top, front=front, back=back, side=side, over=over or {}))
        self.occ[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = i
        self.plab[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = self.pid(self.part)
        return i

    def slab(self, c, f, z0, thick, pivot_c, angle, tex):
        """Dünne, schräg gestellte Platte (z. B. Flügel), unabhängig vom Klötzchen-Gitter.
        c, f: Ausdehnung (von, bis) in Blöcken, z0: Unterkante, thick: Dicke in Blöcken.
        Gedreht um die Achse entlang f durch (pivot_c, z0); angle > 0 hebt das Ende,
        das weiter von pivot_c weg liegt. tex(w, h) liefert ein Farbfeld [h][w][3]
        für Ober-/Unterseite (w entlang c, h entlang f, je SUB pro Block)."""
        self.slabs.append(dict(c=c, f=f, z0=z0, thick=thick, pivot_c=pivot_c, angle=angle, tex=tex,
                               part=self.part))

    def beam(self, a, b, thick, pal, solid=False):
        """Schräger Balken (z. B. Geweih-Ast) von Punkt a nach b, je (c, f, z) in Blöcken.
        solid=True: eine einzige Farbe aus der Palette für den ganzen Balken."""
        if solid:
            pal = [(self.rng.choices([c for c, _ in pal], [w for _, w in pal])[0], 1)]
        self.beams.append(dict(a=a, b=b, thick=thick, pal=pal, part=self.part))

    def clear(self, c, f, z):
        self.occ[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = -1

    def solid(self, c, f, z):
        return 0 <= c < self.W and 0 <= f < self.D and 0 <= z < self.H and self.occ[c, f, z] >= 0

    def visible_in_view(self, c, f, z, d):
        """Ist die Seite (c,f,z,d) in der zugehörigen Orthoansicht die vorderste?"""
        ax, sg = DIRS[d]
        p = [c, f, z]
        while True:
            p[ax] += sg
            if not (0 <= p[0] < self.W and 0 <= p[1] < self.D and 0 <= p[2] < self.H):
                return True
            if self.occ[p[0], p[1], p[2]] >= 0:
                return False

    def pal_color_from(self, pal):
        return hexrgb(self.rng.choices([c for c, _ in pal], [w for _, w in pal])[0])

    def pal_color(self, bi):
        pal = self.boxes[bi]["pal"]
        return hexrgb(self.rng.choices([c for c, _ in pal], [w for _, w in pal])[0])

    def face_colors(self, c, f, z, d):
        """SUB x SUB Farben, Index [v][u] mit u/v in Malrichtung der Seite (siehe faces())."""
        bi = self.occ[c, f, z]
        b = self.boxes[bi]
        out = np.zeros((SUB, SUB, 3))
        if (d, c, f, z) in self.decals:
            out[:] = hexrgb(self.decals[(d, c, f, z)])
            return out
        if d in b["over"]:
            out[:] = hexrgb(b["over"][d])
            return out
        qv = getattr(self, "qv", None)
        if qv is not None and d in ("top", "front", "cpos"):
            # Schrägansicht: Oberseiten immer, Vorder-/linke Seiten nur, wenn ihre eigene Ansicht sie nicht zeigt
            if d == "top" or not self.visible_in_view(c, f, z, d):
                if not hasattr(qv, "zb"):
                    qv.zbuffer(self.occ >= 0)
                q = self.q_colors(qv, c, f, z, d)
                if q is not None:
                    return q
        use = None
        if d == "front" and b["front"] and self.visible_in_view(c, f, z, d):
            use = ("front", c)
        elif d == "back" and b["back"] and self.visible_in_view(c, f, z, d):
            use = ("back", self.W - 1 - c)
        elif d in ("cpos", "cneg") and b["side"] and self.visible_in_view(c, f, z, d):
            use = ("side", f)
        elif d in ("top", "bottom") and b["top"] == "side":
            use = ("side", f)
        elif d == "top" and b["top"] == "mix":
            # Oberseite: Seitenansicht an dieser Tiefe, dazu die Vorderansicht, wenn die Zelle dort
            # die oberste ist (sonst sähe man in der Vorderansicht etwas anderes, z. B. den Kopf)
            vs, vf = self.views["side"], self.views["front"]
            topfront = getattr(self, "Fmask", None) is not None and (z + 1 >= self.H or not self.Fmask[c, z + 1])
            if topfront:
                # nur vorne (sonst entstehen Längsstreifen über das ganze Tier)
                col_ = self.occ[c, :, z] >= 0
                topfront = col_.any() and f - int(np.argmax(col_)) < 3
            for dv in range(SUB):
                for du in range(SUB):
                    zz = max(z - 1, 0)  # eine Reihe tiefer: die oberste Reihe der Vorlage ist oft eine helle Kante
                    col = vs.sample(f, zz, du, 0.5)
                    if topfront:
                        col = 0.5 * col + 0.5 * vf.sample(c, zz, du, 0.5)
                    out[dv, du] = col
            bgd = np.sqrt(((out - getattr(self, "bg", BG)) ** 2).sum(-1))
            for dv in range(SUB):
                for du in range(SUB):
                    if bgd[dv, du] < getattr(self, "bg_thr", 22):
                        out[dv, du] = self.pal_color(bi)
            return out
        if use:
            v = self.views[use[0]]
            for dv in range(SUB):
                for du in range(SUB):
                    if d in ("top", "bottom"):
                        # Mitte der Zelle (Kanten der Vorlage sind oft dunkle Umrisse)
                        out[dv, du] = v.sample(use[1], z, du, 0.5)
                    else:
                        out[dv, du] = v.sample(use[1], z, du, dv)
            bgd = np.sqrt(((out - getattr(self, "bg", BG)) ** 2).sum(-1))
            for dv in range(SUB):
                for du in range(SUB):
                    if bgd[dv, du] < getattr(self, "bg_thr", 22):  # Vorlage zeigt hier Hintergrund -> Palette
                        out[dv, du] = self.pal_color(bi)
            return out
        for dv in range(SUB):
            for du in range(SUB):
                out[dv, du] = self.pal_color(bi)
        return out

    def q_colors(self, qv, c, f, z, d):
        """Farben einer Seite aus der Schrägansicht (None, wenn dort verdeckt/nicht im Umriss).
        Einzelne unbrauchbare Teilproben werden durch den Mittelwert der übrigen ersetzt."""
        out = np.zeros((SUB, SUB, 3))
        good = np.zeros((SUB, SUB), bool)
        bg, thr = getattr(self, "bg", BG), getattr(self, "bg_thr", 22)
        for dv in range(SUB):
            for du in range(SUB):
                a, b2 = (0.25 + 0.5 * du), (0.25 + 0.5 * dv)
                if d == "top":      # dv entlang c, du entlang f
                    p = (c + b2, f + a, z + 1.0)
                elif d == "front":  # du entlang c, dv entlang z
                    p = (c + a, f + 0.0, z + b2)
                else:               # cpos: du entlang f, dv entlang z
                    p = (c + 1.0, f + a, z + b2)
                col = qv.sample(*p)
                if col is None or np.sqrt(((col - bg) ** 2).sum()) < thr:
                    continue
                out[dv, du] = col
                good[dv, du] = True
        if good.sum() < 2:
            return None
        out[~good] = out[good].mean(0)
        return out

    # ------------------------------------------------------------------ Flächen
    def faces(self):
        """Alle sichtbaren Blockseiten als (richtung, c, f, z)."""
        res = []
        W, D, H = self.W, self.D, self.H
        for c in range(W):
            for f in range(D):
                for z in range(H):
                    if self.occ[c, f, z] < 0:
                        continue
                    for d, (ax, sg) in DIRS.items():
                        p = [c, f, z]
                        p[ax] += sg
                        # sichtbar, wenn frei oder wenn dort ein anderes (bewegliches) Teil beginnt
                        if not self.solid(*p) or self.plab[p[0], p[1], p[2]] != self.plab[c, f, z]:
                            res.append((d, c, f, z))
        return res
