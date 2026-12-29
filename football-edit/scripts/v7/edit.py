"""v7 renderer: edit.py OUT SCALE FPS PART PARTS | edit.py sheet SCALE T... | edit.py cards SCALE"""
import cv2,numpy as np,sys,os,subprocess,json,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(__file__));from timeline import SHOTS,D
cv2.setNumThreads(1)
ROOT=os.path.abspath(os.path.dirname(__file__)+'/../..');os.chdir(ROOT)
cl=lambda x,a=0.,b=1.:min(b,max(a,x));mix=lambda a,b,t:a+(b-a)*t
out=lambda x,p=4:1-(1-cl(x))**p
io=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(cl(x))
back=lambda x,s=1.5:(lambda x:1+(s+1)*(x-1)**3+s*(x-1)**2)(cl(x))
FONT='assets/fonts/Anton-Regular.ttf'
class R:
    def __init__(s,S,fps):
        s.S=S;s.W=round(1080*S);s.H=round(1920*S);s.fps=fps;s.cap={};s.ph={};s.g={};s.seq={};s.grid=None;s.wid=s.widget()
    # ---- sources
    def src(s,n,t):
        """frame at time t; sequential cache"""
        if n not in s.cap or s.cap[n][0] is None:
            c=cv2.VideoCapture('work/u/'+n);s.cap[n]=[c,c.get(cv2.CAP_PROP_FPS),-1,None,int(c.get(cv2.CAP_PROP_FRAME_COUNT))]
        q=s.cap[n];i=min(q[4]-1,max(0,int(t*q[1]+.5)))
        if i==q[2]:return q[3]
        if i<q[2] or i>q[2]+90 or q[2]<0:
            q[0].set(cv2.CAP_PROP_POS_FRAMES,i);q[2]=i-1
        while q[2]<i:
            ok,f=q[0].read()
            if not ok:break
            q[2]+=1;q[3]=f
        return q[3]
    def smooth(s,n,ts,lo,hi):
        """frame at any time: drop duplicated frames, then move the nearest real frame along the measured motion.
        One source picture per result (never a mix of two), and no movement where the motion estimate is unsure."""
        k=(n,round(lo,3),round(hi,3))
        if k not in s.seq:
            if len(s.seq)>5:s.seq.clear()
            c=cv2.VideoCapture('work/u/'+n);fps=c.get(cv2.CAP_PROP_FPS);a=max(0,int(lo*fps)-4);c.set(cv2.CAP_PROP_POS_FRAMES,a);F=[];L=[]
            for i in range(a,int(hi*fps)+7):
                ok,f=c.read()
                if not ok:break
                F.append(f);L.append(cv2.resize(cv2.cvtColor(f,6),(160,90),interpolation=cv2.INTER_AREA).astype('f4'))
            d=np.array([np.abs(L[i]-L[i-1]).mean() for i in range(1,len(L))]);th=max(.3*np.percentile(d,80),.25);U=[0]+[i for i in range(1,len(F)) if d[i-1]>th]
            t=np.array([(a+i)/fps for i in U]);
            if len(t)>4:t[1:-1]=(t[:-2]+2*t[1:-1]+t[2:])/4
            s.seq[k]=([F[i] for i in U],t,[L[i] for i in U],{})
        F,t,L,W=s.seq[k];j=int(np.clip(np.searchsorted(t,ts,'right')-1,0,len(F)-1));s.cap.setdefault(n,[None,0,0,F[0],0])
        if j>=len(F)-1 or np.abs(L[j]-L[j+1]).mean()>30:return F[j]
        u=float(np.clip((ts-t[j])/max(1e-6,t[j+1]-t[j]),0,1))
        if u<.04:return F[j]
        if u>.96:return F[j+1]
        if j not in W:
            W.clear();q=.5 if F[j].shape[0]<900 else 1/3;g=[cv2.cvtColor(cv2.resize(F[i],None,fx=q,fy=q,interpolation=cv2.INTER_AREA),6) for i in(j,j+1)]
            D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=D.calc(g[0],g[1],None);b=D.calc(g[1],g[0],None);h,w=g[0].shape;yy,xx=np.mgrid[0:h,0:w].astype('f4')
            def conf(f,b,A,B):
                X,Y=xx+f[...,0],yy+f[...,1];r=cv2.remap(b,X,Y,1);e=np.hypot(f[...,0]+r[...,0],f[...,1]+r[...,1]);p=np.abs(A.astype('f4')-cv2.remap(B,X,Y,1).astype('f4'))
                ok=((e<1.5+.12*np.hypot(f[...,0],f[...,1]))&(cv2.blur(p,(5,5))<22)).astype('f4');return cv2.GaussianBlur(cv2.erode(ok,np.ones((5,5))),(0,0),4)
            H,Z=F[j].shape[:2];W[j]=[cv2.resize(x*c[...,None],(Z,H))/q for x,c in((f,conf(f,b,g[0],g[1])),(b,conf(b,f,g[1],g[0])))]
        i,fl,v=(j,W[j][0],u) if u<.5 else (j+1,W[j][1],1-u);H,Z=F[i].shape[:2]
        if s.grid is None or s.grid[0].shape!=(H,Z):s.grid=np.mgrid[0:H,0:Z].astype('f4')
        return cv2.remap(F[i],s.grid[1]-fl[...,0]*v,s.grid[0]-fl[...,1]*v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def grade(s,im,key,tgt=.40,sat=1.05,con=.13):
        """one exposure per shot -> even, clean, bright; mild S curve and saturation"""
        if key not in s.g:
            l=cv2.cvtColor(cv2.resize(im,(160,284),interpolation=cv2.INTER_AREA),6).astype('f4')/255
            m=float(np.clip(l.mean(),.03,.9));g=float(np.clip(math.log(tgt)/math.log(m),.62,1.12))
            hi=float(np.percentile(l,99.5));lo=float(np.percentile(l,.5))*.7;x=np.clip((np.arange(256)/255-lo)/max(hi+.02-lo,.72),0,1)**g
            x=x*(1-con)+con*(x*x*(3-2*x));s.g[key]=(x*255).clip(0,255).astype('u1')
        im=cv2.LUT(im,s.g[key]);b,g_,r=cv2.split(im);g_=cv2.subtract(g_,cv2.convertScaleAbs(cv2.subtract(g_,cv2.max(b,r)),alpha=.26));r=cv2.subtract(r,cv2.convertScaleAbs(cv2.subtract(r,cv2.max(b,g_)),alpha=.10));im=cv2.merge([b,g_,r]);y=cv2.cvtColor(cv2.cvtColor(im,6),8);return cv2.addWeighted(im,sat,y,1-sat,0)
    def crop(s,im,cx,cy,z,dx=0,dy=0,rot=0,interp=cv2.INTER_CUBIC):
        h,w=im.shape[:2];sh=h/z;sw=sh*9/16
        if sw>w:sw=w;sh=sw*16/9
        x=cl(cx*w-sw/2,0,w-sw);y=cl(cy*h-sh/2,0,h-sh);k=s.W/sw
        M=np.float32([[k,0,-(x+.5)*k+.5+dx*s.S],[0,k,-(y+.5)*k+.5+dy*s.S]]);s.last=(x,y,k)
        o=cv2.warpAffine(im,M,(s.W,s.H),flags=interp,borderMode=cv2.BORDER_REPLICATE)
        r=max(1.0,k*.55);b=cv2.GaussianBlur(o,(0,0),r);return cv2.addWeighted(o,1.55,b,-.55,0)
    def photo(s,n):
        if n not in s.ph:s.ph[n]=cv2.imread(f'work/fx/web/a/{n}.jpg')
        return s.ph[n]
    def clip(s,sh,T):
        T0,T1,_,n,keys,crop,o=sh;ts=float(np.interp(T,*zip(*keys)))
        cx=float(np.interp(ts,*zip(*crop)))
        z=o.get('z',1)*(1+.03*cl((T-T0)/(T1-T0)))
        if 'punch' in o and T>=o['punch']:z*=1+.07*math.exp(-(T-o['punch'])/.13)
        dx=dy=0
        if 'shake' in o and T>=o['shake']:
            a=16*math.exp(-(T-o['shake'])/.12);dx=a*math.sin((T-o['shake'])*75);dy=a*math.cos((T-o['shake'])*62);z*=1+.05*math.exp(-(T-o['shake'])/.13)
        f=s.src(n,ts) if o.get('raw') else s.smooth(n,ts,keys[0][1],keys[-1][1]);im=s.grade(s.crop(f,cx,o.get('cy',.5),z,dx,dy),(T0,n))
        b=o.get('bw')
        if b and b[0]<=T<b[1]:im=s.bw(im)
        if 'inv' in o and o['inv']<=T<o['inv']+.034:im=255-s.bw(im)
        return im
    def bw(s,im):
        g=cv2.cvtColor(im,6).astype('f4')/255;g=g*.72+.28*(g*g*(3-2*g));return cv2.cvtColor((g*255).astype('u1'),8)
    # ---- graphics
    def card(s,cv,im,cx,cy,w,h,rot,sc=1,b=10,cam=(540,960,1),crop=(.5,.5),z=1,sh=.35):
        """photo card with white border, drawn once with the final transform (sharp)"""
        if sc<=.01:return
        ih,iw=im.shape[:2];ch=ih/z;cw=ch*w/h
        if cw>iw:cw=iw;ch=cw*h/w
        x=cl(crop[0]*iw-cw/2,0,iw-cw);y=cl(crop[1]*ih-ch/2,0,ih-ch)
        k=cam[2]*sc*s.S;X=((cx-cam[0])*cam[2]+540)*s.S;Y=((cy-cam[1])*cam[2]+960)*s.S;a=math.radians(rot);c,q=math.cos(a)*k,math.sin(a)*k
        P=lambda u,v:(X+c*u-q*v,Y+q*u+c*v)
        def poly(g,dx=0,dy=0):return np.array([P(-w/2-g+dx,-h/2-g+dy),P(w/2+g+dx,-h/2-g+dy),P(w/2+g+dx,h/2+g+dy),P(-w/2-g+dx,h/2+g+dy)])
        if sh:
            q4=(4*.25);m=np.zeros((s.H//4+1,s.W//4+1),'f4');cv2.fillConvexPoly(m,np.round(poly(b,8,16)/4*16).astype('i4'),1.,cv2.LINE_AA,4)
            m=cv2.GaussianBlur(m,(0,0),max(1,5*k));m=cv2.resize(m,(s.W,s.H));cv[:]=(cv*(1-sh*m[...,None])).astype('u1')
        cv2.fillConvexPoly(cv,np.round(poly(b)*16).astype('i4'),(244,248,250),cv2.LINE_AA,4)
        A=cv2.getAffineTransform(np.float32([[x,y],[x+cw,y],[x,y+ch]]),np.float32([P(-w/2,-h/2),P(w/2,-h/2),P(-w/2,h/2)]))
        o=cv2.warpAffine(im,A,(s.W,s.H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        m=np.zeros((s.H,s.W),'u1');cv2.fillConvexPoly(m,np.round(poly(0)*16).astype('i4'),255,cv2.LINE_AA,4)
        ys=np.flatnonzero(m.any(1));xs=np.flatnonzero(m.any(0))
        if len(ys)==0:return
        sl=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];a=m[sl][...,None].astype('f4')/255;cv[sl]=(cv[sl]*(1-a)+o[sl]*a+.5).astype('u1')
    def still(s,n,t,tag):
        k=(n,t)
        if k not in s.ph:
            s.ph[k]=s.grade(s.src(n,t).copy(),('st',)+k,.42)
        return s.ph[k]
    def collage(s,sh,T):
        """reference 3: uneven, overlapping; one picture per 0.2 s, then the camera dives into the street portrait"""
        t=T-14.4;cv=np.full((s.H,s.W,3),(238,243,245),'u1')
        P=s.photo;L=[(0,lambda:s.still('n1.mp4',44.9,0),330,1700,760,600,-2,(.52,.5),1.12),(.2,lambda:P('trophy'),310,470,480,600,-3,(.5,.3),1.35),
         (.4,lambda:P('france'),785,400,520,420,2.5,(.42,.4),1.15),(.6,lambda:P('street2'),420,1050,500,640,2,(.5,.42),1.1),
         (.8,lambda:s.still('n1.mp4',41.3,0),800,830,520,400,-2,(.47,.6),1.1),(1.0,lambda:P('side'),835,1290,430,520,-3,(.47,.5),1)]
        q=io((t-1.12)/.48);cam=(mix(540,420,q),mix(960,1050,q),mix(1.0+.05*t,3.02,q))
        L2=[l for l in L if l[0]!=.6]+[l for l in L if l[0]==.6] if t>1.1 else L
        for t0,f,x,y,w,h,r,c,z in L2:
            if t>=t0-1e-6:
                u=back((t-t0+.012)/.17,1.7);s.card(cv,f(),x,y,w,h,r*(1-q)+ (1-u)*8,.55+.45*u,cam=cam,crop=c,z=z)
        return cv
    def bands(s,sh,T):
        """three diagonal strips, each with its own running clip, opening on 35.2 / 35.4 / 35.6"""
        t=T-35.2;cv=s.last_im.copy() if getattr(s,'last_im',None) is not None and 0 else np.zeros((s.H,s.W,3),'u1')
        base=s.clip((34.6,36.0,'clip','n1.mp4',[(34.6,10.62),(36.0,12.0)],[(10.5,.47),(11.3,.45),(12,.44)],dict(z=1.0)),T);cv[:]=base
        def seg(n,k,c,o,tag):return s.clip((35.2+tag,36.0,'clip',n,k,c,o),T)
        B=[(0,'c7.mov',[(35.2,17.0),(36,17.9)],[(16.9,.49),(18,.53)],dict(z=1.0),-60,650,1,.35),
           (.2,'n1.mp4',[(35.4,36.55),(36,37.1)],[(36.5,.5),(37.1,.5)],dict(z=1.3,cy=.40),650,1330,-1,.19),
           (.4,'c8.mov',[(35.6,2.0),(36,2.45)],[(2,.43),(2.5,.44)],dict(z=1.35,cy=.4),1330,2000,1,.31)]
        for t0,n,k,c,o,y0,y1,d,fy in B:
            if t<t0-1e-6:continue
            e=out((t-t0+.012)/.2,4);h=y1-y0;off=(1-e)*1080*d
            im=seg(n,k,c,o,t0);mid=(y0+y1)/2
            M=np.float32([[1,0,off*s.S],[0,1,mid*s.S-(fy*s.cap[n][3].shape[0]-s.last[1])*s.last[2]]]);im=cv2.warpAffine(im,M,(s.W,s.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            sl=170;Q=np.array([(0+off,y0+sl/2),(1080+off,y0-sl/2),(1080+off,y1-sl/2),(0+off,y1+sl/2)])*s.S
            m=np.zeros((s.H,s.W),'u1');cv2.fillConvexPoly(m,np.round(Q*16).astype('i4'),255,cv2.LINE_AA,4);a=m[...,None].astype('f4')/255
            cv[:]=(cv*(1-a)+im*a+.5).astype('u1')
            for u,v in((Q[0],Q[1]),(Q[3],Q[2])):cv2.line(cv,tuple(np.round(u*16).astype(int).tolist()),tuple(np.round(v*16).astype(int).tolist()),(250,250,250),max(1,round(9*s.S)),cv2.LINE_AA,4)
        return cv
    def key(s,f):
        """grass key: the player is the only large non-green blob under the centre"""
        b,g,r=[f[...,i].astype('f4') for i in range(3)];d=g-np.maximum(r,b);a=1-np.clip((d-6)/26,0,1)
        a=cv2.GaussianBlur(a,(0,0),.7);n,L,st,c=cv2.connectedComponentsWithStats((a>.5).astype('u1'));i=1+int(np.argmax(st[1:,4]));m=cv2.dilate((L==i).astype('u1'),np.ones((7,7),'u1'));a=a*m;a[-5:]=0;a[:3]=0
        # close small holes inside the shirt
        inv=(a<.5).astype('u1');n,L,st,_=cv2.connectedComponentsWithStats(inv);
        for j in range(1,n):
            if st[j,4]<260 and st[j,1]+st[j,3]<700:a[L==j]=1
        f=f.copy();f[...,1]=np.minimum(f[...,1],np.maximum(f[...,0],f[...,2])*1.02+4).astype('u1');return f,a
    def brk(s,sh,T):
        """Frame Break on real footage: arms stay in the frame until 12.8, then burst out of it"""
        t=T-12.2;ts=float(np.interp(T,*zip(*sh[4])))
        if 'brkbg' not in s.ph:
            im=Image.new('RGB',(s.W,s.H),(196,22,46));d=ImageDraw.Draw(im);f=ImageFont.truetype(FONT,round(560*s.S))
            for i in range(4):d.text((round((540+(-70 if i%2 else 70))*s.S),round((150+i*540)*s.S)),'OLISE',font=f,fill=(166,10,32),anchor='mm')
            s.ph['brkbg']=np.asarray(im)[...,::-1].copy()
        cv=s.ph['brkbg'].copy();f=s.smooth('n1.mp4',ts,16.98,18.4);g=s.grade(f,('brk',),.42);kf,a=s.key(f);kg=s.grade(kf,('brk',),.42)
        cx=float(np.interp(ts,[16.98,17.25,17.75,18.25,18.45],[.48,.48,.545,.505,.50]))*1280
        e=back((t+.02)/.28,1.4);u=io((t-.5)/.16);pop=1+.05*math.exp(-(t-.6)/.12) if t>=.6 else 1
        k=mix(1.5,1.05,u)*pop*(1+.03*t)*mix(.85,1,e);cw,ch=mix(860,640,u)*pop*mix(.85,1,e),mix(1060,735,u)*pop*mix(.85,1,e);Y=880;rot=mix(-7,-2,e)+2.5*t
        bot=Y+ch/2;ty=bot-720*k
        a0=math.radians(rot)
        def RT(p):
            p=np.asarray(p,'f8')-(540,Y);c,q=math.cos(a0),math.sin(a0);return(np.stack([p[:,0]*c-p[:,1]*q,p[:,0]*q+p[:,1]*c],1)+(540,Y))*s.S
        rc=lambda b:RT([(540-cw/2-b,Y-ch/2-b),(540+cw/2+b,Y-ch/2-b),(540+cw/2+b,bot+b),(540-cw/2-b,bot+b)])
        m=np.zeros((s.H//4,s.W//4),'f4');cv2.fillConvexPoly(m,np.round((rc(20)+np.array([10,30])*s.S)/4*16).astype('i4'),1.,cv2.LINE_AA,4);m=cv2.resize(cv2.GaussianBlur(m,(0,0),max(1,9*s.S)),(s.W,s.H))[...,None];cv[:]=(cv*(1-.42*m)).astype('u1')
        cv2.fillConvexPoly(cv,np.round(rc(20)*16).astype('i4'),(244,248,250),cv2.LINE_AA,4)
        A=cv2.getAffineTransform(np.float32([[cx,0],[cx+100,0],[cx,100]]),np.float32(RT([(540,ty),(540+100*k,ty),(540,ty+100*k)])))
        im=cv2.warpAffine(g,A,(s.W,s.H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);b=cv2.GaussianBlur(im,(0,0),max(1,k*s.S*.55));im=cv2.addWeighted(im,1.5,b,-.5,0)
        mk=np.zeros((s.H,s.W),'u1');cv2.fillConvexPoly(mk,np.round(rc(0)*16).astype('i4'),255,cv2.LINE_AA,4);mk=mk[...,None].astype('f4')/255;cv[:]=(cv*(1-mk)+im*mk+.5).astype('u1')
        if u>0:
            pk=cv2.warpAffine(kg,A,(s.W,s.H),flags=cv2.INTER_CUBIC);b=cv2.GaussianBlur(pk,(0,0),max(1,k*s.S*.55));pk=cv2.addWeighted(pk,1.5,b,-.5,0)
            pa=cv2.warpAffine(a,A,(s.W,s.H),flags=cv2.INTER_CUBIC);pa=np.clip((pa-.35)/.4,0,1)
            yl=np.zeros((s.H,s.W),'u1');cv2.fillConvexPoly(yl,np.round(RT([(-600,-900),(1700,-900),(1700,bot),(-600,bot)])*16).astype('i4'),1,cv2.LINE_AA,4);pa=pa*yl*u
            sa=cv2.GaussianBlur(np.roll(pa,(round(22*s.S),round(12*s.S)),(0,1)),(0,0),12*s.S)*(1-mk[...,0]);cv[:]=(cv*(1-.4*sa[...,None])).astype('u1')
            pa=pa[...,None];cv[:]=(cv*(1-pa)+pk*pa+.5).astype('u1')
        return cv
    def fximg(s,n,t):
        i=int(round(t*s.fps));p=f'work/v7/fx/{n}_{s.H}/{i+10000}.jpg';im=cv2.imread(p)
        if im is None:raise SystemExit('missing '+p)
        return im
    # ---- permanent Spotify card: rendered 2x over the output size, vector shapes and type
    def widget(s):
        Q=2;Z=1.2;K=s.S*Q*Z;w,h=760,400;im=Image.new('RGBA',(round(w*K),round(h*K)),(0,0,0,0));yy,xx=np.mgrid[0:im.height,0:im.width].astype('f4')
        g=np.clip(1-np.sqrt(((xx/K-150)/500)**2+((yy/K-250)/235)**2),0,1)**1.15;im.putalpha(Image.fromarray((g*190).astype('u1')))
        d=ImageDraw.Draw(im);W=(252,250,246,255);ox,oy=42,84;F=lambda p,z:ImageFont.truetype(p,round(z*K))
        IB='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
        # Spotify mark (vector, rasterised large)
        n=round(52*K);mk=Image.open('assets/spotify_mark.png').convert('RGBA').resize((n,n),Image.LANCZOS);im.alpha_composite(mk,(round(ox*K),round((oy-1)*K)));d=ImageDraw.Draw(im)
        d.text(((ox+63)*K,(oy+25)*K),'Spotify',font=F(IB,37),fill=W,anchor='lm')
        n=round(158*K);cov=Image.open('work/v7/cover.png').convert('RGB').resize((n,n),Image.LANCZOS)
        x,y=round(ox*K),round((oy+68)*K);sh=Image.new('RGBA',im.size,(0,0,0,0));sh.paste((0,0,0,150),(x,y+round(6*K),x+n,y+n+round(6*K)));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8*K)))
        im.paste(cov,(x,y));d=ImageDraw.Draw(im);tx=(ox+182)*K
        d.text((tx,(oy+126)*K),'NOW PLAYING',font=F(IB,31),fill=W,anchor='lm')
        f=ImageFont.truetype('assets/fonts/PlayfairDisplay[wght].ttf',round(38*K));f.set_variation_by_axes([600]);X=tx
        for ch in 'NEMZZZ':d.text((X,(oy+175)*K),ch,font=f,fill=W,anchor='lm');X+=f.getlength(ch)+3.2*K
        im=im.resize((round(w*s.S*Z),round(h*s.S*Z)),Image.LANCZOS);a=np.asarray(im).astype('f4')
        return a[...,2::-1],a[...,3:]/255
    def put_widget(s,im):
        c,a=s.wid;y=s.H-c.shape[0];r=im[y:,:c.shape[1]];im[y:,:c.shape[1]]=(r*(1-a)+c*a+.5).clip(0,255).astype('u1');return im
    # ---- one frame
    def base(s,sh,T):
        k=sh[2]
        if k=='clip':return s.clip(sh,T)
        if k=='fx':return s.fximg(sh[3],T+sh[6].get('off',0) if sh[3]=='orbit' else T-sh[0])
        if k=='photo':
            cx,cy,z0,z1=sh[5];im=s.crop(s.photo(sh[3]),cx,cy,mix(z0,z1,out((T-sh[0])/(sh[1]-sh[0]),2)));return s.bw(im) if sh[6].get('bw') else im
        if k=='collage':return s.collage(sh,T)
        if k=='bands':return s.bands(sh,T)
        if k=='break':return s.brk(sh,T)
    def mblur(s,im,dx):
        n=max(3,int(abs(dx)*s.S*.9)|1);return cv2.blur(im,(n,1))
    def shift(s,im,dx):
        return cv2.warpAffine(im,np.float32([[1,0,dx*s.S],[0,1,0]]),(s.W,s.H),borderMode=cv2.BORDER_REFLECT)
    def frame(s,T,widget=True):
        T=T%D;i=next(j for j,x in enumerate(SHOTS) if x[0]-1e-6<=T<x[1]-1e-6);sh=SHOTS[i];im=s.base(sh,T);o=sh[6];rem=sh[1]-T;e=o.get('end')
        if e and e[:4]=='whip' and rem<.10:                       # leave fast, land on the hit
            d=-1 if e[4]=='L' else 1;v=(1-rem/.10)**2;im=s.mblur(s.shift(im,d*420*v),260*v+2)
        p=SHOTS[i-1][6].get('end') if i else None
        if p and p[:4]=='whip' and T-sh[0]<.12:
            d=-1 if p[4]=='L' else 1;v=(1-(T-sh[0])/.12)**2;im=s.mblur(s.shift(im,-d*300*v),200*v+2)
        if e=='split' and rem<.20:                                # reference 1: a line cuts the picture, halves slide apart
            nx=s.base(SHOTS[i+1],SHOTS[i+1][0]);u=1-rem/.20;ln=out(u/.4,3);q=io((u-.35)/.65)*s.H*.5;X=s.W//2;r=nx.copy();k=int(round(q))
            L,Rr=im[:,:X],im[:,X:];h=s.H
            k2=int(round(q*2));
            if k2<h:r[k2:,:X]=L[:h-k2];r[:h-k2,X:]=Rr[k2:]
            w=max(2,round(7*s.S));y=int(ln*h);r[:y,X-w//2:X-w//2+w]=(250,250,250);im=r
        if 'ov' in o or sh[0] in OV:
            n=o.get('ov') or OV[sh[0]];p=f'work/v7/fx/{n}_{s.H}/{int(round((T-sh[0])*s.fps))+10000}.png'
            q=cv2.imread(p,-1)
            if q is not None and q.shape[2]==4:
                a=q[...,3:].astype('f4')/255;im=(im*(1-a)+q[...,:3]*a+.5).clip(0,255).astype('u1')
        return s.put_widget(im) if widget else im
OV={18.6:'dgoal',32.0:'dduel'}
if __name__=='__main__':
    a=sys.argv
    if a[1]=='sheet':
        r=R(float(a[2]),60);L=[]
        for x in a[4:]:
            t=float(x);f=r.frame(t);f=cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA);cv2.putText(f,f'{t:.2f}',(4,20),0,.6,(0,255,255),2,cv2.LINE_AA);L.append(f)
        n=12;L+=[np.zeros_like(L[0])]*(-len(L)%n);cv2.imwrite(a[3],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,88])
    elif a[1]=='cards':                                            # exact first / last clip frames as textures for the orbit
        S=float(a[2]);r=R(S,60);os.makedirs('work/fx/web/a/k',exist_ok=True)
        cv2.imwrite('work/fx/web/a/k/wave.jpg',r.frame(3.2,False),[1,95])
        w=next(x for x in SHOTS if x[0]==36.0)
        for i in range(49):
            T=37.0+i/60;q=(36.0,37.0,'clip','n1.mp4',[(36.0,15.42),(38.0,17.48)],w[5],w[6])
            cv2.imwrite(f'work/fx/web/a/k/walk_{i:02d}.jpg',r.clip(q,min(T,37.44)),[1,94])
    else:
        o,S,fps,part,parts=a[1],float(a[2]),float(a[3]),int(a[4]),int(a[5]);r=R(S,fps);N=round(D*fps);A,B=N*part//parts,N*(part+1)//parts
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{r.W}x{r.H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','superfast','-crf','9','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{o}_{part}.mp4'],stdin=subprocess.PIPE)
        for i in range(A,B):p.stdin.write(r.frame(i/fps).tobytes())
        p.stdin.close();p.wait();print('part',part,B-A)
