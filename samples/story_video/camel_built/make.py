"""The camel film: plates (film.py on render-work) + captions, counters, dust (page.html) + narration, recitation, sound.
python3 make.py OUTDIR PLATES_DIR [--stills=t1,t2] [--audio-only]     PLATES_DIR holds old/ and new/ (see timing.py)
Verse and meaning: content.get('quran:88:17') only. Recitation: Alafasy_128kbps 088017 (everyayah), CTC word times."""
import json,sys,subprocess,re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2]; sys.path[:0]=[str(REPO/"scripts"),str(HERE)]
from content import get; import render as rr
A=[a for a in sys.argv[1:] if not a.startswith("--")]; OUT=Path(A[0]); OUT.mkdir(parents=True,exist_ok=True); PL=Path(A[1]).resolve(); FPS,SR=30,48000
ST=next((a.split("=",1)[1] for a in sys.argv if a.startswith("--stills=")),None)
from timing import L,CUT,REC,MEAN,LOGO,END,plan
T=[a for a,b in L["times"]]
CAPS="""Say your job | is to make | an *animal* | for the *desert.* | It takes | one step, | and its *feet* | *sink* into | the sand. | So you make them | *big* and *soft,* | like *snowshoes.* | Now it walks fine, | but there's | *no* *food* | for days. | So you pack it | a *lunch,* | *36* *kilos* | of *fat.* | But fat is like | a *thick* *coat,* | it's way | *too* *hot.* | So you take it | off the body, | and *pile* it | all up | on the *back.* | Then a | *big* *wind* comes. | *Sand* flies in, | so you make | a *nose* | that *shuts* | like a *door.* | And an | *extra* *eyelid* | that *cleans* | the eye, | like a *car* *wiper.* | But with | every *breath,* | it *loses* *water,* | so you fill | the *nose* with | *tiny* *folds* | that *catch* | the water | on its way out. | Now it's | *hungry* again, | and all it finds | is *thorns,* | so you make | the *lips* *tough* | and line | the *mouth* | with *little* *spikes* | so the thorns | *don't* *hurt.* | At last, | it finds *water.* | It drinks over | *100* *litres* | in *13* *minutes.* | That's | *300* *cans* | of soda. | Normal | *blood* *cells* | would *pop* | like *balloons,* | so you make | them *oval,* | and now they can | *stretch* to | *double* their size. | Put the *skin* on | and look, | it's a *camel.* | But you | didn't *make* it."""
tok=[w for s in json.load(open(HERE/"audio/asr_0.json"))["segments"] for w in s["words"]]; k0=[k for k in tok[0] if k in("word","w","text")][0]; g=lambda w,k:w.get(k,w.get(k[0]))
caps=[];i=0
for ch in CAPS.split("|"):
    W=[]
    for w in ch.split():
        t=w.replace("*",""); a=tok[i]; n=lambda x:re.sub(r"[^a-z0-9]","",x.lower())
        if n(t)!=n(a[k0]) and n(t) not in("litres",): print("word differs:",t,a[k0])
        W.append(dict(t=t,k="*" in w,s=round(g(a,"start"),3),e=round(g(a,"end"),3))); i+=1
    caps.append(dict(w=W,s=W[0]["s"]-.03,e=W[-1]["e"]))
x=T[20]; d=g(tok[i+1],"start"); caps.append(dict(w=[dict(t="Allah",k=True,s=x,e=d),dict(t="did.",k=False,s=d,e=d+.3)],s=x-.03,e=REC-.45))
for a,b in zip(caps,caps[1:]): a["e"]=min(b["s"],a["e"]+.55)
q=get("quran:88:17"); ctc=json.load(open(HERE/"audio/088017_ctc.json")); words=rr._arabic_words(q["arabic_display"]); assert [w.replace("\xa0"," ") for w in words]==[w.replace("\xa0"," ") for w in ctc["words"]]
en=(q["english"]+"?").split(); me=[w for s in json.load(open(HERE/"audio/asr_1.json"))["segments"] for w in s["words"]]; assert len(en)==len(me),(en,me)
data=dict(cut=CUT,caps=caps,rec=REC,mean=MEAN,mdur=L["meaning_dur"],verse=dict(words=words,times=ctc["times"],end=6.0,en=en,et=[g(w,"start") for w in me],ref="AL-GHASHIYAH 88:17"),logo=LOGO,logod=(REPO/"samples/logo_draw/frames_800").as_uri()+"/")
PLAN=plan()[0]
def plate(k): a,i=PLAN[min(k,len(PLAN)-1)]; return PL/a/f"f_{i:05d}.jpg"
def page_frames(ts):
    from playwright.sync_api import sync_playwright
    run=HERE/"page_run.html"; run.write_text((HERE/"page.html").read_text().replace("__DATA__",json.dumps(data,ensure_ascii=False)).replace("__REPO__",REPO.as_uri()))
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport=dict(width=1080,height=1920)); pg.on("pageerror",lambda e:print("pageerror",e)); pg.goto(run.as_uri()); pg.wait_for_function("window.READY===true"); pg.evaluate("document.fonts.ready"); pg.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
        for t in ts:
            f=plate(int(round(t*FPS))); pg.evaluate("([t,s])=>render(t,s)",[t,f.as_uri() if f.exists() else ""]); yield t,pg.screenshot(type="jpeg",quality=93)
        b.close()
    run.unlink()
