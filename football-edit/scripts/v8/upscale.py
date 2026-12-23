"""Real-ESRGAN x4 on CPU, only for pictures without a face (flag, Eiffel tower). upscale.py IN OUT"""
import ncnn,cv2,numpy as np,sys,time
n=ncnn.Net();n.opt.num_threads=2;n.load_param('work/v8/sr/models/realesrgan-x4plus.param');n.load_model('work/v8/sr/models/realesrgan-x4plus.bin')
im=cv2.imread(sys.argv[1])[...,::-1];h,w=im.shape[:2];p=12;t=180;O=np.zeros((h*4,w*4,3),'f4');I=np.pad(im,((p,p),(p,p),(0,0)),'reflect').astype('f4')/255;t0=time.time()
for y in range(0,h,t):
    for x in range(0,w,t):
        a,b=min(t,h-y),min(t,w-x);q=np.ascontiguousarray(I[y:y+a+2*p,x:x+b+2*p].transpose(2,0,1))
        e=n.create_extractor();e.input('data',ncnn.Mat(q).clone());o=np.array(e.extract('output')[1]).transpose(1,2,0);O[y*4:(y+a)*4,x*4:(x+b)*4]=o[p*4:(p+a)*4,p*4:(p+b)*4]
    print(y,round(time.time()-t0),flush=True)
O=(O.clip(0,1)*255)
b=cv2.resize(im,(w*4,h*4),interpolation=cv2.INTER_LANCZOS4).astype('f4');O=.85*O+.15*b                 # keep a little of the original texture
cv2.imwrite(sys.argv[2],cv2.resize(O.clip(0,255).astype('u1')[...,::-1],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,96])
