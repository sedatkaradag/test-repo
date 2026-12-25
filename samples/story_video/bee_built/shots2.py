"""Shots I to R4."""
from common import *; from shots1 import table_set,field,rg,LN; from mathutils.bvhtree import BVHTree
GONE=M4.Diagonal((.001,.001,.001,1))
def S3(k): return M4.Diagonal((k,k,k,1))
def frame(p,F,U):
    """matrix for a bee at p that looks along F with its back towards U"""
    F=V(F).normalized(); U=(V(U)-F*V(U).dot(F)).normalized(); c=U.cross(-F); return M4(((-F.x,c.x,U.x,p[0]),(-F.y,c.y,U.y,p[1]),(-F.z,c.z,U.z,p[2]),(0,0,0,1)))
def eyes(B,v=1.): 
    for s in "LR": B["eye"+s]["obj"]["eye"]=v
def real(B,v=1.):
    eyes(B)
    for b in B.values(): b["obj"]["skin"]=v
def crowd(n=3,keep=.10,skin=0.,fold=1.,hang=0.,scale=1.):
    """a few posed bees as single light meshes"""
    B=bee.build(); eyes(B); o=[]
    for k in range(n): o.append(snapshot(B,M4.Identity(4),pose(k*1.7,fold=fold,hang=hang,head=(.2,.25*(k-1),0),seed=k*2.1,beat=.5*(hang>0)*(1 if k%2 else -1)),f"snap{k}",keep))
    for b in B.values(): bpy.data.objects.remove(b["obj"])
    for k,x in enumerate(o):
        x["skin"]=skin; x.location=(0,0,-900)
        me=x.data; dk=[i for i,m in enumerate(me.materials) if m.name.startswith("eye")]
        for i in dk: m=me.materials[i].copy(); at_=[q for q in m.node_tree.nodes if q.type=="ATTRIBUTE"][0]; mx=[q for q in m.node_tree.nodes if q.type=="MIX"][0]; m.node_tree.links.remove(mx.inputs[0].links[0]); mx.inputs[0].default_value=1.; me.materials[i]=m
    return o
def pop(sh,o,m,t0,d=.30,s=1.):
    """object appears at t0 with a small overshoot; keys only around that moment"""
    f=int(round(t0*FPS))
    for k,u in((-1,0),(0,0),(3,.33),(6,.66),(9,1)): sh.key(o,m@S3(max(.001,back(u,2.2)*s)),f+k*d/.30,True)
def I_(sh,F):
    table_set(rot=205,az=-60,el=50); SN=crowd(); B=bee.build(); eyes(B); r=rg(11)
    for i in range(330):
        for _ in range(9):
            x,y=r.uniform(-13,4.5),r.uniform(-6,11)
            if math.hypot(x,y)>1.05 and (x<1.2 or abs(y)>.9+x*.35): break
        d=math.hypot(x,y); o=copy(SN[i%3]); o["eye"]=1.; pop(sh,o,at((x,y,FEET),yaw=-25+r.uniform(-55,55)),27.30+d*.075+r.uniform(0,.12),s=r.uniform(.92,1.05))
    def body(t): return at((0,0,FEET+.05*abs(math.sin((t-28.9)*9))*ss(28.9,29.,t)*(1-ss(29.6,29.8,t))),yaw=-28+6*math.sin(t*2.4))
    def ps(t): return pose(t,fold=1,head=(.30,.30*math.sin(t*8)*ss(28.5,28.7,t)+.35*math.sin((t-27.3)*5)*(1-ss(28.3,28.5,t)),0),ant=1.5)
    K=path([(26.9,-44,9,2.2,.1,0,.48),(27.4,-46,12,2.7,.1,0,.5),(28.25,-36,31,10.5,-1.0,.8,.4),(28.5,-35,30,10.0,-1.0,.8,.4),(29.05,-40,12,2.5,.1,0,.60),(29.9,-50,10,2.15,.1,0,.62)])
    for f in F: t=f/FPS; sh.bee(B,body(t),ps(t),f); az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(0,0,.4),fst=1.4)
def J_(sh,F):
    table_set(rot=160,az=-35,el=52,flowers=0); SN=crowd(); B=bee.build(); eyes(B); A=R(-24); RZ=M4.Rotation(A,4,"Z")
    for i in range(17): a=2*np.pi*i/17+.18; o=copy(SN[i%3]); d=2.35+.25*(i%2); g=abs(math.degrees((a+A-math.pi/2+math.pi)%(2*math.pi)-math.pi)); o.matrix_world=RZ@at((d*math.cos(a),d*math.sin(a),FEET),yaw=math.degrees(a)+180+8*math.sin(i*2.3))
    # figure eight: run, right loop, run, left loop
    P=[];n=26; run=[V((0,-.8+1.6*k/n,0)) for k in range(n)]; lo=lambda s:[V((s*.95*math.sin(math.pi*k/n),.8*math.cos(math.pi*k/n),0)) for k in range(n)]; P=run+lo(1)+run+lo(-1)+[V((0,-.8,0))]; P=[RZ@p for p in P]; T0,T1=29.95,33.1; TI=np.interp
    seg=[(0,29.95),(26,30.80),(52,31.35),(78,32.05),(104,32.7)]
    def s_(t): return float(np.interp(t,[q[1] for q in seg],[q[0] for q in seg]))
    def pos(s): s=min(103.99,max(0,s)); i=int(s); return P[i].lerp(P[i+1],s-i)
    def wg(t): s=s_(t); return 1. if (s<26 or 52<=s<78) and t<32.7 else 0.
    def body(t):
        s=s_(t); d=(pos(s+1.5)-pos(s-1.5)); 
        if s>=103: d=RZ@V((0,1,0))
        w=wg(t); y=math.degrees(math.atan2(d.y,d.x)); p=pos(s)+V((-d.y,d.x,0)).normalized()*.05*math.sin(t*46)*w; return at((p.x,p.y,FEET),yaw=y+15*math.sin(t*46)*w)
    def ps(t): w=wg(t); return walk(pose(t,fold=.75,beat=.12*math.sin(t*90)*w,wag=.35*math.sin(t*46+.6)*w,head=(.2,0,0)),t,.22,20)
    g=honey("trail",(1.,.34,.0),.45,.2,(1.,.26,.0)); tr=tube([p+V((0,0,.03)) for p in P[:105]],.050,g,"trail",3); tr.data.bevel_factor_mapping_end="SPLINE"
    fp=RZ@V((0,8.2,0)); fl=stage.daisy((fp.x,fp.y,.75),1.15,(.25,0),3,(.97,.36,.54)); red=pbr("pin",(.90,.03,.05),.18,0,1.); wh=pbr("w",(1,1,1),.4)
    pin=lathe([(.0,0),(.10,.28),(.30,.72),(.42,1.05),(.44,1.25),(.38,1.48),(.22,1.64),(0,1.70)],red,"pin",40); dot=sphere(.17,wh,sub=3); dot.parent=pin; dot.location=(0,-.32,1.24); D=[]
    for k in range(11): q=box("dash",.13,.34,.05,g,(0,0,0),.03); D.append((q,RZ@M4.Translation((0,1.35+k*.52,.05)),31.75+k*.075))
    for q,m,t0 in D: pop(sh,q,m,t0,.2)
    K=path([(29.8,-94,44,5.6,.15,.1,.2),(31.3,-84,55,5.4,.2,.1,.1),(31.8,-86,57,6.2,.4,.6,.1),(32.75,-90,58,15.0,1.7,3.9,.6),(33.5,-92,56,15.6,1.75,4.1,.7)])
    for f in F:
        t=f/FPS; sh.bee(B,body(t),ps(t),f); tr.data.bevel_factor_end=min(1,s_(t)/104*1.0+.002); tr.data.keyframe_insert("bevel_factor_end",frame=f); w=lin(32.45,32.72,t); v=t-32.72; z=5*(1-w*w)+(.35*max(0,1-((v-.12)/.12)**2) if 0<v<.24 else 0); sh.key(pin,M4.Translation((fp.x,fp.y,1.05+z))@S3(1.05 if t>32.4 else .001),f,True)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),sh=shake(t,[(32.72,.05)]),fst=2.2)
