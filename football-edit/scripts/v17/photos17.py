"""new pictures: 4:3 cut, enlarge with the same natural model as the clips, then lift light and colour (skin stays natural)"""
import cv2,numpy as np,onnxruntime as o
q=o.SessionOptions();q.intra_op_num_threads=2;G=o.InferenceSession('work/v17/m/general.onnx',q)
def up(im):
    x=np.ascontiguousarray(im[...,::-1].astype('f4').transpose(2,0,1)/255)[None];g=G.run(None,{'in':x})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255
    g=cv2.resize(g,(2240,1680),interpolation=3);return g*.75+cv2.resize(im,(2240,1680),interpolation=4).astype('f4')*.25
# name: file, crop x y w, blur before, mean brightness wanted, colour, shadow lift
T=dict(kit=('kit',0,250,1200,0,.33,1.0),money=('money',0,225,1200,0,.72,1.08),ride=('ride',0,300,736,0,.27,.92),capr=('capr',0,60,1080,1.0,.31,1.2),glove=('glove',0,330,1200,0,.27,1.25),
 jacket=('grid',548,60,524,2.3,.30,1.15),grill=('grid',548,590,524,2.3,.36,1.1),nemz=('nemz',0,0,1200,0,.36,1.0))
R=[]
for n,(f,x,y,w,bl,m,sat) in T.items():
    s=cv2.imread(f'input/photos/v17/{f}.jpg')
    if n=='nemz':s=cv2.copyMakeBorder(s,112,113,0,0,cv2.BORDER_REFLECT)
    c=s[y:y+round(w*.75),x:x+w]
    if bl:c=cv2.GaussianBlur(c,(0,0),bl)
    u=up(c).clip(0,255);l=u@np.array((.114,.587,.299));a,b=np.percentile(l,(.5,99.6));a*=0 if n=='money' else 1;v=((l-a*.8)/(b-a*.8)).clip(1e-4,1.2);g=1.
    for _ in range(12):g*=np.log(m)/np.log((v.clip(0,1)**g).mean())
    g=float(np.clip(g,.42,1.3));t=v**g;t=t*.85+.15*(t*t*(3-2*t.clip(0,1)));k=(t*255/np.maximum(l,3)).clip(0,6)[...,None];z=(u-a*.8*.6)*k                       # light on brightness only: hues stay
    L=z@np.array((.114,.587,.299));sk=1+(sat-1)*np.clip(1.4-np.ptp(z,axis=2)/170,0,1);z=L[...,None]+(z-L[...,None])*sk[...,None]                         # dull colours get more, strong ones do not burn
    z=z.clip(0,255).astype('f4');z+=(z-cv2.GaussianBlur(z,(0,0),1.6))*(.45 if not bl else .1);z=z.clip(0,255).astype('u1');z=(z*np.array((1.3,1,.84))).clip(0,255).astype('u1') if n=='nemz' else z;cv2.imwrite(f'work/v17/ph/{n}.jpg',z,[1,95])
    R.append(np.hstack([cv2.resize(c,(560,420),interpolation=3),cv2.resize(z,(560,420),interpolation=3)]));print(n,round(g,2),round(cv2.cvtColor(z,6).mean()/255,2))
cv2.imwrite('work/v17/sh/ph.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,8,2)]),[1,90])
