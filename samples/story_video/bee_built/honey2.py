"""Honey for the second version: amber glass, a runny rope, a puddle with ripples, the ceramic teaspoon."""
import bpy,math,numpy as np
from common import N,link
# ---- honey: amber glass whose shadow is amber light
def amber():
    m=bpy.data.materials.new("amber"); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(1.,.80,.10,1); b.inputs["Roughness"].default_value=.02; b.inputs["IOR"].default_value=1.45; b.inputs["Transmission Weight"].default_value=.93; b.inputs["Coat Weight"].default_value=.6; b.inputs["Coat Roughness"].default_value=.01
    b.inputs["Emission Color"].default_value=(1.,.50,.0,1); b.inputs["Emission Strength"].default_value=.08
    lp=N(nt,"ShaderNodeLightPath"); tr=N(nt,"ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(1.,.80,.22,1); mx=N(nt,"ShaderNodeMixShader"); L(lp.outputs["Is Shadow Ray"],mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes["Material Output"].inputs[0])
    va=N(nt,"ShaderNodeVolumeAbsorption"); va.inputs[0].default_value=(1.,.70,.0,1); va.inputs[1].default_value=2.8; L(va.outputs[0],nt.nodes["Material Output"].inputs[1]); return m
def setmesh(o,vs,fs,HM):
    old=o.data; me=bpy.data.meshes.new(o.name); me.from_pydata(vs,[],fs)
    if len(vs):
        import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.shade_smooth()
    me.materials.append(HM); o.data=me; bpy.data.meshes.remove(old)
def spin(prof,n=72,ex=1.):
    a=np.linspace(0,2*np.pi,n,endpoint=False); m=len(prof); vs=[(r*math.cos(x)*ex,r*math.sin(x),z) for r,z in prof for x in a]; return vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
def sweep(P,rad,n=20):
    """closed tube along points P with radii"""
    P=np.array(P,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; u=np.cross(d[0],(0,1,0.01)); u/=np.linalg.norm(u); vs=[];a=np.linspace(0,2*np.pi,n,endpoint=False)
    for p,t,r in zip(P,d,rad): u=u-t*np.dot(u,t); u/=np.linalg.norm(u); w=np.cross(t,u); vs+=[tuple(p+r*(math.cos(x)*u+math.sin(x)*w)) for x in a]
    m=len(P); fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m-1) for j in range(n)]; vs+=[tuple(P[0]),tuple(P[-1])]; fs+=[(m*n,j,(j+1)%n) for j in range(n)]+[(m*n+1,(m-1)*n+(j+1)%n,(m-1)*n+j) for j in range(n)]; return vs,fs
bowl=lambda r:.66-.62*max(0,1-(r/2.05)**2)*max(0,1-(r/1.42)**2)**.8+.05
def puddle(o,HM,a,h,dt=-1.,bump=0.,x0=0.):
    """puddle of radius a lying in the bowl, h above its edge; dt = time since a drop fell in; returns the height of its middle"""
    j=1+(.16*math.exp(-dt*5)*math.sin(dt*26) if dt>0 else 0); ze=bowl(a); pr=[]
    for x in np.linspace(0,1,40):
        z=ze+h*j*max(0,1-x*x)**.55+bump*math.exp(-(x*a/.13)**2)
        if dt>0: z+=.055*math.exp(-dt*4.5)*math.exp(-((x*a-dt*1.5)/.07)**2)-.05*math.exp(-dt*9)*math.exp(-(x*a/.10)**2)
        pr.append((max(1e-4,x*a),z))
    pr+=[(a*.985,ze-.03),(a*.6,.03),(1e-4,.0)]; setmesh(o,*spin(pr,72,1.10),HM); return ze+h
def bead(r=.092,s=1.):
    """falling drop, stretched by s"""
    vs,fs=spin([(max(1e-4,r*math.sin(a_)*(1-.28*(1-math.cos(a_))*.5*(s-1)/.35)),-r*s*math.cos(a_)) for a_ in np.linspace(0,math.pi,18)],28); return vs,fs
def ceramic(sp):
    b=sp.data.materials[0].node_tree.nodes["Principled BSDF"]
    for k,v in (("Metallic",0.),("Roughness",.16),("Base Color",(.78,.73,.64,1)),("Coat Weight",.35)): b.inputs[k].default_value=v
