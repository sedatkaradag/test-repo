"""Horse skeleton (201 loose bones) driven by the body's rig.
pose(M) -> {part: 4x4} from raw skeleton space to world, M = deform matrices of the 53 rig bones. gait(clip,t) -> M at any fractional phase."""
import numpy as np
W="/tmp/horse/w/"; K=1.5/4.78
_s=np.load(W+"skel.npz"); SV,SF,LAB=_s["v"].astype(float),_s["f"],_s["lab"]; NP=int(LAB.max())+1; PV=[SV[LAB==i] for i in range(NP)]; CEN=np.array([p.mean(0) for p in PV])
_c=np.load(W+"clips.npz"); NAMES=list(_c["names"]); REST=_c["rest"].astype(float); PAR=_c["parent"]; I=NAMES.index
# ---------- gait: periodic interpolation in local space
def _quat(R):
    R=R/np.linalg.norm(R,axis=0); t=np.trace(R); q=np.array([1+t,R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]) if t>-.5 else None
    if q is None:
        k=int(np.argmax(np.diag(R))); a,b,c=k,(k+1)%3,(k+2)%3; q=np.zeros(4); q[1+a]=1+R[a,a]-R[b,b]-R[c,c]; q[1+b]=R[a,b]+R[b,a]; q[1+c]=R[a,c]+R[c,a]; q[0]=R[c,b]-R[b,c]
    return q/np.linalg.norm(q)
def _mat(q):
    w,x,y,z=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
_L={}
def _local(clip):
    if clip in _L: return _L[clip]
    D=_c[clip].astype(float); 
    if clip in("walk","idle"): D=D[:-1]
    G=D@REST[None]; n=len(D); q=np.zeros((n,len(NAMES),4)); p=np.zeros((n,len(NAMES),3))
    for b in range(len(NAMES)):
        for k in range(n):
            A=G[k,b] if PAR[b]<0 else np.linalg.inv(G[k,PAR[b]])@G[k,b]; q[k,b]=_quat(A[:3,:3]); p[k,b]=A[:3,3]
            if k and q[k,b]@q[k-1,b]<0: q[k,b]*=-1
    _L[clip]=(q,p); return _L[clip]
def _cr(a,b,c,d,u): return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def local(clip,t):
    """local quats and offsets at phase t (cycles)"""
    q,p=_local(clip); n=len(q); x=(t%1.)*n; k=int(x); u=x-k; Q=[q[(k+j)%n].copy() for j in(-1,0,1,2)]
    for j in(0,2,3): s=np.sign((Q[j]*Q[1]).sum(1)); s[s==0]=1; Q[j]*=s[:,None]
    r=_cr(*Q,u); r/=np.linalg.norm(r,axis=1,keepdims=True); return r,_cr(*[p[(k+j)%n] for j in(-1,0,1,2)],u)
def rest_local():
    q=np.zeros((len(NAMES),4)); p=np.zeros((len(NAMES),3))
    for b in range(len(NAMES)): A=REST[b] if PAR[b]<0 else np.linalg.inv(REST[PAR[b]])@REST[b]; q[b]=_quat(A[:3,:3]); p[b]=A[:3,3]
    return q,p
def mix(a,b,w):
    s=np.sign((a[0]*b[0]).sum(1)); s[s==0]=1; q=a[0]*(1-w)+b[0]*s[:,None]*w; return q/np.linalg.norm(q,axis=1,keepdims=True),a[1]*(1-w)+b[1]*w
def world(lp,root=np.eye(4)):
    q,p=lp; G=np.zeros((len(NAMES),4,4))
    for b in range(len(NAMES)):
        A=np.eye(4); A[:3,:3]=_mat(q[b]); A[:3,3]=p[b]; G[b]=(root@A) if PAR[b]<0 else G[PAR[b]]@A
    return G
def deform(G): return G@np.linalg.inv(REST)
# ---------- raw joints of the skeleton
def joint(a,b,k=60):
    A,B=PV[a],PV[b]; from scipy.spatial import cKDTree; d,i=cKDTree(B).query(A); o=np.argsort(d)[:k]; return (A[o].mean(0)+B[i[o]].mean(0))/2
