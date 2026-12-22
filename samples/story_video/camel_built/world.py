"""Desert, sky, light and the two camels (skinless and skinned), driven by numpy skinning."""
import bpy,math,numpy as np,sys,mathutils
import ecorche,ecmat
from ecmat import N
V=mathutils.Vector
SUN_AZ,SUN_EL=math.radians(-150),math.radians(21)     # where the light comes from (camel looks to -Y)
def sun_dir(): return V((math.cos(SUN_EL)*math.sin(SUN_AZ),-math.cos(SUN_EL)*math.cos(SUN_AZ),math.sin(SUN_EL)))
def fbm(x,y,seed=0,o=5):
    rng=np.random.default_rng(seed); z=np.zeros_like(x); a=1.
    for k in range(o):
        G=rng.normal(size=(64,64)); u,v=x%64,y%64; i,j=u.astype(int),v.astype(int); fu,fv=u-i,v-j; fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv)
        g=lambda p,q:G[p%64,q%64]; z+=a*((g(i,j)*(1-fu)+g(i+1,j)*fu)*(1-fv)+(g(i,j+1)*(1-fu)+g(i+1,j+1)*fu)*fv); x=x*2.03+7.1; y=y*2.03+3.7; a*=.5
    return z
def dune_h(x,y):
    # averaged over a few nearby points: soft crests, no saw teeth on the horizon
    r=np.hypot(x,y); d=np.clip(r*.012,.0,1.3); return sum(_dune(x+a*d,y+b*d) for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,-.7),(.7,-.7),(-.7,.7)))/9
def _dune(x,y):
    r=np.hypot(x,y); w=fbm(x/60+9,y/60+4,1,3)
    s=(x*.55+y*.83)/26+w*.55; t=s%1.; saw=np.where(t<.72,t/.72,(1-t)/.28); saw=saw**1.5     # sharp crests
    amp=np.clip((r-9)/40,0,1)**1.2; big=saw*(7.5+3*fbm(x/90,y/90,5,2))*amp
    far=np.clip((r-90)/150,0,1)*14*np.abs(fbm(x/120+3,y/120,8,3))
    return big+far+.10*fbm(x/3.1,y/3.1,3,3)*np.clip((r-2.5)/6,.12,1)
def grid(name,xs,ys,hf):
    X,Y=np.meshgrid(xs,ys); Z=hf(X,Y); co=np.stack([X,Y,Z],-1).reshape(-1,3); a,b=len(xs),len(ys); i=np.arange(a*b).reshape(b,a)
    q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); return mesh(name,co,q)
def mesh(name,co,q):
    k=q.shape[1]; me=bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co",np.asarray(co,np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index",np.asarray(q,np.int32).ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set("loop_start",np.arange(len(q),dtype=np.int32)*k); me.update(calc_edges=True); me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
HAZE=(.74,.50,.32)
def haze(nt,shader_out,dist=300.,col=HAZE):
    """aerial perspective: distant things fade into the dust colour"""
    L=nt.links.new; cd=N(nt,"ShaderNodeCameraData"); e=N(nt,"ShaderNodeMath",operation="DIVIDE",i1=-dist); x=N(nt,"ShaderNodeMath",operation="EXPONENT"); inv=N(nt,"ShaderNodeMath",operation="SUBTRACT",i0=1.); lp=N(nt,"ShaderNodeLightPath"); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY")
    L(cd.outputs["View Distance"],e.inputs[0]); L(e.outputs[0],x.inputs[0]); L(x.outputs[0],inv.inputs[1]); L(inv.outputs[0],mu.inputs[0]); L(lp.outputs["Is Camera Ray"],mu.inputs[1])
    em=N(nt,"ShaderNodeEmission"); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=.9; mx=N(nt,"ShaderNodeMixShader"); L(mu.outputs[0],mx.inputs[0]); L(shader_out,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); return e,em
