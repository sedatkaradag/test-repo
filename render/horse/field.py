"""Open steppe under a plain blue sky. The horse runs along -Y at x=0. Units: metres."""
from kit import *
def sky(top=(.035,.17,.60),mid=(.12,.38,.86),hor=(.55,.78,.98),E=1.0,rot=0,soft=False):
    w=bpy.data.worlds.new("sky"); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; L=nt.links.new; bg=nt.nodes["Background"]; g=N(nt,"ShaderNodeNewGeometry"); sp=N(nt,"ShaderNodeSeparateXYZ"); inv=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=-1.); L(g.outputs["Incoming"],sp.inputs[0]); L(sp.outputs[2],inv.inputs[0]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=0; e[0].color=(*hor,1); e[1].position=.75; e[1].color=(*top,1); k=e.new(.22); k.color=(*mid,1); r.color_ramp.interpolation='B_SPLINE' if soft else 'LINEAR'; L(inv.outputs[0],r.inputs[0]); L(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=E; return w
def grass_mat(name="grass"):
    m=pbr(name,(.2,.4,.05),.55); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; a=N(nt,"ShaderNodeAttribute",attribute_name="h"); oi=N(nt,"ShaderNodeObjectInfo"); geo=N(nt,"ShaderNodeNewGeometry"); no=N(nt,"ShaderNodeTexNoise",i2=.35,i3=3.); L(geo.outputs["Position"],no.inputs[0])
    r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].color=(.035,.085,.012,1); e[1].color=(.36,.50,.10,1); k=e.new(.45); k.color=(.13,.27,.035,1); L(a.outputs["Fac"],r.inputs[0])
    dry=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MIX"); dry.inputs[7].default_value=(.62,.52,.20,1); L(r.outputs[0],dry.inputs[6]); mr=N(nt,"ShaderNodeMapRange",i1=.50,i2=.72,i3=0.,i4=.55); L(no.outputs[0],mr.inputs[0]); L(mr.outputs[0],dry.inputs[0]); L(dry.outputs[2],b.inputs["Base Color"]); tr=N(nt,"ShaderNodeBsdfTranslucent"); L(dry.outputs[2],tr.inputs[0]); mx=N(nt,"ShaderNodeMixShader",i0=.30); L(b.outputs[0],mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs[0]); return m
def patch(k,mat,n=1500,size=1.,h=(.035,.095)):
    r=np.random.default_rng(100+k); p=r.uniform(-size/2,size/2,(n,2)); cl=.5+.5*np.sin(p[:,0]*9+k)*np.cos(p[:,1]*8+2*k); hh=r.uniform(*h,n)*(.65+.6*cl); a=r.uniform(0,2*np.pi,n); w=r.uniform(.0022,.0042,n); le=r.uniform(.15,.75,n)*hh; d=np.stack([np.cos(a),np.sin(a)],1); s=np.stack([-d[:,1],d[:,0]],1); v=np.zeros((n,5,3)); z0=np.zeros(n)
    v[:,0]=np.c_[p-s*w[:,None],z0]; v[:,1]=np.c_[p+s*w[:,None],z0]; v[:,2]=np.c_[p-s*w[:,None]*.75+d*le[:,None]*.3,hh*.6]; v[:,3]=np.c_[p+s*w[:,None]*.75+d*le[:,None]*.3,hh*.6]; v[:,4]=np.c_[p+d*le[:,None],hh]
    b=np.arange(n)[:,None]*5; f=np.concatenate([b+[0,1,3],b+[0,3,2],b+[2,3,4]]); o=mesh(f"patch{k}",v.reshape(-1,3),f,mat); at=o.data.attributes.new("h","FLOAT","POINT"); at.data.foreach_set("value",np.tile([0,0,.55,.55,1.],n).astype(np.float32)); o.hide_render=True; o.hide_viewport=True; return o.data
def ground(size=1400):
    m=pbr("soil",(.2,.3,.06),.95); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; g=N(nt,"ShaderNodeNewGeometry"); n1=N(nt,"ShaderNodeTexNoise",i2=.35,i3=3.); n2=N(nt,"ShaderNodeTexNoise",i2=14.,i3=6.); n3=N(nt,"ShaderNodeTexNoise",i2=.03,i3=4.)
    for n in(n1,n2,n3): L(g.outputs["Position"],n.inputs[0])
    r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.3; e[0].color=(.07,.13,.02,1); e[1].position=.7; e[1].color=(.25,.36,.08,1); L(n2.outputs[0],r.inputs[0]); dry=N(nt,"ShaderNodeMix",data_type="RGBA"); dry.inputs[7].default_value=(.50,.43,.17,1); mr=N(nt,"ShaderNodeMapRange",i1=.50,i2=.72,i3=0.,i4=.6); L(n1.outputs[0],mr.inputs[0]); L(mr.outputs[0],dry.inputs[0]); L(r.outputs[0],dry.inputs[6]); far=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=.6); r3=N(nt,"ShaderNodeValToRGB"); e=r3.color_ramp.elements; e[0].position=.35; e[0].color=(.7,.8,.6,1); e[1].position=.65; e[1].color=(1.25,1.2,1.1,1); L(n3.outputs[0],r3.inputs[0]); L(dry.outputs[2],far.inputs[6]); L(r3.outputs[0],far.inputs[7])
    cam=N(nt,"ShaderNodeCameraData"); hz=N(nt,"ShaderNodeMapRange",i1=60.,i2=900.,i3=0.,i4=.62); L(cam.outputs["View Distance"],hz.inputs[0]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[7].default_value=(.46,.62,.62,1); L(hz.outputs[0],mx.inputs[0]); L(far.outputs[2],mx.inputs[6]); L(mx.outputs[2],b.inputs["Base Color"])
    # gentle hills far away, flat near the track
    n=220; q=np.linspace(-1,1,n); q=np.sign(q)*np.abs(q)**2.2*size/2; X,Y=np.meshgrid(q,q); d=np.hypot(X,np.maximum(0,np.abs(Y)-150)); a=np.clip((d-70)/380,0,1)**1.5; Z=a*(16+13*np.sin(X/83+1.)*np.cos(Y/97)+7*np.sin(X/37+Y/51)); v=np.stack([X,Y,Z],2).reshape(-1,3); i=np.arange(n*n).reshape(n,n); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],2).reshape(-1,4); return mesh("ground",v,f,m)
class Grass:
    """1 m patches only around the piece of track that is on screen; the same cell always gets the same patch"""
    def __init__(s,kinds=6,reach=(9,34,12),n=1500): s.m=grass_mat(); s.P=[patch(k,s.m,n) for k in range(kinds)]; s.pool=[]; s.reach=reach; s.last=None
    def frame(s,cx,y,skip=None):
        """cells x in +-reach, from 12 m in front of the horse (-Y) to reach m behind"""
        yy=int(round(y)); 
        if s.last==yy: return
        s.last=yy; C=[(i,j) for i in range(-s.reach[0],s.reach[0]+1) for j in range(yy-s.reach[2],yy+s.reach[1]) if skip is None or not skip(i+cx,j)]
        while len(s.pool)<len(C): o=bpy.data.objects.new("g",s.P[0]); bpy.context.scene.collection.objects.link(o); s.pool.append(o)
        for o,(i,j) in zip(s.pool,C): h=(i*73856093^j*19349663)&0xffffff; o.data=s.P[h%len(s.P)]; o.location=(i+cx,j,0); o.rotation_euler=(0,0,(h>>4)%4*math.pi/2); o.scale=(1,1,.8+.5*((h>>7)%100)/100)
