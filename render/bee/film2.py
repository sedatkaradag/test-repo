"""New frames of version 2.  python3 film2.py OUT W H SAMPLES first last [step] | a,b,c     index 0..F_JOIN-1 = new opening, 1000+f = old frame f (shot H again)"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy
a=sys.argv[1:]; out=a[0]; W,H,S=map(int,a[1:4]); FR=[int(x) for x in a[4].split(",")] if "," in a[4] else list(range(int(a[4]),int(a[5])+1,int(a[6]) if len(a)>6 else 1)); os.makedirs(out,exist_ok=True); FR=[f for f in FR if not os.path.exists(f"{out}/f_{f:05d}.jpg")]
O=[f for f in FR if f<1000]; HF=[f-1000 for f in FR if f>=1000]
if O: import open2; open2.run(out,W,H,S,O,"f")
if HF:
    bpy.ops.wm.read_factory_settings(use_empty=True); import common,hshot2; common.settings(W,H,S); sh=common.Shot(); hook=hshot2.H2_(sh,sorted({k for f in HF for k in(f-1,f,f+1)})); s=bpy.context.scene; s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; s.view_settings.exposure=s.get("expo",.48); s.world.light_settings.distance=6.; t0=time.time()
    for f in HF: s.frame_set(f); hook(f/30.); s.render.filepath=f"{out}/f_{f+1000:05d}.jpg"; bpy.ops.render.render(write_still=True)
    print("shot H2:",len(HF),"frames",round((time.time()-t0)/len(HF),2),"s a frame",flush=True)
