"""L: the real coat, mane and tail run over the galloping horse from nose to tail"""
from kit import *; import field,horse,flesh,body,parts; import bones as B; from horse import *; from cues import T0
END=T0["m"]-T0["l"]; A0,A1=.12,1.55; SP=11.6; D=lambda t:SP*t; ST=run_state(D,ph0=.35); K_=set(B.TAIL); skin=lambda t:-.12+1.30*ss(A0,A1,t)**.9
def under(i,t,O): return None if (i in K_ and skin(t)<.95) else O*0
def cam(t): k=ss(0,END,t); y=-D(t); a=R(-150+34*k); d=3.75-.15*k; g=V((0,y-.26,1.10)); return look(g+V((d*math.cos(a),d*math.sin(a),-.42+.10*k+.010*math.sin(t*31))),g,1.2*math.sin(t*2.2))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(210,42,4.5); field.ground(); s.g=field.Grass(); s.K=Keys(); s.fl=flesh.Flesh(ST); s.b=body.Body(ST,body.coat_mat(reveal=True)); s.b.o["skin"]=0.; s.sk=Skeleton(ST,under); s.e=parts.Eyes(s.K,lambda t:ST(t) if skin(t)<.13 else (ST(t)[0]*0+np.eye(4)*0,np.diag([1e-4,1e-4,1e-4,1.])@M4.Translation((0,0,-9)),0),lambda t:1.,lambda t:0.) if 0 else None; s.cl=Clods(D,ph0=.35,t1=5.); s.c=camera(35,8.); s.K.add(s.c,cam); s.K.val(s.b.o,'["skin"]',skin); s.K.val(s.fl.o,'["on"]',lambda t:1.10-1.2*skin(t))
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.fl,s.b,s.sk,s.cl,s.K)]; s.c.data.dof.focus_distance=3.3
