"""all effects are synthesised here, no samples, no music. effects(END) -> stereo array"""
import numpy as np
from scipy.signal import butter,sosfilt
from cues import *
SR=48000; rng=np.random.default_rng(7)
BP=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],btype="band",fs=SR,output="sos"),x,axis=0); LP=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output="sos"),x,axis=0)
ev=lambda d,a=.005,r=.3:(lambda t:np.clip(t/a,0,1)*np.exp(-t/r))(np.arange(int(d*SR))/SR); noise=lambda d:rng.standard_normal(int(d*SR)); han=lambda d:np.hanning(int(d*SR))
def tone(f0,f1,d,r=.2,h=(1,.3,.1)): t=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(t/d); p=2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(p*(k+1)) for k,a in enumerate(h))*np.clip(t/.004,0,1)*np.exp(-t/r)
def whoosh(d,lo=300,hi=2600,pk=.55): x=noise(d); t=np.linspace(0,1,len(x)); e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6); return (BP(x,lo,hi)*e+.5*BP(x,lo*2,min(hi*2,18000))*e*t)*.6
def thump(f=120): return tone(f,f*.35,.45,.13)+.25*LP(noise(.45),900)*ev(.45,.002,.05)
def click(f=1700,b=1.): d=.09; t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*f*t)*np.exp(-t/.010)+.6*np.sin(2*np.pi*f*2.7*t)*np.exp(-t/.005)+.5*BP(noise(d),1800,8000)*np.exp(-t/.006)+b*.7*np.sin(2*np.pi*f*.23*t)*np.exp(-t/.02)
def clack(f=900):
    """two dry bones meeting"""
    d=.16; t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*t+k)*np.exp(-t/r) for k,a,r in((1,1,.030),(2.76,.55,.014),(5.4,.3,.007)))+.35*BP(noise(d),1500,7000)*np.exp(-t/.004)
def hoof(g=1.): d=.30; return tone(95,42,d,.07,(1,.25))+.5*LP(noise(d),500)*ev(d,.002,.045)+.10*BP(noise(d),1200,5000)*ev(d,.004,.05)
class Mix:
    def __init__(s,end): s.n=int(end*SR); s.x=np.zeros((s.n,2))
    def __call__(s,t0,x,g=1.,pan=0.):
        i=int(t0*SR); x=np.atleast_2d(x.T).T; x=np.repeat(x,2,1) if x.shape[1]==1 else x
        if i<0: x=x[-i:]; i=0
        m=min(len(x),s.n-i)
        if m>0: s.x[i:i+m]+=x[:m]*g*np.array([1-max(0,pan)*.7,1+min(0,pan)*.7])
def gallop(add,a,b,g=.5,sp=11.6,stride=6.5,off=(0.,.12,.36,.50),ph0=0.):
    """four beats and a rest, like a real gallop"""
    T=stride/sp; k=int(-1)
    while k*T<b-a:
        for j,o in enumerate(off):
            t=a+(k+o-ph0)*T
            if a<=t<b: add(t,hoof(),g*(1. if j in(1,3) else .75),-.25 if j%2 else .25)
        k+=1