def nectar():
    m=honey("nectar",(1.,.50,.03),.10,.03); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tr=N(nt,"ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(1.,.62,.16,1); lw=N(nt,"ShaderNodeLayerWeight",i0=.35); mr=N(nt,"ShaderNodeMapRange",i1=0.,i2=.8,i3=.38,i4=.95); nt.links.new(lw.outputs["Facing"],mr.inputs[0]); ms=N(nt,"ShaderNodeMixShader"); nt.links.new(mr.outputs[0],ms.inputs[0]); nt.links.new(tr.outputs[0],ms.inputs[1]); nt.links.new(b.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],nt.nodes["Material Output"].inputs[0]); return m
def K_(sh,F):
    table_set(rot=205,az=-62,el=46); B=bee.build(); eyes(B); r=rg(21); H=nectar(); base=sphere(1.,H,"nect",4); base.location=(0,0,-900); P=[]
    for i in range(190):
        rad=float(r.uniform(.08,.22)); a=r.uniform(R(48),R(292)); d=.78+2.3*r.uniform(0,1)**.8; x,y=d*math.cos(a),d*math.sin(a); z=rad
        for X,Y,Z,Q_ in P: q=math.hypot(x-X,y-Y); s=(rad+Q_)*.90; z=max(z,Z+math.sqrt(max(0,s*s-q*q))) if q<s else z
        P.append((x,y,z,rad))
    o=[copy(base) for _ in P]; TL=[33.50+2.75*(i/len(P))**.85 for i in range(len(P))]
    def lift(t): return 0
    def body(t): j=abs(math.sin((t-33.4)*8)); return at((0,0,FEET+.10*j*ss(33.9,34.2,t)),yaw=-30+75*math.sin((t-33.4)*2.6),roll=6*math.sin(t*9))
    def ps(t): return pose(t,fold=.3,beat=.5*math.sin(t*26),head=(.32,.35*math.sin(t*7),0),kick=.10,ant=1.6)
    K=path([(33.2,-50,10,2.6,.0,0,.55),(34.4,-28,14,2.9,0,0,.60),(35.4,-6,19,3.8,-.1,0,.62),(36.6,16,24,4.7,-.2,0,.62)])
    for q,(x,y,z,rad),tl in zip(o,P,TL):
        fl=int(tl*FPS); 
        for f in range(fl-16,fl+12):
            t=f/FPS; u=t-tl; h=max(0,-u)*13+13*u*u*.5 if u<0 else 0; sq=.30*math.exp(-u*9)*math.cos(u*34) if u>=0 else -.10; sh.key(q,M4.Translation((x,y,z-(rad*sq*.6 if u>=0 else 0)+h))@M4.Diagonal((rad*(1+sq*.5),rad*(1+sq*.5),rad*(1-sq),1)),f,True)
    for f in F: t=f/FPS; sh.bee(B,body(t),ps(t),f); az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(0,0,.4),fst=1.6)
WAX=None
def wax(name="wax",col=(.92,.52,.10),glow=.05): m=pbr(name,col,.42,0,.3); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=glow; return m
def LA_(sh,F):
    stage.world(rot=R(60)); stage.sun(az=-150,el=30); fill(-70,-28,3.4,(1,.94,.84)); B=bee.build(); eyes(B); W=bee.world(B,M4.Identity(4),{}); vs=[];ts=[]
    for k in range(6): me=B[f"abd{k}"]["obj"].data; me.calc_loop_triangles(); b0=len(vs); vs+=[W[f"abd{k}"]@v.co for v in me.vertices]; ts+=[tuple(b0+i for i in x.vertices) for x in me.loop_triangles]
    bv=BVHTree.FromPolygons(vs,ts); m=wax("flake",(1.,.70,.16),.10); PL=[]
    for i,x in enumerate((.135,.205,.275,.340)):
        for s in(-1,1): h,n,_,_=bv.ray_cast(V((x,s*.052,-.6)),V((0,0,1))); PL.append((h,n if n.z<0 else -n,i,s))
    fl=[]
    for h,n,i,s in PL: q=sphere(1.,m,"flake",3); q.data.transform(M4.Diagonal((.043,.036,.0060,1))); fl.append(q)
    def body(t): u=t-36.48; return at((0,.03*math.sin(t*5),2.3+.05*math.sin(t*7)),yaw=-20+16*u,pitch=30+4*math.sin(t*4),roll=-30+6*math.sin(t*3))
    def ps(t): return pose(t,fold=0,hang=1.15,head=(.1,0,0),bend=.06*ss(36.7,37.1,t)+.02*math.sin(t*16))
    K=path([(36.4,-52,-24,2.3,0,0,0),(37.1,-64,-36,1.25,-.18,0,-.05),(38.0,-80,-40,1.02,-.20,0,-.05),(38.4,-86,-38,1.15,-.2,0,-.05)])
    for f in F:
        t=f/FPS; b=body(t); W=sh.bee(B,b,ps(t),f,hide=WING); sh.wings(B,body,ps,f,.95); 
        for q,(h,n,i,s) in zip(fl,PL):
            a=W["abd%d"%(1+i)]@W["abd%d"%(1+i)].inverted()@b; t0=36.92+.17*i+.07*(s>0); u=back(lin(t0,t0+.34,t),1.4); v=max(0,t-38.0-.02*i); p=h+n*(.004+.030*u)+V((.034*u,s*.010*u,0)); m_=b@M4.Translation(p)@n.to_track_quat("Z","X").to_matrix().to_4x4()@Q((0,1,0),-.28*u).to_matrix().to_4x4(); m_=M4.Translation(V((.15*s*v,-3.2*v,-1.6*v)))@m_@Q((1,.4*s,0),9*v).to_matrix().to_4x4()@S3(max(.001,min(1,u*1.5))); sh.key(q,m_,f,True)
        az,el,d,x,y,z=K(t); fc=b@V((.23,0,-.10)); sh.camera(f,az,el,d,b.translation+V((x,y,z)),focus=fc,fst=1.6)
