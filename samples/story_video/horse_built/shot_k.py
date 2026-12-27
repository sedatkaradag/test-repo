"""K: night. The horse is sleepy, eyes glow in the dark grass; padlocks snap on its knees; it sleeps standing"""
from kit import *; import field,horse,flesh,parts,beast; import bones as B; from horse import *; from cues import T0
T=lambda x:x-T0["k"]; RISK=T(35.47); LOCK=T(36.55); KN=T(37.02); SLP=T(38.40); END=T0["l"]-T0["k"]; K_=set(B.TAIL); under=lambda i,t,O:None if i in K_ else O*0
def drowsy(t): return .75*ss(.1,1.5,t)*(1-ss(RISK-.02,RISK+.12,t))+1.0*ss(SLP-.35,SLP+.55,t)
def wob(t): return ss(.4,1.7,t)*(1-ss(KN,KN+.3,t))*(.5+.5*math.sin(t*5.2))
def state(t):
    d=drowsy(t); w=wob(t); lp=B.local("idle",.1+t/6)
    for n,a in(("neck_01",.16),("neck1",.20),("neck2",.14),("neck_06",.10)): lp=parts.bend(lp,n,a*d)
    M=B.deform(B.world(lp)).copy(); z=.045*w+.012*d
    for i,n in enumerate(B.NAMES): M[i][2,3]-=z*(1. if ("Upr" not in n and "Lwr" not in n and "Leg" not in n and "Hors" not in n and "Foot" not in n and "Toe" not in n) else .72 if "Upr" in n else .30 if "Lwr" in n else 0); M[i][0,3]+=.018*w*math.sin(t*3.1)*(1. if ("Leg" not in n and "Hors" not in n and "Foot" not in n and "Toe" not in n) else 0)
    return M,np.eye(4),.05
def shut(t): return min(1.,max(.85*ss(.2,1.35,t)*(1-ss(RISK-.05,RISK+.05,t)),ss(SLP-.15,SLP+.5,t)*1.05))
LK=[("L","f",LOCK),("R","f",KN+.02),("L","r",KN+.16),("R","r",KN+.28)]
def lpos(t,s,w):
    M,r,_=state(t); sg=1 if s=="L" else -1
    if w=="f": p=(M[B.I("frontLeg.%s_04"%s)]@np.array([(sg*.192)+.005*(1-sg),-.575,.500,1]))[:3]
    else: p=(M[B.I("rearLwr.%s"%s)]@np.array([(sg*.262),.415,.90,1]))[:3]
    return V(p)
def cam(t):
    k=ss(T(35.95),LOCK-.08,t); k2=ss(KN+.22,KN+.85,t); a=R(-58-6*ss(0,2.4,t)); g=V((.0,-.12,1.02)); d=4.05-.25*ss(0,2.4,t); P0=g+V((d*math.cos(a),d*math.sin(a),-.05)); q=lpos(LOCK,"L","f")+V((0,.0,.02)); a1=R(-64); P1=q+V((.98*math.cos(a1),.98*math.sin(a1),.10)); a2=R(-62-9*ss(KN,END,t)); d2=3.75-.45*ss(KN+.5,END,t); g2=V((-.02,-.36,1.10)); P2=g2+V((d2*math.cos(a2),d2*math.sin(a2),-.10)); p=P0.lerp(P1,k).lerp(P2,k2); gg=g.lerp(q,k).lerp(g2,k2); sh=.014*math.exp(-max(0,t-LOCK)*12)*math.sin((t-LOCK)*70)*(t>LOCK); return look(p,gg+V((0,0,sh)),.6*math.sin(t*1.4))
