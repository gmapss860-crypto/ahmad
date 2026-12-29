import sys
from PIL import Image
d,out,*S=sys.argv[1:]
q=['0.35','1.25','2.2','3.3','4.4','5.6'];I=Image.new('RGB',(6*330,len(S)*587))
for j,s in enumerate(S):
    for i,k in enumerate(q):I.paste(Image.open(f'{d}/{s}_{k}.jpg').resize((326,580)),(i*330,j*587))
I.save(out,quality=90)