PIT=.44
def hexcell(depth=.62,wall=.022):
    r=PIT/math.sqrt(3); a=[math.pi/6+k*math.pi/3 for k in range(6)]; vs=[];fs=[]
    for rr,y in((r,0),(r-wall*1.5,-.012),(r-wall*1.6,depth),(r,depth)): vs+=[(rr*math.cos(x),y,rr*math.sin(x)) for x in a]
    for q in range(3): 
        for k in range(6): fs.append((q*6+k,q*6+(k+1)%6,(q+1)*6+(k+1)%6,(q+1)*6+k))
    fs+=[(18+k,18+(k+1)%6,(k+1)%6,k) for k in range(6)]; fs.append(tuple(12+k for k in range(6))); me=bpy.data.meshes.new("cell"); me.from_pydata(vs,[],fs); return me
def comb_pos(nx,nz): return [(PIT*(i+(j%2)*.5),j*PIT*math.sqrt(3)/2) for j in range(-nz,nz+1) for i in range(-nx,nx+1)]
def liquid_mat():
    m=bpy.data.materials.new("liq"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; A=lambda n:N(nt,"ShaderNodeAttribute",attribute_type="OBJECT",attribute_name=n); a1,a2=A("bad"),A("thick"); x1=N(nt,"ShaderNodeMix",data_type="RGBA"); x1.inputs[6].default_value=(.60,.78,.74,1); x1.inputs[7].default_value=(.26,.33,.03,1); L(a1.outputs["Fac"],x1.inputs[0]); x2=N(nt,"ShaderNodeMix",data_type="RGBA"); x2.inputs[7].default_value=(.95,.27,.0,1); L(x1.outputs[2],x2.inputs[6]); L(a2.outputs["Fac"],x2.inputs[0]); L(x2.outputs[2],b.inputs["Base Color"]); L(x2.outputs[2],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.04; b.inputs["Roughness"].default_value=.05; b.inputs["Coat Weight"].default_value=1.; b.inputs["Coat Roughness"].default_value=.02
    g=N(nt,"ShaderNodeNewGeometry"); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=7; n.noise_dimensions="4D"; n.name="wob"; L(g.outputs["Position"],n.inputs["Vector"]); bp=N(nt,"ShaderNodeBump",i0=.35); bp.inputs["Distance"].default_value=.05; L(n.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m,n
def liquid_mesh():
    r=PIT/math.sqrt(3)-.034; vs=[(0,-.055,0)];fs=[]; 
    for q,(k,y) in enumerate(((.55,-.045),(.86,-.018),(1.,.012))): vs+=[(k*r*math.cos(math.pi/6+j*math.pi/3),y,k*r*math.sin(math.pi/6+j*math.pi/3)) for j in range(6)]
    fs=[(0,1+(j+1)%6,1+j) for j in range(6)]+[(1+q*6+j,1+q*6+(j+1)%6,7+q*6+(j+1)%6,7+q*6+j) for q in range(2) for j in range(6)]; me=bpy.data.meshes.new("liq"); me.from_pydata(vs,[],fs); me.shade_smooth(); return me
def hive_set(sun=True):
    stage.world(rot=R(120)); stage.sun(az=-58,el=42); w=stage.wood("beam",(.60,.34,.15),(.34,.17,.06)); box("top",16,1.4,.7,w,(0,.35,3.35),.05)
    for k,(x,y,z,c) in enumerate(((-6,9,-3.2,(.97,.36,.54)),(5,10,-3,(.99,.74,.05)),(-1,13,-2.6,(.97,.96,.93)),(9,14,-2,(.97,.36,.54)))): stage.daisy((x,y,z),1.6,(.5,.1),60+k,c)
    return w
def LB_(sh,F):
    hive_set(); wx=wax(); me=hexcell(); me.materials.append(wx); r=rg(5); fk=wax("flake",(1.,.74,.24),.10); fm=sphere(1.,fk,"fl",2); fm.data.transform(M4.Diagonal((.13,.10,.018,1))); fm.location=(0,0,-900)
    for i,(x,z) in enumerate(comb_pos(5,7)):
        z-=.05; d=math.hypot(x*1.25,z-1.2); t0=38.42+d*.36+r.uniform(0,.10)
        if t0>40.45: t0=40.30+r.uniform(0,.2)
        c=bpy.data.objects.new("c",me); bpy.context.scene.collection.objects.link(c); pop(sh,c,M4.Translation((x,0,z)),t0,.26)
        if i%2==0:
            q=copy(fm); s=V((x+r.uniform(-2.2,2.2),-5.2,z+r.uniform(-2.5,1.))); ax=V(r.normal(size=3)).normalized(); f0=int((t0-.42)*FPS)
            for k in range(0,14): u=k/13; sh.key(q,M4.Translation(s.lerp(V((x,-.05,z)),u*u*(2.2-1.2*u)))@Q(ax,(1-u)*8).to_matrix().to_4x4()@S3(1 if 0<k<13 else .001),f0+k,True)
    BS=[(bee.build(),dict(x=-.55,z=.95,a=.35,sp=1.1)),(bee.build(),dict(x=.75,z=-.55,a=-.5,sp=1.7))]; [eyes(b) for b,_ in BS]
    K=path([(38.3,-70,2,2.7,0,-.1,1.0),(39.4,-92,0,3.9,0,-.1,.55),(40.6,-112,-3,5.0,0,-.1,.25)])
    for f in F:
        t=f/FPS; u=t-38.35
        for k,(b,q) in enumerate(BS): a=q["a"]+.5*math.sin(t*2.2+k*2); fw=V((math.sin(a),0,math.cos(a))); p=V((q["x"]+.30*u*math.sin(q["a"]),-FEET-.02,q["z"]+.28*u*math.cos(q["a"]))); sh.bee(b,frame(p,fw,(0,-1,0)),walk(pose(t,fold=1,seed=k*3,head=(.32,.2*math.sin(t*8+k),0)),t+k,.26,22),f)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(0,-.1,.4),fst=1.6)
def comb_full(sh,nx=5,nz=7):
    wx=wax(); me=hexcell(); me.materials.append(wx); lm,wob=liquid_mat(); lq=liquid_mesh(); lq.materials.append(lm); LQ=[]
    for x,z in comb_pos(nx,nz):
        c=bpy.data.objects.new("c",me); bpy.context.scene.collection.objects.link(c); c.location=(x,0,z); q=bpy.data.objects.new("q",lq); bpy.context.scene.collection.objects.link(q); q.location=(x,.05,z); q["bad"]=0.; q["thick"]=0.; LQ.append((q,x,z))
    return LQ,wob
def M_(sh,F):
    hive_set(); LQ,wob=comb_full(sh); r=rg(8); W=honey("drip",(.72,.88,.86),.0,.03,(.35,.55,.55)); foam=pbr("foam",(.62,.70,.20),.25,0,.6); dr=[]; B=bee.build(); eyes(B)
    for k in range(22): o=sphere(.045,W,"dr",2); q=LQ[int(r.integers(len(LQ)))]; dr.append((o,q[1],q[2],r.uniform(40.4,42.6),r.uniform(.5,.9)))
    bub=[]
    near=[q for q in LQ if abs(q[1])<1.5 and abs(q[2]-.35)<1.9]
    for k in range(320): o=sphere(1.,foam,"bu",2); q=near[int(r.integers(len(near)))]; a=r.uniform(0,6.28); d=.16*r.uniform(0,1)**.5; bub.append((o,q[1]+d*math.cos(a),q[2]+d*math.sin(a),r.uniform(42.05,43.0),r.uniform(.010,.034)))
    K=path([(40.5,-116,8,2.9,-.4,0,.75),(41.7,-92,3,2.05,.0,0,.45),(42.5,-78,2,1.75,.15,0,.35),(43.4,-66,4,2.3,.1,0,.35)])
    for f in F:
        t=f/FPS; wob.inputs["W"].default_value=t*2.6; wob.inputs["W"].keyframe_insert("default_value",frame=f)
        for q,x,z in LQ: sh.prop(q,"bad",ss(42.05+.12*abs(x-.2)+.10*abs(z-.4),42.75+.12*abs(x-.2)+.10*abs(z-.4),t),f); q.rotation_euler=(.10*math.sin(t*9+x*3),0,.10*math.sin(t*8+z*4)); q.keyframe_insert("rotation_euler",frame=f)
        for o,x,z,t0,d in dr: u=(t-t0)/d; g=min(1,max(0,u*2.5)); y=max(0,u-.4); sh.key(o,M4.Translation((x,-.06-.02*g,z-.14-5.5*y*y))@M4.Diagonal((g+.001,g+.001,g*(1.25+y*.8)+.001,1)) if u>0 and u<2 else GONE,f,True)
        for o,x,z,t0,rr in bub: u=lin(t0,t0+.22,t); w=1-ss(t0+.75,t0+.80,t); sh.key(o,M4.Translation((x,-.02-rr*.4,z))@S3(max(.001,rr*back(u,1.5)*w)),f,True)
        a=.5+.2*math.sin(t*3); sh.bee(B,frame((-.75+.10*math.sin(t*2),-FEET-.02,.95),(math.sin(a),0,math.cos(a)*-1),(0,-1,0)),pose(t,fold=1,head=(.30+.15*ss(42.2,42.5,t),.3*math.sin(t*7),0),ant=1.6),f)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(.05,-.05,.4),fst=1.6)
def deskfan():
    tq=pbr("tq",(.03,.55,.60),.3,0,.8); wh=pbr("bl",(.96,.96,.94),.35,0,.5); o=bpy.data.objects.new("fan",None); bpy.context.scene.collection.objects.link(o); sp=bpy.data.objects.new("spin",None); bpy.context.scene.collection.objects.link(sp); sp.parent=o
    ring=lambda r,z,th:tube([(r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,2*np.pi,48,endpoint=False)],th,tq,"ring",3,True)
    for r,z in((.40,0),(.40,.12),(.27,.14),(.14,.15),(.27,-.02)): ring(r,z,.011).parent=o
    for k in range(14): a=k*math.pi/7; tube([(.05*math.cos(a),.05*math.sin(a),.155),(.27*math.cos(a),.27*math.sin(a),.14),(.40*math.cos(a),.40*math.sin(a),.12),(.40*math.cos(a),.40*math.sin(a),0)],.006,tq,"wire",2).parent=o
    h=sphere(.075,tq,"hub",3); h.parent=o; h.location=(0,0,.06)
    for k in range(4):
        a=k*math.pi/2; vs=[];
        for i in range(7):
            u=i/6; r=.05+.32*u; w=.05+.15*math.sin(math.pi*min(1,u*.85+.1)); 
            for j in(-1,0,1): vs.append((r*math.cos(a)-j*w*math.sin(a),r*math.sin(a)+j*w*math.cos(a),.06+.05*j))
        fs=[(i*3+j,i*3+3+j,i*3+4+j,i*3+1+j) for i in range(6) for j in range(2)]; me=bpy.data.meshes.new("bl"); me.from_pydata(vs,[],fs); me.shade_smooth(); b=link("bl",me,wh); b.parent=sp
    st=tube([(0,-.05,.03),(0,-.42,.03),(0,-.55,.03)],.035,tq,"stem",4); st.parent=o; return o,sp
def N_(sh,F):
    w=hive_set(); box("shelf",16,2.4,.35,w,(0,-1.0,-2.02),.05); LQ,wob=comb_full(sh,5,4); 
    BS=[(bee.build(),-.15,-1.05,18,0),(bee.build(),-1.9,-.75,30,2),(bee.build(),1.65,-.80,6,4)]; [eyes(b) for b,*_ in BS]; fan,sp=deskfan(); r=rg(4); st=pbr("steam",(1,1,1),1.); st.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.16; ST=[(sphere(1.,st,"st",2),r.uniform(-1.8,1.8),r.uniform(-1.3,1.4),r.uniform(44.6,47.3),r.uniform(.06,.15),r.uniform(-.3,.3)) for _ in range(70)]
    Z0=-1.845+FEET; tf=44.38; te=45.75
    def mk(i):
        b,x,y,yaw,sd=BS[i]
        def body(t): tr=.010*math.sin(t*71+sd); return at((x,y,Z0+tr-.04),yaw=yaw+3*math.sin(t*2+sd),pitch=-4)
        def ps(t): return pose(t,fold=0 if i==0 else 1-ss(45.4+.15*i,45.65+.15*i,t),head=(.25,.12*math.sin(t*4+sd),0),seed=sd,bend=-.03)
        return b,body,ps
    MK=[mk(i) for i in range(3)]
    K=path([(43.3,-62,14,2.7,-.1,-1.0,-1.25),(44.4,-74,12,2.35,-.1,-1.0,-1.15),(45.6,-88,8,2.9,-.05,-.8,-.95),(46.6,-98,4,4.3,0,-.4,-.35),(47.7,-106,2,3.6,0,-.2,.05)])
    for f in F:
        t=f/FPS; wob.inputs["W"].default_value=t*(2.2-1.7*ss(45,47,t)); wob.inputs["W"].keyframe_insert("default_value",frame=f)
        for i,(b,body,ps) in enumerate(MK):
            on=(t<tf or t>te) if i==0 else t>45.65+.15*i; hd=(i==0 and tf<=t<=te); B0=body(t); sh.bee(b,B0,ps(t),f,hide=WING if on else ()); 
            if on: sh.wings(b,body,ps,f,1.0)
            for n in WING: b[n]["obj"].hide_render=hd; b[n]["obj"].keyframe_insert("hide_render",frame=f)
        b,body,ps=MK[0]; k=back(lin(tf,tf+.22,t),2.4)*(1-lin(te-.10,te,t)); m=body(t)@M4.Translation((-.12,0,.62)); p=m.translation; sh.key(fan,M4.Translation(p)@V((.10,1,.35)).to_track_quat("-Z","Y").to_matrix().to_4x4()@S3(max(.001,k*1.05)),f,True); sp.rotation_euler=(0,0,t*31); sp.keyframe_insert("rotation_euler",frame=f)
        for q,x,z in LQ: sh.prop(q,"thick",ss(45.0+.10*abs(x)+.12*max(0,z+1.7),46.3+.10*abs(x)+.12*max(0,z+1.7),t),f)
        for o,x,z,t0,rr,dx in ST: u=(t-t0)/1.1; sh.key(o,M4.Translation((x+dx*u,-.12-.35*u,z+1.1*u))@S3(rr*math.sin(math.pi*u)*(1+u)+.001) if 0<u<1 else GONE,f,True)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(0,-.95,-1.2) if t<45.8 else V((0,-.95,-1.2)).lerp(V((0,0,-.2)),ss(45.8,46.8,t)),fst=1.6)
