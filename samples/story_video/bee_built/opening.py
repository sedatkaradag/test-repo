"""Opening, 0 to 5.8 s: the shell flies together on a ruler seesaw, a paperclip drops and throws it into the sky.
python3 opening.py OUT W H SAMPLES first last [step]   (30 fps)"""
import bpy,sys,math,numpy as np,mathutils,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import bee,stage; V=mathutils.Vector; Q=mathutils.Quaternion; M4=mathutils.Matrix; R=math.radians
FPS=30; NF=200; T_CLIP=3.80; T_END=NF/FPS         # paperclip touches the ruler
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def back(u,s=1.35): u=min(1,max(0,u))-1; return 1+u*u*((s+1)*u+s)      # ease out, small overshoot
B=bee.build(); stage.world(rot=R(205)); stage.sun(az=-70,el=46); stage.table()
PX=1.45; PR=stage.pencil((PX,0,3.6*stage.MM)); rul,RL,RW,RT=stage.ruler(); rul.rotation_mode="QUATERNION"; clip=stage.clip(); clip.rotation_mode="QUATERNION"
for k,(x,y,z,sc,tl,cl) in enumerate(((-9.5,4.6,.9,1.15,(.55,.50),(.97,.96,.93)),(-12,-1.5,2.4,1.2,(.15,.75),(.97,.96,.93)),(-13,11.5,3.4,1.3,(.70,.45),(.96,.45,.58)),(-15,3.2,4.6,1.25,(.4,.7),(.99,.80,.10)),(-7.5,12.5,1.9,1.1,(.85,.3),(.97,.96,.93)),(-19,-8,4.5,1.4,(0,.8),(.96,.45,.58)),(-3,15,2.8,1.2,(.9,.1),(.99,.80,.10)))): stage.daisy((x,y,z),sc,tl,k,cl)
# ---- seesaw
PZ=2*3.6*stage.MM*.97; TH0=math.asin(min(1,PZ/(RL/2)))
def theta(t):
    if t<T_CLIP: 
        w=0
        for t0,a in((.42,.010),(.66,.008),(.9,.010),(1.2,.008),(1.84,.014),(2.45,.016)): 
            if t>t0: w+=a*math.exp(-(t-t0)*9)*math.sin((t-t0)*34)
        return TH0-abs(w)*1.2
    u=(t-T_CLIP)/.10; 
    if u<1: return TH0+(-2*TH0)*u**1.5
    return -TH0+.05*math.exp(-(u-1)*.9)*abs(math.sin((u-1)*2.2))
def ruler_m(t): return M4.Translation((PX,0,PZ))@Q((0,1,0),-theta(t)).to_matrix().to_4x4()
FEET=.318; BX=-1.40
def body(t):
    """bee body matrix (model has its head to -X; it is turned to look up the ruler)"""
    turn=Q((0,0,1),math.pi)
    def dip(t):
        z=0
        for t0,a in((.30,.05),(.62,.022),(.80,.022),(.98,.022),(1.14,.02),(1.28,.02),(1.82,.05),(2.40,.035),(2.52,.035)):
            if t>t0: z-=a*math.exp(-(t-t0)*8)*math.sin(min((t-t0)*26,60))
        return z
    if t<=T_CLIP+.07:
        crouch=0
        return ruler_m(t)@M4.Translation((BX+.15,0,RT+FEET+dip(t)-crouch))@turn.to_matrix().to_4x4()
    m0=body(T_CLIP+.07); u=t-T_CLIP-.07; s=1-math.exp(-u*2.6)          # thrown up fast, then almost hangs
    p=m0.translation+V((-.35*s-.1*u,-.25*s,3.55*s+.10*u-.22*u*u)); q=m0.to_quaternion(); spin=Q((0,1,0),-R(26)*s+R(10)*math.sin(u*2.1)*s)@Q((0,0,1),R(38)*s+R(14)*u)@Q((1,0,0),R(16)*math.sin(u*2.6)*s)
    return M4.Translation(p)@(spin@q).to_matrix().to_4x4()
