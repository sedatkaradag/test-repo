"""Inside the Kaaba: 3D plates. Two scenes, chosen by the frame's time:
  exterior (night, Haram model + teak staircase): before k02 and from k12 on;  interior (procedural room): k02 .. k11.
python3 render.py -- <out_dir> <first_frame> <last_frame> [res_pct=66.6667] [samples=16]
env: HARAM_BLEND (kaaba.blend), LAMPS_GLB (arabian_hanging_lamps.glb), ZZ_FRAMES=f1,f2 (only these), ZZ_PROJ=file.json (screen points, no render)
"""
import bpy, sys, os, json, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kin_scene as KI, kout_scene as KO

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, F0, F1 = argv[0], int(argv[1]), int(argv[2])
PCT = float(argv[3]) if len(argv) > 3 else 66.6667
SPP = int(argv[4]) if len(argv) > 4 else 16
FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json")))
LN = {l["id"]: l for l in TL["lines"]}
def T(k): return LN[k]["t0"]
def E(k): return LN[k]["t1"]
IN0, IN1 = T("k02"), T("k12")                    # interior span
ROOF = 2.7                                       # into k11: cut from the stair to the roof
os.makedirs(OUT, exist_ok=True)
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)

def setup_render(S):
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SPP; S.cycles.use_denoising = True
    S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.04
    S.render.use_simplify = True; S.cycles.texture_limit_render = "2048"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = round(1080 * PCT / 200) * 2, round(1920 * PCT / 200) * 2, 100
    S.render.use_persistent_data = True; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93
    S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 3; S.cycles.transmission_bounces = 4; S.cycles.volume_bounces = 0
    bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 3000
    return cam

def aim(cam, p, t, lens):
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens

