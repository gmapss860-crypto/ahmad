"""Textures for the effect test: background plates (inpaint behind the player), painted stadium, clip frames, head track."""
import cv2,numpy as np,json,os,subprocess,glob
S='work/fx/src/';C='work/fx/cut/';O='work/fx/web/a/';os.makedirs(O,exist_ok=True)
def lift(im,t):
    f=im[...,:3].astype('f4')/255;l=f.mean();g=np.clip(np.log(t)/np.log(max(l,.02)),.62,1.15);f=f**g
    m=f.mean(2,keepdims=True);f=m+(f-m)*1.08;return (f.clip(0,1)*255).astype('u1')
def plate(n):
    im=cv2.imread(S+n+'.png');a=cv2.imread(C+n+'.png',-1)[...,3];h,w=a.shape;k=360/max(h,w)
    s=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);m=cv2.dilate((cv2.resize(a,(s.shape[1],s.shape[0]))>12).astype('u1'),np.ones((9,9)))
    p=cv2.inpaint(s,m,5,cv2.INPAINT_TELEA);p=cv2.GaussianBlur(cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),w/90)
    keep=cv2.GaussianBlur(1-cv2.dilate((a>12).astype('f4'),np.ones((25,25))),(0,0),12)[...,None];r=(im*keep+p*(1-keep)).astype('u1');return cv2.GaussianBlur(r,(0,0),w/130)
if os.path.exists('work/prep/S5.png'):
    s5=cv2.imread('work/prep/S5.png');print('S5',s5.shape,cv2.imread(S+'cream.png').shape)
    if s5.shape==cv2.imread(S+'cream.png').shape:
        cv2.imwrite(S+'cream.png',s5);c=cv2.imread(C+'cream.png',-1);c[...,:3]=s5;cv2.imwrite(C+'cream.png',c)
P={}
for n,t in dict(trophy=.44,cream=.42,shush=.36).items():
    P[n]=plate(n);cv2.imwrite(O+n+'_bg.jpg',lift(P[n],t*.9),[1,94])
    c=cv2.imread(C+n+'.png',-1);src=cv2.imread(S+n+'.png');full=lift(src,t);cv2.imwrite(O+n+'.jpg',full,[1,96])
    cv2.imwrite(O+n+'_cut.png',np.dstack([full,c[...,3]]))
for n,t in dict(side=.36,look=.36,action=.42,down=.42,france=.40,wave=.40,palace=.36,street2=.32,cele=.42,pshush=.40).items():
    im=cv2.imread(S+n+'.png');h,w=im.shape[:2]
    if n=='pshush':im=im[:int(h*.88)]
    cv2.imwrite(O+n+'.jpg',lift(im,t),[1,95])
# painted stadium: Kuwahara on the photo's own background
w0=cv2.imread(S+'wave.png');p=cv2.resize(w0[300:860,1290:1742],(900,1116),interpolation=cv2.INTER_CUBIC);f=p.astype('f4');r=7;best=None;bv=None
for dy in(-r,0):
    for dx in(-r,0):
        an=(r-(dx+r),r-(dy+r)) if 0 else (-dx,-dy)
        m=cv2.boxFilter(f,-1,(r+1,r+1),anchor=an);v=(cv2.boxFilter(f*f,-1,(r+1,r+1),anchor=an)-m*m).sum(2)
        if best is None:best,bv=m,v
        else:
            q=v<bv;best=np.where(q[...,None],m,best);bv=np.where(q,v,bv)
rng=np.random.default_rng(17);n=cv2.GaussianBlur(rng.normal(size=best.shape[:2]).astype('f4'),(0,0),sigmaX=9,sigmaY=1.3);n/=n.std()
o=lift(best.clip(0,255).astype('u1'),.50).astype('f4')+n[...,None]*4
cv2.imwrite(O+'paint.jpg',cv2.resize(o.clip(0,255).astype('u1'),(1800,2232),interpolation=cv2.INTER_CUBIC),[1,94])
aw=cv2.bilateralFilter(cv2.resize(w0[300:860,1290:1605],(1080,1920),interpolation=cv2.INTER_LANCZOS4),9,30,9);cv2.imwrite(O+'wave_art.jpg',lift(aw,.5),[1,94])
# clip frames + head track (template matching on real footage)
T={}
for n,f,ss,N,box in(('c1','c1.mov',0.1,112,(800,140,210,270)),('c4','c4.mov',0.0,90,(400,30,480,560))):
    for q in glob.glob(O+n+'_*.jpg'):os.remove(q)
    subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i','work/u/'+f,'-frames:v',str(N),'-q:v','2','-start_number','0',O+n+'_%03d.jpg'],check=True)
    F=sorted(glob.glob(O+n+'_*.jpg'));g=np.clip(np.log(.40)/np.log(np.mean([cv2.imread(x).mean() for x in F[::20]])/255),.6,1.1);T[n]=dict(n=len(F))
    x0,y0,bw,bh=box;prev=cv2.imread(F[0],0);tr=[]
    pts=cv2.goodFeaturesToTrack(prev[y0:y0+bh,x0:x0+bw],60,.01,8)+np.array([[x0,y0]],'f4');pts=pts.astype('f4');cx,cy=x0+bw/2,y0+bh/2
    for x in F:
        cur=cv2.imread(x,0);q,ok,_=cv2.calcOpticalFlowPyrLK(prev,cur,pts,None,winSize=(31,31));k=ok[:,0]==1
        d=np.median((q-pts)[k,0],0) if k.any() else (0,0);cx+=float(d[0]);cy+=float(d[1]);tr.append([round(cx,1),round(cy,1)])
        prev=cur;x1,y1=int(max(cx-bw/2,0)),int(max(cy-bh/2,0));pts=cv2.goodFeaturesToTrack(cur[y1:y1+bh,x1:x1+bw],60,.01,8);pts=(pts+np.array([[x1,y1]],'f4')).astype('f4')
    T[n].update(track=tr,bw=bw,bh=bh)
    for x in F:
        im=cv2.imread(x).astype('f4')/255;cv2.imwrite(x,((im**g).clip(0,1)*255).astype('u1'),[1,93])
json.dump(T,open(O+'clips.json','w'));print([(k,v['track'][::25]) for k,v in T.items()])
a=cv2.imread(C+'action.png',-1)[...,3];nn,L,st,_=cv2.connectedComponentsWithStats((a>90).astype('u1'));i=[k for k in range(1,nn) if st[k,0]<900 and st[k,4]>3000];print(st)
m=(L==i[0]).astype('u1');c=max(cv2.findContours(cv2.dilate(m,np.ones((15,15))),0,2)[0],key=len)[:,0,:];json.dump(c[::14].tolist(),open(O+'outline.json','w'))
