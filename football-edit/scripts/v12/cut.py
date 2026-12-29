"""alpha masks of the player (technical masking only) -> work/v12/cut/NAME.png"""
import sys,cv2,numpy as np
from rembg import new_session,remove
S=new_session('isnet-general-use',providers=['CPUExecutionProvider'])
for n in sys.argv[1:]:
    p=n.split('/');f=f'work/fx/web/a/{p[1]}.jpg' if p[0]=='v7' else f'work/v11/ph/{p[1]}.jpg' if p[0]=='n' else f'work/v8/ph/{n}.jpg'
    a=cv2.imread(f);k=min(1,1600/max(a.shape[:2]));m=remove(cv2.resize(a,None,fx=k,fy=k,interpolation=3)[...,::-1],session=S,only_mask=True)
    cv2.imwrite(f'work/v12/cut/{p[-1]}.png',cv2.resize(m,a.shape[1::-1],interpolation=cv2.INTER_CUBIC));print(n,a.shape[:2],round(m.mean()/255,2))
