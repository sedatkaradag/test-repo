"""glb -> list of objects and loose parts, saves /tmp/bee/parts.blend"""
import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath="/tmp/bee/bee.glb")
for o in list(bpy.data.objects):
    print(o.type,o.name,o.parent and o.parent.name,[round(x,3) for x in o.dimensions],[round(x,3) for x in o.matrix_world.translation], len(o.data.polygons) if o.type=="MESH" else "", [m.name for m in o.data.materials] if o.type=="MESH" else "")
for m in bpy.data.materials:
    print("MAT",m.name,[ (n.type,n.image.name if n.type=="TEX_IMAGE" else "", [l.to_socket.name for x in n.outputs for l in x.links]) for n in m.node_tree.nodes if n.type=="TEX_IMAGE"])
bpy.ops.wm.save_as_mainfile(filepath="/tmp/bee/raw.blend")
