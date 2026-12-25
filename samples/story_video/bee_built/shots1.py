"""Shots B to H. Every function: f(sh,F) builds the scene, keys the frames F and returns a per-frame hook or None."""
from common import *; import json
LN=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"audio/lines.json"))); rg=np.random.default_rng
def table_set(rot=205,az=-70,el=46,flowers=1,clip=None):
    stage.world(rot=R(rot)); stage.sun(az=az,el=el); stage.table()
    if flowers:
        for k,(x,y,z,sc,tl,cl) in enumerate(((-9.5,4.6,.9,1.15,(.55,.50),(.97,.96,.93)),(-12,-1.5,2.4,1.2,(.15,.75),(.97,.96,.93)),(-13,11.5,3.4,1.3,(.70,.45),(.96,.45,.58)),(-15,3.2,4.6,1.25,(.4,.7),(.99,.80,.10)),(-7.5,12.5,1.9,1.1,(.85,.3),(.97,.96,.93)),(-3,15,2.8,1.2,(.9,.1),(.99,.80,.10)),(2.5,11,1.6,1.2,(.8,-.1),(.96,.45,.58)),(8,14,2.6,1.2,(.8,-.3),(.97,.96,.93)))): stage.daisy((x,y,z),sc,tl,k,cl)
    if clip: c=stage.clip(); c.location=clip; c.rotation_euler=(0,0,.7)
def B_(sh,F):
    table_set(clip=(1.6,1.4,.06)); B=bee.build(); r=rg(3); P=[]
    pol=pbr("pollen",(1,.72,.08),.6); pet=pbr("pet",(.97,.55,.66),.5)
    for k in range(64):
        o=sphere(r.uniform(.018,.05),pol if k%3 else pet,sub=1); a=r.uniform(0,2*np.pi); d=r.uniform(.35,1.7); P.append((o,V((d*math.cos(a),d*math.sin(a),.03)),V((math.cos(a),math.sin(a),0)),r.uniform(1.6,4.2),r.uniform(.6,2.4),r.uniform(.4,1.)))
    t1,t2=9.25,9.85
    def body(t):
        u=max(0,t-t2); tr=.018*math.sin(t*83)*ss(9.0,9.5,t); up=1.15*u*u+.25*u; return at((.25*u*u,.05*math.sin(t*5)*min(1,u),FEET-.07*ss(9.3,9.7,t)*(1-ss(0,.12,u))+tr+up),yaw=-12+22*u*.5,pitch=6*ss(0,.4,u)+8*math.sin(t*6)*ss(0,.5,u)*.4,roll=5*math.sin(t*4.4)*min(1,u))
    def ps(t): u=max(0,t-t2); return pose(t,fold=1-ss(8.5,8.75,t),beat=(.65*math.sin((t-8.6)*22) if 8.6<t<t1 else 0),hang=ss(0,.35,u),head=(.26-.2*ss(0,.4,u),0,0))
    K=path([(8.45,-58,7,2.6,.05,0,.42),(9.3,-34,9,2.15,.1,0,.46),(9.85,-22,7,2.1,.1,0,.48),(10.5,-8,-6,2.5,.15,0,.30),(11.6,24,-20,2.7,.1,0,.10)])
    for f in F:
        t=f/FPS; fast=t>=t1; sh.bee(B,body(t),ps(t),f,hide=WING if fast else ()); 
        if fast: sh.wings(B,body,ps,f,.95*ss(t1-.01,t1+.2,t)+.12)
        for o,p,d,sp,up,dl in P: w=max(0,t-9.45-dl*.35); e=1-math.exp(-w*2.2); sh.key(o,M4.Translation(p+d*sp*e+V((0,0,up*e*(1.1-.35*w)+.0))),f)
        az,el,d,x,y,z=K(t); b=body(t).translation; k=ss(9.9,10.3,t); sh.camera(f,az,el,d,V((x,y,z)).lerp(b+V((0,0,-.12)),k),focus=b,sh=shake(t,[(9.85,.02)]))
