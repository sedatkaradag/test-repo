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
def more(add): pass
