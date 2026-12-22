"""Shot list + sheet of one clip: scan.py clip out.jpg every cols [t0 t1]"""
import sys,subprocess
from PIL import Image,ImageDraw
import io
c,o,e,C=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);t0=float(sys.argv[5]) if len(sys.argv)>5 else 0;t1=float(sys.argv[6]) if len(sys.argv)>6 else 1e9
d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',c],capture_output=True,text=True).stdout);t1=min(t1,d)
b=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',c,'-vf',f'fps=1/{e},scale=232:130:force_original_aspect_ratio=decrease,pad=232:130','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n=len(b)//(232*130*3);S=Image.new('RGB',(C*234,-(-n//C)*132));D=ImageDraw.Draw(S)
for i in range(n):
    x,y=i%C*234,i//C*132;S.paste(Image.frombytes('RGB',(232,130),b[i*232*130*3:(i+1)*232*130*3]),(x,y));D.rectangle((x,y,x+34,y+11),fill=0);D.text((x+2,y),f'{t0+(i+.5)*e:.1f}',fill='yellow')
S.save(o,quality=86);print(o,n)
