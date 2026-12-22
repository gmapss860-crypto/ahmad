import sys,os,json,subprocess,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
src,inv,out=sys.argv[1:4]; R=json.load(open(inv)); 
def fit(im,w,h):
    im=im.convert('RGB');im.thumbnail((w,h));c=Image.new('RGB',(w,h),(25,25,25));c.paste(im,((w-im.width)//2,(h-im.height)//2));return c
P=[r for r in R if r['kind']=='photo' and r['w']>=700]; C=7
S=Image.new('RGB',(C*270,-(-len(P)//C)*290));d=ImageDraw.Draw(S)
for i,r in enumerate(P):
    x,y=i%C*270,i//C*290;S.paste(fit(Image.open(os.path.join(src,r['file'])),266,266),(x,y));d.text((x+4,y+270),f"{r['file'][:8]} {r['w']}x{r['h']}",fill='yellow')
S.save(out+'/photos.jpg',quality=88)
V=[r for r in R if r['kind']=='video']; N=8
def row(r):
    o=[]
    for k in range(N):
        b=subprocess.run(['ffmpeg','-v','error','-ss',str(r['dur']*(k+.5)/N),'-i',os.path.join(src,r['file']),'-frames:v','1','-vf','scale=236:150:force_original_aspect_ratio=decrease','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout
        o.append(Image.open(io.BytesIO(b)) if b else Image.new('RGB',(10,10)))
    return o
with ThreadPoolExecutor(4) as x:A=list(x.map(row,V))
for part in range(0,len(V),12):
    v=V[part:part+12];S=Image.new('RGB',(N*240,len(v)*168));d=ImageDraw.Draw(S)
    for j,(r,a) in enumerate(zip(v,A[part:part+12])):
        for k,im in enumerate(a):S.paste(fit(im,236,150),(k*240,j*168))
        d.text((4,j*168+153),f"{r['file'][:8]} {r['w']}x{r['h']}@{r['fps']} {r['dur']}s",fill='yellow')
    S.save(f'{out}/videos{part//12}.jpg',quality=85)
