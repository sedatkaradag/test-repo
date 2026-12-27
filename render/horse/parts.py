"""things that are put into or next to the horse: hooves, leg springs, eyes with lids, padlock, hammer, toe, sprites"""
from kit import *; import bones as B,body; from body import Attached
HOOFN=("frontFoot.L","frontFoot.R","rearFoot.L","rearFoot.R")
def hoof_mat(name="hoof"):
    m=pbr(name,(.10,.07,.055),.38,0,.35); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; a=N(nt,"ShaderNodeAttribute",attribute_name="rest"); s=N(nt,"ShaderNodeMapping"); s.inputs["Scale"].default_value=(6,6,90); L(a.outputs["Vector"],s.inputs[0]); n=N(nt,"ShaderNodeTexNoise",i2=2.,i3=4.); L(s.outputs[0],n.inputs[0]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.3; e[0].color=(.045,.030,.024,1); e[1].position=.7; e[1].color=(.20,.14,.10,1); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"]); return m
def hoof_faces(which=HOOFN,z=.098):
    U,F=body.U,body.FF; i=[B.I(n) for n in which]; w=(body.WT*np.isin(body.TOP,i)).sum(1); ok=(w>.5)&(U[:,2]<z); f=F[ok[F].all(1)]; u=np.unique(f); mp=-np.ones(len(U),int); mp[u]=np.arange(len(u)); return U[u],mp[f],u
def full(u):
    A=np.zeros((len(u),len(B.NAMES)),np.float32); [np.add.at(A,(np.arange(len(u)),body.TOP[u,k]),body.WT[u,k]) for k in range(4)]; return A
class Hooves(Attached):
    def __init__(s,state,which=HOOFN,mat=None):
        v,f,u=hoof_faces(which); o=mesh("hooves",v,f,mat or hoof_mat()); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",v.astype(np.float32).ravel()); super().__init__(o,state,v,full(u))
def hoof_table(name="frontFoot.L",na=72,nh=12):
    """radius of the real hoof by angle and height, for the nail that turns into it: points (nh,na,3), angle 0 = front (-Y)"""
    from scipy.interpolate import griddata
    v,f,u=hoof_faces((name,),.105); c=np.array([v[:,0].mean(),(v[:,1].min()+v[:,1].max())/2]); an=np.arctan2(v[:,0]-c[0],-(v[:,1]-c[1])); r=np.hypot(v[:,0]-c[0],v[:,1]-c[1]); nrm_=r>.6*np.percentile(r,95)*np.clip(1-.25*v[:,2]/.1,.6,1); P=[]
    for z in np.linspace(.004,.092,nh):
        ro=[]
        for a in np.linspace(-np.pi,np.pi,na): d=np.abs((an-a+np.pi)%(2*np.pi)-np.pi); q=(d<.14)&(np.abs(v[:,2]-z)<.011); ro.append(np.percentile(r[q],92) if q.sum()>2 else np.nan)
        ro=np.array(ro); bad=np.isnan(ro); ro[bad]=np.interp(np.flatnonzero(bad),np.flatnonzero(~bad),ro[~bad]); k=np.ones(5)/5; ro=np.convolve(np.r_[ro[-3:-1],ro,ro[1:3]],k,"valid"); P.append(ro)
    return c,np.array(P)
class Springs:
    """red coil springs behind the cannon bones; load(t,leg) 0..1 squeezes them, grow(t,leg) 0..1 puts them in"""
    def __init__(s,state,load,grow,turns=6,mat=None):
        s.state,s.load,s.grow=state,load,grow; s.t=turns; s.n=turns*18+1; s.k=8; i=np.arange(s.n-1)[:,None]*s.k; j=np.arange(s.k)[None]; f=np.stack([i+j,i+(j+1)%s.k,i+s.k+(j+1)%s.k,i+s.k+j],2).reshape(-1,4); f=np.concatenate([f+q*s.n*s.k for q in range(4)]); s.o=mesh("springs",np.zeros((4*s.n*s.k,3)),f,mat or pbr("spring",(.95,.10,.02),.25,.35,.6)); s.m=Moving(s.o,s.v)
    def v(s,t):
        M,r,_=s.state(t); O=B.pose(M); out=[]
        for q,(d,J,kn,sd) in enumerate(((B.FL,B._FJ["L"],"kn","L"),(B.FR,B._FJ["R"],"kn","R"),(B.HL,B._HJ["L"],"ho","L"),(B.HR,B._HJ["R"],"ho","R"))):
            R0=r@O[d["can"]]; a=(R0@np.r_[J[kn],1])[:3]; b=(R0@np.r_[J["fe"],1])[:3]; ax=(b-a)/np.linalg.norm(b-a); x=R0[:3,0]/np.linalg.norm(R0[:3,0]); bk=np.cross(ax,x); bk/=np.linalg.norm(bk); bk*=np.sign(bk@(R0[:3,1])) or 1; L=np.linalg.norm(b-a); g=s.grow(t,q); ld=s.load(t,q); off=bk*(.068+.02*ld+(1-g)*.8); p0=a+ax*L*(.06+.20*ld)+off; p1=b+ax*L*(.10)+off; u=np.linspace(0,1,s.n); th=u*s.t*2*np.pi; rad=.043*(1+.25*ld)*min(1,g*3); C=p0+(p1-p0)*u[:,None]+(x[None]*np.cos(th)[:,None]+bk[None]*np.sin(th)[:,None])*rad; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; n1=np.cross(T,ax); n1/=np.linalg.norm(n1,axis=1,keepdims=True)+1e-9; n2=np.cross(T,n1); an=np.linspace(0,2*np.pi,s.k,endpoint=False); w=.0115*min(1,g*3); out.append((C[:,None]+(n1[:,None]*np.cos(an)[None,:,None]+n2[:,None]*np.sin(an)[None,:,None])*w).reshape(-1,3))
        return np.concatenate(out)
    def frame(s,f): s.m.frame(f)
EYEX=.121
class Eyes:
    """two eyeballs with lids on the head. side(t) 0 = in front like a person, 1 = at the sides; shut(t) 0..1; look(t) = (yaw,pitch) extra"""
    def __init__(s,K,state,side,shut,look=lambda t:(0,0),r=.036,lid=(.42,.07,.055)):
        w=pbr("eyew",(.93,.90,.86),.10,0,1.); nt=w.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); ang=N(nt,"ShaderNodeMath",operation="DIVIDE",i1=r); L(sx.outputs[2],ang.inputs[0]); rp=N(nt,"ShaderNodeValToRGB"); rp.color_ramp.interpolation="LINEAR"; e=rp.color_ramp.elements; e[0].position=.735; e[0].color=(.92,.88,.84,1); e[1].position=.75; e[1].color=(.05,.02,.01,1); q=e.new(.79); q.color=(.30,.13,.035,1); q=e.new(.90); q.color=(.42,.20,.05,1); L(ang.outputs[0],rp.inputs[0])
        px=N(nt,"ShaderNodeMath",operation="DIVIDE",i1=r*.40); py=N(nt,"ShaderNodeMath",operation="DIVIDE",i1=r*.20); L(sx.outputs[0],px.inputs[0]); L(sx.outputs[1],py.inputs[0]); p2=[N(nt,"ShaderNodeMath",operation="POWER",i1=2.) for _ in range(2)]; ab=[N(nt,"ShaderNodeMath",operation="ABSOLUTE") for _ in range(2)]; L(px.outputs[0],ab[0].inputs[0]); L(py.outputs[0],ab[1].inputs[0]); L(ab[0].outputs[0],p2[0].inputs[0]); L(ab[1].outputs[0],p2[1].inputs[0]); su=N(nt,"ShaderNodeMath",operation="ADD"); L(p2[0].outputs[0],su.inputs[0]); L(p2[1].outputs[0],su.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=.9,i2=1.1,i3=1.,i4=0.); L(su.outputs[0],mr.inputs[0]); fz=N(nt,"ShaderNodeMath",operation="GREATER_THAN",i1=.0); L(sx.outputs[2],fz.inputs[0]); mm=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mr.outputs[0],mm.inputs[0]); L(fz.outputs[0],mm.inputs[1]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); L(mm.outputs[0],mx.inputs[0]); L(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.004,.003,.003,1); L(mx.outputs[2],b.inputs["Base Color"])
        lm=pbr("lid",lid,.4,0,.2); an=np.linspace(0,np.pi,25); ph=np.linspace(0,np.pi,13); V_=np.array([(np.cos(a),np.sin(a)*np.cos(p),np.sin(a)*np.sin(p)) for p in ph for a in an])*r*1.09; i=np.arange(12)[:,None]*25; j=np.arange(24)[None]; F=np.stack([i+j,i+j+1,i+26+j,i+25+j],2).reshape(-1,4)
        for sg in(-1,1):
            ball=ico(f"eye{sg}",r,w,4); up=mesh(f"lu{sg}",V_*(1,1,1),F,lm); lo=mesh(f"ll{sg}",V_*.997,F,lm); [o.modifiers.new("s","SOLIDIFY").__setattr__("thickness",.0025) for o in(up,lo)]
            def base(t,sg=sg):
                M,rt,_=state(t); H=M4((rt@M[B.I("neck_06")]).tolist()); u=side(t); a=u*math.pi/2; F0=V((.005+sg*.044,-1.012,1.842)); F1=V((.005+sg*EYEX,-.932,1.844)); p=F0.lerp(F1,u); p.x+=sg*.030*math.sin(u*math.pi); p.y-=.020*math.sin(u*math.pi); yw,pt=look(t)
                f=V((sg*math.sin(a*.86),-math.cos(a*.86),.30*(1-u)+.05)).normalized(); f=Q((0,0,1),yw)@f; z=f; x=V((0,0,1)).cross(z).normalized(); y=z.cross(x); R3=mathutils.Matrix((x,y,z)).transposed(); return H@M4.Translation(p)@R3.to_4x4()
            K.add(ball,base)
            def lidf(t,sg=sg,top=True): c=shut(t); th=(-R(142)+R(74)*c) if top else (R(138)-R(28)*c); return base(t,sg)@Q((1,0,0),th).to_matrix().to_4x4()
            K.add(up,lambda t,f=lidf:f(t)); K.add(lo,lambda t,f=lidf:f(t,top=False))