# ---- parts flying in: arrival time, flight time, start offset, spin
rng=np.random.default_rng(7); FLY={}; C0=V((-.05,0,-.02)); EX=V((1.05,1.35,2.1))     # exploded view: how far each piece starts from its place
def put(n,ta,dur,turns=.8):
    c=B[n]["pivot"]+B[n]["center"]-C0; off=V((-c.x*EX.x,-c.y*EX.y,c.z*EX.z+.62))+V(rng.normal(size=3))*.10; ax=V(rng.normal(size=3)).normalized(); FLY[n]=(ta,dur,off,ax,turns*2*math.pi)
put("thorax",.34,.40,.10)
for i,(l,s) in enumerate((("2","R"),("3","L"),("1","R"),("3","R"),("2","L"),("1","L"))):
    for k in range(5): put(f"leg{l}{s}{k}",.44+.085*i+.045*k,.36+.02*k,rng.uniform(.3,.7))
for k in range(6): put(f"abd{k}",.98+.115*k,.40,.35)
put("sting",1.70,.4,1.0); put("head",1.82,.46,.5)
for s,sg in(("L",1),("R",-1)): put("ant0"+s,2.02+.06*(sg>0),.36,.7); put("ant1"+s,2.12+.06*(sg>0),.38,.8); put("wingF"+s,2.40+.12*(sg>0),.44,.5); put("wingH"+s,2.46+.12*(sg>0),.44,.6)
def fly(t):
    o={}
    for n,(ta,d,off,ax,w) in FLY.items():
        u=(t-(ta-d))/d
        if u>=1 or n not in B: continue
        # before its turn a piece already floats and turns slowly in the air
        k=1-back(u) if u>0 else 1-.05*u; o[n]=(off*k+V((0,0,.03*math.sin(t*6+ta*9)))*(u<0),Q(ax,w*(k if u>0 else 1-.30*u)))
    return o
def local(t):
    L={}; u=max(0,t-T_CLIP-.05); f=ss(0,.18,u)
    for s,sg in(("L",1),("R",-1)):
        fold=1-ss(2.62,2.86,t); beat=0
        if t>2.86 and t<T_CLIP: beat=.35*math.exp(-(t-2.86)*3)*math.sin((t-2.86)*48)
        if u>0: beat=.75*math.sin(u*37+(.3 if s=="L" else 0))*f
        L["wingF"+s]=Q((0,0,1),sg*R(-34)*fold)@Q((1,0,0),sg*beat); L["wingH"+s]=Q((0,0,1),sg*R(-22)*fold)@Q((1,0,0),sg*beat*.9)
        L["ant0"+s]=Q((0,1,0),.10*math.sin(t*7+sg)+.35*f*math.sin(u*9+sg)); L["ant1"+s]=Q((0,1,0),.16*math.sin(t*9+sg*2)+.3*f*math.sin(u*11))
        for l in "123":
            ph={"1":0,"2":2.1,"3":4.2}[l]+(sg>0)*1.3; a=f*math.sin(u*17+ph)
            L[f"leg{l}{s}1"]=Q((1,0,0),sg*(.30*f+.30*a))@Q((0,1,0),.35*a); L[f"leg{l}{s}2"]=Q((1,0,0),-sg*(.25*f+.35*f*math.sin(u*17+ph+1))); L[f"leg{l}{s}3"]=Q((1,0,0),-sg*.3*f*math.sin(u*17+ph+2)); L[f"leg{l}{s}4"]=Q((1,0,0),-sg*.4*f*math.sin(u*17+ph+2.6))
    for k in range(1,6): L[f"abd{k}"]=Q((0,1,0),(.035*math.sin(t*6-k*.5)+.05*f*math.sin(u*10-k*.6)))
    L["head"]=Q((0,1,0),.26+.06*math.sin(t*4.3)-.25*f)@Q((0,0,1),.10*math.sin(t*2.7)*ss(1.8,2.2,t)); return L
def clip_m(t):
    X=RL/2-.95; land=lambda t:ruler_m(t)@M4.Translation((X,0,RT+.05))@Q((0,0,1),R(82)).to_matrix().to_4x4()
    if t>=T_CLIP: u=t-T_CLIP; return land(t)@M4.Translation((0,0,.10*math.exp(-u*6)*abs(math.sin(u*16))))
    m=land(T_CLIP); u=T_CLIP-t; return M4.Translation((.25*u,0,.5*62*u*u+1.5*u))@m@Q(V((.5,1,.1)).normalized(),-2.6*u*3.2).to_matrix().to_4x4()
