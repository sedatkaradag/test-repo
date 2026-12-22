import bpy,sys,math,numpy as np; sys.path.insert(0,"."); import ecorche,ecmat
exec(open("views.py").read().split('if __name__')[0].replace('"camel.blend"','"weld.blend"').replace('bpy.data.objects.remove(bpy.data.objects["Icosphere"])',''))
b=np.load("ecb.npz"); L=ecorche.laplace(b["ed"],len(b["co"])); q=b["q"]; tri=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
d=ecorche.paint(b["co"].astype(float),tri,L,b["W"],list(b["names"])); bpy.data.objects.remove(M)
me=bpy.data.meshes.new("e"); n=len(b["co"]); me.vertices.add(n); me.vertices.foreach_set("co",d["E"].astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index",q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start",np.arange(len(q))*4); me.update(calc_edges=True); me.shade_smooth()
M=bpy.data.objects.new("e",me); s.collection.objects.link(M); ecmat.apply(me,d,b["co"],L); me.materials.append(ecmat.make_mat())
s.view_settings.view_transform="AgX"; s.cycles.samples=24
which=sys.argv[1:] or ["side","34"]
SGN=-1
if "side" in which: shot("e_side",(-10,0,1.1),(90,0,-90),3.2,1500,1100,.1 if "grid" in which else None,0,1.1)
if "34" in which:
    c.type="PERSP"; c.lens=50; co.location=(-3.6,-4.2,1.5)
    import mathutils; co.rotation_euler=(mathutils.Vector((0,0,1.05))-co.location).to_track_quat("-Z","Y").to_euler()
    lo.rotation_euler=(math.radians(50),0,math.radians(-80)); s.render.resolution_x=1300; s.render.resolution_y=1100; s.render.filepath="/home/claude/camel/v_e_34.png"; bpy.ops.render.render(write_still=True)
