"""
Frost-Leviathan: Modell-Generator für Blender (5.x)

Baut den Leviathan im Baustein-Stil (Noppen-Platten, Flossen-Kamm, Barthaare,
Eis-Geweih) und exportiert:
  - FrostLeviathan.fbx   -> in Roblox Studio mit dem 3D-Importer importieren
  - FrostLeviathan.glb   -> für die Browser-Vorschau
  - MeshLayout.luau      -> Positionen/Größen der Teile für den Roblox-Code

Aufruf:  blender -b -P build_leviathan.py -- <ausgabe-ordner>
   oder: python build_leviathan.py <ausgabe-ordner>   (mit pip-Paket "bpy")

Koordinaten in Blender: X = rechts, Y = vorne (Blickrichtung des Leviathans), Z = oben.
In Roblox wird daraus: X = rechts, Y = oben, -Z = vorne. 1 Blender-Einheit = 1 Stud.
"""

import math
import os
import sys

import bpy  # zuerst bpy, dann bmesh (nötig beim pip-Paket)
import bmesh
from mathutils import Matrix, Vector

OUT = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith(".py") else os.getcwd()
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------------------
# Materialien (Farben = Standard in Config.Colors)
# ---------------------------------------------------------------------------
PALETTE = {
    "Body": ((0.020, 0.045, 0.20), 0.0, 0.5),   # dunkles Blau
    "Plate": ((0.80, 0.88, 0.97), 0.0, 0.42),   # helles Eis-Weiß
    "Glow": ((0.08, 0.62, 1.0), 4.0, 0.3),      # Neon-Cyan
    "Eye": ((0.55, 1.0, 1.0), 9.0, 0.3),
    "Horn": ((0.35, 0.75, 1.0), 1.2, 0.08),     # Eiskristall
    "Whisker": ((0.86, 0.94, 1.0), 0.6, 0.35),
}


def make_material(name):
    color, emit, rough = PALETTE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    if name == "Horn":
        bsdf.inputs["Transmission Weight"].default_value = 0.55
        bsdf.inputs["IOR"].default_value = 1.31
    return m


MATERIALS = {n: make_material(n) for n in PALETTE}

# Jedes exportierte Teil: Name -> (bmesh, Materialname)
PARTS = {}


def target(name, mat):
    if name not in PARTS:
        PARTS[name] = (bmesh.new(), mat)
    return PARTS[name][0]


def merge(name, mat, tmp, matrix):
    bmesh.ops.transform(tmp, matrix=matrix, verts=tmp.verts)
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    target(name, mat).from_mesh(me)
    bpy.data.meshes.remove(me)


def xform(loc, rot=(0, 0, 0)):
    return Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(
        rot[1], 4, "Y"
    ) @ Matrix.Rotation(rot[0], 4, "X")


# ---------------------------------------------------------------------------
# Grundformen
# ---------------------------------------------------------------------------
def brick(name, mat, size, loc, rot=(0, 0, 0), bevel=0.12, studs=0.0, stud_gap=1.25):
    """Quader mit abgerundeten Kanten, optional mit Noppen oben (+Z)."""
    sx, sy, sz = size
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel > 0:
        b = min(bevel, min(size) * 0.3)
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=b, segments=1, affect="EDGES", profile=0.5)
    if studs > 0:
        nx = max(1, int(round(sx / stud_gap)))
        ny = max(1, int(round(sy / stud_gap)))
        h = studs * 0.45
        for i in range(nx):
            for j in range(ny):
                x = (i - (nx - 1) / 2) * (sx / nx)
                y = (j - (ny - 1) / 2) * (sy / ny)
                cyl = bmesh.ops.create_cone(
                    tmp, cap_ends=True, segments=10, radius1=studs, radius2=studs, depth=h,
                    matrix=Matrix.Translation((x, y, sz / 2 + h / 2)),
                )
    merge(name, mat, tmp, xform(loc, rot))


