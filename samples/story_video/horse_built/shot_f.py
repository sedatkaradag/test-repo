"""F: see-through galloping horse, a red spare tank opens and the blood runs into the body"""
from kit import *; import field,horse,body; import bones as B; from horse import *; from cues import T0
SP=11.6; D=lambda t:SP*t; ST=run_state(D); OPEN=19.77-T0['f']; END=T0['g']-T0['f']
C0=np.array([.225,.17,1.175])
# vessels in the rest pose: polyline, radius, distance from the tank where it starts
_mir=lambda P:[(.01-x,y,z) for x,y,z in P]
LEG_F=[(.03,-.30,1.16),(.12,-.42,1.02),(.17,-.45,.90),(.19,-.47,.70),(.195,-.485,.50),(.205,-.485,.30),(.215,-.50,.17),(.22,-.56,.06)]; LEG_H=[(.02,.55,1.30),(.12,.58,1.15),(.19,.52,.95),(.225,.58,.72),(.235,.68,.54),(.26,.66,.32),(.285,.64,.17),(.305,.58,.06)]
VES=[([tuple(C0+(0,.02,.08)),(.06,.20,1.31),(.01,.10,1.33),(.01,-.10,1.33),(.01,-.25,1.27),(.015,-.33,1.16)],.032,0.),([(.01,.10,1.33),(.01,.35,1.33),(.01,.55,1.31),(.01,.68,1.34)],.026,.38),([(.015,-.33,1.16),(.01,-.46,1.28),(.02,-.60,1.42),(.03,-.63,1.60),(.03,-.72,1.78),(.04,-.85,1.82),(.045,-.98,1.76)],.024,.85),(LEG_F,.020,.88),(_mir(LEG_F),.020,.88),(LEG_H,.023,.86),(_mir(LEG_H),.023,.86)]
VES+=[([(.01,y,1.33),(sg*.10,y+.01,1.31),(sg*.19,y+.03,1.20),(sg*.205,y+.05,1.05),(sg*.15,y+.05,.93)],.0085,.30+abs(y-.10)) for y in(-.18,-.08,.02,.12,.22) for sg in(-1,1)]
def tubes():
    V_,F,Aa=[],[],[]; o=0
    for P,r,s0 in VES:
        C=B.curve(P,60); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); x=np.cross(T,[.3,.2,1.]); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(T,x); a=np.linspace(0,2*np.pi,10,endpoint=False); taper=1-.45*d/d[-1]; v=C[:,None]+(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None])*(r*taper)[:,None,None]; n=len(C); i=np.arange(n-1)[:,None]*10; j=np.arange(10)[None]; F.append(o+np.stack([i+j,i+(j+1)%10,i+10+(j+1)%10,i+10+j],2).reshape(-1,4)); V_.append(v.reshape(-1,3)); Aa.append(np.repeat(s0+d,10)); o+=n*10
    return np.concatenate(V_),np.concatenate(F),np.concatenate(Aa)
