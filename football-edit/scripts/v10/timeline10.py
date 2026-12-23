"""v10: same form as the reference edits: 4:3, warm dark grade, photos every 0.1-0.2 s (often b/w then colour), short complete actions between.
Full-frame material only: 1080p clips c1/c4, the sharp shots of n1, the two requested Man United clips, photos of 948 px and wider."""
D=35.6
SHOTS=[]
def C(a,b,f,s,crop,**o):SHOTS.append((a,b,'clip',f,[(a,s),(b,round(s+b-a,3))],crop,o))
def B(t,dt,L):
    for i,x in enumerate(L):
        n,cx,cy,z=x[:4];SHOTS.append((round(t+dt*i,2),round(t+dt*(i+1),2),'photo',n,None,(cx,cy,z,z*1.03),dict(bw=1) if len(x)>4 else {}))
hit=lambda T,src,a:src-(T-a)
N='n1.mp4';bw=1
side=('side',.55,.5,1.0);front=('front',.58,.5,1.0);fra=('v7/france',.4,.0,1.12);look=('v7/look',.6,.5,1.0);cap=('rmcap',.5,.45,1.0);shot=('rmshot',.5,.55,1.0);knee=('rmknee',.5,.55,1.0);potm=('rmpotm',.5,.2,1.0)
mutl=('mutl',.5,.25,1.0);mutr=('mutr',.5,.75,1.0);mubl=('mubl',.5,.45,1.0);mubr=('mubr',.5,.0,1.0);troph=('v7/trophy',.5,.12,1.0);poster=('poster',.5,.5,1.0);boot=('boot',.5,.5,1.0);shirt=('shirt',.5,.3,1.34);cream=('cream',.45,.0,1.34);act=('v7/action',.45,.5,1.25)
slide=('psslide',.5,.5,1.0);drib=('psdrib',.5,.3,1.0);scarf=('psscarf',.5,.4,1.0);mask=('komask',.5,.1,1.0);shush=('koshush',.5,.45,1.0);goal=('brgoal',.5,.45,1.0);hood=('brhood',.5,.0,1.0);temple=('wotemple',.5,.62,1.0);smile=('wosmile',.5,.6,1.0);wshot=('woshot',.5,.2,1.0);fans=('wofans',.5,.1,1.0);beanie=('brbeanie',.5,.45,1.0)
W=lambda p:p+(1,)
# opening like the reference: knee slide, back 17, black and white
C(0,1.6,N,40.15,[(40.1,.5),(41.8,.5)],z=1.18,cy=1,bw=(0,9))
B(1.6,.1,[W(shot),shot,W(knee),knee,W(potm),potm,cap,look])
C(2.4,3.2,'c1.mov',.05,[(0,.46),(1.9,.5)],z=1.14,cy=1)
B(3.2,.1,[boot,shirt,poster,W(side),side,front])
C(3.8,6.4,N,hit(5.8,51.62,3.8),[(49.5,.53),(50.5,.58),(51,.62),(51.62,.55),(52.3,.52)],z=1.16,cy=1,shake=5.8)
B(6.4,.2,[W(temple),temple,W(goal),goal])
C(7.2,7.8,N,13.0,[(12.6,.45),(13.6,.41),(14.3,.45)],z=1.0)
B(7.8,.1,[W(troph),troph,W(cream),cream])
C(8.2,9.0,N,17.1,[(17,.5),(18.4,.52)],z=1.0,punch=8.4)
B(9.0,.1,[W(scarf),scarf,mask,W(slide),slide,act])
C(9.6,10.2,N,38.0,[(37,.55),(39,.55)],z=1.16,cy=1)
B(10.2,.2,[W(fans),fans,W(wshot),wshot])
SHOTS.append((11.0,12.8,'clip',N,[(11.0,31.25),(12.8,33.05)],[(31.2,.55),(32.45,.57),(32.9,.50),(33.2,.48)],dict(z=1.16,cy=1,shake=12.2)))
C(12.8,13.6,N,42.7,[(42.6,.55),(43.5,.57)],z=1.16,cy=1)
B(13.6,.1,[W(shush),shush,W(cap),cap,hood,W(drib),drib,smile])
C(14.4,15.6,N,hit(14.8,19.13,14.4),[(18.5,.42),(19.13,.46),(19.95,.56)],z=1.0,punch=14.8)
C(15.6,16.2,N,21.0,[(20.8,.62),(22,.62)],z=1.0)
B(16.2,.2,[W(mutl),mutl,W(mutr),mutr,mubl])
# free kick v Man United: black and white run-up, colour on the contact = hit 18.6
C(17.2,17.8,N,22.3,[(22,.62),(23.4,.62)],z=1.0)
C(17.8,20.0,'c2.mov',hit(18.6,7.97,17.8),[(6.5,.7),(8.05,.7),(8.25,.66),(8.5,.54),(8.8,.38),(9.0,.32),(10,.32)],z=1.26,cy=1,bw=(17.8,18.6),shake=18.6)
B(20.0,.1,[W(beanie),beanie,W(side),side])
B(20.4,.2,[W(mubr),mubr])
B(20.8,.4,[('flag',.52,.45,1.0),('eiffel',.5,.0,1.24)])
C(21.6,22.8,'c4.mov',.1,[(0,.40),(1.5,.40)],z=1.12,cy=.456)
B(22.8,.1,[W(fra),fra,W(look),look,poster,boot])
C(23.4,24.6,N,hit(24.2,10.09,23.4),[(9.2,.47),(10.1,.50),(10.45,.50)],z=1.0,punch=24.2)
B(24.6,.1,[W(mask),mask,W(goal),goal])
C(25.0,25.8,N,45.3,[(45,.60),(46.1,.62)],z=1.16,cy=1,shake=25.0)
B(25.8,.2,[W(mutr),mutr,W(mutl),mutl])
B(26.6,.1,[W(front),front,W(temple),temple,W(scarf),scarf,W(potm),potm])
C(27.4,28.2,N,7.55,[(7.5,.47),(8.4,.47)],z=1.0)
C(28.2,29.0,N,10.65,[(10.5,.47),(11.5,.46)],z=1.0)
# climax: the decisive part of the solo v Man United, shot on hit 31.4
C(29.0,32.6,'c5.mov',hit(31.4,6.72,29.0),[(4.0,.46),(4.8,.42),(5.6,.40),(6.72,.41),(6.9,.46),(7.1,.55),(7.4,.63),(8.2,.64)],steps=[(29.0,1.30),(29.4,1.45),(30.2,1.62),(30.8,1.36)],zend=(31.4,31.9,1.30),cy=.528,shake=31.4)
C(32.6,33.6,'c5.mov',14.6,[(14,.52),(16,.52)],z=1.12,cy=0)
# ending like the reference: portrait, pictures pop in on the beat, slow fade
SHOTS.append((33.6,D,'end','front',None,(.56,.5,1.06,1.0),dict(fout=(34.95,35.55))))
