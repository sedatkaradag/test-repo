"""a prowling black cat: one smooth skin over moving segments. faces -Y, feet on z=0, about 1.7 m long"""
from kit import *; import people
def segs(t,sp=1.6,crouch=.0,still=False):
    ph=t*sp*2*math.pi/1.05; z=.62-.10*crouch; am=0 if still else 1; bob=.012*math.sin(ph*2)*am; S=[]
    S+=[((0,.44,z+bob),(0,.05,z-.01+bob),.150,.140),((0,.05,z-.01+bob),(0,-.34,z+.02+bob),.140,.165),((0,-.34,z+.03+bob),(0,-.62,z+.06-.07*crouch),.130,.100),((0,-.64,z+.07-.07*crouch),(0,-.76,z+.06-.08*crouch),.112,.100),((0,-.78,z+.025-.08*crouch),(0,-.885,z-.005-.08*crouch),.070,.052)]
    for sg in(-1,1): S.append(((sg*.066,-.70,z+.12-.08*crouch),(sg*.086,-.685,z+.205-.08*crouch),.036,.010))
    for k,(sg,y0,f) in enumerate(((1,-.32,1),(-1,-.32,1),(1,.40,-1),(-1,.40,-1))):
        a=ph+(math.pi if k in(1,2) else 0); sw=.20*math.sin(a)*am; up=.09*max(0,math.cos(a))*am; roll=.035*math.cos(a)*am if f>0 else 0; hip=(sg*.105,y0,z+.02+roll); ft=(sg*.095,y0-sw-.02*f,.035+up); kn=(sg*.115,(hip[1]+ft[1])/2+(.07 if f>0 else -.06),(hip[2]+ft[2])/2+.02); S+=[(hip,kn,.092,.054),(kn,(ft[0],ft[1]+(.0 if f>0 else .06),ft[2]+.05),.050,.034),((ft[0],ft[1]+.03,ft[2]),(ft[0],ft[1]-.05,ft[2]-.004),.038,.040)]
    w=0 if still else 1; P=[(0,.50,z+.02),(0,.68,z-.06),(.0,.86,z-.20),(.04*w*math.sin(t*4),1.04,z-.26),(.09*w*math.sin(t*4+.4),1.20,z-.18),(.13*w*math.sin(t*4+.8),1.30,z-.06)]; S+=[(P[i],P[i+1],.044-.005*i,.040-.005*i) for i in range(5)]; return S
def fr(a,b): a,b=np.array(a,float),np.array(b,float); z=(b-a)/np.linalg.norm(b-a); x=np.array([1.,0,0]); x=x-z*(x@z); x/=np.linalg.norm(x); M=np.eye(4); M[:3,:3]=np.stack([x,np.cross(z,x),z],1); M[:3,3]=a; return M
_c={}
def skin(crouch):
    k=round(crouch,2)
    if k in _c: return _c[k]
    S=segs(0,1,crouch,True); v,f=people.join([people.capsule(*s,18,6) for s in S]); me=bpy.data.meshes.new("c"); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new("c",me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.013; s=o.modifiers.new("s","SMOOTH"); s.factor=.5; s.iterations=9; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); V_=np.empty(len(e.vertices)*3); e.vertices.foreach_get("co",V_); V_=V_.reshape(-1,3); F=np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o); D=[]
    for a,b,r0,r1 in S: a,b=np.array(a),np.array(b); d=b-a; u=np.clip((V_-a)@d/(d@d),0,1); D.append(np.maximum(.004,np.linalg.norm(V_-a-u[:,None]*d,axis=1)-(r0+(r1-r0)*u)*.8))
    W=1/np.array(D).T**3; W/=W.sum(1,keepdims=True); T=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,T,1); w/=w.sum(1,keepdims=True); _c[k]=(np.c_[V_,np.ones(len(V_))],F,T,w,[np.linalg.inv(fr(s[0],s[1])) for s in S]); return _c[k]
class Cat:
    def __init__(s,pos,mat,crouch=.6,sp=1.3,hidden=False,yaw=lambda t:0.,glow=2.5):
        s.pos,s.cr,s.sp,s.yaw=pos,crouch,sp,yaw; s.H,F,s.T,s.w,s.I=skin(crouch); z=.62-.10*crouch; s.ev,ef=people.join([people.ball((sg*.044,-.853,z+.066-.08*crouch),.017,n=12) for sg in(-1,1)]); n=len(s.H); F=np.concatenate([F,ef+n]); s.o=mesh("cat",np.r_[s.H[:,:3],s.ev],F,mat); s.o.data.materials.append(pbr("cateye",(1.,.78,.08),.3,0,0,glow)); mi=np.zeros(len(F),np.int32); mi[-len(ef):]=1; s.o.data.polygons.foreach_set("material_index",mi); s.o.visible_camera=not hidden; s.m=Moving(s.o,s.v)
    def v(s,t):
        S=segs(t,s.sp,s.cr); M=np.array([fr(q[0],q[1])@i for q,i in zip(S,s.I)]); v=np.zeros((len(s.H),3)); 
        for k in range(4): v+=s.w[:,k:k+1]*np.einsum("vij,vj->vi",M[s.T[:,k]][:,:3],s.H)
        e=np.c_[s.ev,np.ones(len(s.ev))]@M[3][:3].T; v=np.r_[v,e]; a=s.yaw(t); c,k=math.cos(a),math.sin(a); return np.c_[v[:,0]*c-v[:,1]*k,v[:,0]*k+v[:,1]*c,v[:,2]]+np.array(s.pos(t))
    def frame(s,f): s.m.frame(f)
def fur(): m=pbr("cat",(.016,.013,.013),.55); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value=.10; b.inputs["Sheen Roughness"].default_value=.35; b.inputs["Specular IOR Level"].default_value=.25; return m
