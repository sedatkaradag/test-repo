"""The horseman: a T-pose figure (rider.npz) bent into the saddle by two-bone IK, cloak in the wind, lance with a plain pennant, reins, round shield.
Mounted = horse + tack + rider in the horse's own space; copies of it share the moving meshes."""
from kit import *; import bones as B,body,tack,horse; from horse import *
from body import Attached
def nz(v): return v/(np.linalg.norm(v)+1e-9)
def frame(a,b,side): z=nz(b-a); x=nz(side-z*(side@z)); return np.stack([x,np.cross(z,x),z],1)
def ik(a,c,l1,l2,pole):
    """middle joint between a and c; pole = direction the joint points to"""
    d=c-a; D=min(np.linalg.norm(d),(l1+l2)*.999); u=nz(d); x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(1e-6,l1*l1-x*x)); p=nz(pole-u*(pole@u)); return a+u*x+p*h,a+u*D
X=np.array([1.,0,0])
class Figure:
    """rest joints of a T-pose man, 1.76 m, facing -Y, feet on z=0"""
    def __init__(s,fp="rider.npz"):
        d=np.load(B.W+fp,allow_pickle=True); s.v,s.f,s.uv,s.tex=d["v"].astype(float),d["f"],d["uv"],str(d["tex"]); J=s.J={k:np.array(x,float) for k,x in d["joints"].item().items()}; S=s.S=[("hip","spine"),("spine","chest"),("chest","neck"),("neck","head")]+[(a+q,b+q) for q in "LR" for a,b in(("sh","el"),("el","wr"),("wr","ha"),("th","kn"),("kn","an"),("an","to"))]
        rad=dict(hip=.14,spine=.13,chest=.15,neck=.09,sh=.055,el=.045,wr=.04,th=.085,kn=.06,an=.05); D=[]
        for a,b in S:
            p,q=J[a],J[b]; e=q-p; u=np.clip((s.v-p)@e/(e@e),0,1); r=rad[a.rstrip("LR") if a not in("neck",) else a]; D.append(np.maximum(.006,np.linalg.norm(s.v-p-u[:,None]*e,axis=1)-r*.75))
        D=np.array(D).T; sd=s.v[:,0]
        for i,(a,b) in enumerate(S):
            if a[-1]=="L" and a[:2] in("th","kn","an"): D[sd<-.005,i]+=.5
            if a[-1]=="R" and a[:2] in("th","kn","an"): D[sd>.005,i]+=.5
        W=1/D**4; W/=W.sum(1,keepdims=True); T=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,T,1); w[w<.03]=0; w/=w.sum(1,keepdims=True)
        # smooth the weights over the surface
        from scipy.sparse import coo_matrix,diags; n=len(s.v); e=np.r_[s.f[:,[0,1]],s.f[:,[1,2]],s.f[:,[2,0]]]; key=np.unique(np.round(s.v,5),axis=0,return_inverse=True)[1].ravel(); m=key.max()+1; e=key[e]; A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(m,m)).tocsr(); A.data[:]=1; P=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A; F=np.zeros((m,len(S))); F[key]=np.take_along_axis(np.zeros((n,len(S))),T,1).sum(1,keepdims=True)*0+np.array([np.bincount(t,x,len(S)) for t,x in zip(T,w)])
        for _ in range(5): F=.45*F+.55*(P@F)
        W=F[key]; s.T=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,s.T,1); s.w=w/w.sum(1,keepdims=True); s.H=np.c_[s.v,np.ones(n)]; s.I=[np.linalg.inv(s.M(J[a],J[b],s.side(a,X))) for a,b in S]
    def side(s,a,rt):
        """arms use the vertical as side vector, everything else the body's right-left axis"""
        return np.array([0,0,1.]) if a[:2] in("sh","el","wr") else rt
    def M(s,a,b,sd): m=np.eye(4); m[:3,:3]=frame(a,b,sd); m[:3,3]=a; return m
    def skin(s,G): v=np.zeros((len(s.H),3)); [v.__iadd__(s.w[:,k:k+1]*np.einsum("vij,vj->vi",G[s.T[:,k]][:,:3],s.H)) for k in range(4)]; return v
