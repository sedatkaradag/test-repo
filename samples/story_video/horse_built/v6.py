"""100:6  A man bends over his gold; his loyal horse waits beside him; the camera rises over a valley full of blessings he does not look at. local 0 - 7.68 s"""
from kit import *; import field,land,rider,parts,people; import bones as B; from horse import *
END=7.68; HP=(1.52,1.22); HY=R(-52)
def cam(t):
    """gold close up -> the man and his horse from the side -> behind and above them, the valley in front of him"""
    k0=ss(.15,2.4,t); k=ss(2.2,7.0,t); kt=ss(3.9,7.2,t); a=R(-68+34*k0+116*k); d=1.02+3.15*k0**1.15+.4*math.sin(math.pi*k)+5.2*k**2.; z=.46+.76*k0+3.4*k**1.6; g=V((0,-.42,.17)).lerp(V((.55,.25,.90)),k0).lerp(V((.45,-6.8,1.0)),kt**1.15); p=V((.35*k0+d*math.cos(a),-.42+.62*k0+d*math.sin(a),z)); return look(p,g,.6*math.sin(t*.9))
def sit(F,t):
    """cross-legged, bent over the coins"""
    from rider import nz,ik; J0=F.J; J={}; up=np.array([0,0,1.]); fw=np.array([0,-1.,0]); L=lambda a,b:float(np.linalg.norm(J0[a]-J0[b])); br=.012*math.sin(t*2.); d=lambda a:up*math.cos(a)+fw*math.sin(a); J["hip"]=np.array([0,.10,.165]); J["spine"]=J["hip"]+d(.16+br)*L("hip","spine"); J["chest"]=J["spine"]+d(.46+br)*L("spine","chest"); J["neck"]=J["chest"]+d(.66+br)*L("chest","neck"); J["head"]=J["neck"]+d(.98+.05*math.sin(t*1.3))*L("neck","head"); ax=d(.60); fr=d(.60+math.pi/2)
    for q,s in(("L",1),("R",-1)):
        o=J0["sh"+q]-J0["neck"]; J["sh"+q]=J["neck"]+np.array([o[0],0,0])+ax*(o[2]+.01)+fr*(.03-o[1]); J["th"+q]=J["hip"]+np.array([s*.10,0,-.02]); J["kn"+q],J["an"+q]=ik(J["th"+q],np.array([-s*.13,-.30-.05*s,.085]),L("th"+q,"kn"+q),L("kn"+q,"an"+q),np.array([s*1.,-.15,.10])); J["to"+q]=J["an"+q]+nz(np.array([-s*.9,-.35,-.1]))*L("an"+q,"to"+q)
        w=np.array([s*(.115+.012*math.sin(t*2.6+s)),-.50+.014*math.sin(t*3.1+s),.235+.022*max(0,math.sin(t*2.6+s*1.4))]); J["el"+q],J["wr"+q]=ik(J["sh"+q],w,L("sh"+q,"el"+q),L("el"+q,"wr"+q),np.array([s*1.,.25,-.55])); J["ha"+q]=J["wr"+q]+nz(np.array([-s*.42,-.75,-.42]))*L("wr"+q,"ha"+q)
    G=[]
    for (a,b),I in zip(F.S,F.I): sd=(up*.8+np.array([.0,.45,0])) if a[:2] in("sh","el","wr") else np.array([1.,0,0]); G.append(F.M(J[a],J[b],sd)@I)
    return F.skin(np.array(G)),J,ax,fr
def drape(F,t,n=34,m=34):
    """his cloak: over the back, down to the ground and spread behind him"""
    v,J,ax,fr=sit(F,t); a=np.linspace(-1,1,m); P=np.zeros((n,m,3)); sL,sR,nk=J["shL"],J["shR"],J["neck"]; top=nk[None]+np.where(a[:,None]>0,(sL-nk)[None],(sR-nk)[None])*(np.abs(a)[:,None]*1.10)+ax[None]*(.050*(1-a**2))[:,None]-fr[None]*(.095-.045*a**2)[:,None]; P[0]=top; ds=1.12/(n-1)
    for i in range(1,n):
        s=i/(n-1); dn=np.stack([a*(.10+.62*s),(.30+.55*s)*(1-.55*np.abs(a)**1.5)-.18*np.abs(a)**3,-1.*np.ones(m)],1); dn/=np.linalg.norm(dn,axis=1,keepdims=True); q=P[i-1]+dn*ds; f=.0065*np.sin(a*17+1.2*np.sin(s*5)+.6)*min(1,s*4); q+=np.stack([a*0,f,f*.3],1); gr=.022+.020*np.maximum(0,np.sin(a*17+s*6)); lo=q[:,2]<gr; fl=np.stack([a*.75,.95-.5*np.abs(a),0*a],1); fl/=np.linalg.norm(fl,axis=1,keepdims=True); q2=P[i-1]+fl*ds; q2[:,2]=gr; q=np.where(lo[:,None],q2,q); P[i]=q
    return P
