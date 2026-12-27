"""100:5  The wedge of riders drives into the middle of the dark ranks; the crowd opens like water. From behind the riders up to straight above. local 0 - 3.32 s"""
from kit import *; import field,land,rider,parts,people; import bones as B; from horse import *; from rider import figure,nz,frame
END=3.32; SP=9.2; D=lambda t:SP*t-2.0
R0=[(0.,0.,.0),(-1.75,2.3,.33),(1.75,2.5,.62),(-3.5,4.7,.62),(3.5,4.9,.0),(0.,5.0,.33),(-5.2,7.2,.0),(5.2,7.4,.33),(-1.8,7.7,.62),(1.8,7.9,.0)]
Y0,Y1=-9.,-27.
def stand(F,k):
    """static soldier: shield in front, spear up or levelled"""
    J0=F.J; J={}; r=np.random.default_rng(k); up=np.array([0,0,1.]); fw=np.array([0,-1.,0]); ln=.10+.10*(k%3); d=up*math.cos(ln)+fw*math.sin(ln); L=lambda a,b:np.linalg.norm(J0[a]-J0[b]); J["hip"]=np.array([0,0,J0["hip"][2]-.05]); J["spine"]=J["hip"]+d*L("hip","spine"); J["chest"]=J["spine"]+d*L("spine","chest"); J["neck"]=J["chest"]+d*L("chest","neck"); J["head"]=J["neck"]+nz(up+fw*.05)*L("neck","head")
    for q,s in(("L",1),("R",-1)):
        J["sh"+q]=J["neck"]+(J0["sh"+q]-J0["neck"]); J["th"+q]=J["hip"]+(J0["th"+q]-J0["hip"]); st=(.26 if s>0 else -.24)*(1 if k%2 else -1); an=np.array([s*.16,-st,J0["an"+q][2]]); J["kn"+q],J["an"+q]=rider.ik(J["th"+q],an,L("th"+q,"kn"+q),L("kn"+q,"an"+q),fw+np.array([s*.3,0,0])); J["to"+q]=J["an"+q]+nz(fw+np.array([s*.25,0,-.35]))*L("an"+q,"to"+q)
    J["elL"],J["wrL"]=rider.ik(J["shL"],J["chest"]+np.array([.10,-.36,.02]),L("shL","elL"),L("elL","wrL"),-up+np.array([.6,0,0])); J["haL"]=J["wrL"]+nz(np.array([-.8,-.3,0]))*L("wrL","haL"); lv=k%2; J["elR"],J["wrR"]=rider.ik(J["shR"],J["chest"]+np.array([-.34,-.30,-.02 if lv else .05]),L("shR","elR"),L("elR","wrR"),-up+np.array([-.5,.3,0])); J["haR"]=J["wrR"]+nz(np.array([.3,-.6,.4]))*L("wrR","haR"); G=[]
    for (a,b),I in zip(F.S,F.I): sd=(up*.75+fw*.65) if a[:2] in("sh","el","wr") else X; G.append(F.M(J[a],J[b],sd)@I)
    v=F.skin(np.array(G)); g=J["wrR"]*.4+J["haR"]*.6; ld=nz(fw+up*.28) if lv else nz(up+fw*.12); return v,J,g,ld
X=np.array([1.,0,0])
def ranks():
    r=np.random.default_rng(9); P=[]
    for y in np.arange(Y0,Y1,-1.02):
        for x in np.arange(-11.5,11.6,.98): 
            p=(x+r.normal(0,.13)+.5*(int(round(y/1.02))%2),y+r.normal(0,.14)); e=(p[0]/12.2)**2+((p[1]-(Y0+Y1)/2)/10.2)**2
            if e<1: P.append((*p,int(r.integers(6)),r.uniform(0,6.3),r.normal(0,.16)))
    return P
def part(x,y,t):
    """how far a soldier is pushed aside when the wedge reaches his row"""
    tip=-D(t); u=y-tip; w=min(6.6,max(0,u+1.6)*.86); 
    if w<=0: return 0.,0.
    s=1. if x>=0 else -1.; a=abs(x); push=max(0,(w+1.35)-a)*.0; tgt=w+1.15+(a*.55 if a<9 else a-4.05); nx=max(a,min(tgt,a+3.6)) if a<w+3.2 else a; return s*(nx-a),(nx-a)
