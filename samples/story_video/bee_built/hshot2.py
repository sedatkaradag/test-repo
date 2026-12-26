"""Version 2 of shot H (old frames 733-809): the same spoonful of honey as in the opening; the bee adds its last drop."""
import bpy,math; from common import *; import bee,stage; from shots1 import spoon,table_set; from honey2 import *
def H2_(sh,F):
    table_set(rot=205,az=-70,el=52); B=bee.build(); sp=spoon(); ceramic(sp); HM=amber(); pud,drp=(link(n,bpy.data.meshes.new(n+"0"),HM) for n in("pud","drp")); td=25.62; MX={}
    def body(t): return at((-.62+.03*math.sin(t*3),0+.04*math.sin(t*4),1.95+.05*math.sin(t*8)),yaw=8+4*math.sin(t*3),pitch=-14)
    def ps(t): return pose(t,fold=0,hang=1.,head=(-.18,0,0),bend=-.03)
    K=path([(24.35,-62,6,2.0,-.42,0,1.90),(25.2,-56,9,2.1,-.32,0,1.68),(25.7,-50,18,3.2,-.10,0,1.10),(26.35,-42,33,8.2,.75,.2,.75),(27.1,-34,37,10.2,1.35,.3,.65)])
    for s in "LR": B["eye"+s]["obj"]["eye"]=1.
    for f in F:
        t=f/FPS; W=sh.bee(B,body(t),ps(t),f,hide=WING); sh.wings(B,body,ps,f,.95); MX[f]=W["head"]@V((-.095,0,-.115)); m=MX[f]
        az,el,d,x,y,z=K(t); sh.camera(f,az,el,d,(x,y,z),focus=(m if t<25.3 else V((0,0,.3))),sh=shake(t,[(td,.015)]),fst=.9 if t<25.7 else .9+3*lin(25.7,26.3,t))
    x0,y0,_=bee.world(B,body(td),ps(td),{})["head"]@V((-.095,0,-.115)); pud.location=(x0,y0,0); from scipy.interpolate import interp1d; ks=sorted(MX)
    def hook(t):
        f=t*FPS; m=MX[min(ks,key=lambda k:abs(k-f))]; top=puddle(pud,HM,.66,.18,t-td); g=ss(24.5,25.15,t); w=lin(25.2,td,t)
        if t<td and g>.01: vs,fs=bead(.092*g,1+.35*w); z=m.z-.05*g; z=z+(top+.08-z)*w*w; setmesh(drp,[(x_+m.x+(x0-m.x)*w,y_+m.y+(y0-m.y)*w,z_+z) for x_,y_,z_ in vs],fs,HM)
        else: setmesh(drp,[],[],HM)
    return hook
