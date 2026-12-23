"""v13 renderer on v12. edit13.py OUT SCALE FPS PART PARTS | sheet SCALE OUT T..."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import timeline13
sys.modules['timeline12']=timeline13;sys.path.insert(0,H+'/../v12');import edit12
from edit12 import edit10,cv2,np,mix,back,io,SHOTS,D,AW,AH,text
import wave
def envelope(p='input/music/song2.wav'):
    """bass energy of the song itself, 0..1 at 60 fps: drives the picture so the beat is visible without sound"""
    w=wave.open(p);sr,ch=w.getframerate(),w.getnchannels();x=np.frombuffer(w.readframes(int(sr*(D+1))),'<i2').reshape(-1,ch).mean(1).astype('f4');n=sr//60;N=int(D*60)+2
    e=[]
    for i in range(N):
        s=x[i*n:i*n+2048];s=np.pad(s,(0,2048-len(s)));f=np.abs(np.fft.rfft(s*np.hanning(2048)));q=np.fft.rfftfreq(2048,1/sr);e.append(f[(q>35)&(q<150)].sum())
    e=np.array(e);o=np.maximum(e-np.roll(e,4),0);o[:4]=0;o/=np.percentile(o,97);k=np.zeros(N);v=0
    for i in range(N):v=max(min(o[i],1),v*.80);k[i]=v
    return k
ENV=envelope()
SL=dict(shirt=((196,226,242),'pic'),trophy=((26,18,168),'v7/trophy'),boot=((200,230,244),'boot'),smile=((190,96,28),'wosmile'),france=((150,62,18),'v7/france'),stars=((150,62,18),'stars'),**{'17':((14,10,14),'17')})
END=[('rmcap',215,215,370,300,19.0),('n/beret',1225,215,370,300,19.2),('v7/trophy',1225,840,370,300,19.4),('n/panther',215,560,370,260,19.6)]
class R(edit12.R):
    def look(s,im,sat=1.0):
        im=super().look(im,sat);return cv2.LUT(im,WARM)
    def slide(s,sh,T):
        n=sh[3];col,what=SL[n];u=T-sh[0];yy,xx=np.mgrid[0:s.H,0:s.W].astype('f4');k='sl'+n
        if k not in s.ph:
            v=1.06-.34*((xx/s.W-.5)**2+(yy/s.H-.5)**2)*1.6;s.ph[k]=(np.array(col,'f4')*v[...,None]).clip(0,255).astype('u1')
        cv=s.ph[k].copy();z=(1+.10*np.exp(-u/.045)+.10*u)*(1+.03*ENV[int(T*60+.5)])
        if what=='pic':return s.crop(s.photo('shirt'),.5,.3,1.34*z)
        if what in('17','stars'):
            j='el'+what
            if j not in s.ph:
                if what=='17':c,a=text('17',430,(40,34,222))
                else:
                    a=np.zeros((260,620),'u1')
                    for cx in(150,470):cv2.fillPoly(a,[np.array([[cx+q*np.sin(i*np.pi/5),140-q*np.cos(i*np.pi/5)] for i in range(10) for q in[(125 if i%2==0 else 50)]]).round().astype(int)],255,cv2.LINE_AA)
                    c=np.full((*a.shape,3),(200,232,246),'u1')
                s.ph[j]=(c,a)
            c,a=s.ph[j];return s.put(cv,(c,a),720,540,0,s.S*z*.98,1)
        j='el'+what
        if j not in s.ph:
            im,m=s.photo(what),s.mask(what);ys,xs=np.where(m>40);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;im,m=im[y0:y1,x0:x1],m[y0:y1,x0:x1];h=860 if what=='boot' else 960;q=h*s.S/im.shape[0]
            s.ph[j]=(cv2.resize(im,None,fx=q,fy=q,interpolation=3 if q<1 else 4),cv2.resize(m,None,fx=q,fy=q,interpolation=3 if q<1 else 4))
        h=s.ph[j][1].shape[0]/s.S;y=540 if what=='boot' else 1080-h*z/2+6
        return s.put(cv,s.ph[j],720,y,0,z,1)
    def still(s,sh,T):
        o=sh[6];u=T-sh[0];im=super().still(sh,T)
        if o.get('drop'):
            n=sh[3];cx,cy,a,b=sh[5];L=sh[1]-sh[0];g=cv2.cvtColor(im,6).astype('f4')/255;blue=n=='v7/france';lo,hi=((70,20,8),(255,150,70)) if blue else ((22,8,70),(70,60,255))
            duo=(np.array(lo,'f4')+(np.array(hi,'f4')-np.array(lo,'f4'))*np.clip(g*1.25,0,1)[...,None]).clip(0,255)
            k='bg3:'+n
            if k not in s.ph:s.ph[k]=cv2.cvtColor(s.mask(n),8)
            z=mix(a,b,u/L)*(1.03+.16*np.exp(-u/.06)+.03*ENV[int(T*60+.5)])
            C=lambda q,zz:edit10.R.crop(s,q,cx,cy,zz)
            m=C(s.ph[k],z)[...,:1].astype('f4')/255
            if u<.24:                                                                     # echo of the silhouette bursting outwards on the hit
                for r in(1,2):
                    e=C(s.ph[k],z*(1+.09*r*min(1,(u+.03)/.10)))[...,:1].astype('f4')/255*(.42/r)*(1-u/.24);duo=duo*(1-e)+np.array((235,240,248) if r==1 else hi,'f4')*e
            im=(duo*(1-m)+s.crop(s.photo(n),cx,cy,z)*m).clip(0,255).astype('u1')
        if o.get('bw'):im=cv2.convertScaleAbs(s.bw(im),alpha=1.15)
        return im
    def raw(s,T):
        sh=next(x for x in SHOTS if x[0]-1e-6<=T<x[1]-1e-6);o=sh[6]
        im=s.slide(sh,T) if sh[2]=='slide' else s.clip(sh,T) if sh[2]=='clip' else s.still(sh,T)
        e=ENV[int(T*60+.5)]
        if sh[2]=='clip' and e>.03:z=1+.028*e;im=cv2.warpAffine(im,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1)
        d=o['drop'] if isinstance(o.get('drop'),float) else sh[0] if o.get('drop') else None
        if d is not None and 0<=T-d+1e-6<.2:                                                # colour split on the drop, gone within 0.2 s
            q=(1-(T-d)/.2)**2;f=1+.022*q;c=lambda ch,z:cv2.warpAffine(ch,np.float32([[z,0,s.W*(1-z)/2],[0,z,s.H*(1-z)/2]]),(s.W,s.H),flags=1,borderMode=1)
            b,g,r=cv2.split(im);im=cv2.merge([c(b,1/f),g,c(r,f)])
        if o.get('pop'):
            im=im.copy()
            for n,x,y,w,h,t in END:
                if T<t-1e-6:continue
                k=('pp',n)
                if k not in s.ph:
                    p=s.photo(n);cx,cy,z={'rmcap':(.5,.42,1.15),'n/beret':(.5,.42,1.0),'v7/trophy':(.5,.2,1.1),'n/panther':(.42,.41,1.25)}[n];H0,W0=p.shape[:2];cw=min(W0,H0*w/h)/z;ch=cw*h/w;X=int(np.clip(cx*W0-cw/2,0,W0-cw));Y=int(np.clip(cy*H0-ch/2,0,H0-ch))
                    q=cv2.resize(p[Y:Y+int(ch),X:X+int(cw)],(round(w*s.S),round(h*s.S)),interpolation=3);s.ph[k]=(q,np.full(q.shape[:2],255,'u1'))
                e=1-(1-min(1,(T-t+.017)/.10))**3;im=s.put(im,s.ph[k],x,y,0,(.86+.14*e)*(1+.03*ENV[int(T*60+.5)]))
        return im
WARM=np.stack([np.interp(np.arange(256),[0,60,150,255],p) for p in([1,54,137,232],[1,58,148,248],[2,61,153,254])],-1).clip(0,255).astype('u1')[None]
edit10.R=R
if __name__=='__main__':
    src=open(H+'/../v10/edit10.py').read();exec(compile(src[src.index("if __name__"):],'main','exec'),dict(edit10.__dict__,__name__='__main__',sys=sys))
