"""The bee film: plates (film.py on render-work) + captions, labels (page.html) + channel voice, recitation, sound.
python3 make.py OUTDIR PLATES [--stills=t1,t2] [--audio-only]
Verse and meaning: content.get('quran:16:68') only. Recitation: Alafasy_128kbps 016068 (everyayah), word times from quran-align."""
import json,sys,subprocess,re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2]; sys.path[:0]=[str(REPO/"scripts")]
import content; import render as rr
A=[a for a in sys.argv[1:] if not a.startswith("--")]; OUT=Path(A[0]); OUT.mkdir(parents=True,exist_ok=True); PL=Path(A[1]).resolve(); FPS,SR=30,48000
ST=next((a.split("=",1)[1] for a in sys.argv if a.startswith("--stills=")),None); J=json.load(open(HERE/"audio/lines.json")); LN=J["lines"]; REC=J["rec"]; LOGO=round(REC+14.33,3); END=round(LOGO+2.0,3)
CAPS="""You're making | an *animal* | that turns | *flowers* | into *food.* | And it's *lighter* | than a *paperclip!* | But its *wings* | are *tiny.* | It can't | take off. | So you make them | beat *230* *times* | a second. | That burns | *sugar* fast. | So you give it | a *straw.* |
But if it digests | *everything,* | *nothing* gets home. | So you add | a *second* *stomach.* | A *shopping* *bag.* | Now it's full, | and *lost.* | So you put | a *compass* | in its eyes. | But its whole | life's work | won't fill | a *teaspoon!* | It needs *thousands* | of friends. | And it can't *talk.* |
So you teach it | to *dance.* | The dance | is a *map.* | Now there's *nectar* | everywhere, | and *nowhere* | to put it. | So you make *wax* | come out | of its belly, | and it builds | *six-sided* rooms. | But nectar | is *watery.* | It'll go *bad.* | So those same wings | become *fans,* | until it's *thick* | and *golden.* |
*Honey!* | It can last | for *years.* | *Congratulations.* | You just made | a *bee.* | *No.* | You didn't. | *Allah* did."""
W=[w for l in LN for w in l["words"]]; caps=[];i=0
for ch in CAPS.split("|"):
    c=[]
    for w in ch.split(): t,a,b=W[i]; assert w==t,(w,t); c.append(dict(t=w.replace("*",""),k="*" in w,s=a,e=b)); i+=1
    caps.append(dict(w=c,s=c[0]["s"]-.03,e=c[-1]["e"]))
assert i==len(W)
for a,b in zip(caps,caps[1:]): a["e"]=min(b["s"],a["e"]+.45)
caps[-1]["e"]=REC-.32
S=lambda l,k=0:LN[l]["words"][k][1]          # start of word k in line l
labels=[dict(t="0.1",sub="GRAM",s=4.02,e=5.0),dict(t="#",sub="BEATS A SECOND",n=[0,230,9.2,9.95],s=9.2,e=11.45),dict(t="#%",sub="LEFT FOR HOME",n=[100,0,15.75,16.6],s=15.35,e=17.75,bad=16.3),dict(t="?",s=S(7,4)-.05,e=22.33,wob=1),dict(t="1/12",sub="OF A TEASPOON",s=26.05,e=27.0),
 dict(t="6",sub="SIDES",s=S(13,11),e=40.52),dict(t="70%",sub="WATER",s=S(14,3),e=43.32,col="#8fd8ff",bad=S(14,5)),dict(t="#%",sub="WATER",n=[70,18,45.2,47.0],s=45.1,e=47.55,col="#8fd8ff"),dict(t="#",sub="YEAR$",n=[1,10,48.95,49.95],s=48.9,e=50.22)]
