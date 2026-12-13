"""Findet Seiten zweier Boxen, die in derselben Ebene liegen und sich überlappen (Z-Fighting)."""
from animals import ANIMALS
AX = {"front": (1, 1), "back": (1, 0), "right": (0, 1), "left": (0, 0), "top": (2, 1), "bottom": (2, 0)}

def rect(b, f):
    a, hi = AX[f]
    lo = [b.pos[i] for i in range(3)]
    up = [b.pos[i] + b.size[i] for i in range(3)]
    plane = up[a] if hi else lo[a]
    others = [i for i in range(3) if i != a]
    return a, hi, plane, [(lo[i], up[i]) for i in others]

def check(name, boxes):
    bad = []
    for i, b in enumerate(boxes):
        for c in boxes[i + 1:]:
            if b.rot or c.rot:
                continue
            for f in AX:
                if f in b.hide or f in c.hide:
                    continue
                a1, h1, p1, r1 = rect(b, f)
                a2, h2, p2, r2 = rect(c, f)
                if abs(p1 - p2) < 1e-6 and all(x[0] < y[1] and y[0] < x[1] for x, y in zip(r1, r2)):
                    bad.append((b.name, c.name, f))
    return bad

if __name__ == "__main__":
    for n, fn in ANIMALS.items():
        print(n, check(n, fn()))
