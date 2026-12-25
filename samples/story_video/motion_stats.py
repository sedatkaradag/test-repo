import subprocess,numpy as np,sys
p=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vf','scale=36:64','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,64,36,3).astype(int)
F=np.r_[0,np.abs(np.diff(a,axis=0)).mean((1,2,3))]
c=[]
for i in range(3,len(F)-3):
    w=sorted([*F[i-3:i],*F[i+1:i+4]]);md=(w[2]+w[3])/2+.5
    if F[i]>9 and F[i]/md>4 and F[i]>=max(F[i-1],F[i+1]):c.append(i)
print('cuts',len(c),[round(i/30,2) for i in c])
m=np.ones(len(F),bool);m[c]=0
print('motion mean',F[m].mean().round(2),'median',np.median(F[m]).round(2),'first3s',F[:90][m[:90]].mean().round(2),'share still(<0.6)',(F[m]<.6).mean().round(2))
print('per5s',[F[i:i+150][m[i:i+150]].mean().round(1) for i in range(0,len(F),150)])
mx=a.max(3);mn=a.min(3);print('bright',a.mean().round(1),'sat',((mx-mn)/np.maximum(mx,1)).mean().round(3),'contrast',a.mean(3).std((1,2)).mean().round(1))
