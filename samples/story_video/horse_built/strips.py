"""muscle strips painted on a mesh (from the camel film): Field, strip, cat, normals, laplace"""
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
def laplace(ed,n):
    r=np.r_[ed[:,0],ed[:,1]]; c=np.r_[ed[:,1],ed[:,0]]; A=coo_matrix((np.ones(len(r)),(r,c)),(n,n)).tocsr(); return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
