"""B: six people land on the skeleton one after another, then down to one toe: the bone breaks.  local time from 0"""
from kit import *; import field,horse,people; import bones as B; from horse import *
from cues import DROP,BREAK,T0
TOE=1.72; CR=BREAK-T0['b']; END=T0['c']-T0['b']+.2
SEAT=[(-.33,1.45,"astride"),(.05,1.415,"astride"),(.43,1.44,"astride"),(-.14,2.03,"shoulders"),(.25,2.02,"shoulders"),(.05,2.60,"shoulders")]
WZ={"root":1,"hips":1,"spine2":1,"spine_03":1,"spine_04":1,"spine_05":1,"chest":1,"neck_01":1,"neck_02":1,"neck1":1,"neck_04":1,"neck2":1,"neck_06":1,"head":1}
def sag(t):
    s=0
    for k,a in enumerate(DROP):
        u=t-a
        if u>0: s+=.007+.030*math.exp(-u*9)*math.cos(u*24)*(1-math.exp(-u*60))
    return s
def state(t):
    lp=B.local("idle",.1+t/6); M=B.deform(B.world(lp)).copy(); d=sag(t)
    for i,n in enumerate(B.NAMES):
        w=WZ.get(n,1. if n.startswith(("tail","clavicle")) else .72 if "Upr" in n else .16 if "Lwr" in n else 0); M[i][2,3]-=d*w
    M[B.I("neck_06")]=M[B.I("neck_06")]; r=np.eye(4); r[2,3]=ZG; return M,r,.12+.10*min(1,sag(t)*12)
ZG=0.
class Break:
    """the long pastern bone of the near front foot in two pieces, with a jagged edge"""
    def __init__(s,part,mat,state=None,u=None):
        s.p=part; s.st=state or globals()['state']; s.u=u or (lambda t:t-CR); idx=np.where(B.LAB==part)[0]; mp=-np.ones(len(B.SV),int); mp[idx]=np.arange(len(idx)); f=B.SF[(B.LAB[B.SF]==part).all(1)]; v,f=B.SV[idx],mp[f]
        for _ in range(3):
            e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel(); n=len(v); m=len(f); a,b,c=n+inv[:m],n+inv[m:2*m],n+inv[2*m:]; v=np.r_[v,(v[u[:,0]]+v[u[:,1]])/2]; f=np.r_[np.c_[f[:,0],a,c],np.c_[a,f[:,1],b],np.c_[c,b,f[:,2]],np.c_[a,b,c]]
        import scipy.sparse as sp
        for _ in range(3): e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(v),)*2).tocsr(); A.data[:]=1; v=.5*v+.5*(sp.diags(1/np.asarray(A.sum(1)).ravel())@A@v)
        c=v.mean(0); s.c=c; an=np.arctan2(v[:,1]-c[1],v[:,0]-c[0]); tri=lambda x:2*np.abs((x%1)-.5)*2-1; L=np.ptp(v[:,2]); z0=c[2]+L*(.02+.09*tri(an/2/np.pi*3+.2)+.05*tri(an/2/np.pi*7+.6)+.025*tri(an/2/np.pi*17))+.22*(v[:,0]-c[0]); up=v[:,2]>z0; fu=up[f].sum(1)>=2; s.obj=[]
        inner=pbr("marrow",(.50,.33,.17),.8)
        for k,sel in enumerate((fu,~fu)):
            g=f[sel]; e=np.sort(np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]],1); u,cn=np.unique(e,axis=0,return_counts=True); bd=u[cn==1]; used=np.unique(g); mp=-np.ones(len(v),int); mp[used]=np.arange(len(used)); w=v[used]; cc=w[mp[np.unique(bd)]].mean(0); cc[2]+=.02*(1 if k==0 else -1)*L; w2=np.r_[w,w[mp[bd[:,0]]],w[mp[bd[:,1]]],[cc]]; n=len(w); m=len(bd); g2=np.r_[mp[g],np.c_[n+np.arange(m),n+m+np.arange(m),np.full(m,n+2*m)]]
            o=mesh(f"brk{k}",w2*.3,g2,mat); o.data.materials.append(inner); mi=np.zeros(len(g2),np.int32); mi[len(g):]=1; o.data.polygons.foreach_set("material_index",mi); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",(w2*.314).astype(np.float32).ravel()); a=o.data.attributes.new("cav","FLOAT","POINT"); a.data.foreach_set("value",np.full(len(w2),.55,np.float32)); s.obj.append((o,w2,Moving(o,lambda t,k=k,w2=w2:s.v(k,w2,t))))
    def v(s,k,w,t):
        M,r,j=s.st(t); O=r@B.pose(M,j)[s.p]; u=s.u(t); v=w-s.c
        if u>0: a=(.05+.20*(1-math.exp(-u*9)))*(1 if k==0 else -1.25); g=(.012+.05*(1-math.exp(-u*12)))*(1 if k==0 else -1); c_,s_=math.cos(a),math.sin(a); v=np.c_[v[:,0]*c_-v[:,2]*s_,v[:,1],v[:,0]*s_+v[:,2]*c_]+np.array([.03*(1 if k==0 else -1)*min(1,u*8),0,g])
        w=v+s.c; return w@O[:3,:3].T+O[:3,3]
    def frame(s,f): [m.frame(f) for o,w,m in s.obj]
