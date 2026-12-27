"""C: the toe is mended; a big toe comes up beside it, its nail jumps off, grows and wraps around the bone: a hoof"""
from kit import *; import field,horse,parts; import bones as B, shot_b as SB; from horse import *; from cues import T0
T=lambda x:x-T0["c"]; POP,WR0,WR1,DONE,END=T(8.42),T(8.80),T(9.55),T(10.02),T0["d"]-T0["c"]
state=lambda t:SB.state(3.2+t)
c0,RT=parts.hoof_table(); NH,NA=RT.shape; YAW=.42
_M=state(0); GF=(_M[1]@_M[0][B.I("frontFoot.L")]); HC=(GF@np.array([c0[0],c0[1],.05,1]))[:3]          # where the near front hoof really stands
TOEP=V((HC[0]+.125,HC[1]+.045,0)); TS=1.45
def toe_z(t): return -.30+.30*back(lin(.10,.42,t),1.4)-.34*ss(WR1,WR1+.35,t)
def nail(t):
    """(2*NH*NA) points: outer and inner sheet"""
    a=np.linspace(-np.pi,np.pi,NA); u=(a/np.pi)[None]; v=np.linspace(-1,1,NH)[:,None]; q=.86; U_=u*np.sqrt(1-q*v*v/2); V_=v*np.sqrt(1-q*u*u/2)
    k1=ss(POP,WR0+.05,t); k2=ss(WR0,WR1,t); hop=math.sin(math.pi*lin(POP,WR0+.1,t)); st=1+.07*math.sin(lin(WR1,WR1+.25,t)*math.pi); out=[]
    for ly in(0,1):
        aa=U_*1.02+YAW; r0=.0372*TS+.0026*(1-ly); P0=np.stack([TOEP.x+r0*np.sin(aa),TOEP.y-r0*np.cos(aa),.103+.036*V_+toe_z(min(t,POP))],2)
        a1=U_*1.10+YAW*1.1; r1=.095+.005*(1-ly); P1=np.stack([HC[0]+.045+r1*np.sin(a1),HC[1]-.085-r1*np.cos(a1)+.05,.085+.085*V_],2)
        a2=(a*(.30+.70*k2)*.997)[None]*np.ones((NH,1)); r2=np.array([np.interp(a2[i],a,RT[i]) for i in range(NH)])+(.0030 if ly==0 else -.0045); z2=.003+.092*(v+1)/2; P2=np.stack([c0[0]+r2*np.sin(a2)*st,c0[1]-r2*np.cos(a2)*st,z2*np.ones((1,NA)),np.ones((NH,NA))],2)@GF[:3].T
        P=P0*(1-k1)+P1*k1; P[...,2]+=.05*hop*(1-k2); out.append((P*(1-k2)+P2*k2).reshape(-1,3))
    return np.concatenate(out)
P3=B.FL["p3"]
def under(i,t,O):
    if i==SB.PART: return O*0
    if i==P3: k=1-.24*ss(WR0+.2,WR1,t); c=(O@np.r_[B.CEN[i],1])[:3]; X=np.eye(4); X[:3,:3]*=k; X[:3,3]=c*(1-k); return X@O
def nail_mat():
    m=pbr("nail",(.9,.6,.5),.20,0,.7); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; a=N(nt,"ShaderNodeAttribute",attribute_name="nh"); r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(.93,.62,.55,1); e[1].position=1.; e[1].color=(.97,.95,.88,1); q=e.new(.17); q.color=(.92,.58,.50,1); q=e.new(.24); q.color=(.86,.30,.25,1); q=e.new(.80); q.color=(.88,.34,.28,1); q=e.new(.845); q.color=(.97,.94,.86,1); L(a.outputs["Fac"],r.inputs[0]); hm=N(nt,"ShaderNodeTexNoise",i2=3.,i3=4.); at=N(nt,"ShaderNodeAttribute",attribute_name="na"); mp=N(nt,"ShaderNodeCombineXYZ"); m1=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=1.); L(at.outputs["Fac"],m1.inputs[0]); m2=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=6.); L(a.outputs["Fac"],m2.inputs[0]); L(m1.outputs[0],mp.inputs[0]); L(m2.outputs[0],mp.inputs[1]); L(mp.outputs[0],hm.inputs[0]); r2=N(nt,"ShaderNodeValToRGB"); e=r2.color_ramp.elements; e[0].position=.3; e[0].color=(.10,.062,.042,1); e[1].position=.7; e[1].color=(.21,.14,.095,1); L(hm.outputs[0],r2.inputs[0]); o=N(nt,"ShaderNodeAttribute",attribute_name="age",attribute_type="OBJECT"); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); L(o.outputs["Fac"],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); L(r2.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs["Base Color"]); return m
