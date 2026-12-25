"""Garden table set: sky and meadow panorama, wooden table, ruler on a pencil, paperclip, daisies. Units: 1 = 13 mm (one bee)."""
import bpy,numpy as np,cv2,math,mathutils,os
from PIL import Image,ImageDraw,ImageFont
from bee import N
V=mathutils.Vector; MM=1/13.
def pano(fp="/tmp/bee/pano.png",W=4096,H=2048,seed=4):
    """out-of-focus meadow under a clear blue sky, equirectangular, painted"""
    if os.path.exists(fp): return fp
    r=np.random.default_rng(seed); y=np.linspace(90,-90,H)[:,None]; im=np.zeros((H,W,3),np.float32)
    top,mid,hor=(np.array(c,np.float32) for c in((.10,.36,.84),(.33,.63,.96),(.80,.91,.98))); u=np.clip(y/90,0,1)[...,None]; sky=np.where(u<.28,hor+(mid-hor)*(u/.28)**.8,mid+(top-mid)*(np.clip(u-.28,0,1)/.72)**.8); im[:]=sky
    # soft clouds
    def noise(sx,sy,o=4,sd=0):
        rr=np.random.default_rng(sd); z=np.zeros((H,W),np.float32); a=1.
        for k in range(o):
            g=rr.normal(size=(max(2,int(sy*2**k)),max(2,int(sx*2**k)))).astype(np.float32); g=np.concatenate([g,g[:,:1]],1); z+=a*cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC); a*=.55
        return z
    c=noise(9,12,5,2); el=np.broadcast_to(y,(H,W)); m=np.clip((c-.35)/1.1,0,1)*np.clip((el-6)/14,0,1)*np.clip((75-el)/25,0,1); m=cv2.GaussianBlur(m,(0,0),13)[...,None]; im=im*(1-.85*m)+.85*m*np.array((1,1,1),np.float32)
    # trees and meadow
    h=3.5+2.6*noise(16,1,4,5)[0]*.9; h=np.clip(h,1.0,11); tr=(el<h[None]).astype(np.float32); tr=cv2.GaussianBlur(tr,(0,0),12)[...,None]; tn=noise(60,60,3,8)[...,None]; tc=np.array((.20,.42,.13),np.float32)*(1+.28*tn); im=im*(1-tr)+tr*np.clip(tc,0,1)
    g=cv2.GaussianBlur((el<-.5).astype(np.float32),(0,0),14)[...,None]; gn=noise(40,50,4,9)[...,None]; d=np.clip(-el/45,0,1)[...,None]; gc=np.array((.60,.74,.24),np.float32)*(1-d)+np.array((.30,.52,.12),np.float32)*d; im=im*(1-g)+g*np.clip(gc*(1+.16*gn),0,1)
    im=cv2.GaussianBlur(np.ascontiguousarray(im),(0,0),9)
    # flower discs (bokeh)
    cols=[(1,.99,.95)]*7+[(1,.84,.12)]*5+[(.98,.45,.50)]*1+[(.75,.52,.93)]*1
    for k in range(620):
        e=-r.uniform(.3,1)**2*42-.8; near=min(1,-e/30); R=int(r.uniform(.6,1.1)*(7+38*near)); x=int(r.integers(W)); yy=int((90-e)/180*H); a=float(r.uniform(.45,.9)); ov=im.copy() if False else None
        x0,x1,y0,y1=x-R-4,x+R+5,yy-R-4,min(H,yy+R+5)
        if x0<0 or x1>W or y0<0: continue
        k_=np.zeros((y1-y0,x1-x0),np.float32); cv2.circle(k_,(R+4,R+4),R,1.,-1,cv2.LINE_AA); rim=k_.copy(); cv2.circle(rim,(R+4,R+4),int(R*.86),.78,-1,cv2.LINE_AA); q=(rim*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-q)+q*np.array(cols[r.integers(len(cols))],np.float32)
    im=cv2.GaussianBlur(im,(0,0),3.2); cv2.imwrite(fp,(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1]); return fp
def world(rot=0.,strength=.80):
    w=bpy.data.worlds.new("sky"); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; L=nt.links.new; bg=nt.nodes["Background"]
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,rot); e=N(nt,"ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(pano()); L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],e.inputs[0]); L(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
def sun(az=-62,el=48,E=6.0):
    d=bpy.data.lights.new("sun","SUN"); d.energy=E; d.angle=.012; d.color=(1,.955,.87); o=bpy.data.objects.new("sun",d); bpy.context.scene.collection.objects.link(o); a,e=math.radians(az),math.radians(el); v=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); o.rotation_euler=v.to_track_quat("Z","Y").to_euler(); return o