def wind(add,a,b,g=.05): d=b-a; x=np.arange(int(d*SR))/SR; w=np.stack([LP(noise(d),420),LP(noise(d),420)],1)*(.7+.3*np.sin(x*2.1))[:,None]*np.clip(x/.15,0,1)[:,None]*np.clip((d-x)/.15,0,1)[:,None]; add(a,w,g)
def effects(end):
    add=Mix(end); B=T0["b"]
    # A: loose legs gallop, bones lock in, the count to 70
    import shot_times as st
    wind(add,0,B,.10); gallop(add,0,B,.85)
    for k,(t,s) in enumerate(st.LAND): add(t-.01,clack(700+900*((k*37)%11)/11 if s<1 else 420),(.05 if t<2.3 else .04)*(1 if s<1 else 2.2),.8*np.sin(k*2.1))
    add(.0,whoosh(.55,250,1600,.4),.10); add(.75,whoosh(.7,250,1800,.6),.10); add(1.45,whoosh(.55,300,2000,.8),.12); add(1.90,thump(120),.55); add(2.62,tone(180,520,.75,.6,(1,.3)),.035); add(3.35,thump(140),.35)
    # B: six people land, the toe breaks
    wind(add,B,T0["c"],.05)
    for k,d in enumerate(DROP): add(B+d-.16,whoosh(.2,300,1500,.8),.10,-.3+.12*k); add(B+d,thump(130-9*k),.62); add(B+d+.01,clack(520-40*k),.10); add(B+d+.03,tone(210+30*k,120+18*k,.22,.09,(1,.4)),.05)
    add(B+1.70,whoosh(.45,250,1500,.6),.22); add(BREAK-.42,BP(noise(.42),300,900)*np.linspace(0,1,int(.42*SR))**2*(np.sin(np.arange(int(.42*SR))/SR*2*np.pi*34)>.2),.05)
    add(BREAK,clack(640),.55); add(BREAK,BP(noise(.12),900,9000)*ev(.12,.0008,.018),.75); add(BREAK+.045,clack(980),.28); add(BREAK+.01,thump(95),.7); [add(BREAK+.12+i*.05,clack(1500+rng.uniform(-300,500)),.05,rng.uniform(-.6,.6)) for i in range(7)]
    more(add); return add.x
