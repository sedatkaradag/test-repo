"""100:2  Before sunrise: hooves strike the rocks, sparks fly. Low beside the galloping feet, slowed down. local 0 - 3.27 s"""
from kit import *; import field,land,rider,parts; import bones as B; from horse import *
END=3.27; SL=.62; SP=11.*SL; D=lambda t:SP*t; HS=[(0.,0.,.10),(-1.25,1.55,.52),(1.45,.9,.77)]
def cam(t):
    k=ss(0,END,t); y=-D(t); a=R(-165+30*k); d=2.05+.75*k; g=V((0,y-.35,.42+.22*k)); return look(g+V((d*math.cos(a),d*math.sin(a),-.13+.03*k+.007*math.sin(t*23))),g,1.6*math.sin(t*1.9))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,1.05); bpy.context.scene.cycles.transparent_max_bounces=40; field.sky(top=(.010,.022,.085),mid=(.035,.075,.22),hor=(.62,.30,.16),E=1.1,soft=True); sun(60,8,2.2,.03,(1.,.58,.32)); sun(-140,38,.95,.4,(.55,.68,1.)); land.ground((.045,.040,.042),(.16,.135,.12),haze=(.14,.12,.16),h=lambda X,Y:land.hills(X,Y,60,16)); s.K=Keys(); land.stones(2600,(-7,7,-32,16),(.012,.13),3,(.22,.19,.175),.45,gap=None)
        s.h=[rider.Mounted(s.K,lambda t,p=p:p+D(t)/STR,lambda t,x=x,y=y:(x,y-D(t),0,0),coat=c,seed=.1+i*.31,cloak=q) for i,((x,y,p),c,q) in enumerate(zip(HS,(1.,(.40,.21,.11),(.16,.12,.10)),(((.012,.075,.035),(.70,.43,.10)),((.30,.25,.17),(.35,.08,.03)),((.16,.02,.02),(.70,.43,.10)))))]
        ev=[e for (x,y,p) in HS for e in land.contacts(D,y0=y,x=x,ph0=p,t1=END+.5)]; ev.sort(); s.ev=ev; s.sp=land.Sparks(ev,s.K,190,5,SL,1.6,E=17.,light=16.,wd=.42,fol=lambda t:-D(t),ln=1.15); r=np.random.default_rng(3); land.Dust(s.K,[(e[0],e[1]+r.normal(0,.06),e[2],.08,r.normal(0,.25),r.uniform(.3,1.2),.35,1.1/SL*.6,.07,.45,.32) for e in ev if e[0]>-1],cam,(.55,.42,.36),.35); s.c=camera(38,4.5); s.K.add(s.c,cam)
    def frame(s,f): bpy.context.scene.render.motion_blur_shutter=.13; [x.frame(f) for x in s.h+[s.sp,s.K]]; s.c.data.dof.focus_distance=2.0+.6*ss(0,END,f/FPS)
