"""clips, sharper: neighbouring real frames merged, brought to their true detail size, then enlarged with Real-ESRGAN general x4. Only frames that are used. enh22.py PART PARTS"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../v14'];import sr,cv2,numpy as np,onnxruntime as o
from timeline22 import SEG,SHOTS
part,parts=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);q=o.SessionOptions();q.intra_op_num_threads=1;q.enable_cpu_mem_arena=False;G=o.InferenceSession('work/v17/m/general.onnx',q);n=0
U={}
for a in SHOTS:
    if a[2]=='clip' and a[6]['seg'] in SEG:U.setdefault(a[6]['seg'],[]).append((a[4][0][1]-.05,a[4][-1][1]+.05))
def up(im,k,s=.6):
    b=cv2.resize(im,None,fx=s,fy=s,interpolation=3);g=G.run(None,{'in':np.ascontiguousarray(b[...,::-1].astype('f4').transpose(2,0,1)/255)[None]})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255
    h,w=im.shape[:2];g=cv2.resize(g,(w*2,h*2),interpolation=3);L=cv2.resize(im,(w*2,h*2),interpolation=4).astype('f4');y=L+np.clip(g-L,-70,70)*k
    y+=np.clip(y-cv2.GaussianBlur(y,(0,0),1.6),-14,14)*.3;return y.clip(0,255).astype('u1')
for name,R in sorted(U.items()):
    f,lo,hi,crop,z,cy=SEG[name];d='work/v22/src/'+name;os.makedirs(d,exist_ok=True);F,t=sr.load(f,lo,hi);J=[j for j in range(len(F)) if lo-.03<=t[j]<=hi+.03]
    if part==0:np.save(d+'/t.npy',t[J])
    for i,j in enumerate(J):
        if not any(a<=t[j]<=b for a,b in R):continue
        n+=1;p=f'{d}/{i:03d}.jpg'
        if n%parts!=part or os.path.exists(p):continue
        u=sr.fuse(F,j,r=3);h0,w0=u.shape[:2];h=h0/z;w=h*4/3;cx=float(np.interp(t[j],*zip(*crop)));x0=int(np.clip(cx*w0-w/2,0,w0-w));y0=int(np.clip(cy*h0-h/2,0,h0-h));x1,y1=min(w0,int(x0+w)+6),min(h0,int(y0+h)+6);x0=max(0,x0-6);y0=max(0,y0-6)
        L=cv2.resize(u,None,fx=2,fy=2,interpolation=4);L[2*y0:2*y1,2*x0:2*x1]=up(u[y0:y1,x0:x1],.6 if name in('knee','cel') else .85);cv2.imwrite(p+'.tmp.jpg',L,[1,97]);os.replace(p+'.tmp.jpg',p)
    print(name,len(J),flush=True);del F
print('ENH DONE',part,flush=True)
