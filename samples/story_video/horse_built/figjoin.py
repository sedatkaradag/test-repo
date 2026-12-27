"""joints of the two figures (after figprep.py): warrior without his curved sword -> rider.npz, guard -> guard.npz"""
import numpy as np; W="/tmp/horse/w/"
def sub(d,keep):
    f=d["f"]; ok=keep[f].all(1); uv=d["uv"].reshape(-1,3,2)[ok].reshape(-1,2); f=f[ok]; u=np.unique(f); mp=-np.ones(len(d["v"]),int); mp[u]=np.arange(len(u)); return d["v"][u],mp[f],uv
d=np.load(W+"warrior_raw.npz"); v=d["v"]; keep=~((v[:,0]<-.35)&(v[:,2]<1.128)); a,f,uv=sub(d,keep); c=.045; a=a.copy(); a[:,0]-=c; a[:,1]-=.045
J=dict(hip=(0,0,.93),spine=(0,0,1.07),chest=(0,.005,1.24),neck=(0,.01,1.42),head=(0,-.005,1.66),shL=(.180,.022,1.352),elL=(.430,.020,1.305),wrL=(.655,-.070,1.250),haL=(.755,-.130,1.205),shR=(-.190,.040,1.358),elR=(-.455,.010,1.290),wrR=(-.665,-.100,1.235),haR=(-.775,-.165,1.185),thL=(.092,.0,.89),knL=(.150,.0,.50),anL=(.205,.020,.10),toL=(.235,-.150,.035),thR=(-.092,.0,.89),knR=(-.150,.0,.50),anR=(-.200,.020,.10),toR=(-.230,-.150,.035))
np.savez(W+"rider.npz",v=a,f=f,uv=uv,tex="warrior.jpg",joints=np.array({k:np.array(x,float) for k,x in J.items()},dtype=object)); print("rider",len(a),len(f))
d=np.load(W+"guard_raw.npz"); k=1.10; a=d["v"]*k
J=dict(hip=(0,0,.88),spine=(0,0,1.0),chest=(0,.0,1.12),neck=(0,.01,1.30),head=(0,.0,1.50),**{x+q:(s*p[0],p[1],p[2]) for q,s in(("L",1),("R",-1)) for x,p in dict(sh=(.175,.02,1.255),el=(.43,.015,1.255),wr=(.655,.01,1.257),ha=(.78,.02,1.258),th=(.09,0,.85),kn=(.135,0,.46),an=(.140,.02,.10),to=(.145,-.16,.04)).items()})
np.savez(W+"guard.npz",v=a,f=d["f"],uv=d["uv"],tex="guard.jpg",joints=np.array({q:np.array(x,float)*k for q,x in J.items()},dtype=object)); print("guard",len(a))
