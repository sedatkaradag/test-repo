"""Shared by all shots: bee pose, fast wings, baking, render settings, small props."""
import bpy,math,numpy as np,mathutils,os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bee,stage; from bee import N; from stage import pbr,link,box
from scipy.interpolate import PchipInterpolator
V=mathutils.Vector; Q=mathutils.Quaternion; M4=mathutils.Matrix; R=math.radians; FPS=30; FEET=.318
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def lin(a,b,x): return min(1,max(0,(x-a)/(b-a)))
def back(u,s=1.6): u=min(1,max(0,u))-1; return 1+u*u*((s+1)*u+s)
def bounce(u):
    if u<=0: return 0
    if u<1: return u*u
    v=u-1; return 1-.28*math.exp(-v*3.2)*abs(math.sin(v*6.0))
def at(p,yaw=0,pitch=0,roll=0): return M4.Translation(V(p))@Q((0,0,1),R(yaw)).to_matrix().to_4x4()@Q((0,1,0),-R(pitch)).to_matrix().to_4x4()@Q((1,0,0),R(roll)).to_matrix().to_4x4()@Q((0,0,1),math.pi).to_matrix().to_4x4()
def pose(t,fold=1.,beat=0.,hang=0.,head=(.26,0,0),kick=0.,seed=0.,ant=1.,wag=0.,bend=0.):
    """joint rotations. fold 1 = wings on the back, 0 = spread; hang = legs dangling (flight); kick = legs kicking"""
    L={}
    for s,sg in(("L",1),("R",-1)):
        L["wingF"+s]=Q((0,0,1),sg*(R(-34)*fold+R(24)*(1-fold)))@Q((1,0,0),sg*beat); L["wingH"+s]=Q((0,0,1),sg*(R(-22)*fold+R(16)*(1-fold)))@Q((1,0,0),sg*beat*.92)
        L["ant0"+s]=Q((0,1,0),ant*(.10*math.sin(t*7+sg+seed)))@Q((0,0,1),ant*.12*math.sin(t*5.3+sg*1.7+seed)); L["ant1"+s]=Q((0,1,0),ant*.18*math.sin(t*9+sg*2+seed))
        for l in "123":
            ph={"1":0,"2":2.1,"3":4.2}[l]+(sg>0)*1.3+seed; a=math.sin(t*3.1+ph)*.10*hang+kick*math.sin(t*19+ph)
            L[f"leg{l}{s}1"]=Q((1,0,0),sg*(.34*hang+.3*kick+a))@Q((0,1,0),({"1":-.25,"2":.0,"3":.30}[l])*hang+.4*a); L[f"leg{l}{s}2"]=Q((1,0,0),-sg*(.42*hang+a*1.1)); L[f"leg{l}{s}3"]=Q((1,0,0),-sg*(.25*hang+a)); L[f"leg{l}{s}4"]=Q((1,0,0),-sg*(.3*hang+a))
    for k in range(1,6): L[f"abd{k}"]=Q((0,1,0),.03*math.sin(t*6-k*.5+seed)+bend)
    L["abd0"]=Q((0,0,1),wag); L["head"]=Q((0,1,0),head[0]+.04*math.sin(t*4.3+seed))@Q((0,0,1),head[1])@Q((1,0,0),head[2]); return L
def walk(L,t,amp=.28,f=17):
    """alternating tripod gait on top of a pose"""
    for s,sg in(("L",1),("R",-1)):
        for l in "123": ph=0 if (l in "13")==(sg>0) else math.pi; L[f"leg{l}{s}1"]=Q((0,0,1),-sg*amp*math.sin(t*f+ph))@Q((1,0,0),sg*.16*max(0,math.cos(t*f+ph)))@L[f"leg{l}{s}1"]
    return L
WING=("wingFL","wingFR","wingHL","wingHR")
class Shot:
    """collects keyframes: objects by matrix (rigid or scaled), camera, properties"""
    def __init__(s): s.H={}; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; s.cd=bpy.data.cameras.new("cam"); s.cam=bpy.data.objects.new("cam",s.cd); bpy.context.scene.collection.objects.link(s.cam); s.cam.rotation_mode="QUATERNION"; c=s.cd; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.lens=58; c.clip_start=.02; c.clip_end=2000; c.dof.use_dof=True; c.dof.aperture_fstop=.9; bpy.context.scene.camera=s.cam
    def key(s,o,m,f,scale=False):
        l,q,sc=m.decompose(); o.rotation_mode="QUATERNION"; h=s.H.get(o.name)
        if h is not None and h.dot(q)<0: q=-q
        s.H[o.name]=q.copy(); o.location=l; o.rotation_quaternion=q; o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f)
        if scale: o.scale=sc; o.keyframe_insert("scale",frame=f)
    def bee(s,B,body,L,f,fly=None,fur=None,hide=()):
        W=bee.world(B,body,L,fly or {})
        for n,m in W.items():
            if n in hide: continue
            s.key(B[n]["obj"],m,f)
            if fur and n in fur: s.key(fur[n][0],m,f)
        return W
    def wings(s,B,bodyf,posef,f,A):
        """blurred wings: the whole stroke happens inside the shutter of every frame"""
        for d,k in((-.25,1),(.25,-1)):
            t=(f+d)/FPS; L=posef(t); 
            for n,sg in(("wingFL",1),("wingFR",-1),("wingHL",1),("wingHR",-1)): L[n]=L[n]@Q((1,0,0),sg*A*k)
            W=bee.world({n:B[n] for n in("thorax",)+WING},bodyf(t),L)
            for n in WING: s.key(B[n]["obj"],W[n],f+d)
    def prop(s,o,k,v,f): o[k]=float(v); o.keyframe_insert(f'["{k}"]',frame=f)
    def camera(s,f,az,el,d,tg,focus=None,lens=None,sh=0.,roll=0.,fst=None):
        a,e=R(az),R(el); tg=V(tg); p=tg+V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))*d; q=(tg+V((0,0,sh))-p).to_track_quat("-Z","Y")@Q((0,0,1),R(roll)); s.look(f,p,q,(V(focus)-p).length if focus is not None else d,lens,fst); return p
    def look(s,f,p,q,fd,lens=None,fst=None):
        h=s.H.get("cam"); q=-q if h is not None and h.dot(q)<0 else q; s.H["cam"]=q.copy(); s.cam.location=p; s.cam.rotation_quaternion=q; s.cd.dof.focus_distance=fd; s.cam.keyframe_insert("location",frame=f); s.cam.keyframe_insert("rotation_quaternion",frame=f); s.cd.dof.keyframe_insert("focus_distance",frame=f)
        if lens: s.cd.lens=lens; s.cd.keyframe_insert("lens",frame=f)
        if fst: s.cd.dof.aperture_fstop=fst; s.cd.dof.keyframe_insert("aperture_fstop",frame=f)
