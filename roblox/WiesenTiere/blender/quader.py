"""
Quader-Stil: zerlegt jedes Teil eines Klötzchen-Modells in wenige saubere Quader
(wie bei den Vorlagen, die aus großen Blöcken bestehen statt aus Treppenstufen).
Vorgehen je Teil: Schicht für Schicht (entlang einer Achse) in Rechtecke zerlegen,
übereinanderliegende, fast gleiche Rechtecke zu einem Quader zusammenfassen.
"""

import numpy as np


def max_rect(mask):
    """Größtes Rechteck aus True-Zellen in einer 2D-Maske: (flaeche, r0, r1, c0, c1) exklusiv."""
    h, w = mask.shape
    hist = np.zeros(w, int)
    best = (0, 0, 0, 0, 0)
    for r in range(h):
        hist = np.where(mask[r], hist + 1, 0)
        st = []
        for c in range(w + 1):
            cur = hist[c] if c < w else 0
            start = c
            while st and st[-1][1] >= cur:
                s, hh = st.pop()
                area = hh * (c - s)
                if area > best[0]:
                    best = (area, r - hh + 1, r + 1, s, c)
                start = s
            st.append((start, cur))
    return best


def rects(mask, min_area=1):
    m = mask.copy()
    out = []
    while m.any():
        a, r0, r1, c0, c1 = max_rect(m)
        if a < min_area:
            break
        out.append((r0, r1, c0, c1))
        m[r0:r1, c0:c1] = False
    return out


def boxes_of(mask, axis=2, tol=1):
    """Quader (je (lo, hi) für die drei Achsen) für eine 3D-Maske, Schichten entlang axis."""
    other = [a for a in (0, 1, 2) if a != axis]
    n = mask.shape[axis]
    open_, done = [], []
    for k in range(n):
        sl = np.take(mask, k, axis=axis)
        rs = rects(sl)
        used = set()
        new_open = []
        for (r0, r1, c0, c1) in rs:
            hit = None
            for i, bx in enumerate(open_):
                if i in used:
                    continue
                lr = bx["last"]
                if max(abs(lr[0] - r0), abs(lr[1] - r1), abs(lr[2] - c0), abs(lr[3] - c1)) <= tol:
                    hit = i
                    break
            if hit is None:
                bx = dict(k0=k, k1=k + 1, r0=r0, r1=r1, c0=c0, c1=c1, last=(r0, r1, c0, c1), n=1, acc=[(r0, r1, c0, c1)])
            else:
                used.add(hit)
                bx = open_[hit]
                bx["k1"] = k + 1
                bx["last"] = (r0, r1, c0, c1)
                bx["acc"].append((r0, r1, c0, c1))
            new_open.append(bx)
        for i, bx in enumerate(open_):
            if i not in used:
                done.append(bx)
        open_ = new_open
    done += open_
    out = []
    for bx in done:
        acc = np.array(bx["acc"])
        # Mittelwert der Schichten (gerundet): glättet einzelne Ausreißer
        r0, r1, c0, c1 = [int(round(v)) for v in np.median(acc, 0)]
        rng = [None, None, None]
        rng[axis] = (bx["k0"], bx["k1"])
        rng[other[0]] = (r0, r1)
        rng[other[1]] = (c0, c1)
        out.append(rng)
    return out


def quaderize(m, axes=None, tol=1, skip=()):
    """Alle Teile eines VoxModel in Quader umbauen. axes: {teilname-präfix: achse}."""
    axes = axes or {}
    fill_idx = int(m.occ[m.occ >= 0].max()) if (m.occ >= 0).any() else 0
    total = 0
    for pi, name in enumerate(m.parts):
        if any(name.startswith(s) for s in skip):
            continue
        sel = (m.plab == pi) & (m.occ >= 0)
        if not sel.any():
            continue
        ax = 2
        for pre, a in axes.items():
            if name.startswith(pre):
                ax = a
        bxs = boxes_of(sel, ax, tol)
        bi = np.bincount(m.occ[sel]).argmax()
        m.occ[sel] = -1
        new = np.zeros_like(sel)
        for (c, f, z) in bxs:
            new[c[0]:c[1], f[0]:f[1], z[0]:z[1]] = True
        new &= (m.occ < 0)   # keine anderen Teile überschreiben
        m.occ[new] = bi
        m.plab[new] = pi
        total += len(bxs)
    return total