# ---- camera: (t, azimuth, elevation, distance, target x y z)
KEY=[(0,-68,2,3.45,.14,0,.84),(.5,-60,5,3.25,.18,0,.76),(1.2,-46,9,2.85,.20,0,.64),(1.95,-34,11,2.45,.22,0,.60),(2.55,-24,12,2.05,.20,0,.58),(3.0,-27,13,2.15,.20,0,.58),(3.45,-30,15,3.7,.60,0,.62),(3.80,-33,15,4.5,.86,0,.74),(4.12,-37,3,4.4,.50,0,2.1),(4.65,-50,-14,3.35,.0,0,3.5),(5.3,-66,-19,2.95,-.10,-.1,3.9),(5.9,-84,-22,2.8,-.2,-.2,3.9)]
from scipy.interpolate import PchipInterpolator
K=np.array(KEY); PI=PchipInterpolator(K[:,0],K[:,1:]); cd=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",cd); bpy.context.scene.collection.objects.link(cam); cam.rotation_mode="QUATERNION"; cd.lens=58; cd.sensor_fit="VERTICAL"; cd.sensor_height=36; cd.clip_start=.02; cd.clip_end=500; cd.dof.use_dof=True; cd.dof.aperture_fstop=.9*1.0
def camera(t):
    az,el,d,x,y,z=PI(t); tg=V((x,y,z))
    if t>T_CLIP+.12: b=body(t).translation; k=ss(T_CLIP+.12,T_CLIP+.75,t); tg=tg.lerp(b+V((0,0,.25)),k*.9)
    sh=0
    for t0,a in((.30,.010),(1.82,.008),(2.42,.008),(T_CLIP,.05)):
        if t>t0: sh+=a*math.exp(-(t-t0)*11)*math.sin((t-t0)*70)
    a,e=R(az),R(el); p=tg+V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))*d; p.z=max(p.z,.12); q=(tg+V((0,0,sh))-p).to_track_quat("-Z","Y"); return p,q,(body(t)@V((-.25,0,0))-p).length
def bake(f0=0,f1=NF):
    H={}
    for f in range(f0,f1+1):
        t=f/FPS; bw=body(t); W=bee.world(B,bw,local(t),fly(t)); IT=[(B[n]["obj"],m) for n,m in W.items()]+[(rul,ruler_m(t)),(clip,clip_m(t))]
        for o,m in IT:
            l,q,s=m.decompose(); 
            if o.name in H and H[o.name].dot(q)<0: q=-q
            H[o.name]=q.copy(); o.location=l; o.rotation_quaternion=q; o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f)
        p,q,fd=camera(t)
        if "cam" in H and H["cam"].dot(q)<0: q=-q
        H["cam"]=q.copy(); cam.location=p; cam.rotation_quaternion=q; cd.dof.focus_distance=fd; cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_quaternion",frame=f); cd.dof.keyframe_insert("focus_distance",frame=f)
def setup(W,H,S):
    s=bpy.context.scene; s.camera=cam; s.render.fps=FPS; s.render.engine="CYCLES"; s.cycles.samples=S; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=10; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45; s.render.resolution_x=W; s.render.resolution_y=H; s.render.resolution_percentage=100; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Punchy"; s.view_settings.exposure=.48; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=95; s.render.use_persistent_data=True; return s
if __name__=="__main__":
    a=sys.argv[1:]; out=a[0]; W,H,S=map(int,a[1:4]); fr=[int(x) for x in a[4].split(",")] if "," in a[4] else range(int(a[4]),int(a[5])+1,int(a[6]) if len(a)>6 else 1); s=setup(W,H,S); bake(); os.makedirs(out,exist_ok=True)
    for f in fr:
        fp=f"{out}/f_{f:05d}.jpg"
        if os.path.exists(fp): continue
        s.frame_set(f); s.render.filepath=fp; bpy.ops.render.render(write_still=True)
