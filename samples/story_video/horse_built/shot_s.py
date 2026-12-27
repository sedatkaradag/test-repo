"""S: springs jump into the legs; the skeleton gallops and they squeeze at every landing"""
from kit import *; import field,horse,parts; import bones as B; from horse import *; from cues import T0
IN=13.10-T0["s"]; END=T0["e"]-T0["s"]
def D(t): return 6.2*t+2.2*max(0,t-.5)**2
PH=.30; ST=run_state(D,ph0=PH); zoff("run",0)
def load(t,q):
    Z,P=horse._z["run"]; n=len(Z); x=((PH+D(t)/STR)%1)*n; k=int(x); u=x-k; h=lambda i:P[i%n,q,2]+Z[i%n]; z=h(k)*(1-u)+h(k+1)*u; return 1-ss(.0,.13,z)
def grow(t,q): return max(0,back(lin(IN-.22+.07*q,IN+.10+.07*q,t),1.8))
def cam(t):
    k=ss(.45,END,t); y=-D(t); a=R(-158+30*k); d=2.05+1.55*k; g=V((-.10*(1-k),y-.42+.12*k,.50+.45*k)); return look(g+V((d*math.cos(a),d*math.sin(a),-.12-.18*k)),g,1.0*math.sin(t*3))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); field.sky(); sun(205,42,4.6); field.ground(); s.g=field.Grass(); s.K=Keys(); toes={B.FL["p3"],B.FR["p3"],B.HL["p3"],B.HR["p3"]}
        def sm(i,t,O):
            if i in toes: k=.76; c=(O@np.r_[B.CEN[i],1])[:3]; X=np.eye(4); X[:3,:3]*=k; X[:3,3]=c*(1-k); return X@O
        s.sk=Skeleton(ST,sm); s.h=parts.Hooves(ST); s.sp=parts.Springs(ST,load,grow); s.cl=Clods(D,ph0=PH,t1=4.); s.c=camera(38,8.); s.K.add(s.c,cam)
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.sk,s.h,s.sp,s.cl,s.K)]; s.c.data.dof.focus_distance=2.2+1.2*t
