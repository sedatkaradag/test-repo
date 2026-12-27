"""small helpers shared by all horse shots: nodes, materials, meshes, camera keys, moving meshes with motion blur, render settings"""
import bpy,math,os,numpy as np,mathutils
V=mathutils.Vector; Q=mathutils.Quaternion; M4=mathutils.Matrix; R=math.radians; FPS=30
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def lin(a,b,x): return min(1,max(0,(x-a)/(b-a)))
def back(u,s=1.4): u=min(1,max(0,u))-1; return 1+u*u*((s+1)*u+s)
def N(nt,kind,**k):
    n=nt.nodes.new(kind)
    for a,v in k.items():
        if a[0]=="i" and a[1:].isdigit(): n.inputs[int(a[1:])].default_value=v
        else: setattr(n,a,v)
    return n
def col(o,c):
    if o.default_value.__len__()==4: o.default_value=(*c,1)
def pbr(name,c=(.8,.8,.8),rough=.5,metal=0.,coat=0.,emit=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Coat Weight"].default_value=coat
    if emit: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=emit
    return m
def link(name,me,mat=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=loc
    if mat: me.materials.append(mat)
    return o
def mesh(name,v,f,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); n=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index",f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,f.size,n,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    return link(name,me,mat)
def ico(name,r,mat,sub=3):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.shade_smooth(); return link(name,me,mat)
def box(name,sx,sy,sz,mat,loc=(0,0,0),bev=.02):
    import bmesh; b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: v.co=V((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=3,affect="EDGES"); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); return link(name,me,mat,loc)
class Moving:
    """mesh whose vertices are given for every frame; two shape keys carry the movement inside the shutter, so Cycles blurs it"""
    def __init__(s,o,fn):
        s.o,s.fn=o,fn; o.shape_key_add(name="a",from_mix=False); k=o.shape_key_add(name="b",from_mix=False); k.slider_min=-2; k.slider_max=3; s.a,s.b=o.data.shape_keys.key_blocks[0],k; k.value=-.5; k.keyframe_insert("value",frame=0); k.value=1.5; k.keyframe_insert("value",frame=2); s.k=k
        ac=o.data.shape_keys.animation_data.action; s.fc=ac.layers[0].strips[0].channelbag(ac.slots[0]).fcurves[0]
        for p in s.fc.keyframe_points: p.interpolation="LINEAR"
    def frame(s,f):
        A=np.asarray(s.fn((f-.5)/FPS),np.float32); B=np.asarray(s.fn((f+.5)/FPS),np.float32); s.a.points.foreach_set("co",A.ravel()); s.b.points.foreach_set("co",B.ravel()); s.o.data.vertices.foreach_set("co",((A+B)/2).ravel()); s.o.data.update()
        p=s.fc.keyframe_points; p[0].co=(f-1,-.5); p[1].co=(f+1,1.5); s.fc.update()
class Keys:
    """matrix keys at f-1, f, f+1 for objects and camera"""
    def __init__(s): bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; s.L=[]
    def add(s,o,fn,scale=False): o.rotation_mode="QUATERNION"; s.L.append((o,fn,scale))
    def val(s,o,path,fn): s.L.append((o,fn,path))
    def frame(s,f):
        for o,fn,k in s.L:
            if o.animation_data: o.animation_data_clear()
            h=None
            for g in(f-1,f,f+1):
                r=fn(g/FPS)
                if isinstance(k,str): setattr(o,k,r) if k[0]!="[" else o.__setitem__(k[2:-2],float(r)); o.keyframe_insert(k,frame=g); continue
                l,q,sc=r.decompose(); q=-q if h is not None and h.dot(q)<0 else q; h=q.copy(); o.location=l; o.rotation_quaternion=q; o.scale=sc
                for c in("location","rotation_quaternion","scale"): o.keyframe_insert(c,frame=g)
def look(p,t,roll=0.): p,t=V(p),V(t); return M4.Translation(p)@((t-p).to_track_quat("-Z","Y")@Q((0,0,1),R(roll))).to_matrix().to_4x4()
def camera(lens=35,fst=2.8):
    c=bpy.data.cameras.new("cam"); o=bpy.data.objects.new("cam",c); bpy.context.scene.collection.objects.link(o); c.sensor_fit="VERTICAL"; c.sensor_height=36; c.lens=lens; c.clip_start=.03; c.clip_end=3000; c.dof.use_dof=True; c.dof.aperture_fstop=fst; bpy.context.scene.camera=o; return o
def settings(W,H,S,expo=.75):
    s=bpy.context.scene; s.render.fps=FPS; s.render.engine="CYCLES"; c=s.cycles; c.samples=S; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.max_bounces=5; c.transparent_max_bounces=12; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False
    r=s.render; r.use_motion_blur=not os.environ.get('NOBLUR'); r.motion_blur_shutter=.26; r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; v=s.view_settings; v.view_transform="AgX"; v.look="AgX - Punchy"; v.exposure=expo; r.image_settings.file_format="JPEG"; r.image_settings.quality=95; r.use_persistent_data=False
def sun(az,el,E,ang=.01,c=(1,.95,.86)):
    d=bpy.data.lights.new("sun","SUN"); d.energy=E; d.angle=ang; d.color=c; o=bpy.data.objects.new("sun",d); bpy.context.scene.collection.objects.link(o); a,e=R(az),R(el); o.rotation_euler=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))).to_track_quat("Z","Y").to_euler(); return o
def tube(pts,r,mat,name="tube",res=4,cyclic=False,radii=None):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; sp=cu.splines.new("POLY"); sp.points.add(len(pts)-1); cu.use_fill_caps=True; sp.use_cyclic_u=cyclic; sp.use_smooth=True
    for i,p in enumerate(pts): sp.points[i].co=(*p,1); sp.points[i].radius=radii[i] if radii is not None else 1
    if mat: cu.materials.append(mat)
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); return o
