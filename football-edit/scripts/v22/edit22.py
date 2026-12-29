"""v22 renderer on v14. edit22.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline22
sys.modules['timeline14']=timeline22;sys.path.insert(0,H+'/../v14');import edit14
from edit14 import edit10,edit12,edit13,cv2,np,SHOTS,D
from timeline22 import MAIN,DROPS,KICKS
E=edit13.envelope('work/v22/song.wav');v=0
for i in range(len(E)):v+=(E[i]-v)*(.6 if E[i]>v else .18);E[i]=v
edit13.ENV=E*.9
edit13.END=[('rmcap',215,215,370,300,28.8),('n/beret',1225,215,370,300,29.2),('v7/trophy',1225,840,370,300,29.4),('n/panther',215,560,370,260,29.4)]
_p=edit12.path
edit12.path=lambda n:q if os.path.exists(q:='work/v20/ph/'+n.replace('/','_')+'.jpg') else _p(n)      # enlarged version of every small picture
W0,H0=1440,1080
def tf(x,a,b):return float(np.clip((x-a)/(b-a),0,1))
def out(x,p=3):return 1-(1-min(1,max(0,x)))**p
class R(edit14.R):
    def mask(s,n):
        m=super().mask(n);h,w=s.photo(n).shape[:2]
        if m.shape!=(h,w):m=s.ph['m:'+n]=cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=2),(0,0),1.6)
        return m
    def still(s,sh,T):
        f=sh[6].get('fx');return getattr(s,'fx_'+f)(sh,T) if f else super().still(sh,T)
    def cam(s,im,z,r=0,dx=0,dy=0):M=cv2.getRotationMatrix2D((s.W/2,s.H/2),r,z);M[0,2]+=dx*s.S;M[1,2]+=dy*s.S;return cv2.warpAffine(im,M,(s.W,s.H),flags=1,borderMode=1)
    def paste(s,cv,c,a):a=a[...,None].astype('f4')/255;return (cv*(1-a)+c*a).astype('u1')
    def fx_orbit(s,sh,T):
        """pictures circle around the cut-out; one push of the ring on every dot"""
        u=T-sh[0];cv=s.ph.setdefault('orb',cv2.resize(edit12.bgA(),(s.W,s.H),interpolation=3));cv=s.cam(cv,1.05+.04*u);N=('front','mubr','side','n/arena','rmpotm','wosmile','v7/look','n/control');k=len(N)
        spin=.35*u+.95*out(u/.45);A=[(i/k*6.2832+spin,n,i) for i,n in enumerate(N)]
        def card(cv,a,n,i):
            q=s.sticker(n,300,'print');e=out((u+.24+.03*(8-i)/8)/.34);z=np.cos(a);im,m=q;w=max(8,round(im.shape[1]*(.62+.38*abs(z))));q=(cv2.resize(im,(w,im.shape[0]),interpolation=3),cv2.resize(m,(w,im.shape[0])))
            d=(.62+.14*z)*(.6+.4*e);cv=s.put(cv,q,720+np.sin(a)*545*e,500+z*275+(1-e)*200,4*np.sin(a*1.0+i),d*1.05);return cv
        for a,n,i in sorted(A,key=lambda x:np.cos(x[0])):
            if np.cos(a)<=.12:cv=card(cv,a,n,i)
        h=930;cv=s.put(cv,s.sticker('v7/trophy',h,'cut'),720,1080-h*.5+38,0,.97+.03*u+.05*np.exp(-u/.08))
        for a,n,i in sorted(A,key=lambda x:np.cos(x[0])):
            if np.cos(a)>.12:cv=card(cv,a,n,i)
        return cv
    def fx_doodle(s,sh,T):
        """wobbly hand-drawn line around the player, drawn within 0.16 s"""
        u=T-sh[0];n=sh[3];cx,cy,a,b=sh[5];z=a+(b-a)*u/(sh[1]-sh[0]);im=s.crop(s.photo(n),cx,cy,z).copy()
        if 'dm' not in s.ph:s.ph['dm']=cv2.cvtColor(s.mask(n),8)
        m=edit10.R.crop(s,s.ph['dm'],cx,cy,z)[...,0];e=round(15*s.S)
        m=cv2.copyMakeBorder(m,60,60,60,60,1);m=cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(2,(2*e+1,)*2)),(0,0),9*s.S);C,_=cv2.findContours((m>110).astype('u1'),0,1);c=max(C,key=len)[:,0].astype('f4')-60
        L=max(40,int(len(c)/(9*s.S)));i=np.linspace(0,len(c)-1,L).astype(int);c=c[i];rg=np.random.default_rng(int(T*12));w=rg.normal(0,1,(L,2));w=(w+np.roll(w,1,0)+np.roll(w,2,0)+np.roll(w,3,0))*1.5*s.S;c=c+w
        for j in(1,2):c=(c+np.roll(c,1,0)+np.roll(c,-1,0))/3
        st=int(c[:,1].argmax());c=np.roll(c,-st,0);k=max(2,int(L*out((u+.05)/.13,2)));P=c[:k]
        ok=(P[:,0]>3)&(P[:,0]<s.W-3)&(P[:,1]>3)&(P[:,1]<s.H-3)
        for col,t in(((20,20,20),12),((245,250,252),7)):
            for q in range(k-1):
                if ok[q] and ok[q+1]:cv2.line(im,tuple(int(v*16) for v in P[q]),tuple(int(v*16) for v in P[q+1]),col,max(1,round(t*s.S)),cv2.LINE_AA,4)
        return im
    def letters(s,txt,size):
        k=('gl',txt,size)
        if k not in s.ph:
            L=[];x=0
            for ch in txt:_,a=edit12.text(ch,round(size*s.S),(255,)*3);L.append((x,a));x+=a.shape[1]+round(14*s.S)
            s.ph[k]=(L,x)
        return s.ph[k]
    def fx_glass(s,sh,T):
        """thick clear letters behind the player: they bend the background, light runs along the edges"""
        u=T-sh[0];n=sh[3]
        if 'gb' not in s.ph:
            p=s.photo(n);h=round(p.shape[0]*.72);q=cv2.GaussianBlur(cv2.resize(p[:h],(s.W,s.H),interpolation=3),(0,0),16*s.S).astype('f4');g=q@np.array((.114,.587,.299));t=np.clip(g/150,0,1)[...,None]
            yy,xx=np.mgrid[0:s.H,0:s.W].astype('f4');v=(1.12-.55*((xx/s.W-.5)**2+(yy/s.H-.35)**2))[...,None];s.ph['gb']=((np.array((64,112,160),'f4')*(1-t)+np.array((150,205,238),'f4')*t)*v).clip(0,255).astype('u1')
            st=s.sticker(n,900,'cut');s.ph['gp']=st
        bg=s.cam(s.ph['gb'],1.10+.05*u);L,w=s.letters('OLISE',620);A=np.zeros((s.H,s.W),'f4');z0=(s.W-w)//2
        for i,(x,a) in enumerate(L):
            e=out((u+.21-.015*i)/.24);y=round((95-(1-e)*330)*s.S);h,b=a.shape;X=z0+x;y0,y1=max(0,y),min(s.H,y+h);x0,x1=max(0,X),min(s.W,X+b)
            if y1>y0 and e>0:A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],a[y0-y:y1-y,x0-X:x1-X]/255.)
        B=cv2.GaussianBlur(A,(0,0),9*s.S);B2=cv2.GaussianBlur(A,(0,0),3*s.S);gx=cv2.Sobel(B,5,1,0,ksize=5)*.02*s.S*8;gy=cv2.Sobel(B,5,0,1,ksize=5)*.02*s.S*8;yy,xx=np.mgrid[0:s.H,0:s.W].astype('f4')
        k=900*s.S;R_=cv2.remap(bg,xx+gx*k/8,yy+gy*k/8,1,borderMode=4).astype('f4');sx=cv2.Sobel(B2,5,1,0,ksize=5);sy=cv2.Sobel(B2,5,0,1,ksize=5);hl=np.clip(-(-sx*.6-sy*.8)*.42*s.S,0,1)[...,None];dk=np.clip((-sx*.6-sy*.8)*.30*s.S,0,.8)[...,None]
        sweep=np.exp(-(((xx+yy*.45)/s.W-(-.2+2.0*u))/.075)**2)[...,None]*.42
        g=R_*1.10+16;g=g*(1-dk*.62);g=g+(255-g)*np.clip(hl*.95+sweep,0,.95);sd=cv2.GaussianBlur(A,(0,0),16*s.S);sd=cv2.warpAffine(sd,np.float32([[1,0,16*s.S],[0,1,22*s.S]]),(s.W,s.H))[...,None]
        a=A[...,None];cv=(bg*(1-.42*sd)*(1-a)+g*a).clip(0,255).astype('u1')
        h=s.ph['gp'][1].shape[0]/s.S;z=.93+.05*u+.07*np.exp(-u/.07);return s.put(cv,s.ph['gp'],720,1080-h*z/2+16,0,z)
    def fx_frame(s,sh,T):
        """he rises out of a real frame"""
        u=T-sh[0];n=sh[3];S=s.S
        if 'fb' not in s.ph:
            yy,xx=np.mgrid[0:s.H,0:s.W].astype('f4');v=(1.1-.5*((xx/s.W-.5)**2+(yy/s.H-.45)**2))[...,None];q=(np.array((44,30,196),'f4')*v).clip(0,255)
            for r in range(2):
                _,a=edit12.text('OLISE',round(560*S),(0,)*3);h,w=a.shape;y=round((-40+600*r)*S);x=(s.W-w)//2;y0,y1=max(0,y),min(s.H,y+h);x0,x1=max(0,x),min(s.W,x+w);m=a[y0-y:y1-y,x0-x:x1-x,None]/255.*.45;q[y0:y1,x0:x1]=q[y0:y1,x0:x1]*(1-m)+np.array((34,18,150),'f4')*m
            s.ph['fb']=q.astype('u1')
        bg=s.cam(s.ph['fb'],1.06+.05*u);X,Y,Wd,Ht=350,230,740,700;im,m=s.photo(n),s.mask(n);ys,xs=np.where(m>60);y0=ys.min();mx=(xs.min()+xs.max())/2;up=out((u+.19)/.34);sc=(Ht+165*up)*S/max(1,(im.shape[0]-y0))*1.02
        sc=max(sc,1.0*Wd*S/im.shape[1]);tx=(X+Wd/2)*S-mx*sc;ty=(Y+Ht)*S-im.shape[0]*sc+4;tx=min(X*S,max((X+Wd)*S-im.shape[1]*sc,tx));M=np.float32([[sc,0,tx],[0,sc,ty]])
        p=cv2.warpAffine(im,M,(s.W,s.H),flags=cv2.INTER_AREA if sc<.7 else 1,borderMode=1);a=cv2.warpAffine(m,M,(s.W,s.H),flags=1);r=lambda v:round(v*S);b=26
        sd=np.zeros((s.H//4,s.W//4),'f4');cv2.rectangle(sd,(r(X-b+22)//4,r(Y-b+34)//4),(r(X+Wd+b+22)//4,r(Y+Ht+b+34)//4),1,-1);sd=cv2.resize(cv2.GaussianBlur(sd,(0,0),6*S),(s.W,s.H))[...,None];cv=(bg*(1-.5*sd)).astype('u1')
        cv2.rectangle(cv,(r(X-b),r(Y-b)),(r(X+Wd+b),r(Y+Ht+b)),(232,243,248),-1);cv2.rectangle(cv,(r(X-7),r(Y-7)),(r(X+Wd+7),r(Y+Ht+7)),(196,208,216),-1);cv[r(Y):r(Y+Ht),r(X):r(X+Wd)]=(p[r(Y):r(Y+Ht),r(X):r(X+Wd)]*.80).astype('u1')
        a[r(Y+Ht):]=0;a[:,:r(X)]=0;a[:,r(X+Wd):]=0;o=cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,14*S],[0,1,10*S]]),(s.W,s.H)),(0,0),12*S)[...,None].astype('f4')/255*.4;cv=s.paste((cv*(1-o)).astype('u1'),p,a)
        return s.cam(cv,.98+.05*u+.06*np.exp(-u/.07),1.6-2.2*u)
    def ui(s,im,u):
        """focus brackets and a dial that lock on"""
        S=s.S;e=out((u+.12)/.22);l=im.copy();cx,cy,w,h=UI(u);g=(1-e)*110;r=lambda v:int(round(v*S*16));W=(250,252,255)
        for a in(-1,1):
            for b in(-1,1):
                x,y=cx+a*(w/2+g),cy+b*(h/2+g)
                for q in((x-a*62,y),(x,y-b*62)):cv2.line(l,(r(x),r(y)),(r(q[0]),r(q[1])),W,round(6*S),cv2.LINE_AA,4)
        R0=max(w,h)*.5+128
        for j in range(72):
            if j>72*out((u-.04)/.3,2):break
            t=j/72*6.2832+u*.5;x,y=np.cos(t),np.sin(t);on=j%6==0;R1=R0+(34 if on else 15)
            cv2.line(l,(r(cx+x*R0),r(cy+y*R0)),(r(cx+x*R1),r(cy+y*R1)),W if j>14 else (60,205,255),round((5 if on else 3)*S),cv2.LINE_AA,4)
        return cv2.addWeighted(im,1-.92*e,l,.92*e,0)
    def clar(s,im):
        """clip finish: a little depth and edge, no halos"""
        f=im.astype('f4');y=f@np.array((.114,.587,.299),'f4');q=cv2.resize(cv2.GaussianBlur(cv2.resize(y,None,fx=.25,fy=.25,interpolation=3),(0,0),9*s.S),(s.W,s.H));d=np.clip(y-cv2.GaussianBlur(y,(0,0),1.3*s.S),-18,18)*.6+np.clip(y-q,-40,40)*.10;return (f+d[...,None]).clip(0,255).astype('u1')
    def srcdir(s):return 'work/v22/src/'+s.seg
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
    def col(s,sh,T,*a):return super().col((sh[0]-.52,*sh[1:]),T,*a)                  # cards are there, the player lands on the drop
    def raw(s,T):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);s.seg=sh[6].get('seg');im=super().raw(T)
        if sh[2]=='clip':
            im=s.clar(im)
            if 'gr' not in s.ph:s.ph['gr']=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(s.H,s.W)).astype('f4'),(0,0),.7*s.S)*5.2 for i in range(4)]      # very fine grain: skin does not look like plastic
            im=(im.astype('f4')+s.ph['gr'][int(T*30)%4][...,None]).clip(0,255).astype('u1')
        if s.seg=='hush5':im=(im*np.array((1.16,.93,1.04),'f4')).clip(0,255).astype('u1')      # green cast of the pitch off his skin
        if sh[6].get('fx')=='ui':im=s.ui(im,T-sh[0])
        d=max([x for x in DROPS if x<=T+1e-6],default=None);nx=min([x for x in MAIN if x>T+1e-6],default=99)
        if nx-T<=.3+1e-6 and sh[2]=='clip':                                       # tension before a main drop: the picture turns red like the drop, camera creeps in
            q=1-(nx-T)/.3;q=q*q*(3-2*q);g=cv2.cvtColor(im,6).astype('f4')[...,None]/255;c0,c1=((20,42,78),(120,190,250)) if nx==18.6 else ((24,10,72),(84,76,255));g=(np.array(c0,'f4')*(1-g)+np.array(c1,'f4')*(g*1.15).clip(0,1)).clip(0,255).astype('u1');im=cv2.addWeighted(im,1-.85*q,g,.85*q,0);z=1+.09*q;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        if d is not None and T-d<.34:
            u=(T-d)/.34;big=d in MAIN;q=(1-u)**2
            if u<.5 and big:                                                      # three steps of burn: over exposed, then back to normal
                f=1+.45*(1-u/.5)**2;x=im.astype('f4')*f;im=(255*(1-np.exp(-x/255*1.0))/(1-np.exp(-1.0))*(f-1)/.45*.6+x*(1-(f-1)/.45*.6)).clip(0,255).astype('u1')      # soft shoulder: bright, but the skin keeps its colour
               
            L=s.leak(u,(.72 if big else .5)*q,DROPS.index(d)%2);a=im.astype('f4');im=(255-(255-a)*(255-L)/255).clip(0,255).astype('u1')
            z=1+(.07 if big else .04)*q
            if sh[2] in('photo','slide'):im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        if sh[1]-sh[0]>.3 and sh[0]>0 and T-sh[0]<.2 and sh[0] not in DROPS and not sh[6].get('frame'):      # soft punch: the picture lands on the hit
            z=1+.055*(1-(T-sh[0])/.2)**2;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        if sh[2]=='photo' and sh[0]>0 and not sh[6].get('fx') and sh[0] not in DROPS and any(abs(sh[0]-k)<1e-6 for k in KICKS):      # picture on a kick: hits at full size on frame one, light and zoom fall back
            q=np.exp(-(T-sh[0])/.06);z=1+.10*q;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1);im=cv2.convertScaleAbs(im,alpha=1+.14*q)
        fr=sh[6].get('frame')
        if fr and T<fr[1]:                                                        # small rounded screen that opens to full on the beat
            u=(T-fr[0])/(fr[1]-fr[0]);k=.80+.03*u if u<.6 else .82+.18*(1-(1-(u-.6)/.4)**3);w,h=round(s.W*k),round(s.H*k);r=round(70*s.S*(1-k)/.2);m=np.zeros((s.H,s.W),'u1');x,y=(s.W-w)//2,(s.H-h)//2
            if r>1:cv2.rectangle(m,(x+r,y),(x+w-r,y+h),255,-1);cv2.rectangle(m,(x,y+r),(x+w,y+h-r),255,-1);[cv2.circle(m,c,r,255,-1,cv2.LINE_AA) for c in((x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r))]
            else:m[y:y+h,x:x+w]=255
            c=np.full_like(im,9);c[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=3);a=m[...,None].astype('f4')/255;im=(c*a+9*(1-a)).astype('u1')
        return im
UI=lambda u:(540+155*out(u/.28),395,600,730)
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
