"""H: close on the coat (1 unit = 1 cm): drops sit on the hair and go nowhere; a bar of soap slides through, foam, the water spreads"""
from kit import *; import field,horse,parts; from cues import T0
T=lambda x:x-T0["h"]; S0,S1=T(26.05),T(27.80); END=T0["i"]-T0["h"]
surf=lambda x,y:-(x*x)/46.-.004*y*y+.15*np.sin(y*.5+x*.3)
def soap_y(t): return 15.5-19.5*ss(S0,S1,t)**.9 if t>S0 else 16.
class Hair:
    def __init__(s,n=62000):
        r=np.random.default_rng(1); s.p=np.c_[r.uniform(-9,9,n),r.uniform(-13,17,n)]; s.l=r.uniform(1.0,1.7,n); s.a=r.normal(0,.16,n)+.20*np.sin(s.p[:,0]*.35+1)+.12*np.sin(s.p[:,1]*.4); s.lift=r.uniform(.24,.42,n); s.w=r.uniform(.022,.040,n); s.c=r.normal(0,.14,n); s.z=surf(s.p[:,0],s.p[:,1]); s.j=r.uniform(0,6,n); b=np.arange(n)[:,None]*7; f=np.concatenate([b+[0,1,3],b+[0,3,2],b+[2,3,5],b+[2,5,4],b+[4,5,6]]); m=pbr("hair",(.5,.5,.5),.38); nt=m.node_tree; L=nt.links.new; q=nt.nodes["Principled BSDF"]
        a=N(nt,"ShaderNodeAttribute",attribute_name="hh"); co=N(nt,"ShaderNodeAttribute",attribute_name="cc"); y=N(nt,"ShaderNodeAttribute",attribute_name="yy"); fr=N(nt,"ShaderNodeAttribute",attribute_name="front",attribute_type="OBJECT"); rr=N(nt,"ShaderNodeValToRGB"); e=rr.color_ramp.elements; e[0].position=0; e[0].color=(.30,.27,.26,1); e[1].position=1; e[1].color=(.92,.90,.87,1); k=e.new(.35); k.color=(.58,.55,.53,1); L(a.outputs["Fac"],rr.inputs[0]); mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); L(rr.outputs[0],mu.inputs[6]); L(co.outputs["Color"],mu.inputs[7]); d=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(y.outputs["Fac"],d.inputs[0]); L(fr.outputs["Fac"],d.inputs[1]); wt=N(nt,"ShaderNodeMapRange",i1=-.5,i2=1.5); L(d.outputs[0],wt.inputs[0]); dk=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); dk.inputs[7].default_value=(.62,.62,.68,1); L(wt.outputs[0],dk.inputs[0]); L(mu.outputs[2],dk.inputs[6]); L(dk.outputs[2],q.inputs["Base Color"]); rg=N(nt,"ShaderNodeMapRange",i3=.42,i4=.12); L(wt.outputs[0],rg.inputs[0]); L(rg.outputs[0],q.inputs["Roughness"]); L(wt.outputs[0],q.inputs["Coat Weight"])
        s.o=mesh("hair",s.v(0),f,m); D=s.o.data.attributes; D.new("hh","FLOAT","POINT").data.foreach_set("value",np.tile([0,0,.45,.45,.8,.8,1.],n).astype(np.float32)); D.new("yy","FLOAT","POINT").data.foreach_set("value",np.repeat(s.p[:,1],7).astype(np.float32)); dp=.5+.5*np.sin(s.p[:,0]*.55+np.sin(s.p[:,1]*.4)*1.3)*np.cos(s.p[:,1]*.42+.6); g=np.clip(.62+.50*dp+r.normal(0,.07,n),.25,1.15); D.new("cc","FLOAT_COLOR","POINT").data.foreach_set("color",np.repeat(np.c_[g,g*.985,g*.97,np.ones(n)],7,0).astype(np.float32).ravel()); s.o["front"]=30.; s.m=Moving(s.o,s.v)
    def v(s,t):
        fy=soap_y(t)-3.2; wet=np.clip((s.p[:,1]-fy+.4)/1.4,0,1); wet=wet*wet*(3-2*wet); li=s.lift*(1-.80*wet)+.03*np.sin(t*5+s.p[:,1]*.5+s.j*.15)*(1-wet); a=s.a*(1-.6*wet); d=np.c_[np.sin(a),-np.cos(a)]; sd=np.c_[d[:,1],-d[:,0]]*(-1); o=np.zeros((len(s.p),7,3)); base=np.c_[s.p,s.z]
        for k,(u,wk) in enumerate(((0,1),(.45,.95),(.8,.7))): h=s.l*u; pt=base+np.c_[d*(h*np.cos(li*(1-.5*u)))[:,None],h*np.sin(li*(1.25-.5*u))]; o[:,2*k,:]=pt-np.c_[sd,0*u*sd[:,:1]]*(s.w*wk)[:,None]; o[:,2*k+1,:]=pt+np.c_[sd,0*u*sd[:,:1]]*(s.w*wk)[:,None]
        o[:,6]=base+np.c_[d*(s.l*np.cos(li*.5))[:,None],s.l*np.sin(li*.75)]; return o.reshape(-1,3)
    def frame(s,f): s.o["front"]=soap_y(f/FPS)-3.2; s.m.frame(f)
