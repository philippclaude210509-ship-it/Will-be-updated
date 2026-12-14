"""
Baut die Voxel-Tiere (voxdefs.py), exportiert sie für Roblox Studio und rendert Vergleichsbilder.

Aufruf:  python3 build_vox.py <ausgabe-ordner> [--render] [--compare] [--only WiesenSchaf]
"""

import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxdefs import ANIMALS  # noqa: E402
from voxdefs2 import ANIMALS2  # noqa: E402

ANIMALS.update(ANIMALS2)
from voxmodel import DIRS, SUB  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0])
RENDER = "--render" in args
COMPARE = "--compare" in args
ONLY = args[args.index("--only") + 1] if "--only" in args else None
PX = 0.25  # 1 Block = 0,25 Studs
os.makedirs(OUT, exist_ok=True)

# Ebene je Richtung: (A-Achse, B-Achse) in Index-Koordinaten (0=c, 1=f, 2=z)
PLANE = {"front": (0, 2), "back": (0, 2), "cpos": (1, 2), "cneg": (1, 2), "top": (0, 1), "bottom": (0, 1)}


def rects(m):
    """Greedy-Rechtecke für alle sichtbaren Seiten."""
    faces = m.faces()
    out = []
    by = {}
    for d, c, f, z in faces:
        ax = DIRS[d][0]
        p = (c, f, z)
        A, B = PLANE[d]
        by.setdefault((d, p[ax], int(m.plab[c, f, z])), set()).add((p[A], p[B]))
    for (d, sl, pi), cells in by.items():
        cells = set(cells)
        while cells:
            a0, b0 = min(cells, key=lambda t: (t[1], t[0]))
            a1 = a0
            while (a1 + 1, b0) in cells:
                a1 += 1
            b1 = b0
            while all((a, b1 + 1) in cells for a in range(a0, a1 + 1)):
                b1 += 1
            for a in range(a0, a1 + 1):
                for b in range(b0, b1 + 1):
                    cells.discard((a, b))
            out.append((d, sl, a0, a1 + 1, b0, b1 + 1, pi))
    return out


def texel_grid(m, r):
    """Farben eines Rechtecks: Feld [j][i] mit i entlang A, j entlang B (je SUB pro Block)."""
    d, sl, a0, a1, b0, b1 = r[:6]
    ax = DIRS[d][0]
    A, B = PLANE[d]
    g = np.zeros(((b1 - b0) * SUB, (a1 - a0) * SUB, 3))
    for a in range(a0, a1):
        for b in range(b0, b1):
            p = [0, 0, 0]
            p[ax], p[A], p[B] = sl, a, b
            fc = m.face_colors(p[0], p[1], p[2], d)  # [dv][du]
            for si in range(SUB):
                for sj in range(SUB):
                    if d in ("front", "cpos", "cneg"):
                        du, dv = si, sj
                    elif d == "back":
                        du, dv = SUB - 1 - si, sj
                    else:  # top/bottom: du entlang f (= B)
                        du, dv = sj, si
                    g[(b - b0) * SUB + sj, (a - a0) * SUB + si] = fc[dv, du]
    return g


def to_world(m, p):
    c, f, z = p
    return ((m.W / 2 - c) * PX, (m.D / 2 - f) * PX, z * PX)