def pop(f=420): return tone(f,f*.22,.22,.05)+.5*BP(noise(.22),500,3000)*ev(.22,.001,.03)
def drop(f=900): return tone(f,f*1.9,.10,.035,(1,.15))
def clang(f=310): d=.7; t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*t+k)*np.exp(-t/r) for k,a,r in((1,1,.16),(2.32,.7,.11),(3.9,.5,.07),(6.1,.3,.04)))*.6+.5*BP(noise(d),1200,7000)*np.exp(-t/.006)
def boing(f=170,d=.55): t=np.arange(int(d*SR))/SR; w=1+.55*np.exp(-t/.16)*np.sin(2*np.pi*19*t); p=2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.05))*w)/SR; return (np.sin(p)+.35*np.sin(2.01*p)+.2*np.sin(3.02*p))*np.exp(-t/.17)*np.clip(t/.004,0,1)
def lock(): d=.22; a=clack(1900)[:int(.16*SR)]; x=np.zeros(int(d*SR)); x[:len(a)]+=a*.7; k=int(.055*SR); b=clang(620)[:len(x)-k]; x[k:k+len(b)]+=b*.8; return x
def breath(d=.42,lo=250,hi=1500): x=noise(d); t=np.linspace(0,1,len(x)); return BP(x,lo,hi)*np.sin(np.pi*t**.6)**1.5
def growl(d,f=42): t=np.arange(int(d*SR))/SR; x=LP(noise(d),260)*(.55+.45*np.sign(np.sin(2*np.pi*(f+4*np.sin(t*5))*t)))+.4*np.sin(2*np.pi*f*1.5*t+2*np.sin(t*37)); return LP(x,420)*np.hanning(len(t))**.5
def heart(): return np.concatenate([tone(58,38,.16,.05),np.zeros(int(.06*SR)),.7*tone(52,34,.2,.05)])
def more(add):
    c,d,s,e,f,g,h,i_,j,k,l,m,n=[T0[x] for x in "cdsefghijklmn"]
    # C mend, toe, nail, hoof
    wind(add,c,s,.05); add(c+.18,clack(760),.30); add(c+.20,thump(150),.25); add(c+.10,tone(140,330,.36,.3,(1,.3)),.12); add(8.40,pop(520),.40); add(8.44,whoosh(.45,300,2200,.5),.22); add(8.80,tone(150,95,.75,.6,(1,.6,.4,.3)),.07); add(8.85,whoosh(.7,200,1300,.7),.18); add(9.54,thump(120),.55); add(9.55,clack(430),.18); add(10.00,hoof(),.8); add(10.00,thump(90),.55)
    # D hammer
    for q,a in zip((10.98,11.64,12.22),(.75,.85,1.1)): add(q-.20,whoosh(.2,250,1500,.9),.16*a); add(q,thump(82),1.0*a); add(q,hoof(),.7*a); add(q+.004,clang(290),.16*a,.3); [add(q+.10+.04*z,clack(900+120*z),.018,rng.uniform(-.7,.7)) for z in range(5)]
    # S springs, E muscles, F blood
    gallop(add,s,e,.70,sp=7.4); [add(13.06+.075*q,boing(150+22*q),.16,-.4+.27*q) for q in range(4)]; [add(13.62+.2*q,boing(120+16*(q%3),.35),.075,-.3+.2*(q%4)) for q in range(4)]
    wind(add,e,f,.09); gallop(add,e,f,.85,sp=12.4,ph0=.2); add(e,whoosh(.65,180,1500,.6),.35); add(e+.05,LP(noise(.6),500)*han(.6),.25); [add(15.55+.40*q,breath(.30 if q%2 else .26,300,1300 if q%2 else 1900),.05+.012*q) for q in range(5)]; [add(15.6+.5*q,heart(),.45) for q in range(4)]
    wind(add,f,g,.07); gallop(add,f,g,.60); add(18.10,clang(150),.10); add(18.42,thump(110),.45); [add(19.32+.055*q,clack(1500),.045) for q in range(7)]; add(19.77,pop(300),.40); x=LP(noise(1.15),700)*(.6+.4*np.sin(np.arange(int(1.15*SR))/SR*2*np.pi*7)); add(19.80,x*np.clip(np.arange(len(x))/SR/.08,0,1)*np.linspace(1,.5,len(x)),.30); [add(19.85+rng.uniform()*1.0,tone(rng.uniform(150,290),rng.uniform(330,480),.12,.05,(1,.1)),.07,rng.uniform(-.5,.5)) for _ in range(16)]; [add(20.0+.32*q,heart(),.55) for q in range(3)]
    # G heat and sweat, H coat and soap
    wind(add,g,h,.07); gallop(add,g,h,.62); x=BP(noise(1.9),2500,7000); add(g+.05,x*np.linspace(0,1,len(x))**1.2,.030); add(g+.1,LP(noise(1.8),140)*han(1.8),.8); [add(22.62+rng.uniform()*.62,drop(rng.uniform(500,1300)),.055,rng.uniform(-.8,.8)) for _ in range(26)]
    [add(h-.1+1.35*z/22+rng.uniform()*.04,drop(rng.uniform(420,900)),.075,rng.uniform(-.7,.7)) for z in range(22)]; [add(24.5+.21*z,tone(160+20*(z%3),110,.16,.06,(1,.4)),.09,rng.uniform(-.4,.4)) for z in range(5)]; add(25.64,whoosh(.45,300,2200,.7),.26); add(26.08,thump(130),.35)
    t=np.arange(int(1.5*SR))/SR; sq=np.sin(2*np.pi*np.cumsum(520+160*np.sin(t*9)+60*np.sin(t*31))/SR)*(.5+.5*np.sin(t*9))**2; add(26.10,sq*np.hanning(len(t))**.4,.022); x=BP(noise(1.75),1800,6500)*han(1.75); add(26.1,x,.045); [add(26.3+rng.uniform()*1.4,tone(rng.uniform(300,700),rng.uniform(600,1100),.07,.02,(1,.1)),.035,rng.uniform(-.9,.9)) for _ in range(40)]; add(27.52,tone(1320,1315,.5,.20,(1,.3,.5)),.035)
    # I something behind, J eyes
    add(i_,LP(noise(1.75),90)*np.linspace(.3,1,int(1.75*SR)),1.0); add(i_+.15,growl(1.5),.30); [add(i_+.12+.42*q,LP(BP(noise(.16),300,1500)*han(.16),1200),.10,.4) for q in range(4)]
    add(j,LP(noise(1.2),90)*han(1.2),.5); [add(j+q-.02,click(900,.3),.10) for q in(.35,30.60-j)]; add(30.72,tone(260,620,.36,.4,(1,.4,.2)),.10); add(31.10,pop(380),.35,-.5); add(31.15,pop(440),.35,.5); add(31.42,whoosh(.7,250,2600,.6),.35); add(32.05,tone(660,655,1.1,.45,(1,.2,.1)),.055); add(32.06,whoosh(.6,300,2000,.5),.20); add(32.48,growl(.5,60),.40,.3); [add(32.65+.11*q,LP(noise(.1),700)*han(.1),.22,.3+.1*q) for q in range(6)]
    # K night
    x=np.arange(int((l-k)*SR))/SR; cr=np.sin(2*np.pi*4250*x)*(np.sin(2*np.pi*31*x)>.2)*((x%.92)<.34); add(k,LP(cr,6000)*np.clip(x/.4,0,1)*np.clip((x[-1]-x)/.3,0,1),.010); wind(add,k,l,.07); add(k+.35,breath(.9,160,700),.16); add(35.46,thump(62),.9); add(35.50,growl(.95,40),.42); add(36.10,whoosh(.45,300,2200,.8),.25); add(36.55,lock(),.34); add(36.55,thump(120),.45); [add(q,lock(),.17,p) for q,p in((37.04,-.4),(37.18,.3),(37.30,-.2))]; add(37.6,breath(.8,160,650),.14); add(38.55,breath(.95,120,480),.26); [add(38.62+.36*q,tone(300+70*q,420+90*q,.30,.16,(1,.2)),.045) for q in range(3)]
    # L coat, M silence, N dawn
    wind(add,l,m,.08); gallop(add,l,m,.72,ph0=.35); add(l+.1,whoosh(1.35,250,3000,.75),.30); [add(l+.2+.085*q,tone(700*2**(((q*2)%7)/7),710*2**(((q*2)%7)/7),.28,.10,(1,.2)),.022,-.6+.09*q) for q in range(14)]; add(l+1.50,thump(110),.45)
    wind(add,m,n,.10); [add(m+.15+.36*q,hoof(),.12,-.2+.1*(q%4)) for q in range(5)]
    last(add,n)