FL=dict(scap=142,hum=175,rad=176,can=187,p1=184,p2=191,p3=178); FR=dict(scap=27,hum=22,rad=24,can=37,p1=42,p2=44,p3=29)
HL=dict(fem=174,tib=171,can=183,p1=182,p2=188,p3=177,pat=180,fib=200); HR=dict(fem=0,tib=23,can=33,p1=43,p2=41,p3=31,pat=30,fib=25)
CARP=dict(L=[190,198,192,196,194,199,193,197,195],R=[34,52,38,54,32,35,53,55,45]); TARS=dict(L=[179,181,185,186,189],R=[36,40,48,49,39])
SKULL,JAW,PELV,STERN=64,58,6,102; NECK=[104,101,97,99,100,98,95]
# ---------- helpers
def nrm(v): return v/np.linalg.norm(v)
def frame(a,b,side):
    """orthonormal frame: z from b to a, x closest to side"""
    z=nrm(a-b); x=nrm(side-z*(side@z)); return np.stack([x,np.cross(z,x),z],1)
def seg(a,b,sa,A,B,sA,lat=K):
    """affine map taking segment a-b (with side vector sa) to A-B, lateral scale lat, length fitted"""
    F,G=frame(a,b,sa),frame(A,B,sA); S=np.diag([lat,lat,np.linalg.norm(A-B)/np.linalg.norm(a-b)]); L=G@S@F.T; M=np.eye(4); M[:3,:3]=L; M[:3,3]=A-L@a; return M
def ap(M,p): return (M@np.r_[p,1.])[:3]
X=np.array([1.,0,0])
# torso: axis-wise affine raw -> body rest space (withers, croup, belly fitted)
def TM(xs=.37):
    M=np.eye(4); M[0,0]=xs; M[0,3]=.005; M[1,1]=.3286; M[1,3]=-.567+1.5*.3286; M[2,2]=.303; M[2,3]=.9+.26*.303; return M
_t=TM()
SPB=[("chest",-.42),("spine_05",-.25),("spine_04",-.05),("spine_03",.15),("spine2",.34),("hips",.54)]
def _blend(M,ws):
    A=sum(w*M[I(b)] for b,w in ws); U,_,Vt=np.linalg.svd(A[:3,:3]); R=U@Vt; A=A.copy(); A[:3,:3]=R; return A
def _sw(y):
    if y<=SPB[0][1]: return [(SPB[0][0],1.)]
    if y>=SPB[-1][1]: return [(SPB[-1][0],1.)]
    for (a,ya),(b,yb) in zip(SPB,SPB[1:]):
        if y<=yb: u=(y-ya)/(yb-ya); return [(a,1-u),(b,u)]
def _bm(M,ws,p):
    """rigid blend that also carries point p with the plain linear blend"""
    A=_blend(M,ws); q=sum(w*(M[I(b)]@np.r_[p,1.])[:3] for b,w in ws); A[:3,3]=q-A[:3,:3]@p; return A
_used=set(sum([list(d.values()) for d in(FL,FR,HL,HR)],[])+CARP["L"]+CARP["R"]+TARS["L"]+TARS["R"]+[SKULL,JAW]+NECK)
TEETH=[i for i in range(NP) if i not in _used and CEN[i][1]<-2.9]; TAIL=sorted([i for i in range(NP) if i not in _used and CEN[i][1]>2.4],key=lambda i:-CEN[i][2] if CEN[i][1]>3 else -10+CEN[i][1])
TORSO=[i for i in range(NP) if i not in _used and i not in TEETH and i not in TAIL]
VERT=[i for i in TORSO if abs(CEN[i][0])<.05 and i not in(PELV,STERN) and CEN[i][2]>.9]; VERT.sort(key=lambda i:CEN[i][1])
_top={i:float(PV[i][np.argmax(PV[i][:,2]),1]) for i in TORSO}
UPT=[i for i in TEETH if np.min(np.linalg.norm(PV[SKULL]-CEN[i],axis=1))<np.min(np.linalg.norm(PV[JAW]-CEN[i],axis=1))]
def _tip(i): p=PV[i]; q=p[p[:,1]<np.quantile(p[:,1],.06)]; return q.mean(0)
def _stop(i): p=PV[i]; return p[p[:,2]>np.quantile(p[:,2],.96)].mean(0)
_FJ={}; _HJ={}
for s,d,h in(("L",FL,HL),("R",FR,HR)):
    _FJ[s]=dict(top=_stop(d["scap"]),sh=joint(d["scap"],d["hum"]),el=joint(d["hum"],d["rad"]),kn=CEN[CARP[s]].mean(0),fe=joint(d["can"],d["p1"]),pi=joint(d["p1"],d["p2"]),di=joint(d["p2"],d["p3"]),ti=_tip(d["p3"]))
    _HJ[s]=dict(hi=joint(PELV,h["fem"]),st=joint(h["fem"],h["tib"]),ho=CEN[TARS[s][1:]].mean(0),fe=joint(h["can"],h["p1"]),pi=joint(h["p1"],h["p2"]),di=joint(h["p2"],h["p3"]),ti=_tip(h["p3"]))
