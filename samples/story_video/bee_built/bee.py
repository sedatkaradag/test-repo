"""The bee as named rigid parts with joints. geo.npz from split.py; textures from the glb. Body length 1 (= 13 mm), head to -X, Z up."""
import bpy,numpy as np,mathutils,math,os
from scipy.spatial import cKDTree
V=mathutils.Vector; M4=mathutils.Matrix
G=np.load("/tmp/bee/geo.npz"); co,t,uv,mat,part=(G[k] for k in("co","t","uv","mat","part"))
NP=part.max()+1; C=np.array([co[np.unique(t[part==p])].mean(0) for p in range(NP)]); F=np.bincount(part)
def name(p):
    x,y,z=C[p]; s="L" if y>0 else "R"; a=abs(y)
    if p==1: return "abdomen"
    if p in(2,3): return "wingF"+s
    if p in(4,5): return "wingH"+s
    if p in(0,9,14,31,56): return "thorax"
    if p in(61,62): return "tegula"+s
    if x>.42 and a<.02: return "sting"
    if (x<-.42 and z>-.03 and a<.16) or x<-.54: return "ant"+s
    if x<-.31 and a<.125: return "head"
    if a<.03: return "thorax" if x>-.33 else "head"
    if x<-.2: return "leg1"+s
    if x<-.065: return "leg2"+s
    return "leg3"+s
NAMES=[name(p) for p in range(NP)]; GROUP={}
for p,n in enumerate(NAMES): GROUP.setdefault(n,[]).append(p)
def pts(p): return co[np.unique(t[part==p])]
def chain(ps):
    """leg parts in order from the body to the claw, joint point of each with the one before it"""
    P={p:pts(p) for p in ps}; T={p:cKDTree(P[p]) for p in ps}; root=min(ps,key=lambda p:np.hypot(abs(C[p][1]),(C[p][2]+.08)*.3)); done=[root]; joint={root:P[root][np.argmax(P[root][:,2])]}; par={root:None}; rest=set(ps)-{root}
    while rest:
        best=min(((T[a].query(P[b])[0].min(),b,a) for b in rest for a in done)); d,b,a=best; dd,ii=T[a].query(P[b]); k=dd<=np.percentile(dd,4); joint[b]=P[b][k].mean(0); par[b]=a; done.append(b); rest.remove(b)
    return done,joint,par
def N(nt,kind,**k):
    n=nt.nodes.new(kind)
    for a,v in k.items():
        if a[0]=="i" and a[1:].isdigit(): n.inputs[int(a[1:])].default_value=v
        else: setattr(n,a,v)
    return n
def img(fp,cs="sRGB"):
    im=bpy.data.images.load(fp,check_existing=True); im.colorspace_settings.name=cs; return im