def build_mesh(m):
    rs = rects(m)
    grids = [texel_grid(m, r) for r in rs]
    extra = slab_quads(m)  # (ecken in Welt-Koordinaten, Farbfeld, gewünschte Normale, Teil)
    grids += [g for _, g, _, _ in extra]
    # Atlas packen
    for T in (8, 6, 4, 3, 2):
        pad = 2
        items = sorted(range(len(grids)), key=lambda i: -grids[i].shape[0])
        size = 1024
        x = y = shelf = 0
        place, ok = {}, True
        for i in items:
            h, w = grids[i].shape[0] * T + 2 * pad, grids[i].shape[1] * T + 2 * pad
            if x + w > size:
                x, y, shelf = 0, y + shelf, 0
            if y + h > size:
                ok = False
                break
            place[i] = (x + pad, y + pad)
            x += w
            shelf = max(shelf, h)
        if ok:
            break
    img = np.full((size, size, 3), 200, dtype=np.uint8)
    for i, g in enumerate(grids):
        px, py = place[i]
        tile = np.repeat(np.repeat(np.clip(g, 0, 255).astype(np.uint8), T, 0), T, 1)
        tile = np.pad(tile, ((2, 2), (2, 2), (0, 0)), mode="edge")
        img[py - 2:py - 2 + tile.shape[0], px - 2:px - 2 + tile.shape[1]] = tile
    verts, faces, uvs, fpart = [], [], [], []
    for i, r in enumerate(rs):
        d, sl, a0, a1, b0, b1, pi = r
        fpart.append(m.parts[pi])
        ax, sg = DIRS[d]
        A, B = PLANE[d]
        plane = sl + (1 if sg > 0 else 0)
        px, py = place[i]
        corners = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
        quad, uv = [], []
        for a, b in corners:
            p = [0, 0, 0]
            p[ax], p[A], p[B] = plane, a, b
            quad.append(to_world(m, p))
            uv.append(((px + (a - a0) * SUB * T) / size, 1 - (py + (b - b0) * SUB * T) / size))
        # Normale prüfen und ggf. umdrehen
        v0, v1, v2 = (np.array(q) for q in quad[:3])
        n = np.cross(v1 - v0, v2 - v1)
        want = {"front": (1, 1), "back": (1, -1), "cpos": (0, -1), "cneg": (0, 1), "top": (2, 1), "bottom": (2, -1)}[d]
        if np.sign(n[want[0]]) != want[1]:
            quad, uv = quad[::-1], uv[::-1]
        k = len(verts)
        verts += quad
        uvs += uv
        faces.append((k, k + 1, k + 2, k + 3))
    for k2, (quad, g, want_n, pname) in enumerate(extra):
        fpart.append(pname)
        px, py = place[len(rs) + k2]
        h, w = g.shape[:2]
        uv = [(px / size, 1 - py / size), ((px + w * T) / size, 1 - py / size),
              ((px + w * T) / size, 1 - (py + h * T) / size), (px / size, 1 - (py + h * T) / size)]
        v0, v1, v2 = (np.array(q) for q in quad[:3])
        if np.dot(np.cross(v1 - v0, v2 - v1), want_n) < 0:
            quad, uv = quad[::-1], uv[::-1]
        k = len(verts)
        verts += list(quad)
        uvs += uv
        faces.append((k, k + 1, k + 2, k + 3))
    return verts, faces, uvs, img, len(rs) + len(extra), fpart


def beam_quads(m):
    out = []
    for bm in m.beams:
        A = np.array(to_world(m, bm["a"]))
        B = np.array(to_world(m, bm["b"]))
        u = B - A
        L = np.linalg.norm(u)
        un = u / L
        ref = np.array([0, 1.0, 0]) if abs(un[1]) < 0.9 else np.array([1.0, 0, 0])
        v = np.cross(un, ref)
        v = v / np.linalg.norm(v) * bm["thick"] * PX / 2
        w = np.cross(un, v)
        w = w / np.linalg.norm(w) * bm["thick"] * PX / 2
        n_len = max(1, round(L / PX * SUB))
        n_t = max(1, round(bm["thick"] * SUB))

        def tex(h, wd):
            return np.array([[m.pal_color_from(bm["pal"]) for _ in range(wd)] for _ in range(h)])
        ctr = (A + B) / 2
        sides = [(v, w), (w, -v), (-v, -w), (-w, v)]
        for p, q in sides:
            quad = [A + p - q, B + p - q, B + p + q, A + p + q]
            out.append((quad, tex(n_t, n_len), np.mean(quad, axis=0) - ctr, bm["part"]))
        for E, sg in ((A, -1), (B, 1)):
            quad = [E - v - w, E + v - w, E + v + w, E - v + w]
            out.append((quad, tex(n_t, n_t), un * sg, bm["part"]))
    return out


