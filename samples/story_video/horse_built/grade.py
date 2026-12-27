"""lift the darker scenes before the page is drawn: night K and the stalking cat I. python3 grade.py SRC DST"""
import sys,os,glob,cv2,numpy as np; from cues import SH
S,D=sys.argv[1:3]; os.makedirs(D,exist_ok=True); G=[(SH["i"],SH["j"],.86),(SH["k"],SH["l"],.80)]
for f in sorted(glob.glob(S+"/f_*.jpg")):
    k=int(os.path.basename(f)[2:7]); d=f"{D}/{os.path.basename(f)}"; g=next((g for a,b,g in G if a<=k<b),None)
    if g is None:
        if not(os.path.exists(d) and os.path.samefile(f,d)): os.path.exists(d) and os.remove(d); os.link(f,d)
    else: cv2.imwrite(d,cv2.LUT(cv2.imread(f),(255*(np.arange(256)/255.)**g).round().astype(np.uint8)),[1,97])
