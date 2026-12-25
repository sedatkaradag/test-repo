"""python3 film.py OUT W H SAMPLES first last [step] | frames as a,b,c. Every shot is its own scene; frames are global (30 fps)."""
import bpy,sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
SH=[("A",0,253),("B",253,345),("C",345,437),("D",437,611),("F",611,671),("G",671,733),("H",733,810),("I",810,896),("J",896,1000),("K",1000,1094),("LA",1094,1151),("LB",1151,1217),("M",1217,1300),("N",1300,1428),("O",1428,1508),("P",1508,1584),("Q",1584,1682),("R1",1682,1845),("R2",1845,1920),("R3",1920,1989),("R4",1989,2113)]
if __name__=="__main__":
    a=sys.argv[1:]; out=a[0]; W,H,S=map(int,a[1:4]); FR=[int(x) for x in a[4].split(",")] if "," in a[4] else list(range(int(a[4]),int(a[5])+1,int(a[6]) if len(a)>6 else 1)); os.makedirs(out,exist_ok=True); FR=[f for f in FR if not os.path.exists(f"{out}/f_{f:05d}.jpg")]
    for n,f0,f1 in SH:
        fr=[f for f in FR if f0<=f<f1]
        if not fr: continue
        t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); import common; ks=sorted({k for f in fr for k in(f-1,f,f+1)})
        if n=="A":
            import opening; common.settings(W,H,S); bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; bpy.context.scene.camera=opening.cam; opening.bake(0,253) if len(fr)>40 else opening.bake(min(ks),max(ks)); hook=None
        else:
            import shots1; mod=shots1
            if not hasattr(mod,n+"_"): import shots2; mod=shots2
            common.settings(W,H,S); sh=common.Shot(); hook=getattr(mod,n+"_")(sh,ks)
        s=bpy.context.scene; s.view_settings.exposure=s.get('expo',.48); s.world.light_settings.distance=6.; t1=time.time()
        for f in fr:
            s.frame_set(f)
            if hook: hook(f/30.)
            s.render.filepath=f"{out}/f_{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
        print("shot",n,len(fr),"frames, build",round(t1-t,1),"render",round((time.time()-t1)/len(fr),2),"s a frame",flush=True)
