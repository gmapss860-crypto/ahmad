"""Local cut-outs (masking only, no generation). cut.py MODEL OUTDIR files..."""
import sys,os,numpy as np,cv2,onnxruntime as ort
m,out,*F=sys.argv[1:]; o=ort.SessionOptions();o.intra_op_num_threads=4;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(m,o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name;b='birefnet' in m
for f in F:
    im=cv2.imread(f);x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255
    x=(x-[.485,.456,.406])/[.229,.224,.225] if b else x-.5
    y=s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze()
    y=1/(1+np.exp(-np.clip(y,-30,30))) if b else (y-y.min())/(y.max()-y.min()+1e-6)
    a=cv2.resize(y.astype('f4'),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
    a=np.clip((a-.08)/.84,0,1)
    cv2.imwrite(f'{out}/{os.path.basename(f)[:-4]}.png',np.dstack([im,(a*255).astype('u1')]));print(f,round(float(a.mean()),3),flush=True)
