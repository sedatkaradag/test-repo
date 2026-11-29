"""Zamzam well, 3D plates for the reel (Blender bpy + Cycles).
Base model: "Masjid al-Haram" by Mostafa 1001 (Fab, CC-BY), release asset model-haram/kaaba.blend.
Added here: cut-away pit with sand/gravel over diorite, the well shaft, water, three fissures, ground and hills.
Model units: 1 unit = 6 m (Kaaba 2 x 2 x 2.2 units). Section and well position are illustrative.

python3 zz3d.py -- <blend> <out_dir> <first_frame> <last_frame> [res_pct=50] [samples=16] [step=1]
Frames are numbered from 0 at 30 fps; the shot list is in SHOTS (times in seconds, aligned to the narration of zamzam_well).
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT, F0, F1 = argv[0], argv[1], int(argv[2]), int(argv[3])
PCT = float(argv[4]) if len(argv) > 4 else 50.0
SAMPLES = int(argv[5]) if len(argv) > 5 else 16
STEP = int(argv[6]) if len(argv) > 6 else 1
FPS = 30
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
S = bpy.context.scene
for o in bpy.data.objects:                       # the file's subdivision at render time does not fit in memory
    for m in o.modifiers:
        if m.type == "SUBSURF": m.render_levels = 0; m.levels = 0
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.05
S.render.use_simplify = True; S.cycles.texture_limit_render = "2048"
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = round(1080 * PCT / 200) * 2, round(1920 * PCT / 200) * 2, 100   # even sizes for x264
S.render.use_persistent_data = True; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 4; S.cycles.volume_bounces = 0
for o in list(S.objects):
    if o.type == "CAMERA": bpy.data.objects.remove(o)

U = 1 / 6.0                                      # model units per metre
Z0 = 0.282                                       # mataf floor
KC = Vector((-0.52, -23.26))                     # Kaaba centre
WX, WY = -3.07, -25.67                           # the well: ~21 m east of the Kaaba (illustrative)
PW, PL, PD = 18 * U, 18 * U, 36 * U              # pit width (x), length (towards -y), depth
WATER_TOP = -4.0                                 # metres below the floor (illustrative)

# keep the model's haze above ground only
fm = bpy.data.materials.get("fog")
if fm:
    for n in fm.node_tree.nodes:
        if n.bl_idname == "ShaderNodeVolumePrincipled": n.inputs["Density"].default_value = 0.0045
S.view_settings.exposure = -0.3
looks = [e.identifier for e in S.view_settings.bl_rna.properties["look"].enum_items]
for lk in ("Filmic - Medium High Contrast", "Medium High Contrast", "AgX - Medium High Contrast"):
    if lk in looks: S.view_settings.look = lk; break
fog = bpy.data.objects.get("Cube.047")
if fog:
    mw = fog.matrix_world; inv = mw.inverted()
    for v in fog.data.vertices:
        w = mw @ v.co
        if w.z < Z0 + 0.01: v.co = inv @ Vector((w.x, w.y, Z0 + 0.01))

# ---------- helpers ----------
def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0]); build(nt, bsdf); return m
def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def L(nt, a, b): nt.links.new(a, b)
def ramp2(nt, inp, c0, c1, p0=0.0, p1=1.0):
    r = N(nt, "ShaderNodeValToRGB"); L(nt, inp, r.inputs[0]); e = r.color_ramp.elements
    e[0].color, e[1].color, e[0].position, e[1].position = c0, c1, p0, p1; return r
def mixc(nt, fac, a, b):
    m = N(nt, "ShaderNodeMix", data_type="RGBA")
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = v
        else: L(nt, v, sock)
    return m.outputs[2]
def metres(nt):
    """world position in metres, floor at z=0"""
    g = N(nt, "ShaderNodeNewGeometry"); sub = N(nt, "ShaderNodeVectorMath", operation="SUBTRACT"); sub.inputs[1].default_value = (0, 0, Z0)
    L(nt, g.outputs["Position"], sub.inputs[0]); sc = N(nt, "ShaderNodeVectorMath", operation="SCALE"); sc.inputs["Scale"].default_value = 1 / U
    L(nt, sub.outputs[0], sc.inputs[0]); return sc.outputs[0]

def soil(nt, b):
    P = metres(nt); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, P, sep.inputs[0])
    edge = N(nt, "ShaderNodeMapRange", **{"From Min": -13.6, "From Max": -14.4, "To Min": 0.0, "To Max": 1.0}); L(nt, sep.outputs["Z"], edge.inputs[0])
    nz = N(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=10.0, Roughness=0.65); L(nt, P, nz.inputs[0])
    band = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", Scale=0.09, Distortion=6.0, Detail=3.0); L(nt, P, band.inputs[0])
    sb = ramp2(nt, band.outputs[1], (.36, .22, .10, 1), (.68, .47, .24, 1))
    sand = mixc(nt, nz.outputs[0], sb.outputs[0], (.45, .30, .15, 1))
    vor = N(nt, "ShaderNodeTexVoronoi", Scale=1.6); L(nt, P, vor.inputs[0])
    peb = N(nt, "ShaderNodeMath", operation="LESS_THAN"); peb.inputs[1].default_value = 0.16; L(nt, vor.outputs["Distance"], peb.inputs[0])
    sand = mixc(nt, peb.outputs[0], sand, (.22, .18, .15, 1))
    rk = N(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=8.0, Roughness=0.6); L(nt, P, rk.inputs[0])
    rock = ramp2(nt, rk.outputs[0], (.05, .055, .06, 1), (.16, .165, .17, 1), .35, .65).outputs[0]
    gr = N(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=2.0); L(nt, P, gr.inputs[0])
    rock = mixc(nt, ramp2(nt, gr.outputs[0], (0, 0, 0, 1), (1, 1, 1, 1), .62, .66).outputs[0], rock, (.42, .42, .40, 1))
    wp = N(nt, "ShaderNodeTexNoise", Scale=0.15, Detail=3.0); L(nt, P, wp.inputs[0])
    dis = N(nt, "ShaderNodeVectorMath", operation="SCALE"); dis.inputs["Scale"].default_value = 6.0; L(nt, wp.outputs["Color"], dis.inputs[0])
    pos = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, P, pos.inputs[0]); L(nt, dis.outputs[0], pos.inputs[1])
    cr = N(nt, "ShaderNodeTexVoronoi", Scale=0.07, feature="DISTANCE_TO_EDGE"); L(nt, pos.outputs[0], cr.inputs[0])
    crk = N(nt, "ShaderNodeMath", operation="LESS_THAN"); crk.inputs[1].default_value = 0.008; L(nt, cr.outputs["Distance"], crk.inputs[0])
    rock = mixc(nt, crk.outputs[0], rock, (.01, .01, .01, 1))
    L(nt, mixc(nt, edge.outputs[0], sand, rock), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92
    bm = N(nt, "ShaderNodeBump", Strength=0.5, Distance=0.15 * U); L(nt, nz.outputs[0], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def bricks(nt, b):
    P = metres(nt); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, P, sep.inputs[0])
    dx = N(nt, "ShaderNodeMath", operation="SUBTRACT"); dx.inputs[1].default_value = WX / U; L(nt, sep.outputs["X"], dx.inputs[0])
    dy = N(nt, "ShaderNodeMath", operation="SUBTRACT"); dy.inputs[1].default_value = WY / U; L(nt, sep.outputs["Y"], dy.inputs[0])
    at = N(nt, "ShaderNodeMath", operation="ARCTAN2"); L(nt, dy.outputs[0], at.inputs[0]); L(nt, dx.outputs[0], at.inputs[1])
    u = N(nt, "ShaderNodeMath", operation="MULTIPLY"); u.inputs[1].default_value = 1.4; L(nt, at.outputs[0], u.inputs[0])
    cmb = N(nt, "ShaderNodeCombineXYZ"); L(nt, u.outputs[0], cmb.inputs[0]); L(nt, sep.outputs["Z"], cmb.inputs[1])
    br = N(nt, "ShaderNodeTexBrick", Scale=2.2, **{"Mortar Size": 0.025, "Row Height": 0.32, "Brick Width": 0.7}); L(nt, cmb.outputs[0], br.inputs[0])
    br.inputs["Color1"].default_value = (.70, .62, .50, 1); br.inputs["Color2"].default_value = (.56, .49, .40, 1); br.inputs["Mortar"].default_value = (.32, .29, .25, 1)
    L(nt, br.outputs[0], b.inputs["Base Color"]); bm = N(nt, "ShaderNodeBump", Strength=0.6, Distance=0.05 * U); L(nt, br.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
def water(nt, b):
    b.inputs["Base Color"].default_value = (0.0, 0.10, 0.45, 1); b.inputs["Roughness"].default_value = 0.35; b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Emission Color"].default_value = (0.03, 0.30, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.45
    P = metres(nt); nz = N(nt, "ShaderNodeTexNoise", Scale=1.5, Detail=4.0); L(nt, P, nz.inputs[0])
    bm = N(nt, "ShaderNodeBump", Strength=0.2, Distance=0.1 * U); L(nt, nz.outputs[0], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def glow(nt, b):
    b.inputs["Base Color"].default_value = (0.1, 0.5, 1.0, 1); b.inputs["Emission Color"].default_value = (0.15, 0.55, 1.0, 1); b.inputs["Emission Strength"].default_value = 6.0
def flat(col, rough=.6):
    def f(nt, b): b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    return f
def ground_mat(nt, b):
    P = metres(nt); nz = N(nt, "ShaderNodeTexNoise", Scale=0.004, Detail=6.0); L(nt, P, nz.inputs[0])
    L(nt, ramp2(nt, nz.outputs[0], (.40, .33, .26, 1), (.55, .47, .38, 1)).outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95

M_SOIL = mat("zz_soil", soil); M_BRICK = mat("zz_brick", bricks); M_WATER = mat("zz_water", water); M_GLOW = mat("zz_glow", glow)
M_RIM = mat("zz_rim", flat((.85, .84, .82, 1), .4)); M_HILL = mat("zz_hill", flat((.30, .22, .16, 1), .95)); M_GROUND = mat("zz_ground", ground_mat)

def box(name, c, size, m=None):
    bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if m: o.data.materials.append(m)
    return o
def cyl(name, r, depth, c, m=None, v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=c, vertices=v); o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    return o
def cut(o, cutter, hole_tolerant=False):
    md = o.modifiers.new("bool", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    md.use_hole_tolerant = hole_tolerant
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cutter)
def keep_mat(o, m):
    for p in o.data.polygons: p.material_index = 0
    while len(o.data.materials) > 1: o.data.materials.pop(index=len(o.data.materials) - 1)
    o.data.materials[0] = m

PX0, PX1, PY0, PY1, PZ = WX - PW / 2, WX + PW / 2, WY - PL, WY, Z0 - PD
def pit(extra=0.0): return box("pit", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, Z0 - PD / 2 + 0.3), (PX1 - PX0 + extra, PY1 - PY0 + extra, PD + 0.6))

# ---------- cut the mataf floor ----------
floor = bpy.data.objects["Plane"]; cut(floor, pit(), hole_tolerant=True)
# ---------- ground under everything, with the pit ----------
ground = box("zz_ground_block", (0, -20, Z0 - 0.0015 - 20 * U), (140, 140, 40 * U), M_SOIL); cut(ground, pit())
cut(ground, cyl("bore", 1.55 * U, 14.2 * U, (WX, WY, Z0 - 7.0 * U)))                 # lined part, in the sand
cut(ground, cyl("bore2", 1.22 * U, 31.2 * U, (WX, WY, Z0 - 15.6 * U)))                # unlined, in the rock
rim = box("zz_rim", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, Z0 + 0.02 * U), (PX1 - PX0 + 1.2 * U, PY1 - PY0 + 1.2 * U, 0.6 * U), M_RIM); cut(rim, pit())
# lining through the sand and gravel, unlined bore in the rock
LIN = 14.0
sh = cyl("zz_lining", 1.55 * U, LIN * U, (WX, WY, Z0 - LIN * U / 2), M_BRICK); cut(sh, cyl("in", 1.2 * U, (LIN + 2) * U, (WX, WY, Z0 - LIN * U / 2))); cut(sh, pit(0.001))
lip = cyl("zz_lip", 1.75 * U, 0.9 * U, (WX, WY, Z0 + 0.45 * U), M_RIM); cut(lip, cyl("in2", 1.2 * U, 2 * U, (WX, WY, Z0 + 0.45 * U))); cut(lip, pit(0.001))
# water: half cylinder from the bottom (-31 m) up to WATER_TOP; its height is animated
wat = cyl("zz_water", 1.21 * U, 1.0, (WX, WY, 0.5), M_WATER); cut(wat, box("half", (WX, WY - 1, 0.5), (2, 2, 2)))
bpy.context.view_layer.objects.active = wat
for v in wat.data.vertices: v.co.z += 0.5             # origin at the bottom
wat.location.z = Z0 - 31 * U
def water_top(m): wat.scale.z = max(0.01, (31 + m) * U)   # m: level in metres (negative, below the floor)
water_top(WATER_TOP)

# ---------- three fissures in the rock face, feeding the shaft (illustrative) ----------
def fissure(name, pts):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.12 * U; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts): p.co = (WX + x * U, WY - 0.03 * U, Z0 + z * U, 1)
    o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); cu.materials.append(M_GLOW); return cu
FISS = [fissure("zz_f1", [(-8.8, -17), (-6.5, -18.5), (-5.2, -20.5), (-3.2, -21.2), (-1.3, -22.4)]),
        fissure("zz_f2", [(8.8, -19), (6.8, -20.8), (4.4, -21.4), (2.9, -23.6), (1.3, -24.6)]),
        fissure("zz_f3", [(-8.8, -28.5), (-6.0, -27.2), (-4.1, -27.9), (-2.4, -26.5), (-1.3, -26.8)])]
def fissures(k):
    for cu in FISS: cu.bevel_factor_end = max(0.0, min(1.0, k)); cu.bevel_depth = 0.12 * U if k > 0 else 0.0

# ---------- the land around the model: plain ground and a ring of hills (illustrative) ----------
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=900)
ctr = Vector((0, -20, 0))
for v in bm.verts:
    r = (v.co.xy - ctr.xy).length; k = max(0.0, min(1.0, (r - 70) / 160))
    v.co.z = Z0 - 0.05 + k ** 1.4 * (12 + 40 * (noise.noise(v.co * 0.01) * .5 + .5)) * (0.55 + 0.45 * noise.noise(v.co * 0.04 + Vector((7, 3, 1))))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x - ctr.x) < 60 and abs(v.co.y - ctr.y) < 60], context="VERTS")
me = bpy.data.meshes.new("zz_land"); bm.to_mesh(me); bm.free()
land = bpy.data.objects.new("zz_land", me); S.collection.objects.link(land); me.materials.append(M_HILL)
for p in me.polygons: p.use_smooth = True

# ---------- light in the pit ----------
bpy.ops.object.light_add(type="AREA", location=(WX, WY - 14 * U, Z0 - 12 * U)); fill = bpy.context.object
fill.data.energy = 60.0; fill.data.size = 20 * U; fill.data.color = (1, .96, .9)
fill.rotation_euler = (Vector((WX, WY, Z0 - 16 * U)) - fill.location).to_track_quat("-Z", "Y").to_euler()

# ---------- camera and shots ----------
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
def M(x, y, z): return Vector((WX + x * U, WY + y * U, Z0 + z * U))      # metres around the well (y<0: in front of the section)
KAABA = Vector((KC.x, KC.y, Z0 + 6 * U))
# (t0, t1, pos0, tgt0, pos1, tgt1, lens, clip): one shot per span; positions in model units
SHOTS = [
    (0.0, 11.0,  M(10, -260, 230),  KAABA,             M(25, -95, 60),   M(0, 0, -6),     26, 0.1),   # z01-z02: over the Haram, down to the pit
    (11.0, 23.2, M(6, -14, -2),     M(0, 0, -4),       M(2, -7, -6),     M(0, 0, -7),     30, 0.1),   # z03-z04: the water in the shaft (quote card)
    (23.2, 34.3, M(0, -16, -12),    M(0, 0, -16),      M(0, -15, -22),   M(0, 0, -23.5),  30, 0.1),   # z06-z07: down to the rock, fissures light up
    (34.3, 41.6, M(0, -33, -15),    M(0, 0, -15.5),    M(0, -37, -15.5), M(0, 0, -15.5),  22, 19.0),  # z08: the whole section
    (41.6, 51.0, M(0, -27, -9),     M(0, 0, -11),      M(0, -25, -10),   M(0, 0, -11),    26, 9.5),   # z09: pump test
    (51.0, 55.3, M(-120, -260, 70), M(20, 120, 20),    M(-90, -250, 60), M(30, 120, 25),  24, 0.1),   # z10a: the mountains around Makkah (rain)
    (55.3, 60.7, M(0, -36, -15),    M(0, 0, -15.5),    M(0, -33, -15),   M(0, 0, -15.5),  22, 18.5),  # z10b-z11: soaking through the rock
    (60.7, 73.3, M(0, -11, -12),    M(0, 0, -12),      M(0, -9, -20),    M(0, 0, -20),    30, 0.1),   # z12-z13: inside the water column
    (73.3, 78.0, M(0, -12, -10),    M(0, 0, -10),      M(0, -14, 8),     M(0, 0, -4),     26, 0.1),   # z14: up out of the pit
    (78.0, 90.0, M(0, -14, 8),      M(0, 0, -4),       M(60, -150, 70),  KAABA,           26, 0.1),   # z14-z15: back to the Kaaba
]
def ease(x): return x * x * (3 - 2 * x)
def pose(t):
    for t0, t1, p0, a0, p1, a1, lens, clip in SHOTS:
        if t0 <= t < t1 or (t >= t1 and (t0, t1) == SHOTS[-1][:2]):
            k = ease(min(1.0, (t - t0) / (t1 - t0)))
            if t0 == 0.0: k = 1 - (1 - min(1.0, t / (t1 - t0))) ** 2.2     # opening: fast start, slow landing
            p = p0.lerp(p1, k); a = a0.lerp(a1, k)
            return p, a, lens, clip * U if clip > 1 else clip
    raise ValueError(t)

FRAMES = [int(x) for x in os.environ['ZZ_FRAMES'].split(',')] if os.environ.get('ZZ_FRAMES') else range(F0, F1 + 1, STEP)
PROJ = {} if os.environ.get('ZZ_PROJ') else None
for f in FRAMES:
    t = f / FPS
    p, a, lens, clip = pose(t)
    cam.location = p; cam.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = clip; cam.data.clip_end = 2000
    # water: pump test during z09 (falls ~10 m, holds, comes back)
    lvl = WATER_TOP
    if 42.0 <= t < 51.0:
        if t < 46.0: lvl = WATER_TOP - 10 * ease((t - 42.0) / 3.0) if t < 45.0 else WATER_TOP - 10
        elif t < 48.0: lvl = WATER_TOP - 10
        else: lvl = WATER_TOP - 10 * (1 - ease((t - 48.0) / 2.2))
    water_top(lvl)
    fissures(0.0 if t < 28.5 else min(1.0, (t - 28.5) / 2.0))
    if PROJ is not None:
        from bpy_extras.object_utils import world_to_camera_view as w2c
        bpy.context.view_layer.update(); row = {}
        pts = dict(well_top=M(0, 0, 0), well_bot=M(0, 0, -31), sr_l=M(-9, 0, -14), sr_r=M(9, 0, -14), surf_l=M(-9, 0, 0), surf_r=M(9, 0, 0),
                   bot_l=M(-9, 0, -31), bot_r=M(9, 0, -31), wl=M(-1.21, 0, lvl), wr=M(1.21, 0, lvl), wl0=M(-1.21, 0, WATER_TOP), wr0=M(1.21, 0, WATER_TOP),
                   f1=M(-8.8, 0, -17), f2=M(8.8, 0, -19), f3=M(-8.8, 0, -28.5), cl=M(-1.21, 0, -31), cr=M(1.21, 0, -31))
        for k, v in pts.items():
            c = w2c(S, cam, v); row[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1), round(c.z, 2)]
        PROJ[f] = row; continue
    S.render.filepath = os.path.join(OUT, f"f_{f:05d}.jpg"); bpy.ops.render.render(write_still=True)
if PROJ is not None:
    import json; json.dump(PROJ, open(os.environ["ZZ_PROJ"], "w"))
print("done", F0, F1)
