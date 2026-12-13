"""
Die vier Wiesen-Tiere aus Welt 1 als Block-Modelle (1 Einheit = 1 Pixel).
Vorne = +Y, oben = +Z, Mitte bei x = 0.
"""

from voxel import Box, mirror

# ---------------------------------------------------------------- Schaf
WOOL = [("#efe9da", 5), ("#f7f3e9", 2), ("#e3dbc8", 2), ("#d8cfba", 1)]
SKIN = [("#e2c19b", 5), ("#d8b189", 2), ("#ebcfab", 2)]
SNOUT = [("#e9cda9", 4), ("#dfbe96", 2), ("#f0d8b8", 1)]
HOOF = "#6e4a30"


def sheep():
    b = []
    b.append(Box("Body", "Body", (-5, -7, 4), (10, 14, 8), WOOL))
    for nm, x, y in (("LegFR", 2, 4), ("LegBR", 2, -6)):
        leg = Box(nm, nm, (x, y, 0), (2, 2, 4), SKIN, hide={"top"},
                  paint={f: [(0, 0, 2, 1, [(HOOF, 3), ("#7c5638", 1)])] for f in ("front", "back", "right", "left")})
        b += [leg, mirror(leg, name=nm[:-1] + "L")]
        b[-1].part = nm[:-1] + "L"
    # Kopf: hautfarbener Kern, Woll-Kappe, Woll-Seiten, Schnauze, Ohren
    eye = "#4a2e1c"
    b.append(Box("Face", "Head", (-3, 6, 7), (6, 5, 6), SKIN, paint={
        "front": [(0, 3, 2, 5, eye), (4, 3, 6, 5, eye), (1, 4, 2, 5, "#8b5a36"), (4, 4, 5, 5, "#8b5a36")],
    }))
    b.append(Box("Cap", "Head", (-4, 5, 13), (8, 7, 2), WOOL))
    b.append(Box("Cheeks", "Head", (-4, 5, 10), (8, 5, 3), WOOL, hide={"top", "bottom"}))
    b.append(Box("Snout", "Head", (-2, 11, 7), (4, 2, 3), SNOUT, paint={
        "front": [(1, 2, 2, 3, "#5c3b28"), (2, 2, 3, 3, "#5c3b28"), (1, 1, 3, 2, "#a8775a"), (1, 0, 3, 1, "#c99a78")],
    }))
    ear = Box("EarR", "Head", (4, 8, 11), (3, 2, 2), SKIN)
    b += [ear, mirror(ear, name="EarL")]
    b.append(Box("Tail", "Body", (-1, -9, 7), (2, 2, 4), WOOL))
    return b


# ---------------------------------------------------------------- Hase
FUR = [("#dbba8b", 5), ("#d1ad7d", 2), ("#e4c79b", 2)]
LIGHT = [("#efdcb8", 4), ("#e7d1aa", 2), ("#f4e6c8", 1)]
PINK = [("#eca6ab", 3), ("#e597a0", 1)]


def hare():
    b = []
    b.append(Box("Body", "Body", (-4, -6, 1), (8, 9, 7), FUR, paint={
        "front": [(2, 1, 6, 6, LIGHT)],
    }))
    haunch = Box("HaunchR", "Body", (4, -5, 1), (2, 6, 5), FUR)
    foot = Box("FootR", "Body", (4, -6, 0), (2, 8, 1), FUR, paint={
        "front": [(0, 0, 2, 1, LIGHT)], "top": [(0, 6, 2, 8, LIGHT)]})
    leg = Box("FrontLegR", "Body", (1, 2, 0), (2, 2, 5), FUR, paint={
        f: [(0, 0, 2, 1, LIGHT)] for f in ("front", "right", "left")})
    paw = Box("PawR", "Body", (1, 4, 0), (2, 1, 1), LIGHT)
    for p in (haunch, foot, leg, paw):
        b += [p, mirror(p, name=p.name[:-1] + "L")]
    eye, hi = "#3a2418", "#f3e9d6"
    b.append(Box("Head", "Head", (-3.5, 1, 7), (7, 6, 6), FUR, paint={
        "front": [(1, 3, 3, 5, eye), (4, 3, 6, 5, eye), (1, 4, 2, 5, hi), (4, 4, 5, 5, hi), (2, 2, 5, 3, LIGHT),
                  (3, 2, 4, 3, "#e8899a")],
    }))
    b.append(Box("Muzzle", "Head", (-4.5, 5, 6.8), (9, 3, 2.2), LIGHT, paint={
        "front": [(4, 1, 5, 2, "#eda3ad"), (4, 0, 5, 1, "#d8bd93")],
    }))
    ear = Box("EarR", "Head", (1, 2, 13), (3, 2, 7), FUR, hide={"bottom"}, paint={
        "front": [(1, 1, 2, 6, PINK)]})
    b += [ear, mirror(ear, name="EarL")]
    b.append(Box("Tail", "Body", (-1.5, -8, 3), (3, 2, 3), LIGHT))
    return b


