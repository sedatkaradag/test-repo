import bpy,numpy as np,bmesh
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath="/tmp/horse/skel/skel.glb")
V=[];F=[];n=0
for o in sorted([o for o in bpy.data.objects if o.type=="MESH"],key=lambda o:o.name):
    M=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; f=np.array([list(p.vertices) for p in o.data.polygons]); V.append(v);F.append(f+n);n+=len(v)
V=np.vstack(V);F=np.vstack(F); k=np.round(V,4); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
A=coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(u),)*2); nc,lab=connected_components(A,directed=False); print("verts",len(u),"faces",len(F),"parts",nc)
P=[]
for c in range(nc):
    m=lab==c
    if m.sum()<4: continue
    w=u[m]; P.append((c,m.sum(),w.min(0).round(2),w.max(0).round(2),w.mean(0).round(2)))
P.sort(key=lambda p:p[4][1])
for i,p in enumerate(P): print(i,"id",p[0],"n",p[1],p[2],p[3],"c",p[4])
np.savez("skel.npz",v=u,f=F,lab=lab)
