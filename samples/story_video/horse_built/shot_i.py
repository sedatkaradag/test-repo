"""I: low behind a dark cat that creeps up on the horse; the horse looks the other way"""
from kit import *; import field,horse,flesh,beast; import bones as B; from horse import *; from cues import T0
END=T0["j"]-T0["i"]; K_=set(B.TAIL); under=lambda i,t,O:None if i in K_ else O*0; YAW=R(24)
def state(t):
    lp=B.local("idle",.1+t/5); M=B.deform(B.world(lp)); r=np.eye(4); r[0,0]=r[1,1]=math.cos(YAW); r[0,1]=-math.sin(YAW); r[1,0]=math.sin(YAW); return M,r,.10
def pos(t): return (.52-.20*lin(0,END,t),3.75-1.15*lin(0,END,t),0)
def cam(t): k=ss(0,END,t); q=V(pos(t)); p=q+V((.40-.08*k,.42,1.02-.04*k)); return look(p+V((0,0,.006*math.sin(t*17))),(.02,.2,.90),.8*math.sin(t*2))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(150,38,4.6); field.ground(); s.g=field.Grass(reach=(9,16,12)); s.K=Keys(); s.fl=flesh.Flesh(state); s.sk=Skeleton(state,under); s.ct=beast.Cat(pos,beast.fur(),.75,1.25); s.c=camera(34,8.); s.K.add(s.c,cam)
    def frame(s,f): s.g.frame(0,0); [x.frame(f) for x in(s.fl,s.sk,s.ct,s.K)]; s.c.data.dof.focus_distance=4.1-1.*f/52; s.c.data.dof.aperture_fstop=1.5
