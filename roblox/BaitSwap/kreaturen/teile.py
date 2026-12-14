"""Wiederverwendbare Detail-Bausteine (alle Maße in Einheiten, Raster 0,25)."""


def q(v):
    return round(v * 4) / 4


def auge(k, part, x, z, yf, xs=None, tiefe=0.75, farben=("auge", "iris", "glanz"), iris=True):
    """Auge bündig auf der Vorderfläche y=yf (Kopf beginnt bei yf), symmetrisch.
    x=(x0,x1) auf der +X-Seite, z=(z0,z1). xs: Seitenfläche des Kopfes für 'ums Eck'-Auge."""
    a, ir, gl = farben
    x0, x1 = x
    z0, z1 = z
    k.b(part, x, (yf, yf + 0.25), z, a, sym=True)
    if iris and ir:
        k.b(part, (q((x0 + x1) / 2), x1), (yf, yf + 0.25), (z0, q((z0 + z1) / 2)), ir, sym=True)
    k.b(part, (x0, x0 + 0.25), (yf, yf + 0.25), (z1 - 0.25, z1), gl, sym=True)
    if xs is not None:
        k.b(part, (xs - 0.25, xs), (yf, yf + tiefe), z, a, sym=True)
        k.b(part, (xs - 0.25, xs), (yf + 0.25, yf + 0.5), (z1 - 0.25, z1), gl, sym=True)


def seitenauge(k, part, xs, y, z, farben=("auge", "iris", "glanz")):
    """Auge auf der Seitenfläche x=xs (Tiere mit seitlichen Augen)."""
    a, ir, gl = farben
    k.b(part, (xs - 0.25, xs), y, z, a, sym=True)
    if ir:
        k.b(part, (xs - 0.25, xs), (q((y[0] + y[1]) / 2), y[1]), (z[0], q((z[0] + z[1]) / 2)), ir, sym=True)
    k.b(part, (xs - 0.25, xs), (y[0], y[0] + 0.25), (z[1] - 0.25, z[1]), gl, sym=True)


def kristall(k, part, cx, cy, z, h, w=1, farben=("kristall", "kristall_hell", "kristall_dunkel"),
             neig=(0, 0), sym=False):
    """Kristallsäule mit Spitze. neig=(dx,dy) je Stufe – erzeugt schräg stehende Kristalle."""
    m, hell, dunkel = farben
    stufen = max(1, int(round(h / 0.75)))
    sh = h / stufen
    x, y = cx, cy
    for i in range(stufen):
        zz = (q(z + i * sh), q(z + (i + 1) * sh))
        k.b(part, (x - w / 2, x + w / 2), (y - w / 2, y + w / 2), zz, m, sym=sym)
        k.b(part, (x - w / 2, x - w / 2 + 0.25), (y - w / 2, y + w / 2), zz, hell, sym=sym)
        k.b(part, (x + w / 2 - 0.25, x + w / 2), (y + w / 2 - 0.25, y + w / 2), zz, dunkel, sym=sym)
        x, y = x + neig[0], y + neig[1]
    k.b(part, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (q(z + h), q(z + h) + 0.5), hell, sym=sym)


def pilz(k, part, cx, cy, z, r=0.75, h=0.75, farben=("stiel", "kappe", "punkt", "kappe_dunkel"), sym=False):
    """Kleiner Fliegenpilz: Stiel, Hut mit Stufe, weiße Punkte."""
    st, ka, pu, kd = farben
    k.b(part, (cx - 0.25, cx + 0.25), (cy - 0.25, cy + 0.25), (z, z + h), st, sym=sym)
    k.b(part, (cx - r, cx + r), (cy - r, cy + r), (z + h, z + h + 0.5), ka, sym=sym)
    k.b(part, (cx - r, cx + r), (cy - r, cy + r), (z + h, z + h + 0.25), kd, sym=sym)
    k.b(part, (cx - r + 0.25, cx + r - 0.25), (cy - r + 0.25, cy + r - 0.25), (z + h + 0.5, z + h + 0.75), ka, sym=sym)
    k.b(part, (cx - r + 0.25, cx - r + 0.5), (cy - 0.25, cy), (z + h + 0.5, z + h + 0.75), pu, sym=sym)
    k.b(part, (cx + 0.25, cx + 0.5), (cy - r + 0.25, cy - r + 0.5), (z + h + 0.5, z + h + 0.75), pu, sym=sym)
    k.b(part, (cx - 0.25, cx), (cy - r, cy - r + 0.25), (z + h + 0.25, z + h + 0.5), pu, sym=sym)


def halm(k, part, x, y, z, h, farbe, blatt=None, sym=False):
    """Grashalm / Moos-Spross: dünne Säule mit seitlichem Blättchen."""
    k.b(part, (x, x + 0.25), (y, y + 0.25), (z, z + h), farbe, sym=sym)
    if blatt:
        k.b(part, (x + 0.25, x + 0.5), (y, y + 0.25), (z + h - 0.5, z + h - 0.25), blatt, sym=sym)


def flecken(k, part, liste, sym=False):
    """liste: [(x, y, z, farbe), ...] – kleine Farbflächen/Klötzchen."""
    for x, y, z, c in liste:
        k.b(part, x, y, z, c, sym=sym)
