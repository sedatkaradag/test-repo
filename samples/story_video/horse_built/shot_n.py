"""N: Allah did, 100:1-2. Dawn on stony ground: the horse gallops and pants; then its hooves strike sparks"""
from kit import *; import field,body,parts; import bones as B, horse; from horse import *; from cues import T0,REC,D1,LOGO
T=lambda x:x-T0["n"]; CUT=round((T(REC+D1)-.10)*30)/30; END=LOGO+.4-T0["n"]; SP=10.6; D=lambda t:SP*t; ST=run_state(D,ph0=.1)
def cam(t):
    y=-D(t); sh=.010*math.sin(t*29)
    if t<CUT: k=ss(0,CUT,t); a=R(-142+36*k); d=3.95-.35*k; g=V((0,y-.30,1.16)); return look(g+V((d*math.cos(a),d*math.sin(a),-.34+.10*k+sh)),g,1.0*math.sin(t*1.7))
    k=ss(CUT,END,t); a=R(-150+34*k); d=2.05+1.45*k; g=V((0,y-.28,.62+.36*k)); return look(g+V((d*math.cos(a),d*math.sin(a),-.30+.02*k+sh)),g,1.2*math.sin(t*2.1))
class Sparks:
    """glowing streaks from every hoof that strikes the ground"""
    def __init__(s,ev,n=70,seed=5):
        r=np.random.default_rng(seed); s.E=np.repeat(np.array(ev),n,0); m=len(s.E); s.vel=np.c_[r.normal(0,1.5,m),r.uniform(-1.0,6.5,m),r.uniform(.3,4.6,m)**1.05]; s.li=r.uniform(.16,.46,m); s.w=r.uniform(.0012,.0028,m); s.cap=n*12; s.f0=0; q=np.array([[0,1,2,3],[4,5,6,7]]); f=(np.arange(s.cap)[:,None,None]*8+q[None]).reshape(-1,4); mt=bpy.data.materials.new("spark"); mt.use_nodes=True; nt=mt.node_tree; em=N(nt,"ShaderNodeEmission",i1=11.); em.inputs[0].default_value=(1.,.30,.03,1); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0]); s.o=mesh("sparks",np.zeros((s.cap*8,3)),f,mt,False); s.m=Moving(s.o,s.v)
    def v(s,t):
        f0=s.f0/FPS; a=np.where((s.E[:,0]<f0+.02)&(s.E[:,0]+s.li>f0-.02))[0][-s.cap:]; o=np.full((s.cap,8,3),-9.)
        if len(a):
            u=np.maximum(0,t-s.E[a,0]); fade=np.clip(1-u/s.li[a],0,1); v0=s.vel[a]; p=np.c_[s.E[a,1],s.E[a,2],np.full(len(a),.03)]+v0*u[:,None]; p[:,2]=np.maximum(.012,p[:,2]-4.9*u*u); vv=v0.copy(); vv[:,2]-=9.8*u; d=vv/np.linalg.norm(vv,axis=1,keepdims=True); L=(.02+.016*np.linalg.norm(vv,axis=1))*(.35+.65*fade); x=np.cross(d,[0,0,1.]); x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9; y=np.cross(d,x); w=(s.w[a]*fade)[:,None]; q=p-d*L[:,None]
            for k,(e) in enumerate((x,y)): o[:len(a),4*k]=p+e*w; o[:len(a),4*k+1]=p-e*w; o[:len(a),4*k+2]=q-e*w*.2; o[:len(a),4*k+3]=q+e*w*.2
        return o.reshape(-1,3)
    def frame(s,f): s.f0=f; s.m.frame(f)
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.80); bpy.context.scene.cycles.transparent_max_bounces=36; field.sky(top=(.07,.13,.42),mid=(1.05,.50,.24),hor=(3.2,1.30,.26)); sun(70,10,7.0,.015,(1.,.60,.26)); sun(-120,34,1.5,.5,(.80,.84,1.)); field.ground(); s.g=field.Grass(kinds=5,n=700); s.K=Keys(); s.b=body.Body(ST); s.cl=Clods(D,ph0=.1,t1=10.,n=12); mm=bpy.data.materials.new("sunb"); mm.use_nodes=True; nt=mm.node_tree; em=N(nt,"ShaderNodeEmission",i1=4.); em.inputs[0].default_value=(1.,.50,.12,1); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0]); s.sb=ico("sunb",44,mm,4); s.sb.visible_shadow=False; s.K.add(s.sb,lambda t:M4.Translation((560,860-D(t),96)))
        ev=[tuple(e) for e in s.cl.E[::12]]; s.sp=Sparks([e for e in ev if e[0]>CUT-.05]); r=np.random.default_rng(6); st=pbr("stone",(.34,.28,.22),.85); s.rk=[]; proto=[ico(f"rk{k}",1.,st,2) for k in range(4)]
        for o in proto:
            v=np.array([q.co[:] for q in o.data.vertices]); n=1+.22*np.sin(v[:,0]*3+v[:,1]*4+r.uniform(0,6))+.14*np.sin(v[:,2]*7+v[:,0]*5); o.data.vertices.foreach_set("co",(v*n[:,None]*np.array([1.2,1.,.55])).astype(np.float32).ravel()); o.location=(0,0,-50)
        for k in range(1500): o=bpy.data.objects.new("s",proto[k%4].data); bpy.context.scene.collection.objects.link(o); x=r.normal(0,3.2); o.location=(x,r.uniform(-104,14),-.004); z=r.uniform(.010,.045)*(1+.5*(abs(x)>1.2)); o.scale=(z,z,z); o.rotation_euler=(0,0,r.uniform(0,6))
        bm=parts.sprite_mat("breath",(1.,.86,.74),1.15); dm=parts.sprite_mat("dawn dust",(1.,.62,.34),.85); q0=np.array([.005,-1.175,1.62,1.])
        for k in range(30):
            t0=.18+.555*(k//2)+(.07 if k%2 else 0); o=parts.disc("br",bm)
            def fb(t,t0=t0,k=k):
                u=t-t0
                if not 0<u<.52: return M4.Translation((0,0,-9))
                M,r_,_=ST(t0); p=(r_@M[B.I("neck_06")]@q0)[:3]; dv=SP*.94*u; return M4.Translation(V((p[0]+(.05 if k%2 else -.05)*(1+3*u),p[1]-dv-.10*u,p[2]-.10*u+.18*u*u)))@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Scale(.07+.60*u,4)
            s.K.add(o,fb); s.K.val(o,'["a"]',lambda t,t0=t0:1.0*math.sin(math.pi*lin(t0,t0+.52,t)**.6)*(t0<t<t0+.52))
        for k,e in enumerate(ev):
            if k%2 or e[0]<-.8: continue
            o=parts.disc("du",dm); rx=r.normal(0,.12)
            s.K.add(o,lambda t,e=e,rx=rx:M4.Translation(V((e[1]+rx,e[2]+.5*(t-e[0]),.10+.34*(t-e[0]))))@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Scale(.10+.62*(t-e[0]),4) if 0<t-e[0]<.95 else M4.Translation((0,0,-9))); s.K.val(o,'["a"]',lambda t,e=e:.42*math.sin(math.pi*lin(e[0],e[0]+.95,t)**.5)*(0<t-e[0]<.95))
        s.c=camera(35,6.); s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; bpy.context.scene.render.motion_blur_shutter=.26 if t<CUT else .11; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.b,s.cl,s.sp,s.K)]; s.c.data.dof.focus_distance=3.3 if t<CUT else 1.9+1.2*ss(CUT,END,t)
