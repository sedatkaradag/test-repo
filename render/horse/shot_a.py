"""A: loose legs already gallop; bones shoot in and lock; the finished skeleton gallops. 0 - 4.4 s"""
from kit import *; import field,horse; import bones as B; from horse import *
SP=11.6
D=lambda t:SP*t
CORE=np.array([0,.0,1.05])
def order():
    """landing time of every bone"""
    T=np.full(B.NP,-9.); r=np.random.default_rng(5)
    for s,d,h in(("L",B.FL,B.HL),("R",B.FR,B.HR)):
        e=0 if s=="R" else .07
        T[h["pat"]]=.34+e; T[h["fem"]]=.30+e; T[d["hum"]]=.44+e; T[d["scap"]]=.66+e
    T[B.PELV]=.62
    n=len(B.VERT)
    for k,i in enumerate(B.VERT[::-1]): T[i]=.78+.60*k/n
    for i in B.TORSO:
        if T[i]<-1: y=B._top[i]; T[i]=.95+.55*(1-(y+1.7)/2.7)+(0 if B.CEN[i][0]>0 else .03)
    T[B.STERN]=1.42
    for k,i in enumerate(B.NECK[::-1]): T[i]=1.42+.05*k
    for k,i in enumerate(B.TAIL): T[i]=1.10+.03*k
    for i in[B.SKULL]: T[i]=1.90
    T[B.JAW]=2.0
    for i in B.TEETH: T[i]=T[B.SKULL] if i in B.UPT else T[B.JAW]
    return T
class Fly:
    def __init__(s,cam):
        s.T=order(); r=np.random.default_rng(11); s.ax=r.normal(size=(B.NP,3)); s.ax/=np.linalg.norm(s.ax,axis=1,keepdims=True); s.an=r.uniform(2.,5.,B.NP)*r.choice([-1,1],B.NP); s.du=r.uniform(.42,.56,B.NP); s.dr=r.normal(0,.35,(B.NP,3))
        for i in B.TEETH: j=B.SKULL if i in B.UPT else B.JAW; s.ax[i]=s.ax[j]; s.an[i]=s.an[j]; s.du[i]=s.du[j]; s.dr[i]=s.dr[j]
        s.c=[B.CEN[B.SKULL if i in B.UPT else B.JAW if i in B.TEETH else i] for i in range(B.NP)]
    def __call__(s,i,t,O):
        u=(t-(s.T[i]-s.du[i]))/s.du[i]
        if u>=1:
            w=t-s.T[i]
            if w>.22: return None
            k=1+.10*math.exp(-w*16)*math.cos(w*46); c=(O@np.r_[s.c[i],1])[:3]; X=np.eye(4); X[:3,:3]*=k; X[:3,3]=c*(1-k); return X@O
        c=(O@np.r_[s.c[i],1])[:3]
        if u<=0: X=np.eye(4); X[2,3]=-50; return X@O
        g=(1-u)**1.35; d=c-CORE; d=d/(np.linalg.norm(d)+.2)*.9+np.array([-.75,-.55,.45])+s.dr[i]; d=d/np.linalg.norm(d); off=d*5.2*g; a=s.an[i]*g; k=s.ax[i]; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); Rm=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; X=np.eye(4); X[:3,:3]=Rm; X[:3,3]=c+off-Rm@c; return X@O
def cam(t):
    """seen from the front quarter; starts at the hooves, rises while the body grows"""
    k=ss(.15,1.95,t); a=R(-107-3*lin(0,.6,t)-14*ss(.5,2.3,t)-9*lin(2.2,4.4,t)); d=3.05+.62*k-.10*ss(2.4,4.4,t); z=.30+.34*k; tz=.62+.44*k; sh=.012*math.sin(t*23)+.008*math.sin(t*37+1); y=-D(t); p=V((d*math.cos(a),y+d*math.sin(a),z+sh)); return look(p,(.0-.02*k,y-.10-.42*k,tz+sh*.6),roll=1.2*math.sin(t*2.1))
def lens(t): return 46-11*ss(.15,1.95,t)
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(205,40,4.6); field.ground(); s.g=field.Grass(); st=run_state(D); s.f=Fly(cam); s.sk=Skeleton(st,s.f); s.cl=Clods(D,t1=6.); s.c=camera(35,8.); s.K=Keys(); s.K.add(s.c,cam); s.K.val(s.c.data,'lens',lens); s.c.data.dof.focus_distance=4.
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); s.sk.frame(f); s.cl.frame(f); s.K.frame(f); s.c.data.dof.focus_distance=(cam(t).translation-V((-.2,-D(t)-.6,1.))).length
