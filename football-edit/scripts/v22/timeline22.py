"""v22 (30 s). Every picture change that counts sits on a real kick, measured in the sound (KICKS). The CapCut dots are an even
pulse and fall 0.2-0.4 s after many kicks, so they are not used any more. Photos run at 0.1 s, the picture on a kick holds 0.2 s."""
import os,sys
D=30.0
KICKS=(0,.6,1.6,2.2,2.6,3.2,3.8,5.4,5.8,6.4,7.0,8.0,8.6,9.0,9.6,10.2,10.6,11.2,11.8,12.2,12.8,13.4,14.4,15.0,15.4,16.0,16.6,17.0,17.6,18.2,18.6,19.2,19.8,20.8,21.4,21.8,22.4,23.0,24.2,24.6,25.0,25.6,26.2,27.2,27.8,28.2,28.8,29.4)
MAIN=(5.8,12.2,18.6,25.0,28.2);DROPS=(1.6,2.6)+tuple(sorted(MAIN+(9.0,15.4,21.8)))
SHOTS=[]
# source ranges: file, from, to, crop track, zoom, vertical, enhanced earlier in v14
SEG=dict(knee=('n1.mp4',40.74,41.55,[(40,.5),(42,.5)],1.12,1),kick=('n1.mp4',15.3,16.3,[(15,.45),(15.4,.46),(16.4,.40)],1.0,.5),drib=('n1.mp4',50.62,51.9,[(49.5,.53),(50.5,.58),(51,.62),(51.62,.55),(52.3,.52)],1.16,1),
 stut=('n1.mp4',18.5,20.12,[(18.4,.42),(19.13,.46),(19.95,.56)],1.0,.5),walk=('n1.mp4',44.98,46.05,[(45,.60),(46.1,.62)],1.16,1),rm=('n1.mp4',31.22,32.96,[(31.2,.55),(32.45,.57),(32.9,.50),(33.2,.48)],1.16,1),
 port=('n1.mp4',24.27,24.86,[(24.2,.62),(24.4,.64),(24.6,.65),(24.9,.63)],1.12,1),close=('n1.mp4',36.42,37.13,[(36.4,.45),(36.8,.48),(37.15,.46)],1.16,1),turn=('n1.mp4',37.26,38.42,[(37.2,.44),(38.4,.48)],1.16,1),turn2=('n1.mp4',38.46,39.56,[(38.4,.46),(39.6,.48)],1.16,1),flag=('n1.mp4',27.42,28.42,[(27,.58),(28.5,.60)],1.16,1),arr=('n1.mp4',24.98,25.76,[(24.9,.62),(26,.62)],1.12,1),up=('n1.mp4',28.72,29.78,[(28.5,.52),(29.6,.50)],1.16,1),fan=('n1.mp4',48.1,49.15,[(48,.52),(49.5,.52)],1.16,1),hush=('n1.mp4',7.5,8.42,[(7,.5),(9,.5)],1.0,.5),arms=('n1.mp4',17.03,17.85,[(17,.5),(18.4,.52)],1.0,.5),cel=('n1.mp4',41.98,43.42,[(42.0,.53),(43.0,.55),(43.9,.57)],1.16,1),
 solo=('c5.mov',5.48,7.24,[(4.0,.46),(4.8,.42),(5.6,.40),(6.72,.41),(6.9,.46),(7.1,.55),(7.4,.63),(8.2,.64)],1.3,.528),
 fold=('fold.mov',.05,1.12,[(0,.515),(2,.515)],1.25,.3),down=('down.mp4',.52,1.6,[(0,.5),(2,.5)],1.12,.3),hush5=('c5.mov',14.5,15.52,[(14,.52),(16,.52)],1.12,0))
def C(a,b,seg,at,src,v=1.2,v2=None,**o):
    v2=v2 or v
    f,lo,hi,crop,z,cy=SEG[seg] if seg in SEG else (seg+'.mov',0,9,*{'c1':([(0,.48),(1.9,.51)],1.22,.72),'c4':([(0,.40),(1.5,.40)],1.12,.456)}[seg])
    k=[(a,src-(at-a)*v)]+([(at,src)] if a<at<b else [])+[(b,src+(b-at)*v2)];assert seg not in SEG or (k[0][1]>=lo-.03 and k[-1][1]<=hi+.03),(seg,k)
    o.setdefault('z',z);o.setdefault('cy',cy);o['seg']=seg;SHOTS.append((a,b,'clip',f,k,crop,o))
P=dict(knee=('rmknee',.5,.42,1.0),goal=('brgoal',.5,.45,1.0),fans=('wofans',.5,.1,1.0),beret=('n/beret',.5,.42,1.0),scarf=('psscarf',.5,.4,1.0),cap=('rmcap',.5,.45,1.0),look=('v7/look',.6,.5,1.0),
 ctrl=('n/control',.5,.38,1.0),ctrl2=('n/control',.5,.62,1.05),drib=('psdrib',.5,.3,1.0),slide=('psslide',.5,.5,1.0),hood=('brhood',.5,.0,1.0),car=('n/f1',.5,.83,1.0),arena=('n/arena',.5,.53,1.0),poster=('poster',.5,.5,1.0),
 london=('n/london',.5,.47,1.0),mubr=('mubr',.5,.0,1.0),mubl=('mubl',.5,.2,1.0),mutr=('mutr',.5,.75,1.0),mutl=('mutl',.5,.25,1.0),side=('side',.55,.5,1.0),shot=('rmshot',.5,.55,1.0),front=('front',.58,.5,1.0),wshot=('woshot',.5,.2,1.0),
 potm=('rmpotm',.5,.2,1.0),troph=('v7/trophy',.5,.12,1.0),smile=('wosmile',.5,.6,1.0),temple=('wotemple',.5,.62,1.0),cream=('cream',.45,.0,1.34),tri=('n/tricolor',.42,.5,1.0),eif=('eiffel',.5,.0,1.24),flag=('flag',.52,.45,1.0),
 fra=('v7/france',.4,.0,1.12),panther=('n/panther',.42,.4,1.15),beanie=('brbeanie',.5,.3,1.0),coat=('kocoat',.5,.2,1.0),mask=('komask',.5,.3,1.0),**{k:('m/'+k,.5,.5,1.0) for k in('kit','money','ride','capr','glove','jacket','grill','nemz','boot','poster2')})      # m/ = pictures sent for v19
