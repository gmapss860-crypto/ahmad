"""song2 at its own speed: played once, uncut; fade out. A few original effects tied to the picture."""
import sys,os,csv,json,subprocess,numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/../v7/audio.py').read()
ns={};exec(src[:src.index('E=[]')].replace('D=38.4','D=42.28'),ns);SR=48000;m0=ns['m'];D=21.8;N=round(D*SR)
m=m0
m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N];t=np.arange(N)/SR;m*=(np.clip((21.85-t)/.9,0,1)**1.5)[:,None]
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
g=ns
for q in(5.8,12.2,18.6):add(q,g['impact'](),-15,'phrase hit','impact')
for q in(3.0,8.0,14.8):add(q+.05,g['whoosh'](),-23,'into the clip','whoosh',end=1)
for q,w in((5.8,'shot v Real Madrid'),(8.4,'shot v Stuttgart'),(10.2,'free kick v Man United'),(12.2,'goal v Real Madrid'),(18.6,'solo shot v Man United')):add(q,g['kick'](),-13,w,'ball strike')
for q in(10.9,12.65,19.2):add(q,g['net'](),-20,'ball in the net','net')
for t0,n in((1.2,8),(3.8,8),(6.0,6),(7.6,4),(9.0,6),(11.0,6),(12.8,4),(15.6,10)):
    for i in range(0,n,2):add(t0+.1*i,g['shutter'](),-26,'fast photo swap','shutter',.3*(-1)**(i//2))
for q in(2.0,2.2,2.4,2.6,2.8,20.6,20.8,21.0,21.2):add(q,g['shutter'](),-23,'photo card lands','shutter')
s=np.zeros((N,2))
for q,y,db,_,_,p in E:
    y=y/np.abs(y).max()*10**(db/20);y[-200:]*=np.linspace(1,0,200);i=round(q*SR);y=y[:N-i];s[i:i+len(y),0]+=y*np.sqrt(.5*(1-p))*1.414;s[i:i+len(y),1]+=y*np.sqrt(.5*(1+p))*1.414
os.makedirs('work/v11/r',exist_ok=True);wavfile.write('work/v11/raw.wav',SR,(m/np.abs(m).max()*.7+s*.95).astype('f4'))
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
G=-14-loud('work/v11/raw.wav')[0]
for _ in range(2):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v11/raw.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v11/mix.wav'],check=True);i,p=loud('work/v11/mix.wav');G+=-14-i
print('mix',i,p)
with open('docs/SFX_v11.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{q+(len(y)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for q,y,db,wh,n,p in sorted(E,key=lambda e:e[0])]
