"""muscle horse as a scene object; props: 'on' (0..1.2 sweeps the muscles on from tail to nose), 'tired' (0..1 red to grey-blue)"""
from kit import *; import bones as B,body,muscle,ecmat
def mat(name="flesh"):
    m=ecmat.make_mat(name); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket; pr=lambda n:N(nt,"ShaderNodeAttribute",attribute_name=n,attribute_type="OBJECT"); fr=N(nt,"ShaderNodeAttribute",attribute_name="front"); rs=N(nt,"ShaderNodeAttribute",attribute_name="erest"); no=N(nt,"ShaderNodeTexNoise",i2=7.,i3=4.); L(rs.outputs["Vector"],no.inputs[0])
    sz=N(nt,"ShaderNodeSeparateXYZ"); L(rs.outputs["Vector"],sz.inputs[0]); a=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.42,i2=-.05); L(sz.outputs[2],a.inputs[0]); a2=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.35); L(no.outputs[0],a2.inputs[0]); L(a.outputs[0],a2.inputs[2]); d=N(nt,"ShaderNodeMath",operation="SUBTRACT"); t=pr("tired"); L(t.outputs["Fac"],d.inputs[0]); L(a2.outputs[0],d.inputs[1]); mr=N(nt,"ShaderNodeMapRange",i1=-.12,i2=.12,i3=0.,i4=.86); L(d.outputs[0],mr.inputs[0])
    hs=N(nt,"ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=.35; hs.inputs["Value"].default_value=1.7; L(src,hs.inputs["Color"]); bl=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); bl.inputs[7].default_value=(.62,.76,1.08,1); L(hs.outputs[0],bl.inputs[6]); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); L(mr.outputs[0],mx.inputs[0]); L(src,mx.inputs[6]); L(bl.outputs[2],mx.inputs[7]); br=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY",i0=1.); br.inputs[7].default_value=(1.75,1.6,1.55,1); L(mx.outputs[2],br.inputs[6]); L(br.outputs[2],b.inputs["Base Color"])
    ad=N(nt,"ShaderNodeMath",operation="MULTIPLY_ADD",i1=.10); L(no.outputs[0],ad.inputs[0]); inv=N(nt,"ShaderNodeMath",operation="SUBTRACT",i0=1.); L(fr.outputs["Fac"],inv.inputs[1]); L(inv.outputs[0],ad.inputs[2]); o=pr("on"); s=N(nt,"ShaderNodeMath",operation="SUBTRACT"); L(o.outputs["Fac"],s.inputs[0]); L(ad.outputs[0],s.inputs[1]); al=N(nt,"ShaderNodeMapRange",i1=-.004,i2=.004); L(s.outputs[0],al.inputs[0]); L(al.outputs[0],b.inputs["Alpha"]); b.inputs["Coat Weight"].default_value=.35
    ho=pr("hot"); n5=N(nt,"ShaderNodeTexNoise",i2=5.,i3=3.); L(rs.outputs["Vector"],n5.inputs[0]); m5=N(nt,"ShaderNodeMapRange",i1=.32,i2=.68,i3=.25,i4=1.); L(n5.outputs[0],m5.inputs[0]); em=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(ho.outputs["Fac"],em.inputs[0]); L(m5.outputs[0],em.inputs[1]); e2=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=.75); L(em.outputs[0],e2.inputs[0]); b.inputs["Emission Color"].default_value=(1.,.045,.0,1); L(e2.outputs[0],b.inputs["Emission Strength"]); return m
class Flesh:
    def __init__(s,state,name="flesh"):
        d=muscle.get(); s.state=state; s.H=np.c_[d["v"],np.ones(len(d["v"]))].astype(np.float32); s.T,s.W=d["top"].astype(int),d["w"]; o=s.o=mesh(name,d["v"],d["f"],mat())
        for k in("ecol","efib","erough","eu","em","eid"): ecmat.attr(o.data,k,d[k])
        a=o.data.attributes.new("erest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",d["v"].ravel()); a=o.data.attributes.new("front","FLOAT","POINT"); a.data.foreach_set("value",((d["v"][:,1]+1.2)/2.).astype(np.float32)); o["on"]=1.3; o["tired"]=-.3; o["hot"]=0.; s.m=Moving(o,s.v)
    def v(s,t):
        st=s.state(t); G=(st[1]@st[0])[:,:3,:].astype(np.float32); v=np.zeros((len(s.H),3),np.float32)
        for k in range(4): v+=s.W[:,k:k+1]*np.einsum("vij,vj->vi",G[s.T[:,k]],s.H)
        return v
    def frame(s,f): s.m.frame(f)
