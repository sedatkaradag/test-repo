import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/claude/camel/src/camel.glb")
for o in bpy.data.objects:
    print(o.type,o.name,tuple(round(x,3) for x in o.dimensions),o.parent and o.parent.name, len(o.data.vertices) if o.type=="MESH" else "", len(o.data.polygons) if o.type=="MESH" else "")
for i in bpy.data.images: print("IMG",i.name,tuple(i.size))
for a in bpy.data.actions: print("ACT",a.name,tuple(a.frame_range))
print("fps",bpy.context.scene.render.fps)
A=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
for b in A.data.bones: print("B",b.name,"<",b.parent.name if b.parent else None,[round(x,2) for x in (A.matrix_world@b.head_local)],[round(x,2) for x in (A.matrix_world@b.tail_local)])
M=max((o for o in bpy.data.objects if o.type=="MESH"),key=lambda o:len(o.data.vertices))
import numpy as np
co=np.array([M.matrix_world@v.co for v in M.data.vertices]); print(co.min(0),co.max(0))
bpy.ops.wm.save_as_mainfile(filepath="/home/claude/camel/camel.blend")