def night():
    w=field.sky(top=(.006,.018,.085),mid=(.016,.050,.20),hor=(.085,.17,.42)); nt=w.node_tree; L=nt.links.new; bg=nt.nodes["Background"]; src=bg.inputs[0].links[0].from_socket; g=N(nt,"ShaderNodeNewGeometry"); vo=N(nt,"ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=95.; L(g.outputs["Incoming"],vo.inputs["Vector"]); mr=N(nt,"ShaderNodeMapRange",i1=.0,i2=.085,i3=1.,i4=0.); L(vo.outputs["Distance"],mr.inputs[0]); sp=N(nt,"ShaderNodeSeparateColor"); L(vo.outputs["Color"],sp.inputs[0]); th=N(nt,"ShaderNodeMapRange",i1=.55,i2=1.,i3=0.,i4=2.6); L(sp.outputs[0],th.inputs[0]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mr.outputs[0],mu.inputs[0]); L(th.outputs[0],mu.inputs[1]); ad=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="ADD",i0=1.); L(src,ad.inputs[6]); cb=N(nt,"ShaderNodeCombineColor"); [L(mu.outputs[0],cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],ad.inputs[7]); L(ad.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.5
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,1.05); night(); sun(-20,46,2.5,.01,(.66,.80,1.)); f2=sun(120,30,1.5,.05,(.55,.70,1.)); field.ground(); s.g=field.Grass(reach=(9,20,10)); s.K=Keys(); s.fl=flesh.Flesh(state); s.sk=Skeleton(state,under); s.e=parts.Eyes(s.K,state,lambda t:1.,shut); mm=bpy.data.materials.new("moon"); mm.use_nodes=True; nt=mm.node_tree; em=N(nt,"ShaderNodeEmission",i1=5.); em.inputs[0].default_value=(1.,.96,.84,1); nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0]); s.mo=ico("moon",20,mm,4); s.mo.location=(-330,560,225); s.mo.visible_shadow=False
        dm=beast.fur(); C=[((-1.75,2.7),-.25,0),((1.55,3.6),.12,.10),((-.55,4.6),.0,.22),((-3.0,4.4),-.3,.30)]; s.cs=[]
        for (x,y),yw,dl in C:
            c=beast.Cat(lambda t,x=x,y=y,dl=dl:(x,y-.10*t,-.75+.72*ss(RISK-.18+dl,RISK+.12+dl,t)-.8*ss(KN+.3,KN+.8,t)),dm,.9,.4,yaw=lambda t,yw=yw:yw,glow=9.); s.cs.append(c)
        for k,(sd,w,ts) in enumerate(LK):
            b,sh,hk,hb=parts.padlock(f"lk{k}",1.25 if w=="f" else 1.35); az=R(-64+90) if sd=="L" else R(-116+90)
            def base(t,sd=sd,w=w,ts=ts,az=az): u=lin(ts-.42,ts-.06,t); q=(1-u)**1.6; dr=V((.8 if sd=="L" else -.5,-.9,.55)); sc=1+.16*math.exp(-max(0,t-ts)*12)*math.sin(max(0,t-ts)*50); return M4.Translation(lpos(t,sd,w)+V((.030 if sd=="L" else -.030,-.030,0))+dr*q*1.4+V((0,0,0 if t>ts-.42 else -9)))@Q((0,0,1),az+4*q).to_matrix().to_4x4()@Q((1,0,0),2.5*q).to_matrix().to_4x4()@M4.Scale(sc,4)
            for o in(b,hk,hb): s.K.add(o,base)
            s.K.add(sh,lambda t,base=base,ts=ts:base(t)@M4.Translation((0,0,.036*(1-lin(ts-.05,ts,t))))@Q((0,0,1),.55*(1-lin(ts-.09,ts-.02,t))).to_matrix().to_4x4())
        zm=pbr("z",(1.,.86,.35),.4,0,0,1.6); s.z=[]
        for k in range(3):
            cu=bpy.data.curves.new("z","FONT"); cu.body="Z"; cu.extrude=.02; cu.bevel_depth=.006; cu.align_x="CENTER"; cu.align_y="CENTER"; o=bpy.data.objects.new("z",cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(zm); t0=SLP+.20+.36*k
            def fz(t,k=k,t0=t0): u=t-t0; M,_,_2=state(t); h=(M[B.I("neck_06")]@np.array([.1,-.95,1.95,1]))[:3]; return M4.Translation(V(h)+V((.16+.10*math.sin(u*3+k),-.02,.05+.30*u)))@cam(t).to_quaternion().to_matrix().to_4x4()@Q((0,0,1),-.2+.15*math.sin(u*4)).to_matrix().to_4x4()@M4.Scale((.16+.16*u)*min(1,u*6) if u>0 else 1e-4,4)
            s.K.add(o,fz)
        s.c=camera(37,8.); s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; s.g.frame(0,0); [x.frame(f) for x in[s.fl,s.sk,s.K]+s.cs]; k=ss(T(35.95),LOCK-.08,t)-ss(KN+.22,KN+.85,t); s.c.data.dof.focus_distance=3.7-2.75*max(0,k)
