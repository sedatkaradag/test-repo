"""model-bee zip -> /tmp/bee/bee.glb, textures, raw.blend, geo.npz.  python3 prep.py ZIP"""
import sys,os,zipfile,json,struct,subprocess
os.makedirs("/tmp/bee/tex",exist_ok=True); z=zipfile.ZipFile(sys.argv[1]); d=z.read([n for n in z.namelist() if n.endswith(".glb")][0]); open("/tmp/bee/bee.glb","wb").write(d); n=struct.unpack("<I",d[12:16])[0]; J=json.loads(d[20:20+n]); b=d[28+n:]
for i,im in enumerate(J["images"]): v=J["bufferViews"][im["bufferView"]]; o=v.get("byteOffset",0); open(f"/tmp/bee/tex/{i}.png","wb").write(b[o:o+v["byteLength"]])
H=os.path.dirname(os.path.abspath(__file__)); [subprocess.run([sys.executable,H+"/"+s],check=True) for s in("insp.py","split.py")]
