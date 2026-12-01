"""Inside the Kaaba: the interior scene, built procedurally in metres (an illustration, not a survey).
Sources for what is shown: Saudipedia (inner size 10.15 x 8.10 m; three wooden pillars; runner between them with gifts;
nine marble plaques; silk on walls and ceiling; Bab al-Tawbah in the north-east corner, leading to the roof),
Makkah newspaper (pillars ~44 cm across, three collars each), Al Jazeera (marble floor and walls, green inner kiswah).
Lamps: "Arabian Hanging Lamps" by cha (Sketchfab, CC-BY), release asset model-lamps/arabian_hanging_lamps.glb.
x: east(+)  y: north(+)  z: up; interior floor z=0, mataf z=-2.2.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

LAMPS_GLB = os.environ.get("LAMPS_GLB", "/home/claude/kaaba_in/lamps.glb")
IX, IY, IH = 8.10, 10.15, 9.0          # inner size
WT = 1.45                              # wall thickness
MATAF = -2.2
OX, OY = IX / 2 + WT, IY / 2 + WT      # outer half sizes
TOP = MATAF + 13.1

def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0]); build(nt, b); return m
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
def M_(nt, op, a, b=None):
    m = N(nt, "ShaderNodeMath", operation=op)
    for s, v in ((m.inputs[0], a), (m.inputs[1], b)):
        if v is None: continue
        if isinstance(v, (int, float)): s.default_value = v
        else: L(nt, v, s)
    return m.outputs[0]
def pos(nt):
    return N(nt, "ShaderNodeNewGeometry").outputs["Position"]

# ---------------- materials ----------------
def marble(nt, b, base=(.86, .85, .82, 1), vein=(.55, .55, .56, 1), tile=0.0, rough=.12):
    P = pos(nt); nz = N(nt, "ShaderNodeTexNoise", Scale=0.9, Detail=12.0, Distortion=2.4); L(nt, P, nz.inputs[0])
    w = N(nt, "ShaderNodeTexWave", Scale=0.35, Distortion=9.0, Detail=6.0); L(nt, P, w.inputs[0])
    v = ramp2(nt, w.outputs[1], (1, 1, 1, 1), (0, 0, 0, 1), .0, .07)
    col = mixc(nt, .35, base, nz.outputs[1], "OVERLAY")
    bw = N(nt, "ShaderNodeRGBToBW"); L(nt, v.outputs[0], bw.inputs[0])
    col = mixc(nt, M_(nt, "MULTIPLY", M_(nt, "SUBTRACT", 1.0, bw.outputs[0]), .55), col, vein)
    if tile:
        br = N(nt, "ShaderNodeTexBrick", Scale=1 / tile, **{"Mortar Size": 0.004, "Bias": 0.0, "Brick Width": 1.0, "Row Height": 1.0}, offset=0.0)
        L(nt, P, br.inputs[0]); br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.97, .97, .97, 1); br.inputs["Mortar"].default_value = (.62, .62, .62, 1)
        col = mixc(nt, 1.0, col, br.outputs[0], "MULTIPLY")
    L(nt, col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .6
def silk(nt, b):
    """green silk with gold zigzag bands and diamonds (pattern only; the real lining also carries embroidered text)"""
    g = N(nt, "ShaderNodeNewGeometry"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, g.outputs["Position"], sep.inputs[0])
    # horizontal coordinate along the wall: x+y works for all four walls
    u = M_(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]); z = sep.outputs["Z"]
    period, amp, band = 0.9, 0.32, 1.05
    tri = M_(nt, "MULTIPLY", M_(nt, "ABSOLUTE", M_(nt, "SUBTRACT", M_(nt, "FRACT", M_(nt, "DIVIDE", u, period)), 0.5)), 2 * amp * 2)
    zz = M_(nt, "SUBTRACT", z, tri)
    ph = M_(nt, "FRACT", M_(nt, "DIVIDE", zz, band))
    line = M_(nt, "LESS_THAN", M_(nt, "ABSOLUTE", M_(nt, "SUBTRACT", ph, 0.5)), 0.035)
    # small diamonds between the bands
    cu = M_(nt, "ABSOLUTE", M_(nt, "SUBTRACT", M_(nt, "FRACT", M_(nt, "DIVIDE", u, period)), 0.5))
    cz = M_(nt, "ABSOLUTE", M_(nt, "SUBTRACT", ph, 0.0))
    cz = M_(nt, "MINIMUM", cz, M_(nt, "SUBTRACT", 1.0, cz))
    dia = M_(nt, "LESS_THAN", M_(nt, "ADD", M_(nt, "MULTIPLY", cu, 1.0), M_(nt, "MULTIPLY", cz, 1.6)), 0.10)
    dia = M_(nt, "SUBTRACT", dia, M_(nt, "LESS_THAN", M_(nt, "ADD", M_(nt, "MULTIPLY", cu, 1.0), M_(nt, "MULTIPLY", cz, 1.6)), 0.065))
    gold = M_(nt, "MAXIMUM", line, dia)
    sheen = N(nt, "ShaderNodeTexNoise", Scale=40.0, Detail=2.0); L(nt, g.outputs["Position"], sheen.inputs[0])
    green = mixc(nt, .15, (.012, .16, .06, 1), sheen.outputs[1], "OVERLAY")
    L(nt, mixc(nt, gold, green, (.78, .58, .22, 1)), b.inputs["Base Color"])
    L(nt, gold, b.inputs["Metallic"]); b.inputs["Roughness"].default_value = .45
    b.inputs["Sheen Weight"].default_value = .6; b.inputs["Sheen Tint"].default_value = (.6, 1, .7, 1)
SILK_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex", "silk.png")
def silk_text(nt, b, TW=2.4, TH=1.2):
    """the inner kiswah: green silk with gold bands carrying the Shahada and the name of Allah (tex/silk.png, from make_silk.py).
    u runs to the right of a viewer standing in the room: u = P . (N x up)"""
    g = N(nt, "ShaderNodeNewGeometry")
    r = N(nt, "ShaderNodeVectorMath", operation="CROSS_PRODUCT"); L(nt, g.outputs["True Normal"], r.inputs[0]); r.inputs[1].default_value = (0, 0, 1)
    u = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(nt, g.outputs["Position"], u.inputs[0]); L(nt, r.outputs[0], u.inputs[1])
    sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, g.outputs["Position"], sep.inputs[0])
    uv = N(nt, "ShaderNodeCombineXYZ"); L(nt, M_(nt, "DIVIDE", u.outputs["Value"], TW), uv.inputs[0]); L(nt, M_(nt, "DIVIDE", M_(nt, "SUBTRACT", sep.outputs["Z"], 4.4), TH), uv.inputs[1])
    im = N(nt, "ShaderNodeTexImage"); im.image = bpy.data.images.load(SILK_TEX, check_existing=True); im.extension = "REPEAT"; im.interpolation = "Cubic"
    L(nt, uv.outputs[0], im.inputs[0]); L(nt, im.outputs["Color"], b.inputs["Base Color"])
    # gold lines and letters a little metallic and shinier than the silk
    bw = N(nt, "ShaderNodeRGBToBW"); L(nt, im.outputs["Color"], bw.inputs[0]); k = M_(nt, "GREATER_THAN", bw.outputs[0], .45)
    L(nt, M_(nt, "MULTIPLY", k, .6), b.inputs["Metallic"]); L(nt, M_(nt, "SUBTRACT", .5, M_(nt, "MULTIPLY", k, .25)), b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = .5; b.inputs["Sheen Tint"].default_value = (.6, 1, .7, 1)
    bm = N(nt, "ShaderNodeBump", Strength=.25, Distance=.004); L(nt, k, bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def teak(nt, b):
    P = pos(nt); mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (18, 18, .6); L(nt, P, mp.inputs[0])
    nz = N(nt, "ShaderNodeTexNoise", Scale=1.2, Detail=8.0, Distortion=1.5); L(nt, mp.outputs[0], nz.inputs[0])
    L(nt, ramp2(nt, nz.outputs[0], (.10, .035, .015, 1), (.24, .10, .045, 1), .3, .7).outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .22; b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .1
def old_wood(nt, b):
    P = pos(nt); mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (10, 10, .5); L(nt, P, mp.inputs[0])
    nz = N(nt, "ShaderNodeTexNoise", Scale=2.0, Detail=12.0, Distortion=3.0); L(nt, mp.outputs[0], nz.inputs[0])
    cr = N(nt, "ShaderNodeTexVoronoi", Scale=2.2, feature="DISTANCE_TO_EDGE"); L(nt, mp.outputs[0], cr.inputs[0])
    col = mixc(nt, M_(nt, "LESS_THAN", cr.outputs["Distance"], .07), ramp2(nt, nz.outputs[0], (.025, .018, .014, 1), (.13, .08, .05, 1), .35, .7).outputs[0], (.01, .008, .006, 1))
    L(nt, col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8
    hh = M_(nt, "ADD", nz.outputs[0], M_(nt, "MULTIPLY", M_(nt, "LESS_THAN", cr.outputs["Distance"], .07), -.6))
    bm = N(nt, "ShaderNodeBump", Strength=1.0, Distance=.03); L(nt, hh, bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def gold(nt, b, rough=.22):
    b.inputs["Base Color"].default_value = (1.0, .72, .28, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = rough
def gold_lattice(nt, b):
    """gold with a raised geometric (star) lattice"""
    g = N(nt, "ShaderNodeTexCoord"); mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7, 7, 7); L(nt, g.outputs["Object"], mp.inputs[0])
    v1 = N(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v1.inputs["Randomness"].default_value = 0.0; L(nt, mp.outputs[0], v1.inputs[0])
    w = N(nt, "ShaderNodeTexWave", wave_type="RINGS", Scale=3.0); L(nt, mp.outputs[0], w.inputs[0])
    h = M_(nt, "LESS_THAN", v1.outputs["Distance"], .06)
    b.inputs["Base Color"].default_value = (1.0, .70, .26, 1); b.inputs["Metallic"].default_value = 1.0
    L(nt, M_(nt, "ADD", M_(nt, "MULTIPLY", h, -.12), .3), b.inputs["Roughness"])
    bm = N(nt, "ShaderNodeBump", Strength=1.0, Distance=.01); L(nt, h, bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def kiswa(nt, b):
    P = pos(nt); w = N(nt, "ShaderNodeTexWave", Scale=1.6, Distortion=4.0, wave_type="RINGS"); L(nt, P, w.inputs[0])
    b.inputs["Base Color"].default_value = (.006, .006, .006, 1); b.inputs["Roughness"].default_value = .55
    b.inputs["Sheen Weight"].default_value = .3; b.inputs["Sheen Tint"].default_value = (.5, .5, .5, 1)
    bm = N(nt, "ShaderNodeBump", Strength=.15); L(nt, w.outputs[1], bm.inputs["Height"]); L(nt, bm.outputs[0], b.inputs["Normal"])
def flat(col, rough=.5, metal=0.0, emit=0.0, ecol=None):
    def f(nt, b):
        b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if emit: b.inputs["Emission Color"].default_value = ecol or col; b.inputs["Emission Strength"].default_value = emit
    return f
def beam_light(nt, b):
    """a soft column of light: emission mixed with transparency; strength set per frame (value node "beam")"""
    nt.nodes.clear(); out = N(nt, "ShaderNodeOutputMaterial")
    em = N(nt, "ShaderNodeEmission", Strength=2.2); em.inputs[0].default_value = (1.0, .80, .42, 1)
    tr = N(nt, "ShaderNodeBsdfTransparent")
    v = N(nt, "ShaderNodeValue"); v.name = "beam"; v.outputs[0].default_value = 0.0
    fac = M_(nt, "MULTIPLY", v.outputs[0], 0.4)
    mx = N(nt, "ShaderNodeMixShader"); L(nt, fac, mx.inputs[0]); L(nt, tr.outputs[0], mx.inputs[1]); L(nt, em.outputs[0], mx.inputs[2]); L(nt, mx.outputs[0], out.inputs[0])

def build_materials():
    G = {}
    G["floor"] = mat("k_floor", lambda nt, b: marble(nt, b, tile=1.2, rough=.08))
    G["wallm"] = mat("k_wallm", lambda nt, b: marble(nt, b, base=(.82, .80, .76, 1), rough=.15))
    G["trim"] = mat("k_trim", flat((.07, .07, .075, 1), .15))
    G["plaque"] = mat("k_plaque", lambda nt, b: marble(nt, b, base=(.90, .89, .86, 1), vein=(.7, .68, .62, 1), rough=.1))
    G["silk"] = mat("k_silk", silk_text); G["silk_ceil"] = mat("k_silk_ceil", silk)
    G["teak"] = mat("k_teak", teak); G["oldwood"] = mat("k_oldwood", old_wood)
    G["gold"] = mat("k_gold", gold); G["lattice"] = mat("k_lattice", gold_lattice)
    G["brass"] = mat("k_brass", lambda nt, b: gold(nt, b, .35))
    G["dia"] = mat("k_dia", flat((.55, .32, .08, 1), .45, 1.0))
    G["kiswa"] = mat("k_kiswa", kiswa); G["mataf"] = mat("k_mataf", lambda nt, b: marble(nt, b, base=(.9, .9, .88, 1), tile=1.0, rough=.2))
    G["stone"] = mat("k_stone", flat((.55, .52, .47, 1), .8))
    G["roofm"] = mat("k_roofm", lambda nt, b: marble(nt, b, base=(.80, .80, .79, 1), tile=1.0, rough=.25)); G["dark"] = mat("k_dark", flat((.012, .012, .014, 1), .6))
    G["glass"] = mat("k_glass", lambda nt, b: (setattr(b.inputs["Transmission Weight"], "default_value", 1.0), setattr(b.inputs["Roughness"], "default_value", .02),
                                              setattr(b.inputs["Base Color"], "default_value", (1, .9, .7, 1)), setattr(b.inputs["Alpha"], "default_value", .15)))
    G["edge"] = mat("k_edge", flat((1, .75, .35, 1), .3, 0, 25.0, (1, .7, .3, 1)))
    G["beam"] = mat("k_beam", beam_light)
    return G

# ---------------- geometry helpers ----------------
def box(name, c, s, m=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.name = name; o.scale = (s[0] / 2, s[1] / 2, s[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if m: o.data.materials.append(m)
    if bevel: md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 2
    return o
def cyl(name, r, d, c, m=None, v=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=c, vertices=v, rotation=rot); o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def cut(o, cutter):
    md = o.modifiers.new("b", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cutter)
def onlymat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0

def build(G):
    S = bpy.context.scene; objs = {}
    # mataf around the Kaaba
    box("k_mataf", (0, 0, MATAF - .1), (160, 160, .2), G["mataf"])
    # walls: an outer shell (kiswa) and inner faces (marble below, silk above)
    shell = box("k_shell", (0, 0, (MATAF + TOP) / 2), (2 * OX, 2 * OY, TOP - MATAF), G["kiswa"])
    cut(shell, box("in", (0, 0, (0 + TOP + 5) / 2), (IX, IY, TOP + 5)))
    door = box("door_cut", (OX - WT / 2, -1.0, 3.18 / 2), (WT + .4, 1.71, 3.18)); cut(shell, door)
    objs["shell"] = shell
    # gold band (hizam) outside, at about two thirds of the height
    hz = box("k_hizam", (0, 0, MATAF + 13.1 * .68), (2 * OX + .04, 2 * OY + .04, .95), G["gold"]); cut(hz, box("in2", (0, 0, MATAF + 9), (2 * OX - .2, 2 * OY - .2, 3)))
    # inner wall linings
    def lining(name, z0, z1, m, inset):
        o = box(name, (0, 0, (z0 + z1) / 2), (IX - 0.0, IY - 0.0, z1 - z0), m); cut(o, box("c", (0, 0, (z0 + z1) / 2), (IX - 2 * inset, IY - 2 * inset, z1 - z0 + 1)))
        cut(o, box("dc", (IX / 2, -1.0, 3.18 / 2), (1.0, 1.71, 3.18))); return o
    objs["marble"] = lining("k_wall_marble", 0.0, 4.4, G["wallm"], .03)
    objs["trim"] = lining("k_wall_trim", 0.0, .32, G["trim"], .05)
    objs["silk"] = lining("k_wall_silk", 4.4, IH, G["silk"], .02)
    box("k_floor", (0, 0, .015), (IX - .02, IY - .02, .03), G["floor"])
    # nine marble plaques
    for i, (x, y, rz) in enumerate([(-IX / 2 + .06, -3, math.pi / 2), (-IX / 2 + .06, 0, math.pi / 2), (-IX / 2 + .06, 3, math.pi / 2),
                                    (-2, -IY / 2 + .06, 0), (0.6, -IY / 2 + .06, 0), (-2, IY / 2 - .06, 0), (0.2, IY / 2 - .06, 0),
                                    (IX / 2 - .06, -3.2, math.pi / 2), (IX / 2 - .06, 1.2, math.pi / 2)]):
        p = box(f"k_plaque{i}", (x, y, 2.6), (1.3, .05, .8), G["plaque"]); p.rotation_euler.z = rz
        f = box(f"k_plaquef{i}", (x, y, 2.6), (1.42, .03, .92), G["brass"]); f.rotation_euler.z = rz
    # ceiling: silk with wooden joists; it is hidden for the views from above
    ceil = box("k_ceiling", (0, 0, IH + .1), (IX, IY, .2), G["silk_ceil"]); objs["ceiling"] = [ceil]
    for i in range(7):
        objs["ceiling"].append(box(f"k_joist{i}", (-IX / 2 + (i + .5) * IX / 7, 0, IH - .12), (.18, IY, .24), G["teak"]))
    # the roof (marble) and the small room over the stair, with a door onto the roof
    roof = [box("k_roof", (0, 0, TOP - .15), (IX + .02, IY + .02, .3), G["roofm"])]
    rc = box("k_roofrim", (0, 0, TOP + .15), (2 * OX, 2 * OY, .3), G["roofm"]); cut(rc, box("rr", (0, 0, TOP + .15), (2 * OX - .5, 2 * OY - .5, 1))); roof.append(rc)
    hx, hy = IX / 2 - .85, IY / 2 - .85
    roof.append(box("k_hatch", (hx, hy, TOP + 1.1), (1.7, 1.7, 2.2), G["roofm"]))
    roof.append(box("k_hatch_top", (hx, hy, TOP + 2.25), (1.85, 1.85, .12), G["roofm"]))
    roof.append(box("k_hatch_door", (hx, hy - .86, TOP + .95), (.8, .04, 1.8), G["teak"]))
    roof.append(box("k_hatch_frame", (hx, hy - .855, TOP + .95), (.92, .03, 1.92), G["gold"]))
    objs["roof"] = roof
    # three pillars (north-south line), with base, three collars and a top block
    objs["pillars"] = []
    for j, y in enumerate((-3.4, 0.0, 3.4)):
        parts = [cyl(f"k_pillar{j}", .22, IH, (0, y, IH / 2), G["teak"]), box(f"k_base{j}", (0, y, .3), (.72, .72, .6), G["teak"], .03),
                 box(f"k_cap{j}", (0, y, IH - .35), (.6, .6, .5), G["teak"], .02)]
        for k, z in enumerate((1.6, 3.6, 5.6)):
            t = cyl(f"k_collar{j}{k}", .245, .16, (0, y, z), G["brass"])
            parts.append(t)
        objs["pillars"].append(parts)
    # the runner between the pillars, from the south wall to the north wall, with the gifts (lamps) hanging from it
    objs["runner"] = box("k_runner", (0, 0, 6.6), (.14, IY, .14), G["brass"])
    # Bab al-Tawbah: the stair room in the north-east corner, its golden door facing the room
    ex0, ey0 = IX / 2 - 1.7, IY / 2 - 1.7
    room = box("k_stairroom", (ex0 + .85, ey0 + .85, IH / 2), (1.7, 1.7, IH), G["wallm"])
    cut(room, box("rc", (ex0 + .85, ey0 + .85, IH / 2), (1.5, 1.5, IH + 1)))
    cut(room, box("rd", (ex0 + .85, ey0, 1.35), (1.05, .6, 2.7)))
    sk = box("k_stairsilk", (ex0 + .85, ey0 + .85, (4.4 + IH) / 2), (1.72, 1.72, IH - 4.4), G["silk"]); cut(sk, box("sc", (ex0 + .85, ey0 + .85, IH / 2), (1.68, 1.68, IH + 1)))
    objs["stairroom"] = [room, sk]
    cxd, yd = ex0 + .85, ey0 - .03
    tdoor = box("k_tawbah", (cxd, yd, 1.35), (1.05, .06, 2.7), G["gold"])
    fr = box("k_tawbah_fr", (cxd, yd + .01, 1.35), (1.3, .07, 2.95), G["gold"]); cut(fr, box("fc", (cxd, yd, 1.35), (1.05, .5, 2.7)))
    parts = [tdoor, fr, box("k_tawbah_mid", (cxd, yd - .04, 1.35), (.04, .03, 2.7), G["gold"])]
    # raised panels: each leaf has a border and a grid of diamond bosses with round studs between them
    for sx in (-1, 1):
        lx = cxd + sx * .2625
        for (z0, z1) in ((.12, .62), (.74, 2.05), (2.17, 2.58)):
            pz = (z0 + z1) / 2; ph = z1 - z0
            parts.append(box("k_tw_panel", (lx, yd - .035, pz), (.44, .02, ph), G["lattice"]))
            pf = box("k_tw_pf", (lx, yd - .045, pz), (.47, .025, ph + .03), G["brass"]); cut(pf, box("pc", (lx, yd - .045, pz), (.41, .2, ph - .03))); parts.append(pf)
            nx, nz = 3, max(1, round(ph / .16))
            for i in range(nx):
                for j in range(nz):
                    d = box("k_tw_dia", (lx + (i - (nx - 1) / 2) * .13, yd - .07, z0 + (j + .5) * ph / nz), (.1, .05, .1), G["dia"])
                    d.rotation_euler.y = math.pi / 4; parts.append(d)
    objs["tawbah"] = parts
    # the stair inside, drawn as a glowing spiral in a glass shaft (illustrative; shown only in its own shot)
    st = []
    cx, cy = ex0 + .85, ey0 + .85
    NS = 56
    for i in range(NS):
        a = i * 0.42; z = .2 + i * (TOP - .1) / NS
        s = box(f"k_step{i}", (cx + .35 * math.cos(a), cy + .35 * math.sin(a), z), (.62, .2, .04), G["edge"]); s.rotation_euler.z = a
        st.append(s)
    st.append(cyl("k_stair_post", .05, TOP, (cx, cy, TOP / 2), G["edge"]))
    glass = box("k_stair_glass", (cx, cy, TOP / 2), (1.5, 1.5, TOP), G["glass"]); st.append(glass)
    for dx in (-.75, .75):
        for dy in (-.75, .75): st.append(box("k_gedge", (cx + dx, cy + dy, TOP / 2), (.025, .025, TOP), G["gold"]))
    objs["stair"] = st
    # six columns of light: the House on six pillars (two rows of three)
    objs["beams"] = [cyl(f"k_beam{i}", .2, IH, (x, y, IH / 2), G["beam"], 32) for i, (x, y) in enumerate([(x, y) for x in (-1.5, 1.5) for y in (-3.4, 0, 3.4)])]
    # the old pillar, on its own stage far from the room
    objs["old"] = [cyl("k_oldpillar", .24, 4.2, (60, 0, 2.6), G["oldwood"]), box("k_oldbase", (60, 0, .25), (.8, .8, .5), G["oldwood"], .02),
                   box("k_plinth", (60, 0, -.1), (2.4, 2.4, .3), G["stone"]), box("k_stage", (60, 0, -.3), (40, 40, .2), G["dark"])]
    return objs

def add_lamps(G):
    bpy.ops.import_scene.gltf(filepath=LAMPS_GLB)
    roots = [o for o in bpy.context.selected_objects if o.parent is None]
    meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    # each lamp: centre it in x/y, top at z=0, then place copies under the runner
    lamps = []
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.select_set(False)
        vs = [v.co for v in o.data.vertices]; cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs); top = max(v.z for v in vs)
        for v in o.data.vertices: v.co.x -= cx; v.co.y -= cy; v.co.z -= top
        lamps.append(o)
    for r in roots:
        if r.type != "MESH": bpy.data.objects.remove(r)
    spots = [(-.0, -4.6), (0, -1.7), (0, 1.7), (0, 4.4), (0, -2.9), (0, 2.6), (0, -.8), (0, .9)]
    placed = []
    for i, (x, y) in enumerate(spots):
        src = lamps[i % len(lamps)]
        o = src if i < len(lamps) else src.copy()
        if o is not src: o.data = src.data; bpy.context.scene.collection.objects.link(o)
        o.location = (x + (.18 if i % 2 else -.18), y, 6.55); o.scale = (1.15, 1.15, 1.15); o.rotation_euler.z = i * 1.3
        placed.append(o)
        bpy.ops.object.light_add(type="POINT", location=(o.location.x, o.location.y, 6.55 - 1.5)); l = bpy.context.object; l.data.energy = 40; l.data.color = (1, .78, .45); l.data.shadow_soft_size = .15
        placed.append(l)
    return placed
