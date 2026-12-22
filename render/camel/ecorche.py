"""Builds the skinless camel on the CC0 skin mesh: a leaner body (E) without hump and hair, and per-vertex muscle data
(id, u along the fibre, m across, height, type). Chart S = side view (y,z); chart L = legs (z, angle)."""
import numpy as np, sys
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree
FINE=0
T={"muscle":0,"tendon":1,"bone":2,"cart":3}
def lerp(x,xs,ys): return np.interp(x,xs,ys)
def smooth(co,L,n,lam=.6,mu=-.62,k=None):
    for i in range(n):
        for a in (lam,mu):
            d=L@co-co; co=co+a*(d if k is None else d*k[:,None])
    return co
def normals(co,f):
    n=np.zeros_like(co); a=np.cross(co[f[:,1]]-co[f[:,0]],co[f[:,2]]-co[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],a)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def cat(P,n=36):
    P=np.asarray(P,float)
    if len(P)==2: t=np.linspace(0,1,n)[:,None]; return P[0]*(1-t)+P[1]*t
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]; m=max(4,n//(len(P)-1))
    for i in range(len(P)-1):
        p0,p1,p2,p3=Q[i:i+4]; t=np.linspace(0,1,m,endpoint=i==len(P)-2)[:,None]
        out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.vstack(out)
class Field:
    def __init__(s,n):
        s.h=np.full(n,-1.); s.id=np.zeros(n,int); s.u=np.zeros(n); s.m=np.ones(n); s.t=np.zeros(n); s.h2=np.full(n,-1.); s.k=0; s.e=np.zeros(n)
    def put(s,idx,u,m,h,pri,ty,ulen):
        s.k+=1; key=h+pri; better=key>s.h[idx]
        i=idx[better]; s.h2[i]=s.h[i]; s.h[i]=key[better]; s.id[i]=s.k; s.u[i]=(u*ulen)[better]; s.m[i]=m[better]; s.t[i]=ty; s.e[i]=np.minimum(u,1-u)[better]
        j=idx[~better]; s.h2[j]=np.maximum(s.h2[j],key[~better])
def strip(F,P,mask,path,w,h,pri=0,ty="muscle",taper=.16):
    """P: chart coords (n,2). path: points; w: half width (number, or list along the path)."""
    C=cat(path); n=len(C); seg=np.linalg.norm(np.diff(C,axis=0),axis=1); s=np.r_[0,np.cumsum(seg)]; L=s[-1]
    w=np.asarray(w,float); W=np.full(n,w) if w.ndim==0 else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w)
    lo=C.min(0)-W.max(); hi=C.max(0)+W.max()
    idx=np.where(mask&(P>=lo).all(1)&(P<=hi).all(1))[0]
    if not len(idx): return
    p=P[idx]; best=np.full(len(idx),9e9); U=np.zeros(len(idx)); D=np.zeros(len(idx))
    for i in range(n-1):
        a,b=C[i],C[i+1]; d=b-a; l=seg[i]; 
        if l<1e-9: continue
        t=np.clip(((p-a)@d)/l**2,0,1); q=p-(a+t[:,None]*d); r=np.hypot(q[:,0],q[:,1]); sg=np.sign(d[0]*q[:,1]-d[1]*q[:,0]); g=r<best
        best[g]=r[g]; U[g]=(s[i]+t*l)[g]/L; D[g]=(sg*r)[g]
    ww=np.interp(U,np.linspace(0,1,n),W); m=D/ww; ok=np.abs(m)<1
    idx,U,m=idx[ok],U[ok],m[ok]
    end=np.clip(np.minimum(U,1-U)/taper,0,1)**.5 if taper>0 else 1
    F.put(idx,U,m,h*np.sqrt(np.clip(1-m*m,0,1))*end,pri,T[ty],L)
