"""New opening (version 2, 26 Dec): honey runs into a teaspoon, the camera flies over it to the parts, they snap together; joins the first film at its 2.80 s.
python3 open2.py OUT W H SAMPLES first last [step] | frames as a,b,c   (30 fps, files n_00000.jpg)"""
import sys,os,math,json,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy,mathutils; bpy.ops.wm.read_factory_settings(use_empty=True); import opening as O, stage, common; from common import ss,lin,path,N,link; from shots1 import spoon; from honey2 import *
from scipy.interpolate import PchipInterpolator
V=mathutils.Vector; Q=mathutils.Quaternion; M4=mathutils.Matrix; R=math.radians; FPS=30
T2=json.load(open(HERE+"/audio/open2.json")) if os.path.exists(HERE+"/audio/open2.json") else dict(this=2.05,stop=1.35,build=2.60,join=4.35)
JOIN=T2["join"]; TB=T2["build"]; TD=T2["this"]          # new time of old 2.80 s; start of "Now try building"; last drop lands on "this"
F_JOIN=round(JOIN*FPS); JOIN=F_JOIN/FPS
G=PchipInterpolator([-1,0,TB-.10,TB+.42,TB+1.02,JOIN-.22,JOIN,JOIN+.2],[-.75,-.55,-.03,.62,1.72,2.56,2.80,3.0])
S=V((1.87,-4.64,0)); AZ=-22.
sp=spoon(); sp.rotation_euler=(0,0,R(AZ)); sp.location=S; ceramic(sp); HM=amber()
pud,rope,drop=(link(n,bpy.data.meshes.new(n+"0"),HM,S) for n in("pud","rope","dropx")); pud.rotation_euler=(0,0,R(AZ))
TL=-.42; TC=T2["stop"]                                                              # the rope lands before the film starts; supply stops
def honey(t):
    g=1-math.exp(-max(0,t-TL)*1.5); a=.10+.56*g; h=.05+.13*g; dt=t-TD; top=puddle(pud,HM,a,h,dt,.05*g*(1-ss(TC+.1,TC+.35,t))); zt=9.
    if t>TC: zt=9.-(t-TC)*34.
    if zt<=top+.05: setmesh(rope,[],[],HM)
    else:
        P=[];rad=[]; amp=1-ss(TC+.10,TC+.26,t); H=.30*amp
        if amp>.01:
            for k in range(46): u=k/45; an=2*math.pi*(2.6*u)-t*30; rc=.105*amp*(1-.25*u)*(1 if u<.8 else max(0,(1-u)/.2)); P.append((rc*math.cos(an),rc*math.sin(an),top-.03+H*u)); rad.append(.050+.004*u)
        for z in np.linspace(P[-1][2]+.05 if P else top-.02,zt,60): w=.012*math.sin(z*2.2-t*9); P.append((w,.6*w,z)); r=.047+.012*min(1,max(0,z-top)/3)**1.2; e=1. if t<=TC else ss(0,1.6,zt-z)**.6; rad.append(max(.004,r*e))
        setmesh(rope,*sweep(P,rad),HM)
    u=TD-t
    if 0<u<.42: vs,fs=bead(.092,1+.35*min(1,u*6)); z=top+.10+.5*34*u*u+3.2*u; setmesh(drop,[(x,y,z_+z) for x,y,z_ in vs],fs,HM)
    else: setmesh(drop,[],[],HM)
# ---- camera: macro on the spoon, then over it to the first film's camera
CP=path([(0,-65,15,4.7,.0,0,.42),(.9,-67,17,4.1,.0,0,.36),(TD,-70,20,3.5,.0,0,.30),(TB,-70,22,3.6,.0,.1,.40),(TB+.3,-70,26,4.0,0,.5,.7)])
def camera(t):
    az,el,d,x,y,z=CP(t); tg=S+V((x,y,z)); a,e=R(az),R(el); pA=tg+V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))*d; fA=(S+V((0,-.12,.30))-pA).length; tv=float(G(t)); pB,qB,fB=O.camera(tv); vB=qB@V((0,0,-1)); tB=pB+vB*fB
    u=ss(TB-.14,TB+.52,t); k=u; p=pA.lerp(pB,k)+V((0,0,.55*math.sin(math.pi*k))); k2=ss(TB-.18,TB+.30,t); q=(tg.lerp(tB,k2)-p).to_track_quat("-Z","Y").slerp(qB,ss(TB+.30,TB+.52,t)); fd=fA+(fB-fA)*ss(TB-.10,TB+.30,t); return p,q,fd,1.5+(.9-1.5)*k
def bake(fr):
    H={}; cd=O.cd; cam=O.cam
    for f in sorted({k for x in fr for k in(x-1,x,x+1)}):
        t=f/FPS; tv=float(G(t)); W=O.bee.world(O.B,O.body(tv),O.local(tv),O.fly(tv)); IT=[(O.B[n]["obj"],m) for n,m in W.items()]+[(O.rul,O.ruler_m(tv)),(O.clip,O.clip_m(tv))]
        for o,m in IT:
            l,q,s=m.decompose(); q=-q if o.name in H and H[o.name].dot(q)<0 else q; H[o.name]=q.copy(); o.location=l; o.rotation_quaternion=q; o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f)
        p,q,fd,fs=camera(t); q=-q if "cam" in H and H["cam"].dot(q)<0 else q; H["cam"]=q.copy(); cam.location=p; cam.rotation_quaternion=q; cd.dof.focus_distance=fd; cd.dof.aperture_fstop=fs
        for o,k in((cam,"location"),(cam,"rotation_quaternion"),(cd.dof,"focus_distance"),(cd.dof,"aperture_fstop")): o.keyframe_insert(k,frame=f)
def run(out,W,H_,SM,FR,pre="n"):
    import time; os.makedirs(out,exist_ok=True); FR=[f for f in FR if not os.path.exists(f"{out}/{pre}_{f:05d}.jpg")]; common.settings(W,H_,SM); s=bpy.context.scene; s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; s.camera=O.cam; bake(FR); s.view_settings.exposure=.48; s.world.light_settings.distance=6.; t0=time.time()
    for f in FR: s.frame_set(f); honey(f/FPS); s.render.filepath=f"{out}/{pre}_{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
    if FR: print("opening 2:",len(FR),"frames",round((time.time()-t0)/len(FR),2),"s a frame",flush=True)
if __name__=="__main__":
    a=sys.argv[1:]; W,H_,SM=map(int,a[1:4]); run(a[0],W,H_,SM,[int(x) for x in a[4].split(",")] if "," in a[4] else list(range(int(a[4]),int(a[5])+1,int(a[6]) if len(a)>6 else 1)))
