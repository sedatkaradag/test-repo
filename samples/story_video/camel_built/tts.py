"""Narration with Kokoro af_heart (owner's choice for this video, sample E). Meaning text comes from content.get."""
import sys,json,numpy as np,soundfile as sf; sys.path.insert(0,"/home/claude/test-repo/scripts")
from kokoro_onnx import Kokoro; from content import get
k=Kokoro("/tmp/kk/kokoro-v1.0.onnx","/tmp/kk/voices-v1.0.bin")
L=["Say your job is to make an animal for the desert.",
"It takes one step, and its feet sink into the sand.","So you make them big and soft, like snowshoes.",
"Now it walks fine, but there's no food for days.","So you pack it a lunch: thirty-six kilos of fat.",
"But fat is like a thick coat. It's way too hot.","So you take it off the body, and pile it all up on the back.",
"Then a big wind comes.","Sand flies in, so you make a nose that shuts like a door.","And an extra eyelid that cleans the eye, like a car wiper.",
"But with every breath, it loses water.","So you fill the nose with tiny folds that catch the water on its way out.",
"Now it's hungry again, and all it finds is thorns.","So you make the lips tough, and line the mouth with little spikes, so the thorns don't hurt.",
"At last, it finds water.","It drinks over a hundred litres in thirteen minutes. That's three hundred cans of soda.",
"Normal blood cells would pop like balloons.","So you make them oval, and now they can stretch to double their size.",
"Put the skin on, and look. It's a camel.","But you didn't make it.","ALLAH did.",
get("quran:88:17")["english"]+"?"]
# pauses after each line (s)
P=[.20,.16,.32,.16,.36,.18,.36,.16,.16,.36,.16,.36,.16,.36,.18,.32,.18,.36,.40,.40,.0,0]
D=[]
for i,t in enumerate(L):
    ph=k.tokenizer.phonemize(t.replace("ALLAH","Allah"),"en-us")
    if "ALLAH" in t: ph=ph.replace(ph.split()[0],"ɐlˈɑː"); print(ph)
    a,sr=k.create(ph,voice="af_heart",speed=.80 if i==len(L)-1 else 1.08,is_phonemes=True,trim=True)
    e=np.abs(a)>.012; j=np.where(e)[0]; a=a[max(0,j[0]-int(.03*sr)):j[-1]+int(.09*sr)]; sf.write(f"voice/{i:02d}.wav",a,sr); D.append(len(a)/sr)
t=.12; T=[]
for d,p in zip(D[:-1],P): T.append((round(t,3),round(t+d,3))); t+=d+p
json.dump(dict(lines=L,times=T,meaning_dur=D[-1],narr_end=T[-1][1]),open("voice/lines.json","w"),indent=1,ensure_ascii=False)
buf=np.zeros(int((T[-1][1]+.3)*sr)); 
for i,(a,b) in enumerate(T): w,_=sf.read(f"voice/{i:02d}.wav"); s=int(a*sr); buf[s:s+len(w)]+=w
sf.write("voice/narr.wav",buf,sr); print(T[-1],D[-1]); [print(x,l[:40]) for x,l in zip(T,L)]
