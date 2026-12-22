"""real picture updates per second in every footage shot (duplicates counted as standing still)"""
import subprocess,numpy as np,sys;sys.path.insert(0,'scripts/v7');from timeline import SHOTS
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','crop=iw:ih*0.7:0:0,scale=135:168','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
F=np.frombuffer(b,'u1').reshape(-1,168,135).astype('f4');d=np.abs(np.diff(F,axis=0)).mean((1,2))
for s in SHOTS:
    if s[2] in('clip','break'):
        x=d[round(s[0]*60)+1:round(s[1]*60)-1];k=x>max(.35*np.percentile(x,85),.3);print(s[0],s[3],'updates/s %.0f'%(k.mean()*60),'speed %.2f'%((s[4][-1][1]-s[4][0][1])/(s[1]-s[0])))