def _h(b): return REST[I(b),:3,3].copy()
def _mir(p,s): return p if s=="L" else np.array([.01-p[0],p[1],p[2]])
def _avg(A,B):
    """rotation halfway between two scaled maps, lateral scale K"""
    f=lambda A:np.linalg.svd(A[:3,:3]); U=lambda A:f(A)[0]@f(A)[2]; S=U(A)+U(B); u,_,v=np.linalg.svd(S); return u@v*K
_NJ=[joint(NECK[0],SKULL)]+[joint(a,b) for a,b in zip(NECK,NECK[1:])]+[joint(NECK[-1],VERT[0])]     # skull -> chest, raw
_NT=[((.005,-.800,1.885),[("neck_06",1.)]),((.005,-.735,1.835),[("neck2",.6),("neck_04",.4)]),((.005,-.655,1.72),[("neck1",.6),("neck_04",.4)]),((.005,-.605,1.58),[("neck_02",.7),("neck1",.3)]),((.005,-.585,1.44),[("neck_01",.8),("neck_02",.2)]),(tuple(ap(_t,_NJ[-1])),[("chest",.8),("neck_01",.2)])]
_TJ=[ap(np.eye(4),PV[61][PV[61][:,1]>np.quantile(PV[61][:,1],.97)].mean(0))]+[joint(a,b,12) for a,b in zip(TAIL,TAIL[1:])]+[PV[TAIL[-1]][PV[TAIL[-1]][:,2]<np.quantile(PV[TAIL[-1]][:,2],.2)].mean(0)]
_TT=[(tuple(ap(_t,_TJ[0])),"hips")]+[(tuple(_h(b)),b) for b in("tail1","tail_03","tail2","tail3","tail_06")]
def curve(P,n=200):
    P=np.array(P); P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for k in range(1,len(P)-2):
        for u in np.linspace(0,1,n//(len(P)-3),endpoint=False): o.append(_cr(P[k-1],P[k],P[k+1],P[k+2],u))
    return np.array(o+[P[-2]])
def along(C,fr):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; return np.stack([np.interp(np.asarray(fr)*L[-1],L,C[:,k]) for k in range(3)],1)
def _fr(J): L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(J),axis=0),axis=1))]; return L/L[-1]
SK=(np.array([0,-2.68,2.86]),np.array([0,-3.93,1.80]),np.array([.005,-.815,1.915]),np.array([.005,-1.165,1.600]))
_skM=seg(*SK[:2],X,SK[2],SK[3],X,.29); _jhinge=np.array([0,-2.72,2.70])
def _foot(B,T,J,k=.42):
    """coffin bone: turns with the hoof, sole flat when the hoof is flat"""
    A=np.eye(4); A[:3,:3]=B[:3,:3]*k; A[:3,3]=T-B[:3,:3]@np.array([0,0,.022])-A[:3,:3]@J; return A
