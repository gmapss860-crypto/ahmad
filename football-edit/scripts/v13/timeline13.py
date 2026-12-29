"""v13: faster (clips 1.3x), clean centred slides on plain colours instead of collages, picture effects on the song's drops."""
D=20.2
SHOTS=[]
def C(a,b,f,at,src,crop,v=1.3,v2=None,**o):
    v2=v2 or v;SHOTS.append((a,b,'clip',f,[(a,src-(at-a)*v)]+([(at,src)] if a<at<b else [])+[(b,src+(b-at)*v2)],crop,o))
P=dict(shirt=('shirt',.5,.3,1.34),knee=('rmknee',.5,.42,1.0),goal=('brgoal',.5,.45,1.0),fans=('wofans',.5,.1,1.0),beret=('n/beret',.5,.42,1.0),scarf=('psscarf',.5,.4,1.0),cap=('rmcap',.5,.45,1.0),look=('v7/look',.6,.5,1.0),
 ctrl=('n/control',.5,.38,1.0),ctrl2=('n/control',.5,.62,1.05),drib=('psdrib',.5,.3,1.0),slide=('psslide',.5,.5,1.0),hood=('brhood',.5,.0,1.0),car=('n/f1',.5,.83,1.0),arena=('n/arena',.5,.53,1.0),poster=('poster',.5,.5,1.0),
 london=('n/london',.5,.47,1.0),mubr=('mubr',.5,.0,1.0),mutr=('mutr',.5,.75,1.0),mutl=('mutl',.5,.25,1.0),side=('side',.55,.5,1.0),shot=('rmshot',.5,.55,1.0),front=('front',.58,.5,1.0),wshot=('woshot',.5,.2,1.0),
 potm=('rmpotm',.5,.2,1.0),troph=('v7/trophy',.5,.12,1.0),smile=('wosmile',.5,.6,1.0),temple=('wotemple',.5,.62,1.0),cream=('cream',.45,.0,1.34),tri=('n/tricolor',.42,.5,1.0),eif=('eiffel',.5,.0,1.24),flag=('flag',.52,.45,1.0),
 fra=('v7/france',.4,.0,1.12),panther=('n/panther',.42,.4,1.15))
def B(t,seq):
    """'name' 0.1 s, 'name*' black and white, 'name:2' 0.2 s, '!name:4' drop effect (background turns red or blue, player stays), '#slide:2' clean slide"""
    for q in seq.split():
        n,_,d=q.partition(':');d=int(d or 1)/10;bw=n.endswith('*');n=n.strip('*');drop=n[0]=='!';n=n.strip('!')
        if n[0]=='#':SHOTS.append((round(t,2),round(t+d,2),'slide',n[1:],None,None,{}))
        else:
            a,cx,cy,z=P[n];SHOTS.append((round(t,2),round(t+d,2),'photo',a,None,(cx,cy,z,z*1.035),dict(mv='z' if d>.15 else 'n',bw=bw,drop=drop)))
        t+=d
N='n1.mp4'
C(0,.8,N,0,40.76,[(40,.5),(42,.5)],z=1.12,cy=1,half=1)
B(.8,'#shirt:2 knee* knee goal* goal fans* fans')
C(1.6,2.4,'c1.mov',1.6,.12,[(0,.46),(1.9,.5)],z=1.14,cy=1,sat=1.25)
B(2.4,'!troph:4 #trophy:2 #boot:2 !cap:4 beret* beret scarf* scarf')
B(4.0,'panther:2 look* look')
C(4.4,6.0,N,5.8,51.62,[(49.5,.53),(50.5,.58),(51,.62),(51.62,.55),(52.3,.52)],z=1.16,cy=1,shake=5.8,drop=5.8)
B(6.0,'ctrl* ctrl ctrl2:2 drib* drib')
C(6.6,7.2,N,6.6,17.05,[(17,.5),(18.4,.52)],z=1.0,punch=7.0)
B(7.2,'car:2 #17:2 arena:2 poster:2')
C(8.0,9.0,N,8.4,19.13,[(18.4,.42),(19.13,.46),(19.95,.56)],z=1.0,punch=8.4)
B(9.0,'london:2 mubr* mubr mutr* mutr mutl:2 slide:2')
C(10.0,10.8,N,10.0,45.0,[(45,.60),(46.1,.62)],z=1.16,cy=1)
B(10.8,'shot* shot wshot:2 !side:2')
C(11.4,12.8,N,12.2,32.45,[(31.2,.55),(32.45,.57),(32.9,.50),(33.2,.48)],1.3,1.25,z=1.16,cy=1,shake=12.2,drop=12.2)
B(12.8,'potm* potm !temple:4 #smile:2')
B(13.6,'tri:2 eif:2 #stars:2 flag:2')
C(14.4,15.2,'c4.mov',14.4,.12,[(0,.40),(1.5,.40)],z=1.12,cy=.456)
B(15.2,'#france:2 !fra:2')
C(15.6,17.4,'c5.mov',16.6,6.72,[(4.0,.46),(4.8,.42),(5.6,.40),(6.72,.41),(6.9,.46),(7.1,.55),(7.4,.63),(8.2,.64)],steps=[(15.6,1.62),(16.0,1.42)],zend=(16.6,17.0,1.30),cy=.528,shake=16.6,sat=1.15)
C(17.4,18.0,'c5.mov',17.4,14.5,[(14,.52),(16,.52)],z=1.12,cy=0,sat=1.1)
B(18.0,'cream* cream hood* hood !front:2')
C(18.6,D,N,18.6,42.0,[(42.0,.53),(43.0,.55),(43.9,.57)],1.1,z=1.16,cy=1,pop=1,drop=18.6,fout=(20.0,20.19))
i=next(k for k,s in enumerate(SHOTS) if s[0]==18.4)