def O_(sh,F):
    stage.world(rot=R(205)); su=stage.sun(az=-70,el=46); stage.table(); H=honey("jarhoney",(1.,.40,.0),.10,.05)
    for k,(x,y,z,s,tl,cl) in enumerate(((-9.5,4.6,.9,1.15,(.55,.50),(.97,.96,.93)),(-12,-1.5,2.4,1.2,(.15,.75),(.97,.36,.54)),(-13,11.5,3.4,1.3,(.70,.45),(.99,.74,.05)),(-7.5,12.5,1.9,1.1,(.85,.3),(.97,.36,.54)))): stage.daisy((x,y,z),s,tl,k,cl)
    J=lathe([(.02,.05),(1.25,.05),(1.38,.18),(1.40,.5),(1.40,2.35),(1.28,2.62),(1.12,2.74),(1.12,3.0)],None,"jar",72); gl=glass(); J.data.materials.append(gl); J.modifiers.new("s","SOLIDIFY").thickness=.05
    hn=lathe([(0,.10),(1.20,.10),(1.31,.2),(1.33,.5),(1.33,2.30),(1.20,2.34),(0,2.36)],H,"hn",72); wd=stage.wood("lid",(.72,.48,.26),(.48,.28,.12)); lid=lathe([(0,3.02),(1.20,3.02),(1.24,3.06),(1.24,3.34),(1.18,3.40),(0,3.40)],wd,"lid",72); strm=tube([(0,0,-1),(0,0,3),(0,0,8)],.13,H,"strm",6,radii=[.55,.8,1.2])
    B=bee.build(); eyes(B); K=path([(47.5,-56,12,6.4,.1,0,2.0),(48.4,-46,11,8.6,.55,-.3,1.45),(49.3,-34,12,9.0,.6,-.3,1.4),(50.3,-14,13,8.4,.6,-.3,1.4)])
    def body(t): return at((2.15,-.95,FEET+.03*abs(math.sin(t*9))),yaw=150+8*math.sin(t*3))
    for f in F:
        t=f/FPS; fl=ss(47.2,48.45,t); sh.key(hn,M4.Diagonal((1,1,max(.02,.12+.88*fl),1)),f,True); k=1-ss(48.38,48.55,t); sh.key(strm,M4.Translation((.05*math.sin(t*11),.05*math.cos(t*9),0))@M4.Diagonal((k+.001,k+.001,1,1)),f,True)
        w=lin(48.50,48.75,t); sh.key(lid,M4.Translation((0,0,4.5*(1-w*w)+(.10*max(0,1-((t-48.83)/.08)**2) if t>48.75 else 0))) ,f)
        a=ss(48.85,50.4,t)*360*2.2; e=46+14*math.sin(math.radians(a)*1.0); az_=math.radians(-70+a); el_=math.radians(max(14,e)); v=V((math.cos(el_)*math.cos(az_),math.cos(el_)*math.sin(az_),math.sin(el_))); q=v.to_track_quat("Z","Y"); su.rotation_mode="QUATERNION"; sh.key(su,q.to_matrix().to_4x4(),f)
        sh.bee(B,body(t),pose(t,fold=1,head=(.45,.2*math.sin(t*5),0),ant=1.4),f); az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(1.0,-.9,1.2),sh=shake(t,[(48.75,.04)]),fst=2.)
