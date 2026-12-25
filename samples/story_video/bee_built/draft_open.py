"""Draft of the opening: frames + channel voice + synthesised sound + captions and labels. python3 draft_open.py FRAMES VOICEDIR OUT.mp4"""
import sys,glob,subprocess,os,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt,resample_poly
FR,VD,OUT=sys.argv[1:4]; F=sorted(glob.glob(FR+"/*.jpg")); FPS=30; D=len(F)/FPS; SR=48000; n=int(D*SR); rng=np.random.default_rng(3); W0,H0=Image.open(F[0]).size; W,H=1080,1920; K=W/1080
HERE=os.path.dirname(os.path.abspath(__file__)); BF="/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"; BF=BF if os.path.exists(BF) else HERE+"/../kahf_turning/fonts/Poppins-Bold.ttf"
LINES=[("00",[("You're making",0),("an *animal*",0),("that turns",0),("*flowers*",0),("into *food.*",0)]),("01",[("And it's",0),("*lighter*",0),("than a",0),("*paperclip!*",0)]),("02a",[("But its *wings*",0),("are *tiny.*",0)])]
T_CLIP=3.80
# voice: trim silence, place, chunk times by letters
def voice(i):
    a,sr=sf.read(f"{VD}/{i}.wav"); a=resample_poly(a,SR,sr); e=np.abs(a)>.012; j=np.flatnonzero(e); return a[max(0,j[0]-900):j[-1]+3500]
V=np.zeros(n); t=.10; CH=[]
for i,ch in LINES:
    a=voice(i); d=len(a)/SR; m=min(len(a),n-int(t*SR)); V[int(t*SR):int(t*SR)+m]+=a[:m]; w=np.array([len(c.replace("*",""))+2 for c,_ in ch],float); s=t+np.r_[0,np.cumsum(w)/w.sum()]*(d-.08); CH+=[(s[k],s[k+1],c) for k,(c,_) in enumerate(ch)]; print(i,round(t,2),round(t+d,2)); t+=d+.14
fx=np.zeros((n,2)); BP=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],btype="band",fs=SR,output="sos"),x); LP=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output="sos"),x)
def add(t0,x,g=1.,pan=0.):
    i=int(t0*SR); m=min(len(x),n-i)
    if m>0 and i>=0: fx[i:i+m]+=x[:m,None]*g*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7])
noise=lambda d:rng.standard_normal(int(d*SR)); ev=lambda d,a,r:(lambda t:np.clip(t/a,0,1)*np.exp(-t/r))(np.arange(int(d*SR))/SR)
def click(f=1700,b=1.): d=.09; t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*t)*np.exp(-t/.010)+.6*np.sin(2*np.pi*f*2.7*t)*np.exp(-t/.005)+.5*BP(noise(d),1800,8000)*np.exp(-t/.006)+b*.7*np.sin(2*np.pi*f*.23*t)*np.exp(-t/.02))
def whoosh(d,lo=300,hi=2600,pk=.55): x=noise(d); t=np.linspace(0,1,len(x)); e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6); return BP(x,lo,hi)*e*.6
def thump(f=120): t=np.arange(int(.5*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(.35)**(t/.5))/SR)*np.exp(-t/.13)+.4*LP(noise(.5),1200)*np.exp(-t/.03)
def buzz(d,f0=150,f1=190):
    t=np.arange(int(d*SR))/SR; f=f0+(f1-f0)*t/d+6*np.sin(t*21)+3*np.sin(t*57); p=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(p*k+k)/k**1.1 for k in range(1,14)); return LP(np.tanh(x*.8),3200)*(.8+.2*np.sin(t*33))
arr=[.34]+[.44+.085*i+.045*k for i in range(6) for k in (0,2,4)]+[.98+.115*k for k in range(6)]+[1.70,1.82,2.02,2.08,2.12,2.18,2.40,2.46,2.52,2.58]
for k,a in enumerate(arr): add(a-.02,click(rng.uniform(1300,2600),1. if k%4==0 else .4),.17 if a<2.3 else .26,rng.uniform(-.6,.6))
for a,g in((.34,.5),(1.82,.55),(2.42,.35)): add(a,thump(150),g)
add(0,whoosh(.9,400,3000,.2),.30); add(.55,whoosh(1.1,500,4200,.6),.18); add(2.05,whoosh(.45,700,5000,.8),.30); add(2.62,buzz(.42,190,150)*np.hanning(int(.42*SR)),.10)
t=np.arange(int(.42*SR))/SR; add(T_CLIP-.42,np.sin(2*np.pi*np.cumsum(1500-1500*t)/SR)*(t/.42)**2,.07); add(T_CLIP-.01,thump(170),1.0); add(T_CLIP,click(900),.7); add(T_CLIP+.02,BP(noise(.4),2500,9000)*ev(.4,.001,.05),.35)
add(T_CLIP+.05,whoosh(.8,300,3800,.25),.75); t=np.arange(int(.55*SR))/SR; add(T_CLIP+.06,np.sin(2*np.pi*np.cumsum(260+700*(t/.55)**.7+18*np.sin(t*70))/SR)*np.exp(-t/.22),.16)
d=D-T_CLIP-.12; add(T_CLIP+.12,buzz(d,170,235)*np.clip(np.arange(int(d*SR))/SR/.15,0,1),.085)
air=LP(noise(D),700)*.018; fx+=air[:n,None]
def lvl(x,db): r=np.sqrt(np.mean(x[np.abs(x)>.01]**2)+1e-9); return x*(10**(db/20)/r)
V=lvl(V,-17); mix=V[:,None]+fx*.55; mix/=max(1,np.abs(mix).max()/.95); sf.write("/tmp/bee/open.wav",mix,SR)
# picture
import cv2
X=np.arange(256)/255.; CV=np.clip(255*np.clip(1.06*X**.88,0,1),0,255).astype(np.uint8)
def grade(im):
    a=cv2.LUT(np.asarray(im),CV).astype(np.int16); g=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.int16)[...,None]; return Image.fromarray(np.clip(g+(a-g)*118//100,0,255).astype(np.uint8))
def text(d,xy,s,f,a=255,fill=(255,255,255),sw=9):
    parts=[]; hl=False
    for w in s.split("*"): 
        if w: parts.append((w,hl))
        hl=not hl
    tot=sum(f.getlength(w) for w,_ in parts); x=xy[0]-tot/2
    for w,_ in parts: d.text((x,xy[1]),w,font=f,fill=(0,0,0,a),anchor="ls",stroke_width=sw,stroke_fill=(0,0,0,a)); x+=f.getlength(w)
    x=xy[0]-tot/2
    for w,h in parts: d.text((x,xy[1]),w,font=f,fill=((255,205,40) if h else fill)+(a,),anchor="ls"); x+=f.getlength(w)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i","/tmp/bee/open.wav","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i,fp in enumerate(F):
    t=i/FPS; im=Image.open(fp).convert("RGB").resize((W,H),Image.LANCZOS); im=grade(im); o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
    for a,b,c in CH:
        if a<=t<b: u=min(1,(t-a)/.09); z=.86+.14*u*(2-u); text(d,(W/2,1455),c,ImageFont.truetype(BF,int(84*z)))
    if T_CLIP+.55<t<4.92: u=min(1,(t-T_CLIP-.55)/.16); z=.6+.4*(1-(1-u)**3)+.10*np.sin(min(1,u)*np.pi); text(d,(W/2,430),"*0.1 GRAM*",ImageFont.truetype(BF,int(128*z)),sw=12)
    im.paste(o,(0,0),o); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
