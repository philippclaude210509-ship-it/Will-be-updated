"""
Frost-Leviathan: Showcase-Render (Cycles)

Lädt FrostLeviathan.blend (aus build_leviathan.py), stellt den Leviathan in einer
Pose auf, wie er durch die Eisscholle bricht, und rendert ein Hochformat-Bild
oder (mit --anim) ein kurzes Video.

Aufruf: python render_showcase.py <export-ordner> <ausgabe.png|ordner> [--anim] [--samples N] [--res 540]
"""

import math
import random
import sys

import bpy  # noqa: I001
import bmesh
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
EXPORT, OUTPUT = args[0], args[1]
ANIM = "--anim" in args
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 48
RES = int(args[args.index("--res") + 1]) if "--res" in args else 540
FRAMES = int(args[args.index("--frames") + 1]) if "--frames" in args else 96

bpy.ops.wm.open_mainfile(filepath=f"{EXPORT}/FrostLeviathan.blend")
scene = bpy.context.scene
coll = scene.collection
src = {ob.name: ob for ob in bpy.data.objects}
for ob in src.values():
    ob.hide_render = True
    ob.hide_viewport = True
MAT = {m.name: m for m in bpy.data.materials}
random.seed(7)


def mat(name, color, emit=0.0, rough=0.5, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


ICE = mat("Ice", (0.62, 0.82, 0.97), rough=0.18, transmission=0.35)
ICE_DARK = mat("IceDark", (0.35, 0.58, 0.85), rough=0.25)
WATER = mat("Water", (0.01, 0.06, 0.18), rough=0.05)
SPLASH = mat("Splash", (0.88, 0.96, 1.0), emit=0.4, rough=0.3)
CRYSTAL = MAT["Glow"]
GOLD = mat("Gold", (1.0, 0.75, 0.2), emit=6.0)


def box(name, size, loc, material, rot=(0, 0, 0), studs=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(0.12, min(size) * 0.25), segments=1, affect="EDGES")
    if studs:
        nx, ny = max(1, round(size[0] / 1.25)), max(1, round(size[1] / 1.25))
        for i in range(nx):
            for j in range(ny):
                bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=studs, radius2=studs, depth=studs * 0.45,
                                      matrix=Matrix.Translation(((i - (nx - 1) / 2) * size[0] / nx,
                                                                 (j - (ny - 1) / 2) * size[1] / ny,
                                                                 size[2] / 2 + studs * 0.22)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    coll.objects.link(ob)
    return ob


def crystal_obj(loc, h, r, material, tilt=(0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.8, depth=h * 0.7,
                          matrix=Matrix.Translation((0, 0, h * 0.35)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r * 0.8, radius2=0, depth=h * 0.3,
                          matrix=Matrix.Translation((0, 0, h * 0.85)))
    me = bpy.data.meshes.new("Crystal")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new("Crystal", me)
    ob.location = loc
    ob.rotation_euler = (tilt[0], tilt[1], random.random() * 6)
    coll.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# Leviathan-Pose: Bahn aus dem Eisloch heraus, Bogen, Kopf oben zur Kamera
# ---------------------------------------------------------------------------
def catmull(pts, steps=40):
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for k in range(len(pts) - 1):
        a, b, c, d = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(pts[-1])
    return out


def build_frames(points):
    dist = [0.0]
    for i in range(1, len(points)):
        dist.append(dist[-1] + (points[i] - points[i - 1]).length)
    frames = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(points):
        fwd = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        up = (up - fwd * up.dot(fwd))
        if up.length < 1e-3:
            up = Vector((1, 0, 0)) - fwd * fwd.x
        up.normalize()
        frames.append((p, fwd, up.copy()))
    return dist, frames


def sample(dist, frames, d):
    if d <= 0:
        p, f, u = frames[0]
        return p + f * d, f, u
    if d >= dist[-1]:
        p, f, u = frames[-1]
        return p + f * (d - dist[-1]), f, u
    lo, hi = 0, len(dist) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if dist[m] <= d:
            lo = m
        else:
            hi = m
    a = (d - dist[lo]) / max(1e-6, dist[hi] - dist[lo])
    p = frames[lo][0].lerp(frames[hi][0], a)
    f = frames[lo][1].lerp(frames[hi][1], a).normalized()
    u = frames[lo][2].lerp(frames[hi][2], a).normalized()
    return p, f, u


def matrix_from(p, fwd, up, scale):
    right = fwd.cross(up).normalized()
    up = right.cross(fwd).normalized()
    m = Matrix((right, fwd, up)).transposed().to_4x4()
    m.translation = p
    return m @ Matrix.Diagonal((*scale, 1))


SEGMENTS, SPACING = 44, 4.2


def offsets():
    out, d = [], 4.5
    for i in range(SEGMENTS):
        u = i / (SEGMENTS - 1)
        out.append((d, u))
        d += SPACING * (1 - 0.55 * u ** 1.5)
    return out


def instance(name, matrix):
    ob = bpy.data.objects.new(name, src[name].data)
    ob.matrix_world = matrix
    coll.objects.link(ob)
    return ob


# Bahn: Schwanz kommt aus dem Loch (bei 0,0), Körper steigt im Bogen auf, Kopf vorne oben
CTRL = [Vector(p) for p in [(-4, 20, -34), (-2, 8, -14), (0, 0, 2), (2, -4, 20), (9, -6, 34), (21, -6, 42),
                             (33, -6, 40), (41, -7, 31)]]
PATH_PTS = catmull(CTRL)
DIST, FRAMES_ = build_frames(PATH_PTS)

body_objs = []


def place_leviathan(head_d, t):
    for ob in body_objs:
        coll.objects.unlink(ob)
        bpy.data.objects.remove(ob)
    body_objs.clear()
    p, f, u = sample(DIST, FRAMES_, head_d)
    hm = matrix_from(p, f, u, (1, 1, 1))
    for n in ("Head_Body", "Head_Plate", "Head_Glow", "Head_Eye", "Head_Horn", "Head_Whisker"):
        body_objs.append(instance(n, hm))
    jaw = Matrix.Translation((0, 0.4, -1.1)) @ Matrix.Rotation(-0.55 - 0.08 * math.sin(t * 9), 4, "X") \
        @ Matrix.Translation((0, -0.4, 1.1))
    for n in ("Jaw_Body", "Jaw_Plate"):
        body_objs.append(instance(n, hm @ jaw))
    for i, (d, u) in enumerate(offsets()):
        k = (1 - 0.62 * u ** 1.3) * (0.9 + u if u < 0.12 else 1)
        ln = (1 - 0.55 * u ** 1.5) * 1.12 * SPACING / 4.7
        p, f, up = sample(DIST, FRAMES_, head_d - d)
        sway = math.sin(t * 2.3 - i * 0.42) * 1.2 * k
        right = f.cross(up).normalized()
        m = matrix_from(p + right * sway, f, up, (k, ln, k))
        for n in ("Seg_Body", "Seg_Plate", "Seg_Glow"):
            body_objs.append(instance(n, m))
        if i == SEGMENTS - 1:
            body_objs.append(instance("Tail_Body", m))
            body_objs.append(instance("Tail_Glow", m))
            body_objs.append(instance("Tail_Plate", m))


# ---------------------------------------------------------------------------
# Umgebung: Eisscholle aus Platten, Loch, Fontäne, Kristalle, schwebende Eisblöcke
# ---------------------------------------------------------------------------
for gx in range(-7, 8):
    for gy in range(-7, 8):
        cx, cy = gx * 9 + random.uniform(-0.6, 0.6), gy * 9 + random.uniform(-0.6, 0.6)
        if math.hypot(cx, cy) < 13 or math.hypot(cx, cy) > 70:
            continue
        box("Floe", (8.6, 8.6, 1.6 + random.random() * 0.6), (cx, cy, -0.8 + random.uniform(-0.25, 0.25)),
            ICE if random.random() < 0.75 else ICE_DARK, rot=(random.uniform(-.04, .04), random.uniform(-.04, .04), 0),
            studs=0.55 if random.random() < 0.35 else 0)
water = box("Water", (400, 400, 1), (0, 0, -2.5), WATER)
# Bruchstücke rund um das Loch (schräg aufgestellt)
for i in range(22):
    a = i / 22 * math.tau + random.uniform(-0.1, 0.1)
    r = 12 + random.uniform(-1, 2)
    box("Shard", (random.uniform(2, 4), random.uniform(2, 3.5), random.uniform(0.8, 1.4)),
        (math.cos(a) * r, math.sin(a) * r, 0.4 + random.random()), ICE,
        rot=(random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), a))
# Fontäne: Wasserwürfel in der Luft
for i in range(160):
    a = random.random() * math.tau
    h = random.random() ** 0.7 * 26
    r = 2 + random.random() * (4 + h * 0.35)
    s = random.uniform(0.3, 1.1)
    box("Splash", (s, s, s), (math.cos(a) * r, math.sin(a) * r, h), SPLASH, rot=(random.random(), random.random(), 0))
# leuchtende Kristalle im Eis
for i in range(26):
    a = random.random() * math.tau
    r = random.uniform(16, 60)
    crystal_obj((math.cos(a) * r, math.sin(a) * r, 0), random.uniform(2.5, 7), random.uniform(0.5, 1.2),
                CRYSTAL if i % 5 else GOLD, tilt=(random.uniform(-.3, .3), random.uniform(-.3, .3)))
# schwebende Eisblock-Wolken (wie in den Videos)
for c in range(9):
    cx, cy, cz = random.uniform(-90, 90), random.uniform(10, 140), random.uniform(45, 85)
    for i in range(random.randint(6, 12)):
        box("Cloud", (random.choice([4, 6, 8]), random.choice([2, 4]), random.choice([2, 3])),
            (cx + random.uniform(-7, 7), cy + random.uniform(-4, 4), cz + random.uniform(-2, 3)),
            ICE if random.random() < 0.6 else ICE_DARK, studs=0.55)

# ---------------------------------------------------------------------------
# Licht, Kamera, Render-Einstellungen
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Sky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.055, 0.075, 0.17, 1)
bg.inputs["Strength"].default_value = 1.0

sun = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN"))
sun.data.energy = 2.2
sun.data.color = (0.8, 0.88, 1.0)
sun.data.angle = 0.2
sun.rotation_euler = (math.radians(50), math.radians(-25), math.radians(-30))
coll.objects.link(sun)
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "AREA"))
fill.data.energy = 9000
fill.data.size = 60
fill.data.color = (0.45, 0.85, 1.0)
fill.location = (10, -40, 10)
fill.rotation_euler = (math.radians(80), 0, 0)
coll.objects.link(fill)

cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.lens = 30
cam.location = (6, -100, 16)
coll.objects.link(cam)
scene.camera = cam
look = Vector((16, -4, 22))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (look - cam.location).length
cam.data.dof.aperture_fstop = 5.6

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.resolution_x = RES
scene.render.resolution_y = int(RES * 16 / 9)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"

# Bloom über den Compositor (Blender 5: Node-Gruppe)
try:
    tree = bpy.data.node_groups.new("Bloom", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    out = tree.nodes.new("NodeGroupOutput")
    for key, val in (("Type", "Bloom"), ("Threshold", 1.0), ("Strength", 0.9), ("Size", 0.6)):
        if key in glare.inputs:
            try:
                glare.inputs[key].default_value = val
            except Exception:
                pass
    if hasattr(glare, "glare_type"):
        glare.glare_type = "BLOOM"
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], out.inputs["Image"])
    scene.compositing_node_group = tree
    print("[Render] Bloom aktiv")
except Exception as e:  # ohne Bloom weiter
    print("[Render] Bloom nicht verfügbar:", e)

total = DIST[-1]
if ANIM:
    scene.render.image_settings.file_format = "PNG"
    for fr in range(FRAMES):
        t = fr / 24
        place_leviathan(total - 30 + t * 14, t)
        cam.location = (6 + t * 3, -100 + t * 4, 16 + t * 0.8)
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{OUTPUT}/f_{fr:04d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"[Render] Bild {fr + 1}/{FRAMES}", flush=True)
else:
    place_leviathan(total - 4, 0.3)
    scene.render.filepath = OUTPUT
    bpy.ops.render.render(write_still=True)
print("[Render] fertig")