def many(add,a,b,g,riders,sp,seed=1):
    """thunder of several horses: every rider with his own gait and place"""
    r=np.random.default_rng(seed)
    for k in range(riders): gallop(add,a,b,g*r.uniform(.35,.75),sp=sp,ph0=r.uniform())
def rumble(d,f=95): x=np.stack([LP(noise(d),f),LP(noise(d),f)],1); return x
def coin(f=3200): d=.32; t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/r) for k,a,r in((1,1,.09),(1.52,.6,.06),(2.31,.35,.035)))*np.clip(t/.0008,0,1)
def snort(d=.55): x=BP(noise(d),180,1500); t=np.linspace(0,1,len(x)); return x*(np.exp(-((t-.25)/.16)**2)+.8*np.exp(-((t-.62)/.18)**2))*(.7+.3*np.sin(np.arange(len(x))/SR*2*np.pi*27))
def last(add,n):
    v1,v2,v3,v4,v5,v6=V0; E=LOGO; add0=add; GN=((v6-.02,3.6),(v5-.02,.27),(v4-.02,.25),(v3-.02,.46),(v2-.02,.40),(REC-.3,.55),(0,1.))   # the recitation stays about 9 dB above
    def add(at,x,g=1.,*k): add0(at,x,g*next(q for z,q in GN if at>=z),*k)
    wind(add,n,v2,.10); gallop(add,n,v2,.62,sp=10.6,ph0=.1); [add(n+.12+.555*q,breath(.42,250,1400),.13 if n+.12+.555*q<REC-.2 else .070) for q in range(8)]
    add(REC+.12,whoosh(1.0,300,2600,.7),.10); [add(REC+.30+.09*q,clack(1700+140*(q%4)),.018,rng.uniform(-.5,.5)) for q in range(9)]; add(REC+.90,whoosh(.9,200,1800,.75),.12); add(REC+1.70,thump(92),.40); many(add,REC+2.0,v2,.34,2,10.6,3)
    # sparks: iron on stone, slowed down
    wind(add,v2,v3,.12); add(v2,rumble(v3-v2)*np.linspace(.4,1,int((v3-v2)*SR))[:,None],.55); b=6.5/(11*.62)
    for q in range(5):
        for o in(0.,.12,.36,.50,.22,.72): z=v2+(q+o)*b*.98-.1; v2<=z<v3-.05 and (add(z,hoof(),.75,rng.uniform(-.4,.4)),add(z,clang(1450+500*o),.030,rng.uniform(-.5,.5)),add(z,BP(noise(.35),3000,10000)*ev(.35,.001,.10),.040))
    # dawn ridge, dust
    wind(add,v3,v4,.08); d=v4-v3; add(v3,rumble(d,80)*np.linspace(.3,1.,int(d*SR))[:,None],.8); many(add,v3+.25,v4,.55,6,8.6,5); [add(v3+.9+.62*q,snort(.4),.045,rng.uniform(-.6,.6)) for q in range(3)]
    d=v5-v4; add(v4,rumble(d,90),1.0); many(add,v4,v5-.35,.70,7,12.,7); x=np.stack([BP(noise(d),150,900),BP(noise(d),150,900)],1)*np.linspace(.1,1,int(d*SR))[:,None]**1.5; add(v4,x,.20); [add(v4+1.35+.34*q,whoosh(.42,200,1500,.5),.16,(-.7,.7)[q%2]) for q in range(4)]
    # into the midst: thunder, shields that knock together, no voices
    d=v6-v5; add(v5,rumble(d,85)*np.r_[np.linspace(.8,1,int(d*SR)-int(.8*SR)),np.linspace(1,.15,int(.8*SR))][:,None],1.0); many(add,v5,v6-.25,.62,7,9.2,9); add(v5+.62,thump(66),1.0); [add(v5+.62+2.1*rng.uniform()**.9,clack(rng.uniform(260,620)),rng.uniform(.03,.075),rng.uniform(-.9,.9)) for _ in range(46)]; [add(v5+.7+2.*rng.uniform(),clang(rng.uniform(420,900)),.010,rng.uniform(-.9,.9)) for _ in range(12)]
    # the valley: water, birds, coins, the horse breathes
    d=E+.2-v6; t=np.arange(int(d*SR))/SR; fade=(np.clip(t/.5,0,1)*np.clip((t[-1]-t)/.4,0,1))[:,None]; w=np.stack([BP(noise(d),500,2600),BP(noise(d),500,2600)],1)*(.7+.3*LP(noise(d),6)[:,None]*30).clip(.2,1.6); add(v6,w*fade*np.linspace(.35,1,len(t))[:,None],.030); add(v6,LP(noise(d),350)[:,None]*np.ones(2)*fade,.05)
    [add(v6+.05+2.5*rng.uniform()**1.1,coin(rng.uniform(2600,4300)),rng.uniform(.012,.030),rng.uniform(-.3,.3)) for _ in range(24)]; add(v6+1.65,snort(.6),.075,.5); add(v6+4.3,snort(.5),.04,.2)
    for z in(.9,1.25,2.6,2.85,3.1,4.4,5.0,5.25,6.3,6.6): f=rng.uniform(2900,4100); add(v6+z,tone(f,f*rng.uniform(1.10,1.35),.13,.06,(1,.1)),.012,rng.uniform(-.8,.8)); add(v6+z+.14,tone(f*1.2,f*.95,.12,.05,(1,.1)),.010,rng.uniform(-.8,.8))
