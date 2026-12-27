"""100:4  A wall of dust rises behind the galloping riders. local 0 - 3.08 s"""
from kit import *; import field,land,rider,parts; import bones as B; from horse import *
END=3.08; SP=12.; D=lambda t:SP*t
R0=[(0.,0.,.0),(-2.3,1.9,.33),(2.2,2.5,.62),(-4.6,4.6,.0),(4.5,5.0,.33),(-.4,5.6,.62),(-6.9,7.6,.33),(6.6,8.,.0),(2.2,8.8,.33),(-2.7,9.4,.62)]
def cam(t):
    """leads the riders, then lets them thunder past on both sides until the dust swallows the lens"""
    k=ss(1.05,END+.35,t); k0=ss(0,1.2,t); y=-D(t)-5.0+10.2*k**1.25; x=-2.9+4.0*ss(.1,1.25,t); return look((x,y,1.05+.30*k0+.95*k+.014*math.sin(t*27)),(.15*(1-k)+.7*k,y+7.5,1.75+.55*k),1.2*math.sin(t*2.2))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.80); bpy.context.scene.cycles.transparent_max_bounces=64; field.sky(top=(.07,.20,.55),mid=(.80,.46,.22),hor=(3.2,1.45,.36)); sun(48,17,8.,.02,(1.,.68,.36)); sun(-125,40,2.0,.6,(.82,.87,1.)); land.ground((.22,.14,.075),(.50,.35,.20),haze=(.86,.56,.32),h=lambda X,Y:land.hills(X,Y,70,14),hz=(20.,260.,.0,.85)); s.K=Keys(); land.stones(900,(-9,9,-46,12),(.012,.09),6,(.40,.29,.19),.5)
        C=[(1.,((.012,.075,.035),(.70,.43,.10)),(1,1,1)),((.42,.22,.12),((.34,.29,.20),(.40,.10,.04)),(.95,.85,.75)),((.17,.13,.11),((.17,.02,.02),(.70,.43,.10)),(.8,.85,.95))]; P=[0.,.33,.62]; s.h=[rider.Mounted(s.K,lambda t,p=p:p+D(t)/STR,[(lambda t,x=x,y=y:(x,y-D(t),0.,0.)) for x,y,q in R0 if q==p],coat=c[0],cloak=c[1],tint=c[2],seed=.1+.3*i,lod=i>0,act=lambda t:ss(1.3,2.1,t)) for i,(p,c) in enumerate(zip(P,C))]
        r=np.random.default_rng(7); du=[]
        for x,y0,p in R0:
            for k in range(int((END+1.9)/.17)):
                t0=-1.9+k*.17+r.uniform(0,.06); du.append((t0,x+r.normal(0,.35),y0-D(t0)+1.0,.25,r.normal(0,.7),r.uniform(-2.2,-.2),r.uniform(.9,2.4),r.uniform(1.5,2.4),.34,1.25,r.uniform(.60,.95)))
        wm=land.dust_mat("wall",(1.,.58,.27),(.13,.062,.026),1.0)      # the big cloud that rolls in behind them
        for k in range(64):
            o=parts.disc("w",wm,20); o.visible_shadow=False; x=r.uniform(-15,15); y0=r.uniform(13.5,22.); z=r.uniform(.3,1.)*(1.0+6.0*r.uniform()); sz=r.uniform(2.4,4.2); ph=r.uniform(0,6.3)
            s.K.add(o,lambda t,x=x,y0=y0,z=z,sz=sz,ph=ph:M4.Translation((x+.5*math.sin(t+ph),y0-D(t)-1.5*t,z*(.60+.20*t)))@cam(t).to_quaternion().to_matrix().to_4x4()@Q((0,0,1),ph+.22*t*math.sin(ph*3)).to_matrix().to_4x4()@M4.Scale(sz*(.75+.16*t),4)); s.K.val(o,'["a"]',lambda t,ph=ph:.70+.25*math.sin(ph*5))
        land.Dust(s.K,du,cam,(1.,.62,.30),1.05,dark=(.17,.085,.036)); s.cl=horse.Clods(D,t1=END+.5,n=20) if 0 else None; s.c=camera(38,6.); s.K.add(s.c,cam)
    def frame(s,f): [x.frame(f) for x in s.h+[s.K]]; s.c.data.dof.focus_distance=5.2
