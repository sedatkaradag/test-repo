"""100:3  Dawn: the riders come over the ridge out of the rising sun and down past the camera. local 0 - 3.08 s"""
from kit import *; import field,land,rider,parts; import bones as B; from horse import *
END=3.08; SP=7.7; D=lambda t:SP*(t+.42)
def hh(X,Y): X,Y=np.asarray(X,float),np.asarray(Y,float); r=2.5*np.exp(-((Y-3.+.05*X+.6*np.sin(X/6.))/6.)**2); far=np.clip((np.hypot(X,Y)-60)/300,0,1)*0; return r+.10*np.sin(X*.8)*np.cos(Y*.6)*np.clip((np.abs(X)+np.abs(Y))/4,0,1)+far+np.where(Y>40,-6*np.clip((Y-40)/60,0,1),0)
R0=[(.15,11.,.0),(-2.1,14.2,.33),(2.35,13.2,.62),(-4.2,17.5,.0),(4.6,17.0,.33),(.75,18.6,.62),(1.5,20.6,.0),(-6.4,21.5,.33),(6.9,21.,.62),(-2.7,24.,.0),(3.6,24.6,.33),(.6,27.,.62)]
def way(x,y0):
    def f(t): y=y0-D(t); z=float(hh(x,y)); s=float(hh(x,y-.8)-hh(x,y+.8))/1.6; return x*(1+.02*t),y,z,0.,-math.atan(s)*.85
    return f
def cam(t): k=ss(0,END,t); return look((-1.05+.35*k,-10.2+.5*k,.62+float(hh(-1.,-10.))+.10*k+.012*math.sin(t*25)*k),(.15-.1*k,2.,3.25-.75*k),1.2*math.sin(t*1.7))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.85); bpy.context.scene.cycles.transparent_max_bounces=40; field.sky(top=(.08,.18,.50),mid=(1.25,.52,.16),hor=(4.6,1.75,.26)); sun(88,11,8.5,.02,(1.,.62,.28)); sun(-112,38,2.1,.6,(.80,.86,1.)); land.ground((.17,.105,.055),(.44,.30,.16),haze=(.85,.50,.26),h=hh,hz=(25.,300.,0.,.75)); s.K=Keys(); land.stones(900,(-11,11,-12,14),(.015,.16),4,(.36,.26,.17),.5,h=hh); land.sunball((26,900,150),62,(1.,.60,.18),5.5)
        gl=parts.disc("glow",parts.sprite_mat("glow",(1.,.52,.16),1.5)); gl["a"]=.85; gl.location=(25,860,146); gl.rotation_euler=(R(90),0,0); gl.scale=(330,330,1); gl.visible_shadow=False
        P=sorted({p for _,_,p in R0}); C=[((1.,),((.012,.075,.035),(.70,.43,.10)),(1,1,1)),(((.42,.22,.12),),((.34,.29,.20),(.40,.10,.04)),(.95,.85,.75)),(((.17,.13,.11),),((.17,.02,.02),(.70,.43,.10)),(.8,.85,.95))]; s.h=[rider.Mounted(s.K,lambda t,p=p:p+D(t)/STR,[way(x,y) for x,y,q in R0 if q==p],coat=c[0][0],cloak=c[1],tint=c[2],seed=.1+.3*i,lod=i>0) for i,(p,c) in enumerate(zip(P,C))]
        r=np.random.default_rng(5); du=[]
        for x,y0,p in R0:
            for k in range(int((END+.9)/.17)):
                t0=-.9+k*.17+r.uniform(0,.08); y=y0-D(t0)+.7; du.append((t0,x+r.normal(0,.25),y,float(hh(x,y))+.12,r.normal(0,.35),r.uniform(-1.2,.4),r.uniform(.5,1.1),r.uniform(1.2,1.9),.20,.95,.55))
        land.Dust(s.K,du,cam,(1.,.62,.32),1.05); s.c=camera(42,5.); s.K.add(s.c,cam)
    def frame(s,f): [x.frame(f) for x in s.h+[s.K]]; t=f/FPS; s.c.data.dof.focus_distance=max(3.,min(17.,R0[0][1]-D(t)+10.2))