def palm(k,bark,leaf):
    r=np.random.default_rng(k); H=r.uniform(6.5,9.5); b=r.uniform(-1.1,1.1,2); n=26; u=np.linspace(0,1,n); C=np.c_[b[0]*u**2,b[1]*u**2,H*u]; rad=.20*(1-.42*u)+.10*np.exp(-u*18)+.012*np.sin(u*H*22); a=np.linspace(0,2*np.pi,14,endpoint=False); v=(C[:,None]+np.stack([np.cos(a),np.sin(a),0*a],1)[None]*rad[:,None,None]).reshape(-1,3); i=np.arange(n-1)[:,None]*14; j=np.arange(14)[None]; tr=mesh(f"trunk{k}",v,np.stack([i+j,i+(j+1)%14,i+14+(j+1)%14,i+14+j],2).reshape(-1,4),bark); V_,F=[],[]; o=0; top=C[-1]
    for q in range(30):
        az=q*2.399+r.uniform(-.2,.2); el=r.uniform(-.35,1.15); Ln=r.uniform(2.3,3.2); m=30; s=np.linspace(0,1,m); d=np.array([math.cos(az),math.sin(az)]); th=el-s*(1.25+.5*r.uniform()); P=np.zeros((m,3)); P[0]=top
        for w in range(1,m): P[w]=P[w-1]+Ln/m*np.array([d[0]*math.cos(th[w]),d[1]*math.cos(th[w]),math.sin(th[w])])
        T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,[0,0,1.]); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; UP=np.cross(S,T); w_=.028*(1-s*.8); V_.append(np.concatenate([P-S*w_[:,None],P+S*w_[:,None]])); g=np.arange(m-1); F.append(np.stack([g,g+1,g+1+m,g+m],1)+o); o+=2*m
        for sg in(-1,1):
            ll=.62*np.sin(np.pi*np.clip(s*.93+.07,0,1))**.6; A=P; Bq=P+(S*sg*.80+T*.55-UP*.28)*ll[:,None]; h=T*.030; V_.append(np.concatenate([A-h,A+h,Bq])); g=np.arange(1,m); F.append(np.stack([g,g+m,g+2*m,g+2*m],1)+o); o+=3*m
    vv=np.concatenate(V_); ff=np.concatenate(F); tri=np.concatenate([ff[:,[0,1,2]],ff[ff[:,2]!=ff[:,3]][:,[0,2,3]]]); return tr,mesh(f"fronds{k}",vv,tri,leaf,False)
