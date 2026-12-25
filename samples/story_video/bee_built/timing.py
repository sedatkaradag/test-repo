"""voice takes + ASR words -> audio/lines.json: start, end and word times of every line; audio/narr.flac"""
import json,re,difflib,numpy as np,soundfile as sf,glob,os,subprocess
L=["You're making an *animal* that turns *flowers* into *food.*","And it's *lighter* than a *paperclip!*",
"But its *wings* are *tiny.* It can't take off.","So you make them beat *230* *times* a second.",
"That burns *sugar* fast. So you give it a *straw.*",
"But if it digests *everything,* *nothing* gets home.","So you add a *second* *stomach.* A *shopping* *bag.*",
"Now it's full, and *lost.*","So you put a *compass* in its eyes.",
"But its whole life's work won't fill a *teaspoon!*","It needs *thousands* of friends. And it can't *talk.*","So you teach it to *dance.* The dance is a *map.*",
"Now there's *nectar* everywhere, and *nowhere* to put it.","So you make *wax* come out of its belly, and it builds *six-sided* rooms.",
"But nectar is *watery.* It'll go *bad.*","So those same wings become *fans,* until it's *thick* and *golden.*","*Honey!* It can last for *years.*",
"*Congratulations.* You just made a *bee.*","*No.* You didn't.","*Allah* did."]
TAKE={17:1,19:1}; GAP={0:.12,1:.14,2:.12,3:.20,4:.18,5:.10,6:.20,7:.10,8:.18,9:.14,10:.12,11:.18,12:.10,13:.18,14:.10,15:.18,16:.28,17:.34,18:.30,19:.5}
dirs={0:"/tmp/bee/v0/bee_e7_s1",1:"/tmp/bee/v1/bee_e7_s2"}; norm=lambda w:re.sub(r"[^a-z0-9]","",w.lower())
out=[];t=.10;SR=24000;buf=np.zeros(SR*70)
for i,tx in enumerate(L):
    k=TAKE.get(i,0); T=json.load(open(f"/tmp/bee/v{k}.json")); W=json.load(open(f"/tmp/bee/asr{k}.json")); W=[w for s in (W if isinstance(W,list) else W["segments"]) for w in s["words"]]
    a,sr=sf.read(f"{dirs[k]}/{i:02d}.wav"); j=np.flatnonzero(np.abs(a)>.012); a=a[max(0,j[0]-int(.03*sr)):j[-1]+int(.09*sr)]; d=len(a)/sr; t0,t1=T[i]
    ws=tx.split(); hw=[w for w in W if t0-.45<=(w["s"]+w["e"])/2<=t1+.1]; times=[None]*len(ws)
    sm=difflib.SequenceMatcher(None,[norm(w) for w in ws],[norm(w["w"]) for w in hw],autojunk=False)
    for x,y,n in sm.get_matching_blocks():
        for q in range(n): times[x+q]=(max(0,hw[y+q]["s"]-t0),min(d,hw[y+q]["e"]-t0))
    # fill words the recogniser wrote differently, by letters
    q=0
    while q<len(ws):
        if times[q] is None:
            r=q
            while r<len(ws) and times[r] is None: r+=1
            a0=times[q-1][1] if q else 0; b0=times[r][0] if r<len(ws) else d; c=np.array([len(w)+1 for w in ws[q:r]],float); e=a0+np.r_[0,np.cumsum(c)/c.sum()]*max(.05,b0-a0)
            for m in range(q,r): times[m]=(e[m-q],e[m-q+1])
            q=r
        else: q+=1
    buf[int(t*SR):int(t*SR)+len(a)]+=a; out.append(dict(i=i,text=tx,start=round(t,3),end=round(t+d,3),words=[(w,round(t+x,3),round(t+y,3)) for w,(x,y) in zip(ws,times)])); t+=d+GAP[i]
end=t; REC=round(end,3); AY=14.33; json.dump(dict(lines=out,rec=REC,rec_end=round(REC+AY,3),end=round(REC+AY+2.0,3)),open("audio/lines.json","w"),indent=0,ensure_ascii=False); sf.write("audio/narr.flac",buf[:int((end+.3)*SR)],SR)
for l in out: print(l["i"],l["start"],l["end"]," ".join(f"{w}@{a:.1f}" for w,a,b in l["words"]))
print("rec",REC,"end",REC+AY+2.0,"frames",round((REC+AY+2)*30))