def path(K): K=np.array(K,float); P=PchipInterpolator(K[:,0],K[:,1:],extrapolate=True); return lambda t:P(min(max(t,K[0,0]),K[-1,0]))
def shake(t,L): return sum(a*math.exp(-(t-t0)*11)*math.sin((t-t0)*70) for t0,a in L if t>t0)
def settings(W,H,S):
    s=bpy.context.scene; s.render.fps=FPS; s.render.engine="CYCLES"; c=s.cycles; c.samples=S; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.max_bounces=5; c.transparent_max_bounces=9; c.use_fast_gi=True; c.ao_bounces_render=1; c.ao_bounces=1; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False
    r=s.render; r.use_motion_blur=True; r.motion_blur_shutter=.45; r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; v=s.view_settings; v.view_transform="AgX"; v.look="AgX - Punchy"; v.exposure=.48; r.image_settings.file_format="JPEG"; r.image_settings.quality=95; r.use_persistent_data=True
def tube(pts,r,mat,name="tube",res=4,cyclic=False,radii=None):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; sp=cu.splines.new("POLY"); sp.points.add(len(pts)-1); cu.use_fill_caps=True; sp.use_cyclic_u=cyclic; sp.use_smooth=True
    for i,p in enumerate(pts): sp.points[i].co=(*p,1); sp.points[i].radius=radii[i] if radii is not None else 1
    if mat: cu.materials.append(mat)
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); return o
def lathe(prof,mat,name="lathe",n=48):
    a=np.linspace(0,2*np.pi,n,endpoint=False); vs=[(r*math.cos(x),r*math.sin(x),z) for r,z in prof for x in a]; m=len(prof); fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.shade_smooth(); return link(name,me,mat)
def sphere(r,mat,name="ball",sub=3):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r); me=bpy.data.meshes.new(name); b.to_mesh(me); me.shade_smooth(); return link(name,me,mat)
def copy(o,name=None): c=o.copy(); bpy.context.scene.collection.objects.link(c); return c
def honey(name="honey",col=(.98,.40,.0),glow=.0,rough=.05,edge=None):
    """thick amber look without real refraction: lighter in the middle, dark amber towards the edge"""
    m=pbr(name,col,rough,0,1.); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Coat Roughness"].default_value=.02; lw=N(nt,"ShaderNodeLayerWeight",i0=.35); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; ed=edge or tuple(x*k for x,k in zip(col,(.42,.22,0))); e[0].position=.05; e[0].color=(*col,1); e[1].position=.80; e[1].color=(*ed,1); nt.links.new(lw.outputs["Facing"],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs["Base Color"]); nt.links.new(r.outputs[0],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=glow; return m
def glass(name="glass",tint=(.93,.97,1),lo=.05,hi=.75):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; tr=N(nt,"ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(*tint,1); gl=N(nt,"ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.03; lw=N(nt,"ShaderNodeLayerWeight",i0=.5); p=N(nt,"ShaderNodeMath",operation="POWER",i1=3.); nt.links.new(lw.outputs["Facing"],p.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i3=lo,i4=hi); nt.links.new(p.outputs[0],mr.inputs[0]); mx=N(nt,"ShaderNodeMixShader"); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes["Material Output"].inputs[0]); return m
def fill(az,el,E,col=(1,.80,.62)): s=stage.sun(az=az,el=el,E=E); s.data.color=col; s.data.angle=.6; return s
def snapshot(B,body,L,name="beesnap",keep=.25,skip=()):
    """one light mesh of the whole bee in a pose, for crowds"""
    dg=[]; W=bee.world(B,body,L); objs=[]
    for n,m in W.items():
        if n in skip: continue
        o=B[n]["obj"].copy(); o.data=B[n]["obj"].data.copy(); bpy.context.scene.collection.objects.link(o); o.animation_data_clear(); o.matrix_world=m; objs.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=name; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    md=o.modifiers.new("d","DECIMATE"); md.ratio=keep; bpy.ops.object.modifier_apply(modifier="d"); o.data.shade_smooth(); o["skin"]=0.; o["xray"]=0.; o["eye"]=0.; return o
