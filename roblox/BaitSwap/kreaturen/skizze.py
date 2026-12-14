"""Bait & Swap – Bauplan-Skizzen (Version 2: Pixel-Textur + schräge Teile).

Jede Kreatur wird als Liste von Quadern im Spec-Raster beschrieben
(1 Einheit = 0,5 m, +X rechts, -Y vorne, +Z oben, Z=0 Boden).
Raster der Klötzchen: 0,25 Einheiten. Jedes Klötzchen bekommt eine eigene Farbstufe
(Pixel-Textur wie in den Vorlagen). Teile können in der Grundpose um ihr Gelenk
gedreht angebaut werden (k.dreh), z. B. schräge Ohren, Federn, Kristalle, Geweih.
Gerendert werden Vorne / Seite / Hinten / Oben (orthografisch) + 3/4-Ansicht + Legende.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = 4  # Klötzchen pro Einheit
SKALA = {}  # Name -> Vergrößerung (wird von den Zonen-Modulen gesetzt)
BG = (247, 246, 242)
INK = (34, 34, 38)
STUFEN = (-3, -2, -1, 0, 1, 2, 3)


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rampe(rgb, amp):
    """7 Farbstufen um die Grundfarbe (dunkler = satter/wärmer, heller = Richtung Weiß)."""
    c = np.array(rgb, float)
    out = []
    for s in STUFEN:
        if s < 0:
            f = 1 + s * amp
            v = c * f
            g = v.mean()
            v = g + (v - g) * (1 + 0.25 * (-s) * amp * 4)
        else:
            v = c + (255 - c) * (s * amp * 0.9) + s * amp * 12
        out.append(np.clip(v, 0, 255))
    return np.array(out)


def euler(r):
    rx, ry, rz = (math.radians(a) for a in r)
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X


class Kreatur:
    """Bauplan einer Kreatur.

    pal: {schluessel: "#RRGGBB" + Suffix}. Suffixe:
      "*" Neon (leuchtet, einfarbig)   "~" Glas α0,65   "!" einfarbig (Augen, Nase …)
      "^" starke Pixel-Textur (Wolle, Moos, Stein)      ohne Suffix: normale Pixel-Textur
    b(part, x, y, z, farbe, sym)  Quader (x=(x0,x1) …). sym spiegelt an X, "*" im Namen → R/L.
    e(...) löschen, f(...) nur umfärben, pv(...) Gelenk, dreh(...) Teil schräg anbauen.
    """

    def __init__(self, name, zone, typ, pal, notiz=""):
        self.name, self.zone, self.typ, self.notiz = name, zone, typ, notiz
        self.s = SKALA.get(name, 1.0)
        self.farben = []
        self.fidx = {}
        for k, v in pal.items():
            self.farbe(k, v)
        self.ops = []
        self.parts = []
        self.pivots = {}
        self.rot = {}

    def _sk(self, r):
        if self.s == 1.0:
            return r
        return tuple(round(v * self.s * 4) / 4 for v in r)

    def farbe(self, k, v):
        """Farbe hinzufügen oder ersetzen (Suffixe * ~ ! ^ wie in der Palette)."""
        if True:
            suf = ""
            while v[-1] in "*~!^":
                suf += v[-1]
                v = v[:-1]
            basis = k.split("_")[0]
            if not suf and basis in ("auge", "glanz", "pupille", "iris", "nase", "maul"):
                suf = "!"
            if not suf and basis in ("wolle", "moos", "stein", "erde", "panzer", "rand", "geweih", "fell"):
                suf = "^"
            glow, trans = "*" in suf, "~" in suf
            amp = 0.0 if (glow or "!" in suf) else (0.075 if "^" in suf else 0.05)
            eintrag = dict(key=k, rgb=hexrgb(v), glow=glow, trans=trans, hex=v.upper(), amp=amp)
            if k in self.fidx:
                self.farben[self.fidx[k] - 1] = eintrag
            else:
                self.fidx[k] = len(self.farben) + 1
                self.farben.append(eintrag)

    # --- DSL -----------------------------------------------------------
    def _part(self, p):
        if p not in self.parts:
            self.parts.append(p)

    def b(self, part, x, y, z, col, sym=False):
        if col not in self.fidx:
            raise KeyError(f"{self.name}: Farbe {col} fehlt")
        x, y, z = self._sk(x), self._sk(y), self._sk(z)
        if sym:
            for p, xx in ((part.replace("*", "R"), x), (part.replace("*", "L"), (-x[1], -x[0]))):
                self._part(p)
                self.ops.append(("add", p, (xx, y, z), col))
        else:
            self._part(part)
            self.ops.append(("add", part, (x, y, z), col))

    def e(self, x, y, z, sym=False):
        x, y, z = self._sk(x), self._sk(y), self._sk(z)
        self.ops.append(("del", None, (x, y, z), None))
        if sym:
            self.ops.append(("del", None, ((-x[1], -x[0]), y, z), None))

    def f(self, x, y, z, col, sym=False):
        """Nur umfärben (vorhandene Klötzchen)."""
        x, y, z = self._sk(x), self._sk(y), self._sk(z)
        self.ops.append(("paint", None, (x, y, z), col))
        if sym:
            self.ops.append(("paint", None, ((-x[1], -x[0]), y, z), col))

    def pv(self, part, pos, parent="Root", sym=False):
        pos = tuple(v * self.s for v in pos)
        if sym:
            x, y, z = pos
            self.pivots[part.replace("*", "R")] = ((x, y, z), parent.replace("*", "R"))
            self.pivots[part.replace("*", "L")] = ((-x, y, z), parent.replace("*", "L"))
        else:
            self.pivots[part] = (pos, parent)

    def dreh(self, part, rot, um=None, eltern=None, sym=False):
        """Teil in der Grundpose um den Punkt 'um' drehen (Grad, Reihenfolge X→Y→Z).
        Ohne 'um' wird das Gelenk <part>_Pivot benutzt. sym spiegelt auf die L-Seite."""
        if um is not None:
            um = tuple(v * self.s for v in um)
        if sym:
            pr, pl = part.replace("*", "R"), part.replace("*", "L")
            umr = um
            uml = None if um is None else (-um[0], um[1], um[2])
            el = None if eltern is None else eltern.replace("*", "R")
            ell = None if eltern is None else eltern.replace("*", "L")
            self.rot[pr] = (rot, umr, el)
            self.rot[pl] = ((rot[0], -rot[1], -rot[2]), uml, ell)
        else:
            self.rot[part] = (rot, um, eltern)

    # --- Transformationen --------------------------------------------
    def _eltern(self, part):
        if part in self.rot and self.rot[part][2]:
            return self.rot[part][2]
        pv = self.pivots.get(part + "_Pivot")
        if pv:
            par = pv[1]
            if par.endswith("_Pivot"):
                return par[:-6]
        return None

    def trafo(self, part, _tiefe=0):
        """(A, b): Welt = A @ p + b."""
        if part in self._tcache:
            return self._tcache[part]
        A, bvec = np.eye(3), np.zeros(3)
        if part in self.rot:
            rot, um, _ = self.rot[part]
            if um is None:
                um = self.pivots.get(part + "_Pivot", ((0, 0, 0), None))[0]
            M = euler(rot)
            c = np.array(um, float)
            A, bvec = M, c - M @ c
        anim = getattr(self, "anim", None)
        if anim and part in anim:
            # Animation: Drehung um das Gelenk (in der Grundpose des Eltern-Teils) + Verschiebung
            ra, off = anim[part]
            if part + "_Pivot" in self.pivots:
                c = np.array(self.pivots[part + "_Pivot"][0], float)
            elif part in self.rot and self.rot[part][1] is not None:
                c = np.array(self.rot[part][1], float)
            else:
                c = np.zeros(3)
            M = euler(ra)
            A, bvec = M @ A, M @ bvec + c - M @ c + np.array(off, float)
        par = self._eltern(part)
        if par and par != part and _tiefe < 10:
            Ap, bp = self.trafo(par, _tiefe + 1)
            A, bvec = Ap @ A, Ap @ bvec + bp
        elif getattr(self, "wurzel", None):
            wr, wc, wo = self.wurzel
            M = euler(wr)
            c = np.array(wc, float)
            A, bvec = M @ A, M @ bvec + c - M @ c + np.array(wo, float)
        self._tcache[part] = (A, bvec)
        return A, bvec

    def pivot_welt(self, name):
        pos, parent = self.pivots[name]
        p = np.array(pos, float)
        par = parent[:-6] if parent.endswith("_Pivot") else None
        if par:
            A, b = self.trafo(par)
            p = A @ p + b
        return p

    # --- Voxel ---------------------------------------------------------
    def voxel(self):
        boxes = [o for o in self.ops if o[0] == "add"]
        lo = [min(min(o[2][a]) for o in boxes) for a in range(3)]
        hi = [max(max(o[2][a]) for o in boxes) for a in range(3)]
        self.o = np.array([int(math.floor(l * R)) for l in lo])
        n = [int(math.ceil(h * R)) - oo for h, oo in zip(hi, self.o)]
        col = np.zeros(n, np.int16)
        prt = np.zeros(n, np.int16)
        for kind, part, (x, y, z), c in self.ops:
            sl = []
            for a, (v0, v1) in enumerate((x, y, z)):
                a0 = int(round(min(v0, v1) * R)) - self.o[a]
                a1 = int(round(max(v0, v1) * R)) - self.o[a]
                sl.append(slice(max(a0, 0), max(a1, 0)))
            sl = tuple(sl)
            if kind == "add":
                col[sl] = self.fidx[c]
                prt[sl] = self.parts.index(part) + 1
            elif kind == "paint":
                sub = col[sl]
                sub[sub > 0] = self.fidx[c]
            else:
                col[sl] = 0
                prt[sl] = 0
        self.col, self.prt = col, prt
        self.lut = np.zeros((len(self.farben) + 1, len(STUFEN), 3))
        for i, f in enumerate(self.farben):
            self.lut[i + 1] = rampe(f["rgb"], f["amp"])
        self.glow = np.array([False] + [f["glow"] for f in self.farben])
        self.trans = np.array([False] + [f["trans"] for f in self.farben])
        # Pixel-Textur: Stufe je Klötzchen (fleckig: 0,5er-Flecken + Einzelpixel)
        ii, jj, ll = np.indices(col.shape)
        gi, gj, gl = ii + self.o[0], jj + self.o[1], ll + self.o[2]
        def h(a, b, c, s):
            x = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + c.astype(np.int64) * 1274126177 + s * 99991) & 0xFFFFFFFF
            x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
            x = x ^ (x >> 16)
            return (x & 0xFFFF) / 65535.0
        v = 0.45 * h(gi // 4, gj // 4, gl // 4, 3) + 0.35 * h(gi // 2, gj // 2, gl // 2, 1) + 0.2 * h(gi, gj, gl, 2)
        v = v + 0.35 * (h(gi, gj, gl, 5) - 0.5) * (h(gi // 2, gj // 2, gl // 2, 7) > 0.7)
        stufe = np.digitize(v, [0.2, 0.3, 0.4, 0.6, 0.7, 0.8]) - 3
        self.stufe = stufe.astype(np.int8)
        # Transformationen + Weltgrenzen
        self._tcache = {}
        self.T = [None] + [self.trafo(p) for p in self.parts]
        self.ident = np.array([True] + [np.allclose(A, np.eye(3)) and np.allclose(b, 0) for A, b in self.T[1:]])
        pts = []
        for pi in range(1, len(self.parts) + 1):
            cells = np.argwhere(prt == pi)
            if len(cells) == 0:
                continue
            mn, mx = (cells.min(0) + self.o) / R, (cells.max(0) + 1 + self.o) / R
            A, b = self.T[pi]
            for cx in (mn[0], mx[0]):
                for cy in (mn[1], mx[1]):
                    for cz in (mn[2], mx[2]):
                        pts.append(A @ np.array([cx, cy, cz]) + b)
        pts = np.array(pts)
        self.lo, self.hi = pts.min(0), pts.max(0)
        self._faces = None
        return self

    # --- Flächenliste (einmal pro Kreatur) ------------------------------
    def flaechen(self):
        if self._faces is not None:
            return self._faces
        col, prt = self.col, self.prt
        Cp, Pp = np.pad(col, 1), np.pad(prt, 1)
        filled = Pp > 0
        cells = np.argwhere(prt > 0)
        ci = cells + 1
        pc = prt[tuple(cells.T)]
        cc = col[tuple(cells.T)]
        st = self.stufe[tuple(cells.T)]
        out = []
        DIRS = [(0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0)]
        for n in DIRS:
            n = np.array(n)
            nb = ci + n
            npart = Pp[tuple(nb.T)]
            ncol = Cp[tuple(nb.T)]
            blocked = (npart > 0) & ((npart == pc) | (self.ident[npart] & self.ident[pc]))
            blocked &= ~(self.trans[ncol] & ~self.trans[cc])
            vis = ~blocked
            if not vis.any():
                continue
            # Quad-Ecken (lokal, Zellkoordinaten)
            ax = [d for d in range(3) if n[d] == 0]
            a0, a1 = ax
            base = np.zeros(3)
            fixed = [d for d in range(3) if n[d] != 0][0]
            base[fixed] = 1 if n[fixed] > 0 else 0
            quad = []
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = base.copy(); q[a0] = u; q[a1] = v
                quad.append(q)
            quad = np.array(quad)
            # Kanten: (Ecke i, Ecke i+1) und Richtung m senkrecht zur Kante in der Fläche
            edges = []
            for e in range(4):
                p1, p2 = quad[e], quad[(e + 1) % 4]
                dvec = p2 - p1
                along = int(np.argmax(np.abs(dvec)))
                perp = a1 if along == a0 else a0
                sgn = 1 if p1[perp] > 0.5 else -1
                m = np.zeros(3, int); m[perp] = sgn
                nb2 = ci + m
                p3 = Pp[tuple((nb2 + n).T)]
                blk = (p3 > 0) & ((p3 == pc) | (self.ident[p3] & self.ident[pc]))
                cont = (Pp[tuple(nb2.T)] == pc) & (Cp[tuple(nb2.T)] == cc) & ~blk
                conc = blk
                edges.append((e, cont, conc))
            sel = np.nonzero(vis)[0]
            out.append(dict(n=n, quad=quad, cells=cells[sel], part=pc[sel], col=cc[sel], st=st[sel],
                            cont=np.stack([e[1][sel] for e in edges], 1), conc=np.stack([e[2][sel] for e in edges], 1)))
        self._faces = out
        return out


# ----------------------------------------------------------------------
# Allgemeiner Flächen-Renderer
# ----------------------------------------------------------------------
LICHT = np.array([0.25, -0.55, 0.8]) / np.linalg.norm([0.25, -0.55, 0.8])


def zeichne(k, d, r, u, S, x0, y0, W, H, ortho=True, ss=2):
    """d = Blickrichtung (in die Szene), r/u = Bildschirm-Achsen. S = Pixel pro Einheit (bei ss).
    x0,y0 = Weltkoordinate (r,u) der linken oberen Ecke. Gibt RGBA- und Glow-Bild zurück."""
    d, r, u = (np.asarray(a, float) for a in (d, r, u))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gimg = Image.new("RGB", (W, H), (0, 0, 0))
    dr, gd = ImageDraw.Draw(img), ImageDraw.Draw(gimg)
    polys = []
    dmin, dmax = None, None
    allz = []
    for F in k.flaechen():
        n = F["n"]
        for pi in np.unique(F["part"]):
            sel = F["part"] == pi
            A, b = k.T[pi]
            nw = A @ n
            if nw @ d >= -1e-6:
                continue
            cells = F["cells"][sel]
            corners = (cells[:, None, :] + F["quad"][None, :, :] + k.o) / R  # (N,4,3) Welt unrotiert
            cw = corners @ A.T + b
            sx = (cw @ r - x0) * S
            sy = (y0 - cw @ u) * S
            depth = (cw.mean(1)) @ d
            allz.append(depth)
            if ortho:
                lam = 0.84 + 0.16 * (-(nw @ d))
            else:
                lam = 0.58 + 0.42 * max(0.0, nw @ LICHT) + 0.06 * (nw[2] > 0.5)
            polys.append(dict(sx=sx, sy=sy, depth=depth, col=F["col"][sel], st=F["st"][sel],
                              cont=F["cont"][sel], conc=F["conc"][sel], lam=lam))
    if not polys:
        return img, gimg
    zall = np.concatenate(allz)
    dmin, dmax = zall.min(), zall.max()
    # alle Flächen sammeln und sortieren (fern → nah)
    SX = np.concatenate([p["sx"] for p in polys]); SY = np.concatenate([p["sy"] for p in polys])
    DE = np.concatenate([p["depth"] for p in polys]); CO = np.concatenate([p["col"] for p in polys])
    STU = np.concatenate([p["st"] for p in polys]); CT = np.concatenate([p["cont"] for p in polys])
    CC = np.concatenate([p["conc"] for p in polys])
    LA = np.concatenate([np.full(len(p["depth"]), p["lam"]) for p in polys])
    order = np.argsort(-DE, kind="stable")
    rgb = k.lut[CO, STU + 3] * LA[:, None]
    if ortho:
        rgb *= (1 - 0.16 * (DE - dmin) / max(dmax - dmin, 1e-6))[:, None]
    tr = k.trans[CO]
    rgb[tr] = 0.65 * rgb[tr] + 0.35 * np.array(BG)
    gl = k.glow[CO]
    rgb[gl] = np.minimum(k.lut[CO[gl], 3] * 1.0 + 10, 255)
    rgb = np.clip(rgb, 0, 255).astype(int)
    lw = max(1, int(round(S / R / 5)))
    lwc = max(1, lw // 2)
    for i in order:
        pts = list(zip(SX[i], SY[i]))
        c = tuple(rgb[i])
        dr.polygon(pts, fill=c + (255,))
        if gl[i]:
            gd.polygon(pts, fill=tuple(int(v) for v in k.lut[CO[i], 3]))
        else:
            gd.polygon(pts, fill=(0, 0, 0))
        for e in range(4):
            if CT[i, e]:
                continue
            p1, p2 = pts[e], pts[(e + 1) % 4]
            if CC[i, e]:
                dr.line([p1, p2], fill=(70, 66, 64, 255), width=lwc)
            else:
                dr.line([p1, p2], fill=(40, 38, 40, 255), width=lw)
    return img, gimg


def fertig(img, gimg, ss, S):
    """Leucht-Schein hinzufügen und herunterskalieren (Antialiasing)."""
    W, H = img.size
    if np.asarray(gimg).any():
        g = np.asarray(gimg.filter(ImageFilter.GaussianBlur(S / R * 1.6))).astype(float) * 0.85
        a = np.asarray(img).astype(float)
        alpha = a[..., 3:4] / 255
        rgb = np.where(alpha > 0, np.clip(a[..., :3] + g * 0.3, 0, 255), np.clip(np.array(BG) + g, 0, 255))
        ha = np.clip(g.max(-1, keepdims=True) / 50, 0, 1)
        na = np.maximum(alpha, ha)
        img = Image.fromarray(np.concatenate([rgb, na * 255], -1).astype(np.uint8), "RGBA")
    return img.resize((W // ss, H // ss), Image.LANCZOS)


# ----------------------------------------------------------------------
# Orthografische Ansichten
# ----------------------------------------------------------------------
ANSICHT = {
    "VORNE": ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    "HINTEN": ((0, -1, 0), (-1, 0, 0), (0, 0, 1)),
    "SEITE": ((-1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "OBEN": ((0, 0, -1), (1, 0, 0), (0, 1, 0)),
}


def world_to_view(view, p):
    d, r, u = (np.array(a, float) for a in ANSICHT[view])
    return float(np.dot(p, r)), float(np.dot(p, u))


def panel_ortho(k, view, U, pad, gu0, gu1, gv0, gv1, title, ss=2):
    W = int(round((gu1 - gu0) * U))
    H = int(round((gv1 - gv0) * U))
    img = Image.new("RGB", (W + 2 * pad, H + 2 * pad + 30), BG)
    dr = ImageDraw.Draw(img)
    ox, oy = pad, pad + 30
    fx = lambda u: ox + (u - gu0) * U
    fy = lambda v: oy + (gv1 - v) * U
    for uu in range(int(math.ceil(gu0)), int(math.floor(gu1)) + 1):
        strong = uu % 5 == 0
        dr.line([(fx(uu), oy), (fx(uu), oy + H)], fill=(210, 210, 204) if strong else (233, 233, 228), width=1)
        if strong:
            dr.text((fx(uu), oy + H + 3), str(uu), fill=(130, 130, 130), font=font(11), anchor="mt")
    for vv in range(int(math.ceil(gv0)), int(math.floor(gv1)) + 1):
        strong = vv % 5 == 0
        dr.line([(ox, fy(vv)), (ox + W, fy(vv))], fill=(210, 210, 204) if strong else (233, 233, 228), width=1)
        if strong:
            dr.text((ox - 4, fy(vv)), str(vv), fill=(130, 130, 130), font=font(11), anchor="rm")
    if view != "OBEN":
        dr.line([(ox, fy(0)), (ox + W, fy(0))], fill=(150, 120, 90), width=3)
    else:
        dr.line([(fx(0), oy), (fx(0), oy + H)], fill=(200, 170, 170), width=1)
        dr.line([(ox, fy(0)), (ox + W, fy(0))], fill=(200, 170, 170), width=1)
    dr.text((ox, 6), title, fill=INK, font=font(17, True))
    d, r, u = ANSICHT[view]
    lay, glay = zeichne(k, d, r, u, U * ss, gu0, gv1, W * ss, H * ss, ortho=True, ss=ss)
    lay = fertig(lay, glay, ss, U * ss)
    img.paste(lay, (ox, oy), lay)
    dr = ImageDraw.Draw(img)
    grp = {}
    for i, name in enumerate(k.pivots):
        p = k.pivot_welt(name)
        uv = tuple(round(v, 3) for v in world_to_view(view, p))
        grp.setdefault(uv, []).append(str(i + 1))
    for (uu, vv), nums in grp.items():
        X, Y = fx(uu), fy(vv)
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
# 3/4-Ansicht
# ----------------------------------------------------------------------
def proj_setup(yaw=35, elev=28):
    t, e = math.radians(yaw), math.radians(elev)
    r = np.array([math.cos(t), math.sin(t), 0.0])
    u = np.array([-math.sin(t) * math.sin(e), math.cos(t) * math.sin(e), math.cos(e)])
    v = np.array([math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)])
    return r, u, v


def render34(k, U, yaw=35, elev=28, ss=2, pivots=True, margin=1.5):
    r, u, v = proj_setup(yaw, elev)
    S = U * ss
    lo, hi = k.lo, k.hi
    gx0, gx1 = math.floor(lo[0] - margin), math.ceil(hi[0] + margin)
    gy0, gy1 = math.floor(lo[1] - margin), math.ceil(hi[1] + margin)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
                       + [[x, y, 0] for x in (gx0, gx1) for y in (gy0, gy1)])
    px, py = corners @ r, corners @ u
    pad = 0.6
    x0, x1 = px.min() - pad, px.max() + pad
    y0, y1 = py.min() - pad, py.max() + pad
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    bg = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(bg)
    P = lambda p: ((np.dot(p, r) - x0) * S, (y1 - np.dot(p, u)) * S)
    for x in range(gx0, gx1 + 1):
        dr.line([P((x, gy0, 0)), P((x, gy1, 0))], fill=(214, 214, 206) if x % 5 == 0 else (232, 232, 226), width=ss)
    for y in range(gy0, gy1 + 1):
        dr.line([P((gx0, y, 0)), P((gx1, y, 0))], fill=(214, 214, 206) if y % 5 == 0 else (232, 232, 226), width=ss)
    # Schatten (Draufsicht auf Boden projiziert)
    top = k.prt.any(2)
    for i, j in np.argwhere(top):
        x, y = (i + k.o[0]) / R, (j + k.o[1]) / R
        dr.polygon([P((x, y, 0)), P((x + 1 / R, y, 0)), P((x + 1 / R, y + 1 / R, 0)), P((x, y + 1 / R, 0))], fill=(224, 222, 214))
    lay, glay = zeichne(k, -v, r, u, S, x0, y1, W, H, ortho=False, ss=ss)
    lay = fertig(lay, glay, ss, S)
    img = bg.resize((W // ss, H // ss), Image.LANCZOS)
    img.paste(lay, (0, 0), lay)
    if pivots:
        dr = ImageDraw.Draw(img)
        for i, name in enumerate(k.pivots):
            X, Y = P(k.pivot_welt(name))
            X, Y = X / ss, Y / ss
            rr = 5
            dr.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=(220, 30, 40), width=2, fill=(255, 255, 255))
            dr.text((X + 7, Y - 8), str(i + 1), fill=(200, 20, 30), font=font(11, True))
    return img


# ----------------------------------------------------------------------
# Blatt
# ----------------------------------------------------------------------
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


def legende(k, w):
    img = Image.new("RGB", (w, 3000), BG)
    dr = ImageDraw.Draw(img)
    y = 0
    dr.text((0, y), k.name, fill=INK, font=font(30, True)); y += 40
    dr.text((0, y), k.zone, fill=(90, 90, 90), font=font(16)); y += 22
    for ln in wrap(k.typ, 55):
        dr.text((0, y), ln, fill=(90, 90, 90), font=font(14)); y += 19
    y += 6
    sx, sy, sz = (k.hi[a] - k.lo[a] for a in range(3))
    dr.text((0, y), f"Größe: {sx:.2f} × {sy:.2f} × {sz:.2f} Einheiten (B × L × H)", fill=INK, font=font(14)); y += 20
    dr.text((0, y), f"           = {sx/2:.2f} × {sy/2:.2f} × {sz/2:.2f} m", fill=INK, font=font(14)); y += 20
    if k.lo[2] > 0.01:
        dr.text((0, y), f"Schwebt: Unterkante Z = {k.lo[2]:.2f}", fill=(30, 110, 170), font=font(14, True)); y += 20
    y += 10
    dr.text((0, y), "Palette (Grundfarbe + Pixel-Stufen)", fill=INK, font=font(17, True)); y += 26
    for i, f in enumerate(k.farben):
        ramp = k.lut[i + 1]
        if f["amp"] > 0:
            for s in range(7):
                dr.rectangle([s * 12, y, s * 12 + 12, y + 22], fill=tuple(int(v) for v in ramp[s]))
            dr.rectangle([0, y, 84, y + 22], outline=INK, width=1)
            dr.rectangle([36, y, 48, y + 22], outline=INK, width=2)
        else:
            dr.rectangle([0, y, 84, y + 22], fill=f["rgb"], outline=INK, width=1)
        if f["trans"]:
            for t in range(0, 84, 8):
                dr.line([(t, y + 22), (t + 8, y)], fill=(255, 255, 255), width=1)
        tag = "  Neon" if f["glow"] else ("  Glas α0,65" if f["trans"] else ("" if f["amp"] > 0 else "  einfarbig"))
        dr.text((94, y + 3), f"{f['hex']}  {f['key']}{tag}", fill=INK, font=font(14)); y += 27
    y += 10
    dr.text((0, y), "Teile & Gelenke (rot = Pivot)", fill=INK, font=font(17, True)); y += 26
    for i, (part, (pos, parent)) in enumerate(k.pivots.items()):
        p = "(" + ", ".join(f"{v:g}" for v in pos) + ")"
        dr.text((0, y), f"{i+1:>2}", fill=(200, 20, 30), font=font(14, True))
        dr.text((28, y), part, fill=INK, font=font(14, True))
        dr.text((210, y), f"→ {parent}  {p}", fill=(80, 80, 80), font=font(13)); y += 20
    if k.rot:
        y += 8
        dr.text((0, y), "Schräg angebaut (Grundpose, X→Y→Z in °)", fill=INK, font=font(15, True)); y += 22
        gruppen = {}
        einzel = []
        for p, (r, um, el) in k.rot.items():
            if "#" in p:
                gruppen.setdefault(p.split("#")[0], []).append(max(abs(a) for a in r))
            else:
                einzel.append(f"{p} {tuple(int(a) if float(a).is_integer() else a for a in r)}")
        txt = "; ".join(einzel + [f"{g} ×{len(v)} (je {min(v):g}–{max(v):g}° gekippt)" for g, v in gruppen.items()])
        for ln in wrap(txt, 66):
            dr.text((0, y), ln, fill=(70, 70, 70), font=font(12)); y += 17
    rest = [p for p in k.parts if p + "_Pivot" not in k.pivots and p not in k.rot and "#" not in p]
    if rest:
        y += 6
        for ln in wrap("Starr am Eltern-Teil/Root: " + ", ".join(rest), 70):
            dr.text((0, y), ln, fill=(110, 110, 110), font=font(12)); y += 17
    if k.notiz:
        y += 12
        dr.text((0, y), "Hinweise", fill=INK, font=font(17, True)); y += 24
        for ln in wrap(k.notiz, 54):
            dr.text((0, y), ln, fill=INK, font=font(13)); y += 18
    y += 14
    for ln in ["Achsen: +X rechts, −Y vorne, +Z oben", "1 Einheit = 0,5 m · Klötzchen 0,25 · Raster 1 / 5",
               "Ansichten orthografisch, gleicher Maßstab", "Hell = nah, dunkler = weiter weg",
               "Pixel-Textur: jedes Klötzchen eine Stufe der Rampe"]:
        dr.text((0, y), ln, fill=(120, 120, 120), font=font(12)); y += 17
    return img.crop((0, 0, w, y + 10))


def blatt(k, path, maxw=2400):
    k.voxel()
    lo, hi = k.lo, k.hi
    m = 1.0
    X0, X1 = math.floor(lo[0] - m), math.ceil(hi[0] + m)
    Y0, Y1 = math.floor(lo[1] - m), math.ceil(hi[1] + m)
    Z0, Z1 = math.floor(min(lo[2], 0) - m), math.ceil(hi[2] + m)
    Xr, Yr, Zr = X1 - X0, Y1 - Y0, Z1 - Z0
    LEG = 500
    U = int(min(44, (maxw - LEG - 260) / (2 * Xr + Yr), 1150 / (Zr + Yr)))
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
    q = render34(k, int(U * 1.25))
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
        U = max(R * 2, int((maxw / spalten - 60) / (big * 1.25)))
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
