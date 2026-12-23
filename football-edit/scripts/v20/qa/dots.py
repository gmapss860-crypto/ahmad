import cv2,numpy as np
import sys;V=sys.argv[1]
c=cv2.VideoCapture(V);off=None;K=[];n=0;prev=None;bad=0;seen=0
def dots(f):
    b=f[834:848].astype(int);m=((b[...,2]>150)&(b[...,1]>120)&(b[...,0]<130)).any(0);x=np.flatnonzero(m)
    if not len(x):return []
    return [q.mean() for q in np.split(x,np.flatnonzero(np.diff(x)>2)+1) if 2<=len(q)<=9 and 8<q[0] and q[-1]<584]
while 1:
    o,f=c.read()
    if not o:break
    n+=1
    if n<60:continue
    w=f[796:832,300:590,0].astype('f4')
    D=dots(f)
    if off is None:
        off=float(np.flatnonzero(f[800:836,:,1].mean(0)>50)[0]);K=[[x-off,1] for x in D];prev=w;print('start',off,D);continue
    q=[]
    for d in range(-14,15):
        a=prev[:,max(0,d):290+min(0,d)];b=w[:,max(0,-d):290+min(0,-d)];q.append((np.abs(a-b).mean()+.004*abs(d),d))
    off-=min(q)[1];prev=w;r=[]
    for x in D:
        z=x-off;i=min(range(len(K)),key=lambda i:abs(K[i][0]-z))
        if abs(K[i][0]-z)<9:r.append((x-K[i][0]-off,i))
    if r:off+=float(np.median([a for a,_ in r]))
    for x in D:
        z=x-off;i=min(range(len(K)),key=lambda i:abs(K[i][0]-z))
        if abs(K[i][0]-z)<9:K[i][1]+=1
        elif 540<x<584 or z<K[-1][0]:K.append([z,1])
    seen=max(seen,(296-off))
    if n%600==0:print(n,'playhead',round((296-off)/76,2),len(K))
K=sorted(k for k in K if k[1]>40);t=[round(k[0]/76,2) for k in K];print(len(t),t);print('gaps',np.round(np.diff(t),2).tolist(),'end playhead',seen/76)
np.save('work/v20/ref/dots.npy',t)