def blood_mat(name="blood",flow=False):
    m=pbr(name,(.75,.008,.010),.16,0,.6); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(1,.03,.02,1); b.inputs["Emission Strength"].default_value=.35
    if flow:
        a=N(nt,"ShaderNodeAttribute",attribute_name="d"); o=N(nt,"ShaderNodeAttribute",attribute_name="flow",attribute_type="OBJECT"); s=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(o.outputs["Fac"],s.inputs[0]); L(a.outputs["Fac"],s.inputs[1]); on=N(nt,"ShaderNodeMapRange",i1=-.02,i2=.02,i3=0.,i4=1.); L(s.outputs[0],on.inputs[0]); c=N(nt,"ShaderNodeMix",data_type="RGBA"); c.inputs[6].default_value=(.55,.42,.46,1); c.inputs[7].default_value=(.85,.008,.010,1); L(on.outputs[0],c.inputs[0]); L(c.outputs[2],b.inputs["Base Color"]); al=N(nt,"ShaderNodeMapRange",i3=.22,i4=1.); L(on.outputs[0],al.inputs[0]); L(al.outputs[0],b.inputs["Alpha"])
        w=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=26.); L(s.outputs[0],w.inputs[0]); si=N(nt,"ShaderNodeMath",operation="SINE"); L(w.outputs[0],si.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i1=-1.,i2=1.,i3=.25,i4=1.7); L(si.outputs[0],mr.inputs[0]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(mr.outputs[0],mu.inputs[0]); L(on.outputs[0],mu.inputs[1]); L(mu.outputs[0],b.inputs["Emission Strength"])
    return m
class Tank:
    """clear jerrycan with metal corners and a cap; the blood inside sinks after the cap opens"""
    def __init__(s,K):
        gm=body.glass_mat("can",(1.,.72,.70),.10,.75,1.6); me=pbr("steel",(.80,.80,.82),.22,1.); s.b=blood_mat(); L=s.L=[]; S=(.13,.36,.31)
        L.append((box("can",*S,gm,bev=.035),M4()))
        s.liq=box("liq",S[0]*.86,S[1]*.90,S[2]*.88,s.b,bev=.028)
        for sg in(-1,1): L.append((box(f"rib{sg}",S[0]*1.04,.022,S[2]*1.04,me,bev=.008),M4.Translation((0,sg*.085,0))))
        L.append((tube([(0,-.07,S[2]/2),(0,-.07,S[2]/2+.045),(0,.05,S[2]/2+.045),(0,.05,S[2]/2)],.010,me,"handle"),M4())); s.neck=tube([(0,.105,S[2]/2-.01),(0,.105,S[2]/2+.035)],.026,me,"neck"); L.append((s.neck,M4())); s.cap=tube([(0,0,0),(0,0,.022)],.034,pbr("cap",(1.,.62,.02),.3,0,.4),"cap")
        def base(t): M,r,_=ST(t); A=M4((r@M[B.I("spine_03")]).tolist())@M4.Translation(C0); return A@M4.Diagonal((1,1,1,1))
        for o,m in L: K.add(o,lambda t,m=m:base(t)@m)
        def lq(t): f=1-.72*ss(OPEN+.1,END,t); sl=.05*math.sin(t*22); return base(t)@M4.Translation((0,0,-S[2]*.44*(1-f)))@Q((1,0,0),sl*(1-f)*3).to_matrix().to_4x4()@M4.Diagonal((1,1,max(.05,f),1))
        K.add(s.liq,lq); K.add(s.cap,lambda t:base(t)@M4.Translation((0,.105,S[2]/2+.035+.12*ss(OPEN-.25,OPEN,t)))@Q((1,0,0),1.9*ss(OPEN-.2,OPEN+.05,t)).to_matrix().to_4x4()@Q((0,0,1),9*ss(OPEN-.45,OPEN-.1,t)).to_matrix().to_4x4())
def cam(t):
    k=ss(.15,1.25,t); k2=ss(OPEN+.10,OPEN+.95,t); y=-D(t); a=R(-56+34*k-36*k2); d=4.0-1.75*k+1.45*k2; g=V((.10*k*(1-k2),y-.22+.36*k-.38*k2,1.05+.10*k-.10*k2)); return look(g+V((d*math.cos(a),d*math.sin(a),-.30+.36*k-.36*k2)),g,1.0*math.sin(t*2.3))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); bpy.context.scene.cycles.transparent_max_bounces=24; field.sky(); sun(-25,44,4.4); field.ground(); s.g=field.Grass(); s.K=Keys(); s.b=body.Body(ST,body.glass_mat(lo=.17,hi=.95,p=1.5)); s.sk=Skeleton(ST); s.cl=Clods(D,t1=5.); s.c=camera(35,8.); s.K.add(s.c,cam)
        v,f,d=tubes(); o=mesh("vessels",v,f,blood_mat("flow",True)); a=o.data.attributes.new("d","FLOAT","POINT"); a.data.foreach_set("value",d.astype(np.float32)); s.ve=body.Attached(o,ST,v); s.K.val(o,'["flow"]',lambda t:-.1+2.6*lin(OPEN,OPEN+.95,t)**.85); s.t=Tank(s.K)
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.b,s.sk,s.cl,s.ve,s.K)]; s.c.data.dof.focus_distance=2.6