def P_(sh,F):
    stage.world(rot=R(150)); stage.sun(az=-60,el=50); stage.daisy((0,0,0),1.75,(0,0),5,(.97,.96,.93))
    for k,(x,y,z,s,tl,cl) in enumerate(((-3.6,4.4,-.9,1.5,(.35,.1),(.97,.36,.54)),(4.6,4.0,-.4,1.5,(.3,-.2),(.99,.74,.05)),(1.0,8.5,.3,1.7,(.5,.0),(.42,.36,.95)),(-6.5,8,.4,1.8,(.4,.2),(.97,.36,.54)),(7.5,9,.6,1.8,(.4,-.2),(.42,.36,.95)))): stage.daisy((x,y,z),s,tl,20+k,cl)
    B=bee.build(); eyes(B); FU=bee.fur(B); r=rg(6); CO=[pbr(f"c{k}",c,.5) for k,c in enumerate(((.95,.10,.25),(1,.75,.05),(.10,.55,.90),(.25,.75,.25),(.98,.98,.95)))]; cf=[]
    for k in range(110): me=bpy.data.meshes.new("cf"); a,b=.045,.028; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,.01),(-a,b,.01)],[],[(0,1,2,3)]); o=link("cf",me,CO[k%5]); cf.append((o,r.uniform(-1.6,1.6),r.uniform(-1.8,1.4),r.uniform(50.3,51.4),r.uniform(1.4,2.6),V(r.normal(size=3)).normalized(),r.uniform(5,14),r.uniform(1.4,2.4)))
    X=lambda n:B[n]["pivot"].x+B[n]["center"].x
    def body(t): return at((0,0,.34+FEET+.05*math.exp(-max(0,t-52.2)*6)*math.sin(max(0,t-52.2)*28)),yaw=-10+5*math.sin(t*2))
    def ps(t): fl=ss(51.9,52.1,t); return pose(t,fold=1-fl,beat=.5*fl*math.sin(t*40),head=(.30,.15*math.sin(t*5),0),ant=1.4)
    st=lambda n:50.62+1.25*min(1,max(0,(X(n)+.42)/.80))
    K=path([(50.2,-14,9,2.3,.12,0,.76),(51.2,-38,10,2.15,.06,0,.76),(52.0,-62,11,2.25,-.02,0,.76),(52.9,-72,13,2.7,-.02,0,.80)])
    for f in F:
        t=f/FPS; sh.bee(B,body(t),ps(t),f,fur={k:v for k,v in FU.items()})
        for n in B: sh.prop(B[n]["obj"],"skin",ss(st(n)-.05,st(n)+.35,t),f)
        for o,x,y,t0,v,ax,sp,up in cf: u=max(0,t-t0+.1); sh.key(o,M4.Translation((x+.15*math.sin(t*3+x*5),y,2.9+up*.4-v*u*.75))@Q(ax,sp*t).to_matrix().to_4x4(),f)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=body(t)@V((-.2,0,0)),fst=1.4)
    def hook(t):
        for n in FU: bee.grow(FU,n,back(lin(st(n)+.12,st(n)+.62,t),1.2))
    return hook
