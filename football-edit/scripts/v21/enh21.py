"""clip enhancement: merge neighbouring real frames, then Real-ESRGAN general x4 (made for real footage, no face model), scaled to 2560x1440. enh20.py PART PARTS"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../v17',H+'/../v14'];import sr,cv2,numpy as np,onnxruntime as o
from timeline21 import SEG,SHOTS
USED={a[6]["seg"] for a in SHOTS if a[2]=="clip"}
part,parts=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);q=o.SessionOptions();q.intra_op_num_threads=1;q.enable_cpu_mem_arena=False;G=o.InferenceSession('work/v17/m/general.onnx',q);n=0
def up(im,k):
    x=np.ascontiguousarray(im[...,::-1].astype('f4').transpose(2,0,1)/255)[None];g=(G.run(None,{'in':x})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255)
    h,w=im.shape[:2];g=cv2.resize(g,(w*2,h*2),interpolation=3);L=cv2.resize(im,(w*2,h*2),interpolation=4).astype('f4')
    L+=(L-cv2.GaussianBlur(L,(0,0),1.4))*(.6 if k>.6 else .15);d=np.clip(g-L,-60,60);y=L+k*d                              # 22 % original stays in: skin keeps its own texture
    y+=(y-cv2.GaussianBlur(y,(0,0),1.1))*(.15 if k>.6 else 0)+(y-cv2.GaussianBlur(y,(0,0),12))*.06;return y.clip(0,255).astype('u1')
if __name__=='__main__':
    for name,(f,lo,hi,crop,z,cy) in sorted(SEG.items()):
        if name not in USED or (len(sys.argv)>3 and name not in sys.argv[3:]):continue
        d='work/v20/src/'+name;v='work/v17/src/'+name;ot=np.load(v+'/t.npy') if os.path.exists(v+'/t.npy') else np.array([-9.]);os.makedirs(d,exist_ok=True);F,t=sr.load(f,lo,hi);J=[j for j in range(len(F)) if lo-.03<=t[j]<=hi+.03]
        if part==0:np.save(d+'/t.npy',t[J])
        for i,j in enumerate(J):
            n+=1;p=f'{d}/{i:03d}.jpg'
            if n%parts!=part or os.path.exists(p):continue
            q=int(np.abs(ot-t[j]).argmin())
            if abs(ot[q]-t[j])<.004:
                if not os.path.exists(p):os.link(f'{v}/{q:03d}.jpg',p)      # frame already done
                continue
            u=sr.fuse(F,j);h0,w0=u.shape[:2];h=h0/z;w=h*4/3;cx=float(np.interp(t[j],*zip(*crop)));x0=int(np.clip(cx*w0-w/2,0,w0-w));y0=int(np.clip(cy*h0-h/2,0,h0-h));x1,y1=min(w0,int(x0+w)+6),min(h0,int(y0+h)+6);x0=max(0,x0-6);y0=max(0,y0-6)
            L=cv2.resize(u,None,fx=2,fy=2,interpolation=4);L[2*y0:2*y1,2*x0:2*x1]=up(u[y0:y1,x0:x1],.34 if name=='down' else .5 if name in('knee','cel') else .78)      # LED boards: softer, or their lines start to stripe
            cv2.imwrite(p+'.tmp.jpg',L,[1,97]);os.replace(p+'.tmp.jpg',p)
        del F
    print('ENH DONE',part,flush=True)
