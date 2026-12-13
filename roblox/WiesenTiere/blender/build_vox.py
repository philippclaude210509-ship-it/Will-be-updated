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
        by.setdefault((d, p[ax]), set()).add((p[A], p[B]))
    for (d, sl), cells in by.items():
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
            out.append((d, sl, a0, a1 + 1, b0, b1 + 1))
    return out


def texel_grid(m, r):
    """Farben eines Rechtecks: Feld [j][i] mit i entlang A, j entlang B (je SUB pro Block)."""
    d, sl, a0, a1, b0, b1 = r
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
    extra = slab_quads(m)  # (ecken in Welt-Koordinaten, Farbfeld, gewünschte Normale)
    grids += [g for _, g, _ in extra]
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
    verts, faces, uvs = [], [], []
    for i, r in enumerate(rs):
        d, sl, a0, a1, b0, b1 = r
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
    for k2, (quad, g, want_n) in enumerate(extra):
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
    return verts, faces, uvs, img, len(rs) + len(extra)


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
            out.append((quad, tex(n_t, n_len), np.mean(quad, axis=0) - ctr))
        for E, sg in ((A, -1), (B, 1)):
            quad = [E - v - w, E + v - w, E + v + w, E - v + w]
            out.append((quad, tex(n_t, n_t), un * sg))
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
            out.append((quad, g, n))
    return out


def export(m):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts, faces, uvs, img, nrect = build_mesh(m)
    # Drehpunkt: Mitte unten
    v = np.array(verts)
    off = np.array([(v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2, 0])
    verts = [tuple(p) for p in (v - off)]
    tex_path = os.path.join(OUT, f"{m.name}_Textur.png")
    Image.fromarray(img).save(tex_path)
    me = bpy.data.meshes.new(m.name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        uvl.data[li].uv = uvs[loop.vertex_index]
    me.validate()
    mat = bpy.data.materials.new(m.name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.9
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(tex_path)
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(mat)
    ob = bpy.data.objects.new(m.name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{m.name}.fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True, object_types={"MESH"},
                             mesh_smooth_type="FACE")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{m.name}.glb"), export_format="GLB",
                              use_selection=True)
    dims = tuple(ob.dimensions)
    print(f"[{m.name}] {int((m.occ >= 0).sum())} Blöcke, {nrect * 2} Dreiecke, "
          f"Größe {dims[0]:.2f} x {dims[2]:.2f} x {dims[1]:.2f} Studs (B x H x L)")
    if RENDER or COMPARE:
        render(m, ob, dims)


def render(m, ob, dims):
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
    views = {"vorne": (0, 1, 0.0), "seite": (-1, 0, 0.0), "hinten": (0, -1, 0.0), "schraeg": (-1, 1.1, 0.75)}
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


if __name__ == "__main__":
    for n, fn in ANIMALS.items():
        if ONLY and n != ONLY:
            continue
        export(fn())
