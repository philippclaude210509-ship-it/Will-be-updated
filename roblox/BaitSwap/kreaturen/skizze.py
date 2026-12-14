"""Bait & Swap – Bauplan-Skizzen.

Jede Kreatur wird als Liste von Quadern im Spec-Raster beschrieben
(1 Einheit = 0,5 m, +X rechts, -Y vorne, +Z oben, Z=0 Boden).
Daraus werden orthografische Ansichten (Vorne, Seite rechts, Hinten, Oben),
eine 3/4-Ansicht und eine Legende mit Palette, Teilen und Gelenken gerendert.
Dieselben Quader dienen später direkt als Blender-Bauplan.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = 4  # Zellen pro Einheit (0,25-Einheiten-Genauigkeit)
BG = (247, 246, 242)
INK = (34, 34, 38)


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Kreatur:
    """Bauplan einer Kreatur.

    pal: {schluessel: "#RRGGBB"}, Suffix "*" = leuchtet (Neon), "~" = durchsichtig (Alpha 0,65).
    b(part, x, y, z, farbe, sym): Quader mit x=(x0,x1) usw. in Einheiten. Bei sym=True wird
    der Quader an X gespiegelt; "*" im Teilnamen wird zu R (+X) bzw. L (-X).
    """

    def __init__(self, name, zone, typ, pal, notiz=""):
        self.name, self.zone, self.typ, self.notiz = name, zone, typ, notiz
        self.farben = []  # (key, rgb, glow, trans)
        self.fidx = {}
        for k, v in pal.items():
            glow, trans = v.endswith("*"), v.endswith("~")
            self.fidx[k] = len(self.farben) + 1
            self.farben.append((k, hexrgb(v.rstrip("*~")), glow, trans, v.rstrip("*~").upper()))
        self.ops = []
        self.parts = []  # Reihenfolge
        self.pivots = {}  # part -> (pos, parent)

    # --- DSL -----------------------------------------------------------
    def _part(self, p):
        if p not in self.parts:
            self.parts.append(p)

    def b(self, part, x, y, z, col, sym=False):
        if col not in self.fidx:
            raise KeyError(f"{self.name}: Farbe {col} fehlt")
        if sym:
            pr, pl = part.replace("*", "R"), part.replace("*", "L")
            self._part(pr)
            self.ops.append(("add", pr, (x, y, z), col))
            self._part(pl)
            self.ops.append(("add", pl, ((-x[1], -x[0]), y, z), col))
        else:
            self._part(part)
            self.ops.append(("add", part, (x, y, z), col))

    def e(self, x, y, z, sym=False):
        self.ops.append(("del", None, (x, y, z), None))
        if sym:
            self.ops.append(("del", None, ((-x[1], -x[0]), y, z), None))

    def f(self, x, y, z, col, sym=False):
        """Nur färben: vorhandene Klötzchen im Bereich bekommen die Farbe (Teil bleibt)."""
        self.ops.append(("paint", None, (x, y, z), col))
        if sym:
            self.ops.append(("paint", None, ((-x[1], -x[0]), y, z), col))

    def pv(self, part, pos, parent="Root", sym=False):
        if sym:
            x, y, z = pos
            self.pivots[part.replace("*", "R")] = ((x, y, z), parent.replace("*", "R"))
            self.pivots[part.replace("*", "L")] = ((-x, y, z), parent.replace("*", "L"))
        else:
            self.pivots[part] = (pos, parent)

    # --- Voxel ---------------------------------------------------------
    def voxel(self):
        boxes = [o for o in self.ops if o[0] == "add"]
        lo = [min(min(o[2][a]) for o in boxes) for a in range(3)]
        hi = [max(max(o[2][a]) for o in boxes) for a in range(3)]
        self.o = [int(math.floor(l * R)) for l in lo]
        n = [int(math.ceil(h * R)) - oo for h, oo in zip(hi, self.o)]
        col = np.zeros(n, np.int16)
        prt = np.zeros(n, np.int16)
        for kind, part, (x, y, z), c in self.ops:
            sl = []
            for a, (v0, v1) in enumerate((x, y, z)):
                a0 = int(round(min(v0, v1) * R)) - self.o[a]
                a1 = int(round(max(v0, v1) * R)) - self.o[a]
                sl.append(slice(max(a0, 0), max(a1, 0)))
            if kind == "add":
                col[tuple(sl)] = self.fidx[c]
                prt[tuple(sl)] = self.parts.index(part) + 1
            elif kind == "paint":
                sub = col[tuple(sl)]
                sub[sub > 0] = self.fidx[c]
            else:
                col[tuple(sl)] = 0
                prt[tuple(sl)] = 0
        self.col, self.prt = col, prt
        self.lo = [oo / R for oo in self.o]
        self.hi = [(oo + nn) / R for oo, nn in zip(self.o, n)]
        lut = np.zeros((len(self.farben) + 1, 3))
        for i, f in enumerate(self.farben):
            lut[i + 1] = f[1]
        self.lut = lut
        self.glow = np.array([False] + [f[2] for f in self.farben])
        self.trans = np.array([False] + [f[3] for f in self.farben])
        return self


# ----------------------------------------------------------------------
# Orthografische Ansichten
# ----------------------------------------------------------------------
VIEWS = {
    # name: (Achsen-Permutation zu (u, v, tiefe), u spiegeln, v spiegeln, tiefe von hinten)
    "VORNE": ((0, 2, 1), False, True, False),     # Blick +Y, rechts=+X
    "HINTEN": ((0, 2, 1), True, True, True),      # Blick -Y, rechts=-X
    "SEITE": ((1, 2, 0), False, True, True),      # von +X, rechts=+Y (Kopf links)
    "OBEN": ((0, 1, 2), False, True, True),       # Blick -Z, rechts=+X, oben=+Y
}


def ortho(k, view):
    perm, fu, fv, back = VIEWS[view]
    c = np.transpose(k.col, perm)
    p = np.transpose(k.prt, perm)
    if back:
        c, p = c[:, :, ::-1], p[:, :, ::-1]
    nu, nv, nd = c.shape
    filled = c > 0
    opaque = filled & ~k.trans[c]
    anyhit = filled.any(2)
    fi = np.where(anyhit, filled.argmax(2), nd)
    oh = opaque.any(2)
    oi = np.where(oh, opaque.argmax(2), nd)
    uu, vv = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij")
    fc = np.where(anyhit, c[uu, vv, np.minimum(fi, nd - 1)], 0)
    fp = np.where(anyhit, p[uu, vv, np.minimum(fi, nd - 1)], 0)
    oc = np.where(oh, c[uu, vv, np.minimum(oi, nd - 1)], 0)
    # Tiefenschattierung: nah = hell
    d = np.where(anyhit, fi, 0).astype(float)
    shade = 1.0 - 0.18 * d / max(nd - 1, 1)
    od = np.where(oh, oi, 0).astype(float)
    oshade = 1.0 - 0.18 * od / max(nd - 1, 1)
    rgb = k.lut[fc] * shade[..., None]
    behind = np.where(oh[..., None], k.lut[oc] * oshade[..., None], np.array(BG, float))
    tr = k.trans[fc]
    rgb = np.where(tr[..., None], 0.65 * k.lut[fc] + 0.35 * behind, rgb)
    glow = k.glow[fc] | (tr & k.glow[oc])
    gcol = np.where(k.glow[fc][..., None], k.lut[fc], np.where(k.glow[oc][..., None] & tr[..., None], k.lut[oc], 0))
    # in Bildkoordinaten (Zeile=v, Spalte=u)
    T = lambda a: a.swapaxes(0, 1)
    rgb, anyhit, fc, fp, fi, glow, gcol = map(T, (rgb, anyhit, fc, fp, fi, glow, gcol))
    if fu:
        rgb, anyhit, fc, fp, fi, glow, gcol = (a[:, ::-1] for a in (rgb, anyhit, fc, fp, fi, glow, gcol))
    if fv:
        rgb, anyhit, fc, fp, fi, glow, gcol = (a[::-1] for a in (rgb, anyhit, fc, fp, fi, glow, gcol))
    return dict(rgb=rgb, hit=anyhit, fc=fc, fp=fp, d=fi, glow=glow, gcol=gcol)


def view_extent(k, view):
    """(u0, u1, v0, v1) in Welt-Einheiten für Achsbeschriftung; u nach rechts, v nach oben."""
    lo, hi = k.lo, k.hi
    if view == "VORNE":
        return lo[0], hi[0], lo[2], hi[2], "X", "Z"
    if view == "HINTEN":
        return -hi[0], -lo[0], lo[2], hi[2], "-X", "Z"
    if view == "SEITE":
        return lo[1], hi[1], lo[2], hi[2], "Y", "Z"
    return lo[0], hi[0], lo[1], hi[1], "X", "Y"


def world_to_view(view, pos):
    x, y, z = pos
    return {"VORNE": (x, z), "HINTEN": (-x, z), "SEITE": (y, z), "OBEN": (x, y)}[view]


def panel_ortho(k, view, U, pad, gu0, gu1, gv0, gv1, title):
    """Rendert eine Ansicht als Bild. gu/gv = sichtbarer Weltbereich (inkl. Rand)."""
    P = U // R  # Pixel pro Zelle
    W = int(round((gu1 - gu0) * U))
    H = int(round((gv1 - gv0) * U))
    img = Image.new("RGB", (W + 2 * pad, H + 2 * pad + 30), BG)
    dr = ImageDraw.Draw(img)
    ox, oy = pad, pad + 30
    fx = lambda u: ox + (u - gu0) * U
    fy = lambda v: oy + (gv1 - v) * U
    # Raster
    for u in range(int(math.ceil(gu0)), int(math.floor(gu1)) + 1):
        strong = u % 5 == 0
        dr.line([(fx(u), oy), (fx(u), oy + H)], fill=(210, 210, 204) if strong else (231, 231, 226), width=1)
        if strong:
            dr.text((fx(u), oy + H + 3), str(u), fill=(130, 130, 130), font=font(11), anchor="mt")
    for v in range(int(math.ceil(gv0)), int(math.floor(gv1)) + 1):
        strong = v % 5 == 0
        dr.line([(ox, fy(v)), (ox + W, fy(v))], fill=(210, 210, 204) if strong else (231, 231, 226), width=1)
        if strong:
            dr.text((ox - 4, fy(v)), str(v), fill=(130, 130, 130), font=font(11), anchor="rm")
    u0, u1, v0, v1, an, bn = view_extent(k, view)
    if view != "OBEN":
        dr.line([(ox, fy(0)), (ox + W, fy(0))], fill=(150, 120, 90), width=3)
    else:
        dr.line([(fx(0), oy), (fx(0), oy + H)], fill=(200, 170, 170), width=1)
        dr.line([(ox, fy(0)), (ox + W, fy(0))], fill=(200, 170, 170), width=1)
    dr.text((ox, 6), title, fill=INK, font=font(17, True))
    o = ortho(k, view)
    nv, nu = o["hit"].shape
    big = lambda a: np.repeat(np.repeat(a, P, 0), P, 1)
    px0, py0 = int(round(fx(u0))), int(round(fy(v1)))
    arr = np.asarray(img).astype(float)
    region = arr[py0:py0 + nv * P, px0:px0 + nu * P]
    # Leucht-Schein
    if o["glow"].any():
        g = Image.fromarray(np.clip(big(o["gcol"] * o["glow"][..., None]), 0, 255).astype(np.uint8))
        g = np.asarray(g.filter(ImageFilter.GaussianBlur(P * 1.6))).astype(float)
        region[:] = np.clip(region + 0.9 * g * (1 - big(o["hit"])[..., None]), 0, 255)
    m = big(o["hit"])[..., None]
    region[:] = region * (1 - m) + big(o["rgb"]) * m
    # Kanten
    hit, fc, fp, d = o["hit"], o["fc"], o["fp"], o["d"]
    def edges(a1, a2, h1, h2, d1, d2, p1, p2):
        sil = h1 != h2
        both = h1 & h2
        colr = both & ((a1 != a2) | (p1 != p2))
        dep = both & ~colr & (np.abs(d1 - d2) >= 1)
        big_ = both & ~colr & (np.abs(d1 - d2) >= R)
        return sil | colr | big_, dep & ~big_
    # vertikale Grenzen (zwischen Spalten)
    hp = np.pad(hit, 1); cp = np.pad(fc, 1); pp = np.pad(fp, 1); dp = np.pad(d, 1, constant_values=999)
    sv, wv = edges(cp[1:-1, :-1], cp[1:-1, 1:], hp[1:-1, :-1], hp[1:-1, 1:], dp[1:-1, :-1], dp[1:-1, 1:], pp[1:-1, :-1], pp[1:-1, 1:])
    sh, wh = edges(cp[:-1, 1:-1], cp[1:, 1:-1], hp[:-1, 1:-1], hp[1:, 1:-1], dp[:-1, 1:-1], dp[1:, 1:-1], pp[:-1, 1:-1], pp[1:, 1:-1])
    lw = max(2, P // 4)
    for (mask, col, w) in ((wv, (70, 70, 74), 1), (sv, INK, lw)):
        for r, c in np.argwhere(mask):
            x = c * P
            region[max(r * P - (w // 2 if w > 1 else 0), 0):r * P + P + w // 2, max(x - w // 2 - (0 if w > 1 else 0), 0):x + (w + 1) // 2] = col
    for (mask, col, w) in ((wh, (70, 70, 74), 1), (sh, INK, lw)):
        for r, c in np.argwhere(mask):
            y = r * P
            region[max(y - w // 2, 0):y + (w + 1) // 2, max(c * P - w // 2, 0):c * P + P + w // 2] = col
    arr[py0:py0 + nv * P, px0:px0 + nu * P] = region
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # Gelenkpunkte
    grp = {}
    for i, (part, (pos, parent)) in enumerate(k.pivots.items()):
        grp.setdefault(world_to_view(view, pos), []).append(str(i + 1))
    for (u, v), nums in grp.items():
        X, Y = fx(u), fy(v)
        rr = 5
        dr.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=(220, 30, 40), width=2, fill=(255, 255, 255))
        dr.line([(X - rr - 3, Y), (X + rr + 3, Y)], fill=(220, 30, 40), width=1)
        dr.line([(X, Y - rr - 3), (X, Y + rr + 3)], fill=(220, 30, 40), width=1)
        dr.text((X + 7, Y - 7), ",".join(nums), fill=(200, 20, 30), font=font(11, True))
    an_r = {"VORNE": "+X →", "HINTEN": "−X →", "SEITE": "+Y (hinten) →", "OBEN": "+X →"}[view]
    an_u = {"OBEN": "+Y ↑"}.get(view, "+Z ↑")
    dr.text((ox + W, oy + H + 16), an_r, fill=(120, 120, 120), font=font(11), anchor="rt")
    dr.text((ox + 2, oy + 2), an_u, fill=(120, 120, 120), font=font(11))
    return img


# ----------------------------------------------------------------------
# 3/4-Ansicht (Maler-Algorithmus über Voxel-Flächen)
# ----------------------------------------------------------------------
def proj_setup(yaw=35, elev=28):
    t, e = math.radians(yaw), math.radians(elev)
    r = np.array([math.cos(t), math.sin(t), 0.0])
    u = np.array([-math.sin(t) * math.sin(e), math.cos(t) * math.sin(e), math.cos(e)])
    v = np.array([math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)])
    return r, u, v


def render34(k, U, yaw=35, elev=28, ss=2, pivots=True, margin=1.5):
    r, u, vdir = proj_setup(yaw, elev)
    S = U * ss / R  # Pixel pro Zelle
    col, prt = k.col, k.prt
    nx, ny, nz = col.shape
    # Weltkoordinaten in Zellen; Ursprung = k.o
    corners = np.array([[i, j, l] for i in (0, nx) for j in (0, ny) for l in (0, nz)], float)
    gz = -k.o[2]  # Boden in Zellen
    gpts = np.array([[i, j, gz] for i in (-margin * R, nx + margin * R) for j in (-margin * R, ny + margin * R)], float)
    allp = np.vstack([corners, gpts])
    px = allp @ r
    py = -(allp @ u)
    x0, x1, y0, y1 = px.min(), px.max(), py.min(), py.max()
    pad = 20 * ss
    W, H = int((x1 - x0) * S + 2 * pad), int((y1 - y0) * S + 2 * pad)
    img = Image.new("RGB", (W, H), BG)
    gimg = Image.new("RGB", (W, H), (0, 0, 0))
    dr, gd = ImageDraw.Draw(img), ImageDraw.Draw(gimg)

    def P(p):
        p = np.asarray(p, float)
        return ((p @ r - x0) * S + pad, (-(p @ u) - y0) * S + pad)

    # Boden-Raster (Einheiten = R Zellen)
    gi0, gi1 = int(math.floor(-margin * R)), int(math.ceil(nx + margin * R))
    gj0, gj1 = int(math.floor(-margin * R)), int(math.ceil(ny + margin * R))
    wx0 = (k.o[0] + gi0) / R
    for i in range(gi0, gi1 + 1):
        if (k.o[0] + i) % R == 0:
            strong = ((k.o[0] + i) // R) % 5 == 0
            dr.line([P((i, gj0, gz)), P((i, gj1, gz))], fill=(214, 214, 206) if strong else (232, 232, 226), width=ss)
    for j in range(gj0, gj1 + 1):
        if (k.o[1] + j) % R == 0:
            strong = ((k.o[1] + j) // R) % 5 == 0
            dr.line([P((gi0, j, gz)), P((gi1, j, gz))], fill=(214, 214, 206) if strong else (232, 232, 226), width=ss)
    # Schatten
    top = col.any(2)
    for i, j in np.argwhere(top):
        dr.polygon([P((i, j, gz)), P((i + 1, j, gz)), P((i + 1, j + 1, gz)), P((i, j + 1, gz))], fill=(222, 220, 212))
    # sichtbare Flächen
    filled = col > 0
    fp = np.pad(filled, 1)
    cp = np.pad(col, 1)
    pp = np.pad(prt, 1)
    surf = filled & ~(fp[2:, 1:-1, 1:-1] & fp[1:-1, :-2, 1:-1] & fp[1:-1, 1:-1, 2:])
    vox = np.argwhere(surf)
    cen = vox + 0.5
    order = np.argsort(cen @ vdir)
    face_def = {
        "top": ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], 1.0),
        "front": ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 0.93),
        "right": ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], 0.82),
    }
    lw = max(ss, int(round(S / 5)))
    for idx in order:
        i, j, l = vox[idx]
        c = col[i, j, l]
        p_ = prt[i, j, l]
        base = k.lut[c]
        trans, glow = k.trans[c], k.glow[c]
        for fname, (n, quad, sh) in face_def.items():
            a, b_, cc = i + 1 + n[0], j + 1 + n[1], l + 1 + n[2]
            if fp[a, b_, cc] and not (k.trans[cp[a, b_, cc]] and not trans):
                continue
            rgb = base * sh
            if trans:
                rgb = 0.65 * rgb + 0.35 * np.array(BG)
            if glow:
                rgb = np.minimum(base * (0.92 + 0.08 * sh) + 12, 255)
            pts = [P((i + q[0], j + q[1], l + q[2])) for q in quad]
            fill = tuple(int(v) for v in rgb)
            dr.polygon(pts, fill=fill)
            gd.polygon(pts, fill=tuple(int(v) for v in base) if glow else (0, 0, 0))
            # Kanten: entlang jeder Flächenkante prüfen, ob die Fläche coplanar weiterläuft
            ax = [d for d in range(3) if n[d] == 0]
            for d in ax:
                for sgn in (-1, 1):
                    m = [0, 0, 0]
                    m[d] = sgn
                    a2, b2, c2 = i + 1 + m[0], j + 1 + m[1], l + 1 + m[2]
                    cont = fp[a2, b2, c2] and cp[a2, b2, c2] == c and pp[a2, b2, c2] == p_ \
                        and not fp[a2 + n[0], b2 + n[1], c2 + n[2]]
                    if cont:
                        continue
                    # Kante der Fläche auf Seite (d, sgn)
                    e = [q for q in quad if (q[d] == (1 if sgn > 0 else 0))]
                    p1 = P((i + e[0][0], j + e[0][1], l + e[0][2]))
                    p2 = P((i + e[1][0], j + e[1][1], l + e[1][2]))
                    # verdeckte innere Kante (konkav) dünner
                    conc = fp[a2 + n[0], b2 + n[1], c2 + n[2]]
                    dr.line([p1, p2], fill=(60, 60, 66) if not conc else (95, 95, 100), width=lw if not conc else max(ss, lw // 2))
                    if glow:
                        gd.line([p1, p2], fill=(0, 0, 0), width=lw)
    # Leucht-Schein
    gl = gimg.filter(ImageFilter.GaussianBlur(S * 1.4))
    arr = np.asarray(img).astype(float) + 0.75 * np.asarray(gl).astype(float)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if pivots:
        dr = ImageDraw.Draw(img)
        for i, (part, (pos, parent)) in enumerate(k.pivots.items()):
            p = np.array(pos) * R - np.array(k.o)
            X, Y = P(p)
            rr = 5 * ss
            dr.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=(220, 30, 40), width=2 * ss, fill=(255, 255, 255))
            dr.text((X + 7 * ss, Y - 8 * ss), str(i + 1), fill=(200, 20, 30), font=font(11 * ss, True))
    img = img.resize((W // ss, H // ss), Image.LANCZOS)
    return img


# ----------------------------------------------------------------------
# Blatt
# ----------------------------------------------------------------------
def legende(k, w):
    lines = []
    img = Image.new("RGB", (w, 2400), BG)
    dr = ImageDraw.Draw(img)
    y = 0
    dr.text((0, y), k.name, fill=INK, font=font(30, True)); y += 40
    dr.text((0, y), k.zone, fill=(90, 90, 90), font=font(16)); y += 22
    for ln in wrap(k.typ, 55):
        dr.text((0, y), ln, fill=(90, 90, 90), font=font(14)); y += 19
    y += 6
    sx, sy, sz = (k.hi[a] - k.lo[a] for a in range(3))
    dr.text((0, y), f"Größe: {sx:g} × {sy:g} × {sz:g} Einheiten  (B × L × H)", fill=INK, font=font(14)); y += 20
    dr.text((0, y), f"           = {sx/2:g} × {sy/2:g} × {sz/2:g} m", fill=INK, font=font(14)); y += 20
    if k.lo[2] > 0.01:
        dr.text((0, y), f"Schwebt: Unterkante Z = {k.lo[2]:g}", fill=(30, 110, 170), font=font(14, True)); y += 20
    y += 10
    dr.text((0, y), "Palette", fill=INK, font=font(17, True)); y += 26
    for key, rgb, glow, trans, hx in k.farben:
        dr.rectangle([0, y, 34, y + 22], fill=rgb, outline=INK, width=1)
        if trans:
            for t in range(0, 34, 6):
                dr.line([(t, y + 22), (t + 6, y)], fill=(255, 255, 255), width=1)
        tag = "  Neon" if glow else ("  Glas α0,65" if trans else "")
        dr.text((44, y + 3), f"{hx}  {key}{tag}", fill=INK, font=font(14)); y += 28
    y += 10
    dr.text((0, y), "Teile & Gelenke (rot = Pivot)", fill=INK, font=font(17, True)); y += 26
    piv = list(k.pivots.items())
    for i, (part, (pos, parent)) in enumerate(piv):
        p = "(" + ", ".join(f"{v:g}" for v in pos) + ")"
        dr.text((0, y), f"{i+1:>2}", fill=(200, 20, 30), font=font(14, True))
        dr.text((28, y), f"{part}", fill=INK, font=font(14, True))
        dr.text((200, y), f"→ {parent}  {p}", fill=(80, 80, 80), font=font(13)); y += 20
    rest = [p for p in k.parts if p not in k.pivots]
    if rest:
        y += 6
        for ln in wrap("Teile ohne eigenes Gelenk hängen am gleichnamigen Pivot bzw. Root: " + ", ".join(rest), 70):
            dr.text((0, y), ln, fill=(110, 110, 110), font=font(12)); y += 17
    if k.notiz:
        y += 12
        dr.text((0, y), "Hinweise", fill=INK, font=font(17, True)); y += 24
        for ln in wrap(k.notiz, 52):
            dr.text((0, y), ln, fill=INK, font=font(13)); y += 18
    y += 14
    for ln in ["Achsen: +X rechts, −Y vorne, +Z oben", "1 Einheit = 0,5 m · Raster 1 / 5 Einheiten",
               "Ansichten orthografisch, gleicher Maßstab", "Hell = nah, dunkler = weiter weg"]:
        dr.text((0, y), ln, fill=(120, 120, 120), font=font(12)); y += 17
    return img.crop((0, 0, w, y + 10))


def wrap(t, n):
    out = []
    for para in t.split("\n"):
        cur = ""
        for w in para.split():
            if len(cur) + len(w) + 1 > n:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        out.append(cur)
    return out


def blatt(k, path, maxw=2300):
    k.voxel()
    lo, hi = k.lo, k.hi
    m = 1.0
    X0, X1 = lo[0] - m, hi[0] + m
    Y0, Y1 = lo[1] - m, hi[1] + m
    Z0, Z1 = min(lo[2], 0) - m, hi[2] + m
    Xr, Yr, Zr = X1 - X0, Y1 - Y0, Z1 - Z0
    LEG = 470
    U = int(min(40, (maxw - LEG - 260) / (2 * Xr + Yr), 1100 / (Zr + Yr)))
    U = max(R * 3, (U // R) * R)
    pad = 34
    vorne = panel_ortho(k, "VORNE", U, pad, X0, X1, Z0, Z1, "VORNE  (Blick +Y)")
    hinten = panel_ortho(k, "HINTEN", U, pad, -X1, -X0, Z0, Z1, "HINTEN  (Blick −Y)")
    seite = panel_ortho(k, "SEITE", U, pad, Y0, Y1, Z0, Z1, "SEITE RECHTS  (von +X, Kopf links)")
    oben = panel_ortho(k, "OBEN", U, pad, X0, X1, Y0, Y1, "OBEN  (Blick −Z, vorne unten)")
    if oben.width < 400:
        o2 = Image.new("RGB", (400, oben.height), BG)
        o2.paste(oben, ((400 - oben.width) // 2, 0))
        ImageDraw.Draw(o2).rectangle([0, 0, 400, 30], fill=BG)
        ImageDraw.Draw(o2).text((10, 6), "OBEN  (Blick −Z, vorne unten)", fill=INK, font=font(17, True))
        oben = o2
    q = render34(k, U)
    leg = legende(k, LEG)
    row2w = vorne.width + seite.width + hinten.width
    row1h = max(oben.height, q.height + 30)
    Wt = max(row2w, oben.width + q.width + 20) + LEG + 50
    Ht = max(row1h + vorne.height, leg.height) + 40
    sheet = Image.new("RGB", (Wt, Ht), BG)
    sheet.paste(oben, (10, 10))
    dr = ImageDraw.Draw(sheet)
    qx = 10 + oben.width + 20
    dr.text((qx + 10, 16), "3/4-ANSICHT (vorne rechts oben)", fill=INK, font=font(17, True))
    sheet.paste(q, (qx, 40))
    y2 = 10 + row1h
    sheet.paste(vorne, (10, y2))
    sheet.paste(seite, (10 + vorne.width, y2))
    sheet.paste(hinten, (10 + vorne.width + seite.width, y2))
    lx = Wt - LEG - 20
    dr.line([(lx - 18, 10), (lx - 18, Ht - 10)], fill=(200, 200, 194), width=2)
    sheet.paste(leg, (lx, 16))
    sheet.save(path, optimize=True)
    return sheet


def uebersicht(kreaturen, path, titel, U=None, spalten=4, maxw=2400):
    for k in kreaturen:
        if not hasattr(k, "col"):
            k.voxel()
    if U is None:
        big = max(max(k.hi[a] - k.lo[a] for a in range(3)) for k in kreaturen)
        U = max(R * 2, int((maxw / spalten - 60) / (big * 1.25)) // R * R)
    imgs = [render34(k, U, pivots=False) for k in kreaturen]
    cw = max(i.width for i in imgs)
    ch = max(i.height for i in imgs)
    rows = math.ceil(len(imgs) / spalten)
    sheet = Image.new("RGB", (cw * min(spalten, len(imgs)) + 40, rows * (ch + 50) + 70), BG)
    dr = ImageDraw.Draw(sheet)
    dr.text((20, 14), titel, fill=INK, font=font(28, True))
    for n, (k, im) in enumerate(zip(kreaturen, imgs)):
        cx, cy = 20 + (n % spalten) * cw, 60 + (n // spalten) * (ch + 50)
        sheet.paste(im, (cx + (cw - im.width) // 2, cy + (ch - im.height)))
        dr.text((cx + cw // 2, cy + ch + 8), k.name, fill=INK, font=font(18, True), anchor="mt")
    sheet.save(path, optimize=True)
    return sheet