def bar(name,a,b,c,mat,n=4.2):
    """rounded bar (superellipsoid)"""
    u=np.linspace(-np.pi/2,np.pi/2,41)[:,None]; w=np.linspace(-np.pi,np.pi,80,endpoint=False)[None]; f=lambda x:np.sign(x)*np.abs(x)**(2/n); m=2.6; g=lambda x:np.sign(x)*np.abs(x)**(2/m); v=np.stack([a*g(np.cos(u))*f(np.cos(w)),b*g(np.cos(u))*f(np.sin(w)),c*g(np.sin(u))*np.ones_like(w)],2).reshape(-1,3); i=np.arange(40)[:,None]*80; j=np.arange(80)[None]; return mesh(name,v,np.stack([i+j,i+(j+1)%80,i+80+(j+1)%80,i+80+j],2).reshape(-1,4),mat)
class Balls:
    def __init__(s,name,n,fn,mat,sub=3):
        import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); b.verts.ensure_lookup_table(); s.b=np.array([v.co[:] for v in b.verts]); f=np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); s.fn=fn; k=len(s.b); s.o=mesh(name,np.zeros((n*k,3)),(f[None]+np.arange(n)[:,None,None]*k).reshape(-1,3),mat); s.m=Moving(s.o,lambda t:(lambda p,z:(p[:,None]+s.b[None]*z[:,None,:]).reshape(-1,3))(*s.fn(t)))
    def frame(s,f): s.m.frame(f)
