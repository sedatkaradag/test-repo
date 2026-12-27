"""full-quality single pictures.  python3 stills.py OUT W H SAMPLES first last   (numbers from LIST)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
LIST=[("shot_a",82),("shot_cover",8),("shot_f",98)]
a=sys.argv[1:]; W,H,S=map(int,a[1:4])
for k in range(int(a[4]),int(a[5])+1): m,f=LIST[k]; film.run(a[0]+f"/x{k}",W,H,S,[f],[(0,m)]); os.rename(f"{a[0]}/x{k}/f_{f:05d}.jpg",f"{a[0]}/f_{k:05d}.jpg"); os.rmdir(a[0]+f"/x{k}")