q=content.get("quran:16:68"); words=rr._arabic_words(q["arabic_display"]); al=json.load(open(HERE/"audio/align.json"))["016068"]; assert len(words)==len(al)==13; en=content.display_text(q["english"]).split()
# meaning words that belong to each group of Arabic words (highlight only; the text itself is the source's)
plain=[re.sub(r"[^a-z]","",w.lower()) for w in en]; G=[4,2,3,1,4]; k=0; mp=[]; cuts=[plain.index("make"),plain.index("in"),plain.index("the",plain.index("mountains")),len(plain)-1-plain[::-1].index("and")]
for n,w in enumerate(plain): mp.append(sum(n>=c for c in cuts))
grp=[0,0,0,0,1,1,2,2,1,3,3,4,4]
data=dict(caps=caps,labels=labels,bar=dict(s=11.62,d=12.7,r=13.95,e=14.53),bub=dict(s=S(10,5),e=29.84),rec=REC,verse=dict(words=words,times=[[a[2]/1000,a[3]/1000] for a in al],end=14.4,en=en,map=mp,grp=grp,ref="AN-NAHL 16:68"),logo=LOGO,logod=(REPO/"samples/logo_draw/frames_800").as_uri()+"/")
def plate(k): return PL/f"f_{min(k,2112):05d}.jpg"
def page_frames(ts):
    from playwright.sync_api import sync_playwright
    run=HERE/f"page_run_{ts[0]:.2f}.html"; run.write_text((HERE/"page.html").read_text().replace("__DATA__",json.dumps(data,ensure_ascii=False)).replace("__REPO__",REPO.as_uri()))
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport=dict(width=1080,height=1920)); pg.on("pageerror",lambda e:print("pageerror",e)); pg.goto(run.as_uri()); pg.wait_for_function("window.READY===true"); pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
        for t in ts: f=plate(int(round(t*FPS))); pg.evaluate("([t,s])=>render(t,s)",[t,f.as_uri() if f.exists() else ""]); yield t,pg.screenshot(type="jpeg",quality=92)
        b.close()
    run.unlink()
if ST:
    for t,b in page_frames([float(x) for x in ST.split(",")]): (OUT/f"s_{t:06.2f}.jpg").write_bytes(b)
    sys.exit()
PART=next((tuple(map(int,x.split("=")[1].split("-"))) for x in sys.argv if x.startswith("--part=")),None)
if PART:
    a,b=PART; tmp=OUT/f"tmp_{a}.mp4"; p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-vf","format=yuv420p","-c:v","libx264","-crf","17","-preset","fast","-g","60",str(tmp)],stdin=subprocess.PIPE)
    for t,j in page_frames([k/FPS for k in range(a,b)]): p.stdin.write(j)
    p.stdin.close(); assert p.wait()==0; tmp.rename(OUT/f"part_{a}.mp4"); sys.exit()
# ---------------- sound (all synthesised, no music)
n=int(END*SR); rng=np.random.default_rng(7); fx=np.zeros((n,2)); BP=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],btype="band",fs=SR,output="sos"),x,axis=0); LP=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output="sos"),x,axis=0)
def add(t0,x,g_=1.,pan=0.,b=None):
    b=fx if b is None else b; i=int(t0*SR); x=np.atleast_2d(x.T).T; x=np.repeat(x,2,1) if x.shape[1]==1 else x; m=min(len(x),n-i)
    if m>0 and i>=0: b[i:i+m]+=x[:m]*g_*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7])