def golden(n=22,rad=30,fl=150,seed=4):
    """sunset field with real bees far away; returns the main bee, its fur, the crowd"""
    stage.world_sun(0.,.80); fill(-128,24,3.6); field(fl,seed,60,1.5,3.0,False); SN=crowd(3,.12,1.,0.,1.); B=bee.build(); real(B); FU=bee.fur(B); r=rg(seed+1); C_=[]
    for k in range(n): o=copy(SN[k%3]); C_.append((o,V((r.uniform(7,rad),r.uniform(-9,9),r.uniform(1.6,8.5))),r.uniform(0,6.3),r.uniform(-60,60),r.uniform(.6,1.4)))
    return B,FU,C_
def swarm(sh,C_,t,f,off=V((0,0,0)),yaw=0): 
    for o,p,ph,y,sp in C_: q=p+off+V((.8*math.sin(t*sp+ph),.9*math.sin(t*sp*1.3+ph*2),.5*math.sin(t*sp*1.7+ph))); sh.key(o,at(q,yaw=yaw+y+40*math.sin(t*sp+ph),pitch=8*math.sin(t*2+ph),roll=14*math.sin(t*sp*1.4+ph)),f)
def full(FU): 
    for n in FU: bee.grow(FU,n,1.)
def Q_(sh,F):
    B,FU,C_=golden(); full(FU); T0=52.8
    def body(t): u=t-T0; return at((.55*u,.9*math.sin(u*.9)-.2,2.9+.45*u+.10*math.sin(t*5)),yaw=62-30*ss(1.4,3.,u)+8*math.sin(t*2),pitch=8+4*math.sin(t*3),roll=8*math.sin(t*2.3))
    def ps(t): return pose(t,fold=0,hang=1.,head=(.0,.15*math.sin(t*3),0))
    K=path([(52.75,-146,-8,1.75,0,0,.05),(53.8,-160,-6,2.1,0,0,.05),(54.7,-172,-3,3.6,.2,0,-.05),(56.1,-184,2,6.6,.8,0,-.25)])
    for f in F: t=f/FPS; b=body(t); sh.bee(B,b,ps(t),f,fur=FU,hide=WING); sh.wings(B,body,ps,f,.95); swarm(sh,C_,t,f,V((2,0,1.2))); az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,b.translation+V((x,y,z)),focus=b.translation,fst=1.4)
def R1_(sh,F):
    B,FU,C_=golden(14,34,230,8); full(FU); T0=56.05
    def body(t): u=t-T0; return at((1.0+.25*math.sin(u*.7),2.05*u-5.0,2.15+.28*math.sin(u*1.9)),yaw=90+12*math.cos(u*1.6),pitch=5*math.cos(u*1.9),roll=-9*math.sin(u*1.6))
    def ps(t): return pose(t,fold=0,hang=1.,head=(.02,.12*math.sin(t*2.2),0))
    K=path([(56,-158,-2,2.6,0,.25,.02),(58,-176,1,2.2,0,.1,.0),(60,-200,3,2.7,0,-.1,.0),(61.6,-216,8,3.6,.2,-.1,-.05)])
    for f in F: t=f/FPS; b=body(t); sh.bee(B,b,ps(t),f,fur=FU,hide=WING); sh.wings(B,body,ps,f,.95); swarm(sh,C_,t,f,V((4,2.05*(t-T0)-5,0))); az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,b.translation+V((x,y,z)),focus=b.translation,fst=1.4)
def hangcomb(w=1.6,h=1.5,seed=0):
    """wild comb: a hanging half disc of cells, both sides, golden"""
    vs=[];fs=[]; m=wax("wild",(.92,.55,.13),.05); me=hexcell(.30,.03); r=rg(seed); V0=np.array([v.co for v in me.vertices])*np.array((.62,1,.62)); F0=[tuple(p.vertices) for p in me.polygons]
    for x,z in comb_pos(12,24):
        x,z=x*.62,z*.62
        if z>0 or (x/w)**2+(z/h)**2>1+.06*math.sin(x*9): continue
        y=.05*math.sin(x*2.1)+.03*r.normal()
        for s in(1,-1): b=len(vs); vs+=[(p[0]+x,s*(p[1]-.30)+y,p[2]+z) for p in V0]; fs+=[tuple(b+i for i in q) for q in F0]
    M=bpy.data.meshes.new("wild"); M.from_pydata(vs,[],fs); return link("wild",M,m)
