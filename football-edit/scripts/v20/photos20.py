"""every photo that is smaller than the screen: enlarged with the natural-image model instead of stretched. PART PARTS"""
import sys,os,cv2,numpy as np,onnxruntime as o
sys.path[:0]=['scripts/v19'];from timeline19 import P;import importlib
part,parts=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);q=o.SessionOptions();q.intra_op_num_threads=2;G=o.InferenceSession('work/v17/m/general.onnx',q)
import edit19 as e
S=sorted({v[0] for v in P.values() if v[0][:2]!='m/'})
for i,a in enumerate(S):
    if i%parts!=part:continue
    im=cv2.imread(e.edit12.path(a));h,w=im.shape[:2];cw=min(w,h*4/3);out='work/v20/ph/'+a.replace('/','_')+'.jpg'
    if cw>=1900 or os.path.exists(out):continue
    k=min(4,2100/cw);T=520;pad=16;big=np.zeros((h*4,w*4,3),'f4')
    for y in range(0,h,T):
        for x in range(0,w,T):
            y0,x0=max(0,y-pad),max(0,x-pad);c=im[y0:y+T+pad,x0:x+T+pad];g=G.run(None,{'in':np.ascontiguousarray(c[...,::-1].astype('f4').transpose(2,0,1)/255)[None]})[0][0].transpose(1,2,0)[...,::-1];t=big[y*4:(y+T)*4,x*4:(x+T)*4];t[:]=g[(y-y0)*4:,(x-x0)*4:][:t.shape[0],:t.shape[1]]
    W,H=round(w*k),round(h*k);g=cv2.resize(big.clip(0,1)*255,(W,H),interpolation=3);l=cv2.resize(im,(W,H),interpolation=4).astype('f4');y=g*.8+l*.2;y+=(y-cv2.GaussianBlur(y,(0,0),1.5))*.4
    cv2.imwrite(out,y.clip(0,255).astype('u1'),[1,95]);print(a,w,h,'->',W,H,flush=True)
