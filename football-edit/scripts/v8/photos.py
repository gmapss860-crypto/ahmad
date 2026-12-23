"""Olise pictures: no AI. Crop the grid covers, remove JPEG blocks lightly, enlarge 2x (Lanczos), restrained sharpening."""
import cv2,glob,numpy as np
U='/root/.claude/uploads/3aa89f04-4842-5de2-9c93-04daa4cbaa2e/'
def go(n,im,k=2.):
    im=cv2.bilateralFilter(im,5,9,2);im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),1.6*k/2);im=cv2.addWeighted(im,1.45,b,-.45,0);cv2.imwrite(f'work/v8/ph/{n}.jpg',im,[1,95]);print(n,im.shape[:2])
rd=lambda f:cv2.imread(glob.glob(U+f+'*')[0])
for n,f in dict(poster='80172a48',boot='9cff098a',shirt='fc408b53',cream='bd410872',side='59a62eed',front='cec51d92').items():go(n,rd(f))
for n,f,q in(('rmcap','cd06f7bd',0),('rmshot','cd06f7bd',1),('rmknee','cd06f7bd',2),('rmpotm','cd06f7bd',3),('mutl','0d6919e2',0),('mutr','0d6919e2',1),('mubl','0d6919e2',2),('mubr','0d6919e2',3),
 ('kocoat','dd6f4f0c',0),('koshush','dd6f4f0c',1),('komask','dd6f4f0c',3),('brbeanie','d33d998d',0),('brgoal','d33d998d',1),('brhood','d33d998d',3),('psscarf','24638daa',0),('psslide','24638daa',1),('psdrib','24638daa',2),('wotemple','e887e448',0),('wosmile','e887e448',1),('woshot','e887e448',2),('wofans','e887e448',3)):
    im=rd(f);h,w=im.shape[:2];X,Y=w//2,h//2;g=round(h*.082);m=max(3,w//320);x0,x1=((m,X-m) if q%2==0 else (X+m,w-m));y0,y1=((0,Y-g) if q<2 else (Y+g,h));go(n,im[y0:y1,x0:x1],2. if w<1200 else 1.4)
