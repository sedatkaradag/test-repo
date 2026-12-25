"""glb meshes -> one welded body (length 1, head to -X, Z up, centred), loose parts over all meshes; saves /tmp/bee/geo.npz"""
import bpy,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
bpy.ops.wm.open_mainfile(filepath="/tmp/bee/raw.blend"); C=[];T=[];U=[];M_=[];N_=[];off=0
for mi,o in enumerate([o for o in bpy.data.objects if o.type=="MESH"]):
    me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    t=np.empty(len(me.polygons)*3,np.int32); me.polygons.foreach_get("vertices",t); uv=np.empty(len(t)*2,np.float32); me.uv_layers[0].data.foreach_get("uv",uv)
    C.append(co);T.append(t.reshape(-1,3)+off);U.append(uv.reshape(-1,3,2));M_.append(np.full(len(t)//3,mi)); off+=n
co=np.vstack(C);t=np.vstack(T);uv=np.vstack(U);mat=np.concatenate(M_)
ctr=np.array([.012,-.283,-.06]); S=1/.55; co=(co-ctr)*S
_,w=np.unique(np.round(co*1e4).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); k=w.max()+1; TT=w[t]
_,lab=CC(coo_matrix((np.ones(len(TT)*2),(np.r_[TT[:,0],TT[:,1]],np.r_[TT[:,1],TT[:,2]])),shape=(k,k)),directed=False); fl=lab[TT[:,0]]
u,inv,c=np.unique(fl,return_inverse=True,return_counts=True); order=np.argsort(-c); rank=np.empty_like(order); rank[order]=np.arange(len(order)); fl=rank[inv.ravel()]
np.savez("/tmp/bee/geo.npz",co=co.astype(np.float32),t=t,uv=uv,mat=mat,part=fl,weld=w)
print("bbox",co.min(0).round(3),co.max(0).round(3),"parts",len(u))
for p in range(min(70,len(u))):
    P=co[np.unique(t[fl==p])]; print(p,"f",(fl==p).sum(),"c",P.mean(0).round(3),"size",np.ptp(P,axis=0).round(3),"mats",np.unique(mat[fl==p]))