PART=B.FL["p1"]
def cam(t):
    k=ss(TOE-.12,TOE+.42,t); sh=sum(.03*math.exp(-(t-a)*10)*math.sin((t-a)*60) for a in DROP if t>a)+(.012*math.exp(-(t-CR)*7)*math.sin((t-CR)*75) if t>CR else 0)
    a=R(-38-8*ss(0,1.7,t)-10*k); d=4.95-.25*ss(0,1.6,t); g=V((0,-.14,1.78+sh)); P=g+V((d*math.cos(a),d*math.sin(a),-.85)); q=V((.225,-.53,.125)); d2=.66-.10*ss(TOE+.4,END,t); a2=R(-48-14*ss(TOE,END,t)); P2=q+V((d2*math.cos(a2),d2*math.sin(a2),.07)); p=P.lerp(P2,k); p.z+=.10*math.sin(k*math.pi)
    return look(p,g.lerp(q+V((0,0,sh*.6)),k**.8))
class Shot:
    def __init__(s,W,H,S):
        global ZG
        settings(W,H,S); field.sky(); sun(-20,44,4.6); field.ground(); s.g=field.Grass(reach=(9,26,10)); bm=horse.bone_mat(); s.b=Break(PART,bm)
        def hide(i,t,O): return np.diag([0,0,0,0.]) if i==PART else None
        s.sk=Skeleton(state,hide,bm); s.c=camera(35,8.); s.K=Keys(); s.K.add(s.c,cam); s.K.val(s.c.data,"dof.focus_distance" if 0 else "lens",lambda t:35+10*ss(TOE,TOE+.4,t))
        for k,(y,z,kd) in enumerate(SEAT):
            v,f=people.seated(kd,arm=[.2,.9,.4,1.1,.1,1.2][k],lean=[0,.05,-.05,.04,0,0][k],seed=k); o=mesh(f"p{k}",v,f,pbr(f"pl{k}",people.COL[k],.35,0,.4)); lvl=0 if k<3 else 1 if k<5 else 2
            def fn(t,k=k,y=y,z=z,kd=kd):
                u=t-DROP[k]; h=0 if u>=0 else 9*u*u+3.2*-u; wob=math.exp(-max(u,0)*5)*math.sin(max(u,0)*20)*.10 if u>0 else .25*min(1,-u*3); sway=.02*math.sin(t*5+k)*(1 if u>0 else 0); sq=-.03*math.exp(-u*12) if u>0 else 0
                return M4.Translation((.005+sway*(1+lvl)*.6,y,z-sag(t)+h+sq))@Q((1,0,0),wob).to_matrix().to_4x4()@Q((0,1,0),sway*1.5+(0 if u>0 else .3*u)).to_matrix().to_4x4()
            s.K.add(o,fn)
        r=np.random.default_rng(2); s.ch=[]
        for k in range(16):
            o=ico(f"ch{k}",r.uniform(.0018,.0055),bm,1); o.scale=(1,r.uniform(.4,.9),r.uniform(.5,1.4)); vv=V((r.normal(0,.5)+.35,r.normal(-.3,.4),r.uniform(.2,1.1))); p0=V((.225,-.52,.155)); sc=o.scale.copy()
            def fc(t,vv=vv,p0=p0,sc=sc,k=k):
                u=t-CR
                if u<=0: return M4.Translation((0,0,-9))
                u*=.8; p=p0+vv*u*.75; p.z-=4.9*u*u; p.z=max(p.z,.03); return M4.Translation(p)@Q((1,.3*k,.5),u*20).to_matrix().to_4x4()@M4.Diagonal((*sc,1))
            s.K.add(o,fc)
    def frame(s,f): t=f/FPS; s.g.frame(0,0); s.sk.frame(f); s.b.frame(f); s.K.frame(f); k=ss(TOE,TOE+.4,t); s.c.data.dof.focus_distance=(cam(t).translation-V((.1,-.2,1.3)).lerp(V((.24,-.55,.13)),k)).length; s.c.data.dof.aperture_fstop=8-2*k
