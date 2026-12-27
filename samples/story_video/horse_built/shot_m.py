"""M: silence. Horses and a foal walk through the last light"""
from kit import *; import field,body; import bones as B; from horse import *; from cues import T0
END=T0["n"]-T0["m"]
def walker(x,y,sc,ph,yaw,sp=1.25):
    a=R(yaw); zoff("walk",0)
    def st(t):
        d=sp*t*sc; p=ph+d/(2.35*sc); M=B.deform(B.world(B.local("walk",p))); r=np.eye(4); r[:3,:3]=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])*sc; dr=np.array([math.sin(a),-math.cos(a)]); r[:3,3]=(x+dr[0]*d,y+dr[1]*d,zoff("walk",p)*sc); return M,r,0.
    return st
HERD=[(.75,.25,1.,.0,-64,1.),(-.05,-1.05,.56,.4,-64,(.62,.40,.26)),(-2.3,3.4,.98,.7,-55,(.44,.22,.11)),(2.6,4.6,1.0,.25,-66,(.60,.42,.30))]
def cam(t): k=ss(-.2,END+.3,t); x=-1.0*t; return look((-1.0+x+.2*k,-4.7+.3*k,.72),(.42+x,.9,1.20),0)
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.75); field.sky(top=(.07,.13,.42),mid=(1.05,.50,.24),hor=(3.2,1.30,.26),E=1.); sun(62,9,6.0,.02,(1.,.62,.28)); sun(-100,35,.9,.4,(.75,.80,1.)); field.ground(); s.g=field.Grass(reach=(11,24,8)); s.K=Keys(); s.b=[body.Body(walker(*h[:5]),body.coat_mat(f"c{i}",gain=h[5]),name=f"h{i}") for i,h in enumerate(HERD)]; mm=bpy.data.materials.new('sunb'); mm.use_nodes=True; nt=mm.node_tree; em=N(nt,'ShaderNodeEmission',i1=4.); em.inputs[0].default_value=(1.,.50,.12,1); nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]); s.sb=ico('sunb',46,mm,4); s.sb.location=(205,960,84); s.sb.visible_shadow=False; s.c=camera(33,6.); s.K.add(s.c,cam)
    def frame(s,f): s.g.frame(0,0); [x.frame(f) for x in s.b+[s.K]]; s.c.data.dof.focus_distance=4.9
