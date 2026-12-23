"""User's new pictures -> work/v11/ph. Only cropping and removal of the time sticker on the London picture (sky). usage: photos.py UPLOAD_DIR"""
import cv2,sys,numpy as np
U=sys.argv[1]+'/';O='work/v11/ph/'
for n,f in dict(arena='784b1cdb-image.jpg',f1='413f45a2-image.png',panther='e078b9f8-image.jpg',beret='c700a917-image.jpg',control='51c94ee5-image.jpg',medal='7da2c1b2-image.jpg',tricolor='e71c6262-image.jpg').items():
    a=cv2.imread(U+f);print(n,a.shape[:2]);cv2.imwrite(O+n+'.jpg',a,[1,97])
a=cv2.imread(U+'30df07ca-image.jpg');m=np.zeros(a.shape[:2],'u1');m[1106:1174,812:958]=255
b=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA);b[1100:1180,806:964]=np.where(m[1100:1180,806:964,None]>0,cv2.GaussianBlur(b,(0,0),4)[1100:1180,806:964],b[1100:1180,806:964]);cv2.imwrite(O+'london.jpg',b,[1,97]);print('london',a.shape[:2])