RV=lambda y:-3.6+3.4*np.sin(y*.075+.3)-1.0*np.sin(y*.19)           # x of the middle of the stream
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.70); bpy.context.scene.cycles.transparent_max_bounces=40; field.sky(top=(.030,.15,.55),mid=(.13,.36,.80),hor=(1.05,.86,.58),soft=True); sun(-112,30,6.6,.012,(1.,.86,.62)); sun(75,40,1.1,.6,(.8,.88,1.)); field.ground(); s.K=Keys(); s.g=field.Grass(reach=(11,14,26),n=1300); s.g.m=s.g.m
        # stream
        y=np.linspace(-150,30,1300); u=np.linspace(-1,1,9); wd=1.55+.35*np.sin(y*.3)+.16*np.sin(y*1.9+1)+.10*np.sin(y*4.3)+.05*np.sin(y*9.1); X_=RV(y)[:,None]+u[None]*wd[:,None]; v=np.stack([X_,np.repeat(y[:,None],9,1),np.full_like(X_,.034)],2).reshape(-1,3); i=np.arange(1299)[:,None]*9; j=np.arange(8)[None]; f=np.stack([i+j,i+j+1,i+10+j,i+9+j],2).reshape(-1,4); wm=pbr("stream",(.030,.16,.20),.04,0,1.); nt=wm.node_tree; g=N(nt,"ShaderNodeNewGeometry"); n1=N(nt,"ShaderNodeTexNoise",noise_dimensions="4D"); n1.inputs["Scale"].default_value=3.2; n1.inputs["Detail"].default_value=4; nt.links.new(g.outputs["Position"],n1.inputs["Vector"]); bp=N(nt,"ShaderNodeBump",i0=.45,i1=.03); nt.links.new(n1.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs[0],nt.nodes["Principled BSDF"].inputs["Normal"]); s.w=mesh("stream",v,f,wm); s.wn=n1
        r=np.random.default_rng(3); bark=pbr("bark",(.20,.125,.07),.9); leaf=pbr("frond",(.085,.22,.035),.5); q=N(leaf.node_tree,"ShaderNodeBsdfTranslucent"); q.inputs[0].default_value=(.20,.42,.05,1); mx=N(leaf.node_tree,"ShaderNodeMixShader",i0=.35); leaf.node_tree.links.new(leaf.node_tree.nodes["Principled BSDF"].outputs[0],mx.inputs[1]); leaf.node_tree.links.new(q.outputs[0],mx.inputs[2]); leaf.node_tree.links.new(mx.outputs[0],leaf.node_tree.nodes["Material Output"].inputs[0]); PR=[palm(k,bark,leaf) for k in range(5)]
        for t_,l_ in PR: t_.location=l_.location=(0,0,-200)
        n=0
        for k in range(700):
            y0=-r.uniform(6,120); sd=r.choice([-1,1]); x0=float(RV(y0))+sd*r.uniform(2.6,5+abs(y0)*.16)
            if n>=120 or (abs(x0-.4)<2.6 and y0>-17): continue
            n+=1; z=r.uniform(.75,1.15); az=r.uniform(0,6.3)
            for p in PR[k%5]: o=bpy.data.objects.new("p",p.data); bpy.context.scene.collection.objects.link(o); o.location=(x0,y0,-.05); o.rotation_euler=(0,0,az); o.scale=(z,z,z)
        fc=[pbr("fl0",(.85,.05,.04),.5),pbr("fl1",(1.,.72,.05),.5),pbr("fl2",(.95,.95,.92),.5),pbr("fl3",(.42,.18,.75),.5)]; fp=[]
        for m in fc: a=np.linspace(0,2*np.pi,10,endpoint=False); o=mesh("flp",np.r_[[[0,0,-.012]],np.stack([np.cos(a)*.040*(1+.25*np.cos(a*5)),np.sin(a)*.040*(1+.25*np.cos(a*5)),0*a+.004],1)],np.array([[0,1+i,1+(i+1)%10] for i in range(10)]),m,False); o.location=(0,0,-200); fp.append(o)
        for k in range(1500):
            y0=r.uniform(-34,5); x0=r.normal(.5,5.5)
            if abs(x0-float(RV(y0)))<1.9 or math.hypot(x0,y0+.2)<.8: continue
            o=bpy.data.objects.new("f",fp[int(r.choice(4,p=[.34,.30,.24,.12]))].data); bpy.context.scene.collection.objects.link(o); o.location=(x0,y0,r.uniform(.075,.12)); o.rotation_euler=(r.normal(0,.3),r.normal(0,.3),r.uniform(0,6)); z=r.uniform(.7,1.4); o.scale=(z,z,z)
        # the man and his gold
        F=rider.figure("rider.npz"); o=mesh("man",sit(F,0)[0],F.f,zoned(F)); u_=o.data.uv_layers.new(name="UVMap"); u_.data.foreach_set("uv",F.uv.astype(np.float32).ravel()); z=F.v[:,2]; x=np.abs(F.v[:,0]); y=F.v[:,1]; tn=np.ones((len(z),4)); tb=(z>1.625)|((z>1.50)&(y>-.02)); sc=(z>1.36)&(z<=1.50)&(x<.16); vs=(z>.70)&(z<=1.40)&(x<.235)&~sc; tn[tb|sc,:3]=(.42,.10,.10); tn[vs,:3]=(.80,.36,.75); a_=o.data.attributes.new("tn","FLOAT_COLOR","POINT"); a_.data.foreach_set("color",tn.astype(np.float32).ravel()); s.m1=Moving(o,lambda t:sit(F,t)[0]); s.m2=rider.Cloth("mcloak",lambda t:drape(F,t),34,34,tack_cloth())
        gd=pbr("goldc",(1.,.62,.13),.20,1.); a=np.linspace(0,2*np.pi,22,endpoint=False); pr=[(0,.0016),(.0125,.0016),(.0135,.0024),(.0150,.0024),(.0155,0),(.0150,-.0024),(0,-.0020)]; cv=np.array([(r_*math.cos(x),r_*math.sin(x),z_) for r_,z_ in pr for x in a]); i=np.arange(6)[:,None]*22; j=np.arange(22)[None]; cp=mesh("coin",cv,np.stack([i+j,i+(j+1)%22,i+22+(j+1)%22,i+22+j],2).reshape(-1,4),gd); cp.location=(0,0,-200)
        for k in range(760):
            c=[(0,-.66,.17,.135),(.24,-.60,.10,.07),(-.25,-.62,.11,.075)][int(r.choice(3,p=[.66,.17,.17]))]; rr=c[2]*math.sqrt(r.uniform()); th=r.uniform(0,6.3); z=.045+c[3]*(1-(rr/c[2])**1.4)*r.uniform(.72,1.); o=bpy.data.objects.new("c",cp.data); bpy.context.scene.collection.objects.link(o); o.location=(c[0]+rr*math.cos(th),c[1]+rr*math.sin(th)*.85,z); o.rotation_euler=(r.normal(0,.38),r.normal(0,.38),0); o.scale=(1.35,)*3
        for k in range(16):      # coins that slip through his fingers again and again
            o=bpy.data.objects.new("cf",cp.data); bpy.context.scene.collection.objects.link(o); t0=r.uniform(-.3,3.6); x0=r.uniform(-.075,.075)
            def fc_(t,t0=t0,x0=x0,k=k): u=t-t0; z=.215-4.9*u*u if u>0 else .215; return M4.Translation((x0,-.625-.03*max(0,u),max(.175,z)) if -.25<u<.6 else (0,0,-99))@Q((1,.3*k,.2),6*u+k).to_matrix().to_4x4()@M4.Scale(1.35,4)
            s.K.add(o,fc_)
        md=pbr("mound",(.40,.24,.05),.5,.8); mo=ico("mound",1.,md,3); mo.location=(0,-.66,.03); mo.scale=(.15,.125,.115)
        # the horse waits, head low towards him
        def pf(t):
            lp=B.local("idle",.15+t*.14); b=.62*(1-.55*ss(3.2,5.6,t)); 
            for n_,k_ in(("neck_01",.55),("neck_02",.35),("neck1",.32),("neck_04",.22),("neck_06",-.35)): lp=parts.bend(lp,n_,k_*b)
            return parts.bend(lp,"tail_03",.12*math.sin(t*2.2),(0,1.,0))
        s.h=rider.Mounted(s.K,lambda t:0.,lambda t:(HP[0],HP[1],0.,HY),rider=False,posef=pf,clip="idle",seed=.1)
        # light falling through the valley
        gl=parts.disc("glow",parts.sprite_mat("glow",(1.,.82,.50),1.2)); gl["a"]=.65; sd=V((math.cos(R(-112))*math.cos(R(17)),math.sin(R(-112))*math.cos(R(17)),math.sin(R(17)))); gl.location=sd*700; gl.scale=(260,260,1); gl.visible_shadow=False; s.K.add(gl,lambda t:M4.Translation(sd*700)@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Scale(300,4)); bm=pbr("bird",(.95,.95,.95),.6)
        for k in range(17):
            o=mesh("bird",np.array([[0,-.10,0],[0,.16,0],[.42,.06,.0],[-.42,.06,.0]],float),np.array([[0,2,1],[0,1,3]]),bm,False); x0,y0,z0=r.uniform(-9,6),r.uniform(-46,-24),r.uniform(6,12); s.K.add(o,lambda t,x0=x0,y0=y0,z0=z0,k=k:M4.Translation((x0+1.9*t,y0-1.2*t,z0+.25*math.sin(t+k)))@Q((0,0,1),1.0).to_matrix().to_4x4()@M4.Diagonal((1+.0*k,1,1,1))@Q((0,1,0),.55*math.sin(t*11+k)*0).to_matrix().to_4x4()@M4.Diagonal((abs(math.cos(t*10+k*2))*.7+.3,1,1,1)))
        s.c=camera(36,4.); s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; s.g.frame(0,-4.,lambda x,y:abs(x-float(RV(y)))<.95); [x.frame(f) for x in(s.h,s.K,s.m1,s.m2)]; s.wn.inputs["W"].default_value=t*.5; k=ss(1.9,7.,t); s.c.data.dof.focus_distance=(cam(t).translation-V((0,-.45,.25))).length; s.c.data.dof.aperture_fstop=4+10*k
def zoned(F):
    """another man: dark red turban and scarf, purple robe; skin and leather stay"""
    m=rider.fig_mat(F,"manm",(1,1,1)); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket; a=N(nt,"ShaderNodeAttribute",attribute_name="tn"); mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); nt.links.new(src,mu.inputs[6]); nt.links.new(a.outputs["Color"],mu.inputs[7]); nt.links.new(mu.outputs[2],b.inputs["Base Color"]); return m
def tack_cloth():
    import tack; return tack.cloth("robe",(.105,.022,.085),(.70,.44,.10))