def slab_quads(m):
    out = beam_quads(m)
    for sl in m.slabs:
        (c0, c1), (f0, f1), z0, t = sl["c"], sl["f"], sl["z0"], sl["thick"]
        pc, ang = sl["pivot_c"], math.radians(sl["angle"])
        sgn = 1 if (c0 + c1) / 2 < pc else -1  # Ende weg vom Drehpunkt geht nach oben

        def P(c, f, z):
            dc, dz = c - pc, z - z0
            a = ang * sgn
            # Drehung in der (c, z)-Ebene: positives sgn*angle hebt Punkte mit kleinerem c
            rc = dc * math.cos(a) + dz * math.sin(a)
            rz = -dc * math.sin(a) + dz * math.cos(a)
            return to_world(m, (pc + rc, f, z0 + rz))

        w, h = round((c1 - c0) * SUB), round((f1 - f0) * SUB)
        top = sl["tex"](w, h)
        edge = np.zeros((SUB, max(w, h), 3)) + np.array([120, 184, 200])
        ctr = np.mean([P(c, f, z) for c in (c0, c1) for f in (f0, f1) for z in (z0, z0 + t)], axis=0)
        faces = [
            ([P(c0, f0, z0 + t), P(c1, f0, z0 + t), P(c1, f1, z0 + t), P(c0, f1, z0 + t)], top),
            ([P(c0, f0, z0), P(c1, f0, z0), P(c1, f1, z0), P(c0, f1, z0)], top),
            ([P(c0, f0, z0), P(c1, f0, z0), P(c1, f0, z0 + t), P(c0, f0, z0 + t)], edge[:, :w]),
            ([P(c0, f1, z0), P(c1, f1, z0), P(c1, f1, z0 + t), P(c0, f1, z0 + t)], edge[:, :w]),
            ([P(c0, f0, z0), P(c0, f1, z0), P(c0, f1, z0 + t), P(c0, f0, z0 + t)], edge[:, :h]),
            ([P(c1, f0, z0), P(c1, f1, z0), P(c1, f1, z0 + t), P(c1, f0, z0 + t)], edge[:, :h]),
        ]
        for quad, g in faces:
            n = np.mean(quad, axis=0) - ctr
            out.append((quad, g, n, sl["part"]))
    return out


