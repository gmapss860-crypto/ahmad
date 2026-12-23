"""v11 renderer on v10. edit11.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os,runpy
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline11
sys.modules['timeline10']=timeline11;sys.path.insert(0,H+'/../v10');import edit10
from edit10 import cv2,np,cl,mix,back,io,SHOTS,D,AW,AH
import subprocess
RED=np.zeros((AH,AW,3),'f4');yy,xx=np.mgrid[0:AH,0:AW];RED[:]=np.array([10,9,74],'f4')*np.clip(1.15-np.hypot((xx-AW/2)/AW,(yy-AH/2)/AH)*1.55,.08,1)[...,None]
CARDS=[('shirt',330,300,520,400,-4,(.5,.36),1.34),('n/arena',1080,280,560,420,4,(.5,.53),1),('n/medal',590,790,400,460,3,(.5,.55),1),('n/panther',1130,770,440,470,-4,(.4,.41),1.7),('boot',745,400,500,375,2,(.5,.5),1)]
END=[('n/beret',215,215,300,340,-4,20.6),('n/medal',1225,215,300,340,4,20.8),('n/panther',1225,830,300,340,-3,21.0),('rmcap',215,570,270,250,3,21.2)]
OR=np.float32([[.86,.06,.02],[.02,.90,.075],[0,.03,1.0]])     # BGR: a little red into green = the warm orange-red of the reference
class R(edit10.R):
    def look(s,im):
        im=cv2.transform(im,OR);f=im.astype('f4');l=f@np.float32([.11,.59,.30]);f=l[...,None]+(f-l[...,None])*.90
        x=np.clip(f/255,0,1);return (255*(x*.72+.28*x*x*(3-2*x))**1.08).astype('u1')
    def crop(s,im,*a,**k):
        s.nt=getattr(s,'nt',0);return super().crop(im,*a,**k)
    def photo(s,n):
        if n not in s.ph:
            if n[:2]=='n/':
                im=cv2.imread(f'work/v11/ph/{n[2:]}.jpg');im=cv2.LUT(s.olive(im),edit10.WARM)
                if n=='n/panther':im=cv2.LUT(im,(255*(np.arange(256)/255)**.72).astype('u1'))
                if n in('n/f1','n/london'):im=cv2.LUT(im,(255*(np.arange(256)/255)**.8).astype('u1'))
                s.ph[n]=s.look(im)
            else:s.ph[n]=s.look(super().photo(n))
        return s.ph[n]
    def grade(s,im,key,*a):return s.look(super().grade(im,key,*a))
    def half(s,im,T):
        """halftone on the player only, plain dark black and white around him (like the reference opening)"""
        h,w=im.shape[:2];f=cv2.resize(im,(320,240),interpolation=3).astype('i4');b,g,r=cv2.split(f)
        m=((r-np.maximum(g,b)>22)).astype('u1')*255;m[:70]=0
        n,lb,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),'u1')));k=np.zeros((240,320),'u1')
        for i in range(1,n):
            if st[i,4]>250:k[lb==i]=255
        cs,_=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(k,cs,-1,255,-1)
        a=cv2.GaussianBlur(cv2.resize(k,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),3*s.S).astype('f4')[...,None]/255
        bw=s.bw(im);bg=cv2.convertScaleAbs(bw,alpha=.82);l=cv2.GaussianBlur(cv2.cvtColor(im,6),(0,0),2*s.S).astype('f4')/255
        p=9*s.S;Y,X=np.mgrid[0:h,0:w].astype('f4');u=(X+Y)/p*.7071;v=(X-Y)/p*.7071;d=np.hypot(u-np.round(u),v-np.round(v));q=np.clip(l*1.7+.05,0,1)**.8*.74
        dot=np.clip((q-d)*p/1.2+.5,0,1)[...,None]*np.float32([206,232,240]);return (bg*(1-a)+dot*a).astype('u1')
    def cards(s,sh,T):
        t=T-sh[0];cv=cv2.resize(RED,(s.W,s.H)).astype('u1');k=1+.06*t;cam=(720-180/k,540+420/k,k)
        for i,(n,x,y,w,h,r,c,z) in enumerate(CARDS):
            u=t-.2*i
            if u<-1e-6:break
            e=back((u+.012)/.16,1.5);s.card(cv,s.photo(n),x,y,w,h,r+(1-e)*9,mix(1.45,1,e),b=8,crop=c,z=z,sh=.6,cam=cam)
        return cv
    def pop(s,im,L,T):
        for n,x,y,w,h,r,t in L:
            if T>=t-1e-6:e=back((T-t+.012)/.15,1.4);s.card(im,s.photo(n),x,y,w,h,r,.7+.3*e,b=4,crop={'n/medal':(.5,.53),'n/panther':(.4,.41)}.get(n,(.5,.42)),z=1.7 if n=='n/panther' else 1.05,sh=.5)
    def clip(s,sh,T):
        im=super().clip(sh,T)
        return s.half(im,T) if sh[6].get('half') else im
    def frame(s,T,widget=True):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);o=sh[6]
        if sh[2]=='clip':im=s.clip(sh,T)
        elif sh[2]=='cards':im=s.cards(sh,T)
        else:
            cx,cy,a,b=sh[5];u=T-sh[0];long=sh[1]-sh[0]>.15;k=1+(.10 if long else .03)*np.exp(-u/.05);im=s.crop(s.photo(sh[3]),cx,cy,mix(a,b,u/(sh[1]-sh[0]))*k)
            if o.get('bw'):im=s.bw(im)
        if o.get('pop'):im=im.copy();s.pop(im,END,T)
        im=s.put_widget(im)
        if 'fout' in o:a,b=o['fout'];im=cv2.convertScaleAbs(im,alpha=1-io((T-a)/(b-a)))
        return im
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
