"""clip enhancement: neighbouring real frames are lined up and merged (removes compression noise, brings back real detail), then x2.
load(file,a,b) -> unique frames, even times ; fuse(F,j) ; up2(im,mix)"""
import cv2,numpy as np
G=lambda f:cv2.cvtColor(f,6)
def load(f,a,b,pad=3):
    c=cv2.VideoCapture('work/u/'+f);fps=c.get(5);i0=max(0,int(a*fps)-pad-4);c.set(1,i0);F=[];L=[]
    for i in range(i0,int(b*fps)+pad+6):
        ok,x=c.read()
        if not ok:break
        F.append(x);L.append(cv2.resize(G(x),(320,180),interpolation=3).astype('f4'))
    d=np.array([np.abs(L[i]-L[i-1]).mean() for i in range(1,len(L))]);th=max(.35*np.percentile(d,80),.15);U=[0]+[i for i in range(1,len(F)) if d[i-1]>th]
    t=np.array([(i0+i)/fps for i in U]);n=len(t);w=9;x=np.arange(n);te=t.copy()
    for i in range(n):                                              # repeated frames sit off beat in time: put the real ones back on an even clock
        q=slice(max(0,i-w),min(n,i+w+1));k=np.polyfit(x[q],t[q],1);te[i]=np.polyval(k,i)
    if f=='c5.mov':                                                 # 50 pictures/s sampled at 30: steps of 40, 40, 20 ms stored as 33, 33, 33
        e=np.array([d[i-1] for i in U[1:]]);h=np.array([20 if e[i]<.78*e[max(0,i-2):i+3].max() else 40 for i in range(len(e))]);q=np.r_[0,np.cumsum(h)]/1000.
        te=te+np.clip((q-np.polyval(np.polyfit(te,q,1),te))/np.polyfit(te,q,1)[0],-.03,.03)
    return [F[i] for i in U],te
D=None
def flow(a,b,q=.5,preset=1):
    global D
    if D is None:D=cv2.DISOpticalFlow_create(preset)
    s=lambda g:cv2.resize(g,None,fx=q,fy=q,interpolation=3) if q<1 else g
    f=D.calc(s(a),s(b),None);h,w=a.shape;return cv2.resize(f,(w,h),interpolation=1)/q
def warp(im,f,k=1.):
    h,w=f.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype('f4');return cv2.remap(im,xx+f[...,0]*k,yy+f[...,1]*k,cv2.INTER_CUBIC,borderMode=1)
def fuse(F,j,r=2,s=9.):
    a=F[j].astype('f4');g=G(F[j]);W=np.ones(g.shape,'f4');S=a.copy()
    for i in range(max(0,j-r),min(len(F),j+r+1)):
        if i==j:continue
        gi=G(F[i])
        if np.abs(cv2.resize(gi,(64,36)).astype('f4')-cv2.resize(g,(64,36)).astype('f4')).mean()>30:continue      # other shot
        b=warp(F[i],flow(g,gi));e=cv2.GaussianBlur(np.abs(b.astype('f4')-a).max(-1),(0,0),1.6);w=np.exp(-(e/s)**2);S+=b*w[...,None];W+=w
    return (S/W[...,None]).clip(0,255).astype('u1')
N=None
def net(im,m='realesr-animevideov3-x2',threads=1):
    global N
    if N is None:
        import ncnn;N=ncnn.Net();N.opt.num_threads=threads;N.load_param(f'work/v8/sr/models/{m}.param');N.load_model(f'work/v8/sr/models/{m}.bin')
    import ncnn
    p=8;p0=24;x=np.pad(im[...,::-1],((p0,p0),(p0,p0),(0,0)),'reflect').astype('f4')/255;e=N.create_extractor();A=np.ascontiguousarray(x.transpose(2,0,1));M=ncnn.Mat(A);e.input('data',M);r,O=e.extract('output');o=np.array(O,copy=True).transpose(1,2,0)
    return (o[2*p0:-2*p0,2*p0:-2*p0,::-1].clip(0,1)*255)
def up2(im,k=.45,threads=1):
    """x2: classic enlargement for skin and texture, network only for clean edges"""
    L=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4).astype('f4');b=cv2.GaussianBlur(L,(0,0),1.5);L=L+(L-b)*.75
    if k:n=net(im,threads=threads);d=n-L;d[~(np.abs(d)<=90)]=0;L=L+d*k      # never let the network change much: keeps the face his own
    return L.clip(0,255).astype('u1')

def main(part,parts):
    """every real frame used by a 720p clip -> work/v14/src/SHOT/NNN.jpg (2560x1440) + times"""
    import os,sys;sys.path.insert(0,'scripts/v14');from timeline14 import SHOTS
    jobs=[]
    for si,s in enumerate(SHOTS):
        if s[2]!='clip' or s[3] in('c1.mov','c4.mov'):continue
        F,t=load(s[3],s[4][0][1],s[4][-1][1]);a,b=s[4][0][1]-.03,s[4][-1][1]+.03;d=f'work/v14/src/{round(s[0]*10)}';os.makedirs(d,exist_ok=True)
        J=[j for j in range(len(F)) if a<=t[j]<=b];np.save(d+'/t.npy',t[J]);o=s[6];zz=min([o.get('z',1)]+[q[1] for q in o.get('steps',[])]+([o['zend'][2]] if 'zend' in o else []))
        for k,j in enumerate(J):jobs.append((d,k,(s[3],s[4][0][1],s[4][-1][1]),j,float(np.interp(t[j],*zip(*s[5]))),zz,o.get('cy',.5)))
        del F
    print('frames',len(jobs),flush=True);cur=None
    for q,(d,k,K,j,cx,z,cy) in enumerate(jobs):
        if q%parts==part and cur!=K:F=None;F,_=load(*K);cur=K
        p=f'{d}/{k:03d}.jpg'
        if q%parts!=part or os.path.exists(p):continue
        u=fuse(F,j);H,W=u.shape[:2];h=H/z;w=h*4/3;x0=int(np.clip(cx*W-w/2,0,W-w));y0=int(np.clip(cy*H-h/2,0,H-h));x1,y1=min(W,int(x0+w)+4),min(H,int(y0+h)+4);x0=max(0,x0-4);y0=max(0,y0-4)
        L=cv2.resize(u,None,fx=2,fy=2,interpolation=4);L[2*y0:2*y1,2*x0:2*x1]=up2(u[y0:y1,x0:x1],.45);cv2.imwrite(p,L,[1,97])
    print('SR DONE',part,flush=True)
if __name__=='__main__':
    import sys;main(int(sys.argv[1]),int(sys.argv[2]))