def cam(t):
    k=ss(.15,2.35,t); y=-D(t); p0=V((1.35,y+9.2,2.55)); p1=V((.4,-15.5,19.5)); g0=V((0,y-6.,1.3)); g1=V((0.,-16.6,0)); p=p0.lerp(p1,k**1.15); p.x+=2.4*math.sin(k*math.pi); return look(p+V((0,0,.02*math.sin(t*25)*(1-k))),g0.lerp(g1,k),(7.*k)*1.+0*math.sin(t))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S,.75); bpy.context.scene.cycles.transparent_max_bounces=64; field.sky(top=(.08,.22,.55),mid=(.72,.46,.25),hor=(2.9,1.4,.42)); sun(38,24,8.,.02,(1.,.72,.42)); sun(-125,45,1.7,.6,(.82,.87,1.)); land.ground((.22,.14,.075),(.50,.35,.20),haze=(.86,.56,.32),h=lambda X,Y:land.hills(X,Y,80,12),hz=(30.,300.,.0,.85)); s.K=Keys()
        C=[(1.,((.012,.10,.045),(.80,.52,.14)),(1,1,1)),((.42,.22,.12),((.62,.56,.42),(.40,.10,.04)),(.95,.85,.75)),((.17,.13,.11),((.24,.02,.02),(.80,.52,.14)),(.8,.85,.95))]; P=[0.,.33,.62]; s.h=[rider.Mounted(s.K,lambda t,p=p:p+D(t)/STR,[(lambda t,x=x,y=y:(x*(1+.03*t),y-D(t),0.,0.)) for x,y,q in R0 if q==p],coat=c[0],cloak=c[1],tint=c[2],seed=.1+.3*i,lod=True,act=lambda t:ss(-.4,.5,t)) for i,(p,c) in enumerate(zip(P,C))]
        F=figure("guard.npz"); gm=rider.fig_mat(F,"guard",(.75,.75,.80)); ir=pbr("giron",(.32,.32,.34),.35,1.); wd=pbr("gwood",(.16,.09,.05),.6); sm=pbr("gshield",(.10,.035,.03),.5,0,.15); s.pr=[]
        for k in range(6):
            v,J,g,ld=stand(F,k); o=mesh(f"g{k}",v,F.f,gm); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",F.uv.astype(np.float32).ravel()); a,b=g-ld*.9,g+ld*1.35; pv,pf=people.capsule(a,b,.014,.014,8,3); q=mesh(f"gs{k}",pv,pf,wd); tv,tf=people.capsule(b,b+ld*.22,.030,.003,8,3); h=mesh(f"gt{k}",tv,tf,ir); n=nz(np.array([.10,-1.,.12])); x=nz(np.cross([0,0,1.],n)); y=np.cross(n,x); th=np.linspace(0,2*np.pi,28,endpoint=False); rr,hh=np.array([0,.12,.25,.36,.42,.42]),np.array([.10,.09,.06,.02,-.02,-.035]); c=J["wrL"]+n*.07; dv=np.array([c+x*(r_*math.cos(e_))+y*(r_*1.15*math.sin(e_))+n*h_ for r_,h_ in zip(rr,hh) for e_ in th]); i=np.arange(5)[:,None]*28; j=np.arange(28)[None]; d=mesh(f"gd{k}",dv,np.stack([i+j,i+(j+1)%28,i+28+(j+1)%28,i+28+j],2).reshape(-1,4),sm); d.data.materials.append(ir); mi=np.zeros(140,np.int32); mi[:28]=1; mi[112:]=1; d.data.polygons.foreach_set("material_index",mi)
            for z in(o,q,h,d): z.location=(0,0,-90)
            s.pr.append((o,q,h,d))
        s.n=0
        for x,y,k,ph,yw in ranks():
            s.n+=1; f=[float(part(x,y,g/30.)[0]) for g in range(-3,int(END*30)+6)]; sf=np.convolve(np.pad(f,5,mode="edge"),np.hanning(13)[1:-1]/np.hanning(13)[1:-1].sum(),"valid") if any(f) else np.zeros(len(f))
            def fn(t,x=x,y=y,ph=ph,yw=yw,sf=sf): u=np.interp(t*30+3,np.arange(len(sf)),sf); vx=(np.interp(t*30+4,np.arange(len(sf)),sf)-np.interp(t*30+2,np.arange(len(sf)),sf))*15; hop=abs(math.sin(t*9+ph))*.05*min(1,abs(vx)); yaw=math.pi+yw+.10*math.sin(t*2+ph)+max(-1.25,min(1.25,vx*.45)); return M4.Translation((x+u,y-.10*abs(u),hop))@Q((0,0,1),yaw).to_matrix().to_4x4()@Q((1,0,0),-.12*min(1,abs(vx)*.4)).to_matrix().to_4x4()
            for z in s.pr[k]: o=bpy.data.objects.new("e",z.data); bpy.context.scene.collection.objects.link(o); s.K.add(o,fn)
        r=np.random.default_rng(8); du=[]
        for x,y0,p in R0:
            for k in range(int((END+1.2)/.17)): t0=-1.2+k*.17+r.uniform(0,.06); du.append((t0,x+r.normal(0,.35),y0-D(t0)+.9,.2,r.normal(0,.8),r.uniform(-1.8,.2),r.uniform(.4,1.1),r.uniform(1.3,2.1),.28,1.15,r.uniform(.40,.62)))
        for k in range(90): t0=r.uniform(-1.5,END); a=r.uniform(0,6.3); du.append((t0,12.2*math.cos(a)*r.uniform(.8,1.1),(Y0+Y1)/2+10.2*math.sin(a)*r.uniform(.8,1.1),.3,0,0,.4,2.2,.6,1.2,.30))
        land.Dust(s.K,du,cam,(1.,.70,.44),.80); s.c=camera(34,8.); s.K.add(s.c,cam)
    def frame(s,f): [x.frame(f) for x in s.h+[s.K]]; t=f/FPS; s.c.data.dof.focus_distance=(cam(t).translation-V((0,-D(t)-2*(1-ss(.15,2.3,t)),1.))).length
