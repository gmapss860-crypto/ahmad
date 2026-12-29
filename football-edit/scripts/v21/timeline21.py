"""v21 (30 s), original song. The beat map is the set of yellow beat dots in the user's own CapCut project (DOTS, read from the screen recording).
Every main picture changes on a dot. Photos run at 0.1 s like the second example video, short clips in between."""
import os,sys
D=30.0
DOTS=(.6,1.4,2.0,2.6,3.2,3.8,4.6,5.4,6.4,7.4,8.2,9.0,9.8,10.6,11.4,12.2,13.0,13.8,14.6,15.4,16.2,17.0,17.8,18.6,19.4,20.2,21.0,21.8,22.6,23.4,24.2,25.0,25.8,26.6,27.4,28.2,29.0,29.8)
MAIN=(5.8,12.2,18.6,25.0,28.2);DROPS=(1.4,2.6)+tuple(sorted(MAIN+(9.0,15.4,21.8)))      # 5.8 is the one hard drum hit between two dots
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
C(.6,1.0,'kick',.6,15.32,1.35,half=1)
B(1.0,'hood* look* front* side*')
B(1.4,'!beret:2 car jacket arena capr')           # red
C(2.0,2.6,'c1',2.0,.12,1.4,sat=1.25)
F(2.6,3.4,'orbit','troph')
B(3.4,'nemz kit coat ctrl2')
C(3.8,4.2,'port',3.8,24.3,1.35)
F(4.2,4.6,'doodle','ctrl')                        # red shirt on grass: over to green
B(4.6,'look side slide drib')
C(5.0,5.8,'drib',5.4,51.62,1.4,.55)
B(5.8,'!temple:2 look goal mubl wshot')
C(6.4,7.0,'arms',6.4,17.05,1.3)
C(7.0,7.4,'up',7.0,28.74,1.3)
B(7.4,'knee smile side drib')
C(7.8,8.6,'stut',8.2,19.13,1.4)
B(8.6,'look side fans slide')
B(9.0,'!front:2 glove panther grill ride mutl scarf')      # night
C(9.8,10.4,'walk',9.8,44.99,1.35)
B(10.4,'beanie mask')
C(10.6,11.8,'rm',11.4,32.45,1.35,1.2)
C(11.8,12.2,'close',11.8,36.44,1.3)
B(12.2,'!potm:2 shot fans goal mubr slide cap')   # blue
C(13.0,13.6,'c4',13.0,.12,1.4,fx='ui')
B(13.6,'fra tri')
K(13.8,14.6,'colB')
B(14.6,'london mutl scarf mubr mask potm fans mubl')
C(15.4,16.2,'hush5',15.4,14.51,1.2)               # blue shirt on grass: over to green
B(16.2,'temple:2 ctrl2 smile look knee drib wshot')
C(17.0,17.4,'up',17.0,29.24,1.3)
B(17.4,'hood troph flag eif')
C(17.8,18.6,'fan',17.8,48.12,1.25)
F(18.6,19.4,'glass','cream')                      # gold and cream
B(19.4,'poster2:2 money:2 boot:2 cream:2')
B(20.2,'coat capr nemz kit car jacket beret hood')# over to red
C(21.0,21.8,'hush',21.0,7.51,1.1,z=1.12)
B(21.8,'!side:2 ctrl2 arena coat mask knee ctrl')
C(22.6,23.2,'turn',22.6,37.28,1.4)
B(23.2,'hood beret')
B(23.4,'front look troph temple')
C(23.8,24.2,'c1',23.8,1.2,1.4,sat=1.25)
B(24.2,'kit car jacket capr')
C(24.6,25.0,'turn2',24.6,38.48,1.4)
B(25.0,'!fans:2 ctrl coat troph beret arena hood')
C(25.8,26.4,'flag',25.8,27.44,1.4)
B(26.4,'car mask')
F(26.6,27.4,'frame','smile')
B(27.4,'capr nemz:2 kit jacket arena ctrl2 hood')
B(28.2,'!cap:2 scarf potm knee beanie mutl mubr') # red and blue, like the last clip
C(29.0,D,'cel',29.0,41.98,1.15,pop=1,fout=(29.75,29.99))
for a,b in zip(SHOTS,SHOTS[1:]):assert abs(a[1]-b[0])<1e-6,(a[:4],b[:4])
ST={round(a[0],2) for a in SHOTS}
assert all(d in ST or d in(3.2,5.4,8.2,11.4,29.8) for d in DOTS),[d for d in DOTS if d not in ST]      # those five carry a kick of the ball, a ring turn or the last fade
_l={}
for a in SHOTS:
    k=a[3]
    if a[2]=='photo':
        if k in _l and 0<a[0]-_l[k]<1.5 and k!='n/control':print('repeat',k,_l[k],a[0])
        _l[k]=a[0]