def cam(t):
    k=ss(0,END,t); a=R(-96+16*k); d=25-3.5*ss(0,1.4,t)+1.5*ss(S0-.2,S1,t); g=V((0,.4,.4)); return look(g+V((d*math.cos(a),d*math.sin(a),8.6-1.6*k)),g+V((0,0,1.9)),1.5*math.sin(t*1.3))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); bpy.context.scene.cycles.diffuse_bounces=3; field.sky(hor=(.13,.40,.86),mid=(.10,.34,.82)); sun(-150,46,4.4); gm=pbr("far",(.13,.27,.05),.9); mesh("farg",np.array([[-900,-900,-60],[900,-900,-60],[900,900,-60],[-900,900,-60]],float),np.array([[0,1,2,3]]),gm); q=np.linspace(-14,14,60); y=np.linspace(-15,19,60); X,Y=np.meshgrid(q,y); Z=surf(X,Y)-.02; i=np.arange(3600).reshape(60,60); mesh("skin",np.stack([X,Y,Z],2).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],2).reshape(-1,4),pbr("skin",(.50,.46,.45),.7)); s.h=Hair(); r=np.random.default_rng(3); n=54
        P=[]; 
        while len(P)<n:
            c=(r.uniform(-5.6,5.6),r.uniform(-7.5,9.5),r.uniform(.42,.98))
            if all((c[0]-o[0])**2+(c[1]-o[1])**2>(c[2]+o[2])**2*.95 for o in P): P.append(c)
        P=np.array(P); t0=np.sort(r.uniform(-.25,1.05,n)); ph=r.uniform(0,6,n)
        def drops(t):
            u=np.maximum(0,t-t0); g=np.minimum(1,u/.22); g=g*(1+.22*np.exp(-u*7)*np.sin(u*30)); fall=np.maximum(0,.16-u)*22; hit=1-ss_(soap_y(t)-3.0+P[:,2]*0,P[:,1]); sz=P[:,2]*g*(1-hit); w=.05*np.sin(t*9+ph); z=surf(P[:,0],P[:,1])+.55+P[:,2]*.80; return np.c_[P[:,0]+w*.4,P[:,1]-.10*np.sin(np.minimum(u,1.4)*2),z+fall],np.c_[sz*(1+w),sz*(1+w),sz*(.86-w)]
        ss_=lambda a,y:np.clip((a-y)/1.2+.5,0,1)
        wm=pbr("water",(.86,.95,1.),.02,0,1.); p=wm.node_tree.nodes["Principled BSDF"]; p.inputs["Transmission Weight"].default_value=.93; p.inputs["IOR"].default_value=1.33; p.inputs["Emission Color"].default_value=(.55,.80,1,1); p.inputs["Emission Strength"].default_value=.06; s.d=Balls("drops",n,drops,wm,4)
        nf=1500; fx=np.clip(r.normal(0,2.5,nf),-5.5,5.5); fy=r.uniform(-6.5,14,nf); fr=r.uniform(.12,.52,nf)*(1-.055*np.abs(fx)); fz=r.uniform(0,1,nf)**1.6*(1.5-.045*fx**2).clip(.1); fd=r.uniform(0,.22,nf)
        def foam(t): u=np.clip((fy-(soap_y(t)+1.0))/2.4-fd,0,1); g=u*u*(3-2*u)*(1+.05*np.sin(t*8+fx*3)); z=fr*g; return np.c_[fx,fy,surf(fx,fy)+.45+fz*g],np.c_[z,z,z]
        fm=pbr("foam",(.96,.97,1.),.18,0,.8); p=fm.node_tree.nodes["Principled BSDF"]; p.inputs["Subsurface Weight"].default_value=.35; p.inputs["Subsurface Radius"].default_value=(.3,.3,.3); s.f=Balls("foam",nf,foam,fm,2)
        sm=pbr("soap",(.98,.50,.60),.28,0,.6); p=sm.node_tree.nodes["Principled BSDF"]; p.inputs["Subsurface Weight"].default_value=.3; p.inputs["Subsurface Radius"].default_value=(.6,.3,.3); s.K=Keys(); s.b=bar("soap",3.3,2.25,1.2,sm); s.r=bar("soapr",2.2,1.35,.30,pbr("soap2",(1.,.72,.78),.3,0,.5))
        def base(t): q=1-ss(S0-.40,S0+.05,t); return M4.Translation(V((.5*math.sin(t*9)*(1-q)+13*q,soap_y(t)-1.5*q,float(surf(0,soap_y(t)))+2.0+.10*math.sin(t*14)+7*q)))@Q((0,0,1),.22*math.sin(t*7)-1.2*q).to_matrix().to_4x4()@Q((1,0,0),.05+1.2*q).to_matrix().to_4x4()
        s.K.add(s.b,base); s.K.add(s.r,lambda t:base(t)@M4.Translation((0,0,1.02))); s.c=camera(50,1.3); s.c.data.clip_end=5000; s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; [x.frame(f) for x in(s.h,s.d,s.f,s.K)]; s.c.data.dof.aperture_fstop=.55; s.c.data.dof.focus_distance=(cam(t).translation-V((0,.5,1.))).length