def pose(M,jaw=0.):
    """all part matrices for one set of rig matrices; jaw in radians opens the mouth"""
    O=np.zeros((NP,4,4)); O[:]=np.eye(4)
    for i in TORSO:
        y=ap(_t,np.array([0,_top[i],0]))[1]; ws=[("hips",1.)] if i in(PELV,61) else _sw(y); p=ap(_t,np.array([0,_top[i],1.35])); O[i]=_bm(M,ws,p)@TM(.34 if i==PELV else .37)
    for s,d in(("L",FL),("R",FR)):
        J=_FJ[s]; S=lambda b:b+"."+s if "Leg_" not in b else b.replace("Leg_","Leg."+s+"_"); at=lambda b,p:ap(M[I(S(b))],_mir(np.array(p,float),s)); sd=lambda b:M[I(S(b))][:3,:3]@X
        T=dict(top=at("clavicle",(.075,-.265,1.475)),sh=at("clavicle",(.185,-.575,1.165)),el=at("frontUpr",(.185,-.455,.905)),kn=at("frontLwr",_h("frontLeg.L_04")),fe=at("frontLeg_04",_h("frontHorselink.L")),di=at("frontLeg_06",_h("frontFoot.L"))); pr=at("frontHorselink",_h("frontLeg.L_06")); T["pi"]=.5*(T["fe"]+.62*(T["di"]-T["fe"]))+.5*(pr*.75+T["di"]*.25); T["ti"]=at("frontFoot",(.22,-.615,.018))
        O[d["scap"]]=seg(J["top"],J["sh"],X,T["top"],T["sh"],sd("clavicle"),.33); O[d["hum"]]=seg(J["sh"],J["el"],X,T["sh"],T["el"],sd("frontUpr"),.33); O[d["rad"]]=seg(J["el"],J["kn"],X,T["el"],T["kn"],sd("frontLwr"),.32); O[d["can"]]=seg(J["kn"],J["fe"],X,T["kn"],T["fe"],sd("frontLeg_04"),.31); O[d["p1"]]=seg(J["fe"],J["pi"],X,T["fe"],T["pi"],sd("frontHorselink"),.30); O[d["p2"]]=seg(J["pi"],J["di"],X,T["pi"],T["di"],sd("frontLeg_06"),.31); O[d["p3"]]=_foot(M[I(S("frontFoot"))],T["di"],J["di"])
        A=np.eye(4); A[:3,:3]=_avg(O[d["rad"]],O[d["can"]]); A[:3,3]=T["kn"]-A[:3,:3]@J["kn"]
        for i in CARP[s]: O[i]=A
    for s,d in(("L",HL),("R",HR)):
        J=_HJ[s]; S=lambda b:b+"."+s if "Leg_" not in b else b.replace("Leg_","Leg."+s+"_"); at=lambda b,p:ap(M[I(S(b))],_mir(np.array(p,float),s)); sd=lambda b:M[I(S(b))][:3,:3]@X; H=ap(TM(.34),_HJ["L"]["hi"]); 
        T=dict(hi=ap(M[I("hips")],_mir(H,s)),st=at("rearUpr",(.225,.475,.885)),ho=at("rearLwr",_h("rearHorselink.L")),fe=at("rearHorselink",_h("rearLeg.L_04")),di=at("rearLeg_05",_h("rearFoot.L"))); pr=at("rearLeg_04",_h("rearLeg.L_05")); T["pi"]=.5*(T["fe"]+.62*(T["di"]-T["fe"]))+.5*(pr*.75+T["di"]*.25); T["ti"]=at("rearFoot",(.31,.545,.018))
        O[d["fem"]]=seg(J["hi"],J["st"],X,T["hi"],T["st"],sd("rearUpr"),.33); O[d["tib"]]=seg(J["st"],J["ho"],X,T["st"],T["ho"],sd("rearLwr"),.32); O[d["can"]]=seg(J["ho"],J["fe"],X,T["ho"],T["fe"],sd("rearHorselink"),.31); O[d["p1"]]=seg(J["fe"],J["pi"],X,T["fe"],T["pi"],sd("rearLeg_04"),.30); O[d["p2"]]=seg(J["pi"],J["di"],X,T["pi"],T["di"],sd("rearLeg_05"),.31); O[d["p3"]]=_foot(M[I(S("rearFoot"))],T["di"],J["di"]); O[d["fib"]]=O[d["tib"]]; O[d["pat"]]=O[d["fem"]]
        A=np.eye(4); A[:3,:3]=_avg(O[d["tib"]],O[d["can"]]); A[:3,3]=T["ho"]-A[:3,:3]@J["ho"]
        for i in TARS[s]: O[i]=A
        O[TARS[s][0]]=.5*(A+O[d["can"]])
    C=curve([sum(w*ap(M[I(b)],np.array(p)) for b,w in ws) for p,ws in _NT]); Q=along(C,_fr(_NJ)); sN=M[I("neck1")][:3,:3]@X
    for k,i in enumerate(NECK): O[i]=seg(_NJ[k],_NJ[k+1],X,Q[k],Q[k+1],sN,.31)
    C=curve([ap(M[I(b)],np.array(p)) for p,b in _TT]); Q=along(C,_fr(_TJ)*.86)
    for k,i in enumerate(TAIL): O[i]=seg(_TJ[k],_TJ[k+1],X,Q[k],Q[k+1],M[I("tail2")][:3,:3]@X,.30)
    h=M[I("neck_06")]@_skM; O[SKULL]=h; c,s_=np.cos(jaw),np.sin(jaw); R=np.eye(4); R[1:3,1:3]=[[c,-s_],[s_,c]]; R[:3,3]=_jhinge-R[:3,:3]@_jhinge; O[JAW]=h@R
    for i in TEETH: O[i]=h if i in UPT else h@R
    return O

def verts(O): return np.einsum("vij,vj->vi",O[LAB][:,:3,:],SVH)
SVH=np.c_[SV,np.ones(len(SV))]
HOOF=[("frontFoot.L",),("frontFoot.R",),("rearFoot.L",),("rearFoot.R",)]
