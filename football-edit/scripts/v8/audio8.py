"""song2 at its own speed: phrase 5.8-12.2 played twice (joined on the beat), then the rest; fade out. A few original effects tied to the picture."""
import sys,os,csv,json,subprocess,numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/../v7/audio.py').read()
ns={};exec(src[:src.index('E=[]')].replace('D=38.4','D=42.28'),ns);SR=48000;m0=ns['m'];D=48.6;N=round(D*SR)
a,b=12.2,5.8;x=round(.012*SR)
A,B=round(a*SR),round(b*SR);best=max(range(-480,481),key=lambda k:float((m0[A-9600:A+2400].mean(1)*m0[B+k-9600:B+k+2400].mean(1)).sum()));B+=best       # align the waveform (max 10 ms)
f=np.linspace(0,1,2*x)[:,None];m=np.concatenate([m0[:A-x],m0[A-x:A+x]*np.cos(f*np.pi/2)**2+m0[B-x:B+x]*np.sin(f*np.pi/2)**2,m0[B+x:]])
m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N];t=np.arange(N)/SR;m*=(np.clip((48.75-t)/2.0,0,1)**1.5)[:,None];print('join shift ms',best/48)
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
g=ns
for q in(5.8,12.2,18.6,25.0,31.4,37.8,44.2):add(q,g['impact'](),-15,'phrase hit / chapter change','impact')
for q in(5.8,18.6,31.4,37.8):add(q+.05,g['whoosh'](),-22,'chapter change','whoosh',end=1)
for q,w in((14.3,'shot'),(18.29,'corner'),(19.85,'shot v Real Madrid'),(22.21,'chip'),(26.4,'free kick v Man United'),(35.35,'shot for France'),(42.6,'solo shot v Man United')):add(q,g['kick'](),-13,w,'ball strike')
for q in(20.45,23.2,27.35,36.0,43.4):add(q,g['net'](),-20,'ball in the net','net')
for i in range(8):add(2.2+.2*i,g['shutter'](),-24,'photo card lands','shutter',.35*(-1)**i)
for i in range(7):add(23.6+.2*i,g['shutter'](),-24,'black and white photo','shutter',.3*(-1)**i)
s=np.zeros((N,2))
for q,y,db,_,_,p in E:
    y=y/np.abs(y).max()*10**(db/20);y[-200:]*=np.linspace(1,0,200);i=round(q*SR);y=y[:N-i];s[i:i+len(y),0]+=y*np.sqrt(.5*(1-p))*1.414;s[i:i+len(y),1]+=y*np.sqrt(.5*(1+p))*1.414
os.makedirs('work/v8/r',exist_ok=True);wavfile.write('work/v8/raw.wav',SR,(m/np.abs(m).max()*.7+s*.95).astype('f4'))
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
G=-14-loud('work/v8/raw.wav')[0]
for _ in range(2):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v8/raw.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v8/mix.wav'],check=True);i,p=loud('work/v8/mix.wav');G+=-14-i
print('mix',i,p)
with open('docs/SFX_v8.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{q+(len(y)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for q,y,db,wh,n,p in sorted(E,key=lambda e:e[0])]
