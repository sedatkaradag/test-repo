"""Finished horse: Grab3D Arabian Horse (CC0), skinned in numpy so it shares gait and motion blur with the skeleton."""
from kit import *; import os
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
    g=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); g.inputs[7].default_value=(*(gain if isinstance(gain,tuple) else (gain,gain*.985,gain*.96)),1); L(T["basecolor"].outputs[0],g.inputs[6]); L(g.outputs[2],b.inputs["Base Color"]); sp=N(nt,"ShaderNodeSeparateColor"); L(T["metallic-roughness"].outputs[0],sp.inputs[0]); L(sp.outputs[1],b.inputs["Roughness"]); nm=N(nt,"ShaderNodeNormalMap",i0=1.); L(T["normal"].outputs[0],nm.inputs["Color"]); L(nm.outputs[0],b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value=.12; b.inputs["Sheen Roughness"].default_value=.4; b.inputs["Specular IOR Level"].default_value=.35
    if reveal:
        a=N(nt,"ShaderNodeAttribute",attribute_name="front"); o=N(nt,"ShaderNodeAttribute",attribute_name="skin",attribute_type="OBJECT"); r=N(nt,"ShaderNodeAttribute",attribute_name="rest"); n=N(nt,"ShaderNodeTexNoise",i2=9.,i3=4.); L(r.outputs["Vector"],n.inputs[0]); ad=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.10,i2=-.05); L(n.outputs[0],ad.inputs[0]); s=N(nt,"ShaderNodeMath",operation="ADD"); L(a.outputs["Fac"],s.inputs[0]); L(ad.outputs[0],s.inputs[1]); d=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(o.outputs["Fac"],d.inputs[0]); L(s.outputs[0],d.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=-.004,i2=.004); L(d.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs["Alpha"]); ed=N(nt,"ShaderNodeMapRange",i1=.0,i2=.05,i3=1.,i4=0.); L(d.outputs[0],ed.inputs[0]); b.inputs["Emission Color"].default_value=(1,.80,.42,1); mm=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=2.2); L(ed.outputs[0],mm.inputs[0]); L(mm.outputs[0],b.inputs["Emission Strength"])
    return m
class Body:
    def __init__(s,state,mat=None,name="horse",mod=None):
        s.state,s.mod=state,mod; o=s.o=mesh(name,U,FF,mat or coat_mat()); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",UV.astype(np.float32).ravel()); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",U.astype(np.float32).ravel()); a=o.data.attributes.new("front","FLOAT","POINT"); a.data.foreach_set("value",((U[:,1]+1.2)/2.4).astype(np.float32)); s.m=Moving(o,s.v)
    def v(s,t):
        st=s.state(t); v=skin(st[0],st[1],None if s.mod is None else s.mod(t)); return v
    def frame(s,f): s.m.frame(f)
_hair=None
def weights(P,k=6):
    """rig weights for any rest-pose point, taken from the nearest skin (mane and tail hair left out)"""
    from scipy.spatial import cKDTree; global _hair
    if _hair is None: t=np.array([B.NAMES[i].startswith("tail") for i in range(len(B.NAMES))]); _hair=np.where((WT*t[TOP]).sum(1)<.05)[0]
    d,i=cKDTree(U[_hair]).query(P,k); w=1/(d+.02); w/=w.sum(1,keepdims=True); A=np.zeros((len(P),len(B.NAMES)),np.float32)
    for a in range(k):
        for b in range(4): np.add.at(A,(np.arange(len(P)),TOP[_hair[i[:,a]],b]),w[:,a]*WT[_hair[i[:,a]],b])
    return A
class Attached:
    """any rest-pose mesh that moves with the horse"""
    def __init__(s,o,state,P,A=None,mod=None): s.P,s.state,s.mod=np.c_[P,np.ones(len(P))],state,mod; s.A=weights(P) if A is None else A; s.o=o; s.m=Moving(o,s.v)
    def v(s,t): st=s.state(t); G=(st[1]@st[0])[:,:3,:]; P=s.P if s.mod is None else np.c_[s.mod(t),np.ones(len(s.P))]; return np.einsum("vb,bij,vj->vi",s.A,G,P,optimize=True)
    def frame(s,f): s.m.frame(f)
def glass_mat(name="glasshorse",tint=(.80,.92,1.),lo=.05,hi=.85,p=2.2):
    """see-through skin: clear in the middle, bright at the rim"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; tr=N(nt,"ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(*[.5+.5*x for x in tint],1); d=N(nt,"ShaderNodeBsdfPrincipled") if 0 else N(nt,"ShaderNodeBsdfDiffuse"); d.inputs[0].default_value=(*tint,1); g=N(nt,"ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.12; m1=N(nt,"ShaderNodeMixShader",i0=.35); L(d.outputs[0],m1.inputs[1]); L(g.outputs[0],m1.inputs[2]); lw=N(nt,"ShaderNodeLayerWeight",i0=.5); pw=N(nt,"ShaderNodeMath",operation="POWER",i1=p); L(lw.outputs["Facing"],pw.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i3=lo,i4=hi); L(pw.outputs[0],mr.inputs[0]); gm=N(nt,"ShaderNodeNewGeometry"); bf=N(nt,"ShaderNodeMath",operation="SUBTRACT",i0=1.); L(gm.outputs["Backfacing"],bf.inputs[1]); mu=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(bf.outputs[0],mu.inputs[0]); L(mr.outputs[0],mu.inputs[1]); mx=N(nt,"ShaderNodeMixShader"); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(m1.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs[0]); return m

_lod=None
def lod(ratio=.14):
    """lighter body for horses that are not close: decimated once, weights from the nearest full point"""
    global _lod; fp=B.W+"lod.npz"
    if _lod is None:
        if not os.path.exists(fp):
            o=mesh("lodtmp",U,FF); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",UV.astype(np.float32).ravel()); m=o.modifiers.new("d","DECIMATE"); m.ratio=ratio; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v=np.array([x.co[:] for x in e.vertices]); f=np.array([t.vertices[:] for t in e.loop_triangles]); l=np.array([t.loops[:] for t in e.loop_triangles]); uv=np.array([x.uv[:] for x in e.uv_layers[0].data])[l].reshape(-1,2); bpy.data.objects.remove(o)
            from scipy.spatial import cKDTree; d,i=cKDTree(U).query(v); np.savez_compressed(fp,v=v.astype(np.float32),f=f.astype(np.int32),uv=uv.astype(np.float32),top=TOP[i].astype(np.int16),w=WT[i].astype(np.float32))
        _lod={k:x for k,x in np.load(fp).items()}
    return _lod
class Lod:
    def __init__(s,state,mat=None,name="horse"):
        d=lod(); s.state=state; s.H=np.c_[d["v"],np.ones(len(d["v"]))].astype(np.float32); s.T,s.W=d["top"].astype(int),d["w"]; o=s.o=mesh(name,d["v"],d["f"],mat or coat_mat()); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",d["uv"].ravel()); a=o.data.attributes.new("rest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",d["v"].ravel()); s.m=Moving(o,s.v)
    def v(s,t):
        st=s.state(t); G=(st[1]@st[0])[:,:3,:].astype(np.float32); return sum(s.W[:,k:k+1]*np.einsum("vij,vj->vi",G[s.T[:,k]],s.H) for k in range(4))
    def frame(s,f): s.m.frame(f)