def rock_mat():
    m=bpy.data.materials.new("rock"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; g=N(nt,"ShaderNodeNewGeometry"); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=.55; n.inputs["Detail"].default_value=9; n.inputs["Roughness"].default_value=.65; L(g.outputs["Position"],n.inputs["Vector"]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.35; e[0].color=(.16,.10,.075,1); e[1].position=.66; e[1].color=(.55,.38,.27,1); L(n.outputs["Fac"],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.9; bp=N(nt,"ShaderNodeBump",i0=.9); bp.inputs["Distance"].default_value=.35; L(n.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
def fbm(x,y,sd,o=6,ridge=False):
    z=np.zeros_like(x); a=1.
    for k in range(o):
        G=rg(sd+k).normal(size=(64,64)); u,v=x%64,y%64; i,j=u.astype(int),v.astype(int); fu,fv=u-i,v-j; fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv); q=(G[i,j]*(1-fu)+G[(i+1)%64,j]*fu)*(1-fv)+(G[i,(j+1)%64]*(1-fu)+G[(i+1)%64,(j+1)%64]*fu)*fv; z+=a*((1-np.abs(q))*1.1 if ridge else q); x=x*2.03+7; y=y*2.03+3; a*=.5
    return z
def gridmesh(X,Y,Z,mat,name): a,b=X.shape; i=np.arange(a*b).reshape(a,b); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],q.tolist()); me.shade_smooth(); return link(name,me,mat)
def main_and(sh,F,B,FU,body,C_,K,off,tgt,fst=1.8,A=.95):
    def ps(t): return pose(t,fold=0,hang=1.,head=(.02,.12*math.sin(t*2.2),0))
    for f in F: t=f/FPS; b=body(t); sh.bee(B,b,ps(t),f,fur=FU,hide=WING); sh.wings(B,body,ps,f,A); swarm(sh,C_,t,f,off); az,el,d,x,y,z=K(t); k=tgt(t); sh.camera(f,az,el,d,V((x,y,z)).lerp(b.translation,k),focus=b.translation,fst=fst)
def cast(n,box_,seed):
    SN=crowd(3,.12,1.,0.,1.); B=bee.build(); real(B); FU=bee.fur(B); full(FU); r=rg(seed); (x0,x1),(y0,y1),(z0,z1)=box_; return B,FU,[(copy(SN[k%3]),V((r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(z0,z1))),r.uniform(0,6.3),r.uniform(-180,180),r.uniform(.8,1.8)) for k in range(n)]
def R2_(sh,F):
    stage.world_sun(R(118),.85); fill(-140,30,2.6); rk=rock_mat(); y=np.linspace(-26,2.9,150); z=np.linspace(-14,30,190); Y,Z=np.meshgrid(y,z); X=7+1.5*fbm(Y/6+3,Z/6,3,6)+2.2*fbm(Y/16,Z/13+5,11,3); X-=3.4*np.exp(-((Z-6.2-.6*np.sin(Y/4))/1.5)**2)*(1-np.exp(-((Y+30)/20)**2)); X+=np.clip(Z-15,0,99)*.55; gridmesh(X,Y,Z,rk,"cliff")
    a=np.linspace(.05,1.75,420); q=np.linspace(45,430,250); Am,Rm=np.meshgrid(a,q); X_,Y_=Rm*np.cos(Am),Rm*np.sin(Am); h=np.clip(fbm(X_/120+5,Y_/120+9,31,5,True)/2.05,0,1.2); env=np.clip((Rm-95)/170,0,1)**.8; m=bpy.data.materials.new("mt"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=1.; g=N(nt,"ShaderNodeNewGeometry"); sp=N(nt,"ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"],sp.inputs[0]); no=N(nt,"ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"],no.inputs[0]); hz=N(nt,"ShaderNodeMapRange",i1=22,i2=62); nt.links.new(sp.outputs[2],hz.inputs[0]); st=N(nt,"ShaderNodeMapRange",i1=.45,i2=.75); nt.links.new(no.outputs[2],st.inputs[0]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); nt.links.new(hz.outputs[0],mu.inputs[0]); nt.links.new(st.outputs[0],mu.inputs[1]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[6].default_value=(.20,.12,.10,1); mx.inputs[7].default_value=(.95,.90,.90,1); nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    cd=N(nt,"ShaderNodeCameraData"); hh=N(nt,"ShaderNodeMapRange",i1=90,i2=520,i3=.12,i4=.72); nt.links.new(cd.outputs["View Distance"],hh.inputs[0]); em=N(nt,"ShaderNodeEmission"); em.inputs[0].default_value=(.95,.50,.36,1); em.inputs[1].default_value=.75; ms=N(nt,"ShaderNodeMixShader"); nt.links.new(hh.outputs[0],ms.inputs[0]); nt.links.new(b.outputs[0],ms.inputs[1]); nt.links.new(em.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],nt.nodes["Material Output"].inputs[0]); gridmesh(X_,Y_,-26+h**2.4*112*env,m,"mt")
    for k,(yy,s) in enumerate(((-4.4,1.0),(-.6,1.45))): o=hangcomb(1.6,1.7,k); o.location=(3.5+.15*k,yy,5.3); o.rotation_euler=(0,0,R(82)); o.scale=(s,)*3
    B,FU,C_=cast(18,((.5,4.2),(-5,7),(1.5,7.5)),5); body=lambda t:at((-1.2+.5*(t-61.5),-2.2+1.35*(t-61.5),3.2+.22*math.sin(t*2.4)),yaw=62+10*math.sin(t*2),pitch=6,roll=8*math.sin(t*1.7))
    main_and(sh,F,B,FU,body,C_,path([(61.4,-128,4,3.4,1.2,0,3.6),(62.6,-140,0,6.0,1.6,.8,4.2),(64.1,-158,-4,9.0,2.4,2.0,4.8)]),V((0,0,0)),lambda t:.75-.45*ss(61.5,63,t))
