"""plain toy figures (no face) built from tapered capsules; seated poses"""
from kit import *
def capsule(a,b,r0,r1,n=20,k=7):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,[0,0,1.] if abs(z[2])<.9 else [1.,0,0]); x/=np.linalg.norm(x); y=np.cross(z,x); P=[]
    for i in range(k): t=np.pi/2*(1-i/(k-1)); P.append((-r0*np.sin(t),r0*np.cos(t)))
    for i in range(k): t=np.pi/2*i/(k-1); P.append((L+r1*np.sin(t),r1*np.cos(t)))
    P[0]=(P[0][0],1e-4); P[-1]=(P[-1][0],1e-4); an=np.linspace(0,2*np.pi,n,endpoint=False); v=np.array([a+z*h+(x*np.cos(q)+y*np.sin(q))*r for h,r in P for q in an]); m=len(P); i=np.arange(m-1)[:,None]*n; j=np.arange(n)[None]; f=np.stack([i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j],2).reshape(-1,4); return v,f
def ball(c,r,s=(1,1,1),n=24):
    v,f=capsule((0,0,-1e-3),(0,0,1e-3),r,r,n,9); return v*np.array(s)+np.array(c),f
def join(L):
    V_,F,o=[],[],0
    for v,f in L: V_.append(v); F.append(f+o); o+=len(v)
    return np.concatenate(V_),np.concatenate(F)
def seated(kind="astride",arm=0.,lean=0.,seed=0):
    """hips at the origin, looking along -Y; kind astride (on the horse) or shoulders (on another figure)"""
    r=np.random.default_rng(seed); c,s=math.cos(lean),math.sin(lean); T=lambda p:(p[0],p[1]*c-p[2]*s,p[1]*s+p[2]*c); L=[]; ch=T((0,0,.42)); nk=T((0,-.01,.56)); hd=T((0,-.03,.70)); L+=[capsule((0,0,.02),T((0,0,.20)),.125,.115)]; v,f=capsule(T((0,0,.18)),ch,.125,.155); v=v.copy(); v[:,0]*=1.12; L.append((v,f)); L+=[capsule(ch,nk,.07,.052),ball(hd,.115,(.92,1.02,1.18) if lean==0 else (1,1,1.1))]
    for sg in(-1,1):
        sh=T((sg*.185,0,.455)); a=arm+r.uniform(-.25,.25)
        el=(sh[0]+sg*.20*math.cos(a)*.9,sh[1]-.12,sh[2]+.24*math.sin(a)-.04); ha=(el[0]+sg*.10,el[1]-.14,el[2]+.20+.05*math.sin(a)); L+=[ball(sh,.066),capsule(sh,el,.056,.046),capsule(el,ha,.045,.036),ball(ha,.05,(1,1,1.2))]
        hp=(sg*.09,0,.02)
        if kind=="astride": kn=(sg*.27,-.27,-.20); an=(sg*.29,-.13,-.60); to=(sg*.30,-.27,-.65)
        else: kn=(sg*.13,-.36,.03); an=(sg*.12,-.33,-.38); to=(sg*.12,-.46,-.42)
        L+=[capsule(hp,kn,.088,.066),capsule(kn,an,.064,.044),capsule(an,to,.045,.036)]
    return join(L)
COL=[(.86,.07,.05),(1.,.62,.02),(.02,.30,.80),(.05,.52,.16),(.95,.28,.02),(.42,.10,.62)]
