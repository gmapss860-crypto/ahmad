"""song2 at its own speed: played once, uncut; fade out. A few original effects tied to the picture."""
import sys,os,csv,json,subprocess,numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/../v7/audio.py').read()
ns={};exec(src[:src.index('E=[]')].replace('D=38.4','D=42.28'),ns);SR=48000;m0=ns['m'];D=20.2;N=round(D*SR)
m=m0
m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N];t=np.arange(N)/SR;m*=(np.clip((20.25-t)/.7,0,1)**1.5)[:,None]
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
g=ns
for q in(5.8,12.2,18.6):add(q,g['impact'](),-15,'phrase hit','impact')
for q in(1.6,8.0,14.4,17.4):add(q+.05,g['whoosh'](),-23,'into the clip','whoosh',end=1)
for q in(3.6,11.2,13.0,18.4):add(q,g['impact'](),-20,'drop effect on the photo','impact')
for q,w in((5.8,'shot v Real Madrid'),(8.4,'shot v Stuttgart'),(12.2,'goal v Real Madrid'),(16.6,'solo shot v Man United')):add(q,g['kick'](),-13,w,'ball strike')
for q in(12.7,17.25):add(q,g['net'](),-20,'ball in the net','net')
for t0,n in((1.0,3),(3.8,3),(6.0,3),(9.4,3),(10.8,2),(12.8,1),(15.2,2),(18.0,2)):
    for k in range(n):add(t0+.2*k,g['shutter'](),-26,'photo swap','shutter',.3*(-1)**k)
for q in(2.4,2.6,2.8,13.2,13.4,13.6,19.0,19.2,19.4,19.6):add(q,g['shutter'](),-22,'picture lands','shutter')
s=np.zeros((N,2))
for q,y,db,_,_,p in E:
    y=y/np.abs(y).max()*10**(db/20);y[-200:]*=np.linspace(1,0,200);i=round(q*SR);y=y[:N-i];s[i:i+len(y),0]+=y*np.sqrt(.5*(1-p))*1.414;s[i:i+len(y),1]+=y*np.sqrt(.5*(1+p))*1.414
os.makedirs('work/v14/r',exist_ok=True);wavfile.write('work/v14/raw.wav',SR,(m/np.abs(m).max()*.7+s*.75).astype('f4'))
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
G=-11.5-loud('work/v14/raw.wav')[0]
for _ in range(2):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v14/raw.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v14/mix.wav'],check=True);i,p=loud('work/v14/mix.wav');G+=-11.5-i
print('mix',i,p)
with open('docs/SFX_v14.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{q+(len(y)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for q,y,db,wh,n,p in sorted(E,key=lambda e:e[0])]
