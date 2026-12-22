"""Extra pieces: flesh with clip/water line, fat, eye, nostril, section plate, twigs, droplets, pool, blood cells."""
import bpy,math,numpy as np
import ecorche as ec, ecmat
from ecmat import N,attr
from world import *
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def seg(t,a,b): return float(ease((t-a)/(b-a)))
def back(x,s=1.4): x=np.clip(x,0,1)-1; return 1+x*x*((s+1)*x+s)
class Vals:
    """named value nodes shared by all materials"""
    def __init__(s): s.n={}
    def node(s,nt,name,v=0.): n=N(nt,"ShaderNodeValue"); n.outputs[0].default_value=v; s.n.setdefault(name,[]).append(n); return n.outputs[0]
    def set(s,**k):
        for a,v in k.items():
            for n in s.n.get(a,[]): n.outputs[0].default_value=float(v)
def M_(nt,op,a,b=None,c=None,clamp=False):
    n=N(nt,"ShaderNodeMath",operation=op); n.use_clamp=clamp
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: nt.links.new(x,n.inputs[i])
    return n.outputs[0]
def hz(V_,nt,sh):
    """haze driven by the shared values hzd (distance) and storm (0..1)"""
    L=nt.links.new; cd=N(nt,"ShaderNodeCameraData"); d=V_.node(nt,"hzd",300.); f=M_(nt,"SUBTRACT",1.,M_(nt,"EXPONENT",M_(nt,"DIVIDE",cd.outputs["View Distance"],M_(nt,"MULTIPLY",d,-1.))))
    lp=N(nt,"ShaderNodeLightPath"); f=M_(nt,"MULTIPLY",f,lp.outputs["Is Camera Ray"]); em=N(nt,"ShaderNodeEmission"); mc=N(nt,"ShaderNodeMix",data_type="RGBA"); mc.inputs[6].default_value=(*HAZE,1); mc.inputs[7].default_value=(.60,.34,.15,1); L(V_.node(nt,"storm"),mc.inputs[0]); L(mc.outputs[2],em.inputs[0]); em.inputs[1].default_value=.85
    mx=N(nt,"ShaderNodeMixShader"); L(f,mx.inputs[0]); L(sh,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); return mx.outputs[0]
def finish(V_,m,sh,holes=None):
    nt=m.node_tree; L=nt.links.new; out=hz(V_,nt,sh)
    if holes is not None: tr=N(nt,"ShaderNodeBsdfTransparent"); mx=N(nt,"ShaderNodeMixShader"); L(holes,mx.inputs[0]); L(out,mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); out=mx.outputs[0]
    L(out,nt.nodes["Material Output"].inputs["Surface"])
def flesh(V_,cut=False,gul=False):
    m=ecmat.make_mat(); nt=m.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; L=nt.links.new; holes=None
    if gul:
        a=lambda s:N(nt,"ShaderNodeAttribute",attribute_name=s).outputs["Fac"]; u,w=a("gu"),a("gw"); h=V_.node(nt,"g_head"); tail=V_.node(nt,"g_tail"); ph=V_.node(nt,"g_phase")
        on=M_(nt,"MULTIPLY",M_(nt,"SMOOTH_MIN",M_(nt,"MULTIPLY",M_(nt,"SUBTRACT",h,u),25.,clamp=True),1.,.1),M_(nt,"MULTIPLY",M_(nt,"SUBTRACT",u,tail),25.,clamp=True)); pul=M_(nt,"MULTIPLY_ADD",M_(nt,"SINE",M_(nt,"MULTIPLY_ADD",u,70.,ph)),.30,.75)
        f=M_(nt,"MULTIPLY",M_(nt,"MULTIPLY",on,w),pul,clamp=True); b.inputs["Emission Color"].default_value=(.02,.32,1.,1); L(M_(nt,"MULTIPLY",f,3.2),b.inputs["Emission Strength"])
    if cut:
        r=N(nt,"ShaderNodeAttribute",attribute_name="erest"); s=N(nt,"ShaderNodeSeparateXYZ"); L(r.outputs["Vector"],s.inputs[0])
        holes=M_(nt,"MULTIPLY",M_(nt,"LESS_THAN",s.outputs[0],PLANE),M_(nt,"LESS_THAN",M_(nt,"MULTIPLY_ADD",s.outputs[2],.35,s.outputs[1]),V_.node(nt,"cut",-9.)))
    finish(V_,m,b.outputs[0],holes); return m
