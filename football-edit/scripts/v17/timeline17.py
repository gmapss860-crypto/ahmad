"""v17 (30 s), original song, a different picture every 0.1 s: every drop of the song starts a burst of pictures, clips run between the drops and end on the next one."""
import os,sys
D=30.0
MAIN=(5.8,12.2,18.6,25.0,28.2);DROPS=(1.6,2.6)+tuple(sorted(MAIN+(9.0,15.4,21.8)))
SHOTS=[]
# source ranges: file, from, to, crop track, zoom, vertical, enhanced earlier in v14
SEG=dict(knee=('n1.mp4',40.74,41.80,[(40,.5),(42,.5)],1.12,1),kick=('n1.mp4',15.3,16.3,[(15,.45),(15.4,.46),(16.4,.40)],1.0,.5),drib=('n1.mp4',50.1,51.9,[(49.5,.53),(50.5,.58),(51,.62),(51.62,.55),(52.3,.52)],1.16,1),
 stut=('n1.mp4',18.5,20.12,[(18.4,.42),(19.13,.46),(19.95,.56)],1.0,.5),walk=('n1.mp4',44.98,45.98,[(45,.60),(46.1,.62)],1.16,1),rm=('n1.mp4',31.22,32.96,[(31.2,.55),(32.45,.57),(32.9,.50),(33.2,.48)],1.16,1),
 flag=('n1.mp4',27.42,28.42,[(27,.58),(28.5,.60)],1.16,1),arr=('n1.mp4',24.98,25.98,[(24.9,.62),(26,.62)],1.12,1),up=('n1.mp4',28.72,29.52,[(28.5,.52),(29.6,.50)],1.16,1),fan=('n1.mp4',48.1,49.1,[(48,.52),(49.5,.52)],1.16,1),hush=('n1.mp4',7.5,8.46,[(7,.5),(9,.5)],1.0,.5),arms=('n1.mp4',17.03,18.02,[(17,.5),(18.4,.52)],1.0,.5),cel=('n1.mp4',41.98,43.8,[(42.0,.53),(43.0,.55),(43.9,.57)],1.16,1),
 solo=('c5.mov',5.48,7.5,[(4.0,.46),(4.8,.42),(5.6,.40),(6.72,.41),(6.9,.46),(7.1,.55),(7.4,.63),(8.2,.64)],1.3,.528),hush5=('c5.mov',14.5,15.5,[(14,.52),(16,.52)],1.12,0))
def C(a,b,seg,at,src,v=1.2,v2=None,**o):
    v2=v2 or v
    f,lo,hi,crop,z,cy=SEG[seg] if seg in SEG else (seg+'.mov',0,9,*{'c1':([(0,.46),(1.9,.5)],1.14,1),'c4':([(0,.40),(1.5,.40)],1.12,.456)}[seg])
    k=[(a,src-(at-a)*v)]+([(at,src)] if a<at<b else [])+[(b,src+(b-at)*v2)];assert seg not in SEG or (k[0][1]>=lo-.03 and k[-1][1]<=hi+.03),(seg,k)
    o.setdefault('z',z);o.setdefault('cy',cy);o['seg']=seg;SHOTS.append((a,b,'clip',f,k,crop,o))
P=dict(knee=('rmknee',.5,.42,1.0),goal=('brgoal',.5,.45,1.0),fans=('wofans',.5,.1,1.0),beret=('n/beret',.5,.42,1.0),scarf=('psscarf',.5,.4,1.0),cap=('rmcap',.5,.45,1.0),look=('v7/look',.6,.5,1.0),
 ctrl=('n/control',.5,.38,1.0),ctrl2=('n/control',.5,.62,1.05),drib=('psdrib',.5,.3,1.0),slide=('psslide',.5,.5,1.0),hood=('brhood',.5,.0,1.0),car=('n/f1',.5,.83,1.0),arena=('n/arena',.5,.53,1.0),poster=('poster',.5,.5,1.0),
 london=('n/london',.5,.47,1.0),mubr=('mubr',.5,.0,1.0),mubl=('mubl',.5,.2,1.0),mutr=('mutr',.5,.75,1.0),mutl=('mutl',.5,.25,1.0),side=('side',.55,.5,1.0),shot=('rmshot',.5,.55,1.0),front=('front',.58,.5,1.0),wshot=('woshot',.5,.2,1.0),
 potm=('rmpotm',.5,.2,1.0),troph=('v7/trophy',.5,.12,1.0),smile=('wosmile',.5,.6,1.0),temple=('wotemple',.5,.62,1.0),cream=('cream',.45,.0,1.34),tri=('n/tricolor',.42,.5,1.0),eif=('eiffel',.5,.0,1.24),flag=('flag',.52,.45,1.0),
 fra=('v7/france',.4,.0,1.12),panther=('n/panther',.42,.4,1.15),beanie=('brbeanie',.5,.3,1.0),coat=('kocoat',.5,.2,1.0),mask=('komask',.5,.3,1.0))