ev=lambda d,a=.005,r=.3:(lambda t:np.clip(t/a,0,1)*np.exp(-t/r))(np.arange(int(d*SR))/SR); noise=lambda d:rng.standard_normal(int(d*SR)); han=lambda d:np.hanning(int(d*SR))
def tone(f0,f1,d,r=.2,h=(1,.3,.1)): t=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(t/d); p=2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(p*(k+1)) for k,a in enumerate(h))*np.clip(t/.004,0,1)*np.exp(-t/r)
def whoosh(d,lo=300,hi=2600,pk=.55): x=noise(d); t=np.linspace(0,1,len(x)); e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6); return (BP(x,lo,hi)*e+.5*BP(x,lo*2,min(hi*2,18000))*e*t)*.6
def thump(f=120): return tone(f,f*.35,.45,.13)+.25*LP(noise(.45),900)*ev(.45,.002,.05)
def click(f=1700,b=1.): d=.09; t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*f*t)*np.exp(-t/.010)+.6*np.sin(2*np.pi*f*2.7*t)*np.exp(-t/.005)+.5*BP(noise(d),1800,8000)*np.exp(-t/.006)+b*.7*np.sin(2*np.pi*f*.23*t)*np.exp(-t/.02)
def drop(f=900): return tone(f,f*1.9,.10,.035,(1,.15))
def bub(f=300): return tone(f,f*2.2,.12,.05,(1,.1))
def pop(): return tone(420,90,.22,.05)+.6*BP(noise(.22),500,4000)*ev(.22,.001,.03)
def buzz(d,f0=200,f1=230,a=.12,r=.15):
    t=np.arange(int(d*SR))/SR; f=np.interp(t,np.linspace(0,d,2 if np.isscalar(f0) else len(f0)),[f0,f1] if np.isscalar(f0) else f0)+5*np.sin(t*21)+3*np.sin(t*57); p=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(p*k+k)/k**1.15 for k in range(1,13)); return LP(np.tanh(x*.8),2600)*(.82+.18*np.sin(t*33))*np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def pour(d): x=BP(noise(d),350,2200)*(.6+.4*LP(np.abs(noise(d)),14)*9); return x*np.clip(np.arange(len(x))/SR/.1,0,1)
