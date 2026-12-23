"""v19 renderer on v14. edit19.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline19
sys.modules['timeline14']=timeline19;sys.path.insert(0,H+'/../v14');import edit14
from edit14 import edit10,edit12,edit13,cv2,np,SHOTS,D
from timeline19 import MAIN,DROPS
E=edit13.envelope('work/v19/song.wav');v=0
for i in range(len(E)):v+=(E[i]-v)*(.6 if E[i]>v else .18);E[i]=v
edit13.ENV=E*.9
edit13.END=[('rmcap',215,215,370,300,28.8),('n/beret',1225,215,370,300,29.2),('v7/trophy',1225,840,370,300,29.4),('n/panther',215,560,370,260,29.4)]
class R(edit14.R):
    def srcdir(s):return 'work/v17/src/'+s.seg
    def photo(s,n):
        if n[:2]!='m/':return super().photo(n)
        if n not in s.ph:
            s.ph[n]=cv2.imread(f'work/v17/ph/{n[2:]}.jpg')
            if n=='m/money':s.ph[n]=(255*(s.ph[n]/255.)**1.15*np.array((.60,.76,.90))).astype('u1')      # white wall becomes warm sand
        return s.ph[n]
    def leak(s,u,k,side):
        """warm light leak like film running out: comes in from one side"""
        yy,xx=np.mgrid[0:90,0:120].astype('f4');x=xx/120 if side else 1-xx/120;y=yy/90
        a=np.exp(-((x+.15+1.1*u)/.55)**2)*(1+.25*np.sin(3.1*y+2.2*u+side));b=np.exp(-((x+.05+1.1*u)/.24)**2)
        L=a[...,None]*np.array((34,84,235),'f4')+b[...,None]*np.array((120,190,225),'f4');return cv2.resize((L*k).clip(0,255),(s.W,s.H),interpolation=1)
    def col(s,sh,T,*a):return super().col((sh[0]-.4,*sh[1:]),T,*a)                  # cards are there, the player lands on the drop
    def raw(s,T):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);s.seg=sh[6].get('seg');im=super().raw(T)
        d=max([x for x in DROPS if x<=T+1e-6],default=None);nx=min([x for x in MAIN if x>T+1e-6],default=99)
        if nx-T<=.3+1e-6 and sh[2]=='clip':                                       # tension before a main drop: the picture turns red like the drop, camera creeps in
            q=1-(nx-T)/.3;q=q*q*(3-2*q);g=cv2.cvtColor(im,6).astype('f4')[...,None]/255;g=(np.array((24,10,72),'f4')*(1-g)+np.array((84,76,255),'f4')*(g*1.15).clip(0,1)).clip(0,255).astype('u1');im=cv2.addWeighted(im,1-.85*q,g,.85*q,0);z=1+.09*q;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        if d is not None and T-d<.34:
            u=(T-d)/.34;big=d in MAIN;q=(1-u)**2
            if u<.5 and big:                                                      # three steps of burn: over exposed, then back to normal
                f=1+.45*(1-u/.5)**2;x=im.astype('f4')*f;im=(255*(1-np.exp(-x/255*1.0))/(1-np.exp(-1.0))*(f-1)/.45*.6+x*(1-(f-1)/.45*.6)).clip(0,255).astype('u1')      # soft shoulder: bright, but the skin keeps its colour
               
            L=s.leak(u,(.72 if big else .5)*q,DROPS.index(d)%2);a=im.astype('f4');im=(255-(255-a)*(255-L)/255).clip(0,255).astype('u1')
            z=1+(.07 if big else .04)*q
            if sh[2] in('photo','slide'):im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        if sh[1]-sh[0]>.3 and sh[0]>0 and T-sh[0]<.2 and sh[0] not in DROPS and not sh[6].get('frame'):      # soft punch: the picture lands on the hit
            z=1+.055*(1-(T-sh[0])/.2)**2;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        fr=sh[6].get('frame')
        if fr and T<fr[1]:                                                        # small rounded screen that opens to full on the beat
            u=(T-fr[0])/(fr[1]-fr[0]);k=.80+.03*u if u<.6 else .82+.18*(1-(1-(u-.6)/.4)**3);w,h=round(s.W*k),round(s.H*k);r=round(70*s.S*(1-k)/.2);m=np.zeros((s.H,s.W),'u1');x,y=(s.W-w)//2,(s.H-h)//2
            if r>1:cv2.rectangle(m,(x+r,y),(x+w-r,y+h),255,-1);cv2.rectangle(m,(x,y+r),(x+w,y+h-r),255,-1);[cv2.circle(m,c,r,255,-1,cv2.LINE_AA) for c in((x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r))]
            else:m[y:y+h,x:x+w]=255
            c=np.full_like(im,9);c[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=3);a=m[...,None].astype('f4')/255;im=(c*a+9*(1-a)).astype('u1')
        return im
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