L_=lambda J,a,b:float(np.linalg.norm(J[a]-J[b]))
class Rider:
    """pose in horse space. act: 'gallop' (lance upright), 'charge' (lance level, leaning in), 'still'"""
    def __init__(s,fig,rig,act=lambda t:0.,lean=lambda t:.32,lance=True,head=lambda t:0.):
        s.F,s.rig,s.act,s.lean,s.hd=fig,rig,act,lean,head; s._c={}
    def seat(s,t):
        """saddle matrix, smoothed in time: the rider swallows part of the bounce"""
        G=0; W=0
        for k in range(-2,3): w=(1,2,3,2,1)[k+2]; M,r,_=s.rig(t+k*.035); G=G+w*(r@(.5*M[B.I("spine_03")]+.5*M[B.I("spine_04")])); W+=w
        G=G/W; U_,_,Vt=np.linalg.svd(G[:3,:3]); G[:3,:3]=U_@Vt; return G
    def pose(s,t):
        if t in s._c: return s._c[t]
        J0=s.F.J; Se=s.seat(t); M,r,_=s.rig(t); A=(r@(.5*M[B.I("spine_03")]+.5*M[B.I("spine_04")])); at=lambda p:Se[:3,:3]@np.array(p,float)+Se[:3,3]; hs=lambda p:(A@np.r_[p,1.])[:3]; c=s.act(t); ln=s.lean(t)+.10*c; J={}
        hip=at((.005,.165,1.575)); fw=Se[:3,:3]@np.array([0,-1.,0]); up=Se[:3,:3]@np.array([0,0,1.]); rt=Se[:3,:3]@X; J["hip"]=hip; tw=.18*c; d=lambda a:up*math.cos(a)+fw*math.sin(a)
        J["spine"]=hip+d(ln*.55)*L_(J0,"hip","spine"); J["chest"]=J["spine"]+d(ln*.95)*L_(J0,"spine","chest"); J["neck"]=J["chest"]+d(ln*1.05)*L_(J0,"chest","neck"); hu=nz(d(ln*.35+.06)+rt*s.hd(t)*.0); J["head"]=J["neck"]+hu*L_(J0,"neck","head")
        ct=(J["chest"]+J["neck"])/2; ax=nz(J["neck"]-J["chest"]); fr=nz(np.cross(rt,ax)); fr=fr*np.sign(fr@fw); rc=nz(rt*math.cos(tw)+fr*math.sin(tw))
        for q,sg in(("L",1),("R",-1)):
            o=J0["sh"+q]-J0["neck"]; J["sh"+q]=J["neck"]+rc*o[0]+ax*(o[2])+fr*(-o[1])
            th=hip+rt*(J0["th"+q][0]-J0["hip"][0])*1.15+up*(J0["th"+q][2]-J0["hip"][2]); J["th"+q]=th; foot=hs((.005+sg*.345,.075,.80)); J["kn"+q],J["an"+q]=ik(th,foot,L_(J0,"th"+q,"kn"+q),L_(J0,"kn"+q,"an"+q),fw*1.0+rt*sg*.55+up*.25); J["to"+q]=J["an"+q]+nz(fw*1.0+rt*sg*.22-up*.10)*L_(J0,"an"+q,"to"+q)
        hl=(r@M[B.I("neck_01")]@np.array([.075,-.36,1.60,1.]))[:3]; J["elL"],J["wrL"]=ik(J["shL"],hl,L_(J0,"shL","elL"),L_(J0,"elL","wrL"),-up*1.+rt*.45-fw*.35); J["haL"]=J["wrL"]+nz(fw*.8-up*.35-rt*.1)*L_(J0,"wrL","haL")
        g0=J["shR"]+fw*.20-rt*.26-up*.26; g1=J["shR"]+fw*.10-rt*.17-up*.34; gr=g0*(1-c)+g1*c; J["elR"],J["wrR"]=ik(J["shR"],gr,L_(J0,"shR","elR"),L_(J0,"elR","wrR"),-up*.9-rt*.5-fw*.6*(1+c)); ld=nz((up*1.0+fw*.10-rt*.05)*(1-c)+(fw*1.0+up*.075+rt*.03)*c); J["haR"]=J["wrR"]+nz(fw*.6*(1-c)+rt*.5+up*.15+fw*.4*c)*L_(J0,"wrR","haR")
        s._c[t]=(J,dict(rt=rt,up=up,fw=fw,rc=rc,fr=fr,ax=ax,ld=ld,grip=(J["wrR"]*.4+J["haR"]*.6)))
        if len(s._c)>40: s._c.pop(next(iter(s._c)))
        return s._c[t]
    def mats(s,t):
        J,e=s.pose(t); G=[]
        for (a,b),I in zip(s.F.S,s.F.I):
            k=a[:2]; q=a[-1]
            if k=="sh" or k=="el" or k=="wr": z=nz(J[b]-J[a]); ref=nz(J["wr"+q]-J["sh"+q]); sd=nz(np.cross(np.cross(z,(e["fr"]*.6-e["ax"]*.4)*1.)+1e-6,z)); sd=e["ax"]*.75+e["fr"]*.65 if q=="R" else e["ax"]*.75+e["fr"]*.65
            elif a in("hip","spine"): sd=e["rt"]
            elif a in("chest","neck"): sd=e["rc"]
            else: sd=e["rt"]
            G.append(s.F.M(J[a],J[b],sd)@I)
        return np.array(G)
    def v(s,t): return s.F.skin(s.mats(t))
