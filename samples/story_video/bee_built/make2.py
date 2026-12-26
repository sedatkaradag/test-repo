"""Version 2 of the bee film (26 Dec): new opening (open2.py) + the first film from its 2.80 s on, teaspoon shot redone (hshot2.py).
python3 make2.py OUT NEWPLATES OLDPLATES [--stills=..] [--audio-only] [--part=a-b] [--join]"""
import sys,re; from pathlib import Path
A=[a for a in sys.argv[1:] if not a.startswith("--")]; FL=[a for a in sys.argv[1:] if a.startswith("--")]; NEW,OLD=Path(A[1]).resolve(),Path(A[2]).resolve(); src=(Path(__file__).resolve().parent/"make.py").read_text()
argv=sys.argv; sys.argv=[argv[0],A[0],A[2]]; i0=src.index("def plate(k)"); i1=src.index("if ST:"); i2=src.index("# ---------------- sound"); i3=src.index("\n# mix"); exec(compile(src[:i0],"make.py","exec"))
D=56/30; NF=140; TA,TB,VT=.06,3.12,2.80          # shift of the first film, new frames, starts of the two new lines
sh=lambda d,ks:{k:(v+D if k in ks and v is not None else v) for k,v in d.items()}
caps=[dict(w=[sh(w,"se") for w in c["w"]],s=c["s"]+D,e=c["e"]+D) for c in caps if c["s"]>2.7]; NW=[]
def line(t0,ws):
    for x in ws.split("|"): 
        c=[]
        for q in x.split(): w,a,b=q.split("@")[0],*map(float,q.split("@")[1].split("-")); c.append(dict(t=w.replace("*",""),k="*" in w,s=t0+a,e=t0+b))
        NW.append(dict(w=c,s=c[0]["s"]-.03,e=c[-1]["e"]))
line(TA,"One@.01-.23 animal@.24-.64 | spent@.69-.87 its@.88-1.02 | *whole*@1.11-1.34 *life*@1.34-1.62 | making@1.76-2.36 *this.*@2.38-2.95"); line(TB,"Now@.01-.22 try@.22-.40 | *building*@.40-.80 | that@.80-.98 *animal.*@.98-1.49")
caps=NW+caps; caps[0]["s"]=0.
for a,b in zip(caps,caps[1:]): a["e"]=min(b["s"],a["e"]+.45)
caps[-1]["e"]=REC+D-.32
for l in labels:
    l.update(sh(l,("s","e","bad"))); 
    if "n" in l: l["n"]=[*l["n"][:2],l["n"][2]+D,l["n"][3]+D]
labels=[dict(t="1",sub="WHOLE LIFE",s=TA+1.10,e=TA+2.34)]+labels; data.update(caps=caps,labels=labels,bar=sh(data["bar"],"sdre"),bub=sh(data["bub"],"se"),rec=REC+D,logo=LOGO+D)
def plate(k):
    if k<NF: return NEW/f"f_{k:05d}.jpg"
    o=k-56; return NEW/f"f_{1000+o:05d}.jpg" if 733<=o<810 else OLD/f"f_{min(o,2112):05d}.jpg"
exec(compile(src[src.index("def page_frames"):i1],"make.py","exec")); N=int(round((END+D)*FPS)); opt=lambda k:next((a.split("=",1)[1] for a in FL if a.startswith(k+"=")),None)
if opt("--stills"):
    for t,b in page_frames([float(x) for x in opt("--stills").split(",")]): (OUT/f"s_{t:06.2f}.jpg").write_bytes(b)
    sys.exit()
if opt("--part"):
    a,b=map(int,opt("--part").split("-")); b=min(b,N); tmp=OUT/f"tmp_{a}.mp4"; assert all(plate(k).exists() for k in range(a,b)); p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-vf","format=yuv420p","-c:v","libx264","-crf","17","-preset","fast","-g","60",str(tmp)],stdin=subprocess.PIPE)
    for t,j in page_frames([k/FPS for k in range(a,b)]): p.stdin.write(j)
    p.stdin.close(); assert p.wait()==0; tmp.rename(OUT/f"part_{a:05d}.mp4"); sys.exit()
