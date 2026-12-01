"""Inside the Kaaba: the night exterior, on "Masjid al-Haram" by Mostafa 1001 (Fab, CC-BY), release model-haram/kaaba.blend.
Adds the teak staircase at the door (SPA: 5.65 m long, 4.80 m high, 1.88 m wide; door ~2.25 m above the mataf).
Model units: 1 unit = 6 m. Mataf z=0.282; Kaaba door face y=-24.26, door centre x~-0.95.
"""
import bpy, math
from mathutils import Vector

U = 1 / 6.0
Z0 = 0.282
FACE_Y = -24.26
DOOR_X = -0.94
DOOR_Z = Z0 + 2.25 * U
KC = Vector((-0.52, -23.26, Z0))

def open_model(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    S = bpy.context.scene
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == "SUBSURF": m.render_levels = 0; m.levels = 0
    for o in list(S.objects):
        if o.type == "CAMERA": bpy.data.objects.remove(o)
    return S

def night(S, sky=0.10):
    bg = next((n for n in S.world.node_tree.nodes if n.bl_idname == "ShaderNodeBackground"), None)
    nt = S.world.node_tree
    if bg:
        src = bg.inputs[0].links[0].from_socket if bg.inputs[0].is_linked else None
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
        mul.inputs[7].default_value = (.12, .2, .55, 1)
        if src: nt.links.new(src, mul.inputs[6])
        else: mul.inputs[6].default_value = bg.inputs[0].default_value
        nt.links.new(mul.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = sky
    fm = bpy.data.materials.get("fog")
    if fm:
        for n in fm.node_tree.nodes:
            if n.bl_idname == "ShaderNodeVolumePrincipled": n.inputs["Density"].default_value = 0.004; n.inputs["Color"].default_value = (.35, .45, .7, 1)
    # floodlights over the mataf, warm, and a soft cool fill
    lights = []
    for i, (x, y) in enumerate([(-12, -40), (12, -36), (-14, -8), (14, -10), (0, 2), (0, -46)]):
        bpy.ops.object.light_add(type="AREA", location=(x, y, 16)); l = bpy.context.object
        l.data.energy = 700; l.data.size = 6; l.data.color = (1, .86, .66)
        l.rotation_euler = (KC + Vector((0, 0, 1)) - l.location).to_track_quat("-Z", "Y").to_euler(); lights.append(l)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(35), 0, math.radians(200))); s = bpy.context.object
    s.data.energy = 0.25; s.data.color = (.55, .65, 1.0); lights.append(s)
    return lights

def mat(name, f):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; f(m.node_tree, b); return m
def teak(nt, b):
    g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (90, 90, 4)
    nt.links.new(g.outputs["Position"], mp.inputs[0]); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 8
    nt.links.new(mp.outputs[0], nz.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(nz.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].color = (.06, .022, .008, 1); r.color_ramp.elements[1].color = (.16, .065, .025, 1)
    nt.links.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .3; b.inputs["Coat Weight"].default_value = .5
    # a diamond lattice relief on the side panels
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 60; v.inputs["Randomness"].default_value = 0
    nt.links.new(g.outputs["Position"], v.inputs[0]); bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 1.0
    nt.links.new(v.outputs["Distance"], bm.inputs["Height"]); nt.links.new(bm.outputs[0], b.inputs["Normal"])
def goldf(nt, b): b.inputs["Base Color"].default_value = (1, .72, .3, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .25
def greenf(nt, b): b.inputs["Base Color"].default_value = (.02, .18, .07, 1); b.inputs["Roughness"].default_value = .5
def lampf(nt, b): b.inputs["Base Color"].default_value = (1, .95, .8, 1); b.inputs["Emission Color"].default_value = (1, .9, .7, 1); b.inputs["Emission Strength"].default_value = 12

def box(name, c, s, m):
    bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.name = name; o.scale = (s[0] / 2, s[1] / 2, s[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); return o

def staircase():
    """teak staircase in front of the door (model units). Steps rise to the door sill; a canopy over the top platform."""
    T = mat("st_teak", teak); G = mat("st_gold", goldf); Gr = mat("st_green", greenf); Lm = mat("st_lamp", lampf)
    L, W, H, sill = 5.65 * U, 2.9 * U, max(4.80, SILL_M + 3.1) * U, SILL_M * U
    x = DOOR_X; y1 = FACE_Y - .014; y0 = y1 - L
    parts = []
    plat = 1.1 * U
    n = 12; run = (L - plat) / n
    for i in range(n):
        z = Z0 + (i + 1) * sill / (n + 1)
        parts.append(box(f"st_step{i}", (x, y0 + (i + .5) * run, (Z0 + z) / 2), (W - .02 * U * 6, run, z - Z0), T))
    parts.append(box("st_platform", (x, y1 - plat / 2, (Z0 + sill + Z0) / 2), (W, plat, sill), T))
    # side panels (as stepped walls slightly higher than the steps), gold top rails
    for sx in (-1, 1):
        for i in range(n + 1):
            z = Z0 + (i + 1) * sill / (n + 1) + .9 * U
            yy = y0 + (i + .5) * run if i < n else y1 - plat / 2; ln = run if i < n else plat
            parts.append(box(f"st_side{sx}{i}", (x + sx * W / 2, yy, (Z0 + z) / 2), (.12 * U, ln, z - Z0), T))
        parts.append(box(f"st_rail{sx}", (x + sx * W / 2, (y0 + y1) / 2, Z0 + sill + .95 * U), (.14 * U, .04, .1 * U), G))
    # canopy over the platform: four posts and a green roof with a gold rim, a light underneath
    for sx in (-1, 1):
        for yy in (y1 - plat + .05 * U, y1 - .05 * U):
            parts.append(box("st_post", (x + sx * (W / 2 - .06 * U), yy, Z0 + sill + (H - sill) / 2), (.1 * U, .1 * U, H - sill), G))
    parts.append(box("st_roof", (x, y1 - plat / 2, Z0 + H), (W + .2 * U, plat + .2 * U, .25 * U), Gr))
    parts.append(box("st_roofrim", (x, y1 - plat / 2, Z0 + H - .16 * U), (W + .24 * U, plat + .24 * U, .08 * U), G))
    parts.append(box("st_light", (x, y1 - plat / 2, Z0 + H - .24 * U), (W * .6, plat * .5, .04 * U), Lm))
    bpy.ops.object.light_add(type="AREA", location=(x, y1 - plat / 2, Z0 + H - .3 * U)); l = bpy.context.object; l.data.energy = 25; l.data.size = .2
    l.rotation_euler = (0, 0, 0); parts.append(l)
    return parts

SILL_M = 2.25                 # set by door(): the model's own door sill, in metres above the mataf
def door():
    """Fit the staircase to the model's own door: its front face and the top of its bottom frame (the sill).
    The model's door sits lower than the real one; the staircase is sized to it so the two meet (illustration)."""
    global SILL_M
    S = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = S.ray_cast(dg, Vector((DOOR_X, FACE_Y - 6, Z0 + .22)), Vector((0, 1, 0)))
    fy = loc.y if hit else FACE_Y
    sill = None
    for i in range(60):                              # walk up the door's frame until the ray goes past it into the recess
        z = .40 + i * .004; h, l, *_ = S.ray_cast(dg, Vector((DOOR_X, FACE_Y - 6, z)), Vector((0, 1, 0)))
        if h and l.y > fy + .02 and z > .48: sill = z; break
    SILL_M = ((sill or .52) - Z0) * 6
    return [], fy
