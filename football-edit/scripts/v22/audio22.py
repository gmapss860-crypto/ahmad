"""song2 at normal speed. Its beat is a loop of exactly 6.4 s that drops out at the end of a phrase (10.6-12.2, 17.0-18.6).
There the song's own beat (taken from its other phrases, voice removed) runs on, and quiet spots are lifted. No foreign drums. Soft ball sound on the three shots."""
import sys,os,csv,json,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from timeline22 import SHOTS,D,MAIN,DROPS
src=open(H+'/../v7/audio.py').read();ns={};exec(src[:src.index('E=[]')].replace('D=38.4','D=42.28'),ns);SR=48000;m0=ns['m'].copy();N=round(D*SR);g=ns
os.makedirs('work/v22/r',exist_ok=True)
m=m0[:N].copy();t=np.arange(N)/SR;m*=(np.clip((D+.03-t)/.35,0,1)**1.2)[:,None]
q0=m.mean(1).copy()
def fill(m):
    from scipy.signal import stft,istft
    P=6.4;x=m0.mean(1);n=round(P*SR);S=[]
    for a in(5.8,12.2,18.6,25.0,31.4):S.append(stft(x[round(a*SR):round(a*SR)+n],SR,nperseg=2048,noverlap=1536)[2])
    S=np.array(S);A=np.abs(S);i=A.argsort(0)[1];Z=np.take_along_axis(S,i[None],0)[0];beat=istft(Z,SR,nperseg=2048,noverlap=1536)[1][:n]      # what every phrase shares = the beat, without the voice
    wavfile.write('work/v22/beat.wav',SR,(beat*.8).astype('f4'))
    for a in(10.6,17.0):
        L=round(1.6*SR);b=beat[round(3.2*SR):round(3.2*SR)+L].copy();e=np.minimum(1,np.minimum(np.arange(L)/(.004*SR),(L-np.arange(L))/(.02*SR)));i=round(a*SR);m[i:i+L]+=(b*e*.85)[:,None]
    w=round(.3*SR);k=np.hanning(w);k/=k.sum();r=np.sqrt(np.convolve(m.mean(1)**2,k,'same')+1e-9);d=20*np.log10(r);ref=np.percentile(d,60);g=np.clip((ref-3-d)*.6,0,4.5);k=np.hanning(round(.35*SR));k/=k.sum();return m*(10**(np.convolve(g,k,'same')/20))[:,None]
m=fill(m)
q=(m.mean(1)/np.abs(m).max()*32000).astype('i2');wavfile.write('work/v22/song.wav',SR,np.r_[q,np.zeros(2*SR,'i2')])
E=[]
def add(t,x,db,what,name,pan=0,end=0):E.append((t-(len(x)/SR if end else 0),x,db,what,name,pan))
for q,w in((5.4,'shot v Real Madrid'),(8.0,'shot v Stuttgart'),(11.2,'goal v Real Madrid')):add(q,g['kick'](),-22,w,'ball strike')      # nothing else is laid over the song
s=np.zeros((N,2))
for q,y,db,_,_,p in E:
    y=y/np.abs(y).max()*10**(db/20);y[-200:]*=np.linspace(1,0,200);i=max(0,round(q*SR));y=y[:N-i];s[i:i+len(y),0]+=y*np.sqrt(.5*(1-p))*1.414;s[i:i+len(y),1]+=y*np.sqrt(.5*(1+p))*1.414
wavfile.write('work/v22/raw.wav',SR,(m/np.abs(m).max()*.7+s*.7).astype('f4'))
def loud(p):o=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(o[o.rindex('{'):o.rindex('}')+1]);return float(j['input_i']),float(j['input_tp'])
G=-11.5-loud('work/v22/raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i','work/v22/raw.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=40:level=0:latency=1,aresample=48000','-t',str(D),'-c:a','pcm_s24le','work/v22/mix.wav'],check=True);i,p=loud('work/v22/mix.wav');G+=-11.5-i
print('mix',i,p)
with open('docs/SFX_v22.csv','w') as h:
    w=csv.writer(h);w.writerow(['picture time s','sound','level dBFS peak','picture event']);[w.writerow([f'{q+(len(y)/SR if n=="whoosh" else 0):.2f}',n,db,wh]) for q,y,db,wh,n,p in sorted(E,key=lambda e:e[0])]
# proof: level per beat before and after
from scipy.signal import sosfilt
x0=ns['m'][:N].mean(1);x1=m.mean(1);sl=butter(4,150,'low',fs=SR,output='sos')
f=lambda y,a:20*np.log10(np.sqrt((y[round(a*SR):round((a+.4)*SR)]**2).mean())+1e-5)
for nm,sos in(('bass',sl),('phone 300-5k',butter(3,[300,5000],'band',fs=SR,output='sos'))):
    a,b=sosfilt(sos,x0),sosfilt(sos,x1);T=[.2+.4*k for k in range(int((D-.6)/.4))];print(nm,'before',[round(f(a,t)) for t in T]);print(nm,'after ',[round(f(b,t)) for t in T])
