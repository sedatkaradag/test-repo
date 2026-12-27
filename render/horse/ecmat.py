import bpy,numpy as np
def colors(d,seed=3):
    rng=np.random.default_rng(seed); n=len(d["t"]); t=d["t"]; idm=d["id"]
    j=rng.uniform(-1,1,(400,3)); mus=np.array([.25,.016,.012])*(1+j[idm%400,:1]*.25); mus[:,1]*=1+.5*j[idm%400,1]; 
    C=np.zeros((n,3)); C[:]=[.15,.013,.010]
    bone=np.array([.66,.51,.32]); ten=np.array([.60,.42,.30]); cart=np.array([.42,.26,.21])
    am=np.abs(d["m"]); edge=np.clip((am-.80)/.2,0,1)
    M=t==0; C[M]=mus[M]
    te=np.clip(1-d["end"]/.10,0,1)**1.3*(1-edge)           # pale tendon at the ends of a muscle
    C=np.where(M[:,None],C*(1-te[:,None]*.75)+ten*te[:,None]*.75,C)
    C[t==1]=ten; C[t==2]=bone; C[t==3]=cart
    dark=np.array([.055,.008,.008]); g=np.clip(1-d["gap"],0,1)*.55+edge*.45; g=np.where(t<3,g,0); g=np.where(t==2,g*.55,g)
    C=C*(1-g[:,None])+dark*g[:,None]
    fib=np.where(M,1.,np.where(t==4,.7,np.where(t==1,.5,0.))); rough=np.where(M,.34,np.where(t==1,.36,np.where(t==2,.46,.4)))
    return C.astype(np.float32),fib.astype(np.float32),rough.astype(np.float32)
def attr(me,name,data):
    ty="FLOAT_COLOR" if data.ndim==2 else "FLOAT"
    if name in me.attributes: me.attributes.remove(me.attributes[name])
    a=me.attributes.new(name,ty,"POINT")
    if data.ndim==2: a.data.foreach_set("color",np.c_[data,np.ones(len(data))].astype(np.float32).ravel())
    else: a.data.foreach_set("value",data.astype(np.float32))
def N(nt,ty,**k):
    n=nt.nodes.new(ty)
    for a,v in k.items():
        if a[0]=="i" and a[1:].isdigit(): n.inputs[int(a[1:])].default_value=v
        else: setattr(n,a,v)
    return n
def make_mat(name="flesh"):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
    at=lambda s:N(nt,"ShaderNodeAttribute",attribute_name=s)
    col,fib,rgh,u,mm,idn,rest=at("ecol"),at("efib"),at("erough"),at("eu"),at("em"),at("eid"),at("erest")
    comb=N(nt,"ShaderNodeCombineXYZ"); s1=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=4.0); s2=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=15.0)
    L(u.outputs["Fac"],s1.inputs[0]); L(mm.outputs["Fac"],s2.inputs[0]); L(s1.outputs[0],comb.inputs[0]); L(s2.outputs[0],comb.inputs[1]); L(idn.outputs["Fac"],comb.inputs[2])
    n1=N(nt,"ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=1.6; n1.inputs["Detail"].default_value=5; n1.inputs["Roughness"].default_value=.7; L(comb.outputs[0],n1.inputs["Vector"])
    r=N(nt,"ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; L(n1.outputs["Fac"],r.inputs[0])
    mul=N(nt,"ShaderNodeMath",operation="MULTIPLY"); L(r.outputs[0],mul.inputs[0]); L(fib.outputs["Fac"],mul.inputs[1])
    lite=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MIX"); lite.inputs[7].default_value=(.55,.17,.11,1); L(col.outputs["Color"],lite.inputs[6])
    m2=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=.6); L(mul.outputs[0],m2.inputs[0]); L(m2.outputs[0],lite.inputs[0])
    # blotches from the resting position, so that they do not swim
    n2=N(nt,"ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=22; n2.inputs["Detail"].default_value=6; L(rest.outputs["Vector"],n2.inputs["Vector"])
    mr=N(nt,"ShaderNodeMapRange",i1=.3,i2=.7,i3=.72,i4=1.22); L(n2.outputs["Fac"],mr.inputs[0])
    mx=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); mx.inputs[0].default_value=1; L(lite.outputs[2],mx.inputs[6]); L(mr.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs["Base Color"])
    n3=N(nt,"ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=160; n3.inputs["Detail"].default_value=3; L(rest.outputs["Vector"],n3.inputs["Vector"])
    add=N(nt,"ShaderNodeMath",operation="ADD"); mf=N(nt,"ShaderNodeMath",operation="MULTIPLY",i1=.25); L(n3.outputs["Fac"],mf.inputs[0]); L(mul.outputs[0],add.inputs[0]); L(mf.outputs[0],add.inputs[1])
    bp=N(nt,"ShaderNodeBump"); bp.inputs["Strength"].default_value=.8; bp.inputs["Distance"].default_value=.004; L(add.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    L(rgh.outputs["Fac"],b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value=.25; b.inputs["Coat Roughness"].default_value=.18
    return m
def apply(me,d,E,L=None,soft=1):
    C,f,r=colors(d)
    for _ in range(soft if L is not None else 0): C=(.35*C+.65*(L@C)).astype(np.float32)
    fr=d['t']==4; d['u']=np.where(fr,E[:,2]*.8+E[:,1]*.5,d['u']); d['m']=np.where(fr,(E[:,1]-E[:,2]*.6)*14,d['m']); attr(me,"ecol",C); attr(me,"efib",f); attr(me,"erough",r); attr(me,"eu",d["u"]*20); attr(me,"em",d["m"]); attr(me,"eid",d["id"]*3.7)
    a=me.attributes.get("erest") or me.attributes.new("erest","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",E.astype(np.float32).ravel())
