"""The camel film: shots driven by the narration (voice/lines.json). python3 film.py <outdir> <f0> <f1> <W> <H> <samples> [t,t,...]"""
import sys,os,json,gc; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *
from scipy.sparse import csr_matrix
FPS=30; J=json.load(open("voice/lines.json")); T=[a for a,b in J["times"]]; TE=[b for a,b in J["times"]]
END_N=J["narr_end"]; REC=round(END_N+1.15,3); MEAN=round(REC+6.03+.35,3); END=round(MEAN+J["meaning_dur"]+2.6,3)
# cut points: a little before each line
c=lambda i:round(T[i]-.12,3)
CUT=dict(walk=0,sink=c(1),pads=c(2),hungry=c(3),fat=c(4),heat=c(5),hump=c(6),storm=c(7),nostril=c(8),lid=c(9),breath=c(10),nose=c(11),thorn=c(12),mouth=c(13),pool=c(14),drink=c(15),burst=c(16),oval=c(17),skin=c(18),real=c(19),verse=round(REC-.45,3))
ORD=list(CUT); 
def shot_at(t):
    n=[k for k in ORD if CUT[k]<=t+1e-6][-1]; i=ORD.index(n); return n,CUT[n],(CUT[ORD[i+1]] if i+1<len(ORD) else END)