def padlock(name="lock",s=1.):
    """body and shackle, centre of the body at the origin, front towards -Y"""
    gold=pbr("brass",(1.,.50,.05),.28,.35,.6); st=pbr("steel2",(.75,.76,.80),.16,1.); dk=pbr("hole",(.01,.01,.01),.6); b=box(name,.105*s,.042*s,.085*s,gold,bev=.010*s); pts=[(-.034*s,0,.0)]+[(-.034*s*math.cos(a),0,.075*s+.034*s*math.sin(a)) for a in np.linspace(0,math.pi,17)]+[(.034*s,0,.0)]; sh=tube(pts,.0085*s,st,name+"s"); k=tube([(0,-.0216*s,.008*s),(0,-.0225*s,.008*s)],.010*s,dk,name+"k"); k2=box(name+"k2",.007*s,.002*s,.026*s,dk,bev=.0005); return b,sh,k,k2
def hammer(name="hammer",s=1.):
    """head axis Z (face down at z=0), handle towards +X"""
    st=pbr("hsteel",(.30,.31,.34),.28,1.); ed=pbr("hface",(.72,.73,.76),.18,1.); wd=pbr("hwood",(.62,.34,.13),.45,0,.3); L=[tube([(0,0,.004*s),(0,0,.030*s)],.052*s,ed,name+"f",6),tube([(0,0,.028*s),(0,0,.165*s)],.044*s,st,name+"h",6),tube([(0,0,.163*s),(0,0,.190*s)],.052*s,ed,name+"t",6),tube([(-.06*s,0,.097*s),(.2*s,0,.097*s),(.62*s,0,.097*s)],.0165*s,wd,name+"w",6,radii=[.9,1.,1.25])]; return L
