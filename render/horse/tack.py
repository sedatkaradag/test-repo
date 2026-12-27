"""War tack of the horse, laid on the real body surface in the rest pose and carried by its rig: blanket, saddle, girth, breast collar with tassels, crupper, bridle, reins"""
from kit import *; import bones as B,body; from body import Attached
from mathutils.bvhtree import BVHTree
_t=None
def tree():
    """body surface without mane and tail strands"""
    global _t
    if _t is None:
        tl=np.array([n.startswith("tail") for n in B.NAMES]); w=(body.WT*tl[body.TOP]).sum(1); ok=w<.3; f=body.FF[ok[body.FF].all(1)]; _t=BVHTree.FromPolygons([tuple(v) for v in body.U],[tuple(int(i) for i in q) for q in f],epsilon=0.)
    return _t
def ring(y,a,zc=1.15,R0=.75):
    """body surface at length y in direction a (0 = up, + = left)"""
    d=V((math.sin(a),0,math.cos(a))); h=tree().ray_cast(V((.005,y,zc))+d*R0,-d); 
    if h[0] is None: return V((.005,y,zc))+d*.25,d
    return h[0],h[1]
def sm2(A,n=3):
    for _ in range(n): B_=A.copy(); B_[1:-1]=.5*A[1:-1]+.25*(A[:-2]+A[2:]); A=B_.copy(); A[:,1:-1]=.5*B_[:,1:-1]+.25*(B_[:,:-2]+B_[:,2:])
    return A
def sheet(ys,an,off,zc=1.15,smooth=4):
    """grid (len(ys),len(an)) of points on the body plus off(y,a) metres outwards"""
    P=np.array([[ring(y,a,zc)[0] for a in an] for y in ys]); P=sm2(P,smooth); c=np.array([[(.005,y,zc) for a in an] for y in ys]); D=P-c; D/=np.linalg.norm(D,axis=2,keepdims=True); O=np.array([[off(y,a) for a in an] for y in ys]); return P+D*O[...,None]
def solid(P,Q):
    """closed shell between two grids of the same shape -> verts, faces"""
    n,m=P.shape[:2]; i=np.arange(n-1)[:,None]*m; j=np.arange(m-1)[None]; q=np.stack([i+j,i+j+1,i+m+j+1,i+m+j],2).reshape(-1,4); N=n*m; F=[q,q[:,::-1]+N]; e=np.r_[np.arange(m),(np.arange(1,n)*m+m-1),(np.arange(m-2,-1,-1)+(n-1)*m),(np.arange(n-2,0,-1)*m)]; e2=np.roll(e,-1); F.append(np.stack([e2,e,e+N,e2+N],1)); return np.r_[P.reshape(-1,3),Q.reshape(-1,3)],np.concatenate(F)
def strap(pts,w,off=.010,th=.007,n=60,close=False,up=None):
    """flat belt along points pulled onto the body surface"""
    C=B.curve(pts+([pts[0]] if close else []),n); P=[];N_=[]
    for p in C: h=tree().find_nearest(V(p)); P.append(np.array(h[0])); N_.append(np.array(h[1]))
    P,N_=np.array(P),np.array(N_)
    for _ in range(6): P[1:-1]=.5*P[1:-1]+.25*(P[:-2]+P[2:]); N_[1:-1]=.5*N_[1:-1]+.25*(N_[:-2]+N_[2:])
    N_/=np.linalg.norm(N_,axis=1,keepdims=True); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,N_); S/=np.linalg.norm(S,axis=1,keepdims=True); k=np.linspace(-1,1,5); G=P[:,None]+S[:,None]*(k[None,:,None]*w/2)+N_[:,None]*off; return solid(G+N_[:,None]*(th*(1-.55*k**4))[None,:,None],G-N_[:,None]*off*.8),P,N_