def striped(r=.042):
    m=bpy.data.materials.new("straw"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"],sp.inputs[0]); a=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=9.); nt.links.new(sp.outputs[0],a.inputs[0]); c=N(nt,"ShaderNodeMath",operation="ADD"); nt.links.new(a.outputs[0],c.inputs[0]); nt.links.new(sp.outputs[1],c.inputs[1]); fr=N(nt,"ShaderNodeMath",operation="FRACT"); nt.links.new(c.outputs[0],fr.inputs[0]); g=N(nt,"ShaderNodeMath",operation="GREATER_THAN",i1=.5); nt.links.new(fr.outputs[0],g.inputs[0])
    mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[6].default_value=(.95,.94,.92,1); mx.inputs[7].default_value=(.86,.03,.05,1); nt.links.new(g.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.3; b.inputs["Coat Weight"].default_value=.5; return m
def C_(sh,F):
    stage.world(rot=R(150)); stage.sun(az=-60,el=50); fl=stage.daisy((0,0,0),1.75,(0,0),5,(.97,.50,.63))
    for k,(x,y,z,s,tl,cl) in enumerate(((-3.6,4.4,-.9,1.5,(.35,.1),(.97,.96,.93)),(4.6,4.0,-.4,1.5,(.3,-.2),(.99,.80,.10)),(1.0,8.5,.3,1.7,(.5,.0),(.97,.96,.93)),(-6.5,8,.4,1.8,(.4,.2),(.97,.50,.63)),(7.5,9,.6,1.8,(.4,-.2),(.97,.50,.63)),(-3,-4.5,-2.2,1.5,(-.2,.1),(.97,.96,.93)))): stage.daisy((x,y,z),s,tl,20+k,cl)
    B=bee.build(); H=honey(); drop=sphere(.20,H,"drop",4); st=tube([(0,0,0),(.05,0,.12),(.16,0,.36),(.215,0,.455),(.28,0,.50),(.36,0,.47),(.42,0,.38),(.58,0,.05),(.63,0,-.05)],.040,striped(),"straw"); X0,Z0=-1.05,.47; tl=12.82
    def body(t):
        u=ss(12.35,tl,t); h=V((-1.55+.10*math.sin(t*4.1),.12*math.sin(t*3.3),1.75-.45*lin(11.5,12.4,t)+.09*math.sin(t*9))); g=V((X0,0,Z0)); p=h.lerp(g,u); q=.05*math.exp(-max(0,t-tl)*9)*math.sin(max(0,t-tl)*30); sip=.012*math.sin(t*26)*ss(13.95,14.05,t); return at((p.x,p.y,p.z-q+sip),yaw=10*(1-u)*math.sin(t*3),pitch=(-10*lin(11.5,12.4,t)+6*math.sin(t*5))*(1-u),roll=(9*math.sin(t*6.2))*(1-u))
    def ps(t): u=ss(12.4,tl,t); return pose(t,fold=ss(12.75,13.0,t),hang=1-u,head=(.05+.16*u-.10*ss(13.6,13.9,t),0,0),ant=1.2)
    K=path([(11.4,-70,2,3.4,-1.35,0,1.45),(12.3,-84,3,3.1,-1.4,0,1.25),(12.85,-78,8,2.8,-.62,0,.66),(13.6,-68,11,2.6,-.38,0,.62),(14.7,-50,13,2.25,-.30,0,.58)])
    for f in F:
        t=f/FPS; fast=t<12.9; L=ps(t); sh.bee(B,body(t),L,f,hide=WING if fast else ())
        if fast: sh.wings(B,body,ps,f,.95*(1-.5*ss(12.5,12.9,t)))
        w=back((t-13.42)/.36,1.2) if t>13.42 else 0; m=body(t)@V((-.462,0,-.105)); sh.key(st,M4.Translation(m+V((1.9,-.5,1.2))*(1-w))@Q((.2,1,.3),4.5*(1-w)).to_matrix().to_4x4(),f)
        dr=1-.86*ss(13.95,14.6,t); sh.key(drop,M4.Translation((X0+1.05+.0,0,.385+.10*dr))@M4.Diagonal((dr,dr,dr*.86,1)),f,True)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=body(t)@V((-.25,0,0)),sh=shake(t,[(tl,.02),(13.78,.012)]))
def bag():
    """paper shopping bag, open at the top, two rope handles; 0.17 x 0.10 x 0.20, base at z=0"""
    w,d,h=.085,.05,.20; vs=[];fs=[]; 
    for z,k in((0,1.),(h,1.06)): vs+=[(-w*k,-d*k,z),(w*k,-d*k,z),(w*k,d*k,z),(-w*k,d*k,z)]
    fs=[(0,1,2,3),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; me=bpy.data.meshes.new("bag"); me.from_pydata(vs,[],fs); m=pbr("bag",(.03,.30,.85),.5); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.88; o=link("bag",me,m); so=o.modifiers.new("s","SOLIDIFY"); so.thickness=.006
    white=pbr("rope",(.97,.97,.95),.5); H=[]
    for s in(-1,1): H.append(tube([(-.045,s*d*1.06,h-.01),(-.040,s*d*1.06,h+.05),(-.02,s*d*1.06,h+.085),(.02,s*d*1.06,h+.085),(.040,s*d*1.06,h+.05),(.045,s*d*1.06,h-.01)],.006,white)); H[-1].parent=o
    return o
def D_(sh,F):
    table_set(rot=230,az=-62,el=50); B=bee.build(); H=honey(glow=.35); pink=pbr("gut",(.90,.20,.24),.35,0,.5); pink.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.55
    J=lathe([(0.02,0),(.30,0),(.33,.03),(.33,.62),(.27,.70),(.27,.78)],None,"jar"); gl=glass(lo=.08,hi=.9); J.data.materials.append(gl); J.location=(1.12,.10,0); so=J.modifiers.new("s","SOLIDIFY"); so.thickness=.02
    gut=tube([(-.40,0,-.08),(-.30,0,-.02),(-.12,0,.0),(.0,0,.0),(.06,0,.0)],.016,pink,"eso"); mid=tube([(.10,0,.0),(.16,.015,.01),(.22,-.02,.0),(.28,.02,-.03),(.33,-.01,-.06),(.38,0,-.09)],.075,pink,"mid",6,radii=[.35,.8,1,1,.85,.4])
    flow=[sphere(.024,H,sub=2) for _ in range(16)]; gold=tube([(.12,0,.0),(.17,.013,.01),(.22,-.018,.0),(.28,.018,-.03),(.33,-.01,-.06),(.365,0,-.085)],.060,H,"gold",6,radii=[.35,.8,1,1,.85,.4]); r=rg(5); bub=[(sphere(r.uniform(.008,.02),pbr("b",(1,.9,.75),.2),sub=1),r.uniform(.13,.36),r.uniform(0,6),r.uniform(15.4,16.2)) for _ in range(26)]
    bg=bag(); hon=box("fill",.165,.095,.17,H,(0,0,0),.006); hon.data.transform(M4.Translation((0,0,.085))); 
    ESO=[V(p) for p in((-.40,0,-.08),(-.30,0,-.02),(-.12,0,.0),(.0,0,.0),(.10,0,.0))]
    def eso(u): u=min(.9999,max(0,u))*4; i=int(u); return ESO[i].lerp(ESO[i+1],u-i)
    def body(t): return at((-.08,0,FEET+.012*math.sin(t*4)-.05*math.exp(-max(0,t-18.78)*8)*math.sin(max(0,t-18.78)*26)*(t>18.78)),yaw=6*math.sin(t*1.7))
    def ps(t): look=ss(16.3,16.6,t)*(1-ss(17.6,17.9,t)); L=pose(t,fold=0.,beat=1.15*ss(14.5,14.85,t)+.04*math.sin(t*9),head=(.26-.35*look,0,.10*look),bend=-.02); return L
    K=path([(14.45,-60,6,2.9,.05,0,.44),(15.1,-80,4,2.3,-.02,0,.38),(16.1,-94,3,1.95,-.16,0,.37),(16.9,-74,6,2.95,.35,0,.44),(17.8,-86,5,2.15,-.06,0,.42),(18.8,-100,7,1.65,-.18,0,.41),(20.5,-72,9,1.30,-.20,0,.38)])
    for f in F:
        t=f/FPS; b=body(t); sh.bee(B,b,ps(t),f); xr=ss(14.62,15.0,t)
        for n in B: 
            if n[:4]!="wing": sh.prop(B[n]["obj"],"xray",xr*(1. if n[:3] in("abd","tho","sti") else .94 if n[:4] in("leg2","leg3") and n[4]=="L" else .5 if n=="head" else 0),f)
        g=ss(14.75,15.05,t); Z=lambda k:b@M4.Diagonal((k,k,k,1))
        sh.key(gut,b@M4.Diagonal((1,g+.001,g+.001,1)),f,True); sh.key(mid,b@M4.Diagonal((1,g+.001,g+.001,1)),f,True)
        for i,o in enumerate(flow):
            a,c=(14.95+i*.045,15.42+i*.045); b1,c1=(19.0+i*.05,19.42+i*.05); u=lin(a,c,t) if t<17.5 else lin(b1,c1,t); on=0<u<1; p=eso(u) if t<17.5 or u<.75 else V((.03,0,.0)).lerp(V((.085,0,-.02)),(u-.75)*4); sh.key(o,b@M4.Translation(p)@M4.Diagonal((1,1,1,1) if on else (.001,.001,.001,1)),f,True)
        k=ss(15.2,15.7,t)*(1-ss(15.85,16.55,t)); wob=1+.05*math.sin(t*21); sh.key(gold,b@M4.Translation((.24,0,-.02))@M4.Diagonal((.4+.6*k if k>.01 else .001,max(.001,k)*wob,max(.001,k)/wob,1))@M4.Translation((-.24,0,.02)),f,True)
        for o,x,ph,ta in bub: u=lin(ta,ta+.5,t); sh.key(o,b@M4.Translation((x,.03*math.sin(ph),-.03+.10*u))@M4.Diagonal(((math.sin(math.pi*u)+.001),)*3+(1,)),f,True)
        w=lin(18.22,18.78,t); fall=w*w; sw=.12*math.exp(-max(0,t-18.78)*7)*math.sin(max(0,t-18.78)*30); up=M4.Rotation(math.pi,4,"X") if False else M4.Identity(4); vis=1 if t>18.1 else .001
        pos=b@V((.085,0,-.080)); m=M4.Translation(pos+V((0,-.0,2.0*(1-fall))))@Q((0,1,0),(1-fall)*2.6).to_matrix().to_4x4()@M4.Diagonal((.9*vis*(1+sw),.9*vis,.9*vis*(1-sw),1)); sh.key(bg,m,f,True); 
        for c in bg.children: pass
        fl=ss(19.35,20.25,t); sh.key(hon,m@M4.Diagonal((1,1,max(.001,fl*1.16),1)),f,True)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(b@V((.05,0,0))) if t<16.3 or t>17.7 else (0.4,0,.4),sh=shake(t,[(18.78,.012)]))
def field(n=150,seed=1,rad=70,scale=1.6,near=2.5,ground=True):
    """a meadow seen from bee height: three flower kinds, linked copies"""
    r=rg(seed); ks=[]
    for i,c in enumerate(((.42,.36,.95),(.99,.74,.05),(.97,.36,.54))): o=stage.daisy((0,0,-500),1,(0,0),40+i,c); ks.append([o]+list(o.children))
    g=pbr("grass",(.07,.20,.02),1.); gp=box("ground",400,400,.2,g,(0,0,-6.5),.01) if ground else None
    for k in range(n):
        a=r.uniform(0,2*np.pi); d=near+rad*r.uniform(0,1)**1.7; K=ks[r.choice(3,p=(.36,.32,.32))]; e=bpy.data.objects.new("e",None); bpy.context.scene.collection.objects.link(e); e.location=(d*math.cos(a),d*math.sin(a),r.uniform(-1.6,.8)-.0); e.scale=(scale*r.uniform(.8,1.2),)*3; e.rotation_euler=(r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(0,6))
        for j,o in enumerate(K):
            c=o.copy(); bpy.context.scene.collection.objects.link(c); c.parent=e if j==0 else c.parent; 
            if j==0: c.location=(0,0,0); c.rotation_euler=(0,0,0); c.scale=(1,1,1); root=c
            else: c.parent=root
def F_(sh,F):
    stage.world(rot=R(20)); stage.sun(az=-40,el=42); field(170,2); B=bee.build(); H=honey(glow=.35); hn=sphere(.115,H,"load",3)
    def body(t): u=t-20.38; return at((.9*u,.35*math.sin(u*3.2),2.35+.12*math.sin(u*7)-.10*u),yaw=70*math.sin(u*3.6),pitch=-9+5*math.sin(u*6),roll=10*math.sin(u*4))
    def ps(t): u=t-20.38; return pose(t,fold=0,hang=1.,head=(.05,.55*math.sin(u*7.5),0),bend=-.05)
    K=path([(20.3,-60,14,3.0,0,0,0),(21.2,-10,24,2.7,0,0,0),(22.4,55,30,5.2,0,0,-.3)])
    for f in F:
        t=f/FPS; b=body(t); sh.bee(B,b,ps(t),f,hide=WING); sh.wings(B,body,ps,f,.95); sh.key(hn,b@M4.Translation((.12,0,-.02)),f)
        for n in("abd0","abd1","abd2"): sh.prop(B[n]["obj"],"xray",.8,f)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,b.translation+V((x,y,z)),focus=b.translation)
