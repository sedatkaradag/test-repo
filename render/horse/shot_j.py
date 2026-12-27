"""J: two eyes sit in front like a person's, slide to the sides, and the view opens all around the horse"""
from kit import *; import field,horse,flesh,parts,beast; import bones as B; from horse import *; from cues import T0
T=lambda x:x-T0["j"]; M0,M1=T(30.72),T(31.12); UP=T(31.45); RING=T(32.05); END=T0["k"]-T0["j"]; K_=set(B.TAIL); under=lambda i,t,O:None if i in K_ else O*0
def state(t):
    lp=B.local("idle",.1+t/5); lp=parts.bend(lp,"neck_06",.10+.04*math.sin(t*3)); M=B.deform(B.world(lp)); return M,np.eye(4),.06
def side(t): return back(lin(M0,M1,t),1.5)
def shut(t): return max([math.exp(-((t-b)/.055)**2) for b in(.35,M0-.12,M1+.12,2.55)]+[0])
def eyelook(t): return (.55*math.sin(t*7)*(1-ss(M0-.2,M0,t)) ,0)
CATP=lambda t:(.95-.05*t,4.4-2.75*ss(0,RING+.40,t)+4.2*ss(RING+.62,END+.2,t)**1.2,0)
def cam(t):
    k=ss(UP,UP+.75,t); a=R(-93+26*ss(M0-.1,M1+.3,t)); H0=V((.0,-1.02,1.80)); p1=H0+V((1.42*math.cos(a),1.42*math.sin(a),.10)); p2=V((.25,-1.4,12.6)); p=p1.lerp(p2,k); p.y-=1.5*math.sin(k*math.pi); g=H0.lerp(V((.0,-.15,.6)),k); m=look(p,g); return m
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); bpy.context.scene.cycles.transparent_max_bounces=20; field.sky(); sun(-60,50,4.6); field.ground(); s.g=field.Grass(reach=(9,14,12)); s.K=Keys(); s.fl=flesh.Flesh(state); s.sk=Skeleton(state,under); s.e=parts.Eyes(s.K,state,side,shut,eyelook)
        # field of view: a disc sector around the head, 350 degrees, open only right behind the tail
        n=176; m=8; an=np.linspace(-np.pi/2-R(175),-np.pi/2+R(175),n); rr=np.linspace(.55,1.,m); s.base=np.stack([np.cos(an)[None]*rr[:,None],np.sin(an)[None]*rr[:,None]],2); i=np.arange(m-1)[:,None]*n; j=np.arange(n-1)[None]; f=np.stack([i+j,i+j+1,i+n+j+1,i+n+j],2).reshape(-1,4)
        mt=bpy.data.materials.new("view"); mt.use_nodes=True; nt=mt.node_tree; L=nt.links.new; em=N(nt,"ShaderNodeEmission",i1=1.5); em.inputs[0].default_value=(1.,.70,.06,1); tr=N(nt,"ShaderNodeBsdfTransparent"); at=N(nt,"ShaderNodeAttribute",attribute_name="r"); rp=N(nt,"ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.12,.12,.12,1); e[1].position=1; e[1].color=(.9,.9,.9,1); q=e.new(.86); q.color=(.34,.34,.34,1); q=e.new(.90); q.color=(.9,.9,.9,1); L(at.outputs["Fac"],rp.inputs[0]); mx=N(nt,"ShaderNodeMixShader"); L(rp.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs[0])
        def ring(t):
            u=lin(RING,RING+.62,t); R0=2.62*ss(0,.25,u) if u>0 else 0; sweep=ss(.05,1,u); a=an.copy(); c=-np.pi/2; a=c+(a-c)*max(.02,sweep); X=np.stack([np.cos(a)[None]*rr[:,None]*R0,np.sin(a)[None]*rr[:,None]*R0-.75,np.full((m,n),.16 if u>0 else -3.)],2); return X.reshape(-1,3)
        s.r=mesh("ring",ring(9),f,mt); a=s.r.data.attributes.new("r","FLOAT","POINT"); a.data.foreach_set("value",np.repeat(np.linspace(0,1,m),n).astype(np.float32)); s.rm=Moving(s.r,ring); s.r.visible_shadow=False
        cm=beast.fur(); s.ct=beast.Cat(CATP,cm,.5,1.6,yaw=lambda t:math.pi*ss(RING+.45,RING+.72,t)); s.c=camera(48,5.); s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; s.g.frame(0,0); [x.frame(f) for x in(s.fl,s.sk,s.rm,s.ct,s.K)]; k=ss(UP,UP+.75,t); s.c.data.dof.focus_distance=1.35+10.6*k; s.c.data.dof.aperture_fstop=5+8*k
