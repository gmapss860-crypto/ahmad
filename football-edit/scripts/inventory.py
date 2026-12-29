"""Media inventory: python3 -I inventory.py UPLOAD_DIR OUT.json  (dedupes by content, measures real sharpness)."""
import sys,os,json,subprocess,hashlib,io
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
src,out=sys.argv[1:3]
def sharp(im):
    g=np.asarray(im.convert('L'),float); l=4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]
    return round(float(l.var()),1),round(float(g.mean()/255),3)
def one(f):
    p=os.path.join(src,f); h=hashlib.md5(open(p,'rb').read()).hexdigest(); e=f.lower().rsplit('.',1)[-1]
    r=dict(file=f,md5=h,mb=round(os.path.getsize(p)/1e6,1))
    if e in('jpg','jpeg','png','webp'):
        im=Image.open(p); r.update(kind='photo',w=im.width,h=im.height); r['sharp'],r['luma']=sharp(im)
    elif e in('mp4','mov','m4v'):
        j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout)
        v=next(s for s in j['streams'] if s['codec_type']=='video'); n,d=map(int,v['avg_frame_rate'].split('/'))
        dur=float(j['format']['duration']); r.update(kind='video',w=v['width'],h=v['height'],fps=round(n/d,2),codec=v['codec_name'],dur=round(dur,2),mbps=round(float(j['format'].get('bit_rate',0))/1e6,1),audio=any(s['codec_type']=='audio' for s in j['streams']),rot=[x.get('rotation') for x in v.get('side_data_list',[]) if 'rotation' in x])
        S=[]
        for k in(.2,.4,.6,.8):
            b=subprocess.run(['ffmpeg','-v','error','-ss',str(dur*k),'-i',p,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
            if b:S.append(sharp(Image.open(io.BytesIO(b))))
        if S:r['sharp']=round(float(np.median([s[0] for s in S])),1);r['luma']=round(float(np.mean([s[1] for s in S])),3)
    else:r['kind']='other'
    return r
with ThreadPoolExecutor(4) as x:R=list(x.map(one,sorted(os.listdir(src))))
seen={};U=[]
for r in R:
    if r['md5'] in seen:seen[r['md5']].setdefault('dupes',[]).append(r['file'])
    else:seen[r['md5']]=r;U.append(r)
json.dump(U,open(out,'w'),indent=1)
for r in U:print(r['kind'],r['file'][:26],r.get('w'),r.get('h'),r.get('fps',''),r.get('codec',''),r.get('dur',''),r.get('mbps',''),'s',r.get('sharp'),'l',r.get('luma'),'mb',r['mb'],'dup',len(r.get('dupes',[])))
