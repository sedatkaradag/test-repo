"""pose matrices of the body's clips -> clips.npz (deform matrix of every rig bone for every clip frame), body.blend with the mesh and armature"""
import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath="/tmp/horse/body/body.glb"); s=bpy.context.scene; arm=bpy.data.objects["purebind_armature"]; bpy.data.objects.remove(bpy.data.objects["Icosphere"])
for tr in arm.animation_data.nla_tracks: tr.mute=True
B=[b.name for b in arm.data.bones]; A=np.array(arm.matrix_world); rest=np.array([A@np.array(arm.data.bones[b].matrix_local) for b in B]); out=dict(names=np.array(B),rest=rest,parent=np.array([B.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]))
for n in("run","canter","walk","idle"):
    act=bpy.data.actions[n]; arm.animation_data.action=act
    if arm.animation_data.action_slot is None: arm.animation_data.action_slot=act.slots[0]
    a,b=map(int,act.frame_range); F=[]
    for f in range(a,b+1): s.frame_set(f); F.append([np.array(arm.matrix_world@arm.pose.bones[x].matrix)@np.linalg.inv(rest[i]) for i,x in enumerate(B)])
    F=np.array(F); out[n]=F; print(n,F.shape,"loop gap",np.abs(F[0]-F[-1]).max().round(4),"hips path",F[:,B.index("hips"),:3,3].round(2)[[0,len(F)//2,-1]].tolist())
np.savez("/tmp/horse/w/clips.npz",**out); arm.animation_data_clear(); 
for pb in arm.pose.bones: pb.matrix_basis.identity(); pb.rotation_mode="QUATERNION"
o=bpy.data.objects["arabian-horse"]; o.name="body"; bpy.ops.wm.save_as_mainfile(filepath="/tmp/horse/w/body.blend"); print([m.type for m in o.modifiers],o.parent.name)