def cloth(name,c1,c2,border=.06):
    """woven cloth: attribute 'bd' (distance to the edge, metres) draws a gold border and a small pattern"""
    m=pbr(name,c1,.72); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value=.35; a=N(nt,"ShaderNodeAttribute",attribute_name="bd"); r=N(nt,"ShaderNodeValToRGB"); r.color_ramp.interpolation="CONSTANT"; e=r.color_ramp.elements; e[0].position=0; e[0].color=(*c2,1); e[1].position=.16; e[1].color=(*c1,1); q=e.new(.36); q.color=(*c2,1); q=e.new(.52); q.color=(*c1,1); d=N(nt,"ShaderNodeMath",operation="DIVIDE",i1=border*2); L(a.outputs["Fac"],d.inputs[0]); L(d.outputs[0],r.inputs[0]); rs=N(nt,"ShaderNodeAttribute",attribute_name="rest"); w=N(nt,"ShaderNodeTexNoise",i2=240.,i3=2.); L(rs.outputs["Vector"],w.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i1=.3,i2=.7,i3=.72,i4=1.15); L(w.outputs[0],mr.inputs[0]); mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); L(r.outputs[0],mu.inputs[6]); L(mr.outputs[0],mu.inputs[7]); L(mu.outputs[2],b.inputs["Base Color"]); bp=N(nt,"ShaderNodeBump",i0=.4,i1=.002); L(w.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
def leather(name="leather",c=(.14,.052,.022)):
    m=pbr(name,c,.42,0,.25); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; rs=N(nt,"ShaderNodeAttribute",attribute_name="rest"); w=N(nt,"ShaderNodeTexNoise",i2=38.,i3=5.); L(rs.outputs["Vector"],w.inputs[0]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.35; e[0].color=(*[x*.72 for x in c],1); e[1].position=.68; e[1].color=(*[min(1,x*1.3) for x in c],1); L(w.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"]); bp=N(nt,"ShaderNodeBump",i0=.25,i1=.002); L(w.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
BL=(-.13,.47); SD=(-.045,.385)
def parts_():
    """name -> (verts, faces, border distance or None, material key)"""
    O={}
    # blanket: over the back, deeper behind, rounded corners
    ys=np.linspace(*BL,44); an=np.radians(np.linspace(-118,118,96)); off=lambda y,a:.013+.004*math.sin(a*9)*min(1,abs(a)); P=sheet(ys,an,off); Q=sheet(ys,an,lambda y,a:.004); low=np.abs(an)/an.max()
    fl=np.maximum(0,np.abs(an)-math.radians(88)); P[...,0]+=np.sign(an)*fl*.16; Q[...,0]+=np.sign(an)*fl*.16
    v,f=solid(P,Q); dy=np.minimum(ys-ys[0],ys[-1]-ys)[:,None]; arc=np.cumsum(np.r_[0,np.linalg.norm(np.diff(P[20],axis=0),axis=1)]); da=np.minimum(arc,arc[-1]-arc)[None]; bd=np.minimum(dy*np.ones_like(da),da*np.ones_like(dy)); O["blanket"]=(v,f,np.tile(bd.ravel(),2),"cloth")
    # saddle: low seat, high pommel and cantle
    ys=np.linspace(*SD,40); an=np.radians(np.linspace(-58,58,48)); u=lambda y:(y-SD[0])/(SD[1]-SD[0])
    def so(y,a): t=u(y); pm=.115*math.exp(-((t-.05)/.10)**2); ct=.135*math.exp(-((t-.95)/.11)**2); k=max(0,math.cos(a*1.45))**.8; e=min(1,(1-abs(a)/math.radians(58))*6); return .020+(.022+(pm+ct)*max(0,math.cos(a*2.1))**.7*k+.030*k)*e
    P=sheet(ys,an,so,smooth=6); Q=sheet(ys,an,lambda y,a:.012,smooth=6); O["saddle"]=(*solid(P,Q),None,"leather")
    # flaps under the rider's legs, girth
    for sg in(-1,1):
        ys=np.linspace(.03,.27,18); an=np.radians(np.linspace(52,104,24))*sg; P=sheet(ys,an,lambda y,a:.026); Q=sheet(ys,an,lambda y,a:.017); O[f"flap{sg}"]=(*solid(P,Q),None,"leather")
    ys=np.linspace(.035,.105,5); an=np.radians(np.linspace(88,272,70)); O["girth"]=(*solid(sheet(ys,an,lambda y,a:.012,zc=1.12),sheet(ys,an,lambda y,a:.004,zc=1.12)),None,"dark")
    col=[(.255,-.02,1.22),(.25,-.18,1.18),(.235,-.38,1.13),(.20,-.58,1.10),(.10,-.70,1.09),(.005,-.735,1.09),(-.09,-.70,1.09),(-.19,-.58,1.10),(-.225,-.38,1.13),(-.24,-.18,1.18),(-.245,-.02,1.22)]; (v,f),CP,CN=strap(col,.050,.012,.008,110); O["collar"]=(v,f,None,"red"); O["_collar"]=(CP,CN)
    cr=[(.12,.44,1.42),(.10,.58,1.44),(.05,.69,1.43),(.005,.735,1.40),(-.04,.69,1.43),(-.09,.58,1.44),(-.11,.44,1.42)]; O["crupper"]=(*strap(cr,.030,.008,.006,60)[0],None,"red")
    # bridle
    nb=[(.075,-1.045,1.665),(.035,-1.09,1.715),(.005,-1.10,1.725),(-.025,-1.09,1.715),(-.065,-1.045,1.665),(-.055,-.995,1.600),(.005,-.98,1.575),(.065,-.995,1.600)]; O["nose"]=(*strap(nb,.022,.006,.005,80,True)[0],None,"red")
    bb=[(.095,-.815,1.90),(.060,-.90,1.935),(.005,-.925,1.945),(-.050,-.90,1.935),(-.085,-.815,1.90)]; O["brow"]=(*strap(bb,.022,.007,.005,40)[0],None,"red")
    for sg in(-1,1):
        x=lambda a:.005+sg*a
        O[f"cheek{sg}"]=(*strap([(x(.045),-.775,1.985),(x(.092),-.815,1.90),(x(.110),-.89,1.79),(x(.090),-.98,1.70),(x(.068),-1.060,1.622)],.020,.006,.005,50)[0],None,"red"); O[f"throat{sg}"]=(*strap([(x(.090),-.815,1.90),(x(.100),-.80,1.80),(x(.060),-.80,1.715),(x(.0),-.80,1.69)],.016,.005,.004,40)[0],None,"red")
    O["poll"]=(*strap([(.05,-.775,1.985),(.005,-.765,2.0),(-.04,-.775,1.985)],.022,.012,.005,20)[0],None,"red"); return O
def geo():
    import pickle; fp=B.W+"tack.pkl"
    if not os.path.exists(fp): pickle.dump(parts_(),open(fp,"wb"))
    return pickle.load(open(fp,"rb"))
BIT={sg:np.array([.005+sg*.074,-1.068,1.612]) for sg in(-1,1)}
class Tack:
    """on(t) 0..1.2: the tack appears along the body with a glowing edge (from the head to the tail); None = always there"""
    def __init__(s,K,state,on=None,cl=((.19,.008,.012),(.74,.44,.10)),red=(.20,.008,.010)):
        M=dict(cloth=cloth("blanket",*cl),leather=leather(),dark=leather("girth",(.07,.035,.02)),red=leather("redleather",red),gold=pbr("gold",(.95,.62,.16),.25,1.),tas=pbr("tassel",(.40,.012,.016),.8)); s.o=[]; G=geo(); s.on=on
        for k,x in G.items():
            if k[0]=="_": continue
            v,f,bd,mk=x; o=mesh(k,v,f,M[mk]); s.at(o,v,bd); s.o.append(Attached(o,state,v))
        CP,CN=G["_collar"]; L=[]; import people; n=len(CP); GL=[]
        for i in np.linspace(8,n-9,11).astype(int):
            p,q=CP[i]+CN[i]*.022,CN[i]; L.append(people.ball(p,.0135,n=12)); a=p+np.array([0,0,-.022]); L.append(people.capsule(a,a+np.array([0,0,-.020])+q*.004,.0095,.0095,10,4)); GL+=[0,0]; L.append(people.capsule(a+np.array([0,0,-.026]),a+np.array([0,0,-.095])+q*.012,.010,.019,12,4)); GL.append(1)
        for w,mk in((0,"gold"),(1,"tas")): v,f=people.join([l for l,g in zip(L,GL) if g==w]); o=mesh("tas"+mk,v,f,M[mk]); s.at(o,v,None); s.o.append(Attached(o,state,v))
        for sg in(-1,1): v,f=people.join([people.ball(BIT[sg]+np.array([sg*.010,0,0]),.017,(.45,1,1),14)]); o=mesh("bit",v,f,M["gold"]); s.at(o,v,None); s.o.append(Attached(o,state,v))
        if on:
            for m in M.values(): sweep(m)
            for a in s.o: a.o["on"]=0.; K.val(a.o,'["on"]',on)
    def at(s,o,v,bd):
        a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",v.astype(np.float32).ravel()); a=o.data.attributes.new("front","FLOAT","POINT"); a.data.foreach_set("value",((v[:,1]+1.2)/2.4).astype(np.float32))
        if bd is not None: a=o.data.attributes.new("bd","FLOAT","POINT"); a.data.foreach_set("value",bd.astype(np.float32))
    def frame(s,f): [a.frame(f) for a in s.o]
def sweep(m,attr="front",glow=(1,.55,.15),k=7.):
    """material appears where object property 'on' has passed the attribute, with a bright edge"""
    nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; a=N(nt,"ShaderNodeAttribute",attribute_name=attr); o=N(nt,"ShaderNodeAttribute",attribute_name="on",attribute_type="OBJECT"); d=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(o.outputs["Fac"],d.inputs[0]); L(a.outputs["Fac"],d.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=-.003,i2=.003); L(d.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs["Alpha"]); e=N(nt,"ShaderNodeMapRange",i1=0.,i2=.07,i3=k,i4=0.); L(d.outputs[0],e.inputs[0]); b.inputs["Emission Color"].default_value=(*glow,1); L(e.outputs[0],b.inputs["Emission Strength"])
