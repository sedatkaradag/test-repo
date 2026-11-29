"""Zamzam well, 3D test scene (Blender bpy, fully procedural: no downloaded models or textures).
python3 scene2.py -- <out.png | out_dir/> <frame | start:end> [res_pct] [samples]
"""
import bpy, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/home/claude/b3d/still.png"
FR = argv[1] if len(argv) > 1 else "1"
PCT = int(argv[2]) if len(argv) > 2 else 50
SAMPLES = int(argv[3]) if len(argv) > 3 else 32

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.05
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT
S.render.fps = 30; S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -0.6
S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 4; S.cycles.transparent_max_bounces = 4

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

# ---------- materials ----------
def marble(nt, b):
    g = N(nt, "ShaderNodeNewGeometry")
    nz = N(nt, "ShaderNodeTexNoise", Scale=0.5, Detail=8.0, Distortion=1.2); L(nt, g.outputs["Position"], nz.inputs[0])
    r = ramp2(nt, nz.outputs[0], (.70, .69, .66, 1), (.90, .89, .86, 1), .35, .65)
    br = N(nt, "ShaderNodeTexBrick", Scale=0.22, **{"Mortar Size": 0.008, "Bias": 0.0}); L(nt, g.outputs["Position"], br.inputs[0])
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.96, .96, .96, 1); br.inputs["Mortar"].default_value = (.6, .6, .6, 1)
    m = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); m.inputs[0].default_value = 1
    L(nt, r.outputs[0], m.inputs[6]); L(nt, br.outputs[0], m.inputs[7]); L(nt, m.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
def kiswa(nt, b):
    b.inputs["Base Color"].default_value = (0.004, 0.004, 0.004, 1); b.inputs["Roughness"].default_value = 0.75
    b.inputs["Sheen Weight"].default_value = 0.04; b.inputs["Sheen Tint"].default_value = (0.25, 0.25, 0.25, 1)
    w = N(nt, "ShaderNodeTexWave", Scale=2.5, Distortion=3.0, wave_type="RINGS"); bm = N(nt, "ShaderNodeBump", Strength=0.05)
    L(nt, w.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def gold(nt, b):
    b.inputs["Base Color"].default_value = (0.85, 0.52, 0.12, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.3
    w = N(nt, "ShaderNodeTexWave", Scale=8.0, Distortion=6.0); bm = N(nt, "ShaderNodeBump", Strength=0.35)
    L(nt, w.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def flat(col, rough=.6):
    def f(nt, b): b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    return f
def soil(nt, b):
    g = N(nt, "ShaderNodeNewGeometry"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, g.outputs["Position"], sep.inputs[0])
    # world Z: sand & gravel from 0 to -14 m, diorite below (Al-Barakah et al. 2017)
    edge = N(nt, "ShaderNodeMapRange", **{"From Min": -13.6, "From Max": -14.4, "To Min": 0.0, "To Max": 1.0}); L(nt, sep.outputs["Z"], edge.inputs[0])
    nz = N(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=10.0, Roughness=0.65); L(nt, g.outputs["Position"], nz.inputs[0])
    # sand: horizontal bands + grain noise + pebbles
    band = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", Scale=0.09, Distortion=6.0, Detail=3.0); L(nt, g.outputs["Position"], band.inputs[0])
    sb = ramp2(nt, band.outputs[1], (.36, .22, .10, 1), (.68, .47, .24, 1))
    sand = mixc(nt, nz.outputs[0], sb.outputs[0], (.45, .30, .15, 1))
    vor = N(nt, "ShaderNodeTexVoronoi", Scale=1.6); L(nt, g.outputs["Position"], vor.inputs[0])
    peb = N(nt, "ShaderNodeMath", operation="LESS_THAN"); peb.inputs[1].default_value = 0.16; L(nt, vor.outputs["Distance"], peb.inputs[0])
    sand = mixc(nt, peb.outputs[0], sand, (.22, .18, .15, 1))
    # diorite: dark grey, salt-and-pepper grains, a few thin fractures
    rk = N(nt, "ShaderNodeTexNoise", Scale=0.6, Detail=8.0, Roughness=0.6); L(nt, g.outputs["Position"], rk.inputs[0])
    rock = ramp2(nt, rk.outputs[0], (.05, .055, .06, 1), (.16, .165, .17, 1), .35, .65).outputs[0]
    gr = N(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=2.0); L(nt, g.outputs["Position"], gr.inputs[0])
    grm = ramp2(nt, gr.outputs[0], (0, 0, 0, 1), (1, 1, 1, 1), .62, .66)
    rock = mixc(nt, grm.outputs[0], rock, (.42, .42, .40, 1))
    wp = N(nt, "ShaderNodeTexNoise", Scale=0.15, Detail=3.0); L(nt, g.outputs["Position"], wp.inputs[0])
    dis = N(nt, "ShaderNodeVectorMath", operation="SCALE"); dis.inputs["Scale"].default_value = 6.0; L(nt, wp.outputs["Color"], dis.inputs[0])
    pos = N(nt, "ShaderNodeVectorMath", operation="ADD"); L(nt, g.outputs["Position"], pos.inputs[0]); L(nt, dis.outputs[0], pos.inputs[1])
    cr = N(nt, "ShaderNodeTexVoronoi", Scale=0.07, feature="DISTANCE_TO_EDGE"); L(nt, pos.outputs[0], cr.inputs[0])
    crk = N(nt, "ShaderNodeMath", operation="LESS_THAN"); crk.inputs[1].default_value = 0.008; L(nt, cr.outputs["Distance"], crk.inputs[0])
    rock = mixc(nt, crk.outputs[0], rock, (.01, .01, .01, 1))
    L(nt, mixc(nt, edge.outputs[0], sand, rock), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92
    bm = N(nt, "ShaderNodeBump", Strength=0.5, Distance=0.15); L(nt, nz.outputs[0], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def bricks(nt, b):
    g = N(nt, "ShaderNodeNewGeometry"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, g.outputs["Position"], sep.inputs[0])
    # wrap around the shaft: (angle * r, z)
    at = N(nt, "ShaderNodeMath", operation="ARCTAN2")
    dx = N(nt, "ShaderNodeMath", operation="SUBTRACT"); dx.inputs[1].default_value = WX; L(nt, sep.outputs["X"], dx.inputs[0])
    dy = N(nt, "ShaderNodeMath", operation="SUBTRACT"); dy.inputs[1].default_value = WY; L(nt, sep.outputs["Y"], dy.inputs[0])
    L(nt, dy.outputs[0], at.inputs[0]); L(nt, dx.outputs[0], at.inputs[1])
    u = N(nt, "ShaderNodeMath", operation="MULTIPLY"); u.inputs[1].default_value = 1.4; L(nt, at.outputs[0], u.inputs[0])
    cmb = N(nt, "ShaderNodeCombineXYZ"); L(nt, u.outputs[0], cmb.inputs[0]); L(nt, sep.outputs["Z"], cmb.inputs[1])
    br = N(nt, "ShaderNodeTexBrick", Scale=2.2, **{"Mortar Size": 0.025, "Row Height": 0.32, "Brick Width": 0.7}); L(nt, cmb.outputs[0], br.inputs[0])
    br.inputs["Color1"].default_value = (.70, .62, .50, 1); br.inputs["Color2"].default_value = (.56, .49, .40, 1); br.inputs["Mortar"].default_value = (.32, .29, .25, 1)
    L(nt, br.outputs[0], b.inputs["Base Color"]); bm = N(nt, "ShaderNodeBump", Strength=0.6); L(nt, br.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
def water(nt, b):
    b.inputs["Base Color"].default_value = (0.02, 0.25, 0.70, 1); b.inputs["Roughness"].default_value = 0.45; b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Emission Color"].default_value = (0.05, 0.40, 1.0, 1); b.inputs["Emission Strength"].default_value = 1.6
    g = N(nt, "ShaderNodeNewGeometry"); nz = N(nt, "ShaderNodeTexNoise", Scale=1.5, Detail=4.0); L(nt, g.outputs["Position"], nz.inputs[0])
    bm = N(nt, "ShaderNodeBump", Strength=0.2); L(nt, nz.outputs[0], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])

WX, WY = 21.0, -8.0             # the well: ~21 m east and a little south of the Kaaba (illustrative)
M_MARBLE = mat("marble", marble); M_KISWA = mat("kiswa", kiswa); M_GOLD = mat("gold", gold)
M_STONE = mat("stone", flat((.86, .84, .80, 1), .5)); M_WALL = mat("wall", flat((.86, .84, .79, 1), .7))
M_SOIL = mat("soil", soil); M_BRICK = mat("brick", bricks); M_WATER = mat("water", water)

def box(name, loc, size, m=None):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if m: o.data.materials.append(m)
    return o
def cyl(name, r, depth, loc, m=None, rot=(0, 0, 0), v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    return o
def cut(o, cutter, solver="EXACT"):
    md = o.modifiers.new("bool", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = solver
    if hasattr(md, "material_mode"): md.material_mode = "INDEX"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cutter)
    for p in o.data.polygons: p.material_index = 0
    while len(o.data.materials) > 1: o.data.materials.pop(index=len(o.data.materials) - 1)

# ---------- the Kaaba (about 12 x 10.5 m, 13 m high) ----------
KH = 13.0
box("shadharwan", (0, 0, 0.25), (12.8, 11.3, 0.5), M_WALL)
box("kaaba", (0, 0, KH / 2 + 0.5), (12.0, 10.5, KH), M_KISWA)
box("hizam", (0, 0, KH * 0.72 + 0.5), (12.05, 10.55, 0.9), M_GOLD)
box("door", (2.0, -5.27, 4.6), (1.9, 0.06, 3.6), M_GOLD)

# ---------- ground with a section pit: the pit's back wall slices the shaft in half ----------
GD = 40.0                        # ground block depth
PX0, PX1, PY0, PY1, PZ = WX - 13, WX + 13, WY - 44, WY, -36.0
def pit(): return box("pit", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, PZ / 2 + 1), (PX1 - PX0, PY1 - PY0, -PZ + 2))
floor = box("floor", (0, 0, -0.15), (1600, 1600, 0.3), M_MARBLE); cut(floor, pit())
ground = box("ground", (0, 0, -GD / 2 - 0.3), (300, 300, GD - 0.6), M_SOIL); cut(ground, pit())
cut(ground, cyl("bore", 1.55, 31.2, (WX, WY, -15.6)))
LIN = 14.0                       # lining through the sand and gravel only
sh = cyl("lining", 1.55, LIN, (WX, WY, -LIN / 2), M_BRICK); cut(sh, cyl("in", 1.2, LIN + 2, (WX, WY, -LIN / 2))); cut(sh, pit())
rk = cyl("rockbore", 1.2, 31.0 - LIN, (WX, WY, -LIN - (31.0 - LIN) / 2))   # unlined bore in the rock: just leave the hole
bpy.data.objects.remove(rk)
cut(ground, cyl("bore2", 1.2, 31.0, (WX, WY, -15.5)))
wat = cyl("water", 1.21, 27.0, (WX, WY, -4.0 - 13.5), M_WATER); cut(wat, pit())
lip = cyl("lip", 1.75, 0.9, (WX, WY, 0.45), M_STONE); cut(lip, cyl("in2", 1.2, 2, (WX, WY, 0.45))); cut(lip, pit())

# ---------- arcades (two storeys of arches) around the courtyard ----------
def arcade(length):
    parts = []
    for lv in range(2):
        z0 = lv * 9.0
        w = box("arc", (0, 0, z0 + 4.5), (length, 3.0, 9.0), M_WALL)
        for i in range(int(length / 6)):
            x = -length / 2 + 3 + i * 6
            cut(w, box("o", (x, 0, z0 + 3.0), (4.0, 4, 5.0)), "MANIFOLD")
            cut(w, cyl("a", 2.0, 4, (x, 0, z0 + 5.5), rot=(math.pi / 2, 0, 0), v=32), "MANIFOLD")
        parts.append(w)
    parts.append(box("roof", (0, 0, 18.4), (length, 3.4, 0.8), M_WALL))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); return parts[0]
for (x, y, rot) in ((0, 66, 0), (0, -66, 0), (66, 0, math.pi / 2), (-66, 0, math.pi / 2)):
    a = arcade(126); a.location = (x, y, 0); a.rotation_euler = (0, 0, rot)

# ---------- the mountains around Makkah (illustrative ring of hills) ----------
import bmesh
from mathutils import noise
M_HILL = mat("hill", flat((.10, .065, .045, 1), .95))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=180, y_segments=180, size=1400)
for v in bm.verts:
    r = v.co.xy.length; k = max(0.0, min(1.0, (r - 260) / 500))
    v.co.z = -0.4 + k ** 1.3 * (60 + 170 * (noise.noise(v.co * 0.004) * .5 + .5)) * (0.55 + 0.45 * noise.noise(v.co * 0.015 + Vector((7, 3, 1))))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.xy.length < 240], context="VERTS")
me = bpy.data.meshes.new("hills"); bm.to_mesh(me); bm.free()
hills = bpy.data.objects.new("hills", me); S.collection.objects.link(hills); me.materials.append(M_HILL)
for p in me.polygons: p.use_smooth = True

# ---------- light ----------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
sky = N(nt, "ShaderNodeTexSky"); sky.sun_elevation = math.radians(40); sky.sun_rotation = math.radians(200)
bg = N(nt, "ShaderNodeBackground", Strength=0.22); out = N(nt, "ShaderNodeOutputWorld"); L(nt, sky.outputs[0], bg.inputs[0]); L(nt, bg.outputs[0], out.inputs[0])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(25)))
sun = bpy.context.object; sun.data.energy = 3.2; sun.data.angle = math.radians(2); sun.data.color = (1, .95, .87)
# soft fill into the pit so the section reads
bpy.ops.object.light_add(type="AREA", location=(WX, WY - 34, -12)); fill = bpy.context.object
fill.data.energy = 12000; fill.data.size = 20; fill.data.color = (1, .96, .9)
fill.rotation_euler = (Vector((WX, WY, -16)) - fill.location).to_track_quat("-Z", "Y").to_euler()