def path(keys, t):
    """keys: [(t, pos, target, lens)], eased between consecutive keys"""
    for (t0, p0, a0, l0), (t1, p1, a1, l1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = smooth((t - t0) / (t1 - t0)) if t1 - t0 < 1.5 else 0.5 - 0.5 * math.cos(math.pi * (t - t0) / (t1 - t0))
            return p0.lerp(p1, k), a0.lerp(a1, k), l0 + (l1 - l0) * k
    k = keys[0] if t < keys[0][0] else keys[-1]
    return k[1], k[2], k[3]

# ======================= interior =======================
def V(x, y, z): return Vector((x, y, z))
def interior_shots():
    FS = (T("k09") + 11.0 - T("k08")) / (T("k10") - T("k08"))      # "In those days ..."
    return [  # (t0, t1, keys relative: list of (fraction, pos, target, lens)), hide ceiling?, stage
        ("k02", IN0, T("k03"), [(0, V(5, -7, 24), V(0, 0, 0), 22), (1, V(3.2, -4.6, 15.5), V(0, 0, 0), 22)], True),
        ("k03", T("k03"), T("k04"), [(0, V(3.0, -2.2, 1.15), V(-2.6, 5.07, 1.3), 18), (1, V(2.8, -1.8, 1.7), V(-2.4, 5.07, 6.6), 18)], False),
        ("k04", T("k04"), T("k05"), [(0, V(-2.6, .8, 6.9), V(-1.2, -5.07, 7.0), 26), (1, V(-2.6, -.6, 7.1), V(-.6, -5.07, 7.2), 26)], False),
        ("k05", T("k05"), T("k06"), [(0, V(1.7, -4.7, .55), V(0, -.4, 5.0), 16), (1, V(1.25, -2.3, .9), V(0, .4, 6.2), 16)], False),
        ("k06", T("k06"), T("k07"), [(0, V(2.3, -4.6, 4.9), V(0, -1.2, 6.2), 18), (1, V(2.1, .8, 5.1), V(0, 3.4, 6.0), 18)], False),
        ("k07", T("k07"), T("k08"), "old", False),
        ("k08", T("k08"), T("k10"), [(0, V(2.6, -4.5, 1.7), V(-1, 1.4, 3.0), 17), (FS, V(2.3, -4.1, 2.3), V(-.8, 1.0, 3.6), 17),
                                       (FS + .08, V(3.3, -4.7, 6.8), V(0, .3, 1.2), 17), (1, V(3.1, -4.5, 7.2), V(0, .3, 1.0), 17)], False),
        ("k10", T("k10"), T("k11"), [(0, V(.9, -1.2, 1.6), V(3.25, 3.4, 1.4), 24), (1, V(2.3, 1.5, 1.5), V(3.25, 3.47, 1.45), 24)], False),
        ("k11", T("k11"), T("k11") + ROOF, [(0, V(-.9, 1.4, 2.2), V(3.25, 4.2, 3.2), 20), (1, V(-.7, 1.6, 3.4), V(3.25, 4.2, 8.6), 20)], False),
        ("roof", T("k11") + ROOF, IN1, [(0, V(-.6, -3.6, KI.TOP + 4.2), V(2.6, 3.4, KI.TOP + 1.0), 22), (1, V(.4, -2.2, KI.TOP + 3.0), V(2.6, 3.4, KI.TOP + 1.0), 22)], False),
    ]

def run_interior(frames):
    KI.reset(); G = KI.build_materials(); O = KI.build(G); KI.add_lamps(G)
    S = bpy.context.scene; cam = setup_render(S)
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Base Contrast"; S.view_settings.exposure = 0.0
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.008, .012, .035, 1); bg.inputs[1].default_value = 1.0
    bpy.ops.object.light_add(type="AREA", location=(0, 0, KI.IH - .3)); a = bpy.context.object
    a.data.energy = 900; a.data.size = 6; a.data.size_y = 8; a.data.shape = "RECTANGLE"; a.data.color = (1, .9, .78)
    bpy.ops.object.light_add(type="AREA", location=(KI.IX / 2 + 1.5, -1.0, 1.8)); dl = bpy.context.object   # daylight through the door
    dl.data.energy = 300; dl.data.size = 1.6; dl.rotation_euler = (0, -math.pi / 2, 0); dl.data.color = (1, .95, .88)
    # old pillar stage: a spot from above, a faint rim
    bpy.ops.object.light_add(type="SPOT", location=(61.5, -1.5, 7.5)); sp = bpy.context.object; sp.data.energy = 6000; sp.data.spot_size = math.radians(28); sp.data.spot_blend = .5
    sp.rotation_euler = (Vector((60, 0, 2.2)) - sp.location).to_track_quat("-Z", "Y").to_euler(); sp.data.color = (1, .85, .65)
    bpy.ops.object.light_add(type="AREA", location=(64, 1.0, 3.2)); kf = bpy.context.object; kf.data.energy = 900; kf.data.size = 3.0; kf.data.color = (1, .9, .75)
    kf.rotation_euler = (Vector((60, 0, 2.6)) - kf.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.light_add(type="POINT", location=(3.25, 4.2, 5.0)); sl = bpy.context.object; sl.data.energy = 60; sl.data.color = (1, .75, .4)
    RL = []                                              # on the roof at night: floodlight from the mataf side, a cool fill
    bpy.ops.object.light_add(type="AREA", location=(-6, -14, KI.TOP + 9)); r1 = bpy.context.object; r1.data.energy = 6000; r1.data.size = 6; r1.data.color = (1, .85, .65)
    r1.rotation_euler = (Vector((0, 0, KI.TOP)) - r1.location).to_track_quat("-Z", "Y").to_euler(); RL.append(r1)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), 0, math.radians(160))); r2 = bpy.context.object; r2.data.energy = .4; r2.data.color = (.6, .7, 1); RL.append(r2)
    BEAM = G["beam"].node_tree.nodes["beam"].outputs[0]
    STAGE = set(id(o) for o in O["old"])
    ROOM = [o for o in S.objects if o.type in ("MESH", "LIGHT") and id(o) not in STAGE and o.name not in (sp.name, kf.name) and o not in RL]
    shots = interior_shots()
    def pose(t):
        for k, t0, t1, keys, hide in shots:
            if t0 - 1e-6 <= t < t1 + 1e-6:
                u = (t - t0) / max(t1 - t0, 1e-3)
                if keys == "old":
                    a = math.radians(-35 + 50 * u); c = Vector((60, 0, 2.0))
                    return k, c + Vector((6.8 * math.cos(a), 6.8 * math.sin(a), .2 + .5 * u)), c + Vector((0, 0, .1)), 26, hide
                for (f0, p0, a0, l0), (f1, p1, a1, l1) in zip(keys, keys[1:]):
                    if f0 <= u <= f1 or (f1 == keys[-1][0] and u > f1):
                        x = min(1.0, (u - f0) / max(f1 - f0, 1e-6)); e = 0.5 - 0.5 * math.cos(math.pi * x)
                        return k, p0.lerp(p1, e), a0.lerp(a1, e), l0 + (l1 - l0) * e, hide
        k, t0, t1, keys, hide = shots[-1]; (_, p1, a1, l1) = keys[-1]; return k, p1, a1, l1, hide
    proj = {}
    for f in frames:
        t = f / FPS; k, p, a, lens, hideceil = pose(t); aim(cam, p, a, lens)
        stage = k == "k07"
        for o in ROOM: o.hide_render = stage
        sp.hide_render = kf.hide_render = not stage
        for o in O["ceiling"]: o.hide_render = hideceil or stage or k == "roof"
        for o in O["roof"]: o.hide_render = hideceil or stage
        for o in RL: o.hide_render = k != "roof"
        stair = k == "k11"
        for o in O["stair"]: o.hide_render = not stair or stage
        sl.hide_render = not stair
        for o in O["stairroom"] + O["tawbah"]: o.hide_render = stair or stage
        beams = ease((t - (T("k09") + 11.3)) / 1.6) * (1 - ease((t - (E("k09") + .5)) / .6))
        BEAM.default_value = beams
        for o in O["beams"]: o.hide_render = True          # the six columns of light are drawn by the composer
        if os.environ.get("ZZ_PROJ"):
            from bpy_extras.object_utils import world_to_camera_view as w2c
            bpy.context.view_layer.update()
            pts = dict(c_sw=V(-KI.IX / 2, -KI.IY / 2, 0), c_se=V(KI.IX / 2, -KI.IY / 2, 0), c_ne=V(KI.IX / 2, KI.IY / 2, 0), c_nw=V(-KI.IX / 2, KI.IY / 2, 0),
                       p_bot=V(0, -3.4, .6), p_top=V(0, -3.4, 6.0), p_mid=V(.22, -3.4, 3.6), silk=V(-KI.IX / 2, 0, 7.0), runner=V(0, -1.7, 6.6),
                       old=V(60, 0, 4.7), tawbah=V(3.25, 3.47, 2.7), stair_top=V(3.25, 4.2, 9.3), hatch=V(3.2, 4.2, KI.TOP + 2.4),
                       **{f"b{i}{e}": V(x, y, z) for i, (x, y) in enumerate([(x, y) for x in (-1.5, 1.5) for y in (-3.4, 0, 3.4)]) for e, z in (("b", 0), ("t", 9))})
            proj[f] = {n: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1), round(c.z, 2)] for n, c in ((n, w2c(S, cam, v)) for n, v in pts.items())}
            proj[f]["shot"] = k; continue
        render_frame(S, f)
    return proj