if ST:
    for t,b in page_frames([float(x) for x in ST.split(",")]): (OUT/f"s_{t:06.2f}.jpg").write_bytes(b)
    sys.exit()
# ---------------- sound
n=int(END*SR); rng=np.random.default_rng(7); tt=np.arange(n)/SR; mus=np.zeros((n,2)); fx=np.zeros((n,2)); BP=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],btype="band",fs=SR,output="sos"),x,axis=0); LP=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output="sos"),x,axis=0)
def add(b,t0,x,g_=1.,pan=0.):
    i=int(t0*SR); x=np.atleast_2d(x.T).T; x=np.repeat(x,2,1) if x.shape[1]==1 else x; m=min(len(x),n-i)
    if m>0 and i>=0: b[i:i+m]+=x[:m]*g_*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7])
ev=lambda d,a=.005,r=.3:(lambda t:np.clip(t/a,0,1)*np.exp(-t/r))(np.arange(int(d*SR))/SR)
noise=lambda d:rng.standard_normal(int(d*SR))
def tone(f0,f1,d,r=.2,h=(1,.3,.1)):
    t=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(t/d); p=2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(p*(k+1)) for k,a in enumerate(h))*np.clip(t/.004,0,1)*np.exp(-t/r)
def whoosh(d,lo=300,hi=2600,pk=.55):
    x=noise(d); t=np.linspace(0,1,len(x)); e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6); return (BP(x,lo,hi)*e+.5*BP(x,lo*2,hi*2)*e*t)*.6
