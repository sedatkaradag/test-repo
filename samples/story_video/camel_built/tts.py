"""Narration with Kokoro af_heart (owner's choice for this video, sample E). Meaning text comes from content.get."""
import sys,json,numpy as np,soundfile as sf; sys.path.insert(0,"/home/claude/test-repo/scripts")
from kokoro_onnx import Kokoro; from content import get
k=Kokoro("/tmp/kk/kokoro-v1.0.onnx","/tmp/kk/voices-v1.0.bin")
L=["Say you had to build an animal for the desert. Where would you start?",
"First step, and its hooves sink into the sand.","So you swap them for wide, soft pads.",
"Now it can walk, but there's no food for days.","So you pack on thirty-six kilos of fat.",
"Except fat traps heat.","So you take it off the body, and stack it in one place: on top.",
"Then a sandstorm hits.","So you build nostrils that shut tight,","and a third eyelid that wipes the eye clean.",
"But every breath leaks water.","So you fold the inside of the nose, to catch it on the way out.",
"The only plant left is all thorns.","So you give it tough lips, and a mouth lined with hard bumps.",
"Finally, water.","It drinks over a hundred litres in thirteen minutes.",
"That could burst ordinary blood cells.","So you make them oval, and they can swell to more than twice their size.",
"Cover it all in skin, and there it is. A camel.","Except you didn't build it.","ALLAH did.",
get("quran:88:17")["english"]+"?"]
# pauses after each line (s)
P=[.30,.22,.45,.22,.5,.25,.5,.22,.18,.5,.22,.5,.22,.5,.28,.45,.25,.55,.45,.40,.0,0]
D=[]
for i,t in enumerate(L):
    ph=k.tokenizer.phonemize(t.replace("ALLAH","Allah"),"en-us")
    if "ALLAH" in t: ph=ph.replace(ph.split()[0],"ɐlˈɑː"); print(ph)
    a,sr=k.create(ph,voice="af_heart",speed=1.0,is_phonemes=True,trim=True)
    e=np.abs(a)>.012; j=np.where(e)[0]; a=a[max(0,j[0]-int(.03*sr)):j[-1]+int(.09*sr)]; sf.write(f"voice/{i:02d}.wav",a,sr); D.append(len(a)/sr)
t=.12; T=[]
for d,p in zip(D[:-1],P): T.append((round(t,3),round(t+d,3))); t+=d+p
json.dump(dict(lines=L,times=T,meaning_dur=D[-1],narr_end=T[-1][1]),open("voice/lines.json","w"),indent=1,ensure_ascii=False)
buf=np.zeros(int((T[-1][1]+.3)*sr)); 
for i,(a,b) in enumerate(T): w,_=sf.read(f"voice/{i:02d}.wav"); s=int(a*sr); buf[s:s+len(w)]+=w
sf.write("voice/narr.wav",buf,sr); print(T[-1],D[-1]); [print(x,l[:40]) for x,l in zip(T,L)]