def sand_mat():
    m=bpy.data.materials.new("sand"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
    g=N(nt,"ShaderNodeNewGeometry"); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=.35; n.inputs["Detail"].default_value=8; L(g.outputs["Position"],n.inputs["Vector"])
    r=N(nt,"ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(.46,.235,.095,1); r.color_ramp.elements[1].color=(.68,.40,.19,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.7; L(n.outputs["Fac"],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=.92; b.inputs["Specular IOR Level"].default_value=.15
    w=N(nt,"ShaderNodeTexWave",wave_type="BANDS",bands_direction="DIAGONAL"); w.inputs["Scale"].default_value=2.6; w.inputs["Distortion"].default_value=7; w.inputs["Detail"].default_value=3; w.inputs["Detail Scale"].default_value=.55; L(g.outputs["Position"],w.inputs["Vector"])
    f=N(nt,"ShaderNodeTexNoise"); f.inputs["Scale"].default_value=240; f.inputs["Detail"].default_value=2; L(g.outputs["Position"],f.inputs["Vector"])
    b1=N(nt,"ShaderNodeBump"); b1.inputs["Strength"].default_value=.55; b1.inputs["Distance"].default_value=.022; L(w.outputs["Fac"],b1.inputs["Height"])
    b2=N(nt,"ShaderNodeBump"); b2.inputs["Strength"].default_value=.35; b2.inputs["Distance"].default_value=.003; L(f.outputs["Fac"],b2.inputs["Height"]); L(b1.outputs[0],b2.inputs["Normal"]); L(b2.outputs[0],b.inputs["Normal"])
    haze(nt,b.outputs[0]); return m
def sky(world):
    world.use_nodes=True; nt=world.node_tree; L=nt.links.new; bg=nt.nodes["Background"]
    tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0])
    r=N(nt,"ShaderNodeValToRGB"); el=r.color_ramp.elements; el[0].position=0; el[0].color=(.80,.52,.32,1); el[1].position=1; el[1].color=(.055,.16,.27,1)
    for p,c in ((.06,(.78,.58,.42,1)),(.20,(.40,.47,.47,1)),(.45,(.13,.29,.38,1))): e=el.new(p); e.color=c
    L(sp.outputs[2],r.inputs[0])
    # clouds on a flat layer: direction / height
    ad=N(nt,"ShaderNodeMath",operation="ADD",i1=.10); mx=N(nt,"ShaderNodeMath",operation="MAXIMUM",i1=.02); L(sp.outputs[2],ad.inputs[0]); L(ad.outputs[0],mx.inputs[0])
    dx=N(nt,"ShaderNodeMath",operation="DIVIDE"); dy=N(nt,"ShaderNodeMath",operation="DIVIDE"); L(sp.outputs[0],dx.inputs[0]); L(sp.outputs[1],dy.inputs[0]); L(mx.outputs[0],dx.inputs[1]); L(mx.outputs[0],dy.inputs[1])
    cb=N(nt,"ShaderNodeCombineXYZ"); L(dx.outputs[0],cb.inputs[0]); L(dy.outputs[0],cb.inputs[1])
    mp=N(nt,"ShaderNodeMapping"); mp.name="cloudmap"; mp.inputs["Location"].default_value=(3.3,1.2,0); mp.inputs["Scale"].default_value=(.55,.95,1); L(cb.outputs[0],mp.inputs[0])
    def cloud(off):
        o=N(nt,"ShaderNodeVectorMath",operation="ADD"); o.inputs[1].default_value=off; L(mp.outputs[0],o.inputs[0])
        n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.15; n.inputs["Detail"].default_value=9; n.inputs["Roughness"].default_value=.56; n.inputs["Distortion"].default_value=.35; L(o.outputs[0],n.inputs["Vector"]); return n.outputs["Fac"]
    d=sun_dir(); c0=cloud((0,0,0)); c1=cloud((d.x*.16,d.y*.16,0))
    cov=N(nt,"ShaderNodeMapRange",interpolation_type="SMOOTHSTEP",i1=.44,i2=.66); L(c0,cov.inputs[0])
    df=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(c0,df.inputs[0]); L(c1,df.inputs[1]); lit=N(nt,"ShaderNodeMapRange",i1=-.10,i2=.12); L(df.outputs[0],lit.inputs[0])
    cc=N(nt,"ShaderNodeMix",data_type="RGBA"); cc.inputs[6].default_value=(.23,.22,.24,1); cc.inputs[7].default_value=(1.25,1.02,.80,1); L(lit.outputs[0],cc.inputs[0])
    fd=N(nt,"ShaderNodeMapRange",i1=.02,i2=.22); L(sp.outputs[2],fd.inputs[0]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(cov.outputs[0],mu.inputs[0]); L(fd.outputs[0],mu.inputs[1])
    fin=N(nt,"ShaderNodeMix",data_type="RGBA"); L(mu.outputs[0],fin.inputs[0]); L(r.outputs[0],fin.inputs[6]); L(cc.outputs[2],fin.inputs[7]); L(fin.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.62
class Rig:
    def __init__(s):
        s.sc=bpy.context.scene; s.A=bpy.data.objects["purebind_armature"]; s.M=bpy.data.objects["dromedary-camel"]; s.A.animation_data_create(); s.A.data.pose_position="POSE"
        g=np.load("geo.npz"); s.names=list(g["names"]); s.rest={b.name:np.array(s.A.matrix_world@b.matrix_local) for b in s.A.data.bones}; s.inv={k:np.linalg.inv(m) for k,m in s.rest.items()}
        from scipy.sparse import csr_matrix
        b=np.load("ecb.npz"); s.L=ecorche.laplace(b["ed"],len(b["co"])); q=b["q"]; tri=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; s.d=ecorche.paint(b["co"].astype(float),tri,s.L,b["W"],s.names); s.ebase=b["co"]
        s.e=mesh("ecorche",s.d["E"],q); ecmat.apply(s.e.data,s.d,b["co"],s.L); s.fm=ecmat.make_mat(); s.e.data.materials.append(s.fm)
        w=np.where(b["W"]<.004,0,b["W"]); s.We=csr_matrix(w/w.sum(1,keepdims=True)); s.Ws=csr_matrix(g["W"]/g["W"].sum(1,keepdims=True)); s.skin=g["co"].astype(float); s.gW=g["W"]
        for m in list(s.M.modifiers): s.M.modifiers.remove(m)
        s.M.parent=None
    def pose(s,clip,phase):
        a=bpy.data.actions[clip]; s.A.animation_data.action=a; s.A.animation_data.action_slot=a.slots[0]; f0,f1=a.frame_range; f=f0+(phase%1)*(f1-f0); s.sc.frame_set(int(f),subframe=f%1)
        return {b.name:np.array(s.A.matrix_world@b.matrix)@s.inv[b.name] for b in s.A.pose.bones}
    def deform(s,co,W,mats):
        T=np.stack([mats[k][:3] for k in s.names]).reshape(len(s.names),12); B=(W@T).reshape(-1,3,4); return np.einsum("nij,nj->ni",B[:,:,:3],co)+B[:,:,3]
    def put(s,o,co): o.data.vertices.foreach_set("co",co.astype(np.float32).ravel()); o.data.update()
def setup(W=1080,H=1920,pct=100,samples=24):
    bpy.ops.wm.open_mainfile(filepath="weld.blend"); s=bpy.context.scene; R=Rig()
    xs=lambda a,n:np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**2.6*a
    na,nr=1300,390; A_=np.linspace(0,2*np.pi,na,endpoint=False); r_=np.r_[0.02,np.linspace(.12,1,nr-1)**2.7*380]; Rr,Aa=np.meshgrid(r_,A_,indexing="ij"); X,Y=Rr*np.cos(Aa),Rr*np.sin(Aa); i=np.arange(na*nr).reshape(nr,na); G=mesh("ground",np.stack([X,Y,dune_h(X,Y)],-1).reshape(-1,3),np.stack([i[:-1],i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1]],-1).reshape(-1,4)); R.sand=sand_mat(); G.data.materials.append(R.sand); R.ground=G
    w=bpy.data.worlds.new("sky"); s.world=w; sky(w); R.world=w
    l=bpy.data.lights.new("sun","SUN"); l.energy=5.2; l.color=(1,.80,.58); l.angle=math.radians(1.6); lo=bpy.data.objects.new("sun",l); s.collection.objects.link(lo); lo.rotation_euler=(-sun_dir()).to_track_quat("-Z","Y").to_euler(); R.sun=lo
    c=bpy.data.cameras.new("cam"); co=bpy.data.objects.new("cam",c); s.collection.objects.link(co); s.camera=co; R.cam=co; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.dof.use_dof=True
    s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2
    s.render.resolution_x=W; s.render.resolution_y=H; s.render.resolution_percentage=pct; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - High Contrast"; s.view_settings.exposure=.15
    return s,R
def look(R,loc,at,lens=50,f=5.6):
    R.cam.location=loc; R.cam.rotation_euler=(V(at)-V(loc)).to_track_quat("-Z","Y").to_euler(); R.cam.data.lens=lens; R.cam.data.dof.focus_distance=(V(at)-V(loc)).length; R.cam.data.dof.aperture_fstop=f