def base(g):
    co=g["co"].copy(); f=g["f"]; ed=g["ed"]; names=list(g["names"]); Wt=g["W"]; n=len(co)
    r=np.r_[ed[:,0],ed[:,1]]; c=np.r_[ed[:,1],ed[:,0]]; Adj=coo_matrix((np.ones(len(r)),(r,c)),(n,n)).tocsr(); L=diags(1/np.asarray(Adj.sum(1)).ravel())@Adj
    wsum=lambda keys: Wt[:,[i for i,k in enumerate(names) if any(k.startswith(q) for q in keys)]].sum(1)
    y,z,x=co[:,1],co[:,2],co[:,0]
    head=wsum(["head","jaw"]); tail=wsum(["tail"]); neck=wsum(["neck"])
    lowleg=wsum(["rearLwr","rearHors","rearFoot","rearToe","frontHors","frontFoot","frontToe","frontLwr"])
    # smooth: hairy areas a lot, head and feet little
    k=np.ones(n); k=np.where(head>.5,.35,k); k=np.where((lowleg>.5),.35,k)
    E=co.copy()
    for i in range(140):
        kk=k if i<20 else np.where(k<.5,0,1); E=E+.55*kk[:,None]*(L@E-E)
    N=normals(E,f)
    # shave the hump: compress above the line towards a straight back
    ys=[-.35,-.15,0,.2,.45,.7,.85,1.0,1.1]; top=[1.66,1.80,1.835,1.82,1.80,1.785,1.755,1.69,1.60]
    trunk=np.clip(1-neck*2-head-tail,0,1)
    bins=np.linspace(-.3,1.1,60); dor=np.array([E[(np.abs(E[:,1]-b)<.03)&(trunk>.5),2].max() for b in bins]); dor=np.convolve(np.pad(dor,3,mode="edge"),np.ones(7)/7,"valid")
    zd=np.interp(E[:,1],bins,dor); zt=np.minimum(np.interp(E[:,1],ys,top),zd-.01); z0=1.50
    a=np.clip((E[:,2]-z0)/(zd-z0),0,1.05); on=(E[:,2]>z0)&(E[:,1]>-.3)&(E[:,1]<1.1)&(trunk>.3)
    znew=z0+(zt-z0)*a; E[:,2]=np.where(on,E[:,2]*(1-trunk)+znew*trunk,E[:,2])
    # leaner: shrink along the normals; belly tuck
    shr=np.full(n,.016); shr=np.where(head>.5,.007,shr); shr=np.where(lowleg>.5,.006,shr); shr=np.where(neck>.5,.022,shr)
    shr=np.where((neck>.3)&(co[:,1]<-.9)&(co[:,2]<1.8)&(co[:,1]<-1.0),.03,shr)
    E=E-N*(L@(L@shr))[:,None]
    be=np.clip((1.25-E[:,2])/.25,0,1)*np.clip((E[:,1]+.02)/.2,0,1)*np.clip((.78-E[:,1])/.1,0,1)*(lowleg<.1); E[:,2]+=be*.05
    # tail: thin rope
    tl=(tail>.5)&(E[:,1]>1.2)
    if tl.any():
        zz=E[tl]; ax=[]; o=np.argsort(zz[:,2])
        key=np.round(zz[:,2]/.02).astype(int); cen=np.zeros_like(zz)
        for q in np.unique(key): cen[key==q]=zz[key==q].mean(0)
        zz[:,:2]=cen[:,:2]+(zz[:,:2]-cen[:,:2])*np.clip((zz[:,2:3]-.7)/.9*.75+.15,.12,.62); E[tl]=zz
    for i in range(10): E=E+.5*(k>.5)[:,None]*(L@E-E)
    return E