def B(t,seq):
    """'name' 0.1 s, 'name*' black and white, ':2' 0.2 s, '!name' drop effect, '#slide' clean slide"""
    for q in seq.split():
        n,_,d=q.partition(':');d=int(d or 1)/10;bw=n.endswith('*');n=n.strip('*');drop=n[0]=='!';n=n.strip('!')
        if n[0]=='#':SHOTS.append((round(t,2),round(t+d,2),'slide',n[1:],None,None,{}))
        else:
            a,cx,cy,z=P[n];SHOTS.append((round(t,2),round(t+d,2),'photo',a,None,(cx,cy,z,z*1.035),dict(mv='z' if d>.15 else 'n',bw=bw,drop=drop)))
        t+=d
def K(a,b,n):SHOTS.append((a,b,n,None,None,None,{}))
C(0,.8,'knee',0,40.76,half=1)
C(.8,1.6,'kick',.8,15.32,half=1)
B(1.6,'#shirt knee goal fans look cap beret* scarf side hood')
K(2.6,3.6,'colA')
B(3.6,'side* beret arena panther look mask*')
C(4.2,5.8,'drib',5.4,51.62,v2=.55)      # slows down after the shot: ball in view until the drop
B(5.8,'!cap:2 scarf hood ctrl ctrl2 drib slide #17 car beret shot wshot goal fans* beanie arena temple poster')
C(7.7,9.0,'stut',8.2,19.13)
B(9.0,'!mubr:2 london mubl mutr mutl mubr* look* front')
C(9.9,10.8,'walk',9.9,44.99,1.1)
C(10.8,12.2,'rm',11.8,32.45,frame=(10.8,11.2))
B(12.2,'!troph:2 potm smile shot temple knee wshot* arena slide* fans drib goal* cap* #smile #trophy')
C(13.8,14.6,'hush5',13.8,14.51)
C(14.6,15.4,'flag',14.6,27.44)
K(15.4,16.4,'colB')
B(16.4,'fra flag eif #stars tri fra*')
C(17.0,18.6,'solo',18.0,6.72,steps=[(17.0,1.62),(17.4,1.42)],zend=(18.0,18.4,1.30),sat=1.15,frame=(17.0,17.4))
B(18.6,'!front:2 cream side temple* hood* cap scarf* beanie look* mask* beret panther ctrl* troph* smile')
C(20.2,21.0,'c1',20.2,.12,sat=1.25)
C(21.0,21.8,'hush',21.0,7.49)
B(21.8,'!side:2 fra smile* knee potm* ctrl london mubr mutl* car goal temple #17 look arena')
C(23.4,24.2,'arms',23.4,17.05)
C(24.2,25.0,'c4',24.2,.12)
B(25.0,'!temple:2 troph hood scarf cream front* cap knee* side*')
C(26.0,26.8,'arr',26.0,25.0)
C(26.8,27.4,'up',26.8,28.75)
C(27.4,28.2,'fan',27.4,48.12)
B(28.2,'!cap:2')
C(28.4,D,'cel',28.4,41.98,1.13,pop=1,fout=(29.75,29.99))
for a,b in zip(SHOTS,SHOTS[1:]):assert abs(a[1]-b[0])<1e-6,(a[:4],b[:4])