def compass():
    br=pbr("brass",(.95,.62,.20),.22,1.); wh=pbr("dial",(.97,.95,.88),.5); rd=pbr("red",(.88,.03,.03),.3); bl=pbr("blk",(.05,.06,.10),.3); o=lathe([(0,-.03),(.20,-.03),(.245,-.02),(.26,.0),(.26,.045),(.245,.06),(.225,.06),(.22,.035)],br,"case",64); d=lathe([(0,.02),(.222,.02)],wh,"dial",64); d.parent=o
    for k in range(24): a=k*math.pi/12; q=k%6==0; b=box("tk",.05 if q else .025,.012 if q else .006,.003,bl,((.175 if q else .195)*math.cos(a),(.175 if q else .195)*math.sin(a),.0225),.0005); b.rotation_euler=(0,0,a); b.parent=o
    n=bpy.data.objects.new("needle",None); bpy.context.scene.collection.objects.link(n); n.parent=o; n.location=(0,0,.034)
    for s,m in((1,rd),(-1,bl)): me=bpy.data.meshes.new("nd"); me.from_pydata([(0,-.024,0),(s*.165,0,0),(0,.024,0),(0,0,.012)],[],[(0,1,3),(1,2,3),(0,2,1)]); x=link("nd",me,m); x.parent=n
    k=sphere(.018,br,sub=2); k.parent=o; k.location=(0,0,.04); return o,n
