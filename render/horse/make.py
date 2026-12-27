"""The horse film: plates (film.py on render-work) + captions, labels (page.html) + channel voice, recitation, sound.
python3 make.py OUTDIR PLATES [--stills=t1,t2] [--audio-only] [--part=a-b] [--end=SECONDS] (a draft that stops early)
Verse and meaning: content.get('quran:100:1'), ('quran:100:2') only. Recitation: Alafasy_128kbps (everyayah), word times from quran-align."""
import json,sys,subprocess,re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2]; sys.path[:0]=[str(REPO/"scripts"),str(HERE)]
import content; import render as rr; from cues import *
A=[a for a in sys.argv[1:] if not a.startswith("--")]; OUT=Path(A[0]); OUT.mkdir(parents=True,exist_ok=True); PL=Path(A[1]).resolve(); FPS,SR=30,48000; opt=lambda k:next((a.split("=",1)[1] for a in sys.argv if a.startswith(k+"=")),None)
END=float(opt("--end") or FULL)
caps=[];i=0
for ch in CAPS.split("|"):
    c=[]
    for w in ch.split(): t,a,b=W[i]; assert w.replace("*","")==t,(w,t); c.append(dict(t=w.replace("*",""),k="*" in w,s=a,e=b)); i+=1
    caps.append(dict(w=c,s=c[0]["s"]-.03,e=c[-1]["e"]))
assert i==len(W); caps[0]["s"]=0.
for a,b in zip(caps,caps[1:]): a["e"]=min(b["s"],a["e"]+.45)
caps[-1]["e"]=REC-.22
q=[content.get("quran:100:1"),content.get("quran:100:2")]; al=json.load(open(HERE/"audio/align.json")); words,times=[],[]
for x,k,o in zip(q,("100001","100002"),(0.,D1)):
    w=rr._arabic_words(x["arabic_display"]); assert len(w)==len(al[k]),(len(w),len(al[k])); words+=w; times+=[[o+a[2]/1000,o+a[3]/1000] for a in al[k]]
en=[content.display_text(x["english"]).split() for x in q]
data=dict(zoom=ZOOM,caps=caps,labels=LABELS,rec=REC,verse=dict(words=words,times=times,end=VEND,en=en[0]+en[1],br=len(en[0]),map=[0]*len(en[0])+[1]*len(en[1]),grp=GRP(words),ref="AL-'ADIYAT 100:1-2"),logo=LOGO,logod=(REPO/"samples/logo_draw/frames_800").as_uri()+"/")
def plate(k): return PL/f"f_{k:05d}.jpg"
def page_frames(ts):
    from playwright.sync_api import sync_playwright
    run=HERE/f"page_run_{ts[0]:.2f}.html"; run.write_text((HERE/"page.html").read_text().replace("__DATA__",json.dumps(data,ensure_ascii=False)).replace("__REPO__",REPO.as_uri()))
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport=dict(width=1080,height=1920)); pg.on("pageerror",lambda e:print("pageerror",e)); pg.goto(run.as_uri()); pg.wait_for_function("window.READY===true"); pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
        for t in ts: f=plate(int(round(t*FPS))); pg.evaluate("([t,s])=>render(t,s)",[t,f.as_uri() if f.exists() else ""]); yield t,pg.screenshot(type="jpeg",quality=92)
        b.close()
    run.unlink()
if opt("--stills"):
    for t,b in page_frames([float(x) for x in opt("--stills").split(",")]): (OUT/f"s_{t:06.2f}.jpg").write_bytes(b)
    sys.exit()
if opt("--part"):
    a,b=map(int,opt("--part").split("-")); tmp=OUT/f"tmp_{a}.mp4"; p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-vf","format=yuv420p","-c:v","libx264","-crf","17","-preset","fast","-g","60",str(tmp)],stdin=subprocess.PIPE)
    for t,j in page_frames([k/FPS for k in range(a,b)]): p.stdin.write(j)
    p.stdin.close(); assert p.wait()==0; tmp.rename(OUT/f"part_{a}.mp4"); sys.exit()
# ---------------- sound (all synthesised, no music)
import sound; fx=sound.effects(END)
n=len(fx); V=np.zeros(n); v,sr=sf.read(HERE/"audio/narr.flac"); v=resample_poly(v,SR,sr); V[:min(n,len(v))]=v[:n]; sf.write(OUT/"v0.wav",V,SR)
def ff(src,af,dst): subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-af",af+f",aresample={SR}","-ac","2",str(dst)],check=True); return sf.read(dst)[0]
V2=ff(OUT/"v0.wav","highpass=f=75,equalizer=f=280:t=q:w=1.2:g=-1.5,equalizer=f=3400:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=7",OUT/"v.wav")[:n]; mix=np.zeros((n,2)); mix[:len(V2)]+=V2
env=np.abs(V2).max(1); k=int(.02*SR); e=np.convolve(env,np.ones(k)/k,"same"); e=np.maximum.reduce([np.roll(e,s*k) for s in range(-4,8)]); duck=np.ones(n); duck[:len(e)]=1-.45*np.clip(e/.10,0,1); fx=np.tanh(fx*.9); F=fx*duck[:,None]*.62; mix+=F
if END>REC:
    for f,o in(("100001",0.),("100002",D1)): R=ff(HERE/f"audio/{f}.mp3","loudnorm=I=-14.5:TP=-1.5:LRA=9",OUT/f"r{f}.wav"); a=int((REC+o)*SR); m=min(len(R),n-a); mix[a:a+m]+=R[:m]
mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]; sf.write(OUT/"m0.wav",mix,SR,subtype="FLOAT"); sf.write(OUT/"fx_stem.wav",F,SR,subtype="FLOAT"); sf.write(OUT/"voice_stem.wav",mix-F,SR,subtype="FLOAT")
# loudness: the owner asked for a louder film (27 Dec): -11 LUFS instead of -14.5; gentle compression, one fixed gain, limiter
LUFS=-11.0; meas=lambda p:float(re.findall(r"I:\s+(-?[\d.]+) LUFS",subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(p),"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr)[-1])
comp="acompressor=threshold=-20dB:ratio=2:attack=12:release=180:makeup=1"; ff(OUT/"m0.wav",comp,OUT/"m1.wav"); g=LUFS-meas(OUT/"m1.wav")
for _ in range(4): ff(OUT/"m1.wav",f"volume={g:.2f}dB,alimiter=limit=0.80:level=false:attack=4:release=70",OUT/"mix.wav"); e_=LUFS-meas(OUT/"mix.wav"); g+=e_
print("loudness",meas(OUT/"mix.wav"),"gain",round(g,1)); print("sound",round(n/SR,2),"s")
if "--audio-only" in sys.argv: sys.exit()
N=int(round(END*FPS)); P=2; cu=[round(N*i/P) for i in range(P+1)]; ps=[subprocess.Popen([sys.executable,__file__,str(OUT),str(PL),f"--end={END}",f"--part={cu[i]}-{cu[i+1]}"]) for i in range(P)]; assert all(p.wait()==0 for p in ps)
(OUT/"l.txt").write_text("".join(f"file 'part_{cu[i]}.mp4'\n" for i in range(P))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(OUT/"l.txt"),"-i",str(OUT/"mix.wav"),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(OUT/"horse.mp4")],check=True); print("video",OUT/"horse.mp4")
