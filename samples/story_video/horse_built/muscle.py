"""The horse without skin: the body mesh made leaner, hair removed, muscles of the horse painted on it as raised strips.
chart: side view (y,z) at rest; legs: (z, angle)."""
import numpy as np; from strips import *; import strips
import bones as B, body
def build():
    U=body.U.copy(); f=body.FF; n0=len(U); A=np.zeros((n0,len(B.NAMES)),np.float32); [np.add.at(A,(np.arange(n0),body.TOP[:,k]),body.WT[:,k]) for k in range(4)]
    g=lambda *keys: A[:,[i for i,k in enumerate(B.NAMES) if any(k.startswith(q) for q in keys)]].sum(1)
    tail=g("tail"); keepv=(tail<.30)&~((U[:,1]>.70)&(U[:,2]>1.50)); fk=keepv[f].all(1); f=f[fk]
    # biggest connected piece only
    from scipy.sparse.csgraph import connected_components
    e=np.r_[f[:,[0,1]],f[:,[1,2]]]; C=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n0,n0)); _,lab=connected_components(C,directed=False); big=np.bincount(lab[f[:,0]]).argmax(); f=f[lab[f[:,0]]==big]; used=np.unique(f); mp=-np.ones(n0,int); mp[used]=np.arange(len(used)); f=mp[f]; E=U[used]; A=A[used]; n=len(E); g=lambda *keys: A[:,[i for i,k in enumerate(B.NAMES) if any(k.startswith(q) for q in keys)]].sum(1)
    e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); ed=np.unique(e,axis=0); L=laplace(ed,n)
    neck=g("neck_01","neck_02","neck1","neck_04","neck2"); head=g("neck_06","head"); low=g("rearHors","rearLeg","rearFoot","rearToe","frontLeg","frontHors","frontFoot","frontToe")
    # hair away: the neck is smoothed a lot, the rest a little, feet and face stay
    k=np.where(low>.5,.12,np.where(head>.6,.18,.6)); nk_=np.clip(neck*1.6,0,1)
    face=(head>.5)&(E[:,1]<-.86)&(E[:,2]<1.92); k=np.where(face,.10,k); hair=np.clip(nk_+(head>.4)*(~face),0,1)
    for i in range(260): kk=k if i<26 else k*hair; E=E+.8*kk[:,None]*(L@E-E)
    N=normals(E,f); shr=np.where(low>.5,.004,np.where(head>.5,.006,.013)); shr=np.where((neck>.5),.020,shr); shr=L@(L@(L@shr)); E=E-N*shr[:,None]; N=normals(E,f)
    # even mesh without folds: voxel remesh, then the weights come from the nearest old point
    import bpy; from scipy.spatial import cKDTree
    me=bpy.data.meshes.new("rm"); me.from_pydata(E.tolist(),[],f.tolist()); import bmesh; bm=bmesh.new(); bm.from_mesh(me); q=[e for e in bm.edges if e.is_boundary]; print("open edges",len(q)); bmesh.ops.holes_fill(bm,edges=q,sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); C_=.005; geom=bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-6,plane_co=(C_,0,0),plane_no=(1,0,0),clear_outer=True); print("half",len(bm.verts)); g0=bm.verts[:]+bm.edges[:]+bm.faces[:]; d=bmesh.ops.duplicate(bm,geom=g0)["geom"]; dv=[x for x in d if isinstance(x,bmesh.types.BMVert)]; df=[x for x in d if isinstance(x,bmesh.types.BMFace)]; [setattr(v.co,"x",2*C_-v.co.x) for v in dv]; bmesh.ops.reverse_faces(bm,faces=df); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if abs(v.co.x-C_)<2e-5],dist=1e-5); q=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=q,sides=0); print("left",sum(e.is_boundary for e in bm.edges),"nonmanifold",sum(not e.is_manifold for e in bm.edges)); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("rm",me); bpy.context.scene.collection.objects.link(o); md=o.modifiers.new("r","REMESH"); md.mode="VOXEL"; md.voxel_size=.0056; md.use_smooth_shade=True; md.adaptivity=0; dg=bpy.context.evaluated_depsgraph_get(); m2=o.evaluated_get(dg).to_mesh(); m2.calc_loop_triangles(); V=np.empty(len(m2.vertices)*3); m2.vertices.foreach_get("co",V); V=V.reshape(-1,3); T3=np.empty(len(m2.loop_triangles)*3,int); m2.loop_triangles.foreach_get("vertices",T3); f2=T3.reshape(-1,3); bpy.data.objects.remove(o)
    e=np.r_[f2[:,[0,1]],f2[:,[1,2]]]; _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),directed=False); big=np.bincount(lab).argmax(); f2=f2[lab[f2[:,0]]==big]; used=np.unique(f2); mp=-np.ones(len(V),int); mp[used]=np.arange(len(used)); f2=mp[f2]; V=V[used]; n=len(V); d,i=cKDTree(E).query(V,4); w=1/(d+.004); w/=w.sum(1,keepdims=True); A=(A[i]*w[:,:,None]).sum(1); f=f2; E=V; e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); L=laplace(np.unique(e,axis=0),n)
    g=lambda *keys: A[:,[i for i,k in enumerate(B.NAMES) if any(k.startswith(q) for q in keys)]].sum(1); neck=g("neck_01","neck_02","neck1","neck_04","neck2"); head=g("neck_06","head"); low=g("rearHors","rearLeg","rearFoot","rearToe","frontLeg","frontHors","frontFoot","frontToe"); face=(head>.5)&(E[:,1]<-.86)
    q=np.clip(neck*2-.5,0,1)*np.clip(1-head*2,0,1)*(E[:,2]>1.42); q=L@(L@(L@q))
    for i in range(260): E=E+.7*q[:,None]*(L@E-E)
    q=((head>.4)&(E[:,2]>1.80)&(E[:,2]<1.985)&(np.abs(E[:,0]-.005)<.062)&(E[:,1]>-1.02)).astype(float); q=L@(L@(L@q))
    for i in range(90): E=E+.6*q[:,None]*(L@E-E)
    for i in range(8): E=E+.5*(L@E-E)*np.where(face|(low>.5),.5,1.)[:,None]
    return E,f,L,A,used,dict(neck=neck,head=head,low=low,face=face)