JOBS=json.load(open(os.environ["JOBS"])) if os.environ.get("JOBS") else None
STRIDE,CYC=2.03,1.45
class Film:
    def __init__(s,W,H,spp,draft=False): s.W,s.H,s.spp=W,H,spp; s.cur=None; s.draft=draft
    # ---- set-up of a shot
    def base(s,body="body",ground=True,skin=False):
        s.sc,R=setup(s.W,s.H,100,s.spp); s.R=R; s.V=V_=Vals(); R.M.hide_render=not skin; bpy.data.objects.remove(R.e); 
        for o in (R.ground,):
            m=o.data.materials[0]; nt=m.node_tree; finish(V_,m,[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0].outputs[0])
        # sky fades into the dust in the storm
        nt=R.world.node_tree; bg=nt.nodes["Background"]; l=bg.inputs[0].links[0].from_socket; mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[7].default_value=(.60*1.37,.34*1.37,.15*1.37,1); nt.links.new(l,mx.inputs[6]); nt.links.new(V_.node(nt,"storm"),mx.inputs[0]); nt.links.new(mx.outputs[2],bg.inputs[0])
        s.key=None; R.body=R.d; b=np.load("ecb.npz"); R.bodyq=b["q"]; R.bodyW=R.We; R.ebase=b['co'].astype(float); R.names=R.names; s.objs={}
        return R
    def part(s,fn,sub=None,lips=False,**k):
        """an ecorche mesh from an npz; sub: which vertices to keep"""
        R=s.R; b=np.load(fn); co=b["co"].astype(float); q=b["q"]; L=ec.laplace(b["ed"],len(co)); tri=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; fine={'ecb_head.npz':9,'ecb_legs.npz':2}.get(fn,0); ec.FINE=fine; d=ec.paint(co,tri,L,b["W"],R.names); ec.FINE=0; w=np.where(b["W"]<.004,0,b["W"]); W=csr_matrix(w/w.sum(1,keepdims=True))
        if sub is not None: keep=sub(co); q=q[keep[q].any(1)]
        if lips: q=lipcut(co,q); d["jw"]=jaww(co[:,1],co[:,2])
        o=mesh(fn[:-4],d["E"],q); ecmat.apply(o.data,d,co,L,1+fine//2); col=np.empty(len(co)*4,np.float32); o.data.attributes["ecol"].data.foreach_get("color",col); d["col"]=col.reshape(-1,4)[:,:3].astype(float)
        o.data.materials.append(flesh(s.V,**k)); d.update(o=o,W=W,q=q,co=co,L=L); return d
    def pads(s,d,p):
        E=d["E"]+d["pad"]*p; f=d["fz"]; return E+d["N"]*(f*np.clip(p,0,1.4)*.007)[:,None]
    def padcol(s,d,p):
        k=(np.clip(p,0,1)*np.clip(d["fz"]*2.2,0,1))[:,None]; c=d["col"]*(1-k)+np.array([.33,.20,.115])*k; attr(d["o"].data,"ecol",c.astype(np.float32))
    def tr(s,mats,off=(0,0,0),pitch=0.,piv=(0,.95,0)):
        X=np.eye(4); X[:3,3]=off
        if pitch: a=math.radians(pitch); P=np.eye(4); P[:3,3]=piv; Q=np.eye(4); Q[:3,3]=[-v for v in piv]; Rr=np.eye(4); Rr[1:3,1:3]=[[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]; X=X@P@Rr@Q
        return {k:X@m for k,m in mats.items()}
    def mix(s,a,b,w): return {k:a[k]*(1-w)+b[k]*w for k in a}
    def bend(s,mats,angles):
        """extra bend (degrees, + = down) of the neck and head bones about the sideways axis, each around its own joint"""
        m=dict(mats); kids=lambda b:[x.name for x in s.R.A.data.bones[b].children_recursive]+[b]
        for b,a in angles.items():
            p=(m[b]@np.array([*s.R.rest[b][:3,3],1.]))[:3]; a=math.radians(a); X=np.eye(4); X[1:3,1:3]=[[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]; A=np.eye(4); A[:3,3]=p; B=np.eye(4); B[:3,3]=-p; X=A@X@B
            for k in kids(b): m[k]=X@m[k]
        return m
    def show(s,d,E,mats): s.R.put(d["o"],s.R.deform(E,d["W"],mats))
    def walkm(s,t,ph=0.,t0=0.,sp=1.):
        x=(t-t0)/CYC*sp; return s.tr(s.R.pose("walk",x+ph),(0,-STRIDE*x,-.02))
    def tail(s,t): pass
    # ---- shots: build_x() once, x(t,u,a,b) every frame
    def build_walk(s): R=s.base(); s.d=s.part("ecb.npz"); s.eyeb=Eye(R,s.V,s.d["E"],s.d["N"])
    def walk(s,t,a,b):
        m=s.walkm(t,.55,1.2); s.show(s.d,s.d["E"],m); s.eyeb.put(m,0); y=-STRIDE*(t-1.2)/CYC; k=seg(t,-.6,3.4)
        loc=V((-2.05,-2.55+y*.95,1.92))*(1-k)+V((-4.7,-4.3+y*.6,1.0))*k; at=V((0,-1.13+y,1.70))*(1-k)+V((0,-.22+y,1.05))*k; look(s.R,loc,at,50,3.2 if k<.3 else 4.5)
    def dentpatch(s,cen):
        n=300; g=np.linspace(-.85,.85,n); X,Y=np.meshgrid(g+cen[0],g+cen[1]); s.pX,s.pY=X,Y; i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); s.pn=fbm(X*22,Y*22,4,4); s.pz=dune_h(X,Y)+.004; e=np.clip((.85-np.maximum(np.abs(X-cen[0]),np.abs(Y-cen[1])))/.12,0,1); s.pe=e; s.patch=mesh("patch",np.stack([X,Y,s.pz],-1).reshape(-1,3),q); s.patch.data.materials.append(s.R.sand)
    def dents(s,feet):
        z=s.pz-.012*(1-s.pe)
        for (x,y,rx,ry,dep) in feet:
            r=np.hypot((s.pX-x)/rx,(s.pY-y)/ry); w=1+.10*s.pn; r=r*w; bowl=-dep*(1-ease((r-.85)/.75)); rim=.36*dep*np.exp(-((r-1.85)/.5)**2)*(1+.22*s.pn); z=z+(bowl+rim)*s.pe
        s.R.put(s.patch,np.stack([s.pX,s.pY,z],-1).reshape(-1,3))
    def feet(s,mats,p=0.):
        out=[]
        for b,k in (("frontToe.R",1),("frontToe.L",1)):
            c=(mats[b]@np.array([*s.R.rest[b][:3,3],1.]))[:3]; out.append((c[0],c[1]-.005,b))
        return out
    def build_sink(s,pads=False):
        R=s.base(); s.leg=s.part("ecb_legs.npz"); s.d=s.part("ecb.npz",sub=lambda c:c[:,2]>.82); s.dentpatch((0,-.55)); 
    STEP=.30
    def stepm(s,x):
        # the right front foot lands at phase ~.22 and then the camel stands
        m=s.R.pose("walk",x); return s.tr(m,(0,-STRIDE*(x-.235),-.02))
    def sink(s,t,a,b):
        u=t-a; x=.02+.215*ease(min(1,u/.95)); m=s.stepm(x); hit=.62; k=seg(u,hit,hit+1.25); dp=.115*k; m=s.tr(m,(0,0,-dp+.004)); s.show(s.leg,s.leg["E"],m); s.show(s.d,s.d["E"],m)
        f=s.feet(m); land=[seg(u,hit-.05,hit+.12),1.]; s.dents([(q[0],q[1],.062,.082,(.012*l+dp*.92*l)) for q,l in zip(f,land)]); q=f[0]
        look(s.R,(-1.45+.12*k,q[1]-1.05,.36-.04*k),(q[0]+.05,q[1]+.05,.17-.03*k),50,2.8)
    build_pads=build_sink
    def pads_(s,t,a,b):
        u=t-a; up=seg(u,.05,.75); g=back(np.clip((u-.35)/.75,0,1),1.9)*1.45 if u>.35 else 0.; m=s.stepm(.235); lift=.115*(1-up); m=s.tr(m,(0,0,-lift-.012)); E=s.pads(s.leg,g); s.padcol(s.leg,g); s.show(s.leg,E,m); s.show(s.d,s.d["E"],m)
        f=s.feet(m); w=np.clip(g,0,1.4); dd=.115*(1-up)+.020; s.dents([(q[0],q[1]+.01*w,.062+.045*w,.082+.045*w,dd) for q in f]); q=f[0]; k=seg(u,0,2.3)
        look(s.R,(-1.33+.25*k,q[1]-1.05+.30*k,.32+.10*k),(q[0]+.05,q[1]+.05,.14),50,2.8)
    def build_hungry(s): R=s.base(); s.d=s.part("ecb.npz"); s.padcol(s.d,1.); s.eyeb=Eye(R,s.V,s.d["E"],s.d["N"]); s.Ep=s.pads(s.d,1.15)
    def stand(s,ph=0.): return s.R.pose("idle",ph)
    def hungry(s,t,a,b):
        u=t-a; w=seg(u,.55,1.45); m=s.mix(s.stand(u/3),s.R.pose("idle-chew",.30+u*.035),w); m=s.bend(m,{"neck_01":6*w,"neck_02":10*w,"neck1":6*w,"head":-8*w}); s.show(s.d,s.Ep,m); s.eyeb.put(m,0); k=u/(b-a); look(s.R,(-6.0+.5*k,-3.6-.2*k,1.0),(0,-.22,1.0),46,5)
    def build_fat(s): s.build_hungry(); s.fat=Fat(s.R,s.V)
    def fatput(s,on,h,m): s.R.put(s.fat.o,s.R.deform(s.fat.co(on,h),s.d["W"],m))
    def fat_(s,t,a,b):
        u=t-a; on=np.clip((u-.10)/(b-a-.35),0,1); m=s.stand(u/3); s.show(s.d,s.Ep,m); s.eyeb.put(m,0); s.fatput(on,0,m); k=u/(b-a); look(s.R,(-4.3+.35*k,-2.9+1.0*k,1.65),(0,.12,1.34),48,5)
    build_heat=build_fat
    def heat(s,t,a,b):
        u=t-a; m=s.stand(u/3+.7); s.show(s.d,s.Ep,m); s.eyeb.put(m,0); s.fatput(1,0,m); s.V.set(heat=1.*seg(u,.1,.9)*(.86+.14*math.sin(u*9))); k=u/(b-a); look(s.R,(-3.7+.25*k,-2.2-.2*k,1.75),(0,.10,1.38),50,5)
    build_hump=build_fat
    def hump(s,t,a,b):
        u=t-a; m=s.stand(u/3+.2); s.show(s.d,s.Ep,m); s.eyeb.put(m,0); h=np.clip((u-.45)/2.95,0,1); s.fatput(1,h,m); s.V.set(heat=1.*(1-seg(u,.3,1.7))); k=ease(u/(b-a)); look(s.R,(-4.3-.25*k,-2.6+1.5*k,1.6+.35*k),(0,.05,1.38),48,5)
    def build_full(s,head=False,**k):
        """the animal so far: muscles, pads, hump. head=True: with the detailed head mesh"""
        R=s.base(); hx=lambda c:~((c[:,1]<-.80)&(c[:,2]>1.52)); s.d=s.part("ecb.npz",sub=hx if head else None); s.padcol(s.d,1.); s.Ep=s.pads(s.d,1.15); s.fat=Fat(R,s.V)
        s.h=s.part("ecb_head.npz",**k) if head else None; h=s.h or s.d; s.eyeb=Eye(R,s.V,h["E"],h["N"])
    def full(s,m,lid=0.,nos=1.,sink=None,jaw=0.):
        Ep=s.Ep if sink is None else s.Ep-s.d["N"]*(.045*sink)[:,None]; s.show(s.d,Ep,m); fc=s.fat.co(1,1); fc=fc if sink is None else fc-s.R.body["N"]*(.05*sink)[:,None]; s.R.put(s.fat.o,s.R.deform(fc,s.d["W"],m))
        if s.h:
            E,c_=nostril(s.h["E"],s.h["N"],s.h["col"],nos); attr(s.h["o"].data,"ecol",c_.astype(np.float32)); s.show(s.h,jawopen(E,s.h["jw"],jaw) if jaw and "jw" in s.h else E,m)
        s.eyeb.put(m,lid)
    def build_storm(s): s.build_full()
    def storm(s,t,a,b):
        u=t-a; k=seg(u,-.1,.8); s.V.set(hzd=300*(1-k)**3+10.,storm=k); s.R.sun.data.energy=5.2-3.6*k; m=s.bend(s.stand(u/2),{"neck_01":4*k,"neck1":5*k+1.2*math.sin(u*7),"head":6*k+1.5*math.sin(u*5+1)}); s.full(m); look(s.R,(-4.2+.6*u,-3.9+.2*u,1.15),(0,-.45,1.25),48,5)
    def keylight(s,p,e=9.):
        if s.key is None: l=bpy.data.lights.new("key","AREA"); l.size=.9; l.color=(1.,.86,.70); s.key=bpy.data.objects.new("key",l); s.sc.collection.objects.link(s.key)
        s.key.data.energy=e; s.key.location=p+V((-1.1,-.9,.75)); s.key.rotation_euler=(p-s.key.location).to_track_quat("-Z","Y").to_euler()
    def headm(s,t,amp=1.): return s.bend(s.stand(t/3),{"neck1":.9*amp*math.sin(t*1.9),"head":1.1*amp*math.sin(t*2.3+1)})
    def headpt(s,m,p): return V((m["head"]@np.array([*p,1.]))[:3])
    def build_nostril(s): s.build_full(True)
    def nostril_(s,t,a,b):
        u=t-a; s.V.set(hzd=5.5,storm=1.); s.R.sun.data.energy=2.6; m=s.headm(t,1.3); op=1-ease((u-.75)/.45)+.0; op=max(op,0)+.10*math.sin(u*8)*(u<.7); s.full(m,0,op); p=s.headpt(m,(-.07,-1.40,1.915)); k=u/(b-a); s.keylight(p,26.); look(s.R,p+V((-.50+.06*k,-.36,.035)),p+V((0,.012,-.004)),50,5.6)
    def build_lid(s): s.build_full(True)
    def lid(s,t,a,b):
        u=t-a; s.V.set(hzd=5.5,storm=1.); s.R.sun.data.energy=2.6; m=s.headm(t,1.); w=lambda c0:max(0,1-abs(u-c0)/.34); l=ease(min(1,1.25*w(.95)))+ease(min(1,1.25*w(1.95)))+ease(min(1,1.25*w(3.05))); s.full(m,min(l,1.),0.); p=s.headpt(m,s.eyeb.c); k=u/(b-a); s.keylight(p,26.); look(s.R,p+V((-.40+.05*k,-.17,.03)),p+V((0,.004,0)),50,5.6)
    def build_breath(s): s.build_full(True); s.dm=simple(s.V,"water",(.02,.20,.75),.08,1.,None,.45,(.03,.30,1.)); s.nb=70; s.bl=Balls(s.nb,s.dm); s.rg=np.random.default_rng(3); s.sd=s.rg.random((s.nb,6))
    def breath(s,t,a,b):
        u=t-a; m=s.headm(t,.8); s.full(m,0,.8+.2*math.sin(u*5)); P=[];r=[]
        for q in s.sd:
            ag=((u*.62+q[0])%1.); on=u*.62+q[0]>.98 or q[0]>.55; o=s.headpt(m,(-.065 if q[1]<.7 else .04,-1.462,1.915)); d=V((-.20+.16*q[2],-1.,-.10+.35*q[3])); P.append(o+d*(ag**.8*.46)+V((0,0,.05*math.sin(ag*5+q[4]*6)*ag))); r.append((.0028+.0042*q[5])*min(1,ag*8)*(1-ag**3)*(1. if on else 0.))
        s.bl.put(np.array([p[:] for p in P]),np.array(r)); p=s.headpt(m,(-.05,-1.42,1.92)); k=u/(b-a); s.keylight(p,16.); look(s.R,p+V((-1.02+.06*k,-.60,.06)),p+V((0,-.03,.0)),50,5)
    def build_nose(s):
        s.build_full(True,cut=True); s.sec=Section(s.R,s.V,s.h["E"],s.h["q"]); s.dm=simple(s.V,"water",(.02,.22,.80),.08,1.,None,.55,(.03,.30,1.)); s.nb=90; s.bl=Balls(s.nb,s.dm); s.sd=np.random.default_rng(4).random((s.nb,6))
    def nose(s,t,a,b):
        u=t-a; m=s.headm(t,.35); s.full(m,0,.9); s.V.set(cut=-.95+1.0*float(ease(u/.8))); s.eyeb.o.hide_render=bool(u>.55); s.sec.put(s.R,m)
        fl=s.sec.flow; P=[];r=[]; ti=m["head"]
        for i,q in enumerate(s.sd):
            f=fl[i%len(fl)]; ag=(u*.42+q[0])%1.; stop=.10+.75*q[1]; pos=ag*1.6; caught=pos>stop; x=1-min(pos,stop); g=f[min(15,int(x*15))]*(1-(x*15%1))+f[min(15,int(x*15)+1)]*(x*15%1); fade=min(1,ag*9)*(1-max(0,(ag-.86)/.14)); P.append((ti@np.array([PLANE-.012+.012*(q[2]) if not caught else PLANE-.004,g[0],g[1]+(.0035-.012*max(0,pos-stop)*.35 if caught else .005*math.sin(ag*18+q[3]*6)),1.]))[:3]); r.append((.0019+.0022*q[4])*fade*(1.12 if caught else 1.))
        s.bl.put(np.array(P),np.array(r)*seg(u,.5,1.)); p=s.headpt(m,(-.02,-1.29,1.925)); k=ease(u/(b-a)); s.keylight(p,16.); look(s.R,p+V((-1.0+.28*k,-.30+.14*k,.05)),p+V((0,.05*(1-k)-.01,0)),50,8)
    def twigpaths(s,seed,base,n,h,spread,r=.012):
        rng=np.random.default_rng(seed); out=[]
        for i in range(n):
            a=rng.uniform(0,6.28); L=h*rng.uniform(.75,1.05); d=np.array([math.cos(a)*spread,math.sin(a)*spread,1.]); p=[np.array(base)+rng.normal(size=3)*[.05,.05,0]]
            for k in range(6): p.append(p[-1]+d*L/6*np.array([1,1,1])+rng.normal(size=3)*.035); d=d+np.array([math.cos(a),math.sin(a),0])*.09
            out.append((p,r,r*.35))
            for k in (2,3,4,5):
                aa=rng.uniform(0,6.28); e=np.array([math.cos(aa),math.sin(aa),.45]); out.append(([p[k],p[k]+e*.10,p[k]+e*.20+[0,0,.02],p[k]+e*.33],r*.5,r*.2))
        return out
    def thornm(s,u): return s.tr(s.bend(s.headm(u+30.,.6),{"neck1":4*seg(u,-.3,1.2)}),(0,.09-.22*seg(u,.05,1.05),0))
    def build_thorn(s):
        s.build_full(True,lips=True); s.sec=Section(s.R,s.V,s.h["E"],s.h["q"]); s.tw=Twigs(s.V,s.twigpaths(3,(-.02,-2.02,0),15,1.80,.13),3,.05,.055)
        p=np.array(s.headpt(s.thornm(1.35),(-.034,-1.40,1.853))[:]); s.bt=Twigs(s.V,[([(-.03,-1.99,1.05),(-.035,-1.94,p[2]-.42),(-.036,-1.86,p[2]-.16),(-.036,p[1]-.13,p[2]-.035),(-.035,p[1]-.05,p[2]-.004),p],.0085,.0032),([(-.036,-1.88,p[2]-.20),(-.05,-1.95,p[2]-.06),(-.05,-1.97,p[2]+.05)],.005,.002)],9,.034,.040); s.btc=s.bt.co.copy(); s.bp=p
    def thorn(s,t,a,b):
        u=t-a; m=s.thornm(u); j=13*seg(u,.25,.95)*(1-seg(u,1.12,1.38)); 
        if u>1.38: j+=6.5*(.5-.5*math.cos((u-1.38)*2*math.pi*1.55))
        j+=1.6*seg(u,1.12,1.38); s.full(m,0,.6,jaw=j); s.sec.put(s.R,m,j); pull=np.array([0,.016,-.012])*math.sin(max(0,u-1.38)*2*math.pi*1.55)*seg(u,1.38,1.7); w=ease((s.btc[:,2]-s.bp[2]+.42)/.42)[:,None]; g_=seg(u,.95,1.15); pull=pull+np.array([0,0,-.052*(1-g_)-g_*.36*math.sin(math.radians(j))*.62]); s.R.put(s.bt.o,s.btc+pull*w)
        p=s.headpt(m,(-.05,-1.45,1.85)); q=u/(b-a); s.keylight(p,16.); look(s.R,p+V((-1.12+.14*q,-.42-.05*q,.07)),p+V((0,.055,-.02)),50,5)
    def build_mouth(s):
        s.build_full(True,cut=True,lips=True); s.sec=Section(s.R,s.V,s.h["E"],s.h["q"]); P=PLANE-.007; s.tw=Twigs(s.V,[([(P,-2.05,1.842),(P,-1.8,1.856),(P,-1.6,1.857),(P-.001,-1.45,1.8605),(P-.001,-1.33,1.8605)],.0052,.0032),([(P,-1.70,1.862),(P-.024,-1.76,1.90),(P-.024,-1.82,1.96)],.0032,.0015)],6,.026,.021); s.tco=s.tw.co.copy()
    def mouth(s,t,a,b):
        u=t-a; m=s.headm(t+33.,.3); T0=1.35; j=12*seg(u,-.15,.75)*(1-seg(u,1.0,T0)); 
        if u>T0: j+=7*(.5-.5*math.cos((u-T0)*2*math.pi*1.10))
        j+=1.2*seg(u,1.0,T0); s.full(m,0,.5,jaw=j); s.V.set(cut=.4); s.eyeb.o.hide_render=True; s.sec.put(s.R,m,j); T_=m["head"]; dy=-.25*(1-seg(u,.05,1.15))+.050*seg(u,T0,5.); c_=s.tco+np.array([0,dy,0]); c_=jawopen(c_,np.full(len(c_),.72),j); s.R.put(s.tw.o,c_@T_[:3,:3].T+T_[:3,3])
        p=s.headpt(m,(-.02,-1.385,1.85)); s.keylight(p,16.); k=ease(u/(b-a)); look(s.R,p+V((-.74+.24*k,-.26+.07*k,.06)),p+V((0,-.045*(1-k)-.008,-.012+.006*k)),50,8)
    def build_pool(s):
        s.build_full(); R=s.R; g=R.ground; co=np.empty(len(g.data.vertices)*3,np.float32); g.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); s.pc=(-.1,-1.15); x=np.linspace(-3.2,3.2,220); X,Y=np.meshgrid(x+s.pc[0],x+s.pc[1]); 
        shore=lambda X,Y:np.hypot((X-s.pc[0])/1.95,(Y-s.pc[1])/2.15)+.07*fbm(X*1.3,Y*1.3,6,3); hf=lambda X,Y:.35*dune_h(X,Y)-.03+.42*ease((shore(X,Y)-.74)/.42)*(1-ease((shore(X,Y)-1.12)/.36))+.02*fbm(X*4,Y*4,9,3)*ease((shore(X,Y)-.8)/.3)
        r=np.maximum(np.abs(co[:,0]-s.pc[0]),np.abs(co[:,1]-s.pc[1])); co[:,2]-=np.where(r<3.1,.6,0); g.data.vertices.foreach_set("co",co.ravel()); g.data.update(); i=np.arange(220*220).reshape(220,220); o=mesh("bank",np.stack([X,Y,hf(X,Y)],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)); o.data.materials.append(R.sand)
        m=simple(s.V,"pool",(.008,.055,.070),.035,0,None,spec=1.); nt=m.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; ge=N(nt,"ShaderNodeNewGeometry"); sp=N(nt,"ShaderNodeSeparateXYZ"); nt.links.new(ge.outputs["Position"],sp.inputs[0]); s.wx,s.wy=s.V.node(nt,"wx"),s.V.node(nt,"wy"); d=M_(nt,"SQRT",M_(nt,"ADD",M_(nt,"POWER",M_(nt,"SUBTRACT",sp.outputs[0],s.wx),2.),M_(nt,"POWER",M_(nt,"SUBTRACT",sp.outputs[1],s.wy),2.))); ring=M_(nt,"MULTIPLY",M_(nt,"SINE",M_(nt,"SUBTRACT",M_(nt,"MULTIPLY",d,62.),s.V.node(nt,"wt"))),M_(nt,"MULTIPLY",M_(nt,"EXPONENT",M_(nt,"MULTIPLY",d,-3.2)),s.V.node(nt,"wa")))
        n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=5; nt.links.new(ge.outputs["Position"],n.inputs["Vector"]); bp=N(nt,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.6; bp.inputs["Distance"].default_value=.012; nt.links.new(M_(nt,"ADD",ring,M_(nt,"MULTIPLY",n.outputs["Fac"],.5)),bp.inputs["Height"]); nt.links.new(bp.outputs[0],b.inputs["Normal"])
        s.wz=.255; qw=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); sh_=shore(X,Y).ravel(); w=mesh("poolw",np.stack([X,Y,np.full_like(X,s.wz)],-1).reshape(-1,3),qw[(sh_[qw]<1.08).all(1)]); w.data.materials.append(m)
    def drinkm(s,w,t):
        m=s.mix(s.stand(t/3),s.R.pose("idle-chew",.30),w); m=s.bend(m,{"spine_05":7*w,"neck_01":36*w,"neck_02":20*w,"neck1":2*w,"neck2":-12*w,"head":-24*w}); return s.tr(m,(0,0,0),4.*w,(0,.95,0))
    def pool(s,t,a,b):
        u=t-a; w=ease((u+.35)/1.35); m=s.drinkm(w,t); s.full(m,0,.6); p=s.headpt(m,(0,-1.47,1.85)); s.last=p; s.V.set(wx=p.x,wy=p.y,wt=u*14,wa=.5*seg(u,.7,1.)); look(s.R,(-4.7+.3*u,-4.5+.1*u,1.45),(-.05,-.62,.86),46,6)
    def build_drink(s):
        s.build_pool(); bpy.data.objects.remove(s.d["o"]); s.d=s.part("ecb.npz",sub=lambda c:~((c[:,1]<-.80)&(c[:,2]>1.52)),gul=True); s.padcol(s.d,1.); s.h=s.part("ecb_head.npz",gul=True)
        pts=np.array([(-1.455,1.855),(-1.36,1.852),(-1.25,1.842),(-1.14,1.80),(-1.045,1.70),(-.985,1.54),(-.90,1.41),(-.78,1.325),(-.63,1.285),(-.48,1.295),(-.32,1.35),(-.10,1.38),(.12,1.36),(.32,1.32)])
        for d in (s.d,s.h):
            C=ec.cat(pts,120); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; from scipy.spatial import cKDTree; P=np.c_[d["co"][:,1],d["co"][:,2]]; ds,i=cKDTree(C).query(P); u=L[i]/L[-1]; wd=np.interp(u,[0,.15,.3,.75,1],[.010,.014,.019,.022,.03]); g=np.exp(-(ds/wd)**2)*np.clip(np.abs(d["N"][:,0])*2,0,1); attr(d["o"].data,"gu",u); attr(d["o"].data,"gw",g)
    def drink(s,t,a,b):
        u=t-a; m=s.drinkm(1.,t); m=s.bend(m,{"head":1.2*math.sin(u*9),"jaw_01":2.5*max(0,math.sin(u*9))}); s.full(m,0,.6); p=s.headpt(m,(0,-1.47,1.85)); s.V.set(wx=p.x,wy=p.y,wt=u*14,wa=1.,g_head=1.15*np.clip((u-.1)/1.1,0,1),g_tail=-.1,g_phase=u*-9.); k=ease(u/(b-a)); look(s.R,(-3.0-.35*k,-3.3+.5*k,1.15+.1*k),(-.1,-.86+.16*k,.72+.10*k),50,6)
    # ---- inside the blood
    def build_blood(s):
        s.sc,R=setup(s.W,s.H,100,s.spp); s.R=R; s.V=Vals(); R.M.hide_render=True; bpy.data.objects.remove(R.e); bpy.data.objects.remove(R.ground); nt=R.world.node_tree; bg=nt.nodes["Background"]; [nt.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(.30,.05,.035,1); bg.inputs[1].default_value=.75
        R.sun.data.energy=4.2; R.sun.data.color=(1,.80,.66); R.sun.rotation_euler=(math.radians(48),0,math.radians(-35))
        a=np.linspace(0,2*np.pi,120,endpoint=False); L=np.linspace(-9,26,160); A,Y=np.meshgrid(a,L); r=4.3+.35*fbm(A*3/np.pi*2,Y*.35,3,3)+.10*np.sin(Y*5+np.cos(A)*2); co=np.stack([r*np.cos(A),Y,r*np.sin(A)],-1).reshape(-1,3); i=np.arange(160*120).reshape(160,120); tb=mesh("tube",co,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4)); tb.data.materials.append(simple(s.V,"wall",(.17,.011,.009),.42,.3,(2.2,.6,.12),.05,(.6,.02,.01))); tb.visible_shadow=False; cap=mesh("cap",np.array([[-6.,24,-6],[6,24,-6],[6,24,6],[-6,24,6]]),np.array([[0,1,2,3]])); cap.data.materials.append(tb.data.materials[0]); cap.visible_shadow=False
        s.S5,f5=ico(6); s.S4,f4=ico(4); s.cm=simple(s.V,"cell",(.36,.016,.012),.34,.35,(3.,.25,.05),.05,(.8,.03,.015)); s.nc=34; rg=np.random.default_rng(8); s.cs=rg.random((s.nc,8)); k=len(s.S4); s.cells=mesh("cells",np.zeros((s.nc*k,3)),(f4[None]+np.arange(s.nc)[:,None,None]*k).reshape(-1,3)); s.cells.data.materials.append(s.cm); k=len(s.S5); s.hero=mesh("hero",np.zeros((3*k,3)),(f5[None]+np.arange(3)[:,None,None]*k).reshape(-1,3)); s.hero.data.materials.append(s.cm)
        s.wb=Balls(150,simple(s.V,"wat",(.03,.28,.9),.08,1.,None,.40,(.03,.30,1.))); s.wb.o.visible_shadow=False; s.wr=rg.random((150,8)); s.sh=Balls(90,s.cm,"shards"); s.sr=rg.normal(size=(90,4)); s.V.set(hzd=22.,storm=0)
        for m in bpy.data.materials:
            for nd in (m.node_tree.nodes if m.use_nodes else []):
                if nd.type=="EMISSION": 
                    nd.inputs[0].links and m.node_tree.links.remove(nd.inputs[0].links[0]); nd.inputs[0].default_value=(.075,.006,.004,1)
    build_burst=build_oval=lambda s:s.build_blood()
    def cell(s,sw,oval,wob=0.,rot=None,low=False):
        """a red cell: sw 0 = dimpled disc .. 1 = full ball; oval: long and flat ellipse, sw makes it thick"""
        S_=s.S4 if low else s.S5; q=np.hypot(S_[:,0],S_[:,1]); ct=S_[:,2]; PH=np.arctan2(S_[:,1],S_[:,0])
        if not oval: th=(.20+.62*q**2-.50*q**4)*np.sign(ct)*np.sqrt(np.clip(1-q**2,0,1))*1.05; z=th*(1-sw)+ct*1.02*sw; R_=1+.16*sw; X=q*R_*np.cos(PH); Y=q*R_*np.sin(PH)
        else: a=1.30+.12*sw; b=.80+.20*sw; X=q*a*np.cos(PH); Y=q*b*np.sin(PH); z=ct*(.26+.52*sw)
        d=1+.035*wob*np.sin(3*PH+wob*5)*q; c=np.stack([X*d,Y*d,z*(1+.03*wob*np.cos(2*PH))],-1).reshape(-1,3); return c if rot is None else c@rot.T
    def rotm(s,ax,a): return np.array(mathutils.Matrix.Rotation(a,3,V(ax).normalized()))
    def crowd(s,t,oval,sw):
        cs=[]
        for q in s.cs:
            y=((q[0]*16+t*.8)%16)+2.6; a=q[1]*6.28; r=1.75+1.9*q[2]; R_=s.rotm((q[3]-.5,q[4]-.5,q[5]-.5),q[6]*6.28+t*(.35+.4*q[7])); cs.append(s.cell(sw*(.6+.4*q[5]),oval,0,R_,True)*.72+np.array([r*math.cos(a),y,r*math.sin(a)*1.25]))
        s.R.put(s.cells,np.vstack(cs))
    def watr(s,t,inn,cen,rad):
        P=[];r=[]
        for q in s.wr:
            a,b_=q[0]*6.28,math.acos(2*q[1]-1); ag=(t*.55*(.7+.6*q[2])+q[3])%1.; d=np.array([math.sin(b_)*math.cos(a),math.sin(b_)*math.sin(a),math.cos(b_)]); c_=cen[int(q[4]*len(cen))]; P.append(c_+d*(rad*.75+(1-ag)*2.3)); r.append((.035+.045*q[5])*min(1,ag*5)*inn)
        s.wb.put(np.array(P),np.array(r))
    def burst(s,t,a,b):
        u=t-a; sw=ease((u-.15)/1.05); tb=1.38; C=[np.array([-.05,0,.0]),np.array([1.05,1.6,1.55]),np.array([-1.15,1.9,-1.55])]; H=[]
        for i,c_ in enumerate(C):
            tt=tb+.18*i; g=1+.10*max(0,1-abs(u-tt+.08)/.12); al=u<tt; H.append(s.cell(sw,False,sw*math.sin(u*30+i)*.9,s.rotm((1,.25,.1*i),1.15+.12*u+i*.7))*(g if al else 1e-4)+c_)
        s.R.put(s.hero,np.vstack(H)); s.crowd(t,False,.0+.35*sw); s.watr(t,seg(u,0,.4)*(1-seg(u,1.5,1.9)*.3),C,1.1); P=[];r=[]
        for i,q in enumerate(s.sr):
            c_=C[i%3]; tt=u-(tb+.18*(i%3)); d=q[:3]/np.linalg.norm(q[:3]); P.append(c_+d*(1.05+1.9*(1-math.exp(-max(0,tt)*3.2)))); r.append((.05+.05*abs(q[3]))*(tt>0)*max(0,1-tt/1.1))
        s.sh.put(np.array(P),np.array(r)); look(s.R,(.1*u,-6.4+.25*u,.2),(0,0,0),42,2.2); s.R.cam.data.dof.focus_distance=5.7
    def oval(s,t,a,b):
        u=t-a; sw=ease((u-1.55)/1.45); C=[np.array([.0,0,.05]),np.array([1.0,1.7,1.75]),np.array([-1.05,1.9,-1.75])]; H=[s.cell(sw,True,sw*.5*math.sin(u*7+i)*(1-seg(u,3.0,3.6)),s.rotm((1,.18,.35*i),.95+.16*u+i*.5)@s.rotm((0,0,1),.5+i*.9))*(1+.10*sw)+c_ for i,c_ in enumerate(C)]
        s.R.put(s.hero,np.vstack(H)); s.crowd(t,True,.8*sw); s.watr(t,seg(u,1.1,1.6)*(1-seg(u,3.1,3.6)*.4),C,1.05); s.sh.put(np.zeros((90,3))-50,1e-4); look(s.R,(.15*u,-6.9+.2*u,.2),(0,0,0),42,2.2); s.R.cam.data.dof.focus_distance=6.2
    # ---- the skin
    def skinmat(s,clip):
        R=s.R; m=R.M.data.materials[0]; nt=m.node_tree; L=nt.links.new; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; l=b.inputs["Base Color"].links[0].from_socket; h=N(nt,"ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value=.82; h.inputs["Value"].default_value=.95
        bw=N(nt,"ShaderNodeRGBToBW"); L(l,bw.inputs[0]); a=N(nt,"ShaderNodeAttribute",attribute_name="fix").outputs["Fac"]; k=M_(nt,"MULTIPLY",a,M_(nt,"SUBTRACT",1.,M_(nt,"MULTIPLY",M_(nt,"SUBTRACT",bw.outputs[0],.03),14.,clamp=True)),clamp=True); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); mx.inputs[7].default_value=(.34,.16,.065,1); L(k,mx.inputs[0]); L(l,mx.inputs[6]); L(mx.outputs[2],h.inputs["Color"]); L(h.outputs[0],b.inputs["Base Color"]); b.inputs["Specular IOR Level"].default_value=.25
        sk=R.skin; w=lambda ks:R.gW[:,[i for i,k in enumerate(R.names) if any(q in k for q in ks)]].sum(1); low=w(["Lwr","Hors","Foot","Toe"]); y,z=sk[:,1],sk[:,2]; attr(R.M.data,"fix",((y>.5)&(y<1.3)&(z>1.1)|(y>-.5)&(y<.1)&(z<1.4)&(z>.95)).astype(float))
        hole=None
        if clip:
            SW=lambda y,z:np.where((y<-.40)&(z>1.0),.732+.27*np.clip((-y-.40)/1.1,0,1),.36*np.clip(z/1.12,0,1)+.372*ease((z-1.0)/.25)*np.clip((1.45-y)/1.85,0,1)); s.esw=SW(R.ebase[:,1],R.ebase[:,2]); n_=fbm(y*9,z*9+sk[:,0]*6,3,4)*.006; sw=SW(y,z); r=np.asarray(coo_L(R.M.data)@(coo_L(R.M.data)@sw)); attr(R.M.data,"sw",r+n_)
            s_=N(nt,"ShaderNodeAttribute",attribute_name="sw").outputs["Fac"]; tn=s.V.node(nt,"sweep"); hole=M_(nt,"GREATER_THAN",s_,tn); e=M_(nt,"MULTIPLY",M_(nt,"SUBTRACT",1.,M_(nt,"DIVIDE",M_(nt,"SUBTRACT",tn,s_),.014),clamp=True),4.); b.inputs["Emission Color"].default_value=(1.,.62,.22,1)
            for l_ in list(b.inputs["Emission Color"].links)+list(b.inputs["Emission Strength"].links): nt.links.remove(l_)
            L(e,b.inputs["Emission Strength"])
        finish(s.V,m,b.outputs[0],hole)
    def build_skin(s): s.build_full(); s.R.M.hide_render=False; s.skinmat(True)
    def skin(s,t,a,b):
        u=t-a; m=s.stand(u/3); sw=1.12*ease((u-.05)/1.95); s.full(m,0,.6,np.clip((sw-s.esw-.012)/.03,0,1)); s.R.put(s.R.M,s.R.deform(s.R.skin,s.R.Ws,m)); s.V.set(sweep=sw)
        done=bool(sw>1.1); [setattr(o,"hide_render",done) for o in (s.d["o"],s.fat.o,s.eyeb.o)]; k=ease(u/(b-a)); an=math.radians(-62+34*k); look(s.R,(5.9*math.sin(an),-5.9*math.cos(an),1.05),(0,-.1,1.12),46,5)
    def build_real(s): R=s.base(skin=True); s.skinmat(False)
    def real(s,t,a,b):
        u=t-a; m=s.tr(s.R.pose("alert",.30+u/11.),(0,0,-.018)); s.R.put(s.R.M,s.R.deform(s.R.skin,s.R.Ws,m)); k=ease(u/(b-a)); look(s.R,(-3.1+.75*k,-4.1+.35*k,1.0+.35*k),(-.16,-.50-.24*k,1.42+.26*k),50,4)
    def build_verse(s): s.build_real(); s.R.sun.data.energy=4.6
    def verse(s,t,a,b):
        u=t-a; m=s.walkm(t,.1,a+3.5); s.R.put(s.R.M,s.R.deform(s.R.skin,s.R.Ws,m)); y=-STRIDE*(u-3.5)/CYC; k=u/(b-a); look(s.R,(-6.1+.3*k,y-3.75+.5*k,.85),(0,y-.14,1.58),42,6)
    CALL=dict(pads="pads_",fat="fat_",nostril="nostril_")
    def frame(s,i,path):
        if JOBS: n,t,a,b=JOBS[i]
        else: t=i/FPS; n,a,b=shot_at(t)
        if n!=s.cur:
            for k in ("bt","d","h","leg","fat","eyeb","sec","bl","tw","wb","sh"): s.__dict__.pop(k,None)
            s.h=None; gc.collect(); getattr(s,"build_"+n)(); s.cur=n; print("shot",n,a,b,flush=True)
        getattr(s,s.CALL.get(n,n))(t,a,b); s.sc.cycles.seed=i%7 if s.spp>8 else 0; s.sc.render.image_settings.file_format="JPEG"; s.sc.render.image_settings.quality=95; s.sc.render.filepath=path; bpy.ops.render.render(write_still=True)
_L={}
def coo_L(me):
    if me.name not in _L: ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get("vertices",ed); _L.clear(); _L[me.name]=ec.laplace(ed.reshape(-1,2),len(me.vertices))
    return _L[me.name]
if __name__=="__main__":
    import time
    out,f0,f1,W,H,spp=sys.argv[1],*map(int,sys.argv[2:7]); os.makedirs(out,exist_ok=True); F=Film(W,H,spp)
    fr=[int(round(float(x)*FPS)) for x in sys.argv[7].split(",")] if len(sys.argv)>7 else range(f0,f1+1)
    for i in fr:
        p=os.path.abspath(f"{out}/f_{i:05d}.jpg")
        if os.path.exists(p) and len(sys.argv)<=7: continue
        t0=time.time()
        try: F.frame(i,p); print("Saved",i,round(time.time()-t0,1),flush=True)
        except Exception as e:
            import traceback; print("error",i,shot_at(i/FPS)[0]); traceback.print_exc(); F.cur=None
