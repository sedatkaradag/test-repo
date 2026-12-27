"""D: the new hoof stamps in step with a sledgehammer; the ground jumps"""
from kit import *; import field,horse,parts; import bones as B; from horse import *; from cues import T0
T=lambda x:x-T0["d"]; ST=[T(10.98),T(11.64),T(12.22)]; END=T0["s"]-T0["d"]
def lift(t):
    """0 on the ground, 1 at the top; slow up, very fast down"""
    p=-.30
    for k,s in enumerate(ST):
        if t<s: u=(t-p-.10)/(s-p-.10); return 0. if u<0 else (ss(0,.62,u)*(1-lin(.80,1,u)**2)*(1. if k<2 else 1.2))
        p=s
    return .8*ss(ST[-1]+.15,END+.1,t)
def state(t):
    lp=B.local("idle",.1); h=lift(t); lp=parts.bend(lp,"frontUpr.L",.60*h); lp=parts.bend(lp,"frontLwr.L",-1.25*h); lp=parts.bend(lp,"frontHorselink.L",-.75*h); lp=parts.bend(lp,"neck1",-.10*h); M=B.deform(B.world(lp)); r=np.eye(4); r[2,3]=0; return M,r,.12
_M=state(-1); HC=(_M[1]@_M[0][B.I("frontFoot.L")]@np.array([.218,-.569,.02,1]))[:3]; AZ=-58; RGT=V((math.sin(R(-AZ)),math.cos(R(-AZ)),0)); HP=V(HC)+RGT*.245+V((0,0,-.0))
def shk(t): return sum(a*math.exp(-(t-s)*11)*math.sin((t-s)*68) for s,a in zip(ST,(.014,.018,.03)) if t>s)
def cam(t):
    k=ss(0,END,t); a=R(AZ+5*k); d=1.76-.18*k; g=V(HC)+RGT*.045+V((0,0,.16+shk(t))); return look(g+V((d*math.cos(a),d*math.sin(a),.06)),g,40*shk(t))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); bpy.context.scene.cycles.transparent_max_bounces=60; field.sky(); sun(-20,44,4.6); field.ground(); s.g=field.Grass(reach=(9,26,10)); s.K=Keys(); p3=B.FL["p3"]; toes={B.FL["p3"],B.FR["p3"],B.HL["p3"],B.HR["p3"]}
        def sm(i,t,O):
            if i in toes: k=.76; c=(O@np.r_[B.CEN[i],1])[:3]; X=np.eye(4); X[:3,:3]*=k; X[:3,3]=c*(1-k); return X@O
        s.sk=Skeleton(state,sm); s.h=parts.Hooves(state); s.c=camera(45,8.); s.K.add(s.c,cam); az=math.atan2(RGT.y,RGT.x)
        for o in parts.hammer(s=1.12): s.K.add(o,lambda t:M4.Translation(HP+V((0,0,.005+.40*lift(t))))@Q((0,0,1),az).to_matrix().to_4x4()@Q((0,1,0),-.42*min(1,lift(t))).to_matrix().to_4x4())
        ev=[(q,p[0],p[1]) for q in ST for p in(HC,HP)]; s.cl=Clods(lambda t:0*t,events=ev,n=22,power=.72); s.s=[]; dm=parts.sprite_mat("dust",(.72,.62,.44),1.)
        for q in ST:
            for p in(HC,HP):
                for j in range(7):
                    o=parts.disc("d",dm); an=j/7*2*math.pi+q; dr=V((math.cos(an),math.sin(an),.30))
                    s.K.add(o,lambda t,q=q,p=p,dr=dr:M4.Translation(V((p[0],p[1],.03))+dr*(.05+.26*(1-math.exp(-max(0,t-q)*6))) if q<t<q+.55 else V((0,0,-9)))@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Diagonal((*(3*[.04+.13*min(1,max(0,t-q)*3)]),1))); s.K.val(o,'["a"]',lambda t,q=q:.55*math.exp(-max(0,t-q)*5.5)*(t>q))
    def frame(s,f): t=f/FPS; s.g.frame(0,0); [x.frame(f) for x in(s.sk,s.h,s.cl,s.K)]; s.c.data.dof.focus_distance=(cam(t).translation-V(HC)).length
