import soundfile as sf,numpy as np,sys
from scipy.signal import butter,sosfilt
D=sys.argv[1]; f,s=sf.read(D+"/fx_stem.wav"); v,_=sf.read(D+"/voice_stem.wav"); f=f.mean(1);v=v.mean(1); sos=butter(4,[300,4000],"band",fs=s,output="sos"); f=sosfilt(sos,f); v=sosfilt(sos,v); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); st=float(sys.argv[2]); en=float(sys.argv[3]); w=.25; bad=[]
for i in range(int(st/w),int(en/w)):
    a,b=int(i*w*s),int((i+1)*w*s); V,F=db(v[a:b]),db(f[a:b])
    if en-st<=8: print(f"{i*w:5.2f} voice {V:6.1f} fx {F:6.1f} voice-fx {V-F:5.1f}")
    if V>-26: bad.append((round(V-F,1),i*w))
print("worst while speaking:",sorted(bad)[:16]," median",np.median([x for x,_ in bad]))
