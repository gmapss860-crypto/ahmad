"""Music (untouched speed) + original synthesised effects, every effect tied to a picture event. Writes work/v7/mix.wav and docs/SFX_v7.csv"""
import numpy as np,csv,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;D=38.4;N=round(D*SR);rng=np.random.default_rng(17)
subprocess.run(['ffmpeg','-v','error','-y','-i','input/music/song2.wav','-t',str(D),'-ar',str(SR),'-ac','2','-c:a','pcm_f32le','work/v7/m.wav'],check=True)
m=wavfile.read('work/v7/m.wav')[1][:N].astype('f8');m=np.pad(m,((0,N-len(m)),(0,0)))
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x)
nz=lambda t:rng.normal(size=len(t))
def impact():t=T(.7);return np.sin(2*np.pi*(42*t+28*(1-np.exp(-t*14))/14*2))*np.exp(-t*6)*.9+bp(nz(t),900,5000)*np.exp(-t*45)*.25
def whoosh(d=.36):t=T(d);e=np.sin(np.pi*np.clip(t/d,0,1)**1.8)**2;x=nz(t);k=t/d;return(bp(x,300,1400)*(1-k)+bp(x,1200,6000)*k)*e*.9
def kick():t=T(.16);return np.sin(2*np.pi*(95*t+60*(1-np.exp(-t*60))/60))*np.exp(-t*32)+bp(nz(t),1500,4500)*np.exp(-t*140)*.7
def net():t=T(.42);x=bp(nz(t),1800,7500);g=(.6+.4*np.sin(2*np.pi*31*t))*np.exp(-t*8)*np.clip(t/.012,0,1);return x*g*.9
def shutter():
    t=T(.12);x=bp(nz(t),2200,9000);return x*(np.exp(-t*170)+.8*np.exp(-np.clip(t-.045,0,9)*190)*(t>.045))
def paper():t=T(.3);x=bp(nz(t),900,6500);g=np.repeat(rng.uniform(.2,1,40),len(t)//40+1)[:len(t)];return x*g*np.exp(-t*11)
def ting(f):t=T(.9);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d) for r,a,d in((1,.5,6),(2.76,.3,9),(5.4,.15,14)))
def tick():t=T(.035);return np.sin(2*np.pi*2300*t)*np.exp(-t*150)
def lock():t=T(.11);return np.sin(2*np.pi*1150*t)*np.exp(-t*50)*.7+bp(nz(t),2500,8000)*np.exp(-t*160)*.6
def pen(d=.24):t=T(d);x=bp(nz(t),2500,8000);return x*(.35+.65*np.abs(np.sin(2*np.pi*13*t)))*np.sin(np.pi*t/d)**.5*.6
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
for t in(5.8,12.2,18.6,25.0,31.4,37.8):add(t,impact(),-15,'phrase hit / main cut','impact')
for t,w in((3.2,'photo flies to the lens, becomes the clip'),(5.4,'whip'),(7.0,'whip'),(14.4,'collage opens'),(16.0,'dive into street photo'),(18.6,'split-line opens'),(25.6,'whip'),(35.2,'diagonal strips'),(37.0,'clip lifts off to a photo')):add(t+.05,whoosh(),-21,w,'whoosh',end=1)
for t,w in((8.0,'corner kick'),(9.0,'chip'),(19.2,'shot'),(21.8,'shot'),(25.0,'shot'),(32.6,'shot past the defender'),(34.0,'shot')):add(t,kick(),-13,w+' (ball contact)','ball strike')
for t in(22.4,34.5):add(t,net(),-20,'ball in the net','net')
for i in range(6):add(14.4+.2*i,shutter(),-24,'collage picture lands','shutter',(-.4,-.3,.4,-.1,.4,.45)[i])
for i in range(7):add(17.2+.2*i,shutter(),-23,'fast portrait switch','shutter',.3*(-1)**i)
add(12.8,paper(),-19,'arms break out of the frame','paper')
for i,f in enumerate((1480,1760,1976,2217,2637)):add(29.4+.1*i,ting(f),-29,'glass letter lands','glass',-.5+.25*i)
for i in range(3):add(28.2+.1*i,tick(),-26,'brackets close','ui tick')
add(28.8,lock(),-22,'brackets lock','ui lock')
add(18.84,pen(),-25,'chalk ring round the ball','pen');add(32.4,pen(),-25,'chalk ring round the ball','pen')
s=np.zeros((N,2))
for t,x,db,_,_,p in E:
    x=x/np.abs(x).max()*10**(db/20);x[-200:]*=np.linspace(1,0,200);i=(round(t*SR)+np.arange(len(x)))%N       # tails wrap: the loop has no gap
    s[i,0]+=x*np.sqrt(.5*(1-p))*1.414;s[i,1]+=x*np.sqrt(.5*(1+p))*1.414
f=round(.004*SR);r=np.linspace(0,1,f)[:,None];m[:f]*=r;m[-f:]*=r[::-1]
wavfile.write('work/v7/raw.wav',SR,(m/np.abs(m).max()*.7+s*.95).astype('f4'))
import json,re
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
I,P=loud('work/v7/raw.wav');g=-14-I
for _ in range(2):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v7/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v7/mix.wav'],check=True);i,p=loud('work/v7/mix.wav');g+=-14-i
print('raw',I,P,'mix',i,p)
with open('docs/SFX_v7.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{t+(len(x)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for t,x,db,wh,n,p in sorted(E,key=lambda e:e[0])]
