"""Zamzam well, 3D plates v2 (closer to the reference reel): corner cut-away, stratified sand, cracked rock whose cracks light up,
continuous camera, pit that opens and closes, pipes for the pump test, a diver's torch.
Base model: "Masjid al-Haram" by Mostafa 1001 (Fab, CC-BY), release asset model-haram/kaaba.blend. 1 unit = 6 m.

python3 zz3d2.py -- <blend> <out_dir> <first_frame> <last_frame> [res_pct=50] [samples=16]
ZZ_FRAMES=f1,f2,... renders only those frames; ZZ_PROJ=file.json writes screen positions of scene points instead of rendering.
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT, F0, F1 = argv[0], argv[1], int(argv[2]), int(argv[3])
PCT = float(argv[4]) if len(argv) > 4 else 50.0
SAMPLES = int(argv[5]) if len(argv) > 5 else 16
FPS = 30
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
S = bpy.context.scene
for o in bpy.data.objects:                       # the file's render subdivision does not fit in memory
    for m in o.modifiers:
        if m.type == "SUBSURF": m.render_levels = 0; m.levels = 0
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.05
S.render.use_simplify = True; S.cycles.texture_limit_render = "2048"
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = round(1080 * PCT / 200) * 2, round(1920 * PCT / 200) * 2, 100
S.render.use_persistent_data = True; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.volume_bounces = 0
S.view_settings.exposure = -0.45
for o in list(S.objects):
    if o.type == "CAMERA": bpy.data.objects.remove(o)

U = 1 / 6.0
Z0 = 0.282                                       # mataf floor
KC = Vector((-0.52, -23.26))                     # Kaaba centre
WX, WY = -3.07, -25.67                           # the well (illustrative position, east of the Kaaba)
PS, PD = 20 * U, 38 * U                          # pit: square, its +x/+y corner on the well's axis; depth
WATER_TOP = -4.0

fog = bpy.data.objects.get("Cube.047")           # the model's haze: above ground only, thinner
if fog:
    mw = fog.matrix_world; inv = mw.inverted()
    for v in fog.data.vertices:
        w = mw @ v.co
        if w.z < Z0 + 0.01: v.co = inv @ Vector((w.x, w.y, Z0 + 0.01))
fm = bpy.data.materials.get("fog")
if fm:
    for n in fm.node_tree.nodes:
        if n.bl_idname == "ShaderNodeVolumePrincipled": n.inputs["Density"].default_value = 0.0045
BG = next((n for n in S.world.node_tree.nodes if n.bl_idname == "ShaderNodeBackground"), None)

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
def mixc(nt, fac, a, b, blend="MIX"):
    m = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, (tuple, float, int)): sock.default_value = v
        else: L(nt, v, sock)
    return m.outputs[2]
def math_(nt, op, a, b=None):
    m = N(nt, "ShaderNodeMath", operation=op)
    for sock, v in ((m.inputs[0], a), (m.inputs[1], b)):
        if v is None: continue
        if isinstance(v, (float, int)): sock.default_value = v
        else: L(nt, v, sock)
    return m.outputs[0]
def metres(nt):
    g = N(nt, "ShaderNodeNewGeometry"); sub = N(nt, "ShaderNodeVectorMath", operation="SUBTRACT"); sub.inputs[1].default_value = (WX, WY, Z0)
    L(nt, g.outputs["Position"], sub.inputs[0]); sc = N(nt, "ShaderNodeVectorMath", operation="SCALE"); sc.inputs["Scale"].default_value = 1 / U
    L(nt, sub.outputs[0], sc.inputs[0]); return sc.outputs[0]

# ---------- materials ----------
def soil(nt, b):
    P = metres(nt); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, P, sep.inputs[0]); Z = sep.outputs["Z"]
    # sand and gravel: fine wavy strata (light beige), raised pebbles
    wob = N(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=4.0); L(nt, P, wob.inputs[0])
    zz = math_(nt, "ADD", Z, math_(nt, "MULTIPLY", wob.outputs[0], 1.6))
    strata = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", Scale=1.0, Distortion=0.0, Detail=0.0)
    cz = N(nt, "ShaderNodeCombineXYZ"); L(nt, zz, cz.inputs[2]); L(nt, cz.outputs[0], strata.inputs[0]); strata.inputs["Scale"].default_value = 1.35
    fine = N(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=6.0); L(nt, P, fine.inputs[0])
    sand = ramp2(nt, strata.outputs[1], (.36, .24, .135, 1), (.58, .42, .26, 1), .15, .85).outputs[0]
    sand = mixc(nt, .25, sand, fine.outputs[1], "OVERLAY")
    vor = N(nt, "ShaderNodeTexVoronoi", Scale=1.1); L(nt, P, vor.inputs[0])
    peb_h = ramp2(nt, vor.outputs["Distance"], (1, 1, 1, 1), (0, 0, 0, 1), .05, .17).outputs[0]
    sel = math_(nt, "GREATER_THAN", vor.outputs["Color"], 0.62)          # only some cells hold a pebble
    peb = sel
    pebh = N(nt, "ShaderNodeRGBToBW"); L(nt, peb_h, pebh.inputs[0]); pebm = math_(nt, "MULTIPLY", pebh.outputs[0], peb)
    # rock: dark slate with dried-mud cracks; the cracks glow blue as "veins" (value node "veins")
    rn = N(nt, "ShaderNodeTexNoise", Scale=0.5, Detail=8.0, Roughness=0.6); L(nt, P, rn.inputs[0])
    rock = ramp2(nt, rn.outputs[0], (.030, .034, .040, 1), (.085, .09, .10, 1), .3, .7).outputs[0]
    wp = N(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=3.0); L(nt, P, wp.inputs[0])
    dis = N(nt, "ShaderNodeVectorMath", operation="SCALE"); dis.inputs["Scale"].default_value = 0.35; L(nt, wp.outputs["Color"], dis.inputs[0])
    pos = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, P, pos.inputs[0]); L(nt, dis.outputs[0], pos.inputs[1])
    c1 = N(nt, "ShaderNodeTexVoronoi", Scale=0.55, feature="DISTANCE_TO_EDGE"); L(nt, pos.outputs[0], c1.inputs[0])
    c2 = N(nt, "ShaderNodeTexVoronoi", Scale=1.5, feature="DISTANCE_TO_EDGE"); L(nt, pos.outputs[0], c2.inputs[0])
    k1 = math_(nt, "LESS_THAN", c1.outputs["Distance"], 0.011); k2 = math_(nt, "LESS_THAN", c2.outputs["Distance"], 0.008)
    crack = math_(nt, "MAXIMUM", k1, math_(nt, "MULTIPLY", k2, 0.6))
    rock = mixc(nt, crack, rock, (.006, .007, .009, 1))
    isrock = N(nt, "ShaderNodeMapRange", **{"From Min": -13.8, "From Max": -14.2, "To Min": 0.0, "To Max": 1.0}); L(nt, Z, isrock.inputs[0])
    col = mixc(nt, isrock.outputs[0], sand, rock)
    # deeper is darker
    dk = N(nt, "ShaderNodeMapRange", **{"From Min": -6.0, "From Max": -38.0, "To Min": 1.0, "To Max": 0.28}); L(nt, Z, dk.inputs[0])
    col = mixc(nt, 1.0, col, dk.outputs[0], "MULTIPLY")
    L(nt, col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.93
    h = math_(nt, "ADD", math_(nt, "MULTIPLY", pebm, math_(nt, "SUBTRACT", 1.0, isrock.outputs[0])), math_(nt, "MULTIPLY", fine.outputs[0], 0.15))
    h = math_(nt, "SUBTRACT", h, math_(nt, "MULTIPLY", crack, math_(nt, "MULTIPLY", isrock.outputs[0], 0.6)))
    bm = N(nt, "ShaderNodeBump", Strength=0.9, Distance=0.08 * U); L(nt, h, bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
    vein = N(nt, "ShaderNodeValue"); vein.name = "veins"; vein.outputs[0].default_value = 0.0
    em = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", crack, isrock.outputs[0]), vein.outputs[0])
    b.inputs["Emission Color"].default_value = (0.05, 0.42, 1.0, 1); L(nt, math_(nt, "MULTIPLY", em, 1.5), b.inputs["Emission Strength"])
def bricks(nt, b):
    P = metres(nt); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, P, sep.inputs[0])
    at = math_(nt, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"]); u = math_(nt, "MULTIPLY", at, 1.4)
    cmb = N(nt, "ShaderNodeCombineXYZ"); L(nt, u, cmb.inputs[0]); L(nt, sep.outputs["Z"], cmb.inputs[1])
    br = N(nt, "ShaderNodeTexBrick", Scale=4.2, **{"Mortar Size": 0.012, "Row Height": 0.22, "Brick Width": 0.55, "Color2": (0, 0, 0, 1)}); L(nt, cmb.outputs[0], br.inputs[0])
    br.inputs["Color1"].default_value = (.56, .52, .46, 1); br.inputs["Color2"].default_value = (.44, .40, .35, 1); br.inputs["Mortar"].default_value = (.70, .68, .64, 1)
    dk = N(nt, "ShaderNodeMapRange", **{"From Min": -4.0, "From Max": -20.0, "To Min": 1.0, "To Max": 0.45}); L(nt, sep.outputs["Z"], dk.inputs[0])
    L(nt, mixc(nt, 1.0, br.outputs[0], dk.outputs[0], "MULTIPLY"), b.inputs["Base Color"])
    bm = N(nt, "ShaderNodeBump", Strength=0.5, Distance=0.03 * U); L(nt, br.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.8
def water(nt, b):
    P = metres(nt); mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.0, 3.0, 0.12); L(nt, P, mp.inputs[0])
    st = N(nt, "ShaderNodeTexNoise", Scale=2.0, Detail=5.0); L(nt, mp.outputs[0], st.inputs[0])
    k = N(nt, "ShaderNodeMapRange", **{"To Min": 0.65, "To Max": 1.45}); L(nt, st.outputs[0], k.inputs[0])
    b.inputs["Base Color"].default_value = (0.01, 0.20, 0.85, 1); b.inputs["Roughness"].default_value = 0.25
    b.inputs["Emission Color"].default_value = (0.02, 0.26, 1.0, 1); L(nt, math_(nt, "MULTIPLY", k.outputs[0], 0.75), b.inputs["Emission Strength"])
def flat(col, rough=.6, metal=0.0):
    def f(nt, b): b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return f
def inlet(nt, b):
    b.inputs["Base Color"].default_value = (0.8, 0.9, 1.0, 1); b.inputs["Emission Color"].default_value = (0.75, 0.9, 1.0, 1)
    v = N(nt, "ShaderNodeValue"); v.name = "glow"; v.outputs[0].default_value = 0.0; L(nt, math_(nt, "MULTIPLY", v.outputs[0], 25.0), b.inputs["Emission Strength"])

M_SOIL = mat("zz_soil", soil); M_BRICK = mat("zz_brick", bricks); M_WATER = mat("zz_water", water); M_INLET = mat("zz_inlet", inlet)
M_RIM = mat("zz_rim", flat((.80, .79, .77, 1), .4)); M_HILL = mat("zz_hill", flat((.30, .22, .16, 1), .95)); M_PIPE = mat("zz_pipe", flat((.55, .56, .58, 1), .35, .8))
VEINS = M_SOIL.node_tree.nodes["veins"].outputs[0]; GLOW = M_INLET.node_tree.nodes["glow"].outputs[0]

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
def M(x, y, z): return Vector((WX + x * U, WY + y * U, Z0 + z * U))      # metres around the well

PC = Vector((WX - PS / 2, WY - PS / 2))
def pit(extra=0.0): return box("pit", (PC.x - extra / 2 + 0.0, PC.y - extra / 2, Z0 - PD / 2 + 0.3), (PS + extra, PS + extra, PD + 0.6))

floor = bpy.data.objects["Plane"]
_dg = bpy.context.evaluated_depsgraph_get(); _hit = S.ray_cast(_dg, Vector((WX - 1, WY - 1, 30)), Vector((0, 0, -1)))
FLOOR_MAT = _hit[4].material_slots[_hit[4].data.polygons[_hit[3]].material_index].material if _hit[0] else floor.data.materials[0]   # the mataf's own material
cut(floor, pit(), hole_tolerant=True)
ground = box("zz_ground_block", (0, -20, Z0 - 0.0015 - 22 * U), (140, 140, 44 * U), M_SOIL); cut(ground, pit())
cut(ground, cyl("bore", 1.55 * U, 14.2 * U, (WX, WY, Z0 - 7.0 * U)))
cut(ground, cyl("bore2", 1.22 * U, 31.2 * U, (WX, WY, Z0 - 15.6 * U)))
LIN = 30.5                                       # brick lining all the way down (as in the reference look)
sh = cyl("zz_lining", 1.55 * U, LIN * U, (WX, WY, Z0 - LIN * U / 2), M_BRICK); cut(sh, cyl("in", 1.2 * U, (LIN + 2) * U, (WX, WY, Z0 - LIN * U / 2))); cut(sh, pit(0.002))
lip = cyl("zz_lip", 1.75 * U, 0.6 * U, (WX, WY, Z0 + 0.3 * U), M_RIM); cut(lip, cyl("in2", 1.2 * U, 2 * U, (WX, WY, Z0 + 0.3 * U))); cut(lip, pit(0.002))
wat = cyl("zz_water", 1.21 * U, 1.0, (WX, WY, 0.5), M_WATER); cut(wat, box("q", (WX - 1, WY - 1, 0.5), (2, 2, 2)))
for v in wat.data.vertices: v.co.z += 0.5
wat.location.z = Z0 - 31 * U
def water_top(m): wat.scale.z = max(0.01, (31 + m) * U)
# the inlets: three bright openings on the shaft's back wall (directions are illustrative)
INLETS = []
for i, (ang, z) in enumerate(((22, -21.0), (52, -24.5), (78, -27.5))):
    a = math.radians(ang); p = M(1.19 * math.cos(a), 1.19 * math.sin(a), z)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42 * U, location=p, segments=24, ring_count=12); o = bpy.context.object; o.name = f"zz_inlet{i}"
    o.scale = (1, 1, 0.75); o.data.materials.append(M_INLET); INLETS.append(o)
# pipes for the pump test
PIPES = []
for dx, dy in ((0.35, 0.75), (0.75, 0.3), (0.2, 0.25), (0.6, 0.62)):
    o = cyl("zz_pipe", 0.07 * U, 26 * U, M(dx, dy, -10), M_PIPE, 16); PIPES.append(o)
# a floor-coloured lid that shrinks to open the pit (and grows back at the end)
# the lid is a square frame whose hole grows from the centre (the pit opens) and shrinks back at the end
H = (PS + 0.01) / 2
lme = bpy.data.meshes.new("zz_lid"); lme.from_pydata([(-H, -H, 0), (H, -H, 0), (H, H, 0), (-H, H, 0), (-1e-4, -1e-4, 0), (1e-4, -1e-4, 0), (1e-4, 1e-4, 0), (-1e-4, 1e-4, 0)], [],
                                                    [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
lid = bpy.data.objects.new("zz_lid", lme); S.collection.objects.link(lid); lid.location = (PC.x, PC.y, Z0 + 0.0006); lme.materials.append(FLOOR_MAT)
def lid_open(k):                                  # k = 1: fully open (no lid), 0: closed
    h = max(1e-4, min(H - 1e-4, H * k))
    for i, (sx, sy) in zip(range(4, 8), ((-1, -1), (1, -1), (1, 1), (-1, 1))): lme.vertices[i].co = (sx * h, sy * h, 0)
    lme.update()

# land and hills around the model (illustrative)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=900)
ctr = Vector((0, -20, 0))
for v in bm.verts:
    r = (v.co.xy - ctr.xy).length; k = max(0.0, min(1.0, (r - 70) / 160))
    v.co.z = Z0 - 0.05 + k ** 1.4 * (12 + 40 * (noise.noise(v.co * 0.01) * .5 + .5)) * (0.55 + 0.45 * noise.noise(v.co * 0.04 + Vector((7, 3, 1))))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x - ctr.x) < 60 and abs(v.co.y - ctr.y) < 60], context="VERTS")
me = bpy.data.meshes.new("zz_land"); bm.to_mesh(me); bm.free()
land = bpy.data.objects.new("zz_land", me); S.collection.objects.link(land); me.materials.append(M_HILL)
for p in me.polygons: p.use_smooth = True

# lights: soft fill from the open side of the pit; the diver's torch
bpy.ops.object.light_add(type="AREA", location=M(-17, -17, -8)); fill = bpy.context.object
fill.data.energy = 18.0; fill.data.size = 14 * U; fill.data.color = (1, .95, .88)
fill.rotation_euler = (M(0, 0, -16) - fill.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.light_add(type="SPOT", location=M(0.3, 0.3, -6)); torch = bpy.context.object
torch.data.energy = 0.0; torch.data.spot_size = math.radians(55); torch.data.color = (1, .93, .8); torch.data.shadow_soft_size = 0.02
torch.rotation_euler = (0, 0, 0)

# ---------- camera: one continuous path; short fast moves are blurred in compositing ----------
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
KAABA = Vector((KC.x, KC.y, Z0 + 5 * U))
KEYS = [  # time, camera, target, lens
    (0.0,  M(-62, -150, 150), KAABA, 24),
    (4.6,  M(-46, -96, 78),  KAABA.lerp(M(0, 0, 0), .5), 24),
    (7.6,  M(-24, -42, 30),  M(0, 0, -8), 22),
    (10.8, M(-15.5, -15.5, -3), M(0, 0, -7), 19),
    (22.8, M(-11.5, -11.5, -5.5), M(0, 0, -8.5), 19),
    (23.7, M(-8.5, -8.5, -11), M(0, 0, -14), 21),
    (27.8, M(-7.5, -7.5, -19), M(0, 0, -21), 20),
    (34.0, M(-8.2, -8.2, -23.5), M(0, 0, -24), 20),
    (35.0, M(-17, -17, -15), M(0, 0, -16.5), 17),
    (41.4, M(-18.6, -18.6, -15.5), M(0, 0, -16.5), 17),
    (42.4, M(-11.5, -11.5, -7), M(0, 0, -11), 20),
    (50.9, M(-10.5, -10.5, -8), M(0, 0, -11), 20),
    (51.6, M(-40, -90, 55), M(0, 0, -6), 24),
    (54.8, M(-34, -72, 42), M(0, 0, -10), 24),
    (55.3, M(-16, -18, 5), M(0, 0, -12), 20),
    (55.8, M(-14, -14, -11), M(0, 0, -14), 18),
    (60.7, M(-12.5, -12.5, -12.5), M(0, 0, -15), 18),
    (61.5, M(-6.2, -6.2, -9), M(0.5, 0.5, -11.5), 22),
    (73.0, M(-5.8, -5.8, -16), M(0.5, 0.5, -18.5), 22),
    (74.0, M(-12, -12, -6), M(0, 0, -8), 20),
    (79.2, M(-30, -62, 42), KAABA, 24),
    (88.5, M(-52, -122, 112), KAABA, 24),
]
def smooth(x): return x * x * x * (x * (6 * x - 15) + 10)
def pose(t):
    for (t0, p0, a0, l0), (t1, p1, a1, l1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0); k = smooth(k) if t1 - t0 < 1.6 else 0.5 - 0.5 * math.cos(math.pi * k)
            return p0.lerp(p1, k), a0.lerp(a1, k), l0 + (l1 - l0) * k
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3]
WHIPS = [(t0, t1) for (t0, *_), (t1, *_) in zip(KEYS, KEYS[1:]) if t1 - t0 < 1.6]

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def state(t):
    lvl = WATER_TOP
    if 42.4 <= t < 50.3:
        lvl = WATER_TOP - 10 * (ease((t - 42.4) / 2.8) if t < 48.0 else 1 - ease((t - 48.0) / 2.2))
    veins = 0.0 if t < 28.6 else ease((t - 28.6) / 2.4)
    if t > 61.2: veins = 1 - 0.6 * ease((t - 61.2) / 1.0)
    if t > 74.0: veins = 0.4 * (1 - ease((t - 74.0) / 3.0))
    glow = 0.0 if t < 29.5 else ease((t - 29.5) / 1.5) * (1 - ease((t - 61.0) / 1.0))
    lid = 1 - ease((t - 1.6) / 1.8) + ease((t - 80.4) / 2.0)
    pipes = 41.9 <= t < 51.2
    torch = ease((t - 23.6) / .5) * (1 - ease((t - 28.4) / .6)) if 23.4 < t < 29.2 else 0.0
    tz = -6 - 18 * ease((t - 23.6) / 4.6)
    sky = 1.0 if not (50.9 < t < 61.0) else 0.45
    return dict(lvl=lvl, veins=veins, glow=glow, lid=lid, pipes=pipes, torch=torch, tz=tz, sky=sky)

BG_STRENGTH = BG.inputs[1].default_value if BG else 1.0
def apply(t):
    p, a, lens = pose(t); st = state(t)
    cam.location = p; cam.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start = 0.02; cam.data.clip_end = 2000
    water_top(st["lvl"]); VEINS.default_value = st["veins"]; GLOW.default_value = st["glow"]
    lid_open(1 - st["lid"]); lid.hide_render = st["lid"] < 0.001
    for o in PIPES: o.hide_render = not st["pipes"]
    torch.data.energy = 3.0 * st["torch"]; torch.location = M(0.3, 0.3, st["tz"])
    if BG: BG.inputs[1].default_value = BG_STRENGTH * 0.7 * st["sky"]
    return st

FRAMES = [int(x) for x in os.environ["ZZ_FRAMES"].split(",")] if os.environ.get("ZZ_FRAMES") else range(F0, F1 + 1)
PROJ = {} if os.environ.get("ZZ_PROJ") else None
for f in FRAMES:
    t = f / FPS; st = apply(t)
    if PROJ is not None:
        from bpy_extras.object_utils import world_to_camera_view as w2c
        bpy.context.view_layer.update(); row = {}
        pts = dict(well_top=M(0, 0, 0), well_bot=M(0, 0, -31), sr=M(0, 0, -14), w0=M(0, 0, WATER_TOP), wl=M(0, 0, st["lvl"]),
                   in0=INLETS[0].location / 1, in1=INLETS[1].location / 1, in2=INLETS[2].location / 1, shaft_r=M(1.6, -1.6, 0),
                   col_top=M(0, 0, -6), col_bot=M(0, 0, -31), col_l=M(-1.2, 1.2, -12), col_r=M(1.2, -1.2, -12), torch=M(0.3, 0.3, st["tz"]))
        for k, v in pts.items():
            c = w2c(S, cam, v); row[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1), round(c.z, 2)]
        row["whip"] = any(a <= t <= b for a, b in WHIPS); row["lvl"] = round(st["lvl"], 2)
        PROJ[f] = row; continue
    fp = os.path.join(OUT, f"f_{f:05d}.jpg")
    if os.path.exists(fp) and os.path.getsize(fp) > 1000: continue          # already rendered (frames carried over from an earlier run)
    S.render.filepath = fp; bpy.ops.render.render(write_still=True)
if PROJ is not None:
    json.dump(PROJ, open(os.environ["ZZ_PROJ"], "w"))
print("done", F0, F1)
