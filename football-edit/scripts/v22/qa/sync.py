"""real kicks in the finished file against the picture change next to them"""
import cv2,numpy as np,subprocess,sys;sys.path.insert(0,'scripts/v22');from timeline22 import KICKS
from scipy.signal import butter,sosfilt
f='output/Olise_v22_TikTok_1080p.mp4';sr=48000;y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'<f4');l=sosfilt(butter(2,[40,160],'band',fs=sr,output='sos'),y)
c=cv2.VideoCapture(f);p=None;d=[]
while 1:
    o,x=c.read()
    if not o:break
    g=cv2.resize(x,(64,48),interpolation=3).astype('f4');d.append(0 if p is None else np.abs(g-p).mean());p=g
d=np.array(d);h=int(.002*sr);R=[]
for k in KICKS[1:]:
    if k in(5.4,8.0,11.2,29.4):continue
    a=int((k-.05)*sr);e=np.array([np.sqrt((l[a+i*h:a+i*h+4*h]**2).mean()) for i in range(60)]);g=e[4:]-e[:-4];on=(k-.05)+int(np.argmax(g>g.max()*.4))*.002+.008;i=round(k*60);v=(i-6+d[i-3:i+4].argmax()+3)/60;R.append((k,round((v-on)*1000)))
m=np.array([r[1] for r in R]);print(len(R),'kicks: picture minus sound in ms, median',np.median(m),'min',m.min(),'max',m.max(),'| over 40 ms:',[r for r in R if abs(r[1])>40])
