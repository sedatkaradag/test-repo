import sys,time; sys.path.insert(0,"."); from world import *
s,R=setup(720,1280,100,32); t=time.time()
nt=R.M.data.materials[0].node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; l=b.inputs["Base Color"].links[0]; h=N(nt,"ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value=.80; h.inputs["Value"].default_value=.92; nt.links.new(l.from_socket,h.inputs["Color"]); nt.links.new(h.outputs[0],b.inputs["Base Color"])
def go(f): 
    global t
    s.render.filepath="/home/claude/camel/"+f; bpy.ops.render.render(write_still=True); print("T",f,time.time()-t); t=time.time()
m=R.pose("walk",.72); R.put(R.e,R.deform(R.d["E"],R.We,m)); R.M.hide_render=True
look(R,(-4.3,-4.4,.95),(0,-.22,1.15),52,4); go("t1.png")
look(R,(-2.1,-2.3,1.75),(0,-.35,1.45),50,4); go("t3.png")
R.M.hide_render=False; R.e.hide_render=True; m=R.pose("walk",.2); R.put(R.M,R.deform(R.skin,R.Ws,m)); look(R,(-4.8,-4.4,.8),(0,-.2,1.2),50,4); go("t2.png")
