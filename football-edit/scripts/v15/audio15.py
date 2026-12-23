"""song2 with its own beat laid into the bars where the bass drops out, so the music never disappears; effects on the drops."""
import sys,os,csv,json,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from timeline15 import SHOTS,D,MAIN,DROPS
src=open(H+'/../v7/audio.py').read();ns={};exec(src[:src.index('E=[]')].replace('D=38.4','D=42.28'),ns);SR=48000;m0=ns['m'].copy();N=round(D*SR);g=ns
os.makedirs('work/v15/r',exist_ok=True)
lo=sosfiltfilt(butter(3,220,'low',fs=SR,output='sos'),m0,axis=0);hi=sosfiltfilt(butter(3,5000,'high',fs=SR,output='sos'),m0,axis=0);mid=m0-lo-hi
def fill(a,b,frm,gain,gm=.55):
    """beat of an instrumental bar (frm) under a..b, same place in the bar"""
    n=round((b-a)*SR);i=round(a*SR);j=round(frm*SR);x=(lo[j:j+n]+hi[j:j+n]+gm*mid[j:j+n])*gain;w=np.ones(n);k=round(.012*SR);w[:k]=np.linspace(0,1,k);w[-k:]=np.linspace(1,0,k);m0[i:i+n]+=x*w[:,None]
C0=9.0                                                                  # full instrumental bar
fill(4.2,5.4,C0,.85);fill(10.6,12.05,C0,.9);fill(17.0,18.45,C0,.9);fill(23.4,24.2,C0,.85)
fill(.2,1.4,C0+.2,.42,.8)                                                # opening: beat already there, softer
for t in(7.0,13.4,19.8,26.2):fill(t,t+.8,C0+.8,.5,.3)                      # the short holes after each drop
L=sosfiltfilt(butter(3,160,'low',fs=SR,output='sos'),m0,axis=0);h=np.tanh(L/np.abs(L).max()*5);h=sosfiltfilt(butter(2,[220,1100],'band',fs=SR,output='sos'),h,axis=0)   # overtones of the bass: beat audible on a phone
m0+=h*np.sqrt((L**2).mean()/(h**2).mean())*.16
m=m0[:N].copy();t=np.arange(N)/SR;m*=(np.clip((D+.03-t)/.35,0,1)**1.2)[:,None]
q=(m.mean(1)/np.abs(m).max()*32000).astype('i2');wavfile.write('work/v15/song.wav',SR,np.r_[q,np.zeros(2*SR,'i2')])
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
for q in MAIN:add(q,g['impact'](),-13,'main drop','impact');add(q,g['whoosh'](),-19,'rise into the drop','whoosh',end=1)
for q in(1.6,2.6,9.0,15.4,21.8):add(q,g['impact'](),-18,'drop','impact')
for q in(4.2,13.8,20.2):add(q+.05,g['whoosh'](),-24,'into the clip','whoosh',end=1)
for q,w in((5.4,'shot v Real Madrid'),(8.2,'shot v Stuttgart'),(11.8,'goal v Real Madrid'),(18.0,'solo shot v Man United')):add(q,g['kick'](),-13,w,'ball strike')
for q in(12.2,18.6):add(q,g['net'](),-19,'ball in the net on the drop','net')
k=0
for s in SHOTS:
    if s[2] in('photo','slide') and not s[6].get('bw') and round(s[0]*10)%2==0:k+=1;add(s[0],g['shutter'](),-28,'photo swap','shutter',.3*(-1)**k)
for q in(2.6,15.4,26.4,26.6,26.8,27.0):add(q,g['shutter'](),-23,'picture lands','shutter')
s=np.zeros((N,2))
for q,y,db,_,_,p in E:
    y=y/np.abs(y).max()*10**(db/20);y[-200:]*=np.linspace(1,0,200);i=max(0,round(q*SR));y=y[:N-i];s[i:i+len(y),0]+=y*np.sqrt(.5*(1-p))*1.414;s[i:i+len(y),1]+=y*np.sqrt(.5*(1+p))*1.414
wavfile.write('work/v15/raw.wav',SR,(m/np.abs(m).max()*.7+s*.7).astype('f4'))
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
G=-11.5-loud('work/v15/raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v15/raw.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v15/mix.wav'],check=True);i,p=loud('work/v15/mix.wav');G+=-11.5-i
print('mix',i,p)
with open('docs/SFX_v15.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{q+(len(y)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for q,y,db,wh,n,p in sorted(E,key=lambda e:e[0])]
# proof: level per beat before and after
from scipy.signal import sosfilt
x0=ns['m'][:N].mean(1);x1=m.mean(1);sl=butter(4,150,'low',fs=SR,output='sos')
f=lambda y,a:20*np.log10(np.sqrt((y[round(a*SR):round((a+.4)*SR)]**2).mean())+1e-5)
for nm,sos in(('bass',sl),('phone 300-5k',butter(3,[300,5000],'band',fs=SR,output='sos'))):
    a,b=sosfilt(sos,x0),sosfilt(sos,x1);T=[.2+.4*k for k in range(68)];print(nm,'before',[round(f(a,t)) for t in T]);print(nm,'after ',[round(f(b,t)) for t in T])