def cloak_grid(R,t,wind=1.,Ln=1.25,n=30,m=26,seed=0.):
    """cloth from the shoulders, streaming back in the wind"""
    J,e=R.pose(t); a=np.linspace(-1,1,m); up,fw,rt=e["up"],e["fw"],e["rc"]; nk=J["neck"]; sL,sR=J["shL"],J["shR"]; bk=-e["fr"]; top=nk[None]+(np.where(a[:,None]>0,(sL-nk)[None],(sR-nk)[None])*np.abs(a)[:,None]*1.02)+e["ax"][None]*(.050*(1-np.abs(a)**2))[:,None]+bk[None]*(.085-.05*np.abs(a)**2)[:,None]
    P=np.zeros((n,m,3)); P[0]=top; w3=np.array([0,1.,0]); z3=np.array([0,0,1.]); ds=Ln/(n-1)
    for i in range(1,n):
        s=i/(n-1); th=math.radians(78*(1-wind)+wind*(66*math.exp(-s*3.4)+13+9*math.sin(2*math.pi*(.55*t*1.7+seed)-s*2.2)*s)); d=w3*math.cos(th)-z3*math.sin(th); nrm=w3*math.sin(th)+z3*math.cos(th); sp=.30*(.35+s)
        wv=(.052*s**.7*math.sin(2*math.pi*(1.35*s-2.7*t+seed))+0); lat=wv*np.cos(a*1.3+seed)+.030*(.3+s)*np.sin(a*8.5+2.4*s-5.*t+seed*7)+.022*s*np.sin(a*4.2-9.*t+6*s+seed); P[i]=P[i-1]+(d*ds)[None]+rt[None]*(a*sp*ds*1.35)[:,None]; P[i]+=nrm[None]*(lat*ds*(2.6+3.2*s)*1.9)[:,None]
    return P
def thick(P,h=.006):
    du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N_=np.cross(du,dv); N_/=np.linalg.norm(N_,axis=2,keepdims=True)+1e-9; return P+N_*h/2,P-N_*h/2
class Cloth:
    def __init__(s,name,fn,n,m,mat,bd=True):
        s.fn=fn; A=np.zeros((n,m,3)); A[...,0]=np.arange(m); A[...,1]=np.arange(n)[:,None]; v,f=tack.solid(A,A-np.array([0,0,1.])); s.o=mesh(name,v,f,mat); y=np.minimum(np.arange(n),n-1-np.arange(n))[:,None]*np.ones((1,m)); y[:n//2]=9; x=np.minimum(np.arange(m),m-1-np.arange(m))[None]*np.ones((n,1)); a=s.o.data.attributes.new("bd","FLOAT","POINT"); a.data.foreach_set("value",np.tile((np.minimum(y*.043,x*.035)).ravel(),2).astype(np.float32)); a=s.o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",(v*np.array([.035,.043,.0])).astype(np.float32).ravel()); s.m=Moving(s.o,lambda t:np.concatenate([q.reshape(-1,3) for q in thick(s.fn(t))]))
    def frame(s,f): s.m.frame(f)
class Rigid:
    """straight or curved tube between moving points"""
    def __init__(s,name,fn,n,r,mat,k=10):
        s.fn,s.r,s.k,s.n=fn,np.broadcast_to(r,(n,)),k,n; i=np.arange(n-1)[:,None]*k; j=np.arange(k)[None]; s.o=mesh(name,np.zeros((n*k,3)),np.stack([i+j,i+(j+1)%k,i+k+(j+1)%k,i+k+j],2).reshape(-1,4),mat); a=s.o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",np.c_[np.tile(np.arange(k),n)*.01,np.zeros(n*k),np.repeat(np.arange(n),k)*.05].astype(np.float32).ravel()); s.m=Moving(s.o,s.v)
    def v(s,t):
        C=s.fn(t); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; x=np.cross(T,[.31,.2,.93]); x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9; y=np.cross(T,x); a=np.linspace(0,2*np.pi,s.k,endpoint=False); return (C[:,None]+(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None])*s.r[:,None,None]).reshape(-1,3)
    def frame(s,f): s.m.frame(f)