T=3.55; TL=7.0
for k,a in enumerate([.34]+[.44+.085*i+.045*k for i in range(6) for k in (0,2,4)]+[.98+.115*k for k in range(6)]+[1.70,1.82,2.02,2.08,2.12,2.18,2.40,2.46,2.52,2.58]): add(a-.02,click(rng.uniform(1300,2600),1. if k%4==0 else .4),.13 if a<2.3 else .20,rng.uniform(-.6,.6))
for a,g in((.34,.4),(1.82,.45),(2.42,.3)): add(a,thump(150),g)
add(0,whoosh(.9,400,3000,.2),.26); add(2.05,whoosh(.45,700,5000,.8),.25); t=np.arange(int(.42*SR))/SR; add(T-.42,np.sin(2*np.pi*np.cumsum(1500-1500*t)/SR)*(t/.42)**2,.05); add(T-.01,thump(170),.9); add(T,click(900),.6); add(T+.02,BP(noise(.4),2500,9000)*ev(.4,.001,.05),.3); add(T+.25,whoosh(.8,300,3800,.3),.65)
add(T+.3,buzz(2.7,150,185),.045); add(6.4,whoosh(.6,250,2600,.85),.55); add(TL,thump(140),1.0); add(TL,BP(noise(.3),900,6000)*ev(.3,.001,.04),.4); add(TL+.34,thump(150),.45); add(TL+.52,thump(160),.2); [add(TL+.35+i*.11,click(rng.uniform(900,1500),.3),.07,rng.uniform(-.5,.5)) for i in range(9)]
# wings start: rising buzz, then flight
for i in range(5): add(8.62+i*.13,whoosh(.10,500,3000,.5),.35)
add(9.15,buzz(2.4,[60,150,225,235,238],None,.05,.2),.12); add(9.35,whoosh(.9,600,5000,.6),.4); add(9.85,whoosh(.7,300,3000,.3),.5); [add(9.45+i*.05,click(rng.uniform(1500,3500),.1),.05,rng.uniform(-.8,.8)) for i in range(14)]
add(11.5,buzz(1.35,[215,175,190,150,120],None,.05,.25),.10); add(12.82,thump(170),.35); add(13.42,whoosh(.36,700,5000,.85),.45); add(13.78,pop(),.45); [add(13.98+i*.085,bub(rng.uniform(260,420)),.16) for i in range(7)]
add(14.62,tone(300,900,.5,.4,(1,.5,.25)),.07); [add(14.95+i*.045,bub(rng.uniform(320,620)),.09) for i in range(14)]; [add(15.75+i*.075,bub(rng.uniform(180,340)),.13,rng.uniform(-.4,.4)) for i in range(11)]; add(16.55,tone(260,120,.5,.22),.16)
add(18.22,whoosh(.56,400,3500,.85),.4); add(18.78,thump(180),.5); add(18.78,BP(noise(.35),1500,9000)*ev(.35,.002,.07),.35); [add(19.05+i*.055,bub(rng.uniform(300,520)),.11) for i in range(20)]
add(20.38,buzz(1.95,[225,205,232,200,228],None),.10); add(21.4,tone(520,330,.25,.12),.10); add(22.62,whoosh(.8,600,5200,.9),.4); [add(22.66+i*.055,click(2600,.1),.05) for i in range(13)]; add(23.42,click(1500),.55); add(23.42,tone(1250,1240,.7,.22,(1,.2,.4)),.08)
add(24.42,buzz(1.9,228,222),.075); add(25.2,tone(900,420,.42,.4,(1,.1)),.05); add(25.62,drop(620),.35); add(25.62,tone(1760,1755,1.4,.5,(1,.35,.6)),.07); add(25.7,whoosh(.75,250,3000,.5),.5)
for i in range(70): add(27.30+1.1*rng.uniform()**.8,pop() if i%4==0 else bub(rng.uniform(380,900)),.07 if i%4==0 else .06,rng.uniform(-.9,.9))
add(28.45,whoosh(.55,300,3500,.6),.4); [add(S(10,5)+.12+i*.20,bub(330),.12) for i in range(3)]
for a,b in((29.95,30.8),(31.35,32.05)): add(a,buzz(b-a,235,260,.05,.08)*(.35+.65*(np.sin(np.arange(int((b-a)*SR))/SR*46)>-.2)),.10)
[add(31.75+k*.075,click(1900+k*90,.2),.10,-.3+.06*k) for k in range(11)]; add(31.9,whoosh(.8,300,3000,.5),.35); add(32.72,thump(150),.6); add(32.72,click(1200),.5)
for i in range(120): tt=33.50+2.75*(i/120)**.85; add(tt,drop(rng.uniform(420,1100)),rng.uniform(.04,.11),rng.uniform(-.9,.9)); (i%9==0) and add(tt,thump(130),.18)
add(36.48,buzz(1.9,228,236),.07); [add(36.92+.17*i+.07*s,click(2300+150*i,.2),.13,-.3+.6*s) for i in range(4) for s in(0,1)]; add(38.0,whoosh(.45,600,5000,.6),.4)
for i in range(64): add(38.45+1.95*(i/64)**.9,click(rng.uniform(700,1500),.8),.07,rng.uniform(-.8,.8))
[add(40.6+i*.17,drop(rng.uniform(700,1500)),.10,rng.uniform(-.7,.7)) for i in range(9)]; add(42.05,tone(210,120,.9,.5,(1,.6,.4)),.10); [add(42.1+rng.uniform()*1.1,bub(rng.uniform(140,330)),.10,rng.uniform(-.6,.6)) for _ in range(26)]
add(43.35,buzz(1.05,230,236),.10); add(44.38,pop(),.6); x=noise(1.35); add(44.4,BP(x,200,1500)*(.7+.3*np.sin(np.arange(len(x))/SR*2*np.pi*20))*np.clip(np.arange(len(x))/SR/.2,0,1),.17); add(45.68,pop(),.4); add(45.7,buzz(1.95,[225,238,240,236],None),.115); add(45.7,BP(noise(1.9),300,1600)*han(1.9),.12)
add(47.6,pour(.92)*np.clip(1-(np.arange(int(.92*SR))/SR-.8)/.12,0,1),.28); [add(47.62+i*.06,bub(180+i*16),.10) for i in range(14)]; add(48.75,thump(140),.7); add(48.75,click(700),.5); [add(48.95+i*.10,click(2400,.1),.10) for i in range(10)]; add(48.9,whoosh(1.2,400,3000,.6),.18)
[add(50.6+i*.085,tone(700*2**(i%5/6),720*2**(i%5/6),.25,.09,(1,.2)),.045,rng.uniform(-.5,.5)) for i in range(16)]; add(50.65,BP(noise(1.5),2500,9000)*han(1.5),.09); add(50.35,pop(),.35); [add(50.4+rng.uniform()*1.6,BP(noise(.05),3000,9000)*ev(.05,.001,.01),.12,rng.uniform(-.8,.8)) for _ in range(20)]
# "No." : short silence first, then the golden field
fx[int(52.60*SR):int(52.82*SR)]*=.0; add(52.84,LP(thump(90),400),.7); d=LOGO-52.9; x=np.arange(int(d*SR))/SR; air=np.stack([LP(noise(d),500),LP(noise(d),500)],1)*np.clip(x/1.5,0,1)[:,None]*np.clip((d-x)/1.2,0,1)[:,None]; add(52.9,air,.10); add(52.95,buzz(3.0,226,214,.4,.9),.05); add(56,buzz(LOGO-56.2,[212,220,208,222,214],None,.8,1.2),.016)
# mix
V=np.zeros(n); v,sr=sf.read(HERE/"audio/narr.flac"); v=resample_poly(v,SR,sr); V[:len(v)]=v[:n]; sf.write(OUT/"v0.wav",V,SR)
def ff(src,af,dst): subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-af",af+f",aresample={SR}","-ac","2",str(dst)],check=True); return sf.read(dst)[0]
V2=ff(OUT/"v0.wav","highpass=f=75,equalizer=f=280:t=q:w=1.2:g=-1.5,equalizer=f=3400:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=7",OUT/"v.wav"); R=ff(HERE/"audio/016068.mp3","loudnorm=I=-14.5:TP=-1.5:LRA=9",OUT/"r.wav")
env=np.abs(V2).max(1); k=int(.02*SR); e=np.convolve(env,np.ones(k)/k,"same"); e=np.maximum.reduce([np.roll(e,s*k) for s in range(-4,8)]); duck=1-.42*np.clip(e/.10,0,1); fx=np.tanh(fx*.9); mix=np.zeros((n,2)); mix[:len(V2)]+=V2[:n]; mix[:n]+=fx[:n]*duck[:n,None]*.62; add(REC,R,1.,0,mix)
mix[-int(.7*SR):]*=np.linspace(1,0,int(.7*SR))[:,None]; sf.write(OUT/"m0.wav",mix,SR,subtype="FLOAT"); ff(OUT/"m0.wav","alimiter=limit=0.86:level=false,loudnorm=I=-14.5:TP=-1.2:LRA=11",OUT/"mix.wav"); print("sound ok",round(n/SR,2),"s, voice peak",round(float(np.abs(V2).max()),2),"fx rms under voice")
if "--audio-only" in sys.argv: sys.exit()
N=int(round(END*FPS))
if not any(x.startswith("--part=") for x in sys.argv):
    P=2; cu=[round(N*i/P) for i in range(P+1)]; ps=[subprocess.Popen([sys.executable,__file__,str(OUT),str(PL),f"--part={cu[i]}-{cu[i+1]}"]) for i in range(P)]; assert all(p.wait()==0 for p in ps)
    (OUT/"l.txt").write_text("".join(f"file 'part_{cu[i]}.mp4'\n" for i in range(P))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(OUT/"l.txt"),"-i",str(OUT/"mix.wav"),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(OUT/"bee.mp4")],check=True); print("video",OUT/"bee.mp4"); sys.exit()
