"""finished horse at a gallop (still and cover)"""
from kit import *; import field,horse,body; from horse import *
D=lambda t:11.6*t
def cam(t): a=R(-126-20*t); y=-D(t); return look((3.55*math.cos(a),y+3.55*math.sin(a),.62),(0,y-.35,1.12),1.)
class Shot:
    def __init__(s,W,H,S): settings(W,H,S); field.sky(); sun(205,40,4.6); field.ground(); s.g=field.Grass(); s.b=body.Body(run_state(D)); s.cl=Clods(D,t1=3.); s.c=camera(35,8.); s.K=Keys(); s.K.add(s.c,cam); s.c.data.dof.focus_distance=3.2
    def frame(s,f): s.g.frame(0,-D(f/FPS)); s.b.frame(f); s.cl.frame(f); s.K.frame(f)
