"""stony and sandy ground for the last part, dust, sun, sparks with light"""
from kit import *; import field,parts,horse,bones as B
def ground(c0=(.13,.085,.050),c1=(.34,.235,.135),haze=(.55,.45,.36),h=None,size=1400,hz=(50.,700.,.0,.7),rough=.95):
    m=pbr("land",c1,rough); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; g=N(nt,"ShaderNodeNewGeometry"); n1=N(nt,"ShaderNodeTexNoise",i2=.5,i3=6.); n2=N(nt,"ShaderNodeTexNoise",i2=9.,i3=8.); [L(g.outputs["Position"],n.inputs[0]) for n in(n1,n2)]; ad=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.55); L(n2.outputs[0],ad.inputs[0]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=.45); L(n1.outputs[0],mu.inputs[0]); L(mu.outputs[0],ad.inputs[2]); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(*c0,1); e[1].position=.62; e[1].color=(*c1,1); L(ad.outputs[0],r.inputs[0]); cam=N(nt,"ShaderNodeCameraData"); mr=N(nt,"ShaderNodeMapRange",i1=hz[0],i2=hz[1],i3=hz[2],i4=hz[3]); L(cam.outputs["View Distance"],mr.inputs[0]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[7].default_value=(*haze,1); L(mr.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); L(mx.outputs[2],b.inputs["Base Color"]); bp=N(nt,"ShaderNodeBump",i0=.7,i1=.03); L(n2.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    n=320; q=np.linspace(-1,1,n); q=np.sign(q)*np.abs(q)**2.4*size/2; X,Y=np.meshgrid(q,q); Z=np.zeros_like(X) if h is None else h(X,Y); v=np.stack([X,Y,Z],2).reshape(-1,3); i=np.arange(n*n).reshape(n,n); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],2).reshape(-1,4); return mesh("land",v,f,m)
def hills(X,Y,near=70,amp=22): d=np.hypot(X,np.maximum(0,np.abs(Y)-150)); a=np.clip((d-near)/320,0,1)**1.4; return a*(amp+amp*.8*np.sin(X/71+1.)*np.cos(Y/83)+amp*.5*np.sin(X/29+Y/43)+amp*.25*np.sin(X/13-Y/17))
def stones(n,area,size=(.010,.05),seed=1,c=(.30,.235,.18),flat=.5,h=None,gap=None):
    r=np.random.default_rng(seed); st=pbr("stone",c,.8); nt=st.node_tree; no=N(nt,"ShaderNodeTexNoise",i2=3.,i3=8.); tc=N(nt,"ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],no.inputs[0]); rp=N(nt,"ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].position=.35; e[0].color=(*[x*.45 for x in c],1); e[1].position=.65; e[1].color=(*[min(1,x*1.5) for x in c],1); nt.links.new(no.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],nt.nodes["Principled BSDF"].inputs["Base Color"]); P=[]
    for k in range(6):
        o=ico(f"rk{k}",1.,st,3); v=np.array([q.co[:] for q in o.data.vertices]); ph=r.uniform(0,6,9); w=1+.20*np.sin(v[:,0]*2.6+v[:,1]*3.4+ph[0])+.13*np.sin(v[:,2]*6+v[:,0]*4+ph[1])+.07*np.sin(v[:,1]*11+v[:,2]*8+ph[2]); v=v*w[:,None]; pl=r.normal(size=(7,3)); pl/=np.linalg.norm(pl,axis=1,keepdims=True)
        for q in pl: d=v@q; ex=np.maximum(0,d-.72); v=v-ex[:,None]*q*.9
        o.data.vertices.foreach_set("co",(v*np.array([1.25,1.,flat])).astype(np.float32).ravel()); o.data.shade_flat() if k%2 else None; o.location=(0,0,-60); P.append(o)
    for k in range(n):
        x,y=r.uniform(area[0],area[1]),r.uniform(area[2],area[3])
        if gap and gap(x,y): continue
        o=bpy.data.objects.new("s",P[k%6].data); bpy.context.scene.collection.objects.link(o); z=size[0]*(size[1]/size[0])**(r.uniform()**1.7); o.location=(x,y,(0 if h is None else float(h(np.array(x),np.array(y))))+z*flat*.25); o.scale=(z,z,z); o.rotation_euler=(r.normal(0,.15),r.normal(0,.15),r.uniform(0,6.3))
