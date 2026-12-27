"""all times of the horse film in one place (seconds, film clock)"""
import json; from pathlib import Path
_d=json.load(open(Path(__file__).resolve().parent/"audio/words.json")); W=[(w,a,b) for w,(a,b) in zip(_d["words"],_d["times"])]
CAPS="""You're making | an *animal* | that runs on | *four* *toes.* | At *seventy* | kilometers an hour! | But it's as heavy | as *six* *people.* | Those toes | will *break.* | So you wrap | each one | in a giant | *toenail.* | That's a *hoof.* | Now every step | lands like | a *hammer.* | So you put | *springs* | in its legs. |
Now it's *fast.* | But its muscles | are running out | of *air.* | So you hide | a spare tank | of *blood* inside. | It *opens* | when it runs. | Now it's | too *hot.* | You make it | *sweat.* | But the sweat | gets stuck | in its *fur.* | So you mix in | something | like *soap!* |
But something | is coming | from *behind.* | So you move | its *eyes* | to the *sides.* | Now it sees | almost *all* | *around.* | And lying down | to sleep | is *risky.* | So you *lock* | its *knees.* | Now it can | *sleep* | *standing* *up.* |
*Congratulations.* | You just made | a *horse.* | *No.* | You didn't. | *Allah* did."""
# shot starts (frames)
SH=dict(a=0,b=130,c=224,d=313,s=377,e=432,f=521,g=628,h=701,i=833,j=885,k=1005,l=1188,m=1289,n=1338)
T0={k:v/30 for k,v in SH.items()}
BREAK=6.98; REC=46.05; D1=3.29; OFF=[0.,3.291,6.557,9.639,12.722,16.039]; VEND=23.72; LOGO=round(REC+VEND+.12,3); FULL=round(LOGO+1.55,3)
DROP=[.05,.27,.49,.74,.96,1.22]
LABELS=[dict(t="#",sub="KM/H",n=[0,70,2.62,3.35],s=2.62,e=4.30,fs=230)]+[dict(t=str(k+1),sub="PEOPLE" if k else "PERSON",s=T0["b"]+a,e=(T0["b"]+DROP[k+1]) if k<5 else 6.12,x=20,y=300,w=470,fs=230) for k,a in enumerate(DROP)]
LABELS+=[dict(t="1.2",sub="TON$ ON ONE LEG",s=11.64,e=12.56,fs=210),dict(t="#%",sub="AIR",n=[100,3,15.75,17.0],s=15.60,e=17.32,bad=16.45,fs=210),dict(t="+40%",sub="RED BLOOD CELL$",s=19.95,e=20.92,fs=200),dict(t="350°",sub="VIEW",s=32.25,e=33.46,fs=200,y=200)]
# slow push-in on the calmer scenes: start, full, release from, back to normal (or cut), amount, origin y %
ZOOM=[(T0['h'],25.95,25.95,26.45,.20,62),(T0['i'],T0['j'],T0['j'],T0['j'],.17,48),(T0['j'],30.68,30.75,31.40,.13,42),(32.70,T0['k'],T0['k'],T0['k'],.10,60),(T0['k'],35.45,35.95,36.45,.16,40),(37.95,T0['l'],T0['l'],T0['l'],.10,6)]
# scenes of the six verses (film6.py)
V0=[round((REC+o)*30)/30 for o in OFF]; V0[0]=T0['n']
