"""render-work wrapper: -- <unused.blend> <out> <f0> <f1> <pct> <spp>; builds the meshes from src/camel.glb, then renders the frames"""
import os,sys,subprocess
a=sys.argv[sys.argv.index("--")+1:]; here=os.path.join(os.path.dirname(os.path.abspath(__file__)),"camel"); out=os.path.abspath(a[1]); glb=os.path.abspath("camel.glb"); os.chdir(here); os.makedirs("src",exist_ok=True); os.replace(glb,"src/camel.glb") if os.path.exists(glb) else None
if not os.path.exists("ecb_head.npz"):
    for c in (["insp.py"],["weld.py"],["remesh.py",".0045"],["remesh.py",".0026","fine"],["remesh.py",".0016","fine","head"]): subprocess.run([sys.executable]+c,check=True,stdout=subprocess.DEVNULL)
p=float(a[4])/100; W,H=int(round(1080*p/2)*2),int(round(1920*p/2)*2)
if os.path.exists("jobs.json"): os.environ["JOBS"]="jobs.json"
subprocess.run([sys.executable,"film.py",out,a[2],a[3],str(W),str(H),a[5]],check=True)
