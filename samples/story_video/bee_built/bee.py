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
        xa=N(nt,"ShaderNodeAttribute",attribute_type="OBJECT",attribute_name="xray"); lw=N(nt,"ShaderNodeLayerWeight",i0=.42); pw=N(nt,"ShaderNodeMath",operation="POWER",i1=1.6); L(lw.outputs["Facing"],pw.inputs[0]); mr=N(nt,"ShaderNodeMapRange",i1=0.,i2=1.,i3=.08,i4=.92); L(pw.outputs[0],mr.inputs[0])
        tr=N(nt,"ShaderNodeBsdfTransparent"); rim=N(nt,"ShaderNodeEmission"); rim.inputs[0].default_value=(.98,.93,.82,1); rim.inputs[1].default_value=.75; x1=N(nt,"ShaderNodeMixShader"); L(mr.outputs[0],x1.inputs[0]); L(tr.outputs[0],x1.inputs[1]); L(rim.outputs[0],x1.inputs[2])
        x2=N(nt,"ShaderNodeMixShader"); L(xa.outputs["Fac"],x2.inputs[0]); L(b.outputs[0],x2.inputs[1]); L(x1.outputs[0],x2.inputs[2]); L(x2.outputs[0],nt.nodes["Material Output"].inputs[0]); out.append(m)
    # wings: clear film with veins, thin film colours
    for k,(c,s) in enumerate((("4","5"),("8","9"))):
        m=bpy.data.materials.new(f"wing{k}"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
        tc=N(nt,"ShaderNodeTexImage",image=img(TX+c+".png")); hs=N(nt,"ShaderNodeSeparateColor",mode="HSV"); L(tc.outputs[0],hs.inputs[0])
        al=N(nt,"ShaderNodeMapRange",i1=.16,i2=.55,i3=.27,i4=1.); L(hs.outputs[1],al.inputs[0]); dk=N(nt,"ShaderNodeMapRange",i1=.75,i2=.35,i3=.0,i4=.8); L(hs.outputs[2],dk.inputs[0]); mxx=N(nt,"ShaderNodeMath",operation="MAXIMUM"); L(al.outputs[0],mxx.inputs[0]); mxx.inputs[1].default_value=.0
        ve=N(nt,"ShaderNodeMix",data_type="RGBA"); L(mxx.outputs[0],ve.inputs[0]); ve.inputs[6].default_value=(.93,.95,.97,1); ve.inputs[7].default_value=(.20,.075,.02,1); L(ve.outputs[2],b.inputs["Base Color"]); L(mxx.outputs[0],b.inputs["Alpha"])
        b.inputs["Roughness"].default_value=.12; b.inputs["Thin Film Thickness"].default_value=420; b.inputs["Thin Film IOR"].default_value=1.5; out.append(m)
    m=bpy.data.materials.new("eye"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; at=N(nt,"ShaderNodeAttribute",attribute_type="OBJECT",attribute_name="eye"); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); L(at.outputs["Fac"],mx.inputs[0]); mx.inputs[6].default_value=(.86,.72,.50,1); mx.inputs[7].default_value=(.012,.008,.007,1); L(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.16; b.inputs["Coat Weight"].default_value=.8
    tc=N(nt,"ShaderNodeTexCoord"); vo=N(nt,"ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=115; vo.inputs["Randomness"].default_value=.12; L(tc.outputs["Object"],vo.inputs["Vector"]); bp=N(nt,"ShaderNodeBump",i0=.30,invert=True); bp.inputs["Distance"].default_value=.004; L(vo.outputs["Distance"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); out.append(m)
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
        o=bpy.data.objects.new(n,me); col.objects.link(o); o["skin"]=0.; o["xray"]=0.; o["eye"]=0.; o.rotation_mode="QUATERNION"; B[n]=dict(obj=o,pivot=V(pv),parent=parent,center=V((W[u].mean(0)-pv)))
    S=lambda ps:np.isin(part,ps)
    add("thorax",S(GROUP["thorax"]+GROUP["tegulaL"]+GROUP["tegulaR"]),(-.15,0,.013),None)
    add("head",S([p for p in GROUP["head"] if p not in(23,24)]),(-.295,0,-.005),"thorax"); add("eyeL",S([23]),(-.371,.097,.039),"head"); add("eyeR",S([24]),(-.370,-.097,.036),"head")
    for q in "LR": o=B["eye"+q]["obj"]; o.data.materials.clear(); o.data.materials.append(MM[5]); o.data.polygons.foreach_set("material_index",np.zeros(len(o.data.polygons),np.int32))
    import bmesh; add("ABD",part==1,(0,0,0),None); src=B.pop("ABD")["obj"]
    for k in range(6):
        pv=V((max(CUTS[k],-.03),0,0)); bm=bmesh.new(); bm.from_mesh(src.data); nrm=V((1,0,-.28)).normalized()
        for c,sg in((CUTS[k],-1),(CUTS[k+1],1)):
            if abs(c)<5: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(c,0,0),plane_no=nrm,clear_inner=sg<0,clear_outer=sg>0)
        bmesh.ops.translate(bm,verts=bm.verts[:],vec=-pv); me=bpy.data.meshes.new(f"abd{k}"); bm.to_mesh(me); bm.free(); me.shade_smooth()
        for q in src.data.materials: me.materials.append(q)
        o=bpy.data.objects.new(f"abd{k}",me); col.objects.link(o); o["skin"]=0.; o["xray"]=0.; o["eye"]=0.; o.rotation_mode="QUATERNION"; vv=np.array([v.co for v in me.vertices]); B[f"abd{k}"]=dict(obj=o,pivot=pv,parent="thorax" if k==0 else f"abd{k-1}",center=V(vv.mean(0)))
    bpy.data.objects.remove(src)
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
FURC={"thorax":(26000,.050,(.80,.48,.13),(.22,.11,.03)),"head":(7000,.017,(.82,.56,.22),(.22,.12,.04)),"abd0":(4200,.028,(.84,.56,.18),(.30,.16,.05)),"abd1":(3000,.013,(.88,.64,.28),(.45,.26,.08)),"abd2":(3000,.012,(.88,.64,.28),(.45,.26,.08)),"abd3":(2600,.011,(.88,.64,.28),(.45,.26,.08)),"abd4":(1800,.010,(.7,.5,.24),(.3,.18,.07))}
def fur(B,scale=1.,seed=2):
    """hair curves per bone; returns name -> (obj, roots, points) ; grow(F,name,g) sets the length 0..1"""
    r=np.random.default_rng(seed); F={}
    for n,(cnt,ln,c0,c1) in FURC.items():
        me=B[n]["obj"].data; me.calc_loop_triangles(); vc=np.array([v.co for v in me.vertices]); vn=np.array([v.normal for v in me.vertices]); tr=np.array([x.vertices for x in me.loop_triangles]); P=vc[tr]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); cnt=int(cnt*scale)
        if n=="head":
            cc=P.mean(1)+np.array(B[n]["pivot"]); ar=ar*(np.minimum(*[((cc[:,0]+.371)/.066)**2+((cc[:,1]-s*.097)/.052)**2+((cc[:,2]-.039)/.098)**2 for s in(1,-1)])>1)
        i=r.choice(len(tr),cnt,p=ar/ar.sum()); b=r.dirichlet((1,1,1),cnt); root=(P[i]*b[...,None]).sum(1); nn=(vn[tr[i]]*b[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
        back=np.array((1.,0,-.15)); d=nn+.55*back+r.normal(size=(cnt,3))*.22; d/=np.linalg.norm(d,axis=1)[:,None]; L_=ln*r.uniform(.6,1.15,cnt)[:,None]; q=np.stack([root,root+d*L_*.36,root+(d+.10*back)*L_*.70+np.array((0,0,-.02))*L_,root+(d+.28*back)*L_+np.array((0,0,-.08))*L_],1)
        hc=bpy.data.hair_curves.new("fur_"+n); hc.add_curves([4]*cnt); hc.position_data.foreach_set("vector",q.astype(np.float32).ravel()); ra=hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT"); ra.data.foreach_set("value",np.tile(np.array((.0013,.0012,.0009,.0002),np.float32),cnt))
        m=bpy.data.materials.new("fur_"+n); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes["Principled BSDF"]; hi=N(nt,"ShaderNodeHairInfo"); mx=N(nt,"ShaderNodeMix",data_type="RGBA"); nt.links.new(hi.outputs["Intercept"],mx.inputs[0]); mx.inputs[6].default_value=(*c1,1); mx.inputs[7].default_value=(*c0,1); nt.links.new(mx.outputs[2],bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value=.45; bs.inputs["Specular IOR Level"].default_value=.35; hc.materials.append(m)
        o=bpy.data.objects.new("fur_"+n,hc); bpy.context.scene.collection.objects.link(o); o.rotation_mode="QUATERNION"; F[n]=(o,root.astype(np.float32),q.astype(np.float32))
    return F
def grow(F,n,g):
    o,root,q=F[n]; o.hide_render=g<=.01; p=root[:,None]+(q-root[:,None])*max(g,.01); o.data.position_data.foreach_set("vector",p.ravel()); o.data.update_tag()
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
