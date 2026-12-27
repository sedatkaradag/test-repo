"""The horse in a scene: skeleton (201 bones), ground contact, clods from the hooves."""
from kit import *
import bones as B
STR=6.5
_z={}
def zoff(clip,ph):
    """height correction so that the lowest hoof touches the ground (smoothed over the cycle)"""
    if clip not in _z:
        b=np.load(B.W+"body.npz"); v,WW,nm=b["v"],b["W"],list(b["names"]); n=60; Z=np.zeros(n); P=np.zeros((n,4,3))
        for k in range(n):
            M=B.deform(B.world(B.local(clip,k/n))); lo=9
            for j,h in enumerate(("frontFoot.L","frontFoot.R","rearFoot.L","rearFoot.R")): i=nm.index(h); q=v[(WW[:,i]>.9)&(v[:,2]<.012)]; p=(np.c_[q,np.ones(len(q))]@M[B.I(h)].T)[:,:3]; P[k,j]=p[p[:,2].argmin()]; lo=min(lo,P[k,j,2])
            Z[k]=lo
        F=np.fft.rfft(Z); F[7:]=0; _z[clip]=(-np.fft.irfft(F,n),P)
    Z,P=_z[clip]; n=len(Z); x=(ph%1)*n; k=int(x); u=x-k; return float(Z[k]*(1-u)+Z[(k+1)%n]*u)
def bone_mat():
    m=pbr("bone",(.84,.74,.54),.42); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; a=N(nt,"ShaderNodeAttribute",attribute_name="rest"); n=N(nt,"ShaderNodeTexNoise",i2=2.2,i3=6.); L(a.outputs["Vector"],n.inputs[0]); n2=N(nt,"ShaderNodeTexNoise",i2=22.,i3=4.); L(a.outputs["Vector"],n2.inputs[0]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(.56,.42,.24,1); e[1].position=.62; e[1].color=(.90,.82,.64,1); L(n.outputs[0],r.inputs[0])
    ao=N(nt,"ShaderNodeAttribute",attribute_name="cav"); mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); r2=N(nt,"ShaderNodeValToRGB"); e=r2.color_ramp.elements; e[0].position=.0; e[0].color=(.34,.20,.10,1); e[1].position=.55; e[1].color=(1,1,1,1); L(ao.outputs["Fac"],r2.inputs[0]); L(r.outputs[0],mu.inputs[6]); L(r2.outputs[0],mu.inputs[7]); L(mu.outputs[2],b.inputs["Base Color"]); bp=N(nt,"ShaderNodeBump",i0=.25,i1=.004); L(n2.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
def cavity(v,f,it=6):
    """0 in hollows, .5 flat, 1 on ridges: laplacian along the normal, smoothed"""
    from scipy.sparse import coo_matrix,diags
    n=len(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); vn=np.zeros_like(v); [np.add.at(vn,f[:,k],fn) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; D=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)); P=D@A; s=v.copy()
    for _ in range(it): s=P@s
    c=((v-s)*vn).sum(1); 
    for _ in range(2): c=.5*c+.5*(P@c)
    return np.clip(.5+c/(.03),0,1)
class Skeleton:
    """fly(i,t) -> None (in place) or 4x4 that is applied in the horse's own space; state(t) -> (rig matrices, root 4x4, jaw)"""
    def __init__(s,state,fly=None,mat=None):
        s.state,s.fly=state,fly; o=s.o=mesh("skeleton",B.SV*.3,B.SF,mat or bone_mat()); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",(B.SV*.314).astype(np.float32).ravel()); a=o.data.attributes.new("cav","FLOAT","POINT"); a.data.foreach_set("value",cavity(B.SV,B.SF).astype(np.float32)); s.m=Moving(o,s.v)
    def v(s,t):
        M,root,jaw=s.state(t); O=B.pose(M,jaw)
        if s.fly:
            for i in range(B.NP):
                X=s.fly(i,t,O[i])
                if X is not None: O[i]=X
        return B.verts(root@O)
    def frame(s,f): s.m.frame(f)
def run_state(D,y0=0.,clip="run",stride=STR,ph0=0.,x=0.):
    """gallop: D(t) = distance; phase follows the distance so hooves do not slide"""
    def st(t):
        d=D(t); ph=ph0+d/stride; M=B.deform(B.world(B.local(clip,ph))); r=np.eye(4); r[:3,3]=(x,y0-d,zoff(clip,ph)); return M,r,.10+.05*math.sin(ph*2*math.pi)
    return st
class Clods:
    """earth thrown up by every hoof that leaves the ground"""
    def __init__(s,D,y0=0.,clip="run",ph0=0.,n=16,t1=12.,seed=3,x=0.,events=None,power=1.):
        zoff(clip,0); Z,P=_z[clip]; k=len(Z); r=np.random.default_rng(seed); E=[]; ts=np.arange(-1.2,t1,1/240); d=np.array([D(t) for t in ts]); ph=ph0+d/STR
        for j in range(4):
            h=np.array([P[i,j,2]+Z[i] for i in range(k)]); i0=[i for i in range(k) if h[i]<.05 and h[(i+1)%k]>=.05] or [int(h.argmin())]
            for i in i0:
                q=(ph-i/k); c=np.where(np.diff(np.floor(q))>0)[0]
                for a in c: E+=[(ts[a],x+P[i,j,0],y0-d[a]+P[i,j,1])]*n
        if events is not None: E=[tuple(e) for e in events for _ in range(n)]
        s.E=np.array(E); m=len(E); s.vel=np.c_[r.normal(0,.55,m),r.uniform(-.8,2.2,m),r.uniform(1.0,3.6,m)]; s.vel*=power; s.sz=r.uniform(.006,.022,m)*r.uniform(.6,1.3,m); s.ax=r.normal(size=(m,3)); s.ax/=np.linalg.norm(s.ax,axis=1,keepdims=True); s.w=r.uniform(-14,14,m); s.off=r.normal(0,.05,(m,2)); s.cap=n*14
        s.base=np.array([[1,0,0],[-.9,.1,0],[0,1.1,.1],[0,-.8,0],[.1,0,.8],[0,.1,-.9]],float); F=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]); f=(np.arange(s.cap)[:,None,None]*6+F[None]).reshape(-1,3); m=pbr("clod",(.10,.055,.025),.95); s.o=mesh("clods",np.zeros((s.cap*6,3)),f,m,False); s.mv=Moving(s.o,s.v); s.f0=0
    def v(s,t):
        a=np.where((s.E[:,0]<s.f0/FPS+.03)&(s.E[:,0]>s.f0/FPS-1.0))[0][-s.cap:]; v=np.full((s.cap,6,3),-5.); 
        if len(a):
            u=np.maximum(0,t-s.E[a,0]); p=np.c_[s.E[a,1]+s.off[a,0],s.E[a,2]+s.off[a,1],np.full(len(a),.02)]+s.vel[a]*u[:,None]; p[:,2]-=4.9*u*u; g=p[:,2]<.0; p[g,2]=-.2; an=s.w[a]*u; c,sn=np.cos(an)[:,None,None],np.sin(an)[:,None,None]; X=s.base[None]*s.sz[a][:,None,None]; k=s.ax[a][:,None,:]; X=X*c+np.cross(np.broadcast_to(k,X.shape),X)*sn+k*(X*k).sum(2,keepdims=True)*(1-c); v[:len(a)]=X+p[:,None]
        return v.reshape(-1,3)
    def frame(s,f): s.f0=f; s.mv.frame(f)