def leaves(P,sz,mat,seed=0,name="leaves"):
    r=rg(seed); n=len(P); T=np.array([(0,-.10,0),(.42,-.32,.05),(.62,.10,.10),(.30,.42,.04),(0,1.,-.10),(-.30,.42,.04),(-.62,.10,.10),(-.42,-.32,.05)]); F0=[(0,1,2,3),(0,3,4),(0,4,5),(0,5,6,7)]; q=r.normal(size=(n,4)); q/=np.linalg.norm(q,axis=1)[:,None]; w,x,y,z=q.T; M=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(n,3,3); s=sz*r.uniform(.7,1.25,(n,1,1)); vs=(np.einsum("nij,kj->nki",M,T)*s+np.array(P)[:,None]).reshape(-1,3); fs=[tuple(8*i+k for k in f) for i in range(n) for f in F0]; me=bpy.data.meshes.new(name); me.from_pydata(vs.tolist(),[],fs); return link(name,me,mat)
def leafmat(c=(.20,.42,.06)): m=pbr("leaf",c,.5); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(.45,.42,.05,1); b.inputs["Emission Strength"].default_value=.13; return m
def R3_(sh,F):
    stage.world_sun(R(-62),.85); fill(-165,28,2.8); field(110,14,60,1.5,6.,False); bk=rock_mat(); bk.name="bark"; r=rg(3); n=40;m=30; vs=[];fs=[]
    for i in range(n):
        z=-7+20*i/(n-1); 
        for j in range(m): a=2*np.pi*j/m; q=1.7+1.6*math.exp(-(z+7)/2.4)+.22*math.sin(a*7+z*.4)+.12*math.sin(a*13-z*.7); vs.append((5.5+q*math.cos(a)+.35*math.sin(z/5),2.6+q*math.sin(a),z))
    fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]; me=bpy.data.meshes.new("trunk"); me.from_pydata(vs,[],fs); me.shade_smooth(); link("trunk",me,bk)
    br=[[(5.2,2.0,4.6),(3.6,.4,5.5),(1.6,-1.6,5.8),(-.8,-3.6,6.3),(-3,-5.2,7.2)],[(5.5,3.5,6.2),(4.4,5.6,7.2),(2.5,8.0,7.9),(.5,10.5,9)],[(5.3,2.4,8.2),(3.0,2.0,10),(0,1.4,11.2),(-3,.5,12)],[(1.6,-1.6,5.8),(1.9,-3.6,6.8),(2.4,-6,7.6)]]; P=[]
    for b in br:
        tube(b,.34,bk,"branch",5,radii=[1.4,1.1,.85,.6,.3][:len(b)]); pt=np.array(b)
        for k in range(620): i=r.integers(1,len(b)); u=r.uniform(); c=pt[i-1]*(1-u)+pt[i]*u; P.append(c+r.normal(size=3)*np.array((1.0,1.0,.62))+np.array((0,0,.75)))
    leaves(P,.42,leafmat(),2); o=hangcomb(1.5,1.7,3); o.location=(2.15,-1.0,5.40); o.rotation_euler=(0,0,R(52)); o.scale=(1.15,)*3; o=hangcomb(1.1,1.2,5); o.location=(3.4,.25,5.2); o.rotation_euler=(0,0,R(50))
    B,FU,C_=cast(14,((.8,3.6),(-3.5,2.),(2.6,6.0)),6); body=lambda t:at((-1.6+.75*(t-64),-2.9+.75*(t-64),3.5+.22*math.sin(t*2.6)),yaw=42+10*math.sin(t*2),pitch=7,roll=8*math.sin(t*1.9))
    main_and(sh,F,B,FU,body,C_,path([(63.9,-176,-4,3.6,1.0,-1.2,4.0),(65,-164,-7,6.0,1.4,-1.2,4.2),(66.4,-150,-9,8.2,1.6,-1.0,4.4)]),V((0,0,0)),lambda t:.75-.5*ss(64,65.2,t))
def R4_(sh,F):
    stage.world_sun(R(-48),.9); fill(-170,14,5.0); field(130,17,60,1.5,5.,False); w=stage.wood("post",(.62,.36,.17),(.34,.17,.07)); r=rg(9); P=[]; FP=[]
    for y in(-3.4,3.4):
        for x in(-3,4,11,18): box("post",.42,.42,16,w,(x,y,0),.04)
        box("rail",26,.38,.5,w,(7,y,7.9),.04)
        for z in(1.2,3.4,5.6): box("lath",26,.10,.24,w,(7,y,z),.02)
    for x in np.arange(-4.5,20,1.55): box("raft",.24,8.6,.42,w,(x,0,8.3),.03)
    for y in np.arange(-2.4,2.6,1.6): box("raf2",25,.14,.18,w,(7,y,8.6),.02)
    for k in range(2100): s=r.choice((-1,1)); q=r.uniform(); P.append((r.uniform(-4,19),s*(3.4+.35*r.normal()),7.6-4.4*r.uniform()**1.7+.4*r.normal()) if q<.72 else (r.uniform(-4,19),r.choice((-1,1))*r.uniform(1.6,4.2),8.7+.35*r.normal()))
    leaves(P,.44,leafmat((.18,.40,.06)),4); ks=[]
    for i,c in enumerate(((.97,.36,.54),(.99,.74,.05))): o=stage.daisy((0,0,-500),1,(0,0),70+i,c); ks.append(o)
    for k in range(46): s=(-1,1)[k%2]; o=ks[k%2]; e=o.copy(); bpy.context.scene.collection.objects.link(e); e.location=(r.uniform(-3,17),s*3.0,r.uniform(3.4,8.2)); e.scale=(.42,)*3; e.rotation_euler=(s*1.2+r.normal()*.3,-.9+r.normal()*.3,0); d=o.children[0].copy() if "disc" in o.children[0].name else o.children[1].copy(); bpy.context.scene.collection.objects.link(d); d.parent=e
    for k,(x,y,s) in enumerate(((3.1,-.7,1.05),(6.2,1.0,1.25),(9.3,-.9,1.15))): o=hangcomb(1.3,1.5,k+2); o.location=(x,y,8.05); o.rotation_euler=(0,0,R(74)); o.scale=(s,)*3
    B,FU,C_=cast(15,((3,14),(-2.6,2.6),(3.6,7.4)),7); body=lambda t:at((-2.4+1.75*(t-66.3),.5*math.sin((t-66.3)*1.3),4.7+.35*(t-66.3)*.4+.2*math.sin(t*2.4)),yaw=0+16*math.cos((t-66.3)*1.3),pitch=6,roll=-10*math.sin((t-66.3)*1.3))
    main_and(sh,F,B,FU,body,C_,path([(66.2,-158,-6,2.6,0,0,5),(67.6,-172,-8,3.0,0,0,5),(69.2,-186,-5,4.2,1,0,5.2),(70.5,-180,-2,7.0,2,0,5.4)]),V((0,0,0)),lambda t:1.-.25*ss(68.5,70.4,t))
