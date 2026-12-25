import numpy as np,soundfile as sf,json
from kokoro_onnx import Kokoro
k=Kokoro("/tmp/kk/kokoro-v1.0.onnx","/tmp/kk/voices-v1.0.bin")
L=["You're making an animal that turns flowers into food.","And it's lighter than a paperclip!",
"But its wings are tiny. It can't take off.","So you make them beat two hundred and thirty times a second.",
"That burns sugar fast. So you give it a straw.",
"But if it digests everything, nothing gets home.","So you add a second stomach. A shopping bag.",
"Now it's full, and lost.","So you put a compass in its eyes.",
"But its whole life's work won't fill a teaspoon!","It needs thousands of friends. And it can't talk.","So you teach it to dance. The dance is a map.",
"Now there's nectar everywhere, and nowhere to put it.","So you make wax come out of its belly, and it builds six-sided rooms.",
"But nectar is watery. It'll go bad.","So those same wings become fans, until it's thick and golden.","Honey! It can last for years.",
"Congratulations. You just made a bee.","No. You didn't.","ALLAH did."]
for v,s in(("am_echo",1.0),("am_echo",1.08)):
    t=0;o=[]
    for l in L:
        a,sr=k.create(l.replace("ALLAH","Allah"),voice=v,speed=s,trim=True); o.append(round(t,1)); t+=len(a)/sr+.22
    print(v,s,round(t,1),o)
print(sum(len(l.split()) for l in L),"words")