def make_objects(m, verts, faces, uvs, fpart, tex_path, names, off, pivots):
    """Ein Blender-Objekt je Teil, Ursprung im Gelenkpunkt."""
    mat = bpy.data.materials.new(m.name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(tex_path)
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    obs = {}
    for name in names:
        fi = [i for i, p in enumerate(fpart) if p == name]
        if not fi:
            continue
        piv = np.array(pivots[name])
        vl, fl, ul = [], [], []
        for i in fi:
            k = len(vl)
            for vi in faces[i]:
                vl.append(tuple(np.array(verts[vi]) - off - piv))
                ul.append(uvs[vi])
            fl.append(tuple(range(k, k + len(faces[i]))))
        me = bpy.data.meshes.new(name)
        me.from_pydata(vl, [], fl)
        uvl = me.uv_layers.new(name="UVMap")
        for li, loop in enumerate(me.loops):
            uvl.data[li].uv = ul[loop.vertex_index]
        me.validate()
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        ob.location = tuple(piv)
        bpy.context.scene.collection.objects.link(ob)
        obs[name] = ob
    return obs


def export_sel(obs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=path + ".fbx", use_selection=True,
                             path_mode="COPY", embed_textures=True, object_types={"MESH"},
                             mesh_smooth_type="FACE")
    bpy.ops.export_scene.gltf(filepath=path + ".glb", export_format="GLB", use_selection=True)


def rb(p):
    """Blender (x, y, z) -> Roblox (x, y, z): vorne ist -Z, oben ist +Y."""
    return [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]


def export(m):
    global PX
    PX = getattr(m, "px", 0.25)  # Blockgröße in Studs (neue Tiere: je Tier passend zur Größe)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts, faces, uvs, img, nrect, fpart = build_mesh(m)
    v = np.array(verts)
    animal = [n for n in m.parts if n not in m.deco]
    av = np.array([verts[vi] for i, p in enumerate(fpart) if p in animal for vi in faces[i]])
    # Drehpunkt des Tiers: Mitte unten (ohne Ast/Sockel)
    off = np.array([(av[:, 0].min() + av[:, 0].max()) / 2, (av[:, 1].min() + av[:, 1].max()) / 2, av[:, 2].min()])
    tex_path = os.path.join(OUT, f"{m.name}_Textur.png")
    Image.fromarray(img).save(tex_path)
    # Mitte und Größe je Teil, Gelenkpunkte
    info, pivots = {}, {}
    for name in m.parts:
        pv = np.array([verts[vi] for i, p in enumerate(fpart) if p == name for vi in faces[i]])
        if not len(pv):
            continue
        lo, hi = pv.min(0) - off, pv.max(0) - off
        j = m.joints.get(name)
        piv = (np.array(to_world(m, j["pivot"])) - off) if j else (lo + hi) / 2
        pivots[name] = piv
        info[name] = dict(lo=lo, hi=hi, joint=j)
    names = [n for n in m.parts if n in info]
    obs = make_objects(m, verts, faces, uvs, fpart, tex_path, names, off, pivots)
    tier = [obs[n] for n in names if n not in m.deco]
    export_sel(tier, os.path.join(OUT, m.name))
    deco = [obs[n] for n in names if n in m.deco]
    if deco:
        export_sel(deco, os.path.join(OUT, f"{m.name}_{'_'.join(n for n in names if n in m.deco)}"))
    # Gelenk-Tabelle für Roblox (Studs, Roblox-Achsen, Ursprung = Mitte unten des Tiers)
    rig = dict(name=m.name, typ=getattr(m, "typ", "vierbeiner"), teile=[])
    rig["fliegt"] = bool(getattr(m, "kann_fliegen", rig["typ"] in ("vogel", "insekt")))
    for n in names:
        if n in m.deco:
            continue
        lo, hi, j = info[n]["lo"], info[n]["hi"], info[n]["joint"]
        c, s = (lo + hi) / 2, hi - lo
        rig["teile"].append(dict(name=n, eltern=(j["parent"] if j else ("Wurzel" if n == "Koerper" else "Koerper")),
                                 gelenk=rb(pivots[n]), mitte=rb(c), groesse=[round(float(s[0]), 4), round(float(s[2]), 4), round(float(s[1]), 4)],
                                 phase=(j["phase"] if j else 0.0)))
    import json
    os.makedirs(os.path.join(OUT, "_rig"), exist_ok=True)
    with open(os.path.join(OUT, "_rig", m.name + ".json"), "w") as fh:
        json.dump(rig, fh, indent=1)
    allv = np.concatenate([np.array(o.bound_box) + np.array(o.location) for o in tier])
    dims = tuple(allv.max(0) - allv.min(0))
    print(f"[{m.name}] {int((m.occ >= 0).sum())} Blöcke, {nrect * 2} Dreiecke, {len(tier)} Teile "
          f"({', '.join(o.name for o in tier)}), Größe {dims[0]:.2f} x {dims[2]:.2f} x {dims[1]:.2f} Studs (B x H x L)")
    for o in deco:
        o.hide_render = True
    if RENDER or COMPARE:
        render(m, tier, dims, rig)


def render(m, tier, dims, rig):
    from mathutils import Vector
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.device = "CPU"
    scene.render.resolution_x = scene.render.resolution_y = 480
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("W")
    scene.world = world
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.86, 0.85, 0.82, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 1.4
    sun.rotation_euler = (math.radians(35), math.radians(8), math.radians(-25))
    scene.collection.objects.link(sun)
    gme = bpy.data.meshes.new("G")
    s = 50
    gme.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("Ground", gme)
    gm = bpy.data.materials.new("GM")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.93, 0.92, 0.89, 1)
    g.data.materials.append(gm)
    scene.collection.objects.link(g)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(dims) * 1.25
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = Vector((0, 0, dims[2] * 0.5))
    q_dir = (-1, 1.1, 0.75)
    qv = getattr(m, "qv", None)
    if qv is not None:  # gleicher Blickwinkel wie die Schrägansicht der Vorlage
        q_dir = (-math.sin(qv.th) * math.cos(qv.ph), math.cos(qv.th) * math.cos(qv.ph), math.sin(qv.ph) + 0.02)
    views = {"vorne": (0, 1, 0.0), "seite": (-1, 0, 0.0), "hinten": (0, -1, 0.0), "schraeg": q_dir}
    paths = []
    for vn, d in views.items():
        dv = Vector(d).normalized()
        cam.location = target + dv * 30
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(OUT, "_render", f"{m.name}_{vn}.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    ims = [Image.open(p).convert("RGB") for p in paths]
    sheet = Image.new("RGB", (480 * 4, 480), (237, 235, 227))
    for i, im in enumerate(ims):
        sheet.paste(im, (480 * i, 0))
    if COMPARE and getattr(m, "ref_crops", None):
        refs = [Image.open(m.ref_img).crop(b).convert("RGB") for b in m.ref_crops]
        row = Image.new("RGB", (480 * 4, 480), (237, 235, 227))
        for i, r in enumerate(refs):
            r.thumbnail((470, 470))
            row.paste(r, (480 * i + (480 - r.width) // 2, (480 - r.height) // 2))
        both = Image.new("RGB", (480 * 4, 960), (255, 255, 255))
        both.paste(row, (0, 0))
        both.paste(sheet, (0, 480))
        both.save(os.path.join(OUT, f"{m.name}_Vergleich.png"))
    sheet.save(os.path.join(OUT, f"{m.name}_Vorschau.png"))
    # Bewegungstest: Teile an ihren Gelenken drehen (wie das Roblox-Script)
    obs = {o.name: o for o in tier}
    for t in rig["teile"]:
        o, par = obs[t["name"]], obs.get(t["eltern"])
        if par is not None:
            mw = o.matrix_world.copy()
            o.parent = par
            o.matrix_parent_inverse = par.matrix_world.inverted()
            o.matrix_world = mw
    dv = Vector(q_dir).normalized()
    cam.location = target + dv * 30
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = max(dims) * 1.45
    shots = []
    for pose in ("Laufen", "Schnuppern", "Fliegen"):
        for t in rig["teile"]:
            rx, ry, rz = pose_angles(rig["typ"], t, pose)
            obs[t["name"]].rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        lift = 0.0
        if pose == "Fliegen" and (rig["fliegt"] or rig["typ"] == "fisch"):
            lift = dims[2] * 0.15
        root = [obs[t["name"]] for t in rig["teile"] if t["eltern"] == "Wurzel"]
        for o in root:
            o.location.z += lift
        p = os.path.join(OUT, "_render", f"{m.name}_pose_{pose}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        for o in root:
            o.location.z -= lift
        shots.append(p)
    for t in rig["teile"]:
        obs[t["name"]].rotation_euler = (0, 0, 0)
    ims = [Image.open(p).convert("RGB") for p in shots]
    sheet = Image.new("RGB", (480 * 3, 480), (237, 235, 227))
    for i, im in enumerate(ims):
        sheet.paste(im, (480 * i, 0))
    sheet.save(os.path.join(OUT, f"{m.name}_Bewegung.png"))


def pose_angles(typ, t, pose, ph=0.25):
    """Beispiel-Haltung je Teil (Grad, Blender-Achsen) - entspricht TierAnimation.client.lua."""
    n, x = t["name"], t["gelenk"][0]
    side = 1 if x > 0 else -1  # +1 = rechte Körperseite des Tiers
    s = math.sin(2 * math.pi * (ph + t["phase"]))
    if n.startswith("Bein"):
        if typ == "achtbeiner":
            return (0, side * 10 * s, 20 * s) if pose == "Laufen" else (0, 0, 0)
        if pose == "Laufen":
            return (28 * s, 0, 0)
        if pose == "Fliegen" and typ in ("vogel", "insekt"):
            return (-45, 0, 0)
        if pose == "Fliegen":
            return (25 if "V" in n else -25, 0, 0)
        return (0, 0, 0)
    if n.startswith("Fluegel"):
        a = {"Laufen": 15, "Schnuppern": 0, "Fliegen": 85}[pose]
        return (0, -side * a, 0)
    if n.startswith("Arm"):
        return {"Laufen": (-25 * s, 0, 0), "Schnuppern": (-20, 0, 0), "Fliegen": (0, -side * 25, 0)}[pose]
    if n.startswith("Flosse") or n.startswith("Bauchflosse"):
        return (0, -side * {"Laufen": 20, "Schnuppern": 5, "Fliegen": 30}[pose], 0)
    if n.startswith("Ruessel"):
        return {"Laufen": (8, 0, 0), "Schnuppern": (-25, 0, 0), "Fliegen": (15, 0, 0)}[pose]
    if n == "Schluessel":
        return (0, {"Laufen": 45, "Schnuppern": 0, "Fliegen": 90}[pose], 0)
    if typ in ("schlange", "fisch") and (n.startswith("Schwanz") or n == "Hals"):
        k = int(n[-1]) if n[-1].isdigit() else 1
        return {"Laufen": (0, 0, 18 * math.sin(k * 1.3)), "Schnuppern": (-15 if n == "Hals" else 0, 0, 0),
                "Fliegen": (0, 0, -18 * math.sin(k * 1.3))}[pose]
    if n == "Hals":
        return {"Laufen": (4, 0, 0), "Schnuppern": (-35, 0, 0), "Fliegen": (-20, 0, 0)}[pose]
    if n == "Kopf" and typ in ("insekt", "achtbeiner"):
        return (-10, 0, 0) if pose == "Schnuppern" else (0, 0, 0)
    if n == "Kopf":
        return {"Laufen": (6, 0, 0), "Schnuppern": (-28, 0, 12), "Fliegen": (10, 0, 0)}[pose]
    if n in ("Maul", "Schnabel"):
        return (-18, 0, 0) if pose != "Fliegen" else (0, 0, 0)
    if n.startswith("Schwanz") and (typ == "achtbeiner" or n[-1].isdigit()):
        return {"Laufen": (0, 0, 5), "Schnuppern": (-4, 0, 0), "Fliegen": (0, 0, 0)}[pose]
    if n.startswith("Schwanz"):
        if pose == "Laufen":
            return (0, 0, 20)
        if pose == "Fliegen" and typ == "vogel":
            return (-12, 0, 0)
        return (8, 0, 12)
    if n.startswith("Ohr"):
        return (0, side * 15, 0) if pose == "Schnuppern" else (-10, 0, 0)
    if n.startswith("Schere"):
        return (0, 0, side * 18) if pose != "Fliegen" else (0, 0, -side * 10)
    if n.startswith("Fuehler") or n.startswith("Auge"):
        return (15, 0, side * 10) if pose == "Schnuppern" else (-10, 0, 0)
    if n == "Koerper":
        return (-8, 0, 0) if pose == "Schnuppern" else (0, 0, 0)
    return (0, 0, 0)


if __name__ == "__main__":
    for n, fn in ANIMALS.items():
        if ONLY and n != ONLY:
            continue
        export(fn())