def B(t,seq):
    """'name' 0.1 s, 'name*' black and white, ':2' 0.2 s, '!name' drop effect, '#slide' clean slide"""
    for q in seq.split():
        n,_,d=q.partition(':');d=int(d or 1)/10;bw=n.endswith('*');n=n.strip('*');drop=n[0]=='!';n=n.strip('!')
        if n[0]=='#':SHOTS.append((round(t,2),round(t+d,2),'slide',n[1:],None,None,{}))
        else:
            a,cx,cy,z=P[n];SHOTS.append((round(t,2),round(t+d,2),'photo',a,None,(cx,cy,z,z*1.035),dict(mv='z' if d>.15 else 'n',bw=bw,drop=drop)))
        t+=d
def K(a,b,n,**o):SHOTS.append((a,b,n,None,None,None,o))
def F(a,b,fx,n):
    """one photo with a big effect"""
    q,cx,cy,z=P[n];SHOTS.append((a,b,'photo',q,None,(cx,cy,z,z*1.035),dict(mv='z',bw=False,drop=False,fx=fx)))
# colour chapters: black/white > red > green > night > blue > green > gold > red
C(0,.6,'knee',0,40.76,1.28,half=1)
C(.6,1.2,'kick',.6,15.32,1.35,half=1)
B(1.2,'hood* look* front* side*')
B(1.6,'!beret:2 car jacket arena capr')           # red
B(2.2,'kit:2 nemz coat')
F(2.6,3.2,'orbit','troph')
C(3.2,3.8,'c1',3.2,.12,1.4,sat=1.25)
F(3.8,4.2,'doodle','ctrl')                        # red shirt on grass: over to green
B(4.2,'look side slide drib')
C(4.6,5.8,'drib',5.4,51.62,1.25,.55)
B(5.8,'!temple:2 look goal mubl wshot')
C(6.4,7.0,'arms',6.4,17.05,1.3)
C(7.0,7.4,'up',7.0,28.74,1.3)
B(7.4,'knee smile')
C(7.6,8.6,'stut',8.0,19.13,1.4,1.35)
B(8.6,'look:2 side fans')
B(9.0,'!front:2 glove panther grill ride')        # night
C(9.6,10.2,'walk',9.6,44.99,1.35)
B(10.2,'beanie:2 mutl scarf')
C(10.6,11.8,'rm',11.2,32.45,1.4,.86)              # impact on the kick, then a short slow follow-through
C(11.8,12.2,'close',11.8,36.44,1.3)
B(12.2,'!potm:2 shot goal mubr cap')              # blue
C(12.8,13.4,'c4',12.8,.12,1.4,fx='ui')
K(13.4,14.4,'colB')
B(14.4,'tri:2 london mutl scarf mask')
B(15.0,'mubr:2 potm fans')
C(15.4,16.0,'hush5',15.4,14.51,1.3)               # blue shirt on grass: over to green
B(16.0,'temple:2 ctrl2 smile look knee')
B(16.6,'drib:2 wshot side')
C(17.0,17.4,'up',17.0,29.24,1.3)
B(17.4,'mubl smile')
B(17.6,'troph:2 hood flag eif:2')
C(18.2,18.6,'fan',18.2,48.2,1.3)
F(18.6,19.2,'glass','cream')                      # gold and cream
B(19.2,'poster2:2 money:2 boot:2')
B(19.8,'coat:2 capr nemz kit car jacket beret hood arena')      # over to red
C(20.8,21.4,'hush',20.8,7.51,1.3,z=1.12)
B(21.4,'front:2 look temple')
B(21.8,'!side:2 ctrl2 arena coat knee')
C(22.4,23.0,'turn',22.4,37.28,1.4)
B(23.0,'mask:2 troph beret')
C(23.4,23.8,'c1',23.4,1.2,1.4,sat=1.25)
B(23.8,'kit car jacket capr')
C(24.2,24.6,'port',24.2,24.3,1.35)
C(24.6,25.0,'turn2',24.6,38.48,1.4)
B(25.0,'!fans:2 ctrl coat troph arena')
C(25.6,26.2,'flag',25.6,27.44,1.4)
F(26.2,26.8,'frame','smile')
B(26.8,'capr car mask hood')
B(27.2,'nemz:2 kit jacket arena ctrl2')
B(27.8,'side:2 beret coat')
B(28.2,'!cap:2 scarf potm knee beanie')           # red and blue, like the last clip
C(28.8,D,'cel',28.8,41.98,1.15,pop=1,fout=(29.75,29.99))
for a,b in zip(SHOTS,SHOTS[1:]):assert abs(a[1]-b[0])<1e-6,(a[:4],b[:4])
ST={round(a[0],2) for a in SHOTS}
assert all(k in ST or k in(5.4,8.0,11.2,29.4) for k in KICKS),[k for k in KICKS if k not in ST]      # there the ball is hit, or the last picture lands
