"""parts of equal length from ranges a-b (inclusive).  python3 plan2.py PARTS a-b c-d"""
import sys,json
P=int(sys.argv[1]); R=[tuple(map(int,x.split("-"))) for x in sys.argv[2:]]; T=sum(b-a+1 for a,b in R); o=[]
for a,b in R:
    n=max(1,round(P*(b-a+1)/T)); c=[a+round((b-a+1)*i/n) for i in range(n+1)]; o+=[(c[i],c[i+1]-1) for i in range(n)]
print(json.dumps([dict(k=k,f0=a,f1=b) for k,(a,b) in enumerate(o)]))
