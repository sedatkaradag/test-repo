"""'Allah did.' + 100:1  First light: the free horse gallops and pants; bridle, breast collar and saddle run over it, then its rider appears; two more come up beside it. local 0 = 44.6 s, 4.74 s long"""
from kit import *; import field,land,rider,parts; import bones as B; from horse import *; from cues import T0,REC,D1
R0_=REC-T0["n"]; END=REC+D1-T0["n"]; SP=10.6; D=lambda t:SP*t; PH=.1
def ease(a,b): return lambda t:-.08+1.30*ss(a,b,t)
TK,RI=ease(R0_+.10,R0_+1.15),ease(R0_+.85,R0_+1.85)
def cam(t):
    y=-D(t); k=ss(0,END,t); a=R(-150+44*k); d=3.75+.95*ss(R0_+.7,END,t); g=V((0,y-.30+.25*ss(R0_+.8,END,t),1.18+.34*ss(R0_+.6,R0_+2.,t))); return look(g+V((d*math.cos(a),d*math.sin(a),-.42+.12*k+.010*math.sin(t*29))),g,1.1*math.sin(t*1.7))
def side(x,y1,t1):
    """comes up from behind and settles beside the first horse"""
    return lambda t:(x*(1+.5*(1-ss(t1-1.3,t1,t))),y1+7.5*(1-ss(t1-1.6,t1,t))-D(t),0.,0.)
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,1.0); bpy.context.scene.cycles.transparent_max_bounces=40; field.sky(top=(.018,.045,.17),mid=(.16,.17,.36),hor=(1.9,.78,.26),E=1.05,soft=True); sun(68,8,4.6,.02,(1.,.58,.30)); sun(-130,36,1.35,.4,(.60,.72,1.)); land.ground((.075,.060,.048),(.24,.185,.13),haze=(.42,.28,.24),h=lambda X,Y:land.hills(X,Y,60,16),hz=(30.,400.,0.,.75)); s.K=Keys(); land.stones(1500,(-8,8,-60,16),(.010,.07),3,(.26,.21,.17),.45)
        s.h=[rider.Mounted(s.K,lambda t:PH+D(t)/STR,lambda t:(0,-D(t),0,0),on=TK,ron=RI,seed=.1),rider.Mounted(s.K,lambda t:PH+.36+D(t)/STR,side(-1.75,1.9,END-.35),coat=(.42,.22,.12),cloak=((.34,.29,.20),(.40,.10,.04)),tint=(.95,.85,.75),seed=.4,lod=True),rider.Mounted(s.K,lambda t:PH+.66+D(t)/STR,side(1.85,2.5,END-.1),coat=(.17,.13,.11),cloak=((.17,.02,.02),(.70,.43,.10)),tint=(.8,.85,.95),seed=.7,lod=True)]
        bm=parts.sprite_mat("breath",(1.,.80,.66),1.05); q0=np.array([.005,-1.175,1.62,1.]); rig=s.h[0].rig
        for k in range(20):
            t0=.12+.555*(k//2)+(.07 if k%2 else 0); o=parts.disc("br",bm); o.visible_shadow=False
            def fb(t,t0=t0,k=k):
                u=t-t0
                if not 0<u<.52: return M4.Translation((0,0,-99))
                M,r_,_=rig(t0); p=(r_@M[B.I("neck_06")]@q0)[:3]; return M4.Translation(V((p[0]+(.05 if k%2 else -.05)*(1+3*u),p[1]-D(t0)-SP*.94*u-.10*u,p[2]-.10*u+.18*u*u)))@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Scale(.07+.60*u,4)
            s.K.add(o,fb); s.K.val(o,'["a"]',lambda t,t0=t0:.85*math.sin(math.pi*lin(t0,t0+.52,t)**.6)*(t0<t<t0+.52))
        r=np.random.default_rng(4); ev=[e for e in land.contacts(D,ph0=PH,t1=END+.4) if e[0]>-1.2]; land.Dust(s.K,[(e[0],e[1]+r.normal(0,.08),e[2]+.1,.10,r.normal(0,.3),r.uniform(-.3,.9),r.uniform(.3,.7),1.2,.10,.80,.42) for e in ev],cam,(.95,.58,.36),.75); s.c=camera(35,6.); s.K.add(s.c,cam)
    def frame(s,f): [x.frame(f) for x in s.h+[s.K]]; s.c.data.dof.focus_distance=3.3+.8*ss(R0_+.7,END,f/FPS)
