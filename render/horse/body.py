"""Finished horse: Grab3D Arabian Horse (CC0), skinned in numpy so it shares gait and motion blur with the skeleton."""
from kit import *
import bones as B
_d=np.load(B.W+"body.npz"); U=_d["u"].astype(np.float64); FF=_d["inv"].ravel()[_d["f"]]; UV=_d["uv"]; _i=np.zeros(len(U),int); _i[_d["inv"].ravel()]=np.arange(len(_d["v"])); _w=_d["W"][_i]
_perm=[B.I(n) for n in _d["names"]]; TOP=np.argsort(-_w,1)[:,:4]; WT=np.take_along_axis(_w,TOP,1); WT/=WT.sum(1,keepdims=True); TOP=np.array(_perm)[TOP]; UH=np.c_[U,np.ones(len(U))].astype(np.float32); WT=WT.astype(np.float32)
def skin(M,root=np.eye(4),U_=None):
    G=(root@M)[:,:3,:].astype(np.float32); H=UH if U_ is None else np.c_[U_,np.ones(len(U_))].astype(np.float32); v=np.zeros((len(H),3),np.float32)
    for k in range(4): v+=WT[:,k:k+1]*np.einsum("vij,vj->vi",G[TOP[:,k]],H)
    return v
def coat_mat(name="coat",reveal=False,gain=1.):
    """reveal: object property 'skin' moves an edge through the body along the attribute 'front' (0 nose .. 1 tail); in front of it the coat is solid"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; T={}
    for k,cs in(("basecolor","sRGB"),("normal","Non-Color"),("metallic-roughness","Non-Color")):
        t=N(nt,"ShaderNodeTexImage"); t.image=bpy.data.images.load(f"{B.W}{k}.png",check_existing=True); t.image.colorspace_settings.name=cs; T[k]=t
    g=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); g.inputs[7].default_value=(gain,gain*.985,gain*.96,1); L(T["basecolor"].outputs[0],g.inputs[6]); L(g.outputs[2],b.inputs["Base Color"]); sp=N(nt,"ShaderNodeSeparateColor"); L(T["metallic-roughness"].outputs[0],sp.inputs[0]); L(sp.outputs[1],b.inputs["Roughness"]); nm=N(nt,"ShaderNodeNormalMap",i0=1.); L(T["normal"].outputs[0],nm.inputs["Color"]); L(nm.outputs[0],b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value=.12; b.inputs["Sheen Roughness"].default_value=.4; b.inputs["Specular IOR Level"].default_value=.35
    if reveal:
        a=N(nt,"ShaderNodeAttribute",attribute_name="front"); o=N(nt,"ShaderNodeAttribute",attribute_name="skin",attribute_type="OBJECT"); r=N(nt,"ShaderNodeAttribute",attribute_name="rest"); n=N(nt,"ShaderNodeTexNoise",i2=9.,i3=4.); L(r.outputs["Vector"],n.inputs[0]); ad=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.10,i2=-.05); L(n.outputs[0],ad.inputs[0]); s=N(nt,"ShaderNodeMath",operation="ADD"); L(a.outputs["Fac"],s.inputs[0]); L(ad.outputs[0],s.inputs[1]); d=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(o.outputs["Fac"],d.inputs[0]); L(s.outputs[0],d.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=-.004,i2=.004); L(d.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs["Alpha"]); ed=N(nt,"ShaderNodeMapRange",i1=.0,i2=.05,i3=1.,i4=0.); L(d.outputs[0],ed.inputs[0]); b.inputs["Emission Color"].default_value=(1,.80,.42,1); mm=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=2.2); L(ed.outputs[0],mm.inputs[0]); L(mm.outputs[0],b.inputs["Emission Strength"])
    return m
class Body:
    def __init__(s,state,mat=None,name="horse",mod=None):
        s.state,s.mod=state,mod; o=s.o=mesh(name,U,FF,mat or coat_mat()); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",UV.astype(np.float32).ravel()); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",U.astype(np.float32).ravel()); a=o.data.attributes.new("front","FLOAT","POINT"); a.data.foreach_set("value",((U[:,1]+1.2)/2.4).astype(np.float32)); s.m=Moving(o,s.v)
    def v(s,t):
        st=s.state(t); v=skin(st[0],st[1],None if s.mod is None else s.mod(t)); return v
    def frame(s,f): s.m.frame(f)
