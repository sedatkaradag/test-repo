"""balanced job matrix: parts of about equal render time.  python3 plan_bee.py PARTS"""
import json,sys,re,os
C=dict(A=4.5,B=5,C=5.8,D=9.6,F=8,G=4.3,H=4.1,I=6,J=5,K=6.5,LA=5.2,LB=8,M=8,N=10,O=6.3,P=5,Q=6.5,R1=9,R2=8,R3=9,R4=9)
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"film.py")).read(); exec(s[s.index("SH="):s.index("if __name__")]); c=[C[n] for n,a,b in SH for f in range(a,b)]; P=int(sys.argv[1]); T=sum(c)/P; o=[];a=0;acc=0;k=0
for f,x in enumerate(c):
    acc+=x
    if acc>=T*(k+1)-1e-6 or f==len(c)-1: o.append({"k":k,"f0":a,"f1":f}); a=f+1; k+=1
print(json.dumps(o))
