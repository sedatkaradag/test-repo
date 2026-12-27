"""last part, one scene for each verse 100:1-6.  python3 film6.py OUT W H SAMPLES first last   film frame numbers (30 fps), first new frame 1338"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
SHOTS=[(1338,"v1"),(1480,"v2"),(1578,"v3"),(1671,"v4"),(1763,"v5"),(1863,"v6")]
if __name__=="__main__":
    a=sys.argv[1:]; W,H,S=map(int,a[1:4]); FR=[int(x) for x in a[4].split(",")] if "," in a[4] else list(range(int(a[4]),int(a[5])+1)); film.run(a[0],W,H,S,FR,SHOTS)
