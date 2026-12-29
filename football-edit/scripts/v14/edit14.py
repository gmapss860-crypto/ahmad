"""v14 renderer on v13: enhanced clip frames on an even clock, calm collages, soft drop effect. edit14.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline14,sr
sys.modules['timeline13']=timeline14;sys.path.insert(0,H+'/../v13');import edit13
from edit13 import edit10,edit12,cv2,np,mix,back,io,SHOTS,D
E=edit13.ENV.copy();v=0
for i in range(len(E)):v+=(E[i]-v)*(.55 if E[i]>v else .16);E[i]=v                 # breathe with the bass instead of jumping
edit13.ENV=E*.8
def plain(c):
    yy,xx=np.mgrid[0:1080,0:1440].astype('f4');return (np.array(c,'f4')*(1.08-.55*((xx/1440-.5)**2+(yy/1080-.5)**2))[...,None]).clip(0,255).astype('u1')
edit12.bgA=lambda:plain((26,18,172));edit12.bgB=lambda:plain((156,66,20))
edit12.COLA=[('card','n/arena',300,330,410,-3,'l'),('card','rmknee',1140,330,410,3,'r'),('cut','v7/trophy',720,610,960,0,'d')]
edit12.COLB=[('card','eiffel',290,390,540,-3,'l'),('card','n/tricolor',1155,370,410,3,'r'),('cut','v7/france',700,685,880,0,'d')]
class R(edit13.R):
    cut=None
    def srcdir(s):return f'work/v14/src/{round(s.cut*10)}'
    def smooth(s,n,ts,lo,hi):
        """even motion: real frames on their true clock, in between moved from both sides"""
        k=('q',n,round(lo,3))
        if k not in s.seq:
            s.seq.clear();d=s.srcdir()
            if n in('c1.mov','c4.mov'):
                F,t=sr.load(n,lo,hi);s.seq[k]=(lambda j,F=F:F[j],t,{},{})
            else:
                t=np.load(d+'/t.npy');s.seq[k]=(lambda j:cv2.imread(f'{d}/{j:03d}.jpg') if os.path.exists(f'{d}/{j:03d}.jpg') else np.full((1440,2560,3),90,'u1'),t,{},{})
        get,t,I,W=s.seq[k]
        def im(j):
            if j not in I:
                for q in [q for q in I if abs(q-j)>1]:del I[q]
                I[j]=get(j)
            return I[j]
        j=int(np.clip(np.searchsorted(t,ts,'right')-1,0,len(t)-1));s.cap.setdefault(n,[None,0,0,None,0])
        if j>=len(t)-1:return im(j)
        u=float(np.clip((ts-t[j])/(t[j+1]-t[j]),0,1))
        if u<.06:return im(j)
        if u>.94:return im(j+1)
        a,b=im(j),im(j+1);h,w=a.shape[:2]
        if j not in W:
            W.clear();q=640/w;g=[cv2.cvtColor(cv2.resize(x,None,fx=q,fy=q,interpolation=3),6) for x in(a,b)];dd=cv2.DISOpticalFlow_create(1);f=cv2.GaussianBlur(dd.calc(g[0],g[1],None),(0,0),1.2);r=cv2.GaussianBlur(dd.calc(g[1],g[0],None),(0,0),1.2);W[j]=[cv2.resize(x,(w,h),interpolation=1)/q for x in(f,r)]
        f,r=W[j];yy,xx=np.mgrid[0:h,0:w].astype('f4');A=cv2.remap(a,xx-u*f[...,0],yy-u*f[...,1],1,borderMode=1);B=cv2.remap(b,xx-(1-u)*r[...,0],yy-(1-u)*r[...,1],1,borderMode=1)
        df=cv2.GaussianBlur(np.abs(A.astype('f4')-B).max(-1),(0,0),3);k2=np.clip(1-df/22,0,1)[...,None]          # where both sides agree: mix. where not: the nearest real frame, no ghosts
        m=A*(1-u)+B*u;q=A if u<.5 else B;return (m*k2+q*(1-k2)).clip(0,255).astype('u1')
    def zblur(s,im,k):
        """soft zoom blur outwards, sharp in the middle"""
        a=im.astype('f4');N=6
        for i in range(1,N):
            z=1+k*i/N;a+=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        return (a/N).astype('u1')
    def raw(s,T):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);s.cut=sh[0];o=sh[6];d=o.get('drop')
        t0=None if d is None or d is False else d if isinstance(d,float) else sh[0]
        keep=o.pop('drop',None) if isinstance(d,float) else None                                            # the old colour split is not used
        s.nosplit=True
        try:
            if keep is None and d:                                                                          # photo: background colour and outline stay, split goes
                im=s.photo_drop(sh,T)
            elif sh[2] in('colA','colB'):im=s.col(sh,T,edit12.COLA if sh[2]=='colA' else edit12.COLB,edit12.bgA if sh[2]=='colA' else edit12.bgB)
            else:im=super().raw(T)
        finally:
            if keep is not None:o['drop']=keep
        if t0 is not None and 0<=T-t0+1e-6<.32:
            q=(1-(T-t0)/.32)**3;z=1+.055*q
            if q>.04:im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1);im=s.zblur(im,.012*q)
            g=cv2.GaussianBlur(cv2.resize(im,(240,180),interpolation=3),(0,0),9);im=cv2.addWeighted(im,1,cv2.resize(g,(s.W,s.H)),.22*q,0)                     # short warm glow
        return im
    def photo_drop(s,sh,T):return s.still(sh,T)
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