def fig_mat(F,name="riderskin",tint=(1,1,1),dark=False):
    m=pbr(name,(.5,.5,.5),.62); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; t=N(nt,"ShaderNodeTexImage"); t.image=bpy.data.images.load(B.W+F.tex,check_existing=True); g=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); g.inputs[7].default_value=(*tint,1); L(t.outputs[0],g.inputs[6]); L(g.outputs[2],b.inputs["Base Color"]); bp=N(nt,"ShaderNodeBump",i0=.35,i1=.004); L(t.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
_F={}
def figure(fp=None):
    fp=fp or ("rider.npz" if os.path.exists(B.W+"rider.npz") else "rider0.npz")
    if fp not in _F: _F[fp]=Figure(fp)
    return _F[fp]
class Mounted:
    """horse, tack and rider in local space (the horse stands at the origin); way = one path or a list of paths"""
    def __init__(s,K,phase,way,coat=1.,cloak=((.012,.075,.035),(.70,.43,.10)),tint=(1,1,1),act=lambda t:0.,lean=lambda t:.32,wind=1.,seed=0.,clip="run",lance=True,shield=True,tk={},rider=True,lod=False,posef=None,on=None,ron=None,pen=(.80,.76,.66)):
        zoff(clip,0)
        def rig(t): ph=phase(t); M=B.deform(B.world(B.local(clip,ph) if posef is None else posef(t))); r=np.eye(4); r[2,3]=zoff(clip,ph); return M,r,.08
        s.rig=rig; s.L=[]; s.b=(body.Lod if lod else body.Body)(rig,body.coat_mat(f"coat{seed}",gain=coat),name=f"mh{seed}"); s.L.append(s.b); s.t=tack.Tack(K,rig,on,**tk); s.L+=s.t.o
        if rider:
            F=figure(); s.R=R=Rider(F,rig,act,lean); rm=fig_mat(F,f"rs{seed}",tint); o=mesh("rider",F.v,F.f,rm); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",F.uv.astype(np.float32).ravel()); mv=Moving(o,R.v); mv.o=o; s.L.append(mv); cm=tack.cloth(f"cloak{seed}",*cloak); s.L.append(Cloth("cloak",lambda t:cloak_grid(R,t,wind,seed=seed),30,26,cm)); wd=pbr(f"ash{seed}",(.34,.19,.08),.5); st=pbr(f"iron{seed}",(.55,.56,.60),.25,1.); lt=tack.leather(f"rein{seed}",(.12,.02,.015))
            if lance:
                def pole(t,a=-.95,b=1.75,n=14): J,e=R.pose(t); q=np.linspace(a,b,n)[:,None]; fx=.012*np.sin(q*1.2+t*19)*(q>0); return e["grip"]+e["ld"]*q+e["up"]*fx
                s.L.append(Rigid("lance",pole,14,.0135,wd)); s.L.append(Rigid("tip",lambda t:pole(t,1.74,2.02,9),9,np.array([.016,.018,.012,.030,.034,.028,.020,.010,.001]),st))
                def flag(t):
                    J,e=R.pose(t); n,m=9,16; c=act(t); a0=e["grip"]+e["ld"]*1.66; q=np.linspace(0,1,m)[None,:,None]; h=np.linspace(0,1,n)[:,None,None]; bk=np.array([0,1.,0]); sg=np.array([1.,0,0]); wv=(.055*np.sin(2*np.pi*(1.5*q-3.4*t)+h*1.2+seed)*q**.8); P=a0-e["ld"]*(.02+.27*h*(1-.72*q))-e["ld"]*.10*q+bk*(.60*q)+sg*wv+e["up"]*(.03*np.sin(2*np.pi*(1.1*q-2.6*t)+seed)-.06*q)*q; return P
                fm=tack.cloth(f"pen{seed}",pen,cloak[0]); s.L.append(Cloth("pennant",flag,9,16,fm))
            def rein(sg):
                def f(t): M,r,_=rig(t); a=(r@M[B.I("neck_06")]@np.r_[tack.BIT[sg],1.])[:3]; J,e=R.pose(t); b=J["haL"]+np.array([.012*sg,0,0]); mid=(r@M[B.I("neck2")]@np.array([.005+sg*.125,-.70,1.70,1.]))[:3]; u=np.linspace(0,1,22)[:,None]; P=(1-u)**2*a+2*u*(1-u)*mid+u*u*b; P[:,2]-=(.055*np.sin(np.pi*u[:,0])*(1+.35*math.sin(t*21+sg))); return P
                return f
            for sg in(-1,1): s.L.append(Rigid("rein",rein(sg),22,.0065,lt,8))
            for sg,q in((1,"L"),(-1,"R")):
                s.L.append(Rigid("stir",lambda t,sg=sg,q=q:(lambda A,J:np.linspace((A@np.array([.005+sg*.255,.13,1.30,1.]))[:3],J["an"+q]+np.array([sg*.02,0,.02]),6))((lambda x:x[1]@x[0][B.I("spine_03")])(rig(t)),R.pose(t)[0]),6,.010,lt,8))
            if shield:
                a=np.linspace(0,2*np.pi,40,endpoint=False); rr=np.array([0,.08,.16,.23,.27,.285,.285,.26]); hh=np.array([.075,.070,.052,.028,.012,.004,-.010,-.012]); sv=np.array([(r_*math.cos(x),r_*math.sin(x),h_) for r_,h_ in zip(rr,hh) for x in a]); i=np.arange(7)[:,None]*40; j=np.arange(40)[None]; sf=np.stack([i+j,i+(j+1)%40,i+40+(j+1)%40,i+40+j],2).reshape(-1,4); sm=pbr(f"shield{seed}",(.20,.07,.03),.45,0,.2); o=mesh("shield",sv,sf,sm); a_=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a_.data.foreach_set("vector",sv.astype(np.float32).ravel()); o.data.materials.append(pbr(f"boss{seed}",(.80,.52,.16),.28,1.)); mi=np.zeros(len(sf),np.int32); mi[:80]=1; mi[160:280]=1; o.data.polygons.foreach_set("material_index",mi)
                def shv(t): J,e=R.pose(t); z=nz(e["rc"]*.92+e["fw"]*.30+e["up"]*.10); x=nz(e["fw"]-z*(e["fw"]@z)); y=np.cross(z,x); c=J["elL"]*.45+J["wrL"]*.55+z*.075; return c+sv@np.stack([x,y,z])
                mv=Moving(o,shv); mv.o=o; s.L.append(mv)
            if ron:
                for q in s.L[1+len(s.t.o):]:
                    n=len(q.o.data.vertices); r=q.o.name.split(".")[0]; h=F.v[:,2]/1.8 if r=="rider" else np.tile(np.repeat(np.linspace(.62,1.05,30),26),2) if r=="cloak" else np.full(n,dict(lance=.55,tip=.95,pennant=.95,rein=.35,stir=.2,shield=.6).get(r,.5)); a=q.o.data.attributes.new("sw","FLOAT","POINT"); a.data.foreach_set("value",np.asarray(h,np.float32)); q.o["on"]=0.; K.val(q.o,'["on"]',ron)
                    for m in q.o.data.materials: tack.sweep(m,"sw",k=9.)
        ways=way if isinstance(way,(list,tuple)) else [way]; s.K=K          # way(t) -> x,y,z,yaw[,pitch[,scale]]; several ways = several horsemen with the same gait
        for q in s.L:
            for k,w in enumerate(ways):
                o=q.o
                if k: o=q.o.copy(); o.animation_data_clear(); bpy.context.scene.collection.objects.link(o)
                def tr(t,w=w): x=tuple(w(t))+(0.,1.)[max(0,len(w(t))-4):]; return M4.Translation(x[:3])@Q((0,0,1),x[3]).to_matrix().to_4x4()@Q((1,0,0),x[4]).to_matrix().to_4x4()@M4.Scale(x[5],4)
                K.add(o,tr)
    def frame(s,f): [q.frame(f) for q in s.L]