def paint(E,f,L,A,m_):
    n=len(E); g=lambda *keys: A[:,[i for i,k in enumerate(B.NAMES) if any(k.startswith(q) for q in keys)]].sum(1)
    neck,head,low=m_["neck"],m_["head"],m_["low"]; N=normals(E,f); F=Field(n); P=np.c_[E[:,1],E[:,2]]; up=g("frontUpr","clavicle","frontLwr"); rear=g("rear"); nb=(low<.6)&(head<.6); allv=np.ones(n,bool)
    S=lambda path,w,h,pri=0,ty="muscle",mask=None,**kw: strip(F,P,nb if mask is None else mask,path,w,h,pri,ty,**kw)
    # ---- neck, top line (t=0 withers .. 1 poll) and throat line
    top=cat([(-.20,1.50),(-.29,1.60),(-.40,1.745),(-.52,1.88),(-.66,1.965),(-.79,1.985)],60); bot=cat([(-.665,1.16),(-.70,1.28),(-.705,1.42),(-.715,1.54),(-.75,1.635),(-.82,1.69)],60); m=min(len(top),len(bot)); top,bot=top[:m],bot[:m]
    def nk(q0,q1=None,a=0,b=1): q1=q0 if q1 is None else q1; i0,i1=int(a*(m-1)),int(b*(m-1)); q=np.linspace(q0,q1,m)[:,None]; return (top+(bot-top)*q)[i0:i1+1:4]
    nm=(low<.3)&(head<.85)&(P[:,1]>1.05)&(P[:,0]<-.12)
    S(nk(.05),[.03,.030,.026],.008,.004,"tendon",nm,taper=.02); S(nk(.20,.22),[.045,.050,.040],.013,0,"muscle",nm); S(nk(.40,.42,.10),[.05,.058,.048],.015,.001,"muscle",nm); S(nk(.60,.58,.20),[.030,.045,.040],.013,.001,"muscle",nm)
    S([(-.555,1.16),(-.60,1.30),(-.635,1.45),(-.68,1.60),(-.76,1.76),(-.80,1.83)],[.045,.052,.050,.044,.036,.02],.019,.006,"muscle",nm); S([(-.675,1.17),(-.695,1.32),(-.700,1.46),(-.725,1.58),(-.80,1.70)],[.022,.030,.028,.024,.016],.015,.007,"muscle",nm)
    # ---- shoulder
    S([(-.42,1.72),(-.34,1.60),(-.29,1.50),(-.31,1.44)],[.03,.045,.045,.018],.010,.010); S([(-.05,1.45),(-.16,1.475),(-.27,1.46),(-.31,1.43)],[.025,.04,.035,.016],.010,.010)
    S([(-.27,1.49),(-.38,1.40),(-.50,1.28),(-.585,1.19)],[.022,.040,.044,.022],.019,.010); S([(-.20,1.46),(-.31,1.35),(-.42,1.24),(-.52,1.155)],[.024,.050,.046,.022],.019,.010); S([(-.235,1.475),(-.35,1.37),(-.47,1.255),(-.56,1.165)],.0085,.012,.024,"bone",taper=.08); S([(-.555,1.185),(-.60,1.145)],.036,.017,.020,"bone",taper=.5)
    S([(-.26,1.37),(-.36,1.25),(-.455,1.13),(-.50,1.06)],[.018,.034,.034,.016],.015,.017); S([(-.17,1.40),(-.205,1.24),(-.285,1.08),(-.37,.955)],[.026,.062,.066,.026],.024,.013); S([(-.455,1.14),(-.425,1.05),(-.395,.955)],[.022,.042,.022],.019,.020); S([(-.52,1.10),(-.515,1.00),(-.50,.92)],[.018,.030,.016],.015,.017)
    S([(-.645,1.12),(-.60,1.02),(-.53,.93)],[.034,.046,.022],.017,.009); S([(-.60,1.10),(-.555,.99),(-.52,.90)],[.018,.030,.014],.014,.013); S([(-.375,.955),(-.37,.905)],.026,.016,.020,"bone",taper=.5); S([(-.20,.93),(-.32,.90),(-.45,.905)],[.02,.04,.03],.013,.008)
    # ---- back, ribs, belly
    ys=[-.20,-.05,.10,.30,.50,.66]; tz=[1.475,1.435,1.425,1.435,1.455,1.425]
    for y in np.linspace(-.18,.40,17): z=np.interp(y,ys,tz); S([(y,z+.02),(y+.018,z-.035)],.0105,.010,.006,"bone",taper=.12)
    S([(-.16,1.41),(.06,1.375),(.26,1.38),(.42,1.40)],[.03,.040,.042,.03],.015,.002)
    for i in range(12):
        a=i/11; y=-.17+.54*a; zb=.925+.21*a**1.6; dy=.045+.045*a; p=[(y,1.355-.01*a),(y+dy*.8,1.25),(y+dy,1.13+.02*a),(y+dy*.6,zb)]; S(p,.0125,.013,.007,"bone",nb&(up<.5),taper=.05); S([(q[0]+.024,q[1]) for q in p],.017,.006,-.002,"muscle",nb&(up<.5),taper=.05)
    for i,(a,b) in enumerate([((.10,1.08),(-.17,1.17)),((.05,1.02),(-.18,1.10)),((-.02,.97),(-.20,1.03))]): S([a,b],[.014,.030],.012,.012)
    S([(.30,1.40),(.06,1.30),(-.12,1.17),(-.24,1.06)],[.020,.046,.044,.022],.013,.010); S([(.14,1.41),(-.02,1.33),(-.14,1.24),(-.22,1.14)],[.02,.040,.036,.02],.012,.011)
    for i in range(8): a=i/7; S([(.00+.40*a,.985+.12*a**1.5),(.06+.37*a,.93+.09*a),(.12+.32*a,.885+.08*a)],[.024,.034,.026],.010,.001)
    S([(-.15,.875),(.08,.862),(.28,.905),(.42,.98)],[.026,.030,.030,.02],.010,0,"tendon"); [S([(.44,1.36-.09*a),(.415-.01*a,1.22-.08*a),(.37+.02*a,1.10-.08*a)],[.020,.034,.024],.011,.002) for a in(0,.5,1.)]
    # ---- hindquarters
    S([(.405,1.40),(.46,1.355)],.030,.018,.018,"bone",taper=.5); S([(.30,1.425),(.44,1.42),(.58,1.36),(.66,1.27)],[.03,.058,.062,.024],.022,.010); S([(.55,1.44),(.655,1.375),(.695,1.28)],[.022,.036,.02],.014,.012)
    S([(.70,1.36),(.69,1.22),(.615,1.06),(.505,.92)],[.026,.062,.070,.032],.026,.012); S([(.755,1.33),(.765,1.18),(.725,1.02),(.655,.86)],[.022,.044,.044,.018],.022,.013); S([(.735,1.20),(.71,1.06),(.66,.94)],[.014,.030,.016],.014,.010)
    S([(.43,1.35),(.445,1.22),(.455,1.09),(.455,.98)],[.020,.038,.032,.014],.017,.012); S([(.58,1.25),(.555,1.13),(.51,1.02),(.47,.93)],[.018,.052,.052,.022],.022,.009); S([(.415,1.24),(.405,1.12),(.415,1.0)],[.018,.034,.018],.016,.010); S([(.435,.955),(.445,.885)],[.024,.030],.022,.022,"bone",mask=allv&(rear>.3),taper=.5); S([(.765,1.28),(.785,1.21)],.022,.014,.016,"bone",taper=.5)
    # ---- legs, chart (z, angle): side 0, front 90, inside 180, back -90
    left=E[:,0]>0
    for leg,wv,zmax in(("r",g("rear"),.90),("f",g("front"),.92)):
        for sd in(-1,1):
            v=(wv>.35)&((E[:,0]>0)==(sd>0))&(E[:,2]<zmax); I=np.where(v)[0]; e=E[I]
            if len(I)<200: continue
            zb=np.linspace(0,zmax,48); cx,cy,rr=[],[],[]
            for q in zb: s_=e[np.abs(e[:,2]-min(q,e[:,2].max()-.02))<.025]; c=(s_[:,:2].min(0)+s_[:,:2].max(0))/2; cx.append(c[0]); cy.append(c[1]); rr.append(np.hypot(*(s_[:,:2]-c).T).mean())
            sm=lambda a:np.convolve(np.pad(a,2,mode="edge"),np.ones(5)/5,"valid"); cx,cy,rr=map(sm,(cx,cy,rr)); Xx=e[:,0]-np.interp(e[:,2],zb,cx); Y=e[:,1]-np.interp(e[:,2],zb,cy); R_=np.interp(e[:,2],zb,rr); th=np.degrees(np.arctan2(-Y,sd*Xx))
            def G(pts,w,h,pri=0,ty="muscle",taper=.14):
                p=np.array(pts,float); o=np.argsort(p[:,0]); zz,aa=p[o,0],p[o,1]; w=np.atleast_1d(np.asarray(w,float)); ww=np.interp(e[:,2],np.linspace(zz[0],zz[-1],len(w)),w[::-1]) if len(w)>1 else w[0]; a=np.interp(e[:,2],zz,aa); d=np.radians((th-a+180)%360-180)*R_; mm=d/ww; u=(zz[-1]-e[:,2])/(zz[-1]-zz[0]); ok=(np.abs(mm)<1)&(u>0)&(u<1); en=np.clip(np.minimum(u,1-u)/taper,0,1)**.5 if taper>0 else np.ones(len(e)); F.put(I[ok],u[ok],mm[ok],(h*np.sqrt(np.clip(1-mm**2,0,1))*en)[ok],pri,T[ty],zz[-1]-zz[0])
            if leg=="f":
                for a,w,h in((78,.030,.016),(35,.023,.013),(-5,.022,.014),(-45,.024,.015),(-90,.026,.015),(-135,.024,.014),(170,.018,.010)): G([(.93,a),(.78,a),(.56,a*.95)],[w*.8,w,w*.42],h,.002)
                G([(.90,130),(.55,130)],.015,.010,.004,"bone",.03); [G([(.64,a*.96),(.50,a*.95)],[.006,.009],.007,.004,"tendon",.03) for a in(75,35,-45,-90,-135)]
                [G([(zc+.026,a),(zc-.026,a)],.021,.010,.006,"bone",.45) for zc in(.535,.495,.46) for a in(90,30,-30,150,-90)]; za=.47
            else:
                for a,w,h in((80,.027,.015),(40,.024,.015),(0,.024,.014),(-125,.026,.016),(170,.022,.011)): G([(.90,a),(.77,a),(.62,a*.97)],[w*.9,w,w*.4],h,.002)
                G([(.93,-50),(.80,-55),(.68,-80)],[.022,.034,.010],.019,.004); G([(.93,-110),(.80,-105),(.68,-92)],[.022,.030,.010],.017,.003); G([(.86,125),(.57,125)],.016,.011,.004,"bone",.03); G([(.74,-86),(.58,-90)],[.009,.012],.014,.010,"tendon",.03); G([(.66,-90),(.55,-90)],.024,.018,.007,"bone",.4)
                [G([(zc+.028,a),(zc-.028,a)],.021,.010,.006,"bone",.45) for zc in(.575,.525) for a in(90,30,-30,150,-140)]; za=.50
            for a in(60,120): G([(za,a),(.20,a)],.021,.010,.004,"bone",.04)
            G([(za+.04,90),(.10,90)],.0080,.009,.010,"tendon",.02); G([(za+.02,20),(.13,45)],.0065,.007,.009,"tendon",.02); G([(za+.04,-90),(.19,-90)],[.013,.017],.015,.007,"tendon",.03); G([(za-.02,-35),(.20,-20)],.008,.009,.006,"tendon",.03); G([(za-.02,-145),(.20,-160)],.008,.009,.006,"tendon",.03)
            [G([(.225,a),(.150,a)],.024,.011,.005,"bone",.45) for a in(90,20,-90,160,-20,-160)]; [G([(.150,a),(.095,a)],.022,.009,.005,"tendon",.2) for a in(90,30,-90,150,-30,-150)]
    # ---- head
    hd=(head>.4); H=lambda *a,**k: S(*a,mask=hd,**k)
    H([(-.80,1.965),(-.90,1.925),(-.97,1.865)],.030,.009,.004,"bone",taper=.2); H([(-.97,1.87),(-1.06,1.765),(-1.15,1.665)],[.026,.022,.014],.009,.004,"bone",taper=.12); H([(-.86,1.80),(-.93,1.775),(-1.00,1.715),(-1.05,1.66)],[.010,.011,.012,.010],.012,.014,"bone",taper=.08)
    H([(-.80,1.93),(-.85,1.885),(-.87,1.835)],[.026,.028,.016],.012,.006); H([(-.80,1.80),(-.855,1.72),(-.93,1.665)],[.030,.050,.030],.016,.010); H([(-.90,1.765),(-.93,1.71),(-.95,1.67)],[.024,.034,.02],.014,.009); H([(-.84,1.665),(-.95,1.605),(-1.04,1.565),(-1.11,1.545)],[.014,.013,.012,.010],.010,.007,"bone",taper=.06)
    H([(-.98,1.77),(-1.05,1.69),(-1.12,1.62)],[.012,.014,.008],.010,.008); H([(-.97,1.70),(-1.04,1.635),(-1.10,1.585)],[.014,.018,.012],.009,.005); H([(-1.09,1.66),(-1.14,1.61),(-1.165,1.565)],[.018,.022,.018],.009,.005,"cart"); H([(-1.05,1.59),(-1.10,1.565),(-1.14,1.55)],[.016,.018,.014],.009,.006)
    an=np.linspace(0,2*np.pi,15); H([(-.925+.034*np.cos(a),1.838+.028*np.sin(a)) for a in an],.0085,.009,.016,"muscle",taper=0)
    ear=(P[:,1]>1.955)&(np.abs(E[:,0]-.005)>.028)&(head>.4)&(P[:,0]<-.80)
    hg=np.where(F.h>-.5,F.h,0); gap=np.clip((F.h-np.maximum(F.h2,0))/.006,0,1); hs=.6*hg+.4*(L@hg); hoof=(E[:,2]<.092)&(low>.5); hs=np.where(hoof,0,hs); hs=.7*hs+.3*(L@hs); E2=E+N*hs[:,None]; ty=np.where(F.id>0,F.t,4); ty=np.where(ear,3,ty); return dict(E=E2,id=F.id,u=F.u,m=F.m,gap=gap,t=ty,end=F.e,hoof=hoof)
def get():
    """cached: vertices, faces, weights (4), attributes"""
    import os,ecmat; fp=B.W+"muscle.npz"
    if not os.path.exists(fp):
        E,f,L,A,used,m=build(); d=paint(E,f,L,A,m); C,fi,ro=ecmat.colors(d); C=(.35*C+.65*(L@C)); C[d["hoof"]]=(.055,.040,.032); fi[d["hoof"]]=0; ro[d["hoof"]]=.35; fr=d["t"]==4; V_=d["E"]; u=np.where(fr,V_[:,2]*.8+V_[:,1]*.5,d["u"]); mm=np.where(fr,(V_[:,1]-V_[:,2]*.6)*14,d["m"]); T4=np.argsort(-A,1)[:,:4]; W4=np.take_along_axis(A,T4,1); W4/=W4.sum(1,keepdims=True)
        np.savez_compressed(fp,v=V_.astype(np.float32),f=f.astype(np.int32),top=T4.astype(np.int16),w=W4.astype(np.float32),ecol=C.astype(np.float32),efib=fi,erough=ro,eu=(u*20).astype(np.float32),em=mm.astype(np.float32),eid=(d["id"]*3.7).astype(np.float32))
    return np.load(fp)
