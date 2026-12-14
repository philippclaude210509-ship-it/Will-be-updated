"""Exportiert Skizzen-Kreaturen (kreaturen/zoneXX.py) als Klötzchen-Modelle (glTF/GLB) für Roblox und das Atelier.

- Sichtbare Klötzchen-Flächen werden je Teil zu Rechtecken zusammengefasst (wenige Dreiecke),
  das Pixel-Muster jedes Klötzchens steckt in einer Textur (1 Texel je Klötzchen-Seite).
- Jedes Gelenk der Skizze wird ein eigenes Teil mit Drehpunkt; Namen wie bei den anderen Modellen
  (Koerper, Kopf, Maul, OhrR, BeinVR, FluegelR, Schwanz2 …), Blickrichtung -Z, 1 Skizzen-Einheit = 0,5 Studs.

Aufruf:  python skizze_export.py zone09_void <ausgabe-glb-ordner> <ausgabe-json-ordner>
"""
import base64
import importlib
import io
import json
import os
import re
import struct
import sys

import numpy as np
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "kreaturen"))
from skizze import R  # noqa: E402

STUDS = 0.5  # Studs je Skizzen-Einheit

WORT = [("Head", "Kopf"), ("Jaw", "Maul"), ("Ear", "Ohr"), ("Tail", "Schwanz"), ("Wing", "Fluegel"),
        ("Arm", "Arm"), ("Hand", "Hand"), ("Horn", "Horn"), ("Stinger", "Stachel"), ("Neck", "Hals"),
        ("Goat", "Ziege"), ("Dragon", "Drache"), ("SnakeHead", "Schlangenkopf")]


def deutsch(n):
    """Leg_RF -> BeinVR usw.; Seiten R/L werden getauscht, weil das Modell an X gespiegelt wird."""
    m = re.match(r"Leg_([RL])([FB])$", n)
    if m:
        s = "L" if m.group(1) == "R" else "R"
        return "Bein" + ("V" if m.group(2) == "F" else "H") + s
    m = re.match(r"(\w+?)_([RL])(\d*)$", n)
    side = ""
    if m:
        n, side, nr = m.group(1), ("L" if m.group(2) == "R" else "R"), m.group(3)
    else:
        nr = ""
    if n == "Leg":
        n = "Bein"
    if n == "SnakeHead":
        n = "Schlangenkopf"
    else:
        for a, b in WORT:
            n = n.replace(a, b)
    return n + side + nr


def rechtecke(zellen):
    """Greedy: Menge (a,b) -> Liste (a0,a1,b0,b1) (exklusiv)."""
    zellen = set(zellen)
    out = []
    while zellen:
        a0, b0 = min(zellen, key=lambda t: (t[1], t[0]))
        a1 = a0
        while (a1 + 1, b0) in zellen:
            a1 += 1
        b1 = b0
        while all((a, b1 + 1) in zellen for a in range(a0, a1 + 1)):
            b1 += 1
        for a in range(a0, a1 + 1):
            for b in range(b0, b1 + 1):
                zellen.discard((a, b))
        out.append((a0, a1 + 1, b0, b1 + 1))
    return out


