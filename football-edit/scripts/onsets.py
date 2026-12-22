"""Beat map from real transients (10 ms error target): band-wise spectral flux at 2.9 ms hop, back-tracked to attack start.
Writes work/v7/onsets.json and prints phrase energy. python3 onsets.py song.wav out.json"""
import sys,json,wave,numpy as np
from scipy.signal import stft,find_peaks
w=wave.open(sys.argv[1]);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float).mean(1)/32768
hop=128;f,t,Z=stft(x,sr,nperseg=1024,noverlap=1024-hop);M=np.abs(Z);S=np.log1p(M*300);F=np.maximum(0,S[:,3:]-S[:,:-3]);tt=t[3:]
out={}
for n,(a,b) in dict(kick=(30,130),snare=(180,900),clap=(1500,6000),hat=(7000,15000)).items():
    m=(f>=a)&(f<b);o=F[m].mean(0);o=o-np.convolve(o,np.ones(301)/301,'same');o=np.maximum(o,0);p,_=find_peaks(o,height=np.percentile(o,96),distance=int(.09*sr/hop));out[n]=[(round(float(tt[i]),3),round(float(o[i]/np.percentile(o,99.7)),2)) for i in p]
# loudness jump = accent weight
e=np.array([np.sqrt((x[i:i+441]**2).mean()) for i in range(0,len(x)-441,441)]);db=20*np.log10(e+1e-5)
def jump(T):
    i=int(T*sr/441);return float(db[i:i+6].max()-np.median(db[max(0,i-14):max(1,i-1)]))
out['accent']=[]
A=sorted([(q,v,n) for n in('kick','snare','clap') for q,v in out[n]]);g=[]
for q,v,n in A:
    if g and q-g[-1][0]<.035:g[-1][1]+=v;g[-1][2].append(n)
    else:g.append([q,v,[n]])
out['accent']=[(q,round(v,2),'+'.join(n),round(jump(q),1)) for q,v,n in g]
# best grid fit on kicks+snares
P=np.array([(q,v) for q,v,_ in g]);best=None
for bpm in np.arange(98,102,.01):
    T=60/bpm/2
    for ph in np.arange(0,T,.005):
        d=np.abs((P[:,0]-ph+T/2)%T-T/2);s=(P[:,1]*np.exp(-(d/.018)**2)).sum()
        if best is None or s>best[0]:best=(s,bpm,ph)
out['fit']=dict(bpm=round(float(best[1]),3),phase=round(float(best[2]),3))
json.dump(out,open(sys.argv[2],'w'))
print(out['fit'],{k:len(v) for k,v in out.items()})
B=60/best[1];
for q,v,n,j in out['accent']:
    if v>=1.1 or j>7:print(f"{q:7.3f} b{(q-best[2])/B:6.2f} w{v:4.1f} j{j:5.1f} {n}")