def paint(E,f,L,Wt,names):
    n=len(E); wsum=lambda keys: Wt[:,[i for i,k in enumerate(names) if any(k.startswith(q) for q in keys)]].sum(1)
    head=wsum(["head","jaw"]); tail=wsum(["tail"]); neck=wsum(["neck"])
    lowleg=wsum(["rearLwr","rearHors","rearFoot","rearToe","frontHors","frontFoot","frontToe","frontLwr"])
    ys=[-.35,-.15,0,.2,.45,.7,.85,1.0,1.1]; top=[1.66,1.80,1.835,1.82,1.80,1.785,1.755,1.69,1.60]
    N=normals(E,f)
    F=Field(n); P=np.c_[E[:,1],E[:,2]].copy()
    # left legs stand differently: map their y to the right side's
    J={"r":([.02,.12,.57,1.05,1.58],[.80,.84,.97,.88,.95],[.99,1.01,1.07,.95,.95]),"f":([.02,.11,.58,1.12,1.47],[-.36,-.32,-.29,-.25,-.31],[-.21,-.18,-.17,-.18,-.31])}
    rear=wsum(["rear"]); front=wsum(["front","clavicle"])
    left=E[:,0]>0
    for leg,wv in (("r",rear),("f",front)):
        zz,yr,yl=J[leg]; dy=np.interp(E[:,2],zz,np.array(yr)-np.array(yl)); P[:,0]+=np.where(left,dy*np.clip(wv,0,1),0)
    allv=np.ones(n,bool); body=(lowleg<.6); hd=head>.4; nb=body&~hd
    S=lambda path,w,h,pri=0,ty="muscle",mask=None,**kw: strip(F,P,nb if mask is None else mask,path,w,h,pri,ty,**kw)
    lat=np.abs(N[:,0])>.12
    # --- neck: from the chest (t=0) to the skull (t=1); q 0 dorsal .. 1 ventral
    topc=cat([(-.28,1.70),(-.42,1.585),(-.56,1.51),(-.68,1.525),(-.78,1.64),(-.835,1.80),(-.89,1.93),(-.97,2.03)],56)
    botc=cat([(-.36,1.18),(-.5,1.17),(-.64,1.175),(-.80,1.225),(-.93,1.32),(-1.02,1.46),(-1.06,1.62),(-1.09,1.76)],56)
    m=min(len(topc),len(botc)); topc,botc=topc[:m],botc[:m]
    def nk(q,a=0,b=1): i0,i1=int(a*(m-1)),int(b*(m-1)); return (topc+(botc-topc)*q)[i0:i1+1:3]
    nm=nb&(neck+wsum(["chest","spine_05","clavicle","frontLeg","spine_04"])>.2)
    S(nk(.05),.020,.008,.004,"tendon",nm,taper=.02)
    S(nk(.17),.034,.013,0,"muscle",nm); S(nk(.33),.030,.014,.001,"muscle",nm)
    S(nk(.485),.032,.013,.001,"muscle",nm); S(nk(.655),.034,.016,.003,"muscle",nm); S(nk(.83),.028,.013,.001,"muscle",nm)
    S(nk(.955),.017,.012,.002,"muscle",nm,taper=.02)
    for t in np.linspace(.03,.97,44):   # rings of the windpipe
        i=int(t*(m-1)); c=(topc+(botc-topc)*.965)[i]; d=botc[i]-topc[i]; d/=np.linalg.norm(d); S([c-d*.020,c+d*.03],.0055,.010,.006,"cart",nm,taper=.3)
    # --- back line: spinous processes and the long back muscle
    for yy in np.linspace(-.12,.78,17):
        zt=np.interp(yy,ys,top); S([(yy,zt+.02),(yy+.022,zt-.055)],.0125,.012,.006,"bone",nb,taper=.12)
    S([(-.08,1.735),(.2,1.725),(.45,1.71),(.68,1.70)],[.03,.045,.05,.045],.017,.002,"muscle",nb)
    S([(-.02,1.665),(.2,1.65),(.45,1.635),(.68,1.625)],[.02,.03,.032,.02],.013,.001,"muscle",nb)
    # --- ribs
    for i in range(11):
        a=i/10; yt=.03+.60*a; zb=1.20+.02*a+.17*max(0,a-.45)**1.2; dy=.035+.05*a
        path=[(yt,1.625-.01*a),(yt+dy*.75,1.53),(yt+dy*1.0,1.42),(yt+dy*.75,1.31),(yt+dy*.1,zb)] if zb<1.29 else [(yt,1.62),(yt+dy*.8,1.53),(yt+dy*.95,1.43),(yt+dy*.6,zb)]
        S(path,.0135,.015,.007,"bone",nb&(front<.6),taper=.05)
        if i<10:
            S([(p[0]+.030,p[1]) for p in path],.019,.006,-.002,"muscle",nb&(front<.6),taper=.05)
    # serratus digits under the shoulder, lattisimus over the front ribs
    for i,(a,b) in enumerate([((.22,1.31),(-.02,1.42)),((.17,1.25),(-.04,1.34)),((.12,1.19),(-.05,1.27))]): S([a,b],[.014,.032],.013,.012,"muscle",nb)
    S([(.36,1.655),(.17,1.56),(.02,1.45),(-.06,1.34)],[.018,.036,.036,.022],.013,.010); S([(.24,1.68),(.10,1.60),(.0,1.50),(-.06,1.40)],[.02,.034,.034,.02],.013,.011)
    # belly wall
    for i in range(8):
        a=i/7; S([(.10+.56*a,1.215+.10*a**2),(.17+.52*a,1.15+.065*a),(.24+.46*a,1.09+.06*a)],[.026,.036,.028],.010,.001,"muscle",nb)
    S([(-.05,1.10),(.2,1.075),(.5,1.09),(.72,1.16)],[.03,.034,.034,.02],.010,.000,"tendon",nb)
    for i in range(4):
        a=i/3; S([(.70,1.66-.10*a),(.66-.02*a,1.50-.10*a),(.60+.03*a,1.36-.10*a)],[.022,.036,.026],.011,.002,"muscle",nb)
    # --- shoulder
    S([(.05,1.80),(-.06,1.70),(-.13,1.62)],[.05,.035,.014],.009,.013); S([(-.14,1.76),(-.16,1.68),(-.17,1.61)],[.05,.035,.014],.009,.012)
    S([(-.01,1.72),(-.13,1.62),(-.25,1.51),(-.33,1.43)],[.022,.040,.038,.022],.019,.010)            # supraspinatus
    S([(.05,1.70),(-.08,1.59),(-.19,1.47),(-.27,1.39)],[.024,.045,.040,.022],.018,.010)             # infraspinatus
    S([(.01,1.70),(-.10,1.605),(-.21,1.50),(-.29,1.42)],.0085,.012,.024,"bone",taper=.08)              # spine of the scapula
    S([(-.29,1.44),(-.335,1.385)],.030,.016,.020,"bone",taper=.5)
    S([(.02,1.56),(-.09,1.46),(-.20,1.35),(-.26,1.26)],[.018,.032,.034,.016],.016,.017)             # deltoid
    S([(.07,1.60),(.02,1.44),(-.05,1.29),(-.13,1.14)],[.024,.050,.058,.022],.023,.013)              # triceps, long head
    S([(-.20,1.36),(-.17,1.27),(-.15,1.17)],[.020,.036,.020],.018,.020)                              # triceps, lateral head
    S([(-.24,1.32),(-.26,1.23),(-.28,1.13)],[.016,.026,.014],.014,.017)                              # brachialis
    S([(-.34,1.38),(-.35,1.27),(-.32,1.14)],[.014,.030,.014],.016,.014)                              # biceps
    S([(-.13,1.155),(-.12,1.10)],.022,.016,.020,"bone",taper=.5)                                       # elbow
    S([(-.40,1.30),(-.36,1.20),(-.30,1.12)],[.03,.042,.02],.015,.008); S([(.12,1.10),(-.03,1.12),(-.18,1.17)],[.02,.04,.03],.014,.009)
    # --- hindquarters
    S([(.68,1.735),(.76,1.70)],.026,.018,.018,"bone",taper=.5)                                          # hip point
    S([(.70,1.70),(.82,1.67),(.93,1.60),(.97,1.55)],[.03,.055,.05,.02],.022,.010)                     # gluteus medius
    S([(.88,1.73),(.98,1.665),(1.05,1.60)],[.02,.03,.02],.014,.012)
    S([(1.06,1.60),(1.02,1.45),(.93,1.25),(.83,1.08)],[.022,.056,.062,.03],.024,.012)                # biceps femoris
    S([(1.12,1.53),(1.11,1.38),(1.05,1.19),(.98,1.02)],[.018,.040,.040,.018],.021,.013)             # semitendinosus
    S([(1.17,1.47),(1.165,1.34),(1.12,1.18)],[.016,.030,.016],.016,.010)
    S([(.72,1.68),(.745,1.52),(.775,1.36),(.79,1.20)],[.018,.036,.028,.014],.016,.012)               # tensor fasciae latae
    S([(.90,1.52),(.87,1.38),(.82,1.22),(.79,1.07)],[.018,.050,.050,.022],.022,.009)                 # vastus
    S([(.80,1.34),(.765,1.2),(.77,1.07)],[.018,.032,.018],.018,.011)
    S([(1.12,1.50),(1.15,1.44)],.022,.016,.018,"bone",taper=.5)
    S([(.775,1.055),(.785,.98)],[.022,.030],.022,.022,"bone",mask=allv&(rear>.3),taper=.5)             # patella
    S([(.60,1.60),(.72,1.45),(.75,1.28)],[.02,.03,.02],.010,-.002); S([(.95,1.50),(.955,1.36),(.90,1.18),(.86,1.06)],[.014,.034,.034,.018],.016,.006)
    S([(.84,1.62),(.79,1.5),(.785,1.38)],[.02,.036,.02],.012,.004); S([(1.0,1.60),(.98,1.52),(.93,1.42)],[.02,.034,.02],.013,.006)
    S([(.86,1.12),(.87,1.0),(.885,.90)],[.02,.04,.02],.010,.000); S([(-.20,1.14),(-.22,1.04),(-.24,.95)],[.03,.04,.02],.010,-.001); S([(-.33,1.20),(-.30,1.08),(-.28,.96)],[.02,.028,.016],.012,.001)
    S([(-.40,1.50),(-.39,1.38),(-.385,1.26)],[.022,.032,.022],.012,.003); S([(-.26,1.70),(-.33,1.58),(-.37,1.48)],[.024,.036,.022],.012,.003)
    # --- legs: chart L
    side=np.where(left,1,-1)
    for leg,wv,zmax in (("r",rear,1.12),("f",front,1.16)):
        for sd in (-1,1):
            v=(wv>.35)&(side==sd)&(E[:,2]<zmax); I=np.where(v)[0]; e=E[I]
            if len(I)<200: continue
            zb=np.linspace(0,zmax,48); cx=[];cy=[];rr=[]
            for q in zb:
                s_=e[np.abs(e[:,2]-min(q,e[:,2].max()-.02))<.03]; 
                cxy=(s_[:,:2].min(0)+s_[:,:2].max(0))/2; cx.append(cxy[0]);cy.append(cxy[1]); rr.append(np.hypot(*(s_[:,:2]-cxy).T).mean())
            sm=lambda a:np.convolve(np.pad(a,2,mode="edge"),np.ones(5)/5,"valid"); cx,cy,rr=map(sm,(cx,cy,rr))
            X=e[:,0]-np.interp(e[:,2],zb,cx); Y=e[:,1]-np.interp(e[:,2],zb,cy); R=np.interp(e[:,2],zb,rr); th=np.degrees(np.arctan2(-Y,sd*X))
            def G(pts,w,h,pri=0,ty="muscle",taper=.14):   # pts: (z, angle); lateral 0, front 90, inside 180, back -90
                pts=np.array(pts,float); o=np.argsort(pts[:,0]); zz=pts[o,0]; aa=pts[o,1]; w=np.atleast_1d(np.asarray(w,float)); ww=np.interp(e[:,2],np.linspace(zz[-1],zz[0],len(w))[::-1],w[::-1]) if len(w)>1 else w[0]
                a=np.interp(e[:,2],zz,aa); d=np.radians((th-a+180)%360-180)*R; mm=d/ww; U=(zz[-1]-e[:,2])/(zz[-1]-zz[0]); ok=(np.abs(mm)<1)&(U>0)&(U<1)
                en=np.clip(np.minimum(U,1-U)/taper,0,1)**.5 if taper>0 else 1.
                H=h*np.sqrt(np.clip(1-mm**2,0,1))*en; F.put(I[ok],U[ok],mm[ok],(H if np.ndim(H) else H)[ok],pri,T[ty],zz[-1]-zz[0])
            if leg=="f":
                for a,w,h in ((75,.030,.018),(35,.024,.015),(-5,.024,.016),(-45,.026,.017),(-90,.028,.017),(-135,.026,.016),(170,.020,.012)):
                    G([(1.13,a),(.95,a),(.72,a*.95)],[w*.7,w,w*.45],h,.002)
                G([(1.08,130),(.62,130)],.017,.012,.004,"bone",.03)
                for a in (75,35,-45,-90,-135): G([(.80,a*.96),(.60,a*.95)],[.007,.010],.008,.004,"tendon",.03)
                for zc in (.615,.565,.52):
                    for a in (90,30,-30,150,-90): G([(zc+.030,a),(zc-.030,a)],.024,.012,.006,"bone",.45)
                G([(.50,60),(.14,60)],.024,.012,.004,"bone",.04); G([(.50,120),(.14,120)],.024,.012,.004,"bone",.04)
                G([(.56,90),(.07,90)],.0085,.010,.010,"tendon",.02); G([(.54,20),(.10,45)],.007,.008,.009,"tendon",.02)
                G([(.56,-90),(.13,-90)],[.018,.014],.016,.007,"tendon",.03); G([(.50,-35),(.14,-20)],.009,.010,.006,"tendon",.03); G([(.50,-145),(.14,-160)],.009,.010,.006,"tendon",.03)
            else:
                for a,w,h in ((80,.028,.017),(40,.026,.017),(0,.026,.016),(-125,.028,.018),(170,.024,.013)):
                    G([(1.02,a),(.88,a),(.70,a*.97)],[w*.8,w,w*.4],h,.002)
                G([(1.08,-50),(.92,-55),(.78,-80)],[.022,.038,.010],.022,.004); G([(1.08,-110),(.92,-105),(.78,-92)],[.022,.034,.010],.020,.003)
                G([(1.0,125),(.63,125)],.018,.013,.004,"bone",.03)
                G([(.84,-86),(.60,-90)],[.010,.013],.016,.010,"tendon",.03)
                for a in (80,40,0): G([(.76,a*.97),(.56,a*.95)],[.007,.010],.008,.004,"tendon",.03)
                G([(.66,-90),(.555,-90)],.026,.020,.007,"bone",.4)
                for zc in (.60,.545):
                    for a in (90,30,-30,150,-140): G([(zc+.030,a),(zc-.030,a)],.022,.012,.006,"bone",.45)
                G([(.52,60),(.14,60)],.023,.012,.004,"bone",.04); G([(.52,120),(.14,120)],.023,.012,.004,"bone",.04)
                G([(.55,90),(.07,90)],.0085,.010,.010,"tendon",.02); G([(.54,20),(.10,45)],.007,.008,.009,"tendon",.02)
                G([(.55,-90),(.13,-90)],[.017,.014],.016,.007,"tendon",.03); G([(.50,-35),(.14,-20)],.009,.010,.006,"tendon",.03)
            for a in (90,20,-90,160,-20,-160): G([(.155,a),(.085,a)],.028,.013,.005,"bone",.45)
            for a in (62,118): G([(.09,a),(.0,a)],.030,.012,.006,"bone",.3)
    # --- head
    H=lambda *a,**k: S(*a,mask=hd|(neck>.6),**k)
    H([(-1.02,2.055),(-1.12,2.05),(-1.2,2.015)],.030,.010,.004,"bone",taper=.2)      # frontal bone
    H([(-1.20,2.03),(-1.30,2.0),(-1.41,1.955)],[.028,.024,.014],.010,.004,"bone",taper=.12)  # nasal bone
    H([(-1.02,1.885),(-1.10,1.915),(-1.18,1.92),(-1.25,1.915)],[.010,.011,.013,.016],.012,.014,"bone",taper=.08) # cheek arch
    H([(-1.02,2.02),(-1.06,1.97),(-1.09,1.925)],[.030,.030,.016],.012,.006)            # temporalis
    H([(-1.045,1.90),(-1.09,1.83),(-1.14,1.785)],[.022,.038,.024],.017,.010); H([(-1.13,1.905),(-1.15,1.84),(-1.16,1.80)],[.024,.036,.02],.015,.009)  # masseter
    H([(-1.10,1.765),(-1.22,1.79),(-1.34,1.815),(-1.42,1.825)],[.014,.013,.012,.01],.010,.007,"bone",taper=.06)   # lower jaw
    H([(-1.21,1.895),(-1.30,1.875),(-1.38,1.855)],[.012,.014,.008],.010,.008); H([(-1.20,1.86),(-1.28,1.845),(-1.35,1.835)],[.014,.018,.012],.009,.005)
    H([(-1.00,1.99),(-1.03,1.93),(-1.035,1.86)],[.02,.032,.02],.010,.002); H([(-1.17,1.90),(-1.21,1.85),(-1.22,1.80)],[.016,.022,.014],.008,.002)
    H([(-1.23,1.95),(-1.33,1.935),(-1.41,1.91)],[.012,.014,.009],.010,.008); H([(-1.24,1.925),(-1.34,1.905),(-1.42,1.885)],[.008,.011,.008],.009,.009)
    H([(-1.375,1.862),(-1.42,1.862),(-1.475,1.85)],[.014,.016,.014],.010,.007); H([(-1.37,1.835),(-1.42,1.825),(-1.465,1.822)],.013,.009,.006)
    H([(-1.41,1.95),(-1.45,1.92),(-1.48,1.89)],[.016,.018,.014],.009,.005,"cart")
    ang=np.linspace(0,2*np.pi,15); H([(-1.187+.038*np.cos(a),1.970+.030*np.sin(a)) for a in ang],.0090,.009,.016,"muscle",taper=0)
    ear=np.isin(np.array(names)[Wt.argmax(1)],["head_01","head_02","head_03","head_04","head_05","head_06"])&(np.abs(E[:,0])>.085)&(E[:,2]>1.98)
    tl=tail>.5
    H2=lambda *a,**k: S(*a,mask=tl,**k)
    H2([(1.10,1.60),(1.2,1.53),(1.32,1.43),(1.40,1.28),(1.44,1.1),(1.45,.75)],[.03,.026,.024,.022,.02,.02],.008,.004,"muscle",taper=.02)
    hgt=np.where(F.h>-.5,F.h,0); 
    gap=np.clip((F.h-np.maximum(F.h2,0))/.006,0,1); 
    hs=.6*hgt+.4*(L@hgt)
    if FINE:
        for i in range(FINE): hs=.5*hs+.5*(L@hs)
    E2=E+N*hs[:,None]
    ft=wsum(["rearFoot","rearToe","frontFoot","frontToe"]); fz=np.clip((.085-E[:,2])/.05,0,1)*(lowleg>.5)
    pad=E2.copy(); 
    for k_ in (("rear",),("front",)):
        for sd in (left,~left):
            v=(wsum(list(k_))>.4)&sd&(E[:,2]<.15); 
            if not v.any(): continue
            c=(E2[v&(E[:,2]>.10)].min(0)+E2[v&(E[:,2]>.10)].max(0))/2; q_=E2[v]; fr=fz[v]
            back=np.clip((q_[:,1]-c[1])/.05,0,1); E2[v,0]=c[0]+(q_[:,0]-c[0])*(1-.42*fr); E2[v,1]=c[1]+(q_[:,1]-c[1])*(1-.30*fr-.25*fr*back)
    ty=np.where(F.id>0,F.t,4); ty=np.where((fz>.05)&(ty==4),2,ty); ty=np.where(ear,3,ty)
    return dict(pad=pad-E2,fz=fz,E=E2,N=N,id=F.id,u=F.u,m=F.m,h=hgt,gap=gap,t=ty,end=F.e,head=head,lowleg=lowleg,ear=ear)

def laplace(ed,n):
    r=np.r_[ed[:,0],ed[:,1]]; c=np.r_[ed[:,1],ed[:,0]]; A=coo_matrix((np.ones(len(r)),(r,c)),(n,n)).tocsr(); return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
