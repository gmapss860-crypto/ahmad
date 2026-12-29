import sys,subprocess,numpy as np
for c in sys.argv[1:]:
    fps=float(eval(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=avg_frame_rate','-of','csv=p=0',c],capture_output=True,text=True).stdout.strip().strip(',')))
    b=subprocess.run(['ffmpeg','-v','error','-i',c,'-vf','scale=64:36','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    f=np.frombuffer(b,'u1').reshape(-1,36,64,3).astype('f4');d=np.abs(np.diff(f,axis=0)).mean((1,2,3));m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))])
    print(c,round(fps,2),[round((i+1)/fps,2) for i in range(len(d)) if d[i]>14 and d[i]>3.2*m[i]])