def G_(sh,F):
    table_set(rot=205,az=-50,el=40); B=bee.build(); c,nd=compass(); c.rotation_mode="QUATERNION"; td=23.42
    def body(t): return at((0,0,FEET),yaw=-4+3*math.sin(t*2))
    def ps(t): return pose(t,fold=1,head=(.30-.10*math.exp(-max(0,t-td)*7)*math.sin(max(0,t-td)*22)*(t>td),.14*ss(22.4,22.9,t),0),ant=.7)
    K=path([(22.3,-16,8,1.7,.30,0,.40),(23.0,-40,8,1.15,.36,-.05,.38),(23.45,-52,6,.92,.38,-.08,.38),(24.5,-74,8,.78,.38,-.10,.375)])
    for f in F:
        t=f/FPS; b=body(t); W=sh.bee(B,b,ps(t),f); eye=W["eyeL"]@V((-.004,.022,.010)); hd=W["eyeL"].to_3x3(); nn=(hd@V((-.42,1,.20))).normalized(); q=nn.to_track_quat("Z","Y"); w=lin(22.62,td,t); e=w*w*(3-2*w)
        st=eye+V((.55,-1.35,.75)); p=st.lerp(eye+nn*(.012+.10*(1-e)),e); sc=1.0-.77*e; m=M4.Translation(p)@Q((.3,.2,1),(1-e)*7).to_matrix().to_4x4()@q.to_matrix().to_4x4()@M4.Diagonal((sc*(1 if t>22.55 else .001),)*3+(1,)); sh.key(c,m,f,True)
        nd.rotation_euler=(0,0,2.2+9*math.exp(-max(0,t-td)*3.2)*math.cos(max(0,t-td)*11)+(t*9 if t<td else td*9)); nd.keyframe_insert("rotation_euler",frame=f)
        for s in "LR": sh.prop(B["eye"+s]["obj"],"eye",ss(td,td+.18,t),f)
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=eye,sh=shake(t,[(td,.012)]),fst=1.6)
def spoon():
    """teaspoon 140 mm (10.8 units) along X, bowl at the origin side"""
    n=90;m=25; vs=[];fs=[]
    for i in range(n):
        u=i/(n-1); x=-2.1+10.8*u
        if x<2.0: q=(x+.05)/2.05; hw=1.42*max(0,1-abs(q)**2.3)**.5*(1-.12*q); dp=.62*max(0,1-abs(q)**2.0)
        else: hw=0;dp=0
        nk=.24+.20*max(0,(x-3)/5.7)**1.5+(.10 if x>7.8 else 0)*0; end=max(0,1-max(0,(x-8.35)/.36)**2)**.5; hw=max(hw,nk*end if x>1.6 else hw); lift=.42*ss(1.6,4.2,x)+.10*ss(4,8,x)
        for j in range(m): v=(j/(m-1)-.5)*2; vs.append((x,v*hw,.66+lift-dp*(1-v*v)**.8+(.05*(1-v*v) if x>2.2 else 0)))
    for i in range(n-1):
        for j in range(m-1): a=i*m+j; fs.append((a,a+m,a+m+1,a+1))
    me=bpy.data.meshes.new("spoon"); me.from_pydata(vs,[],fs); me.shade_smooth(); o=link("spoon",me,pbr("steel",(.90,.88,.85),.24,.62,.5)); s=o.modifiers.new("s","SOLIDIFY"); s.thickness=.075; su=o.modifiers.new("u","SUBSURF"); su.levels=1; su.render_levels=1; return o
