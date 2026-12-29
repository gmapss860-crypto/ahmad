# Meet elke hoorbare slag in een stuk muziek: python slag.py lied.wav begin duur [stap in s]
import sys,wave,numpy as np
from scipy.signal import stft,istft,find_peaks,butter,sosfiltfilt
from scipy.ndimage import median_filter,gaussian_filter1d,maximum_filter1d
def meet(f,a,d):
    w=wave.open(f);sr=w.getframerate();v=min(a,.5);w.setpos(int((a-v)*sr));x=np.frombuffer(w.readframes(int((d+v+.5)*sr)),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768;x=np.concatenate([np.zeros(int((.5-v)*sr)),x])
    F,t,Z=stft(x,sr,nperseg=2048,noverlap=2048-240);M=abs(Z);H=median_filter(M,(1,61));P=median_filter(M,(31,1));mp=P**2/(P**2+H**2+1e-12);p=istft(Z*mp,sr,nperseg=2048,noverlap=2048-240)[1][:len(x)]
    hop=sr//1000;U={}
    for n,(s,lo,hi) in dict(bas=(x,38,110),snare=(p,180,3500),hat=(p,6500,16000),stem=(istft(Z*(1-mp),sr,nperseg=2048,noverlap=2048-240)[1][:len(x)],250,3400)).items():
        y=sosfiltfilt(butter(3,[lo,hi],'band',fs=sr,output='sos'),s);e=np.sqrt(np.add.reduceat(y**2,np.arange(0,len(y)-hop,hop))/hop);k=dict(bas=12,snare=4,hat=3,stem=18)[n];e=gaussian_filter1d(e,k);l=np.log(e+.03*np.percentile(e,98));o=np.maximum(np.gradient(l),0)*np.sqrt(e/np.percentile(e,98))
        o/=np.percentile(o,99.5);i,_=find_peaks(o,height=.22,distance=70)
        z=[]
        for j in i:                                                         # terug naar het echte begin van de slag
            q=j
            while q>0 and o[q]>.35*o[j]:q-=1
            z.append((q/1000-.5,float(min(o[j],1.5))))
        U[n]=[(round(b,4),round(s_,2)) for b,s_ in z if -.05<=b<=d]
    return U
if __name__=='__main__':
    f,a,d=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);T=float(sys.argv[4]) if len(sys.argv)>4 else 0;U=meet(f,a,d)
    for n,z in U.items():
        print(n,len(z),'gem. afwijking van stap (ms)',round(float(np.median([(b/T-round(b/T))*T*1000 for b,s in z])),1) if T else '');print('  '+' '.join(f'{b/T if T else b:.2f}:{s}' for b,s in z))
