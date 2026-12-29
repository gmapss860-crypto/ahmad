"""the two new pictures: same enlarger, warm paper tint"""
import cv2,numpy as np,onnxruntime as o
q=o.SessionOptions();q.intra_op_num_threads=2;G=o.InferenceSession('work/v17/m/general.onnx',q)
for n,f,k in(('boot','boot',.75),('poster2','poster_new',.45)):
    c=cv2.imread(f'input/photos/v17/{f}.jpg');h=min(c.shape[0],877);c=c[:h];c=c[:,4:];w=min(c.shape[1],int(h*4/3));c=c[:round(w*.75),:w];big=np.zeros((c.shape[0]*4,w*4,3),'f4')
    for y in range(0,c.shape[0],440):
        for x in range(0,w,600):
            y0,x0=max(0,y-16),max(0,x-16);b=c[y0:y+456,x0:x+616];g=G.run(None,{'in':np.ascontiguousarray(b[...,::-1].astype('f4').transpose(2,0,1)/255)[None]})[0][0].transpose(1,2,0)[...,::-1];t=big[y*4:(y+440)*4,x*4:(x+600)*4];t[:]=g[(y-y0)*4:,(x-x0)*4:][:t.shape[0],:t.shape[1]]
    g=cv2.resize(big.clip(0,1)*255,(2240,1680),interpolation=3)*k+cv2.resize(c,(2240,1680),interpolation=4).astype('f4')*(1-k)
    lift=(g/255)**.86*255 if n=='boot' else (g/255)**.92*255
    cv2.imwrite(f'work/v17/ph/{n}.jpg',(lift*np.array((.80,.90,.96))).clip(0,255).astype('u1'),[1,95]);print(n)