def thump(g_=1.): return (tone(120,42,.45,.13)+.25*LP(noise(.45),900)*ev(.45,.002,.05))*g_
def squish(d=.4,s=1.): x=noise(d); t=np.arange(len(x))/SR; return BP(x,250*s,1500*s)*(.5+.5*np.sin(2*np.pi*(17+30*t)*t))*np.sin(np.pi*np.clip(t/d,0,1))**.7*.5
def sand(d=.35): return BP(noise(d),900,6500)*ev(d,.02,.10)*.5
def drop(f=900): return tone(f,f*1.9,.10,.035,(1,.15))
def pop(): return tone(420,90,.22,.05)+.6*BP(noise(.22),500,4000)*ev(.22,.001,.03)
C_=CUT
for k in np.arange(.25,C_["sink"],.36): add(fx,k,sand(.3),.10,rng.uniform(-.5,.5)); add(fx,k,thump(),.10)
add(fx,C_["sink"]+.55,thump(),.5); [add(fx,C_["sink"]+.62+i*.13,sand(.5),.30-.02*i,.2) for i in range(9)]; add(fx,C_["sink"]+.62,LP(noise(1.4),300)*np.hanning(int(1.4*SR)),.25)
add(fx,C_["pads"]+.10,sand(.6),.35); add(fx,C_["pads"]+.36,squish(.6,.8),.55); add(fx,C_["pads"]+.36,tone(150,420,.4,.25),.16); add(fx,C_["pads"]+1.05,thump(),.45)
add(fx,C_["hungry"]+.5,LP(noise(1.6),220)*np.hanning(int(1.6*SR)),.35)
for i in range(11): add(fx,C_["fat"]+.15+i*.19,squish(.26,.7+.05*i),.34,(-1)**i*.4); add(fx,C_["fat"]+.15+i*.19,tone(260+i*22,300+i*24,.09,.03),.12)
add(fx,C_["heat"]+.05,BP(noise(2.7),120,900)*np.linspace(0,1,int(2.7*SR))**.7*(.8+.2*np.sin(np.arange(int(2.7*SR))/SR*40)),.30); add(fx,C_["heat"]+.1,BP(noise(1.5),3500,9000)*np.hanning(int(1.5*SR)),.05)
add(fx,C_["hump"]+.45,squish(2.2,.65),.50); add(fx,C_["hump"]+.45,tone(90,210,2.2,1.6),.14); add(fx,C_["hump"]+2.75,thump(),.55); add(fx,C_["hump"]+2.75,squish(.3,.9),.4)
d=C_["breath"]-C_["storm"]+.5; x=np.arange(int(d*SR))/SR; e=np.clip(x/.8,0,1)*np.clip((d-x)/.5,0,1); w1=BP(noise(d),180,900)*(.65+.35*np.sin(x*2.3)); w2=BP(noise(d),900,3800)*(.5+.5*np.sin(x*3.7+1)); add(fx,C_["storm"]-.15,np.stack([(w1+.45*w2)*e,(np.roll(w1,900)+.45*np.roll(w2,500))*e],1),.34)
add(fx,C_["nostril"]+1.95,squish(.35,1.1),.6); add(fx,C_["nostril"]+2.29,thump(),.7); add(fx,C_["nostril"]+2.29,tone(700,260,.12,.03),.2)
for k in(.72,1.72,2.82): add(fx,C_["lid"]+k,whoosh(.42,900,4500),.40); add(fx,C_["lid"]+k+.22,squish(.18,1.6),.25)
b_=BP(noise(1.5),350,1900)*np.hanning(int(1.5*SR)); add(fx,C_["breath"]+.1,b_,.42); [add(fx,C_["breath"]+.25+i*.085,drop(rng.uniform(900,2100)),.10,rng.uniform(-.6,.6)) for i in range(16)]
add(fx,C_["nose"]-.02,whoosh(.8,500,5000,.7),.40); [add(fx,C_["nose"]+.8+i*.088,drop(rng.uniform(1100,2600)),.10,rng.uniform(-.7,.7)) for i in range(32)]
def crunch(): x=np.zeros(int(.16*SR)); [x.__setitem__(slice(j,j+200),x[j:j+200]+rng.standard_normal(200)*np.exp(-np.arange(200)/35)*rng.uniform(.3,1)) for j in rng.integers(0,len(x)-201,14)]; return BP(x,700,7000)
for k in(1.26,2.02,2.66): add(fx,C_["thorn"]+k,crunch(),.6)
add(fx,C_["mouth"]-.02,whoosh(.35,600,4000,.4),.25); [add(fx,C_["mouth"]+1.30+i*.909,crunch(),.55,rng.uniform(-.3,.3)) for i in range(4)]
add(fx,C_["pool"]+.75,drop(500),.4); add(fx,C_["pool"]+.75,BP(noise(.5),500,3500)*ev(.5,.01,.12),.25)
for i in range(10): add(fx,C_["drink"]+.15+i*.46,tone(170,330,.13,.06,(1,.5,.2)),.40); add(fx,C_["drink"]+.32+i*.46,tone(300,150,.12,.05,(1,.4)),.28)
for i in range(24): add(fx,C_["drink"]+.2+i*.105,tone(700+i*25,720+i*25,.04,.012),.05)
for k in np.arange(C_["burst"]+.05,C_["skin"]-.3,.78): add(fx,k,LP(thump(),160),.75); add(fx,k+.20,LP(thump(),140),.48)
add(fx,C_["burst"]+.2,tone(110,300,1.15,2.),.13); [add(fx,C_["burst"]+1.38+i*.18,pop(),.75-.12*i,(-.4,.4,0)[i]) for i in range(3)]
add(fx,C_["oval"]+1.5,tone(120,230,1.5,2.),.13); add(fx,C_["oval"]+2.95,tone(330,495,.5,.25,(1,.2)),.16)
add(fx,C_["skin"]+.02,whoosh(1.7,350,3600,.75),.50); [add(fx,C_["skin"]+.35+i*.09,tone(880*2**(j/12),880*2**(j/12),.7,.22,(1,.2)),.035) for i,j in enumerate((0,2,4,7,9,12,14,16,19,21,24))]
add(fx,C_["real"]+(T[20]-C_["real"])-.05,thump(),.55)
for j,z in enumerate((62,69,74)): x=np.arange(int(2.4*SR))/SR; add(fx,LOGO+.25+j*.16,np.sin(2*np.pi*440*2**((z-69)/12)*x)*np.exp(-x*2.2)*np.clip(x/.02,0,1),.085)
# music: soft plucks over a low pad (D minor pentatonic), building up; it stops before "Allah did" and stays silent for the recitation
stop=T[19]+.95; bpm=100; bt=60/bpm
def pluck(f,d=1.1,g_=1.): t=np.arange(int(d*SR))/SR; return g_*(np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.18*np.sin(6*np.pi*f*t)*np.exp(-t*9))*np.exp(-t*4.2)*np.clip(t/.004,0,1)
N_=lambda m:440*2**((m-69)/12); prog=[(38,(62,65,69,72)),(34,(62,65,70,74)),(41,(60,65,69,72)),(36,(60,64,67,72))]
pat=[0,2,1,3,2,1,3,2]; bar=0; t0=.10
while t0<stop:
    root,ch=prog[bar%4]; lv=.55+.45*min(1,t0/45)
    p=np.arange(int(4*bt*1.08*SR))/SR; e=np.clip(p/.35,0,1)*np.clip((p[-1]-p)/.35,0,1); pad=sum(np.sin(2*np.pi*N_(m)*p*(1+dd)+k) for k,m in enumerate((root+12,root+19,*ch[:2])) for dd in(-.0015,.0015)); add(mus,t0,LP(pad,1100)*e,.022*lv); add(mus,t0,np.sin(2*np.pi*N_(root)*p)*e,.075*lv)
    for j,z in enumerate(pat): add(mus,t0+j*bt/2,pluck(N_(ch[z]+(12 if bar%8>=4 and j%4==3 else 0))),.060*lv,(-.35,.35)[j%2])
    for j in(0,2): add(mus,t0+j*bt,LP(tone(95,45,.3,.09),200),.22*lv)
    if t0>8:
        for j in range(8): add(mus,t0+j*bt/2,BP(noise(.05),6000,12000)*ev(.05,.001,.012),.035*lv*(1. if j%2 else .5),.2)
    t0+=4*bt; bar+=1