# ======================= exterior =======================
def run_exterior(frames):
    S = KO.open_model(os.environ.get("HARAM_BLEND", "kaaba.blend")); KO.night(S); DR, fy = KO.door(); KO.FACE_Y = fy; ST = KO.staircase(); print('door sill m', round(KO.SILL_M, 2), 'face', round(fy, 3))
    cam = setup_render(S); S.view_settings.exposure = 0.0
    fm = bpy.data.materials.get("fog")
    if fm:
        for n in fm.node_tree.nodes:
            if n.bl_idname == "ShaderNodeVolumePrincipled": n.inputs["Density"].default_value = 0.0018
    U = KO.U
    def M(x, y, z): return Vector((KO.DOOR_X + x * U, KO.FACE_Y + y * U, KO.Z0 + z * U))
    KC = KO.KC
    top = KC + Vector((-7, -5, 26.2)) * U       # matches the interior's first view from above
    keys = [
        (0.0, M(14, -170, 150), KC + Vector((0, 0, 1.2)), 26),
        (3.2, M(6, -60, 60), KC + Vector((0, 0, .6)), 24),
        (IN0, top, KC + Vector((0, 0, 2.2 * U)), 22),
        (T("k12"), M(2.6, -8.5, 2.3), M(0, 0, 3.0), 26),
        (T("k13") - .2, M(1.9, -6.8, 2.5), M(0, 0, 3.0), 26),
        (T("k13") + .4, M(7.5, -11, 3.6), M(0, -2.8, 2.0), 24),
        (T("k14") - .3, M(5.6, -8.8, 3.3), M(0, -2.6, 2.2), 24),
        (T("k14") + .3, M(2.8, -3.6, 4.4), M(0, -.6, 4.4), 24),
        (T("k15") - .3, M(2.2, -2.9, 4.6), M(0, -.6, 4.4), 24),
        (T("k15") + .3, M(18, -36, 6.5), KC + Vector((0, 0, 1.25)), 26),
        (TL["end"], M(-12, -40, 7.5), KC + Vector((0, 0, 1.3)), 26),
    ]
    base = [o.location.copy() for o in ST]
    proj = {}
    for f in frames:
        t = f / FPS; p, a, lens = path(keys, t); aim(cam, p, a, lens)
        # the staircase is brought up to the door at the start of k13
        k = ease((t - (T("k13") + .3)) / 2.2) if t >= T("k12") else 0.0
        for o, b in zip(ST, base):
            o.hide_render = k <= 0.0; o.location = b + Vector((0, -9 * U * (1 - k), 0))
        if os.environ.get("ZZ_PROJ"):
            from bpy_extras.object_utils import world_to_camera_view as w2c
            bpy.context.view_layer.update()
            pts = dict(mataf=M(-1.9, -.3, 0), sill=M(-1.9, -.3, KO.SILL_M), door=M(0, 0, 3.6), stair=M(1.2, -3.2, 1.6), lamp=M(0, -.6, 4.2), kaaba=KC + Vector((0, 0, 1.0)))
            proj[f] = {n: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1), round(c.z, 2)] for n, c in ((n, w2c(S, cam, v)) for n, v in pts.items())}
            proj[f]["shot"] = "ext"; continue
        render_frame(S, f)
    return proj

def render_frame(S, f):
    fp = os.path.join(OUT, f"f_{f:05d}.jpg")
    if os.path.exists(fp) and os.path.getsize(fp) > 1000: return
    S.render.filepath = fp; bpy.ops.render.render(write_still=True)

frames = [int(x) for x in os.environ["ZZ_FRAMES"].split(",")] if os.environ.get("ZZ_FRAMES") else list(range(F0, F1 + 1))
fin = [f for f in frames if IN0 <= f / FPS < IN1]; fout = [f for f in frames if not (IN0 <= f / FPS < IN1)]
proj = {}
if fout: proj.update(run_exterior(fout))
if fin: proj.update(run_interior(fin))
if os.environ.get("ZZ_PROJ"):
    old = json.load(open(os.environ["ZZ_PROJ"])) if os.path.exists(os.environ["ZZ_PROJ"]) else {}
    old.update({str(k): v for k, v in proj.items()}); json.dump(old, open(os.environ["ZZ_PROJ"], "w"))
print("done", F0, F1)