def H_(sh,F):
    table_set(rot=205,az=-70,el=52); B=bee.build(); sp=spoon(); H=honey(); d0=sphere(.085,H,"drop",3); pd=sphere(.17,H,"pud",3); td=25.62
    def body(t): u=t-24.42; return at((-.75+.03*math.sin(t*3),0+.04*math.sin(t*4),1.95+.05*math.sin(t*8)),yaw=8+4*math.sin(t*3),pitch=-14)
    def ps(t): return pose(t,fold=0,hang=1.,head=(-.18,0,0),bend=-.03)
    K=path([(24.35,-62,6,2.0,-.55,0,1.90),(25.2,-56,9,2.1,-.45,0,1.68),(25.7,-50,16,3.0,-.35,0,1.20),(26.35,-42,33,9.6,1.0,.3,.9),(27.1,-34,37,11.4,1.7,.4,.8)])
    for b_ in B.values(): pass
    for s in "LR": B["eye"+s]["obj"]["eye"]=1.
    for f in F:
        t=f/FPS; b=body(t); W=sh.bee(B,b,ps(t),f,hide=WING); sh.wings(B,body,ps,f,.95); m=W["head"]@V((-.115,0,-.115)); g=ss(24.5,25.15,t); w=lin(25.2,td,t); zl=.15; p=m+V((.02,0,-.05*g)); z=p.z+(zl-p.z)*w*w; on=t<td
        sh.key(d0,M4.Translation((m.x+.02,m.y,z))@M4.Diagonal((g*(1-.15*w),g*(1-.15*w),g*(1+.35*w),1) if on and g>.01 else (.001,.001,.001,1)),f,True); k=back((t-td)/.22,2.4) if t>td else 0; sh.key(pd,M4.Translation((m.x+.02,m.y,.085))@M4.Diagonal((max(.001,k),max(.001,k),max(.001,k)*.42,1)),f,True)
        az,el,d,x,y,z_=K(t); sh.camera(f,az,el,d,(x,y,z_),focus=(m if t<25.3 else V((-.2,0,.6))),sh=shake(t,[(td,.02)]),fst=.9 if t<25.7 else .9+3*lin(25.7,26.3,t))