PLANE=-.012
def simple(V_,name,col,rough=.5,coat=0.,bump=None,emis=None,ecol=None,alpha=None,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.08; b.inputs["Specular IOR Level"].default_value=spec
    if bump: g=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=bump[0]; n.inputs["Detail"].default_value=4; nt.links.new(g.outputs["Object"],n.inputs["Vector"]); p=N(nt,"ShaderNodeBump"); p.inputs["Strength"].default_value=bump[1]; p.inputs["Distance"].default_value=bump[2]; nt.links.new(n.outputs["Fac"],p.inputs["Height"]); nt.links.new(p.outputs[0],b.inputs["Normal"])
    if emis: b.inputs["Emission Color"].default_value=(*(ecol or col),1); b.inputs["Emission Strength"].default_value=emis
    if alpha is not None: b.inputs["Alpha"].default_value=alpha
    finish(V_,m,b.outputs[0]); return m
def vcol(V_,name,rough=.4,coat=.3,noise=(60,.4,.003)):
    m=simple(V_,name,(1,1,1),rough,coat,noise); nt=m.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; a=N(nt,"ShaderNodeAttribute",attribute_name="ecol"); nt.links.new(a.outputs["Color"],b.inputs["Base Color"]); return m
# ---------- fat
class Fat:
    def __init__(s,R,V_):
        d=R.body; E=R.ebase; W=R.bodyW; y,z=E[:,1],E[:,2]; wl=lambda ks:np.asarray(W[:,[i for i,k in enumerate(R.names) if any(q in k for q in ks)]].sum(1)).ravel()
        low=wl(["Lwr","Hors","Foot","Toe"]); hd=wl(["head","jaw","tail"]); nk=wl(["neck"])
        reg=np.clip(1-3*low,0,1)*np.clip(1-3*hd,0,1)*np.clip((z-1.0)/.12,0,1)*np.clip((y+.80)/.25,0,1)*np.clip(1-nk*.6,0,1)*np.clip((1.12-y)/.12,0,1)
        lump=fbm(y*7+3*np.sign(E[:,0]),z*7+E[:,0]*5,4,3); s.T=(.024+.010*lump)*reg; s.T=R.L@(R.L@s.T)
        sk=R.skin; tr=(np.abs(sk[:,0])<.16)&(sk[:,1]>-.4)&(sk[:,1]<1.2); bi=np.linspace(-.35,1.15,60); zd=np.array([sk[tr&(np.abs(sk[:,1]-b)<.03),2].max() for b in bi]); zd=np.convolve(np.pad(zd,2,mode="edge"),np.ones(5)/5,"valid")-.018
        zt=np.array([z[(np.abs(E[:,0])<.12)&(np.abs(y-b)<.03)&(nk<.3)].max() for b in bi]); zt=np.convolve(np.pad(zt,2,mode="edge"),np.ones(5)/5,"valid"); z0=1.52
        g=np.clip((z-z0)/(np.interp(y,bi,zt)-z0),0,1.02); s.dz=g*np.clip(np.interp(y,bi,zd)-np.interp(y,bi,zt),0,1)*np.clip((y+.32)/.12,0,1)*np.clip((1.0-y)/.15,0,1)*(nk<.4)*np.clip(1-2*low,0,1); s.dz=R.L@s.dz
        s.dist=np.hypot(y-.36,(z-1.75)*1.2); keep=(reg>0)&(z>.95); q=R.bodyq; s.o=mesh("fat",E,q[keep[q].all(1)]); s.R=R; s.lump=lump
        m=simple(V_,"fatm",(.80,.56,.22),.48,.12); nt=m.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; L=nt.links.new; a=s.o.data.attributes.new("erest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",E.astype(np.float32).ravel()); r=N(nt,"ShaderNodeAttribute",attribute_name="erest")
        v=N(nt,"ShaderNodeTexVoronoi",feature="SMOOTH_F1"); v.inputs["Scale"].default_value=26; L(r.outputs["Vector"],v.inputs["Vector"]); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=9; n.inputs["Detail"].default_value=5; L(r.outputs["Vector"],n.inputs["Vector"])
        bp=N(nt,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.55; bp.inputs["Distance"].default_value=.012; bp.invert=True; L(v.outputs["Distance"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
        cr=N(nt,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(.60,.30,.06,1); cr.color_ramp.elements[1].color=(.84,.60,.22,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.62; L(n.outputs["Fac"],cr.inputs[0]); L(cr.outputs[0],b.inputs["Base Color"])
        hm=N(nt,"ShaderNodeMix",data_type="RGBA"); hm.inputs[7].default_value=(.62,.045,.008,1); ht=V_.node(nt,"heat"); L(M_(nt,"MULTIPLY",ht,M_(nt,"MULTIPLY_ADD",n.outputs["Fac"],1.1,.15),clamp=True),hm.inputs[0]); L(cr.outputs[0],hm.inputs[6]); L(hm.outputs[2],b.inputs["Base Color"]); b.inputs["Emission Color"].default_value=(1.,.09,.006,1); L(M_(nt,"MULTIPLY",ht,M_(nt,"MULTIPLY",M_(nt,"POWER",n.outputs["Fac"],2.),1.1)),b.inputs["Emission Strength"]); s.o.data.materials.append(m)
    def co(s,on,hump):
        """on 0..1: fat grows all over; hump 0..1: it moves to the top"""
        R=s.R; E=R.body["E"]; Nn=R.body["N"]; h=ease(hump*1.7-np.clip(s.dist/1.1,0,1)*.7); g=ease(on*1.9-np.clip(.5+.5*s.lump/1.6,0,1)*.9)
        shed=ease(hump*1.7-np.clip(1-s.dist/1.1,0,1)*.7); a=s.T*g*(1-shed)
        B=R.ebase; up=np.clip(s.dz/.03,0,1)*h; cov=np.maximum(np.clip(a/.010,0,1),up)
        return B+Nn*(a+.020*cov-.006*(1-cov))[:,None]+np.c_[np.zeros((len(E),2)),s.dz*h]
# ---------- eye with the third eyelid
class Eye:
    def __init__(s,R,V_,E,Nn):
        s.R=R; i=np.where((E[:,0]<0)&(np.hypot(E[:,1]+1.187,E[:,2]-1.968)<.008))[0]; p=E[i].mean(0); s.ax=np.array([-.93,-.33,.06]); s.ax/=np.linalg.norm(s.ax); s.r=.0245; s.c=p-s.ax*(s.r-.0115)
        k=48; th=np.linspace(0,np.pi,k); ph=np.linspace(0,2*np.pi,k*2,endpoint=False); T,P=np.meshgrid(th,ph,indexing="ij"); up=np.array([0,0,1.]); e1=np.cross(up,s.ax); e1/=np.linalg.norm(e1); e2=np.cross(s.ax,e1); s.e1,s.e2=e1,e2
        D=np.cos(T)[...,None]*s.ax+np.sin(T)[...,None]*(np.cos(P)[...,None]*e1+np.sin(P)[...,None]*e2); i=np.arange(k*k*2).reshape(k,2*k); q=np.stack([i[:-1],i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1]],-1).reshape(-1,4); s.co=(s.c+D*s.r).reshape(-1,3); s.o=mesh("eye",s.co,q)
        t=T.ravel(); pu=np.hypot(np.sin(t)*np.cos(P.ravel())/.40,np.sin(t)*np.sin(P.ravel())/.24); C=np.zeros((len(t),3)); C[:]=(.72,.60,.50); C[t<.98]=(.030,.012,.006); C[t<.90]=(.42,.17,.045); C[t<.62]=(.26,.095,.022); C[pu<1]=(.004,.003,.003); attr(s.o.data,"ecol",C); s.o.data.materials.append(vcol(V_,"eyem",.12,1.,None))
        n=40; u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(-1,1,n),indexing="ij"); s.u,s.v=u.ravel(),v.ravel(); i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); s.lid=mesh("lid3",s.shell(0.),q); m=simple(V_,"lidm",(.82,.66,.62),.16,1.,(90,.25,.001),alpha=.66); s.lid.data.materials.append(m)
        s.sgn=1 if (s.e1[1]<0) else -1
    def shell(s,a):
        phi=np.radians(88)-np.radians(176)*s.u*a; the=np.radians(82)*s.v; sg=1 if s.e1[1]<0 else -1; r=s.r*1.035+.0012*np.exp(-((1-s.u)/.05)**2)*(a>.02)
        return s.c+r[:,None]*(np.cos(the)*np.cos(phi))[:,None]*s.ax+(r*np.cos(the)*np.sin(phi)*sg)[:,None]*s.e1+(r*np.sin(the))[:,None]*s.e2 if np.ndim(r) else None
    def put(s,mats,a):
        T=mats["head"]; f=lambda c:c@T[:3,:3].T+T[:3,3]; s.R.put(s.o,f(s.co)); s.R.put(s.lid,f(s.shell(a))); s.lid.hide_render=bool(a<.02)
# ---------- nostril (head mesh): a slit that closes
NC=np.array([-1.440,1.925]); ND=np.array([-.052,-.040]); ND=ND/np.linalg.norm(ND)
def nostril(E,Nn,col,openv):
    p=np.c_[E[:,1],E[:,2]]-NC; a=p@ND; b=p@np.array([-ND[1],ND[0]]); lat=np.abs(E[:,0]+.015)>.006; hl,hb=.027,.0007+.0112*openv; bend=b-.004*(1-(a/hl)**2)
    r=np.hypot(a/hl,bend/hb); w=np.hypot(a/(hl+.012),bend/(hb+.011)); m=lat&(np.abs(Nn[:,0])>.15); dep=np.where(m,np.clip(1.08-r,0,1)**.5,0)*(.0035+.022*openv); rim=np.where(m,np.exp(-((r-1.25-.25*(1-openv))/(.33+.35*(1-openv)))**2),0)*(.0045+.0035*(1-openv))
    c=col.copy(); k=np.where(m,np.clip((1.12-r)/.25,0,1),0)[:,None]; c=c*(1-k)+np.array([.012,.003,.003])*k; k2=np.where(m,np.exp(-((r-1.35)/.3)**2),0)[:,None]*.55; c=c*(1-k2)+np.array([.36,.13,.10])*k2
    return E+Nn*(rim-dep)[:,None],c
# ---------- spheres
def ico(sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; me=o.data; c=np.array([v.co[:] for v in me.vertices]); f=np.array([p.vertices[:] for p in me.polygons]); bpy.data.objects.remove(o); return c,f
class Balls:
    def __init__(s,n,mat,name="balls"): s.c,f=ico(); s.n=n; k=len(s.c); s.o=mesh(name,np.zeros((n*k,3)),(f[None]+np.arange(n)[:,None,None]*k).reshape(-1,3)); s.o.data.materials.append(mat)
    def put(s,P,r,stretch=None):
        r=np.broadcast_to(np.asarray(r,float),(s.n,)); c=np.broadcast_to(s.c,(s.n,)+s.c.shape)*r[:,None,None]
        if stretch is not None: d,k=stretch; c=c+(c@d)[...,None]*d*(np.broadcast_to(k,(s.n,))[:,None,None])
        s.o.data.vertices.foreach_set("co",(c+np.asarray(P)[:,None]).astype(np.float32).ravel()); s.o.data.update()
# ---------- twigs with thorns
def tube(P,r,k=10):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([.3,.2,.9]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(T,A); a=np.linspace(0,2*np.pi,k,endpoint=False); r=np.broadcast_to(r,(len(P),))
    V_=P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*A[:,None]+np.sin(a)[None,:,None]*B[:,None]); n=len(P); i=np.arange(n*k).reshape(n,k); q=np.stack([i[:-1],i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1]],-1).reshape(-1,4); return V_.reshape(-1,3),q
class Twigs:
    def __init__(s,V_,paths,seed=1,step=.045,tl=.045,leaves=True):
        rng=np.random.default_rng(seed); vs,qs,cs=[],[],[]; n=0
        def add(v,q,c):
            nonlocal n; vs.append(v); qs.append(q+n); n+=len(v); cs.append(np.broadcast_to(c,(len(v),3)) if np.ndim(c)==1 else c)
        for P,r0,r1 in paths:
            P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=max(8,int(L[-1]/.012)); u=np.linspace(0,L[-1],m); C=np.stack([np.interp(u,L,P[:,i]) for i in range(3)],1); C+=np.cumsum(rng.normal(size=C.shape)*.0007,0); R_=np.linspace(r0,r1,m); v,q=tube(C,R_*(1+.12*np.sin(u*160))); add(v,q,(.16,.085,.045))
            for x in np.arange(step*.6,L[-1],step):
                c=np.array([np.interp(x,u,C[:,i]) for i in range(3)]); t=np.array([np.interp(min(x+.01,L[-1]),u,C[:,i]) for i in range(3)])-c; t/=np.linalg.norm(t)+1e-9; a=rng.normal(size=3); a-=a@t*t; a/=np.linalg.norm(a)
                for sg in (1,-1):
                    d=a*sg+t*.35+rng.normal(size=3)*.12; d/=np.linalg.norm(d); l=tl*rng.uniform(.7,1.25); w=np.linspace(0,1,7); v,q=tube(c+d*(w[:,None]*l)+t*(w[:,None]**2*l*.12),np.interp(w,[0,1],[.0027,.0002])*(tl/.045)**.5,8); col=np.repeat(np.array([[.30,.17,.08]])*(1-w[:,None])+np.array([[.74,.62,.44]])*w[:,None],8,0); col=np.where(np.repeat(w,8)[:,None]>.88,(.25,.08,.04),col); add(v,q,col)
                if leaves:
                    for k in range(5):
                        d=rng.normal(size=3); d/=np.linalg.norm(d); e=np.cross(d,rng.normal(size=3)); e/=np.linalg.norm(e); l=rng.uniform(.010,.018); z=np.array([c+d*.006,c+d*(.006+l*.5)+e*l*.24,c+d*(.006+l),c+d*(.006+l*.5)-e*l*.24]); add(z,np.array([[0,1,2,3]]),np.array([.10,.17,.045])*rng.uniform(.7,1.4))
        s.co=np.vstack(vs); s.o=mesh("twigs",s.co,np.vstack(qs)); attr(s.o.data,"ecol",np.vstack(cs)); s.o.data.materials.append(vcol(V_,"twigm",.55,.1,(300,.3,.001)))
# ---------- jaw: the lower lip, tongue, teeth and jaw bone turn about the hinge; the lips are cut along the mouth line
JH=np.array([-1.085,1.895]); CORNER=-1.345
mline=lambda y:np.interp(y,[-1.50,-1.40,-1.30],[1.852,1.858,1.862])
def jawfade(y): return ease((-1.085-y)/.085)
def jaww(y,z,cut=True):
    """how much a point follows the lower jaw (0..1)"""
    band=np.interp(y,[CORNER,-1.30,-1.26,-1.12],[.008,.013,.024,.055]); w=ease((mline(y)-z)/band+.5)
    if cut: w=np.where(y<CORNER,(z<mline(y)).astype(float),w)
    return w*jawfade(y)
def jawopen(E,w,deg):
    a=math.radians(deg); y,z=E[:,1]-JH[0],E[:,2]-JH[1]; c,s_=math.cos(a),math.sin(a); o=E.copy(); o[:,1]+=w*(c*y-s_*z-y); o[:,2]+=w*(s_*y+c*z-z); return o
def lipcut(E,q):
    """quads that do not bridge the two lips"""
    y,z=E[:,1][q],E[:,2][q]; up=z>mline(y); ym=y.mean(1); d=(z-mline(y)).mean(1); notch=(ym>=CORNER)&(np.abs(d)<.0045)&(ym<CORNER+.034*(1-(d/.0045)**2)); return q[~(((ym<CORNER)&up.any(1)&~up.all(1))|notch)]
# ---------- section through the head (midline), drawn in side view and raised as a relief
class Section:
    def __init__(s,R,V_,E,q,mouth=1.):
        import cv2
        P=PLANE; segs=[]; x=E[:,0]-P
        for tri in (q[:,[0,1,2]],q[:,[0,2,3]]):
            X=x[tri]; m=(X.min(1)<0)&(X.max(1)>0)
            for t_ in tri[m]:
                pts=[]
                for a,b in ((0,1),(1,2),(2,0)):
                    i,j=t_[a],t_[b]
                    if x[i]*x[j]<0: w=x[i]/(x[i]-x[j]); pts.append(E[i]*(1-w)+E[j]*w)
                if len(pts)==2: segs.append((pts[0][1:],pts[1][1:]))
        g=.0010; y0,z0=-1.53,1.46; W_,H_=int(.62/g),int(.66/g); im=np.zeros((H_,W_),np.uint8); f=lambda p:(int(round((p[0]-y0)/g)),int(round((p[1]-z0)/g)))
        for a,b in segs: cv2.line(im,f(a),f(b),255,2)
        im=cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); ff=im.copy(); mk=np.zeros((H_+2,W_+2),np.uint8); cv2.floodFill(ff,mk,(W_//8,H_-3),128); cv2.floodFill(ff,mk,(2,2),128); cv2.floodFill(ff,mk,(2,H_-3),128); cv2.floodFill(ff,mk,(W_//2,H_-2),128); inside=cv2.erode((ff!=128).astype(np.uint8),np.ones((3,3)))>0
        s.dist=cv2.distanceTransform(inside.astype(np.uint8),cv2.DIST_L2,5)*g; Y,Z=np.meshgrid(y0+np.arange(W_)*g,z0+np.arange(H_)*g); s.Y,s.Z=Y,Z; P2=np.c_[Y.ravel(),Z.ravel()]; n=len(P2)
        F=ec.Field(n); al=np.ones(n,bool); S=lambda path,w,h,pri=0,ty="muscle",**k: ec.strip(F,P2,al,path,w,h,pri,ty,**k)
        poly=lambda pts: cv2.fillPoly(np.zeros((H_,W_),np.uint8),[np.array([f(p) for p in ec.cat(pts,80)])],1).ravel()>0
        C=np.zeros((n,3)); C[:]=(.30,.045,.035); h=np.zeros(n); y,z=P2.T; ns=fbm(y*60,z*60,2,4); C*=(1+.28*ns)[:,None]
        # nose: air space between the nasal bone and the palate
        nose=poly([(-1.475,1.925),(-1.43,1.958),(-1.34,1.982),(-1.24,1.990),(-1.16,1.965),(-1.12,1.915),(-1.13,1.885),(-1.2,1.895),(-1.32,1.893),(-1.42,1.893),(-1.475,1.905)]); mou=poly([(-1.490,1.853),(-1.40,1.872),(-1.28,1.880),(-1.17,1.872),(-1.12,1.835),(-1.13,1.800),(-1.2,1.812),(-1.32,1.826),(-1.42,1.838),(-1.488,1.849)])
        d1=cv2.GaussianBlur(nose.reshape(H_,W_).astype(np.float32),(0,0),2.8).ravel(); d2=cv2.GaussianBlur(mou.reshape(H_,W_).astype(np.float32),(0,0),2.8).ravel(); h-=.030*d1+.036*d2; C=C*(1-d1)[:,None]+np.array([.15,.016,.018])*d1[:,None]; C=C*(1-d2)[:,None]+np.array([.13,.018,.018])*d2[:,None]
        s.nose,s.mou=nose,mou
        # skull parts, cut
        bones=[([(-1.40,1.972),(-1.30,1.998),(-1.20,2.018),(-1.10,2.045),(-1.02,2.035)],[.005,.0075,.010,.013,.010]),([(-1.455,1.882),(-1.36,1.886),(-1.24,1.888),(-1.15,1.880)],[.007,.0065,.006,.005]),([(-1.47,1.822),(-1.38,1.815),(-1.26,1.796),(-1.14,1.775),(-1.09,1.80),(-1.075,1.86)],[.008,.012,.012,.012,.012,.009]),([(-1.02,2.035),(-.985,1.99),(-.99,1.93),(-1.05,1.905),(-1.12,1.915)],[.009,.009,.010,.012,.008])]
        for p,w in bones: S(p,w,.008,.004,"bone",taper=.05)
        brain=poly([(-1.13,1.955),(-1.10,2.015),(-1.045,2.022),(-1.005,1.99),(-1.01,1.945),(-1.06,1.928)])
        # folded passages (turbinates)
        rng=np.random.default_rng(5); s.flow=[]
        for k in range(7):
            v=(k+.6)/7; path=[]
            for u in np.linspace(0,1,16):
                yy=-1.445+.285*u; lo=np.interp(yy,[-1.47,-1.42,-1.32,-1.2,-1.14],[1.907,1.898,1.898,1.900,1.895]); hi=np.interp(yy,[-1.47,-1.43,-1.34,-1.24,-1.16],[1.925,1.952,1.976,1.984,1.96]); path.append((yy,lo+(hi-lo)*(v+.045*np.sin(u*14+k*1.9)+.02*np.sin(u*31+k))))
            S(path[1:-1],[.0024,.0042,.0044,.0040,.0022],.020,.0,"tendon",taper=.10); s.flow.append(np.array(path))
        for (cy,cz,r0) in ((-1.215,1.955,.016),(-1.29,1.945,.014),(-1.255,1.918,.012),(-1.345,1.925,.0125),(-1.175,1.925,.013)):   # scrolls
            a=np.linspace(0,3.6*np.pi,40); r=r0*(1-a/a[-1]*.86); S(np.c_[cy+r*np.cos(a),cz+r*np.sin(a)],.0024,.024,.004,"tendon",taper=.03)
        tong=poly([(-1.462,1.846),(-1.42,1.852),(-1.33,1.853),(-1.22,1.850),(-1.15,1.832),(-1.13,1.805),(-1.2,1.812),(-1.32,1.824),(-1.42,1.836)]); td=cv2.distanceTransform(tong.reshape(H_,W_).astype(np.uint8),cv2.DIST_L2,5).ravel()*g; 
        t=F.t; put=F.id>0; bone=put&(t==2); con=put&(t==1); dk=1-np.clip((1-np.abs(F.m))/.35,0,1)
        C[bone]=(np.array([.66,.50,.32])*(1+.20*ns[:,None])*(1-.35*dk[:,None]))[bone]; C[con]=(np.array([.60,.17,.145])*(1+.10*ns[:,None])*(1-.55*dk[:,None]))[con]; h=np.where(bone,.004+.4*F.h,h); h=np.where(con&(d1>.4),-.030*d1+np.maximum(F.h,0)*1.05,h)
        C[brain]=(np.array([.60,.36,.32])*(1-.4*(np.sin(y*330+4*ns)*np.sin(z*300+3*ns)>.35)[:,None]))[brain]; h[brain]=.004
        th_=np.clip(td/.010,0,1)**.5; h=np.where(tong,-.036+.032*th_,h); C[tong]=(np.array([.50,.13,.115])*(1+.16*ns[:,None]))[tong]
        s.teeth=[]
        for k in range(6):
            yy=-1.315+k*.027
            for zz,up in ((1.872,1),(1.836,-1)): S([(yy,zz+.010*up),(yy,zz-.007*up)],.0112,.014,.03,"bone",taper=.35)
        for k in range(2): S([(-1.468+.012*k,1.838),(-1.474+.012*k,1.856)],.0052,.010,.03,"bone",taper=.3)
        th=(F.id>0)&(F.h>.031)&(F.t==2); C[th]=(np.array([.80,.70,.50])*(1-.6*(np.abs(F.m)>.82)[:,None]))[th]; h[th]=-.020+.9*(F.h[th]-.03)*1.
        mu=~(bone|con|tong|brain|th)&(d1<.3)&(d2<.3); fb=np.sin((y*.8+z*1.2)*900+ns*5); C[mu]*=(1+.16*fb[mu,None]); fatl=mu&(s.dist.ravel()<.006); C[fatl]=(np.array([.66,.42,.22])*(1+.1*ns[:,None]))[fatl]
        h=cv2.GaussianBlur(h.reshape(H_,W_).astype(np.float32),(0,0),1.0).ravel(); idx=np.arange(n).reshape(H_,W_); qq=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); In=inside.ravel()&~((y>-1.0)&(z<1.9))&(y<-.955); qq=qq[In[qq].all(1)]
        s.jw=np.where(mou,ease((1.874-z)/.021),np.where(tong|(z<mline(y)),1.,0.)); s.jw=np.where(tong,1.,s.jw); s.jw=np.where(th&(z>1.8565),0.,np.where(th,1.,s.jw)); s.jw*=jawfade(y); cav=mou&~tong&~th
        s.jw=cv2.GaussianBlur(s.jw.reshape(H_,W_).astype(np.float32),(0,0),1.2).ravel().astype(float); zc=1.8595; sp=cav&(np.abs(z-zc)<.0068)&(y<CORNER+.045*(1-((z-zc)/.0068)**2)); fr=y<CORNER; lo=np.where(cav,z<zc,z<mline(y))|tong; lo=np.where(th,z<1.8565,lo); s.jw=np.where(fr,lo*jawfade(y),s.jw); lq=lo[qq]; qq=qq[~(sp[qq].any(1)|(fr[qq].all(1)&lq.any(1)&~lq.all(1)))]
        s.h=h; s.co=np.c_[P-h,y,z]; s.o=mesh("section",s.co,qq); attr(s.o.data,"ecol",np.clip(C,0,1)); s.o.data.materials.append(vcol(V_,"secm",.30,.6,(140,.35,.002)))
        # hard backward-pointing bumps lining the mouth
        rng=np.random.default_rng(2); vs,qs=[],[]; nn=0; pw=[]
        for yy in np.arange(-1.452,-1.33,.0165):
            for r_,zz in enumerate(np.arange(1.8455,1.876,.0088)):
                yb=yy+(r_%2)*.0082; 
                if not mou.reshape(H_,W_)[min(H_-1,int((zz-z0)/g)),min(W_-1,int((yb-y0)/g))]: continue
                l=.0175*rng.uniform(.85,1.12); w=np.linspace(0,1,8); b=np.array([P+.017,yb,zz]); dr=np.array([-.55,.80,.22*(-1 if zz>1.862 else 1)]); C_=b+dr*(w[:,None]*l)+np.array([0,.004,0])*(w[:,None]**2); v,qk=tube(C_,(.0043*(1-w**1.7)+.0003),10); vs.append(v); qs.append(qk+nn); nn+=len(v); pw.append(np.full(len(v),float(zz<1.858)*jawfade(yb)))
        s.pap=np.vstack(vs); s.pjw=np.concatenate(pw); s.po=mesh("papillae",s.pap,np.vstack(qs)); s.po.data.materials.append(simple(V_,"papm",(.72,.40,.33),.28,.7,(200,.3,.001)))
    def put(s,R,mats,jaw=0.):
        T=mats["head"]; f=lambda c:c@T[:3,:3].T+T[:3,3]; R.put(s.o,f(jawopen(s.co,s.jw,jaw))); R.put(s.po,f(jawopen(s.pap,s.pjw,jaw)))