if "--audio-only" in FL:
    snd=src[i2:i3].replace("pour(.92),.28","LP(pour(.92),600),.09").replace("pour(.92)*","LP(pour(.92),600)*.3*").replace("    b=fx if b is None else b;","    if t0<2.75 and b is None: return\n    b=fx if b is None else b;"); assert "t0<2.75" in snd; exec(compile(snd,"make.py","exec")); n1=n; n=int((END+D)*SR); f2=np.zeros((n,2)); k=int(D*SR); m=min(n1,n-k); f2[k:k+m]=fx[:m]; fx=f2
    def hit(t0,x,g=1.,pan=0.): i=int(t0*SR); x=np.atleast_2d(x.T).T; x=np.repeat(x,2,1) if x.shape[1]==1 else x; m=min(len(x),n-i); fx[i:i+m]+=x[:m]*g*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7])
    from scipy.interpolate import PchipInterpolator; JN=NF/30; t2=np.linspace(2.9,JN,400); G=PchipInterpolator([-1,0,3.0,3.52,4.12,JN-.22,JN,JN+.2],[-.75,-.55,-.03,.62,1.72,2.56,2.80,3.0])(t2); inv=lambda v:float(np.interp(v,G,t2))
    d=1.95; x=np.arange(int(d*SR))/SR; hit(0,LP(pour(d),420)*np.clip((d-x)/.5,0,1),.05); [hit(.10+i*.21,LP(bub(rng.uniform(150,230)),600),.05,rng.uniform(-.3,.3)) for i in range(8)]; hit(0,LP(thump(110),500),.10)
    hit(TA+1.10,click(1500),.35); hit(TA+1.10,tone(880,875,.5,.18,(1,.3,.2)),.05); hit(2.08,tone(1100,460,.42,.4,(1,.1)),.05); hit(2.50,drop(520),.36); hit(2.52,bub(240),.22); hit(2.50,tone(1760,1755,1.2,.42,(1,.35,.6)),.06)
    hit(2.92,whoosh(.85,350,4200,.45),.40)
    for q,a in enumerate([.34]+[.44+.085*i+.045*k for i in range(6) for k in (0,2,4)]+[.98+.115*k for k in range(6)]+[1.70,1.82,2.02,2.08,2.12,2.18,2.40,2.46,2.52,2.58]): hit(inv(a)-.02,click(rng.uniform(1300,2600),1. if q%4==0 else .4),.15 if a<2.3 else .20,rng.uniform(-.6,.6))
    for a,g in((.34,.45),(1.82,.5),(2.42,.32)): hit(inv(a),thump(150),g)
    v,s0=sf.read(HERE/"audio/narr.flac"); nv=np.zeros(int((END+D)*s0)); o=v[int(VT*s0):]; nv[int((VT+D)*s0):][:len(o)]+=o
    for t0,f in((TA,"a"),(TB,"b")): z,s1=sf.read(HERE/f"audio/tts2/{f}.flac"); assert s1==s0; nv[int(t0*s0):int(t0*s0)+len(z)]+=z*(1.3 if f=="a" else 1.)
    sf.write(HERE/"audio/narr2.flac",nv,s0); mx=src[i3:src.index('if "--audio-only"')].replace("audio/narr.flac","audio/narr2.flac").replace("add(REC,R,","add(REC+D,R,"); mx=mx.replace("env=np.abs(V2)","V2[:int(3.05*SR)]*=1.25; env=np.abs(V2)"); assert "REC+D" in mx and "1.25; env" in mx; exec(compile(mx,"make.py","exec")); sf.write(OUT/"fx_stem.wav",fx[:n]*duck[:n,None]*.62,SR,subtype="FLOAT"); sf.write(OUT/"voice_stem.wav",V2[:n],SR,subtype="FLOAT"); print("n",N); sys.exit()
if "--join" in FL:
    ps=sorted(OUT.glob("part_*.mp4")); (OUT/"l.txt").write_text("".join(f"file '{p.name}'\n" for p in ps)); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(OUT/"l.txt"),"-i",str(OUT/"mix.wav"),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",str(OUT/"bee2.mp4")],check=True); print("ok")
