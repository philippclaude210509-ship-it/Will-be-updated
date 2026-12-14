"""Animations-Vorschau: bewegt die Teile jeder Kreatur um ihre Gelenke (Pivots) und rendert GIFs.

Jede Kreatur bekommt 3 Clips hintereinander:
  1. Idle      – Atmen, Kopf, Ohren, Schwanz, schwebende Teile
  2. Bewegung  – Laufen / Watscheln / Krabbeln / Kriechen / Fliegen / Schwimmen / Schlängeln
  3. Spezial   – eigene Aktion pro Kreatur (Grasen, Hüpfen, Stich, Flügelschlag …)

Konvention der Winkel wie in skizze.dreh: Grad, X→Y→Z.  Rx(+) kippt vorne (−Y) nach unten,
Rz(+) dreht +X nach hinten (+Y).  Auf der linken Seite (L) werden ry/rz gespiegelt.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw

from skizze import R, BG, INK, font, render34

TAU = 2 * math.pi


def sn(x):
    return math.sin(TAU * x)


def puls(t):
    """0 → 1 → 0 (weich)."""
    return math.sin(math.pi * min(max(t, 0), 1)) ** 2


def weich(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Pose:
    def __init__(self, k):
        self.k = k
        self.teile = {}
        self.wurzel = [np.zeros(3), np.zeros(3), np.zeros(3)]  # rot, zentrum, versatz

    def hat(self, part):
        return part in self.k.parts or part + "_Pivot" in self.k.pivots

    def r(self, part, rx=0.0, ry=0.0, rz=0.0, d=(0, 0, 0)):
        """Teil drehen/verschieben. '*' im Namen = beide Seiten (L gespiegelt)."""
        if "*" in part:
            self.r(part.replace("*", "R"), rx, ry, rz, d)
            self.r(part.replace("*", "L"), rx, -ry, -rz, (-d[0], d[1], d[2]))
            return
        if not self.hat(part):
            return
        a, o = self.teile.get(part, ((0, 0, 0), (0, 0, 0)))
        self.teile[part] = ((a[0] + rx, a[1] + ry, a[2] + rz), (o[0] + d[0], o[1] + d[1], o[2] + d[2]))

    def root(self, rx=0.0, ry=0.0, rz=0.0, um=(0, 0, 0), d=(0, 0, 0)):
        self.wurzel[0] = self.wurzel[0] + np.array([rx, ry, rz])
        self.wurzel[1] = np.array(um, float)
        self.wurzel[2] = self.wurzel[2] + np.array(d, float)

    def alle(self, muster):
        rx = re.compile(muster)
        return [p for p in self.k.parts if rx.fullmatch(p)]


def schwanzkette(k):
    for kette in (["Tail", "Tail2", "Tail3", "Tail4", "Tail5"], ["Tail1", "Tail2", "Tail3", "Tail4", "Tail5"]):
        if kette[0] in k.parts and (kette[0] + "_Pivot") in k.pivots:
            return [t for t in kette if t in k.parts]
    return []


# ----------------------------------------------------------------------
# Immer aktiv: schwebende Teile, Flammen, Schlüssel, Reaktor
# ----------------------------------------------------------------------
def immer(P, t):
    k = P.k
    schweb = [p for p in k.parts if re.match(r"(Wuerfel|Splitter|Glut|Funke)#", p)]
    for i, p in enumerate(schweb):
        P.r(p, 0, 0, 360 * t, d=(0, 0, 0.5 * sn(t + i / max(len(schweb), 1))))
    for i, p in enumerate(x for x in k.parts if x.startswith("Dampf#")):
        P.r(p, 0, 0, 90 * t, d=(0, 0.6 * t, 1.5 * ((t + i / 3) % 1)))
    for i, p in enumerate(x for x in k.parts if x.startswith("Flamme#")):
        P.r(p, 12 * sn(3 * t + i * 0.37), 8 * sn(2 * t + i * 0.21), 0)
    P.r("Key", 0, 360 * t, 0)
    P.r("Reactor", 0, 360 * t, 0)
    if P.hat("Wisp"):
        P.r("Wisp", 0, 0, 30 * sn(t), d=(0, 0, 0.6 * sn(t)))
    for i, p in enumerate(x for x in k.parts if x.startswith("Duese#")):
        P.r(p, 4 * sn(4 * t + i * 0.5), 0, 0)


# ----------------------------------------------------------------------
# Clip 1: Idle
# ----------------------------------------------------------------------
def idle(P, t):
    k = P.k
    P.root(d=(0, 0, 0.12 * sn(t)))
    P.r("Head", 3 * sn(t + 0.2), 0, 3 * sn(t * 1 + 0.6))
    P.r("Neck", 2 * sn(t + 0.1))
    zuck = max(0.0, sn(2 * t)) ** 6
    P.r("Ear_*", -14 * zuck, 0, 0)
    P.r("Federohr_*", -10 * zuck)
    P.r("Antenna_*", 12 * sn(t), 0, 6 * sn(2 * t))
    P.r("Eye_*", 8 * sn(t), 0, 0)
    P.r("Throat", 0, 0, 0, d=(0, -0.35 * max(0, sn(2 * t)), 0))
    for i, p in enumerate(schwanzkette(k)):
        if k.name.endswith("Scorpion") or p.startswith("Tail") and "Stinger" in k.parts:
            P.r(p, 2 * sn(t - 0.1 * i), 0, 0)
        elif "Fluke" in k.parts:
            P.r(p, 5 * sn(t - 0.15 * i))
        else:
            P.r(p, 0, 0, 8 * sn(t - 0.12 * i))
    P.r("Fluke", 8 * sn(t - 0.5))
    P.r("Fin_*", 0, 0, 10 * sn(t))
    P.r("Wing_*", 0, -4 * sn(t), 0)
    for i in range(1, 9):
        P.r(f"Seg{i}", 0, 0, 3 * sn(t - i / 8))
    P.r("SnakeHead", 0, 0, 12 * sn(t))
    P.r("HeadGoat", 4 * sn(t + 0.3))
    P.r("HeadDragon", 4 * sn(t + 0.6))
    P.r("Arm_*", 3 * sn(t))
    if "Fluke" in k.parts:
        P.root(d=(0, 0, 0.35 * sn(t)))


# ----------------------------------------------------------------------
# Clip 2: Fortbewegung
# ----------------------------------------------------------------------
def gangart(k):
    teile = set(k.parts)
    if "Seg1" in teile:
        return "schlaengeln", "Schlängeln"
    if "Fluke" in teile:
        return "schwimmen", "Schwimmen"
    if k.name == "Bee":
        return "fliegen", "Fliegen"
    if k.name in ("Bunny", "Frog", "Wisp Toad"):
        return "hoppeln", "Hoppeln"
    if "Leg_R1" in teile:
        return "krabbeln", "Krabbeln"
    if "Leg_RF" in teile:
        if any(p.startswith("Zeh#") for p in teile) or k.name in ("Quartz Turtle",):
            return "kriechen", "Kriechen"
        return "laufen", "Laufen"
    if "Arm_R" in teile:
        return "stapfen", "Stapfen"
    return "watscheln", "Watscheln"


def bewegung(P, t):
    k = P.k
    art, _ = gangart(k)
    s = sn(t)
    kette = schwanzkette(k)
    if art == "laufen":
        A = 24
        for leg, ph in (("Leg_RF", 0), ("Leg_LB", 0), ("Leg_LF", 0.5), ("Leg_RB", 0.5)):
            P.r(leg, A * sn(t + ph))
        P.root(d=(0, 0, 0.18 * abs(math.cos(TAU * t))))
        P.r("Head", 4 * sn(2 * t))
        P.r("Neck", 3 * sn(2 * t))
        for i, p in enumerate(kette):
            P.r(p, 0, 0, 12 * sn(t - 0.15 * i))
    elif art == "kriechen":
        A = 22
        for leg, ph in (("Leg_RF", 0), ("Leg_LB", 0), ("Leg_LF", 0.5), ("Leg_RB", 0.5)):
            v = A * sn(t + ph)
            P.r(leg, 0, 0, v if "_R" in leg else -v, d=(0, 0, 0.3 * max(0, math.cos(TAU * (t + ph)))))
        P.root(rz=6 * s)
        P.r("Head", 0, 0, -6 * s)
        for i, p in enumerate(kette):
            P.r(p, 0, 0, -10 * sn(t - 0.12 * i))
    elif art == "krabbeln":
        legs = sorted(p for p in k.parts if re.fullmatch(r"Leg_[RL]\d", p))
        for leg in legs:
            n = int(leg[-1])
            ph = 0 if (n % 2 == 1) == (leg[4] == "R") else 0.5
            v = 16 * sn(2 * t + ph)
            lift = 12 * max(0, math.cos(TAU * (2 * t + ph)))
            P.r(leg, 0, -lift if leg[4] == "R" else lift, v if leg[4] == "R" else -v)
        P.r("Claw_*", 0, 0, 8 * sn(2 * t))
        P.r("Arm_*", 5 * sn(2 * t))
        for i, p in enumerate(kette):
            P.r(p, 3 * sn(2 * t - 0.1 * i))
        P.r("Wing_*", 0, -6 * sn(8 * t), 0)
    elif art == "watscheln":
        for leg, ph in (("Leg_R", 0), ("Leg_L", 0.5), ("Foot_R", 0), ("Foot_L", 0.5)):
            P.r(leg, 26 * sn(t + ph))
        P.root(ry=5 * s, rz=4 * s, d=(0, 0, 0.15 * abs(math.cos(TAU * t))))
        P.r("Head", 3 * sn(2 * t), 0, -4 * s)
        P.r("Wing_*", 0, -10 * abs(s), 0)
        P.r("Neck", 6 * sn(2 * t))
        for i, p in enumerate(kette):
            P.r(p, 0, 0, 10 * sn(t - 0.2 * i))
    elif art == "stapfen":
        P.r("Leg_R", 22 * s)
        P.r("Leg_L", -22 * s)
        P.r("Arm_R", -18 * s)
        P.r("Arm_L", 18 * s)
        P.root(rz=3 * s, d=(0, 0, 0.25 * abs(math.cos(TAU * t))))
        P.r("Head", 0, 0, -3 * s)
    elif art == "hoppeln":
        u = (2 * t) % 1
        h = math.sin(math.pi * u)
        P.root(rx=-8 * sn(u), d=(0, 0, 1.4 * h))
        P.r("Leg_*B", 30 * h)
        P.r("Leg_*F", -20 * h)
        P.r("Ear_*", 12 * h)
        if "Wisp" in k.parts:
            P.r("Wisp", 0, 0, 0, d=(0, 0, -0.6 * h))
    elif art == "fliegen":
        P.r("Wing_*", 0, 35 * sn(6 * t), 0)
        P.root(rx=4 * s, d=(0, 0, 1.2 + 0.4 * s))
        for p in k.parts:
            if p.startswith("Leg_"):
                P.r(p, 10 * sn(t + 0.3))
        P.r("Stinger", 6 * s)
    elif art == "schwimmen":
        for i, p in enumerate(kette):
            P.r(p, 12 * sn(t - 0.15 * i))
        P.r("Fluke", 20 * sn(t - 0.5))
        P.r("Fin_*", 0, 0, 22 * s)
        P.root(rx=3 * sn(t + 0.25), d=(0, 0, 0.5 * s))
    elif art == "schlaengeln":
        for i in range(1, 9):
            P.r(f"Seg{i}", 0, 0, 9 * sn(t - i / 6))
        P.r("Neck1", 0, 0, 10 * s)
        P.r("Neck2", 0, 0, -8 * s)
        P.r("Head", 0, 0, -6 * s)


# ----------------------------------------------------------------------
# Clip 3: Spezial
# ----------------------------------------------------------------------
SPEZIAL = {
    "Sheep": ("grasen", "Grasen"), "Bunny": ("lauschen", "Lauschen + Schnuppern"), "Bee": ("stechen", "Stich"),
    "Frog": ("quaken", "Quaken"), "Moss Fox": ("sprung", "Pirsch-Sprung"), "Mushroom Badger": ("graben", "Graben"),
    "Bark Stag": ("geweih", "Geweih-Stoß"), "Forest Owl": ("kopfdrehen", "Kopf drehen"),
    "Pebble Crab": ("zwicken", "Zwicken"), "Sapphire Otter": ("maennchen", "Männchen machen"),
    "Quartz Turtle": ("einziehen", "Einziehen"), "Prism Heron": ("fischen", "Fischen"),
    "Sand Scorpion": ("stechen", "Stich"), "Cactus Armadillo": ("einrollen", "Einrollen"),
    "Dune Jackal": ("heulen", "Heulen"), "Sun Falcon": ("flattern", "Flügelschlag"),
    "Mire Newt": ("schnappen", "Schnappen"), "Wisp Toad": ("irrlicht", "Irrlicht kreist"),
    "Shadow Alligator": ("schnappen", "Biss"), "Swamp Basilisk": ("kragen", "Kragen spreizen"),
    "Ember Salamander": ("schnappen", "Fauchen"), "Ash Scorpion": ("stechen", "Glutstich"),
    "Magma Golem": ("stampfen", "Bodenschlag"), "Ember Phoenix Chick": ("flattern", "Flattern"),
    "Ice Penguin": ("rutschen", "Bauchrutscher"), "Snow Leopard": ("sprung", "Sprung"),
    "Glacier Mammoth": ("trompeten", "Trompeten"), "Polar Wyvern": ("flattern", "Flügelschlag"),
    "Gear Owl": ("kopfdrehen", "Kopf drehen + Aufziehen"), "Brass Automaton Stag": ("geweih", "Geweih-Stoß"),
    "Spring Lynx": ("sprung", "Federsprung"), "Clockwork Griffin": ("flattern", "Flügelschlag"),
    "Rift Shadow Wolf": ("heulen", "Heulen"), "Aether Manticore": ("stechen", "Stachelschlag"),
    "Star Chimera": ("bruellen", "Dreifach-Brüllen"), "Galaxy Colossus": ("stampfen", "Sternenschlag"),
    "Sanctum Warden": ("flattern", "Flügelschild"), "Void Serpent": ("aufbaeumen", "Aufbäumen + Biss"),
    "Astral Leviathan": ("verschlingen", "Verschlingen"), "Omega Titan": ("kernstrahl", "Kernstrahl"),
}


def spezial(P, t):
    k = P.k
    art = SPEZIAL.get(k.name, ("grasen", ""))[0]
    p = puls(t)
    kette = schwanzkette(k)
    if art == "grasen":
        e = weich(t / 0.25) * (1 - weich((t - 0.75) / 0.25))
        P.r("Head", 38 * e + 4 * e * sn(4 * t), 0, 5 * e * sn(2 * t))
        P.r("Ear_*", 10 * e)
        P.r("Tail", 0, 0, 15 * sn(3 * t))
    elif art == "lauschen":
        P.r("Ear_*", -22 * p, 0, 0)
        P.r("Head", -10 * p + 3 * p * sn(6 * t), 0, 8 * p * sn(t))
        P.root(rx=-10 * p, um=(0, 4, 0))
    elif art == "quaken":
        for i in range(3):
            u = weich((t - i * 0.3) / 0.12) * (1 - weich((t - i * 0.3 - 0.15) / 0.12))
            P.r("Throat", 0, 0, 0, d=(0, -0.9 * u, -0.2 * u))
            P.r("Head", -8 * u)
    elif art == "stechen":
        for i, q in enumerate(kette):
            P.r(q, 9 * p)
        P.r("Stinger", 40 * p)
        P.r("Claw_*", 0, 0, -18 * p)
        P.r("Arm_*", -12 * p)
        if k.name == "Bee":
            P.root(rx=22 * p, d=(0, -1.2 * p, 1 + 0.3 * sn(t)))
            P.r("Stinger", -25 * p)
            P.r("Wing_*", 0, 35 * sn(6 * t), 0)
        P.r("Head", -8 * p)
        P.r("Wing_*", 0, 25 * sn(2 * t), 0)
    elif art == "sprung":
        c = weich(t / 0.2) * (1 - weich((t - 0.15) / 0.1))
        u = (t - 0.25) / 0.5
        h = math.sin(math.pi * u) if 0 <= u <= 1 else 0
        lnd = weich((t - 0.75) / 0.08) * (1 - weich((t - 0.85) / 0.15))
        P.root(rx=-14 * h * math.cos(math.pi * u) if h else 0, d=(0, -2.5 * h, 3.5 * h - 0.6 * c - 0.4 * lnd))
        P.r("Leg_*F", -40 * h + 15 * c)
        P.r("Leg_*B", 40 * h - 10 * c)
        P.r("Head", 8 * c - 6 * h)
        P.r("Ear_*", 20 * h)
        for i, q in enumerate(kette):
            P.r(q, 12 * h, 0, 0)
    elif art == "graben":
        P.root(rx=12 * p, um=(0, 4, 0))
        P.r("Head", 18 * p)
        P.r("Leg_RF", -50 * p * max(0, sn(3 * t)))
        P.r("Leg_LF", -50 * p * max(0, -sn(3 * t)))
        P.r("Tail", 0, 0, 20 * sn(3 * t))
    elif art == "geweih":
        a = weich(t / 0.35)
        st = weich((t - 0.4) / 0.1) * (1 - weich((t - 0.6) / 0.35))
        P.r("Neck", 18 * a * (1 - weich((t - 0.7) / 0.3)))
        P.r("Head", 25 * a * (1 - weich((t - 0.7) / 0.3)) + 10 * st)
        P.root(rx=4 * st, d=(0, -1.5 * st, 0))
        P.r("Leg_*F", -15 * st)
        P.r("Leg_*B", 15 * st)
        P.r("Leg_RF", 10 * max(0, sn(3 * t)) * (1 - a))
    elif art == "kopfdrehen":
        P.r("Head", 0, 0, 90 * sn(t))
        P.r("Key", 0, 720 * t, 0)
        P.r("Wing_*", 0, -10 * p, 0)
    elif art == "zwicken":
        P.r("Arm_*", -25 * p)
        P.r("Claw_*", 0, 0, 22 * sn(3 * t) * p)
        P.r("Eye_*", -15 * p)
        P.root(d=(0, 0, 0.4 * p))
    elif art == "maennchen":
        P.root(rx=-38 * p, um=(0, 3.5, 0))
        P.r("Leg_*F", -55 * p + 15 * p * sn(4 * t))
        P.r("Head", 22 * p)
        for i, q in enumerate(kette):
            P.r(q, (42 if i == 0 else -6) * p)
    elif art == "einziehen":
        P.r("Head", 0, 0, 0, d=(0, 2.5 * p, -0.3 * p))
        P.r("Leg_R*" if False else "Leg_RF", 0, 0, 0, d=(-1.2 * p, 0.3 * p, 0.8 * p))
        P.r("Leg_LF", 0, 0, 0, d=(1.2 * p, 0.3 * p, 0.8 * p))
        P.r("Leg_RB", 0, 0, 0, d=(-1.2 * p, -0.3 * p, 0.8 * p))
        P.r("Leg_LB", 0, 0, 0, d=(1.2 * p, -0.3 * p, 0.8 * p))
        P.r("Tail", 0, 0, 0, d=(0, -1.2 * p, 0))
        P.root(d=(0, 0, -0.8 * p))
    elif art == "einrollen":
        P.r("Head", 30 * p, 0, 0, d=(0, 2.2 * p, 0.9 * p))
        P.r("Tail", 45 * p)
        P.r("Tail2", 40 * p)
        for leg in ("Leg_RF", "Leg_LF", "Leg_RB", "Leg_LB"):
            P.r(leg, 0, 0, 0, d=(0, 0, 1.6 * p))
        P.root(d=(0, 0, -1.5 * p))
    elif art == "fischen":
        a = weich(t / 0.3) * (1 - weich((t - 0.75) / 0.25))
        st = weich((t - 0.4) / 0.08) * (1 - weich((t - 0.55) / 0.15))
        P.r("Neck", 30 * a + 30 * st)
        P.r("Head", 15 * a + 25 * st)
        P.root(rx=6 * a, um=(0, 0, 0))
    elif art == "heulen":
        P.r("Head", -38 * p)
        P.r("Ear_*", -15 * p)
        P.root(rx=-6 * p, um=(0, 4, 0))
        for i, q in enumerate(kette):
            P.r(q, -10 * p, 0, 6 * sn(2 * t))
        P.r("Head", 3 * p * sn(8 * t))
    elif art == "flattern":
        gespreizt = any(x.startswith("Wing_Feder#") for x in k.parts)
        if gespreizt:
            P.r("Wing_*", 0, 42 * sn(2 * t), 0)
            P.root(d=(0, 0, 2.2 * p))
            P.r("Leg_*", 25 * p)
            P.r("Leg_*B", 30 * p)
            P.r("Leg_*F", -20 * p)
        else:
            fl = 0.5 - 0.5 * math.cos(TAU * 2 * t)
            P.r("Wing_*", 0, -(15 + 60 * fl) * p, 0)
            P.root(d=(0, 0, 1.2 * p))
            P.r("Leg_*", 15 * p)
        P.r("Head", -8 * p)
        P.r("Neck", -10 * p)
        for i, q in enumerate(kette):
            P.r(q, -8 * p)
        for x in k.parts:
            if x.startswith("Schwanzfeder#"):
                P.r(x, -15 * p)
    elif art == "schnappen":
        v = sn(2 * t)
        P.r("Head", -24 * max(v, 0) ** 2 + 10 * max(-v, 0) ** 3)
        P.root(d=(0, -0.8 * p, 0))
        for i, q in enumerate(kette):
            P.r(q, 0, 0, 15 * sn(2 * t - 0.15 * i))
        for i, x in enumerate(z for z in k.parts if z.startswith("Flamme#")):
            P.r(x, -20 * p)
    elif art == "kragen":
        P.r("Head", -18 * p)
        for x in k.parts:
            if x.startswith("Kragen#"):
                P.r(x, -22 * p)
        P.root(d=(0, -0.5 * p, 0.3 * p))
        for i, q in enumerate(kette):
            P.r(q, 0, 0, 12 * sn(2 * t - 0.15 * i))
    elif art == "irrlicht":
        P.r("Wisp", 0, 0, 360 * t, d=(3 * math.sin(TAU * t), 3 * (1 - math.cos(TAU * t)), 1.5 * p))
        P.r("Head", -14 * p, 0, 0)
        P.root(d=(0, 0, 0.3 * p))
    elif art == "rutschen":
        P.root(rx=78 * p, um=(0, -3, 0), d=(0, -3 * p, 0.2 * p))
        P.r("Wing_*", 0, -50 * p, 0)
        P.r("Leg_*", 55 * p)
        P.r("Head", -50 * p)
    elif art == "trompeten":
        for tr, w in (("Trunk1", -30), ("Trunk2", -30), ("Trunk3", -45), ("Trunk4", -20)):
            P.r(tr, w * p + 4 * p * sn(4 * t))
        P.r("Head", -16 * p)
        P.r("Ear_*", 0, -30 * p, 0)
        P.root(rx=-5 * p, um=(0, 4, 0))
        P.r("Leg_*F", -10 * p)
    elif art in ("stampfen", "kernstrahl"):
        if art == "stampfen":
            hoch = weich(t / 0.45)
            schlag = weich((t - 0.5) / 0.08)
            zurueck = weich((t - 0.7) / 0.3)
            e = hoch * (1 - schlag)
            dip = schlag * (1 - zurueck)
            P.r("Arm_*", -150 * e - 20 * dip)
            P.r("Hand_*", -20 * e)
            P.r("Head", -10 * e + 8 * dip)
            P.root(rx=-6 * e + 8 * dip, um=(0, 0, 0), d=(0, 0, -0.6 * dip))
        else:
            P.r("Arm_*", -85 * p, 0, 0)
            P.r("Hand_*", -10 * p)
            P.r("Head", -8 * p)
            P.r("Reactor", 0, 720 * t, 0)
            P.root(d=(0, 0, 1.2 * p))
            for i, x in enumerate(z for z in k.parts if z.startswith("Duese#")):
                P.r(x, 10 * p)
    elif art == "bruellen":
        P.r("Head", -28 * puls(t / 0.6))
        P.r("HeadGoat", -26 * puls((t - 0.2) / 0.6))
        P.r("HeadDragon", -30 * puls((t - 0.4) / 0.6))
        P.r("SnakeHead", -30 * p, 0, 20 * sn(2 * t))
        P.root(rx=-5 * p, um=(0, 4, 0))
        P.r("Wing_*", 0, 30 * sn(2 * t) * p, 0)
    elif art == "aufbaeumen":
        a = weich(t / 0.4) * (1 - weich((t - 0.75) / 0.25))
        b = weich((t - 0.45) / 0.08) * (1 - weich((t - 0.6) / 0.15))
        P.r("Neck1", -20 * a + 10 * b)
        P.r("Neck2", -14 * a + 10 * b)
        P.r("Neck3", 8 * a)
        P.r("Head", 20 * a + 20 * b)
        for i in range(1, 9):
            P.r(f"Seg{i}", 0, 0, 4 * sn(t - i / 6))
    elif art == "verschlingen":
        P.root(rx=-14 * p, um=(0, 0, 6), d=(0, -2 * p, 0.6 * p))
        P.r("Fin_*", 0, 0, 30 * sn(2 * t))
        P.r("Fluke", 22 * sn(2 * t))
        for i, q in enumerate(kette):
            P.r(q, 10 * sn(2 * t - 0.15 * i))


CLIPS = [("Idle", idle, 14), ("Bewegung", bewegung, 16), ("Spezial", spezial, 20)]


def clip_namen(k):
    return ["Idle", gangart(k)[1], SPEZIAL.get(k.name, ("", "Spezial"))[1]]


def posen(k):
    """Liste aller Bilder: (clipindex, t, Pose)."""
    out = []
    for ci, (_, fn, n) in enumerate(CLIPS):
        for f in range(n):
            t = f / n
            P = Pose(k)
            fn(P, t)
            immer(P, t)
            out.append((ci, t, P))
    return out


def setze(k, P):
    k.anim = P.teile if P else {}
    k.wurzel = (tuple(P.wurzel[0]), tuple(P.wurzel[1]), tuple(P.wurzel[2])) if P else None
    k._tcache = {}
    k.T = [None] + [k.trafo(p) for p in k.parts]


def grenzen(k):
    pts = []
    for pi in range(1, len(k.parts) + 1):
        cells = np.argwhere(k.prt == pi)
        if len(cells) == 0:
            continue
        mn, mx = (cells.min(0) + k.o) / R, (cells.max(0) + 1 + k.o) / R
        A, b = k.T[pi]
        for cx in (mn[0], mx[0]):
            for cy in (mn[1], mx[1]):
                for cz in (mn[2], mx[2]):
                    pts.append(A @ np.array([cx, cy, cz]) + b)
    pts = np.array(pts)
    return pts.min(0), pts.max(0)


def vorbereiten(k):
    """Voxel bauen, bewegte Teile markieren (für Kontaktflächen), feste Bildgrenzen bestimmen."""
    k.voxel()
    rest_ident = k.ident.copy()
    ps = posen(k)
    frei = np.zeros(len(k.parts) + 1, bool)
    lo, hi = k.lo.copy(), k.hi.copy()
    for _, _, P in ps:
        setze(k, P)
        wr = euler_wurzel(P)
        for pi in range(1, len(k.parts) + 1):
            A, b = k.T[pi]
            if not (np.allclose(A, wr[0], atol=1e-6) and np.allclose(b, wr[1], atol=1e-6)):
                frei[pi] = True
        l2, h2 = grenzen(k)
        lo, hi = np.minimum(lo, l2), np.maximum(hi, h2)
    k.ident = rest_ident & ~frei
    k.ident[0] = True
    k._faces = None
    k.flaechen()
    k.lo, k.hi = lo, hi
    return ps


def euler_wurzel(P):
    from skizze import euler
    M = euler(P.wurzel[0])
    c = P.wurzel[1]
    return M, c - M @ c + P.wurzel[2]


def bilder(k, breite=480):
    ps = vorbereiten(k)
    ext = max(k.hi[0] - k.lo[0], k.hi[1] - k.lo[1], k.hi[2] - k.lo[2])
    U = max(R * 2, int(breite / (ext * 1.35)))
    namen = clip_namen(k)
    frames = []
    for ci, t, P in ps:
        setze(k, P)
        img = render34(k, U, pivots=False, margin=1.0)
        frames.append(beschriften(img, k, namen, ci, t))
    # gleiche Größe erzwingen
    W = max(f.width for f in frames)
    H = max(f.height for f in frames)
    out = []
    for f in frames:
        c = Image.new("RGB", (W, H), BG)
        c.paste(f, ((W - f.width) // 2, H - f.height))
        out.append(c)
    return out


def beschriften(img, k, namen, ci, t):
    top = 58
    c = Image.new("RGB", (max(img.width, 420), img.height + top + 14), BG)
    c.paste(img, ((c.width - img.width) // 2, top))
    d = ImageDraw.Draw(c)
    d.text((12, 8), k.name, fill=INK, font=font(19, True))
    x = 12
    for i, n in enumerate(namen):
        lab = ("▶ " if i == ci else "") + f"{i+1}. {n}"
        f = font(14, i == ci)
        col = (200, 40, 50) if i == ci else (140, 140, 136)
        d.text((x, 34), lab, fill=col, font=f)
        x += int(d.textlength(lab, font=f)) + 18
    y = c.height - 8
    d.line([(12, y), (c.width - 12, y)], fill=(225, 225, 220), width=4)
    gesamt = sum(n for _, _, n in CLIPS)
    vor = sum(n for _, _, n in CLIPS[:ci]) + t * CLIPS[ci][2]
    d.line([(12, y), (12 + (c.width - 24) * (vor + 1) / gesamt, y)], fill=(200, 40, 50), width=4)
    return c


def gif(frames, path, ms=70):
    # gemeinsame Palette aus einer Auswahl Bilder (kein Farbflackern)
    probe = frames[:: max(1, len(frames) // 8)]
    W, H = frames[0].size
    mont = Image.new("RGB", (W, H * len(probe)))
    for i, f in enumerate(probe):
        mont.paste(f, (0, H * i))
    pal = mont.quantize(colors=192, method=Image.MEDIANCUT)
    ps = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    ps[0].save(path, save_all=True, append_images=ps[1:], duration=ms, loop=0, optimize=True, disposal=1)