def welt(p):
    """Skizze (X rechts, -Y vorne, Z oben) -> glTF (Y oben, -Z vorne), an X gespiegelt, in Studs."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 0], p[..., 2], p[..., 1]], -1) * STUDS


def exportiere(k, glb_pfad, json_pfad):
    k.voxel()
    k.ident[1:] = False          # alle Teile beweglich: Flächen zwischen Teilen behalten
    k._faces = None
    F = k.flaechen()
    o = np.array(k.o)

    # Gelenke
    gel = {}
    for name, (pos, par) in k.pivots.items():
        j = name[:-6] if name.endswith("_Pivot") else name
        if j == "Root":
            continue
        gel[j] = (k.pivot_welt(name), par[:-6] if par.endswith("_Pivot") else None)
    root = k.pivots.get("Root", ((0, 0, 0), None))[0]
    gel["Body"] = (np.array(root, float), None)

    def gelenk(part):
        p, n = part, 0
        while p and p not in gel and n < 12:
            p = k._eltern(p)
            n += 1
        return p if p in gel else "Body"

    # Flächen sammeln: Schlüssel (Gelenk, Teil, Richtung, Ebene) -> {(a,b): farbe}
    gruppen = {}
    for d in F:
        n = d["n"]
        fixed = int(np.nonzero(n)[0][0])
        a0x, a1x = [i for i in range(3) if i != fixed]
        for cell, pi, col, st in zip(d["cells"], d["part"], d["col"], d["st"]):
            part = k.parts[pi - 1]
            plane = int(cell[fixed]) + (1 if n[fixed] > 0 else 0)
            key = (pi, tuple(n), plane)
            gruppen.setdefault(key, {})[(int(cell[a0x]), int(cell[a1x]))] = tuple(int(v) for v in k.lut[col, st + 3])

    # Rechtecke + Texturatlas (Regalpacken, 1 Texel Rand)
    rects = []
    for key, zellen in gruppen.items():
        for r in rechtecke(zellen.keys()):
            rects.append((key, r))
    rects.sort(key=lambda kr: -(kr[1][3] - kr[1][2]))
    BREITE = 512
    x = y = zeile = 0
    plaetze = []
    for key, (a0, a1, b0, b1) in rects:
        w, h = a1 - a0 + 2, b1 - b0 + 2
        if x + w > BREITE:
            x, y, zeile = 0, y + zeile, 0
        plaetze.append((x, y))
        x += w
        zeile = max(zeile, h)
    hoehe = 1
    while hoehe < y + zeile:
        hoehe *= 2
    tex = np.zeros((hoehe, BREITE, 3), np.uint8)

    teile = {}
    for (key, (a0, a1, b0, b1)), (tx, ty) in zip(rects, plaetze):
        pi, n, plane = key
        n = np.array(n)
        fixed = int(np.nonzero(n)[0][0])
        a0x, a1x = [i for i in range(3) if i != fixed]
        zellen = gruppen[key]
        for a in range(a0 - 1, a1 + 1):
            for b in range(b0 - 1, b1 + 1):
                c = zellen.get((min(max(a, a0), a1 - 1), min(max(b, b0), b1 - 1)))
                tex[ty + 1 + (b - b0), tx + 1 + (a - a0)] = c
        # Ecken in Zellkoordinaten
        ecken = []
        for (u, v) in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
            q = np.zeros(3)
            q[fixed], q[a0x], q[a1x] = plane, u, v
            ecken.append(q)
        ecken = (np.array(ecken) + o) / R
        A, bvec = k.T[pi]
        ecken = welt(ecken @ A.T + bvec)
        uv = np.array([[tx + 1, ty + 1], [tx + 1 + a1 - a0, ty + 1], [tx + 1 + a1 - a0, ty + 1 + b1 - b0],
                       [tx + 1, ty + 1 + b1 - b0]], float) / [BREITE, hoehe]
        nw = welt(A @ n)
        tri = [(0, 1, 2), (0, 2, 3)]
        if np.dot(np.cross(ecken[1] - ecken[0], ecken[2] - ecken[0]), nw) < 0:
            tri = [(0, 2, 1), (0, 3, 2)]
        j = gelenk(k.parts[pi - 1])
        t = teile.setdefault(j, dict(v=[], n=[], uv=[], i=[]))
        base = len(t["v"])
        t["v"] += list(ecken)
        t["n"] += [nw / np.linalg.norm(nw)] * 4
        t["uv"] += list(uv)
        t["i"] += [base + a for tr in tri for a in tr]

    # glTF schreiben
    namen = {j: ("Koerper" if j == "Body" else deutsch(j)) for j in gel}
    gpos = {j: welt(p) for j, (p, _) in gel.items()}
    blob = bytearray()
    views, acc, meshes, nodes = [], [], [], []

    def puffer(arr, ziel, typ, comp, minmax=False):
        nonlocal blob
        while len(blob) % 4:
            blob += b"\0"
        data = arr.tobytes()
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(data), target=ziel))
        blob += data
        a = dict(bufferView=len(views) - 1, componentType=comp, count=len(arr), type=typ)
        if minmax:
            a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        acc.append(a)
        return len(acc) - 1

    reihen = list(gel)
    idx = {j: i for i, j in enumerate(reihen)}
    dreiecke = 0
    for j in reihen:
        nd = dict(name=namen[j])
        par = gel[j][1]
        par = par if par in gel else ("Body" if j != "Body" else None)
        nd["translation"] = (gpos[j] - (gpos[par] if par else 0)).tolist()
        if j in teile:
            t = teile[j]
            v = (np.array(t["v"]) - gpos[j]).astype(np.float32)
            prim = dict(attributes=dict(POSITION=puffer(v, 34962, "VEC3", 5126, True),
                                        NORMAL=puffer(np.array(t["n"], np.float32), 34962, "VEC3", 5126),
                                        TEXCOORD_0=puffer(np.array(t["uv"], np.float32), 34962, "VEC2", 5126)),
                        indices=puffer(np.array(t["i"], np.uint32), 34963, "SCALAR", 5125), material=0)
            meshes.append(dict(name=namen[j], primitives=[prim]))
            nd["mesh"] = len(meshes) - 1
            dreiecke += len(t["i"]) // 3
        nodes.append(nd)
    for j in reihen:
        par = gel[j][1]
        par = par if par in gel else ("Body" if j != "Body" else None)
        if par:
            nodes[idx[par]].setdefault("children", []).append(idx[j])
    png = io.BytesIO()
    Image.fromarray(tex).save(png, "PNG")
    png = png.getvalue()
    while len(blob) % 4:
        blob += b"\0"
    views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(png)))
    blob += png
    name = k.name.replace(" ", "")
    js = dict(asset=dict(version="2.0", generator="Bait & Swap skizze_export"), scene=0,
              scenes=[dict(nodes=[idx["Body"]])], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views,
              buffers=[dict(byteLength=len(blob))],
              images=[dict(name=name + "_Textur", mimeType="image/png", bufferView=len(views) - 1)],
              samplers=[dict(magFilter=9728, minFilter=9728)], textures=[dict(sampler=0, source=0)],
              materials=[dict(name=name, doubleSided=True,
                              pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=0.9))])
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * (-len(jb) % 4)
    with open(glb_pfad, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(blob)))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A) + jb)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
    js["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(bytes(blob)).decode()
    with open(json_pfad, "w") as f:
        json.dump(js, f, separators=(",", ":"))
    return name, [namen[j] for j in reihen], dreiecke, tex.shape


if __name__ == "__main__":
    mod = importlib.import_module(sys.argv[1])
    for fn in mod.ALLE:
        k = fn()
        name = k.name.replace(" ", "")
        print(exportiere(k, os.path.join(sys.argv[2], name + ".glb"), os.path.join(sys.argv[3], name + ".json")))