# ---------- camera: high over the courtyard, then down and round to the section ----------
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 24
bpy.ops.object.empty_add(location=(0, 0, 0)); tgt = bpy.context.object
con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
KEYS = [  # frame, camera position, target
    (1,   (WX + 24, WY - 80, 72), (WX - 12, WY + 8, 0)),
    (55,  (WX + 10, WY - 60, 34), (WX - 2, WY + 2, -6)),
    (115, (WX + 2,  WY - 40, -4), (WX, WY, -15)),
    (150, (WX,      WY - 40, -12), (WX, WY, -16.5)),
]
for f, p, t in KEYS:
    cam.location = p; cam.keyframe_insert("location", frame=f); tgt.location = t; tgt.keyframe_insert("location", frame=f)
for o in (cam, tgt):
    ad = o.animation_data.action
    fcs = ad.fcurves if hasattr(ad, "fcurves") else [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "AUTO"
S.frame_start, S.frame_end = 1, 150

if ":" in FR:
    a, b = map(int, FR.split(":")); S.frame_start, S.frame_end = a, b; S.render.filepath = OUT; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 92
    bpy.ops.render.render(animation=True)
else:
    for f in FR.split(","):
        S.frame_set(int(f)); S.render.filepath = OUT.replace(".png", f"_{f}.png"); bpy.ops.render.render(write_still=True)
print("done")
