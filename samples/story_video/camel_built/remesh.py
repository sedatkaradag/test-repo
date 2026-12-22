"""Skin mesh -> clean, evenly divided body without hair or hump (voxel remesh), bone weights carried over.
python3 remesh.py 0.0045 -> ecb.npz (whole body); python3 remesh.py 0.0026 fine -> ecb_head.npz, ecb_legs.npz (close-ups)"""
import bpy,sys,gc,numpy as np; sys.path.insert(0,"."); import ecorche as ec
from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
VOX=float(sys.argv[1]); FINE=len(sys.argv)>2; Q=(.0045/VOX)**2
g=dict(np.load("geo.npz")); E=ec.base(g); f=g["f"]; names=list(g["names"])
HEAD="head" in sys.argv
if HEAD:   # cut the source first: a much finer grid fits in memory
    k=(E[:,1]<-.70)&(E[:,2]>1.38); mp=-np.ones(len(E),int); mp[k]=np.arange(k.sum()); f=mp[f[k[f].all(1)]]; g["W"]=g["W"][k]; E=E[k]
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new("b"); me.from_pydata(E.tolist(),[],f.tolist()); o=bpy.data.objects.new("b",me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)

if HEAD:
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(me); bm.free()
m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=VOX; m.adaptivity=0; bpy.ops.object.modifier_apply(modifier="r"); me=o.data
n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2); q=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",q); q=q.reshape(-1,4)
bpy.ops.wm.read_factory_settings(use_empty=True); gc.collect()
nc,lab=connected_components(coo_matrix((np.ones(len(ed),np.int8),(ed[:,0],ed[:,1])),(n,n)),directed=False); keep=lab==np.bincount(lab).argmax()
def crop(keep):
    mp=-np.ones(len(co),np.int32); mp[keep]=np.arange(keep.sum()); return co[keep],mp[q[keep[q].all(1)]],mp[ed[keep[ed].all(1)]]
co,q,ed=crop(keep); L=ec.laplace(ed,len(co)).astype(np.float32); tr=cKDTree(E)
_,i1=tr.query(co); S=lambda t:g["W"][:,[k for k,a in enumerate(names) if any(x in a for x in t)]].sum(1)[i1]
hd=S(["head","jaw"]); ft=S(["Foot","Toe"])
hair=((co[:,1]<-.65)&(co[:,2]>1.4)&(hd<.75))|((co[:,1]<-.95)&(co[:,2]<1.8)); K=np.where(hair,1,np.where(hd>.5,.12,np.where(ft>.5,.1,.5))).astype(np.float32)
for a in range(int(3*Q)): K=L@K
hair=hair.astype(np.float32)
for a in range(int(120*Q)):
    kk=K if a<14*Q else hair*K; co=co+.6*kk[:,None]*(L@co-co)
def save(fn,keep):
    c,qq,ee=crop(keep); d,i=tr.query(c,k=6); w=1/(d+.002)**2; w/=w.sum(1,keepdims=True); W=np.zeros((len(c),len(names)),np.float32)
    for k in range(6): W+=g["W"][i[:,k]]*w[:,k,None].astype(np.float32)
    LL=ec.laplace(ee,len(c)).astype(np.float32)
    for a in range(int(6*Q)): W=.5*W+.5*(LL@W)
    W/=W.sum(1,keepdims=True); np.savez(fn,co=c.astype(np.float32),q=qq,ed=ee,W=W,names=names); print(fn,len(c),len(qq))
if HEAD: save("ecb_head.npz",(co[:,1]<-.73)&(co[:,2]>1.43))
elif FINE: save("ecb_legs.npz",co[:,2]<.86)
else: save("ecb.npz",np.ones(len(co),bool))