mus*=np.clip((stop-tt)/.35,0,1)[:,None]
wd=BP(rng.standard_normal((n,2)),150,700)*(.6+.4*np.sin(tt*.6))[:,None]*.020; wd*=np.clip((tt-T[20])/1.5,0,1)[:,None]*np.clip((LOGO+.3-tt)/1.0,0,1)[:,None]
def ff(src,af,dst): subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-af",af+f",aresample={SR}","-ac","2",str(dst)],check=True); return sf.read(dst)[0]
nb=np.zeros((n,1)); 
for i,(a,b) in enumerate(L["times"]): x,r=sf.read(HERE/f"audio/tts/{i:02d}.flac"); x=np.interp(np.arange(int(len(x)/r*SR))/SR*r,np.arange(len(x)),x); add2=int(a*SR); nb[add2:add2+len(x),0]+=x
x,r=sf.read(HERE/"audio/tts/21.flac"); x=np.interp(np.arange(int(len(x)/r*SR))/SR*r,np.arange(len(x)),x); i=int(MEAN*SR); nb[i:i+len(x),0]+=x
sf.write(OUT/"v0.wav",nb,SR); V=ff(OUT/"v0.wav","highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=7",OUT/"v.wav")[:n]
R_=ff(HERE/"audio/088017.mp3","loudnorm=I=-14.5:TP=-1.5:LRA=9",OUT/"r.wav"); mix=np.zeros((n,2)); mix[:len(V)]+=V; add(mix,REC,R_)
act=LP(np.abs(V).max(1),4); act=np.pad(act,(0,n-len(act))); duck=1-.42*np.clip(act/.05,0,1); fx=np.tanh(fx*.9)*.42; mix+=(mus*1.15+fx*.75)*duck[:,None]+wd
mix[-int(.7*SR):]*=np.linspace(1,0,int(.7*SR))[:,None]; sf.write(OUT/"m0.wav",mix,SR,subtype="FLOAT"); ff(OUT/"m0.wav","alimiter=limit=0.86:level=false,loudnorm=I=-14.5:TP=-1.2:LRA=11",OUT/"mix.wav")
if "--audio-only" in sys.argv: sys.exit()
tmp=OUT/"tmp_v.mp4"; p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-c:v","libx264","-preset","medium" if "--final" in sys.argv else "veryfast","-crf","19","-pix_fmt","yuv420p",str(tmp)],stdin=subprocess.PIPE)
for _,b in page_frames([i/FPS for i in range(int(END*FPS))]): p.stdin.write(b)
p.stdin.close(); assert p.wait()==0
subprocess.run(["ffmpeg","-y","-v","error","-i",str(tmp),"-i",str(OUT/"mix.wav"),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(OUT/"camel_built.mp4")],check=True); print("ok",END)
