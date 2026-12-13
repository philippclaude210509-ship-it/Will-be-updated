"""
Kleine Bibliothek für Block-Tiere im Pixel-Stil (1 Einheit = 1 Texturpixel).

Eine Box: name, part, pos (Ecke mit kleinsten x,y,z), size (Breite x, Länge y, Höhe z),
pal (Farbpalette [(hex, gewicht), ...]) und paint (Pixel auf einzelnen Seiten).

Achsen: +Y = vorne (Blickrichtung des Tiers), +Z = oben, +X = rechte Körperseite.
Malkoordinaten jeder Seite: u läuft von links nach rechts, so wie man die Seite
von außen anschaut; v läuft von unten nach oben. Bei 'top' ist oben im Bild = vorne.
"""

import math
import random

FACES = ("front", "back", "right", "left", "top", "bottom")


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Box:
    def __init__(self, name, part, pos, size, pal, paint=None, seed=None, rot=None, hide=()):
        self.name, self.part = name, part
        self.pos, self.size = pos, size
        self.pal = pal
        self.paint = paint or {}
        self.seed = seed if seed is not None else hash(name) & 0xFFFF
        self.rot = rot  # (achse 'x'|'y'|'z', grad, drehpunkt)
        self.hide = set(hide)  # Seiten, die nie sichtbar sind

    # Pixelmaß jeder Seite (breite u, höhe v)
    def face_dims(self, f):
        w, l, h = (max(1, round(v)) for v in self.size)
        return {"front": (w, h), "back": (w, h), "right": (l, h), "left": (l, h),
                "top": (w, l), "bottom": (w, l)}[f]

    # 3D-Ecken (unten-links, unten-rechts, oben-rechts, oben-links) in Malrichtung
    def face_corners(self, f):
        x0, y0, z0 = self.pos
        w, l, h = self.size
        x1, y1, z1 = x0 + w, y0 + l, z0 + h
        c = {
            "front": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
            "back": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            "right": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            "left": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            "top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            "bottom": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
        }[f]
        if self.rot:
            c = [rotate(p, *self.rot) for p in c]
        return c

    def face_pixels(self, f):
        """Liste von Zeilen (v=0 unten) mit RGB-Tupeln."""
        du, dv = self.face_dims(f)
        rng = random.Random(self.seed * 7 + FACES.index(f))
        cols = [hexrgb(c) for c, _ in self.pal]
        weights = [wt for _, wt in self.pal]
        grid = [[rng.choices(cols, weights)[0] for _ in range(du)] for _ in range(dv)]
        for item in self.paint.get(f, []):
            u0, v0, u1, v1, col = item
            if isinstance(col, list):  # Palette für ein Feld
                pc = [hexrgb(c) for c, _ in col]
                pw = [wt for _, wt in col]
            for v in range(max(0, v0), min(dv, v1)):
                for u in range(max(0, u0), min(du, u1)):
                    grid[v][u] = rng.choices(pc, pw)[0] if isinstance(col, list) else hexrgb(col)
        return grid


def rotate(p, axis, deg, pivot):
    a = math.radians(deg)
    x, y, z = (p[i] - pivot[i] for i in range(3))
    ca, sa = math.cos(a), math.sin(a)
    if axis == "x":
        y, z = y * ca - z * sa, y * sa + z * ca
    elif axis == "y":
        x, z = x * ca + z * sa, -x * sa + z * ca
    else:
        x, y = x * ca - y * sa, x * sa + y * ca
    return (x + pivot[0], y + pivot[1], z + pivot[2])


def mirror(box, cx=0.0, name=None):
    """Spiegelt eine Box an x = cx (rechts <-> links), samt Bemalung."""
    x0, y0, z0 = box.pos
    w, l, h = box.size
    nb = Box(name or box.name + "_M", box.part.replace("R", "L") if box.part.endswith("R") else box.part,
             (2 * cx - x0 - w, y0, z0), box.size, box.pal, seed=box.seed + 991, hide=box.hide)
    p = {}
    for f, items in box.paint.items():
        du, dv = box.face_dims(f)
        nf = {"right": "left", "left": "right"}.get(f, f)
        p[nf] = [(du - u1, v0, du - u0, v1, c) for (u0, v0, u1, v1, c) in items]
    nb.paint = p
    if box.rot:
        axis, deg, piv = box.rot
        npiv = (2 * cx - piv[0], piv[1], piv[2])
        nb.rot = (axis, deg if axis == "x" else -deg, npiv)
    return nb


def pack(boxes, scale):
    """Legt alle sichtbaren Seiten in ein Atlas-Bild. Gibt (breite, höhe, plätze) zurück."""
    pad = 2
    items = []
    for b in boxes:
        for f in FACES:
            if f in b.hide:
                continue
            du, dv = b.face_dims(f)
            items.append((b, f, du * scale + 2 * pad, dv * scale + 2 * pad))
    items.sort(key=lambda t: -t[3])
    for size in (256, 512, 1024, 2048):
        x = y = shelf = 0
        places, ok = {}, True
        for b, f, iw, ih in items:
            if x + iw > size:
                x, y, shelf = 0, y + shelf, 0
            if y + ih > size:
                ok = False
                break
            places[(id(b), f)] = (x + pad, y + pad)
            x += iw
            shelf = max(shelf, ih)
        if ok:
            return size, places
    raise RuntimeError("Atlas zu groß")
