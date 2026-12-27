"""G: the muscle horse glows with heat; then sweat drops pop out all over it"""
from kit import *; import field,horse,flesh,parts; import bones as B; from horse import *; from cues import T0
T=lambda x:x-T0["g"]; HOT=T(21.71); SW=T(22.75); END=T0["h"]-T0["g"]
SP=11.6; D=lambda t:SP*t; ST=run_state(D,ph0=.55); K_=set(B.TAIL); under=lambda i,t,O:None if i in K_ else O*0
def hot(t): return 1.*ss(-.1,HOT+.15,t)*(1-.75*ss(SW+.1,END,t))
class Drops:
    """beads of water that swell on the skin and fly off backwards"""
    def __init__(s,fl,t0,t1,n=300,seed=4,size=(.012,.030)):
        r=np.random.default_rng(seed); F=fl.o.data; V_=fl.H[:,:3]; ok=np.where((V_[:,2]>.75)&(np.abs(V_[:,0])>.03))[0]; s.i=r.choice(ok,n,replace=False); s.fl=fl; s.t=r.uniform(t0,t1,n); s.sz=r.uniform(*size,n); s.go=r.uniform(size=n)<.45; s.wt=r.uniform(.25,.7,n); s.dv=np.c_[r.normal(0,.5,n),r.uniform(1.5,5.,n),r.uniform(.4,1.8,n)]
        import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1); b.verts.ensure_lookup_table(); s.b=np.array([v.co[:] for v in b.verts]); f=np.array([[v.index for v in q.verts] for q in b.faces]); b.free(); m=pbr("water",(.80,.93,1.),.03,0,1.); p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Transmission Weight"].default_value=.75; p.inputs["IOR"].default_value=1.33; p.inputs["Emission Color"].default_value=(.6,.85,1,1); p.inputs["Emission Strength"].default_value=.12
        s.o=mesh("sweat",np.zeros((n*len(s.b),3)),(f[None]+np.arange(n)[:,None,None]*len(s.b)).reshape(-1,3),m); s.m=Moving(s.o,s.v); bpy.context.view_layer.update(); me=fl.o.data; nn=np.empty(len(V_)*3); me.vertices.foreach_get("normal",nn); s.n0=nn.reshape(-1,3)[s.i]
    def v(s,t):
        fl=s.fl; st=fl.state(t); G=(st[1]@st[0])[:,:3,:]; p=sum(fl.W[s.i,k:k+1]*np.einsum("vij,vj->vi",G[fl.T[s.i,k]],fl.H[s.i]) for k in range(4)); u=t-s.t; z=s.sz*np.where(u>0,np.minimum(1,u/.14)*(1+.35*np.exp(-np.maximum(u,0)*9)*np.sin(np.maximum(u,0)*34)),0); p=p+s.n0*(z*.55)[:,None]; w=np.maximum(0,u-s.wt)*s.go; q=s.dv*w[:,None]; q[:,2]-=4.9*w*w; return ((p+q)[:,None]+s.b[None]*z[:,None,None]).reshape(-1,3)
    def frame(s,f): s.m.frame(f)
def cam(t):
    k=ss(0,END,t); y=-D(t); a=R(-128-22*k); d=3.55-1.35*ss(SW-.45,END-.4,t); g=V((0,y-.24-.16*ss(SW-.3,END,t),1.08+.12*ss(SW-.3,END,t))); return look(g+V((d*math.cos(a),d*math.sin(a),-.30+.18*k+.010*math.sin(t*33))),g,1.1*math.sin(t*2.8))
class Shot:
    def __init__(s,W,H,S):
        settings(W,H,S); c=bpy.context.scene.cycles; c.transparent_max_bounces=40; field.sky(); sun(205,42,4.4); field.ground(); s.g=field.Grass(); s.K=Keys(); s.fl=flesh.Flesh(ST); s.sk=Skeleton(ST,under); s.cl=Clods(D,ph0=.55,t1=4.); s.c=camera(35,8.); s.K.add(s.c,cam); s.K.val(s.fl.o,'["hot"]',hot); s.dr=Drops(s.fl,SW-.12,SW+.40); sm=parts.sprite_mat("steam",(.95,.96,1.),1.05); r=np.random.default_rng(8)
        for j in range(26):
            t0=r.uniform(-.7,END); y0,x0=r.uniform(-.5,.6),r.uniform(-.14,.14); sz=r.uniform(.14,.30); o=parts.disc("st",sm)
            def fn(t,t0=t0,y0=y0,x0=x0,sz=sz): u=max(0,t-t0); return M4.Translation(V((x0,-D(t)+y0+3.2*u,1.45+.75*u)))@cam(t).to_quaternion().to_matrix().to_4x4()@M4.Diagonal((*(3*[sz*(1+2.2*u)]),1)) if 0<u<.75 else M4.Translation((0,0,-9))
            s.K.add(o,fn); s.K.val(o,'["a"]',lambda t,t0=t0:.42*hot(t)*math.sin(math.pi*lin(t0,t0+.75,t)))
    def frame(s,f): t=f/FPS; s.g.frame(0,-D(t)); [x.frame(f) for x in(s.fl,s.sk,s.cl,s.dr,s.K)]; s.c.data.dof.focus_distance=3.0-.9*ss(SW-.3,END,t)