def prism(name, mat, pts, thickness, loc, rot=(0, 0, 0)):
    """Flaches Dreieck/Vieleck in der Y-Z-Ebene, Dicke entlang X (für Flossen)."""
    tmp = bmesh.new()
    half = thickness / 2
    left = [tmp.verts.new((-half, y, z)) for y, z in pts]
    right = [tmp.verts.new((half, y, z)) for y, z in pts]
    tmp.faces.new(left[::-1])
    tmp.faces.new(right)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        tmp.faces.new((left[i], left[j], right[j], right[i]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    merge(name, mat, tmp, xform(loc, rot))


def crystal(name, mat, p0, p1, r, sides=5, tip=0.35):
    """Kristallspitze von p0 nach p1 (sechseckiger Schaft, spitzes Ende)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    length = d.length
    tmp = bmesh.new()
    shaft = length * (1 - tip)
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=sides, radius1=r, radius2=r * 0.85, depth=shaft,
                          matrix=Matrix.Translation((0, 0, shaft / 2)))
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=sides, radius1=r * 0.85, radius2=0.0,
                          depth=length - shaft, matrix=Matrix.Translation((0, 0, shaft + (length - shaft) / 2)))
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    merge(name, mat, tmp, Matrix.Translation(p0) @ rot)


def tube(name, mat, points, r0, r1, sides=6):
    """Gebogene Röhre entlang von Punkten (für Barthaare)."""
    pts = [Vector(p) for p in points]
    # glatte Kurve (Catmull-Rom)
    smooth = []
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    for k in range(len(pts) - 1):
        a, b, c, e = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
        for s in range(8):
            t = s / 8
            smooth.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t
                                 + (3 * b - a - 3 * c + e) * t ** 3))
    smooth.append(pts[-1])
    tmp = bmesh.new()
    rings = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(smooth):
        tdir = (smooth[min(i + 1, len(smooth) - 1)] - smooth[max(i - 1, 0)]).normalized()
        side = tdir.cross(up)
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        nrm = side.cross(tdir).normalized()
        r = r0 + (r1 - r0) * i / (len(smooth) - 1)
        rings.append([tmp.verts.new(p + (side * math.cos(a) + nrm * math.sin(a)) * r)
                      for a in (2 * math.pi * j / sides for j in range(sides))])
    for i in range(len(rings) - 1):
        for j in range(sides):
            k = (j + 1) % sides
            tmp.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
    tmp.faces.new(rings[0][::-1])
    tmp.faces.new(rings[-1])
    merge(name, mat, tmp, Matrix.Identity(4))


def cone(name, mat, loc, r, h, rot=(0, 0, 0), sides=5):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=sides, radius1=r, radius2=0, depth=h,
                          matrix=Matrix.Translation((0, 0, h / 2)))
    merge(name, mat, tmp, xform(loc, rot))


# ---------------------------------------------------------------------------
# KOPF (Ursprung = Nackengelenk)
# ---------------------------------------------------------------------------
S = 0.55  # Noppen-Radius
brick("Head_Body", "Body", (6.0, 6.4, 4.6), (0, 0.6, 0.5))
brick("Head_Body", "Body", (1.2, 4.2, 3.2), (3.1, 0.6, 0.0))
brick("Head_Body", "Body", (1.2, 4.2, 3.2), (-3.1, 0.6, 0.0))
brick("Head_Body", "Body", (4.8, 1.3, 2.3), (0, 9.7, 1.05))  # Nasenspitze
brick("Head_Plate", "Plate", (6.4, 5.6, 1.0), (0, 0.4, 3.25), rot=(-0.08, 0, 0), studs=S)
brick("Head_Plate", "Plate", (4.6, 6.6, 2.0), (0, 6.1, 1.1), studs=S)  # Schnauze
brick("Head_Plate", "Plate", (3.4, 4.6, 0.9), (0, 5.6, 2.55), studs=S)
for s in (-1, 1):
    brick("Head_Plate", "Plate", (1.6, 3.4, 1.0), (s * 2.55, 2.4, 3.05), rot=(0.18, 0, s * 0.22), studs=S)  # Brauen
    brick("Head_Eye", "Eye", (0.5, 2.1, 1.05), (s * 3.05, 2.9, 2.05))
    brick("Head_Body", "Body", (0.6, 0.3, 0.4), (s * 1.3, 10.4, 1.75), bevel=0.05)  # Nüstern
    for t in range(5):
        cone("Head_Plate", "Plate", (s * 1.95, 3.4 + t * 1.25, 0.15), 0.38, 1.0, rot=(math.pi, 0, 0))
    # Mähne aus Eiskristallen
    for i, (x, y, z, ln) in enumerate([(2.6, -1.4, 2.2, 5.5), (1.4, -2.2, 3.4, 6.5)]):
        crystal("Head_Glow", "Glow", (s * x, y, z), (s * (x + 1.2), y - ln * 0.8, z + ln * 0.55), 0.42)
    # Geweih (Eiskristall, verzweigt)
    base = Vector((s * 1.7, 0.2, 3.6))
    tip = Vector((s * 4.2, -4.5, 10.5))
    crystal("Head_Horn", "Horn", base, tip, 0.55, sides=6, tip=0.25)
    mid1 = base.lerp(tip, 0.45)
    mid2 = base.lerp(tip, 0.72)
    crystal("Head_Horn", "Horn", mid1, mid1 + Vector((s * 2.6, 1.6, 2.2)), 0.36, sides=6)
    crystal("Head_Horn", "Horn", mid2, mid2 + Vector((s * 0.4, -3.2, 1.6)), 0.32, sides=6)
    crystal("Head_Horn", "Horn", mid2, mid2 + Vector((s * 2.2, 0.6, 2.4)), 0.28, sides=6)
    # Barthaare: lang, geschwungen, nach hinten
    tube("Head_Whisker", "Whisker",
         [(s * 2.3, 8.6, 1.0), (s * 5.5, 8.0, 1.6), (s * 9.5, 3.5, 3.5), (s * 12.0, -4.0, 5.0), (s * 11.0, -12.0, 3.5),
          (s * 8.0, -18.0, 1.0)], 0.32, 0.08)
brick("Head_Glow", "Glow", (3.4, 6.8, 0.4), (0, 5.2, -0.15), bevel=0.05)  # Leuchten im Maul
crystal("Head_Glow", "Glow", (0, -1.8, 3.6), (0, -7.0, 8.0), 0.5)

# Unterkiefer (geschlossen, im Kopf-Rahmen). Gelenk:
JAW_PIVOT = Vector((0, 0.4, -1.1))
brick("Jaw_Body", "Body", (4.2, 8.2, 1.6), (0, 4.8, -1.75))
brick("Jaw_Body", "Body", (3.8, 1.1, 1.7), (0, 9.0, -1.6))
brick("Jaw_Plate", "Plate", (3.5, 7.6, 0.6), (0, 4.6, -2.7))
for s in (-1, 1):
    for t in range(4):
        cone("Jaw_Plate", "Plate", (s * 1.7, 4.2 + t * 1.3, -0.95), 0.34, 0.85)
for x in (-0.9, 0, 0.9):
    crystal("Jaw_Plate", "Plate", (x, 7.5, -2.8), (x * 1.3, 6.0, -5.6 + abs(x) * 0.8), 0.3)  # Kinnbart

# ---------------------------------------------------------------------------
# KÖRPERSEGMENT (Standardgröße, der Code skaliert es pro Segment)
# ---------------------------------------------------------------------------
SEG_LEN = 4.7
brick("Seg_Body", "Body", (5.0, SEG_LEN, 4.3), (0, 0, 0))
for s in (-1, 1):
    brick("Seg_Body", "Body", (0.6, SEG_LEN * 0.8, 2.6), (s * 2.72, 0, -0.3), bevel=0.08)
    brick("Seg_Glow", "Glow", (0.14, SEG_LEN * 0.82, 0.32), (s * 2.55, 0, 1.05), bevel=0.04)
    # weiße Flossen unten an der Seite (wie ein Kamm)
    prism("Seg_Plate", "Plate", [(-1.6, 0), (1.4, 0), (-2.2, -1.9)], 0.3, (s * 2.0, 0, -1.9), rot=(0, s * -0.6, 0))
# Rückenplatte mit Noppen, nach hinten gekippt (überlappt wie Dachziegel)
brick("Seg_Plate", "Plate", (4.6, SEG_LEN + 0.3, 0.85), (0, -0.3, 2.42), rot=(-0.11, 0, 0), studs=S)
brick("Seg_Plate", "Plate", (3.2, SEG_LEN * 0.95, 0.5), (0, 0, -2.25))  # Bauch
crystal("Seg_Glow", "Glow", (0, -0.2, 2.9), (0, -1.6, 5.8), 0.5)  # Rückenkristall

# ---------------------------------------------------------------------------
# SCHWANZ (Ursprung = Ansatz, nach hinten = -Y)
# ---------------------------------------------------------------------------
brick("Tail_Body", "Body", (2.6, 3.0, 2.2), (0, -0.6, 0))
for s in (-1, 1):
    crystal("Tail_Glow", "Glow", (s * 0.6, -1.0, 0.2), (s * 6.0, -8.0, 0.8), 0.55)
    crystal("Tail_Glow", "Glow", (s * 0.4, -1.4, 0.4), (s * 3.2, -10.0, 1.2), 0.45)
    prism("Tail_Plate", "Plate", [(-1.0, 0), (-9.0, 0.2), (-6.0, 3.2)], 0.3, (s * 0.5, 0, 0.6), rot=(0, s * 1.2, 0))
crystal("Tail_Glow", "Glow", (0, -1.4, 0.8), (0, -11.0, 3.0), 0.5)

# Kalibrier-Pfeil: in Roblox 1 breit, 2 hoch, 6 lang (zeigt nach vorne)
brick("Calib", "Glow", (1.0, 6.0, 2.0), (0, 0, 0), bevel=0)

# ---------------------------------------------------------------------------
# Objekte erzeugen
# ---------------------------------------------------------------------------
coll = bpy.context.scene.collection
objects = {}
for name, (bm, mat) in PARTS.items():
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MATERIALS[mat])
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    objects[name] = ob


def to_rbx(v):
    return (v[0], v[2], -v[1])


# Layout für Roblox: Mitte und Größe jedes Teils im Roblox-Rahmen
layout = []
tri_total = 0
for name, ob in sorted(objects.items()):
    vs = [v.co for v in ob.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (mn + mx) / 2
    size = mx - mn
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    tri_total += tris
    cx, cy, cz = to_rbx(c)
    layout.append(
        f'\t{name} = {{ Offset = Vector3.new({cx:.3f}, {cy:.3f}, {cz:.3f}), '
        f'Size = Vector3.new({size.x:.3f}, {size.z:.3f}, {size.y:.3f}), Material = "{PARTS[name][1]}" }}, -- {tris} Dreiecke'
    )

jp = to_rbx(JAW_PIVOT)
with open(os.path.join(OUT, "MeshLayout.luau"), "w") as f:
    f.write("-- Automatisch erzeugt von blender/build_leviathan.py. Nicht von Hand ändern.\n")
    f.write("-- Mitte (Offset) und Größe jedes MeshParts relativ zum Kopf/Segment/Schwanz, in Studs.\n")
    f.write("return {\n")
    f.write(f"\tSegmentLength = {SEG_LEN},\n")
    f.write(f"\tJawPivot = Vector3.new({jp[0]:.3f}, {jp[1]:.3f}, {jp[2]:.3f}),\n")
    f.write("\tParts = {\n" + "\n".join("\t" + line for line in layout) + "\n\t},\n}\n")

# Export (FBX für Roblox, GLB für die Vorschau)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT, "FrostLeviathan.fbx"), use_selection=True, apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_ALL", bake_space_transform=True, object_types={"MESH"},
    mesh_smooth_type="FACE", axis_forward="-Z", axis_up="Y",
)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "FrostLeviathan.glb"), export_format="GLB",
                          use_selection=True, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "FrostLeviathan.blend"))
print(f"[Leviathan] {len(objects)} Teile, {tri_total} Dreiecke -> {OUT}")
