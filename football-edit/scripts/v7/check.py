"""picture changes measured in the finished file against the measured music accents; loop seam"""
import subprocess,numpy as np,json,sys
f=sys.argv[1];b=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=72:128','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(b,'u1').reshape(-1,128,72,3).astype('f4');d=np.abs(np.diff(F,axis=0)).mean((1,2,3))
A=[a for a in json.load(open('work/v7/onsets.json'))['accent'] if a[1]>=1];t=np.array([a[0] for a in A])
med=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]);C=[(i+1)/60 for i in range(len(d)) if d[i]>18 and d[i]>4*med[i]]
G=[abs(c/.2-round(c/.2))*.2*1000 for c in C];O=[1000*np.abs(t-c).min() for c in C]
print(len(F),'frames; hard cuts',len(C),[round(c,2) for c in C]);print('distance to 0.2 grid, ms: max %.0f'%max(G));print('distance to a strong accent, ms: median %.0f, within 25 ms %d/%d'%(np.median(O),sum(o<=25 for o in O),len(O)),[(round(c,2),round(o)) for c,o in zip(C,O) if o>25])
print('loop seam: last->first %.2f, neighbours %.2f %.2f'%(np.abs(F[-1]-F[0]).mean(),d[-1],d[0]))
