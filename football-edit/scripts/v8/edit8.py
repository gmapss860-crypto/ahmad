"""v8 renderer on top of v7: edit8.py OUT SCALE FPS PART PARTS | edit8.py sheet SCALE OUT T..."""
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import importlib.util as iu
if os.environ.get('TL')=='9':sys.path.insert(0,H+'/../v9');from timeline9 import SHOTS,D
else:from timeline8 import SHOTS,D
POP=.05 if os.environ.get('TL')=='9' else 0        # v9: every shot lands with a small push on its beat
sp=iu.spec_from_file_location('v7edit',H+'/../v7/edit.py');v7=iu.module_from_spec(sp);sp.loader.exec_module(v7)
import cv2,numpy as np
cl,mix,out,back,io=v7.cl,v7.mix,v7.out,v7.back,v7.io
#        exposure, saturation, contrast, tint BGR in the shadows, photo gain
LOOK=dict(dark=(.31,.98,.24,(-4,-5,8),.86),red=(.37,1.06,.18,(-1,-3,4),.96),neutral=(.39,1.0,.15,(0,0,0),1),bw=(.38,1,.25,(0,0,0),1),
 mun=(.32,1.10,.34,(3,-1,1),1.08),fra=(.39,1.0,.16,(7,0,-3),1),climax=(.37,1.08,.20,(3,-2,2),1.02),end=(.31,1.0,.22,(0,-3,5),.86))
CARDS=[('shirt',300,420,620,460,-4,(.5,.36),1.34),('boot',800,330,560,430,5,(.5,.5),1),('poster',330,980,640,520,3,(.55,.42),1.05),('psslide',800,860,470,600,-3,(.4,.55),1.05),
 ('rmknee',540,1330,560,560,2,(.5,.45),1.05),('brbeanie',255,690,430,520,-5,(.6,.45),1.1),('kocoat',830,1330,430,540,4,(.55,.55),1.1),('front',560,880,840,600,-2,(.56,.5),1)]
class R(v7.R):
    def grade(s,im,key,tgt=.4,sat=1.05,con=.13):
        t,sa,c,ti,_=LOOK[s.lk];sa=s.o.get('sat',sa);c=s.o.get('con',c);return s.tint(super().grade(im,key,t,sa,c),ti)
    def tint(s,im,ti):
        if not any(ti):return im
        k=str(ti)
        if k not in s.g:
            x=np.arange(256)/255;w=4*x*(1-x)**2*1.7;s.g[k]=np.stack([(x*255+v*w).clip(0,255) for v in ti],-1).astype('u1')[None]
        return cv2.LUT(im,s.g[k])
    def photo(s,n):
        if n not in s.ph:
            s.ph[n]=cv2.imread(f'work/fx/web/a/{n[3:]}.jpg' if n[:3]=='v7/' else f'work/v8/ph/{n}.jpg')
            if s.ph[n] is None:raise SystemExit('missing '+n)
            if n[:3]=='v7/':                               # these were graded lighter for v7: set the black point back
                l=cv2.cvtColor(s.ph[n],6);a,b=np.percentile(l,(.5,99.7));s.ph[n]=cv2.LUT(s.ph[n],(((np.arange(256)-a*.85)/(b-a*.85)).clip(0,1)**1.12*250).astype('u1'))
        return s.ph[n]
    def tone(s,im):
        g=LOOK[s.lk][4]
        if g!=1:im=cv2.convertScaleAbs(im,alpha=g)
        return s.tint(im,LOOK[s.lk][3])
    def cards(s,sh,T):
        t=T-sh[0]
        if 'cbg' not in s.ph:
            y,x=np.mgrid[0:s.H,0:s.W].astype('f4');r=np.sqrt(((x/s.W-.5)/.75)**2+((y/s.H-.42)/.7)**2);g=np.clip(1-r,0,1)**1.3
            s.ph['cbg']=np.stack([10+16*g,8+8*g,16+100*g],-1)+np.random.default_rng(3).normal(0,1.2,(s.H,s.W,1))
        cv=s.ph['cbg'].clip(0,255).astype('u1');cam=(540,900,1+.05*t)
        for i,(n,x,y,w,h,r,c,z) in enumerate(CARDS):
            u=t-.2*i
            if u<-1e-6:break
            e=back((u+.012)/.16,1.4);s.card(cv,s.photo(n),x,y,w,h,r+(1-e)*7,.6+.4*e,b=7,cam=cam,crop=c,z=z,sh=.5)
        return s.tone(cv)
    def clip(s,sh,T):
        o=sh[6]
        if 'zk' in o:ts=float(np.interp(T,*zip(*sh[4])));sh=sh[:6]+(dict(o,z=float(np.interp(ts,*zip(*o['zk'])))),)
        if POP:
            z=o.get('z',1)
            if 'steps' in o:
                k=[x for x in o['steps'] if x[0]<=T+1e-6][-1];z=k[1];a,b,q=o['zend'];z=mix(z,q,io((T-a)/(b-a)))*(1+.03*np.exp(-(T-k[0])/.09))
            sh=sh[:6]+(dict(o,z=z*(1+POP*np.exp(-(T-sh[0])/.09))),)
        return super().clip(sh,T)
    def crop(s,*a,**k):
        im=super().crop(*a,**k);q=s.o.get('soft')
        return cv2.addWeighted(im,1-q,cv2.GaussianBlur(im,(0,0),1.6*s.S),q,0) if q else im          # undo part of the sharpening on compressed sources
    def base(s,sh,T):
        s.o=sh[6];s.lk=s.o['look']
        if sh[2]=='cards':return s.cards(sh,T)
        if POP and sh[2]=='photo':
            cx,cy,a,b=sh[5];k=1+POP*np.exp(-(T-sh[0])/.06);sh=sh[:5]+((cx,cy,a*k,b*k),sh[6])
        im=super().base(sh,T);return s.tone(im) if sh[2]=='photo' else im
    def frame(s,T,widget=True):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);im=s.base(sh,T);o=sh[6]
        if 'fin' in o:im=cv2.convertScaleAbs(im,alpha=io((T-sh[0]+.12)/o['fin']))
        im=s.put_widget(im) if widget else im
        if 'fout' in o:a,b=o['fout'];im=cv2.convertScaleAbs(im,alpha=1-io((T-a)/(b-a)))
        return im
if __name__=='__main__':
    a=sys.argv
    if a[1]=='sheet':
        r=R(float(a[2]),60);L=[]
        for x in a[4:]:
            f=cv2.resize(r.frame(float(x)),(216,384),interpolation=cv2.INTER_AREA);cv2.putText(f,x,(4,20),0,.6,(0,255,255),2,cv2.LINE_AA);L.append(f)
        n=11;L+=[np.zeros_like(L[0])]*(-len(L)%n);cv2.imwrite(a[3],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,88])
    else:
        o,S,fps,part,parts=a[1],float(a[2]),float(a[3]),int(a[4]),int(a[5]);r=R(S,fps);N=round(D*fps);A,B=N*part//parts,N*(part+1)//parts
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{r.W}x{r.H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','superfast','-crf','9','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{o}_{part}.mp4'],stdin=subprocess.PIPE)
        for i in range(A,B):p.stdin.write(r.frame(i/fps).tobytes())
        p.stdin.close();p.wait();print('part',part,B-A)
