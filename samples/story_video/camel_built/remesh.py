"""Skin mesh -> clean, evenly divided body without hair or hump (voxel remesh), bone weights carried over -> ecb.npz"""
import bpy,sys,numpy as np; sys.path.insert(0,"."); import ecorche as ec
from scipy.spatial import cKDTree
VOX=float(sys.argv[1]) if len(sys.argv)>1 else .0045
g=np.load("geo.npz"); E=ec.base(g); f=g["f"]
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new("b"); me.from_pydata(E.tolist(),[],f.tolist()); o=bpy.data.objects.new("b",me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=VOX; m.adaptivity=0; bpy.ops.object.modifier_apply(modifier="r"); me=o.data
# keep the biggest piece only
n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3).astype(float)
ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2)
q=np.array([p.vertices[:] for p in me.polygons])
from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
nc,lab=connected_components(coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(n,n)),directed=False); big=np.bincount(lab).argmax(); keep=lab==big
mp=-np.ones(n,int); mp[keep]=np.arange(keep.sum()); co=co[keep]; q=mp[q[keep[q].all(1)]]; ed=mp[ed[keep[ed].all(1)]]; print("pieces",nc,"verts",len(co),"quads",len(q))
L=ec.laplace(ed,len(co))
d,i=cKDTree(E).query(co,k=6); w=1/(d+.002)**2; w/=w.sum(1,keepdims=True); W=(g["W"][i]*w[:,:,None]).sum(1)
names=list(g["names"]); hd=W[:,[k for k,a in enumerate(names) if a.startswith(("head","jaw"))]].sum(1); ft=W[:,[k for k,a in enumerate(names) if "Foot" in a or "Toe" in a]].sum(1)
hair=((co[:,1]<-.65)&(co[:,2]>1.4)&(hd<.75))|((co[:,1]<-.95)&(co[:,2]<1.8)); K=np.where(hair,1,np.where(hd>.5,.12,np.where(ft>.5,.1,.5)))
K=L@(L@(L@K))
for a in range(120):
    kk=K if a<14 else np.where(hair,K,0); co=co+.6*kk[:,None]*(L@co-co)
for a in range(6): W=.5*W+.5*(L@W)
W/=W.sum(1,keepdims=True)
np.savez("ecb.npz",co=co.astype(np.float32),q=q.astype(np.int32),ed=ed.astype(np.int32),W=W.astype(np.float32),names=names)
