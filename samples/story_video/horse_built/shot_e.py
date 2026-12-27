"""E: muscles sweep over the skeleton, full gallop; then the red goes out of them: no air"""
from kit import *; import field,horse,flesh,parts; import bones as B; from horse import *; from cues import T0
SP=12.4; D=lambda t:SP*t; ST=run_state(D,ph0=.2)
_KEEP=set(B.TAIL)
def under(i,t,O):
    """once the muscles have closed over a bone it is hidden, so nothing pokes through"""
    return None if i in _KEEP or t<.66 else O*0
def cam(t):
    k=ss(0,1.3,t); k2=ss(1.0,2.9,t); y=-D(t); a=R(-150+22*k+16*k2); d=3.75-.35*k-.45*k2; g=V((0,y-.18-.12*k2,1.02+.04*k2)); return look(g+V((d*math.cos(a),d*math.sin(a),-.42+.14*k2+.012*math.sin(t*31))),g,1.2*math.sin(t*2.6))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(205,42,4.6); field.ground(); s.g=field.Grass(); s.fl=flesh.Flesh(ST); s.sk=Skeleton(ST,under); s.h=parts.Hooves(ST); s.sp=parts.Springs(ST,lambda t,q:.3,lambda t,q:1.); s.cl=Clods(D,ph0=.2,t1=4.); s.c=camera(35,8.); s.K=Keys(); s.K.add(s.c,cam); s.K.val(s.fl.o,'["on"]',lambda t:-.05+1.4*ss(.0,.62,t)); s.K.val(s.fl.o,'["tired"]',lambda t:-.2+1.45*lin(1.15,2.75,t)); s.c.data.dof.focus_distance=3.
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.fl,s.sk,s.cl,s.K,s.h,s.sp)]; s.h.o.hide_render=t>.66; s.sp.o.hide_render=t>.55