def cam(t):
    k=ss(0,.45,t); k2=ss(DONE-.25,END,t); q=V((HC[0]+.055*(1-ss(WR0,WR1,t)),HC[1]+.01,.055)); d=.78-.02*ss(.1,.6,t)-.14*ss(WR0,DONE,t)+.06*k2; a=R(-64+9*ss(.2,WR1,t)-4*k2); sh=.006*math.exp(-max(0,t-DONE)*9)*math.sin((t-DONE)*70)*(t>DONE); g=q+V((0,0,.01*k2+sh)); return look(g+V((d*math.cos(a),d*math.sin(a),.085+.02*k2)),g,.8*math.sin(t*3))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(-20,44,4.6); field.ground(); s.g=field.Grass(reach=(9,26,10)); bm=horse.bone_mat(); s.K=Keys(); s.b=SB.Break(SB.PART,bm,state,lambda t:.9*(1-lin(.02,.20,t)))
        s.sk=Skeleton(state,under,bm); s.c=camera(45,7.); s.K.add(s.c,cam)
        sk=pbr("skin",(.86,.52,.36),.42,0,.12); sk.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=.25; sk.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value=(.02,.008,.004); import people; v,f=people.join([people.capsule((0,0,-.12),(0,0,.030),.031,.031,32,10),people.capsule((0,0,.03),(0,0,.088),.032,.0365,32,10),people.capsule((0,.010,.05),(0,.008,.09),.030,.032,32,8)]); s.toe=mesh("toe",v*TS*np.array([1,1,.95]),f,sk); s.toe.modifiers.new("ss","SUBSURF").render_levels=1; s.K.add(s.toe,lambda t:M4.Translation(TOEP+V((0,0,toe_z(t))))@Q((0,0,1),YAW).to_matrix().to_4x4())
        n=NH*NA; i=np.arange(NH-1)[:,None]*NA; j=np.arange(NA-1)[None]; q=np.stack([i+j,i+j+1,i+NA+j+1,i+NA+j],2).reshape(-1,4); F=[q,q[:,::-1]+n]; e0,e1=np.arange(NA-1),np.arange(NA-1)+(NH-1)*NA; F+=[np.stack([e0+1,e0,e0+n,e0+n+1],1),np.stack([e1,e1+1,e1+n+1,e1+n],1)]; g0=np.arange(NH-1)*NA; F+=[np.stack([g0,g0+NA,g0+NA+n,g0+n],1),np.stack([g0+NA-1+NA,g0+NA-1,g0+NA-1+n,g0+NA-1+NA+n],1)]
        s.n=mesh("nail",nail(0),np.concatenate(F),nail_mat()); [s.n.data.attributes.new(k,"FLOAT","POINT").data.foreach_set("value",x.astype(np.float32)) for k,x in(("nh",np.tile(np.repeat(np.linspace(0,1,NH),NA),2)),("na",np.tile(np.tile(np.linspace(-8,8,NA),NH),2)))]; s.nm=Moving(s.n,nail); s.K.val(s.n,'["age"]',lambda t:ss(WR1-.05,DONE+.05,t)); s.sole=mesh("sole",*parts.hoof_faces(("frontFoot.L",),.012)[:2],parts.hoof_mat("solem")); s.K.add(s.sole,lambda t:M4(GF.tolist()) if t>WR1 else M4.Translation((0,0,-9)))
        s.h3=parts.Hooves(state,("frontFoot.R","rearFoot.L","rearFoot.R")); s.h3.o.hide_render=True
    def frame(s,f): t=f/FPS; s.g.frame(0,0); [x.frame(f) for x in(s.sk,s.b,s.nm,s.h3,s.K)]; s.h3.o.hide_render=t<DONE; s.c.data.dof.focus_distance=(cam(t).translation-V((.25,-.62,.06))).length