def link(name,me,mat=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=loc
    if mat: me.materials.append(mat)
    return o
def box(name,sx,sy,sz,mat,loc=(0,0,0),bev=.02):
    import bmesh; b=bmesh.new(); bmesh.ops.create_cube(b,size=1); [setattr(v,"co",V((v.co.x*sx,v.co.y*sy,v.co.z*sz))) for v in b.verts]; bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=3,affect="EDGES"); me=bpy.data.meshes.new(name); b.to_mesh(me); return link(name,me,mat,loc)
def pbr(name,col,rough=.5,metal=0.,coat=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Coat Weight"].default_value=coat; return m
def wood(name,a=(.80,.62,.40),b_=(.56,.36,.19),scale=(.16,1.9,1.9),rough=.55,plank=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; tc=N(nt,"ShaderNodeTexCoord"); oi=N(nt,"ShaderNodeObjectInfo"); ad=N(nt,"ShaderNodeVectorMath",operation="ADD"); sc=N(nt,"ShaderNodeVectorMath",operation="SCALE"); cb=N(nt,"ShaderNodeCombineXYZ")
    L(oi.outputs["Random"],cb.inputs[0]); L(oi.outputs["Random"],cb.inputs[1]); L(cb.outputs[0],sc.inputs[0]); sc.inputs["Scale"].default_value=57.; L(tc.outputs["Object"],ad.inputs[0]); L(sc.outputs[0],ad.inputs[1])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale; L(ad.outputs[0],mp.inputs[0]); n=N(nt,"ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.1; n.inputs["Detail"].default_value=8; n.inputs["Roughness"].default_value=.62; n.inputs["Distortion"].default_value=1.1; L(mp.outputs[0],n.inputs["Vector"])
    m2=N(nt,"ShaderNodeMapping"); m2.inputs["Scale"].default_value=(scale[0]*3,scale[1]*9,scale[2]*9); L(ad.outputs[0],m2.inputs[0]); f=N(nt,"ShaderNodeTexNoise"); f.inputs["Scale"].default_value=1.3; f.inputs["Detail"].default_value=5; L(m2.outputs[0],f.inputs["Vector"])
    r=N(nt,"ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(*b_,1); e[1].position=.62; e[1].color=(*a,1); L(n.outputs["Fac"],r.inputs[0]); r2=N(nt,"ShaderNodeMapRange",i1=.35,i2=.6,i3=.72,i4=1.05); L(f.outputs["Fac"],r2.inputs[0])
    mu=N(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); mu.inputs[0].default_value=1.; L(r.outputs[0],mu.inputs[6]); L(r2.outputs[0],mu.inputs[7]); L(mu.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=rough
    bp=N(nt,"ShaderNodeBump",i0=.35); bp.inputs["Distance"].default_value=.03; L(f.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
def table():
    m=wood("table",a=(.68,.36,.135),b_=(.38,.17,.055)); w=6.2
    for k in range(-5,6): box(f"plank{k}",70,w-.12,1.2,m,(0,k*w+1.7,-.6),.07)
def ruler():
    """6 cm wooden ruler: centre at the origin, underside z=0; the scale is a drawn texture"""
    L_,Wd,Th=60*MM,17*MM,1.6*MM; S=60; im=Image.new("RGB",(int(L_*S*4),int(Wd*S*4)),(22,150,160)); a=np.array(im).astype(np.float32); r=np.random.default_rng(1); g=cv2.resize(r.normal(size=(90,8)).astype(np.float32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); a*=(1+.02*g[...,None]); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); px=S*4*MM
    ft=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts/Poppins-Medium.ttf"),int(px*3.4))
    for k in range(1,60):
        l=5.6 if k%10==0 else 4.2 if k%5==0 else 2.8; d.rectangle((k*px-px*.11,0,k*px+px*.11,l*px),fill=(245,250,248))
        if k%10==0: d.text((k*px,l*px+px*.5),str(k//10),font=ft,fill=(245,250,248),anchor="mt")
    im.save("/tmp/bee/ruler.png"); m=pbr("ruler",(1,1,1),.38,0,.4); nt=m.node_tree; tx=N(nt,"ShaderNodeTexImage",image=bpy.data.images.load("/tmp/bee/ruler.png")); tc=N(nt,"ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"],tx.inputs[0]); nt.links.new(tx.outputs[0],nt.nodes["Principled BSDF"].inputs["Base Color"])
    o=box("ruler",L_,Wd,Th,m,(0,0,0),.02); o.data.transform(mathutils.Matrix.Translation((0,0,Th/2))); return o,L_,Wd,Th
def pencil(loc):
    import bmesh; R=3.6*MM; yel=pbr("pencil",(.95,.55,.03),.3,0,.6); met=pbr("ferrule",(.8,.75,.6),.25,1.); pink=pbr("eraser",(.92,.42,.42),.8)
    def cyl(r,l,n,m,y): b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=r,radius2=r,depth=l); bmesh.ops.bevel(b,geom=[e for e in b.edges],offset=.02,segments=2,affect="EDGES"); me=bpy.data.meshes.new("pc"); b.to_mesh(me); o=link("pc",me,m,(loc[0],loc[1]+y,loc[2])); o.rotation_euler=(math.pi/2,0,0); return o
    cyl(R,9,6,yel,4.5-1.3+.0); cyl(R*1.02,.75,32,met,-1.68+.0); cyl(R*.98,.6,32,pink,-2.3); return R
def clip():
    """gem paperclip 33 x 8 mm lying in XY, red coated wire"""
    w=1.15*MM; a=[(-9,3.9),(11.5,3.9),("a",11.5,0,3.9,90,-90),(-12.4,-3.9),("a",-12.4,-.75,3.15,270,90),(8.2,2.4),("a",8.2,-.1,2.5,90,-90),(-6,-2.6)]; P=[]
    for q in a:
        if q[0]=="a": _,cx,cy,r,t0,t1=q; P+=[(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in np.linspace(t0,t1,16)]
        else: P.append(q)
    cu=bpy.data.curves.new("clip","CURVE"); cu.dimensions="3D"; cu.bevel_depth=w/2; cu.bevel_resolution=5; s=cu.splines.new("POLY"); s.points.add(len(P)-1); n=len(P)
    for i,(x,y) in enumerate(P): s.points[i].co=(x*MM,y*MM,(.35*w if i>n*.55 else -.35*w),1)
    s.use_smooth=True; cu.use_fill_caps=True; cu.materials.append(pbr("clip",(.85,.03,.04),.25,0,.8)); o=bpy.data.objects.new("clip",cu); bpy.context.scene.collection.objects.link(o); return o
def daisy(loc,scale=1.,tilt=(0,0),seed=0,col=(.97,.96,.93)):
    """40 mm daisy: petals, domed centre, stem"""
    r=np.random.default_rng(seed); vs=[];fs=[];n=21
    for k in range(n*2-6):
        a=2*math.pi*k/n+r.normal()*.05; ring=k>=n; l=(18-3*ring)*MM*r.uniform(.92,1.06); w=3.1*MM*r.uniform(.9,1.1); b0=len(vs); up=r.uniform(-.05,.28)+.25*ring
        for i in range(9):
            u=i/8; x=4*MM+l*u; hw=w*math.sin(math.pi*min(1,.10+u*.93)**.75)**.7 if u<1 else .02; z=up*l*u-.55*l*u*u*.5
            for j in range(5): q=(j-2)/2; vs.append((x*math.cos(a)-q*hw*math.sin(a),x*math.sin(a)+q*hw*math.cos(a),z+.10*abs(q)*hw+.02*ring))
        for i in range(8):
            for j in range(4): p=b0+i*5+j; fs.append((p,p+5,p+6,p+1))
    me=bpy.data.meshes.new("petals"); me.from_pydata(vs,[],fs); me.shade_smooth(); mp=pbr("petal",col,.55); mp.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=.0; o=link("petals",me,mp)
    # centre: florets on a golden spiral
    c=[];cf=[]; import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=.42*MM); bv=[v.co.copy() for v in b.verts]; bf=[[v.index for v in f.verts] for f in b.faces]; R=6.2*MM
    for i in range(330): th=i*2.39996; q=math.sqrt((i+.5)/330); p=V((R*q*math.cos(th),R*q*math.sin(th),2.6*MM*(1-q*q)+.02)); b0=len(c); c+=[tuple(p+v*(1.15-.35*(1-q))) for v in bv]; cf+=[tuple(b0+x for x in f) for f in bf]
    me=bpy.data.meshes.new("disc"); me.from_pydata(c,[],cf); me.shade_smooth(); d=link("disc",me,pbr("disc",(.98,.62,.03),.6)); d.parent=o
    cu=bpy.data.curves.new("stem","CURVE"); cu.dimensions="3D"; cu.bevel_depth=1.3*MM; s=cu.splines.new("POLY"); s.points.add(6)
    for i in range(7): s.points[i].co=(.5*math.sin(i*.35),.25*math.sin(i*.5),-i*2.6,1)
    cu.materials.append(pbr("stem",(.22,.44,.08),.5)); st=bpy.data.objects.new("stem",cu); bpy.context.scene.collection.objects.link(st); st.parent=o
    o.location=loc; o.scale=(scale,)*3; o.rotation_euler=(tilt[0],tilt[1],r.uniform(0,6)); return o

def pano_sun(fp="/tmp/bee/pano_sun.png",W=4096,H=2048):
    """sunset over a meadow, sun at azimuth 0 (image centre), 9 degrees high"""
    if os.path.exists(fp): return fp
    r=np.random.default_rng(9); el=np.linspace(90,-90,H)[:,None]*np.ones((1,W)); az=np.linspace(-180,180,W)[None]*np.ones((H,1)); d=np.degrees(np.arccos(np.clip(np.sin(np.radians(el))*math.sin(math.radians(9))+np.cos(np.radians(el))*math.cos(math.radians(9))*np.cos(np.radians(az)),-1,1)))[...,None]
    u=np.clip(el/90,0,1)[...,None]; C=lambda *c:np.array(c,np.float32); im=np.where(u<.12,C(1,.66,.30)+(C(.98,.52,.32)-C(1,.66,.30))*(u/.12),np.where(u<.38,C(.98,.52,.32)+(C(.62,.42,.58)-C(.98,.52,.32))*((u-.12)/.26),C(.62,.42,.58)+(C(.20,.24,.50)-C(.62,.42,.58))*np.clip((u-.38)/.62,0,1)))
    im=im*(1-.35*np.exp(-d/22))+C(1,.24,.03)*np.exp(-d/14)*.55; im=im/np.maximum(1,im.max(-1,keepdims=True)); kk=np.exp(-(d/3.4)**2)[...]; im=im*(1-kk)+C(1,.84,.66)*kk
    def noise(sx,sy,o,sd):
        rr=np.random.default_rng(sd); z=np.zeros((H,W),np.float32); a=1.
        for k in range(o): g=rr.normal(size=(int(sy*2**k),int(sx*2**k))).astype(np.float32); g=np.concatenate([g,g[:,:1]],1); z+=a*cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC); a*=.55
        return z
    m=np.clip((noise(6,22,5,3)-.2)/1.2,0,1)*np.clip((el-4)/10,0,1)*np.clip((70-el)/30,0,1); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),8)[...,None]; im=im*(1-.6*m)+.6*m*(C(1,.62,.48)+C(.2,.25,.2)*np.exp(-d/40))
    h=3.2+2.2*noise(14,2,4,5)[0]; h=np.clip(h,.8,9)[None]; tr=cv2.GaussianBlur((el<h).astype(np.float32),(0,0),8)[...,None]; im=im*(1-tr)+tr*(C(.30,.17,.12)+C(.5,.25,.08)*np.exp(-d/18)); g=cv2.GaussianBlur((el<-.5).astype(np.float32),(0,0),10)[...,None]; gn=noise(40,60,4,8)[...,None]; im=im*(1-g)+g*np.clip((C(.38,.30,.09)+C(.55,.33,.06)*np.exp(-d/26))*(1+.07*gn),0,1)
    for k in range(420):
        e=-r.uniform(.3,1)**2*38-.8; R_=int(r.uniform(.6,1.1)*(6+30*min(1,-e/30))); x=int(r.integers(R_+5,W-R_-6)); y=int((90-e)/180*H); q=np.zeros((2*R_+9,2*R_+9),np.float32); cv2.circle(q,(R_+4,R_+4),R_,float(r.uniform(.3,.75)),-1,cv2.LINE_AA); s=im[y-R_-4:y+R_+5,x-R_-4:x+R_+5]; c=[C(1,.72,.45),C(1,.62,.15),C(.95,.42,.38)][r.integers(3)]; s[:]=s*(1-q[...,None])+q[...,None]*c
    im=cv2.GaussianBlur(im.astype(np.float32),(0,0),2.5); cv2.imwrite(fp,(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1]); return fp
def world_sun(rot=0.,strength=.95):
    """rot = world azimuth of the sun in radians"""
    w=bpy.data.worlds.new("sun"); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; L=nt.links.new; bg=nt.nodes["Background"]; tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,-rot); e=N(nt,"ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(pano_sun()); L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],e.inputs[0]); L(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
    bpy.context.scene["expo"]=.80
    s=sun(az=math.degrees(rot),el=9,E=5.5); s.data.color=(1,.62,.30); s.data.angle=.02; return s
