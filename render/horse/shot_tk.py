"""test: horseman at a gallop from three sides"""
from kit import *; import field,horse,rider; from horse import *
D=lambda t:11.6*t
def cam(t):
    y=-D(t); a=R(-125) if t<.4 else R(-40) if t<.8 else R(-100) if t<1.2 else R(60); return look((3.3*math.cos(a),y+3.3*math.sin(a),1.85),(0,y+.0,1.62),0)
class Shot:
    def __init__(s,W,H,S): settings(W,H,S); field.sky(); sun(225,42,4.6); field.ground(); s.g=field.Grass(); s.K=Keys(); s.h=rider.Mounted(s.K,lambda t:D(t)/STR,lambda t:(0,-D(t),0,0),act=lambda t:1. if t>1.2 else 0.); s.c=camera(38,11.); s.K.add(s.c,cam); s.c.data.dof.focus_distance=4.4
    def frame(s,f): s.g.frame(0,-D(f/FPS)); [x.frame(f) for x in(s.h,s.K)]