def sprite_mat(name,c,strength=1.,emit=True):
    """soft round puff; object property 'a' = opacity"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; tc=N(nt,"ShaderNodeTexCoord"); g=N(nt,"ShaderNodeVectorMath",operation="LENGTH"); L(tc.outputs["Object"],g.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i1=0.,i2=1.,i3=1.,i4=0.); mr.interpolation_type="SMOOTHERSTEP"; L(g.outputs["Value"],mr.inputs[0]); a=N(nt,"ShaderNodeAttribute",attribute_name="a",attribute_type="OBJECT"); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mr.outputs[0],mu.inputs[0]); L(a.outputs["Fac"],mu.inputs[1]); no=N(nt,"ShaderNodeTexNoise",i2=2.2,i3=4.); oi=N(nt,"ShaderNodeObjectInfo"); ad=N(nt,"ShaderNodeVectorMath",operation="ADD"); L(tc.outputs["Object"],ad.inputs[0]); L(oi.outputs["Random"],ad.inputs[1]); L(ad.outputs[0],no.inputs[0]); n2=N(nt,"ShaderNodeMapRange",i1=.3,i2=.7,i3=.35,i4=1.); L(no.outputs[0],n2.inputs[0]); m3=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mu.outputs[0],m3.inputs[0]); L(n2.outputs[0],m3.inputs[1]); tr=N(nt,"ShaderNodeBsdfTransparent"); d=N(nt,"ShaderNodeEmission",i1=strength) if emit else N(nt,"ShaderNodeBsdfTranslucent"); d.inputs[0].default_value=(*c,1); mx=N(nt,"ShaderNodeMixShader"); L(m3.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(d.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs[0]); return m
def disc(name,mat,n=24):
    a=np.linspace(0,2*np.pi,n,endpoint=False); me=bpy.data.meshes.new(name); me.from_pydata([(math.cos(x),math.sin(x),0) for x in a],[],[list(range(n))]); return link(name,me,mat)
def bend(lp,name,ang,axis=(1.,0,0)):
    """turn one rig bone about a world axis (rest directions) in local space"""
    q,p=lp; i=B.I(name); Rr=B.REST[i][:3,:3]; ax=np.array(axis); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); W=np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*K@K; Lq=B._quat(Rr.T@W@Rr); a,b=q[i],Lq; w=np.array([a[0]*b[0]-a[1:]@b[1:],*(a[0]*b[1:]+b[0]*a[1:]+np.cross(a[1:],b[1:]))]); q=q.copy(); q[i]=w/np.linalg.norm(w); return q,p
