"""v10 renderer, 4:3 (1440x1080 at scale 1). edit10.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from timeline10 import SHOTS,D
import importlib.util as iu
sp=iu.spec_from_file_location('v7edit',H+'/../v7/edit.py');v7=iu.module_from_spec(sp);sp.loader.exec_module(v7)
import cv2,numpy as np
cl,mix,back,io=v7.cl,v7.mix,v7.back,v7.io
AW,AH=1440,1080
WARM=np.stack([np.interp(np.arange(256),[0,60,150,255],p) for p in([2,50,122,212],[1,54,140,242],[3,60,152,252])],-1).clip(0,255).astype('u1')[None]     # BGR: cream whites, warm mids, like the reference
SEPIA=np.stack([np.interp(np.arange(256),[0,60,150,255],p) for p in([2,42,118,214],[2,46,130,236],[3,50,138,246])],-1).clip(0,255).astype('u1')[None]
END=[('kocoat',235,250,330,372,-3,33.8),('koshush',1205,250,330,372,3,34.0),('brhood',1205,760,330,372,-2,34.2),('wosmile',930,900,300,300,2,34.4)]
class R(v7.R):
    def __init__(s,S,fps):
        s.S=S*.72;s.W=round(AW*S);s.H=round(AH*S);s.fps=fps;s.cap={};s.ph={};s.g={};s.seq={};s.grid=None;s.wid=s.widget();s.S=S
    def crop(s,im,cx,cy,z,dx=0,dy=0,**_):
        h,w=im.shape[:2];sh=min(h,w*3/4)/z;sw=sh*4/3
        x=cl(cx*w-sw/2,0,w-sw);y=cl(cy*h-sh/2,0,h-sh);k=s.W/sw
        o=cv2.warpAffine(im if k>=.8 else cv2.GaussianBlur(im,(0,0),.42/k),np.float32([[k,0,-(x+.5)*k+.5+dx*s.S],[0,k,-(y+.5)*k+.5+dy*s.S]]),(s.W,s.H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        b=cv2.GaussianBlur(o,(0,0),max(.8,k*.6));return cv2.addWeighted(o,1.28,b,-.28,0)
    def grade(s,im,key,*_):
        im=super().grade(im,key,.34,.96,.26)
        b,g,r=cv2.split(im);g=cv2.subtract(g,cv2.convertScaleAbs(cv2.subtract(g,cv2.max(b,r)),alpha=.6));return cv2.LUT(cv2.merge([b,g,r]),WARM)      # olive grass
    @staticmethod
    def olive(im):
        b,g,r=cv2.split(im);return cv2.merge([b,cv2.subtract(g,cv2.convertScaleAbs(cv2.subtract(g,cv2.max(b,r)),alpha=.6)),r])
    def bw(s,im):
        g=cv2.cvtColor(im,6).astype('f4')/255;g=g*.45+.55*(g*g*(3-2*g));return cv2.LUT(cv2.merge([(g*255).clip(0,255).astype('u1')]*3),SEPIA)
    def photo(s,n):
        if n not in s.ph:
            im=cv2.imread(f'work/fx/web/a/{n[3:]}.jpg' if n[:3]=='v7/' else f'work/v8/ph/{n}.jpg');l=cv2.cvtColor(im,6);a,b=np.percentile(l,(.5,99.7));m=l.mean()/255
            x=((np.arange(256)-a*.9)/(b-a*.9)).clip(0,1);t=float(np.clip(m,.24,.34)) if m<.6 else .74                      # even exposure: fast swaps do not strobe
            y=((x[l]).mean());x=x**float(np.clip(np.log(t)/np.log(y),.7,1.9));x=x*.8+.2*(x*x*(3-2*x));s.ph[n]=cv2.LUT(s.olive(cv2.LUT(im,(x*255).astype('u1'))),WARM)
        return s.ph[n]
    def clip(s,sh,T):
        o=sh[6];z=o.get('z',1)
        if 'steps' in o:
            k=[x for x in o['steps'] if x[0]<=T+1e-6][-1];a,b,q=o['zend'];z=mix(k[1],q,io((T-a)/(b-a)))*(1+.02*np.exp(-(T-k[0])/.09))
        return super().clip(sh[:6]+(dict(o,z=z*(1+.03*np.exp(-(T-sh[0])/.09))),),T)
    def end(s,sh,T):
        cx,cy,a,b=sh[5];im=s.crop(s.photo('front'),cx,cy,mix(a,b,(T-sh[0])/2)).copy()
        im=cv2.convertScaleAbs(im,alpha=mix(1,.62,io((T-33.7)/.8)))
        for n,x,y,w,h,r,t in END:
            if T>=t-1e-6:e=back((T-t+.012)/.15,1.4);s.card(im,s.photo(n),x,y,w,h,r,.7+.3*e,b=5,crop=(.5,.42),z=1.03,sh=.5)
        return im
    def frame(s,T,widget=True):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);o=sh[6]
        if sh[2]=='clip':im=s.clip(sh,T)
        elif sh[2]=='end':im=s.end(sh,T)
        else:
            cx,cy,a,b=sh[5];im=s.crop(s.photo(sh[3]),cx,cy,mix(a,b,(T-sh[0])/(sh[1]-sh[0])))
            if o.get('bw'):im=s.bw(im)
        im=s.put_widget(im)
        if 'fout' in o:a,b=o['fout'];im=cv2.convertScaleAbs(im,alpha=1-io((T-a)/(b-a)))
        return im
if __name__=='__main__':
    a=sys.argv
    if a[1]=='sheet':
        r=R(float(a[2]),60);L=[]
        for x in a[4:]:
            f=cv2.resize(r.frame(float(x)),(360,270),interpolation=cv2.INTER_AREA);cv2.putText(f,x,(4,20),0,.6,(0,255,255),2,cv2.LINE_AA);L.append(f)
        n=7;L+=[np.zeros_like(L[0])]*(-len(L)%n);cv2.imwrite(a[3],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,90])
    else:
        o,S,fps,part,parts=a[1],float(a[2]),float(a[3]),int(a[4]),int(a[5]);r=R(S,fps);N=round(D*fps);A,B=N*part//parts,N*(part+1)//parts
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{r.W}x{r.H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','superfast','-crf','8','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{o}_{part}.mp4'],stdin=subprocess.PIPE)
        for i in range(A,B):p.stdin.write(r.frame(i/fps).tobytes())
        p.stdin.close();p.wait();print('part',part,B-A)
