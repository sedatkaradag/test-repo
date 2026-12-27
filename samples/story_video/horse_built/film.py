"""python3 film.py OUT W H SAMPLES first last [step] | a,b,c   renders the film frames f_00000.jpg ...  shots are in SHOTS (first frame, module)"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,importlib
from cues import SH
SHOTS=[(SH[k],"shot_"+k) for k in "abcdsefghijklmn"]
def run(out,W,H,S,FR,shots=None):
    os.makedirs(out,exist_ok=True); FR=[f for f in FR if not os.path.exists(f"{out}/f_{f:05d}.jpg")]; X=shots or SHOTS
    for k,(a,m) in enumerate(X):
        b=X[k+1][0] if k+1<len(X) else 10**9; F=[f for f in FR if a<=f<b]
        if not F: continue
        bpy.ops.wm.read_factory_settings(use_empty=True); t0=time.time(); sh=importlib.import_module(m).Shot(W,H,S); s=bpy.context.scene; t1=time.time()
        for f in F: s.frame_set(f-a); sh.frame(f-a); s.frame_set(f-a); s.render.filepath=f"{out}/f_{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
        print("shot",m,len(F),"frames",round((time.time()-t1)/len(F),2),"s a frame, build",round(t1-t0,1),flush=True)
if __name__=="__main__": a=sys.argv[1:]; W,H,S=map(int,a[1:4]); FR=[int(x) for x in a[4].split(",")] if "," in a[4] else list(range(int(a[4]),int(a[5])+1,int(a[6]) if len(a)>6 else 1)); run(a[0],W,H,S,FR)
