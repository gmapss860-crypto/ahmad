"""enhance only the source frames v14 did not make yet. enh15.py PART PARTS"""
import sys,os,glob;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../v14'];import sr,cv2,numpy as np
from timeline15 import SEG
OLD=dict(knee='0',drib='44',arms='66',stut='80',walk='100',rm='114',solo='156',hush5='174',cel='186')
part,parts=int(sys.argv[1]),int(sys.argv[2]);q=0;S=lambda x:cv2.resize(x,(160,90),interpolation=3).astype('f4')
for n,(f,lo,hi,crop,z,cy) in SEG.items():
    d='work/v15/src/'+n;os.makedirs(d,exist_ok=True);F,t=sr.load(f,lo,hi);J=[j for j in range(len(F)) if lo-.03<=t[j]<=hi+.03];np.save(f'{d}/t.npy',t[J]);U={}
    if n in OLD:
        s={j:S(F[j]) for j in J};m=[]
        for p in sorted(glob.glob(f'work/v14/src/{OLD[n]}/*.jpg')):
            x=S(cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4));e={j:np.abs(x-y).mean() for j,y in s.items()};b=min(e,key=e.get)
            if e[b]<2.5:U[b]=p;m.append(e[b])
        del s
    need=[j for j in J if j not in U]
    if part==0:print(n,'frames',len(J),'reuse',len(J)-len(need),'new',len(need),flush=True)
    for k,j in enumerate(J):
        o=f'{d}/{k:03d}.jpg'
        if j in U:
            if part==0 and not os.path.exists(o):os.link(U[j],o)
            continue
        q+=1
        if q%parts!=part or os.path.exists(o):continue
        u=sr.fuse(F,j);h0,w0=u.shape[:2];h=h0/z;w=h*4/3;cx=float(np.interp(t[j],*zip(*crop)));x0=int(np.clip(cx*w0-w/2,0,w0-w));y0=int(np.clip(cy*h0-h/2,0,h0-h));x1,y1=min(w0,int(x0+w)+4),min(h0,int(y0+h)+4);x0=max(0,x0-4);y0=max(0,y0-4)
        L=cv2.resize(u,None,fx=2,fy=2,interpolation=4);L[2*y0:2*y1,2*x0:2*x1]=sr.up2(u[y0:y1,x0:x1],.45);cv2.imwrite(o,L,[1,97])
    del F
print('ENH DONE',part,flush=True)