# ---------------------------------------------------------------- Biene
YEL = [("#f3c531", 5), ("#e8b524", 2), ("#f8d34e", 2)]
DARK = [("#3b2c20", 5), ("#2f231a", 2), ("#4a382a", 2)]
WING = [("#aee6f0", 4), ("#c9f2f8", 2), ("#93d6e6", 2)]
L_BEE = 12
YELLOW_BANDS = [(2, 3), (5, 6), (8, 12)]  # gemessen ab dem Hinterende


def _bands(face):
    out = []
    for t0, t1 in YELLOW_BANDS:
        if face == "right":
            out.append((t0, 0, t1, 99, YEL))
        elif face == "left":
            out.append((L_BEE - t1, 0, L_BEE - t0, 99, YEL))
        elif face == "top":
            out.append((0, t0, 99, t1, YEL))
        elif face == "bottom":
            out.append((0, L_BEE - t1, 99, L_BEE - t0, YEL))
    return out


def bee():
    b = []
    eye, hi = "#1f1712", "#ffffff"
    b.append(Box("Body", "Body", (-5, -6, 2), (10, L_BEE, 10), DARK, paint={
        "front": [(0, 0, 10, 10, YEL), (1, 2, 3, 5, eye), (7, 2, 9, 5, eye), (2, 3, 3, 4, hi), (7, 3, 8, 4, hi)],
        "right": _bands("right"), "left": _bands("left"), "top": _bands("top"), "bottom": _bands("bottom"),
    }))
    stalk = Box("AntennaR1", "Head", (2, 5, 12), (1, 1, 2), DARK)
    tip = Box("AntennaR2", "Head", (2, 6, 13), (1, 2, 1), DARK)
    for p in (stalk, tip):
        b += [p, mirror(p, name=p.name.replace("R", "L"))]
    for i, y in enumerate((-4, -1, 2)):
        leg = Box(f"Leg{i}R", "Body", (2, y, 0), (1, 1, 2), DARK, hide={"top"})
        b += [leg, mirror(leg, name=f"Leg{i}L")]
    b.append(Box("Stinger", "Body", (-0.5, -8, 6), (1, 2, 1), DARK))
    wing = Box("WingR", "WingR", (1, -3, 12), (7, 5, 1), WING, rot=("y", -32, (1, 0, 12)), paint={
        "top": [(5, 0, 7, 5, [("#d6f6fa", 2), ("#c0eef5", 1)])], "bottom": [(5, 0, 7, 5, [("#d6f6fa", 2)])]})
    b += [wing, mirror(wing, name="WingL")]
    b[-1].part = "WingL"
    return b


# ---------------------------------------------------------------- Frosch
GREEN = [("#6fc54b", 5), ("#62b83f", 2), ("#7dd259", 2), ("#58ad38", 1)]
GDARK = [("#5aae3c", 3), ("#4f9f33", 2)]
BELLY = [("#b9e491", 4), ("#aada80", 2), ("#c6ec9f", 1)]


def frog():
    b = []
    b.append(Box("Torso", "Body", (-5, -4, 1), (10, 7, 7), GREEN, hide={"bottom"}))
    b.append(Box("Rear", "Body", (-4, -7, 1), (8, 3, 5), GREEN))
    b.append(Box("Head", "Head", (-6, 1, 3), (12, 5, 6), GREEN, paint={
        "front": [(2, 0, 10, 2, BELLY), (1, 2, 11, 3, "#3d8a2a"), (2, 3, 10, 4, [("#86d662", 1)]),
                  (1, 3, 2, 4, "#e9a99e"), (10, 3, 11, 4, "#e9a99e")],
    }))
    b.append(Box("Belly", "Body", (-3, 2, 1), (6, 3, 2), BELLY, hide={"bottom"}))
    eyeb = Box("EyeR", "Head", (2, 2, 9), (4, 4, 3), GREEN, paint={
        "front": [(0, 0, 3, 2, "#e6b51f"), (1, 0, 2, 2, "#3a2810")],
        "right": [(3, 0, 4, 2, "#e6b51f")],
    })
    b += [eyeb, mirror(eyeb, name="EyeL")]
    # mirror() spiegelt die Bemalung – Pupille bleibt dadurch zur Mitte hin
    leg = Box("ArmR", "Body", (3.5, 3, 0), (2, 2, 4), GREEN)
    toes = [Box(f"ToeR{i}", "Body", p, (1, 1, 1), GDARK)
            for i, p in enumerate(((3, 5, 0), (5, 5, 0), (6, 3, 0)))]
    thigh = Box("ThighR", "Body", (5, -6, 1), (3, 6, 4), GREEN)
    hfoot = Box("HindFootR", "Body", (5, -2, 0), (3, 4, 1), GREEN)
    htoes = [Box(f"HToeR{i}", "Body", p, (1, 1, 1), GDARK)
             for i, p in enumerate(((5, 2, 0), (7, 2, 0), (8, 0, 0)))]
    for p in [leg, thigh, hfoot] + toes + htoes:
        b += [p, mirror(p, name=p.name.replace("R", "L", 1))]
    return b


ANIMALS = {
    "WiesenSchaf": sheep,
    "WiesenHase": hare,
    "WiesenBiene": bee,
    "WiesenFrosch": frog,
}
