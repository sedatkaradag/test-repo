"""Shot times of the current narration, and which finished plates (made for narration v1) can be used again.
python3 timing.py -> jobs.json: the frames that still have to be rendered, as [shot, t, a, b]"""
import json,math
from pathlib import Path
H=Path(__file__).resolve().parent; FPS=30; ORD="walk sink pads hungry fat heat hump storm nostril lid breath nose thorn mouth pool drink burst oval skin real verse".split()
def cuts(J,gap): T=[a for a,b in J["times"]]; rec=round(J["narr_end"]+gap,3); C={"walk":0}; C.update({k:round(T[i+1]-.12,3) for i,k in enumerate(ORD[1:-1])}); C["verse"]=round(rec-.45,3); return C,rec
L=json.load(open(H/"audio/lines.json")); O=json.load(open(H/"audio/lines_v1.json"))
CUT,REC=cuts(L,1.0); MEAN=round(REC+6.03+.40,3); LOGO=round(MEAN+L["meaning_dur"]+.55,3); END=round(LOGO+2.7,3)
OCUT,OREC=cuts(O,1.15); OEND=round(round(OREC+6.03+.35,3)+O["meaning_dur"]+2.6,3)
REDO=("thorn","mouth","verse"); f0=lambda c:math.ceil(c*FPS-1e-6)
def plan():
    """for every new frame: ('old', index) or ('new', job number)"""
    P,J=[],[]
    for i,n in enumerate(ORD):
        a=f0(CUT[n]); b=f0(CUT[ORD[i+1]]) if i<len(ORD)-1 else f0(LOGO+.6); oa=f0(OCUT[n]); oe=OCUT[ORD[i+1]] if i<len(ORD)-1 else OEND; ob=f0(oe); pre=max(0,(b-a)-(ob-oa)) if n=="nostril" else 0
        for j in range(b-a):
            if n in REDO: P.append(("new",len(J))); J.append([n,round(j/FPS,4),0.,round((b-a)/FPS,4)]); continue
            k=oa+j-pre
            if oa<=k<ob: P.append(("old",k))
            else: P.append(("new",len(J))); J.append([n,round(k/FPS,4),OCUT[n],oe])
    return P,J
if __name__=="__main__":
    P,J=plan(); json.dump(J,open(H/"jobs.json","w")); print("frames",len(P),"to render",len(J),"end",END,"logo",LOGO); from collections import Counter; print(Counter(j[0] for j in J))