def sunball(p,r=40,c=(1.,.50,.12),E=4.,follow=None,K=None):
    mm=bpy.data.materials.new("sunb"); mm.use_nodes=True; nt=mm.node_tree; em=N(nt,"ShaderNodeEmission",i1=E); em.inputs[0].default_value=(*c,1); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0]); o=ico("sunb",r,mm,4); o.location=p; o.visible_shadow=False; o.visible_diffuse=False
    if follow: K.add(o,lambda t:M4.Translation(V(p)+V(follow(t))))
    return o
def dust_mat(name,lit=(1.,.70,.42),dark=(.40,.25,.15),E=.95):
    """billow: ragged edge, bright on top, darker below; object property 'a' = opacity"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; tc=N(nt,"ShaderNodeTexCoord"); g=N(nt,"ShaderNodeVectorMath",operation="LENGTH"); L(tc.outputs["Object"],g.inputs[0]); oi=N(nt,"ShaderNodeObjectInfo"); sc=N(nt,"ShaderNodeVectorMath",operation="SCALE"); cb=N(nt,"ShaderNodeCombineXYZ"); [L(oi.outputs["Random"],cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],sc.inputs[0]); sc.inputs["Scale"].default_value=37.; ad=N(nt,"ShaderNodeVectorMath",operation="ADD"); L(tc.outputs["Object"],ad.inputs[0]); L(sc.outputs[0],ad.inputs[1]); no=N(nt,"ShaderNodeTexNoise",i2=1.7,i3=6.); no.inputs["Roughness"].default_value=.62; L(ad.outputs[0],no.inputs[0])
    e=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=-1.25,i2=1.45); L(g.outputs["Value"],e.inputs[0]); n1=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=1.9,i2=-1.25); L(no.outputs[0],n1.inputs[0]); su=N(nt,"ShaderNodeMath",operation="ADD"); L(e.outputs[0],su.inputs[0]); L(n1.outputs[0],su.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=.22,i2=.80); mr.interpolation_type="SMOOTHSTEP"; L(su.outputs[0],mr.inputs[0]); rim=N(nt,"ShaderNodeMapRange",i1=.72,i2=1.,i3=1.,i4=0.); rim.interpolation_type="SMOOTHSTEP"; L(g.outputs["Value"],rim.inputs[0]); m0=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mr.outputs[0],m0.inputs[0]); L(rim.outputs[0],m0.inputs[1]); a=N(nt,"ShaderNodeAttribute",attribute_name="a",attribute_type="OBJECT"); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(m0.outputs[0],mu.inputs[0]); L(a.outputs["Fac"],mu.inputs[1])
    ge=N(nt,"ShaderNodeNewGeometry"); lc=N(nt,"ShaderNodeVectorTransform",vector_type="POINT",convert_from="WORLD",convert_to="WORLD"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); s1=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.42,i2=.22); L(sx.outputs[1],s1.inputs[0]); n2=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=2.1,i2=-.62); L(no.outputs[0],n2.inputs[0]); n3=N(nt,"ShaderNodeMath",operation="ADD"); L(n2.outputs[0],n3.inputs[0]); L(s1.outputs[0],n3.inputs[1]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[6].default_value=(*dark,1); mx.inputs[7].default_value=(*lit,1); L(n3.outputs[0],mx.inputs[0]); em=N(nt,"ShaderNodeEmission",i1=E); L(mx.outputs[2],em.inputs[0]); rb=N(nt,"ShaderNodeMapRange",i1=0.,i2=1.,i3=E*.50,i4=E*1.12); L(oi.outputs["Random"],rb.inputs[0]); L(rb.outputs[0],em.inputs[1]); tr=N(nt,"ShaderNodeBsdfTransparent"); ms=N(nt,"ShaderNodeMixShader"); L(mu.outputs[0],ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(em.outputs[0],ms.inputs[2]); L(ms.outputs[0],nt.nodes["Material Output"].inputs[0]); return m
class Dust:
    """soft clouds. puffs = list of (t0, x,y,z, vx,vy,vz, life, size0, growth, alpha)"""
    def __init__(s,K,puffs,cam,c=(1.,.70,.42),E=.8,name="dust",emit=True,dark=None):
        m=dust_mat(name,c,dark or tuple(x*k for x,k in zip(c,(.42,.38,.36))),E)
        for q in puffs:
            t0,x,y,z,vx,vy,vz,li,s0,gr,al=q; o=parts.disc("du",m,20); o.visible_shadow=False
            def fn(t,q=q):
                u=t-q[0]
                if not 0<u<q[7]: return M4.Translation((0,0,-99))
                e=(1-math.exp(-u*1.6))/1.6; return M4.Translation((q[1]+q[4]*e,q[2]+q[5]*e,q[3]+q[6]*e))@cam(t).to_quaternion().to_matrix().to_4x4()@Q((0,0,1),.5*math.sin(q[1]*7)+u*.25*math.sin(q[2]*3)).to_matrix().to_4x4()@M4.Scale(q[8]+q[9]*u,4)
            K.add(o,fn); K.val(o,'["a"]',lambda t,q=q:q[10]*math.sin(math.pi*lin(q[0],q[0]+q[7],t)**.45)*(q[0]<t<q[0]+q[7]))
def contacts(D,y0=0.,x=0.,ph0=0.,clip="run",t0=-1.5,t1=6.):
    """(time, x, y) of every hoof that strikes the ground"""
    c=horse.Clods(D,y0=y0,clip=clip,ph0=ph0,n=1,t1=t1,x=x); e=[tuple(q) for q in c.E]; bpy.data.objects.remove(c.o); return e
class Sparks:
    """glowing streaks; time runs slow by factor sl. Each strike also throws a short warm light"""
    def __init__(s,ev,K=None,n=70,seed=5,sl=1.,power=1.,E=11.,light=0.,dirn=1.,wd=1.,fol=None,ln=1.):
        r=np.random.default_rng(seed); s.E=np.repeat(np.array(ev,float),n,0); m=len(s.E); s.sl=sl; s.fol=fol; s.ln=ln; s.vel=np.c_[r.normal(0,1.5,m),dirn*r.uniform(-1.0,6.5,m),r.uniform(.3,4.6,m)**1.05]*power; s.li=r.uniform(.16,.60,m)/sl; s.w=wd*r.uniform(.0012,.0030,m); s.cap=min(m,n*16); s.f0=0; q=np.array([[0,1,2,3],[4,5,6,7]]); f=(np.arange(s.cap)[:,None,None]*8+q[None]).reshape(-1,4); mt=bpy.data.materials.new("spark"); mt.use_nodes=True; nt=mt.node_tree; em=N(nt,"ShaderNodeEmission",i1=E); em.inputs[0].default_value=(1.,.32,.035,1); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0]); s.o=mesh("sparks",np.zeros((s.cap*8,3)),f,mt,False); s.m=Moving(s.o,s.v); fol and K.add(s.o,lambda t:M4.Translation((0,fol(t),0)))
        if light:
            for k in range(6):
                d=bpy.data.lights.new("sp","POINT"); d.color=(1,.42,.12); d.shadow_soft_size=.05; o=bpy.data.objects.new("sp",d); bpy.context.scene.collection.objects.link(o); evk=[e for i,e in enumerate(ev) if i%6==k]
                def last(t,evk=evk): c=[e for e in evk if e[0]<=t+.02]; return c[-1] if c else (-9,0,0)
                K.add(o,lambda t,last=last:M4.Translation((last(t)[1],last(t)[2]+.05,.07))); K.val(d,"energy",lambda t,last=last:light*math.exp(-max(0,t-last(t)[0])*sl*11))
    def v(s,t):
        f0=s.f0/FPS; t1=t; t=f0 if s.fol else t; a=np.where((s.E[:,0]<f0+.02)&(s.E[:,0]+s.li>f0-.02))[0][-s.cap:]; o=np.full((s.cap,8,3),-9.)
        if len(a):
            u=np.maximum(0,t-s.E[a,0])*s.sl; fade=np.clip(1-u/(s.li[a]*s.sl),0,1); v0=s.vel[a]; p=np.c_[s.E[a,1],s.E[a,2],np.full(len(a),.03)]+v0*u[:,None]; z=p[:,2]-4.9*u*u; vz=v0[:,2]-9.8*u; hit=z<.012; p[:,2]=np.where(hit,.012+np.abs(z)*.35,z); vz=np.where(hit,-vz*.3,vz); vv=np.c_[v0[:,:2],vz]; rv=vv+(0,2.5 if s.fol else 0,0); d=rv/(np.linalg.norm(rv,axis=1,keepdims=True)+1e-6); L=s.ln*(.018+.015*np.linalg.norm(vv,axis=1))*(.35+.65*fade); x=np.cross(d,[0,0,1.]); x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9; y=np.cross(d,x); w=(s.w[a]*fade)[:,None]; q=p-d*L[:,None]
            for k,e in enumerate((x,y)): o[:len(a),4*k]=p+e*w; o[:len(a),4*k+1]=p-e*w; o[:len(a),4*k+2]=q-e*w*.2; o[:len(a),4*k+3]=q+e*w*.2
        if s.fol: o[...,1]-=s.fol(t)      # keeps pace with the camera: thin streaks instead of smeared chips
        return o.reshape(-1,3)
    def frame(s,f): s.f0=f; s.m.frame(f)