TX="/tmp/bee/tex/"
def materials():
    """body materials: ivory shell (skin=0) -> the model's own colours (skin=1), driven by the object property skin"""
    out=[]
    for k,(c,s) in enumerate((("0","1"),("4","5"),("8","9"))):
        m=bpy.data.materials.new(f"body{k}"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
        tc=N(nt,"ShaderNodeTexImage",image=img(TX+c+".png")); at=N(nt,"ShaderNodeAttribute",attribute_type="OBJECT",attribute_name="skin")
        g=N(nt,"ShaderNodeNewGeometry"); ob=N(nt,"ShaderNodeTexCoord"); no=N(nt,"ShaderNodeTexNoise"); no.inputs["Scale"].default_value=22; no.inputs["Detail"].default_value=5; L(ob.outputs["Object"],no.inputs["Vector"])
        iv=N(nt,"ShaderNodeValToRGB"); e=iv.color_ramp.elements; e[0].position=.30; e[0].color=(.62,.40,.18,1); e[1].position=.62; e[1].color=(.90,.77,.54,1); L(no.outputs["Fac"],iv.inputs[0])
        pt=N(nt,"ShaderNodeMapRange",i1=.44,i2=.52,i3=.35,i4=1.); L(g.outputs["Pointiness"],pt.inputs[0]); mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); mu.inputs[0].default_value=1.; L(iv.outputs[0],mu.inputs[6]); L(pt.outputs[0],mu.inputs[7])
        mx=N(nt,"ShaderNodeMix",data_type="RGBA"); L(at.outputs["Fac"],mx.inputs[0]); L(mu.outputs[2],mx.inputs[6]); L(tc.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs["Base Color"])
        b.inputs["Roughness"].default_value=.34; b.inputs["Subsurface Weight"].default_value=.0; b.inputs["Coat Weight"].default_value=.35; b.inputs["Coat Roughness"].default_value=.15
        bp=N(nt,"ShaderNodeBump",i0=.12); bp.inputs["Distance"].default_value=.01; n2=N(nt,"ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=90; L(ob.outputs["Object"],n2.inputs["Vector"]); L(n2.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
        out.append(m)
    # wings: clear film with veins, thin film colours
    for k,(c,s) in enumerate((("4","5"),("8","9"))):
        m=bpy.data.materials.new(f"wing{k}"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
        tc=N(nt,"ShaderNodeTexImage",image=img(TX+c+".png")); hs=N(nt,"ShaderNodeSeparateColor",mode="HSV"); L(tc.outputs[0],hs.inputs[0])
        al=N(nt,"ShaderNodeMapRange",i1=.16,i2=.55,i3=.16,i4=1.); L(hs.outputs[1],al.inputs[0]); dk=N(nt,"ShaderNodeMapRange",i1=.75,i2=.35,i3=.0,i4=.8); L(hs.outputs[2],dk.inputs[0]); mxx=N(nt,"ShaderNodeMath",operation="MAXIMUM"); L(al.outputs[0],mxx.inputs[0]); L(dk.outputs[0],mxx.inputs[1])
        ve=N(nt,"ShaderNodeMix",data_type="RGBA"); L(mxx.outputs[0],ve.inputs[0]); ve.inputs[6].default_value=(.93,.95,.97,1); ve.inputs[7].default_value=(.20,.075,.02,1); L(ve.outputs[2],b.inputs["Base Color"]); L(mxx.outputs[0],b.inputs["Alpha"])
        b.inputs["Roughness"].default_value=.12; b.inputs["Thin Film Thickness"].default_value=420; b.inputs["Thin Film IOR"].default_value=1.5; out.append(m)
    return out
AX0,AX1=-.045,.47            # abdomen from waist to tip
CUTS=[-9,.045,.13,.215,.30,.375,9]
def build(col=None):
    """objects named by bone; returns bones: name -> dict(obj, pivot, parent, center)"""
    col=col or bpy.context.scene.collection; MM=materials(); weld=G["weld"]; nv=weld.max()+1; W=np.zeros((nv,3),np.float32); W[weld]=co; B={}
    def add(n,f,pivot,parent,wing=False):
        tt=weld[t[f]]; ok=(tt[:,0]!=tt[:,1])&(tt[:,1]!=tt[:,2])&(tt[:,0]!=tt[:,2]); tt=tt[ok]; f=np.flatnonzero(f)[ok]; u,i=np.unique(tt,return_inverse=True); i=i.reshape(-1,3); pv=np.array(pivot,np.float32)
        me=bpy.data.meshes.new(n); me.from_pydata((W[u]-pv).tolist(),[],i.tolist()); ul=me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv",uv[f].reshape(-1)); me.shade_smooth()
        ms=np.unique(mat[f]); 
        for q in ms: me.materials.append(MM[q] if not wing else MM[3 if q==1 else 4])
        me.polygons.foreach_set("material_index",np.searchsorted(ms,mat[f]).astype(np.int32)); me.update()
        o=bpy.data.objects.new(n,me); col.objects.link(o); o["skin"]=0.; o.rotation_mode="QUATERNION"; B[n]=dict(obj=o,pivot=V(pv),parent=parent,center=V((W[u].mean(0)-pv)))
    S=lambda ps:np.isin(part,ps)
    add("thorax",S(GROUP["thorax"]+GROUP["tegulaL"]+GROUP["tegulaR"]),(-.15,0,.013),None)
    add("head",S(GROUP["head"]),(-.295,0,-.005),"thorax")
    fx=co[t].mean(1)[:,0]; a=part==1
    for k in range(6): add(f"abd{k}",a&(fx>=CUTS[k])&(fx<CUTS[k+1]),(max(CUTS[k],-.03),0,.0),"thorax" if k==0 else f"abd{k-1}")
    add("sting",S(GROUP["sting"]),(.44,0,-.13),"abd5")
    for s,sg in(("L",1),("R",-1)):
        q=[p for p in GROUP["ant"+s] if p in(63,64,65,66,32,33,67,68,69,70)or True]; sc=[p for p in q if C[p][0]>-.535]; fl=[p for p in q if p not in sc]
        add("ant0"+s,S(sc),(-.435,.02*sg,.02),"head"); add("ant1"+s,S(fl),(-.545,.075*sg,.055),"ant0"+s)
        add("wingF"+s,S(GROUP["wingF"+s]),(-.155,.135*sg,.07),"thorax",True); add("wingH"+s,S(GROUP["wingH"+s]),(-.10,.12*sg,.07),"thorax",True)
        for l in "123":
            d,j,par=chain(GROUP[f"leg{l}{s}"]); z=lambda p:C[p]
            n0={"1":1,"2":1,"3":2}[l]; segs=[d[:n0],d[n0:n0+1],d[n0+1:n0+2],d[n0+2:n0+3],d[n0+3:]]; prev="thorax"
            for k,ps in enumerate(segs): nm=f"leg{l}{s}{k}"; add(nm,S(ps),j[ps[0]],prev); prev=nm
    return B
def world(B,body,local={},fly={}):
    """bone -> world matrix. local: name -> Quaternion about the joint; fly: name -> (offset Vector, Quaternion) for the fly-in, around the part centre, in world space"""
    P={}; O={}
    def rec(n):
        if n in P: return P[n]
        b=B[n]; q=local.get(n); R=q.to_matrix().to_4x4() if q is not None else M4.Identity(4)
        if b["parent"] is None: m=body@M4.Translation(b["pivot"])@R
        else: pb=B[b["parent"]]; m=rec(b["parent"])@M4.Translation(b["pivot"]-pb["pivot"])@R
        P[n]=m; return m
    for n in B:
        m=rec(n)
        if n in fly: off,q=fly[n]; c=m@B[n]["center"]; m=M4.Translation(c+off)@q.to_matrix().to_4x4()@M4.Translation(-c)@m
        O[n]=m
    return O
if __name__=="__main__":
    for n in sorted(GROUP): print(n,GROUP[n],sum(F[p] for p in GROUP[n]))
    for n in sorted(GROUP):
        if n.startswith("leg"): d,j,p=chain(GROUP[n]); print(n,[(a,p[a],j[a].round(3).tolist(),int(F[a])) for a in d])
