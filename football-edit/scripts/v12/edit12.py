"""v12 renderer on v11/v10. edit12.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline12
sys.modules['timeline11']=timeline12;sys.path.insert(0,H+'/../v11');import edit11
from edit11 import edit10,cv2,np,mix,back,io,SHOTS,D,AW,AH
from PIL import Image,ImageDraw,ImageFont
CREAM=(196,226,244);W0,H0=AW,AH
def path(n):return f'work/fx/web/a/{n[3:]}.jpg' if n[:3]=='v7/' else f'work/v11/ph/{n[2:]}.jpg' if n[:2]=='n/' else f'work/v8/ph/{n}.jpg'
def text(t,size,col,stroke=0):
    f=ImageFont.truetype('assets/fonts/Anton-Regular.ttf',size);b=f.getbbox(t,stroke_width=stroke);i=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(i).text((4-b[0],4-b[1]),t,255,f,stroke_width=stroke)
    a=np.array(i);return np.full((*a.shape,3),col,'u1'),a
def dots(cv,col,p,fn):
    """printed dot pattern; fn(x,y)->0..1 dot size"""
    yy,xx=np.mgrid[0:H0,0:W0].astype('f4');u=(xx+yy)/p*.7071;v=(xx-yy)/p*.7071;d=np.hypot(u-np.round(u),v-np.round(v));a=np.clip((fn(xx/W0,yy/H0)*.62-d)*p+.5,0,1)[...,None];return (cv*(1-a)+np.array(col,'f4')*a).astype('u1')
def bgA():
    yy,xx=np.mgrid[0:H0,0:W0].astype('f4');r=np.hypot((xx-720)/900,(yy-500)/760)[...,None];cv=(np.array([38,34,226],'f4')*(1-np.clip(r,0,1))+np.array([22,12,150],'f4')*np.clip(r,0,1)).astype('u1')
    cv=dots(cv,(70,120,255),17,lambda x,y:np.clip((x+y-1.15)*1.1,0,.9));cv=dots(cv,(18,8,110),17,lambda x,y:np.clip((.75-x-y)*1.2,0,.9))
    t,a=text('17',930,CREAM);y=60;x=(W0-t.shape[1])//2;h=min(t.shape[0],H0-y);q=a[:h,:,None]/255*.95;cv[y:y+h,x:x+t.shape[1]]=(cv[y:y+h,x:x+t.shape[1]]*(1-q)+t[:h]*q).astype('u1');return cv
def bgB():
    cv=np.zeros((H0,W0,3),'u1');cv[:]=(150,58,18);cv[:,480:960]=(222,238,246);cv[:,960:]=(48,40,222)
    e=(np.sin(np.arange(H0)/23)*3+np.random.default_rng(3).normal(0,1.6,H0)).astype(int)
    for y in range(H0):cv[y,470:480+e[y]]=(222,238,246);cv[y,955+e[y]:965]=(48,40,222)
    cv=dots(cv,(205,120,40),17,lambda x,y:np.where(x<.33,np.clip((y-.35)*1.1,0,.8),0));return dots(cv,(90,120,255),17,lambda x,y:np.where(x>.67,np.clip((.7-y)*1.1,0,.8),0))
# (kind, picture, x, y, height, rotation, enters from) - one lands on every beat
COLA=[('card','n/arena',300,300,440,-6,'l'),('card','rmknee',1170,285,440,5,'r'),('cut','boot',1130,800,430,-12,'r'),('cut','cream',290,850,520,0,'l'),('cut','v7/trophy',790,600,1010,0,'d')]
COLB=[('card','eiffel',290,350,560,-5,'l'),('card','flag',1165,330,430,5,'r'),('card','n/tricolor',1160,800,380,-4,'r'),('cut','v7/france',690,650,900,0,'d')]
END=[('cut','rmcap',205,250,400,-6,21.4),('cut','v7/trophy',1235,250,420,5,21.6),('cut','n/control',1290,800,520,8,21.8),('cut','wosmile',190,625,300,5,22.0)]
class R(edit11.R):
    gm=.95
    def look(s,im,sat=1.0):
        im=cv2.transform(im,np.float32([[.93,.05,0],[.01,.94,.05],[0,.02,1.0]]));f=im.astype('f4');l=(f@np.float32([.11,.59,.30]))[...,None]
        g=(np.maximum(f[...,1]-np.maximum(f[...,0],f[...,2]),0)/60).clip(0,1)[...,None]                       # calm greens, vivid everything else
        dl=(f.max(-1)-f.min(-1))[...,None]/255;k=(1+(.22*(1-dl)+.06)*(1-g)-.12*g)*sat;f=l+(f-l)*k
        x=np.clip(f/255,0,1)**s.gm;return (255*(x*.70+.30*x*x*(3-2*x))).clip(0,255).astype('u1')
    def grade(s,im,key,*a):
        im=edit10.v7.R.grade(s,im,key,.385,1.04,.24);im=s.olive2(im);return s.look(im,s.sat)
    @staticmethod
    def olive2(im):
        b,g,r=cv2.split(im);return cv2.merge([b,cv2.subtract(g,cv2.convertScaleAbs(cv2.subtract(g,cv2.max(b,r)),alpha=.55)),r])
    def photo(s,n):
        if n not in s.ph:
            im=cv2.imread(path(n));l=cv2.cvtColor(im,6);a,b=np.percentile(l,(.5,99.7));m=l.mean()/255;x=((np.arange(256)-a*.85)/max(b-a*.85,60)).clip(0,1)
            t=.70 if m>.6 else {'n/panther':.10,'n/arena':.24,'n/f1':.28,'eiffel':.42,'flag':.34}.get(n,.33);y=x[l].mean();x=x**float(np.clip(np.log(t)/np.log(max(y,.02)),.80,1.5))
            s.ph[n]=s.look(s.olive2(cv2.LUT(im,(x*255).astype('u1'))))
        return s.ph[n]
    def mask(s,n):
        k='m:'+n
        if k not in s.ph:
            m=cv2.imread(f'work/v12/cut/{n.split("/")[-1]}.png',0);c,lb,st,_=cv2.connectedComponentsWithStats((m>110).astype('u1'));g=st[1:,4].max();keep=np.isin(lb,[i for i in range(1,c) if st[i,4]>g*.12]).astype('u1')
            keep=cv2.dilate(keep,np.ones((7,7),'u1'));s.ph[k]=(np.clip((m.astype('f4')-90)/110,0,1)*255*keep).astype('u1')
        return s.ph[k]
    def sticker(s,n,h,kind):
        """picture prepared once: cut-out with a paper edge, or a white-framed print"""
        k=('st',n,h,kind)
        if k not in s.ph:
            H=h*s.S;im=s.photo(n);lim=round(im.shape[0]*{'cream':.74,'eiffel':.80}.get(n,1));im=im[:lim]      # keep the maker's name out of the picture
            if kind=='cut':
                m=s.mask(n)[:lim];ys,xs=np.where(m>40);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;im=im[y0:y1,x0:x1];m=m[y0:y1,x0:x1];q=H/im.shape[0];ip=3 if q<1 else 4
                im=cv2.resize(im,None,fx=q,fy=q,interpolation=ip);m=cv2.resize(m,im.shape[1::-1],interpolation=ip);e=max(2,round((9 if h>450 else 6)*s.S));p=e+4
                im=cv2.copyMakeBorder(im,p,p,p,p,1);m=cv2.copyMakeBorder(m,p,p,p,p,0)
                o=cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(2,(2*e+1,2*e+1))),(0,0),.8);a=m[...,None]/255.;rgb=im*a+np.array([236,246,250])*(1-a);s.ph[k]=(rgb.astype('u1'),o)
            else:
                w=H*1.22;ih,iw=im.shape[:2];cy={'rmknee':.42,'eiffel':.5}.get(n,.5)
                if n=='eiffel':w=H*.74
                k2=min(iw/w,ih/H);cw,ch=int(w*k2),int(H*k2);x=(iw-cw)//2;y=int(np.clip(cy*ih-ch/2,0,ih-ch));im=cv2.resize(im[y:y+ch,x:x+cw],(round(w),round(H)),interpolation=3);b=round(13*s.S)
                im=cv2.copyMakeBorder(im,b,b,b,b,0,value=(236,246,250));s.ph[k]=(im,np.full(im.shape[:2],255,'u1'))
        return s.ph[k]
    def put(s,cv,st,x,y,rot,sc,al=1,blur=0):
        im,m=st;h,w=m.shape;M=cv2.getRotationMatrix2D((w/2,h/2),-rot,sc);M[0,2]+=x*s.S-w/2;M[1,2]+=y*s.S-h/2;q=(s.W,s.H)
        a=cv2.warpAffine(m,M,q,flags=1);c=cv2.warpAffine(im,M,q,flags=cv2.INTER_AREA if sc<.6 else 1,borderMode=1)
        if blur>1:k=np.ones((1,int(blur)|1),'f4');k/=k.sum();a=cv2.filter2D(a,-1,k);c=cv2.filter2D(c,-1,k)
        z=.25;sh=cv2.resize(a,None,fx=z,fy=z,interpolation=3);d=14*s.S*z;sh=cv2.warpAffine(sh,np.float32([[1,0,d],[0,1,d*1.3]]),sh.shape[::-1]);sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),13*s.S*z),q)[...,None].astype('f4')/255*.45*al
        a=a[...,None].astype('f4')/255*al;return (cv*(1-sh)*(1-a)+c*a).astype('u1')
    def col(s,sh,T,L,bg):
        t=T-sh[0];key='bg'+sh[2]
        if key not in s.ph:s.ph[key]=cv2.resize(bg(),(s.W,s.H),interpolation=3)
        beat=np.exp(-(t%.2)/.05);z=1.03+.05*t+.012*beat*(t<.2*len(L));M=np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]);cv=cv2.warpAffine(s.ph[key],M,(s.W,s.H),flags=1)
        for i,(kd,n,x,y,h,r,d) in enumerate(L):
            u=t-.2*i
            if u<-1e-6:break
            e=back(min(1,(u+.017)/.18),1.25);dx,dy=dict(l=(-1,0),r=(1,0),d=(0,1),u=(0,-1))[d];off=(1-e)*(900 if dx else 760);dep=1+(.10 if kd=='cut' else .04)*t      # nearer layers move more
            cv=s.put(cv,s.sticker(n,h,kd),720+(x-720)*dep+dx*off,540+(y-540)*dep+dy*off,r+(1-e)*14+1.2*np.sin(t*4+i),dep,1,abs(dx*off)*.10*s.S)
        return cv
    def still(s,sh,T):
        n=sh[3];cx,cy,a,b=sh[5];u=T-sh[0];L=sh[1]-sh[0];mv=sh[6]['mv'];z=mix(a,b,u/L)*(1+(.12*np.exp(-u/.045) if mv=='z' else .03*np.exp(-u/.05)))
        im=s.crop(s.photo(n),cx,cy,z)
        if os.path.exists(f'work/v12/cut/{n.split("/")[-1]}.png') and n not in('n/panther','boot'):       # player slightly closer than the background
            k='bg3:'+n
            if k not in s.ph:s.ph[k]=cv2.cvtColor(s.mask(n),8)
            z2=z*(1.015+.05*u/L);m=cv2.GaussianBlur(edit10.R.crop(s,s.ph[k],cx,cy,z2),(0,0),1.2*s.S)[...,:1].astype('f4')/255;im=(im*(1-m)+s.crop(s.photo(n),cx,cy,z2)*m).astype('u1')
        if mv=='b' and u<.1-1e-6:im=cv2.convertScaleAbs(s.bw(im),alpha=1.18)
        if mv in 'lrud' and u<.075 and sh[0]>0:
            pv=s.raw(sh[0]-1/60);e=1-(1-(u+.017)/.092)**3;dx,dy=dict(l=(-1,0),r=(1,0),u=(0,-1),d=(0,1))[mv];ox,oy=round(dx*(1-e)*s.W),round(dy*(1-e)*s.H);c=np.roll(pv,(oy-dy*s.H,ox-dx*s.W),(0,1))
            Y0,X0=max(0,oy),max(0,ox);Y1,X1=min(s.H,s.H+oy),min(s.W,s.W+ox);c=c.copy();c[Y0:Y1,X0:X1]=im[Y0-oy:Y1-oy,X0-ox:X1-ox];k=max(3,int((1-e)*110*s.S))|1;im=cv2.blur(c,(k,1) if dx else (1,k))
        return im
    def clip(s,sh,T):
        s.sat=sh[6].get('sat',1.06);return super().clip(sh,T)
    def raw(s,T):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);o=sh[6]
        if sh[2]=='clip':im=s.clip(sh,T)
        elif sh[2]=='colA':im=s.col(sh,T,COLA,bgA)
        elif sh[2]=='colB':im=s.col(sh,T,COLB,bgB)
        else:im=s.still(sh,T)
        if o.get('pop'):
            for kd,n,x,y,h,r,t in END:
                if T>=t-1e-6:e=back(min(1,(T-t+.017)/.16),1.6);im=s.put(im,s.sticker(n,h,kd),x,y,r+(1-e)*20,.4+.6*e+.03*(T-t))
        return im
    def frame(s,T,widget=True):
        im=s.put_widget(s.raw(T).copy());o=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6)[6]
        if 'fout' in o:a,b=o['fout'];im=cv2.convertScaleAbs(im,alpha=1-io((T-a)/(b-a)))
        return im
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
