"""
Baut die Wiesen-Tiere, exportiert sie für Roblox Studio und rendert Vorschaubilder.

Aufruf:  python3 build.py <ausgabe-ordner> [--render] [--only WiesenSchaf]
Braucht das Blender-Python-Modul (pip install bpy).

Je Tier entsteht:
  <Name>.fbx / <Name>.glb      ein einziges MeshPart mit eingebetteter Textur (einfach reinziehen)
  <Name>_Teile.fbx             einzelne Teile (Kopf, Beine, Flügel …) zum Animieren
  <Name>_Textur.png            die Pixel-Textur
"""

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animals import ANIMALS  # noqa: E402
from voxel import FACES, pack  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0])
RENDER = "--render" in args
ONLY = args[args.index("--only") + 1] if "--only" in args else None
PX = 0.25        # 1 Pixel = 0,25 Studs
TEX_SCALE = 16   # Texel je Pixel (hält die Pixelkanten in Roblox scharf)
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_atlas(name, boxes):
    size, places = None, None
    scale = TEX_SCALE
    while True:
        try:
            size, places = pack(boxes, scale)
            if size <= 1024:
                break
        except RuntimeError:
            pass
        scale //= 2
    img = np.zeros((size, size, 3), dtype=np.uint8)
    for b in boxes:
        for f in FACES:
            if (id(b), f) not in places:
                continue
            px, py = places[(id(b), f)]
            grid = np.array(b.face_pixels(f), dtype=np.uint8)  # [v][u][rgb], v=0 unten
            dv, du = grid.shape[:2]
            tile = np.repeat(np.repeat(grid[::-1], scale, axis=0), scale, axis=1)
            tile = np.pad(tile, ((2, 2), (2, 2), (0, 0)), mode="edge")  # Rand gegen Nähte
            img[py - 2:py + dv * scale + 2, px - 2:px + du * scale + 2] = tile
    path = os.path.join(OUT, f"{name}_Textur.png")
    from PIL import Image
    Image.fromarray(img).save(path)
    return path, size, places, scale


def bounds(boxes):
    pts = [p for b in boxes for f in FACES for p in b.face_corners(f)]
    xs, ys, zs = zip(*pts)
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def make_material(name, tex_path):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(tex_path)
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    if not out.inputs["Surface"].links:
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_object(obj_name, boxes, places, size, scale, mat, offset):
    verts, faces, uvs = [], [], []
    for b in boxes:
        for f in FACES:
            if (id(b), f) not in places:
                continue
            px, py = places[(id(b), f)]
            du, dv = b.face_dims(f)
            c = b.face_corners(f)
            i = len(verts)
            verts += [((p[0] - offset[0]) * PX, (p[1] - offset[1]) * PX, (p[2] - offset[2]) * PX) for p in c]
            faces.append((i, i + 1, i + 2, i + 3))
            u0, u1 = px / size, (px + du * scale) / size
            vt, vb = 1 - py / size, 1 - (py + dv * scale) / size
            uvs += [(u0, vb), (u1, vb), (u1, vt), (u0, vt)]
    me = bpy.data.meshes.new(obj_name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        uvl.data[li].uv = uvs[loop.vertex_index]
    me.validate()
    me.materials.append(mat)
    ob = bpy.data.objects.new(obj_name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def select_only(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def export(name, boxes):
    reset()
    tex_path, size, places, scale = build_atlas(name, boxes)
    (x0, x1), (y0, y1), (z0, z1) = bounds(boxes)
    offset = ((x0 + x1) / 2, (y0 + y1) / 2, z0)  # Drehpunkt: Mitte, auf dem Boden
    mat = make_material(name, tex_path)
    dims = ((x1 - x0) * PX, (y1 - y0) * PX, (z1 - z0) * PX)

    # 1) Teile-Version
    parts = {}
    for b in boxes:
        parts.setdefault(b.part, []).append(b)
    objs = [make_object(f"{name}_{p}", bs, places, size, scale, mat, offset) for p, bs in parts.items()]
    select_only(objs)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{name}_Teile.fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True, apply_unit_scale=True,
                             object_types={"MESH"}, mesh_smooth_type="FACE")
    # 2) Ein einziges Mesh
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    one = make_object(name, boxes, places, size, scale, mat, offset)
    select_only([one])
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{name}.fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True, apply_unit_scale=True,
                             object_types={"MESH"}, mesh_smooth_type="FACE")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{name}.glb"), export_format="GLB",
                              use_selection=True)
    tris = sum(len(p.vertices) - 2 for p in one.data.polygons)
    print(f"[{name}] {tris} Dreiecke, Textur {size}px, Größe {dims[0]:.2f} x {dims[2]:.2f} x {dims[1]:.2f} Studs (B x H x L)")
    if RENDER:
        render(name, one, dims)
    return tris, dims


def render(name, ob, dims):
    import math
    from mathutils import Vector
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.device = "CPU"
    scene.render.resolution_x = scene.render.resolution_y = 420
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.93, 0.92, 0.89, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.view_settings.view_transform = "Standard"
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 2.2
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    scene.collection.objects.link(sun)
    ground = bpy.data.meshes.new("G")
    s = 50
    ground.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("Ground", ground)
    gm = bpy.data.materials.new("GM")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.93, 0.92, 0.89, 1)
    g.data.materials.append(gm)
    g.is_shadow_catcher = False
    scene.collection.objects.link(g)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(dims) * 1.45
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = Vector((0, 0, dims[2] * 0.5))
    views = {"vorne": (0, 1, 0.15), "seite": (-1, 0, 0.15), "hinten": (0, -1, 0.15), "schraeg": (-1, 1.1, 0.75)}
    paths = []
    for vn, d in views.items():
        dv = Vector(d).normalized()
        cam.location = target + dv * 30
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(OUT, "_render", f"{name}_{vn}.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    from PIL import Image
    ims = [Image.open(p) for p in paths]
    sheet = Image.new("RGB", (420 * 4, 420), (237, 235, 227))
    for i, im in enumerate(ims):
        sheet.paste(im, (420 * i, 0))
    sheet.save(os.path.join(OUT, f"{name}_Vorschau.png"))


if __name__ == "__main__":
    report = {}
    for n, fn in ANIMALS.items():
        if ONLY and n != ONLY:
            continue
        report[n] = export(n, fn())
