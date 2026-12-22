import bpy,bmesh,numpy as np
bpy.ops.wm.open_mainfile(filepath="camel.blend")
bpy.data.objects.remove(bpy.data.objects["Icosphere"])
M=bpy.data.objects["dromedary-camel"]; me=M.data
bpy.context.view_layer.objects.active=M; M.select_set(True)
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(me); bm.free()
me.shade_smooth(); print("welded",len(me.vertices),len(me.polygons), "matrix",M.matrix_world, "parent inv",M.matrix_parent_inverse)
print([ (g.name) for g in M.vertex_groups][:80])
W=np.zeros((len(me.vertices),len(M.vertex_groups)),np.float32)
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
co=np.array([M.matrix_world@v.co for v in me.vertices]); ed=np.array([e.vertices[:] for e in me.edges]); f=np.array([p.vertices[:] for p in me.polygons])
np.savez("geo.npz",co=co,W=W,names=[g.name for g in M.vertex_groups],ed=ed,f=f,mw=np.array(M.matrix_world))
bm=bmesh.new(); bm.from_mesh(me); print("boundary edges",sum(e.is_boundary for e in bm.edges)); 
b=[e for e in bm.edges if e.is_boundary]; print([tuple(round(c,2) for c in (M.matrix_world@e.verts[0].co)) for e in b[::max(1,len(b)//25)]])
bpy.data.actions and [a.name for a in bpy.data.actions]
bpy.ops.wm.save_as_mainfile(filepath="/home/claude/camel/weld.blend")
