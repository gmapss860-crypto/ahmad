"""v9: faster. Every cut on the 0.2 s beat grid of song2, every ball contact on a measured strong accent, football at natural speed.
Sources: only the sharpest clips of 720p and up (n1, c1, c4, c5, c2 wide). No 540p, no soft clips."""
D=42.2
P=lambda a,b,n,cx,cy,z0,z1,lk,**o:(a,b,'photo',n,None,(cx,cy,z0,z1),dict(look=lk,**o))
C=lambda a,b,f,s,crop,lk,**o:(a,b,'clip',f,[(a,s),(b,s+b-a)],crop,dict(look=lk,**o))
hit=lambda T,src,a:src-(T-a)          # source start so that the contact at `src` lands on beat T
N='n1.mp4'
B=lambda t,L,lk,**o:[P(round(t+.2*i,1),round(t+.2*i+.2,1),n,cx,cy,1.0,1.04,lk,**o) for i,(n,cx,cy) in enumerate(L)]
SHOTS=[
 # 1 intro: black / dark red
 P(0,.6,'side',.55,.5,1.10,1.0,'dark'),P(.6,1.2,'rmcap',.5,.55,1.0,1.06,'dark'),P(1.2,1.6,'psscarf',.55,.5,1.05,1.0,'dark'),
 *B(1.6,[('komask',.5,.5),('rmpotm',.54,.45)],'dark'),
 (2.0,3.2,'cards',None,None,None,dict(look='dark')),
 *B(3.2,[('rmshot',.47,.5),('koshush',.45,.5),('brgoal',.5,.5),('v7/france',.42,.5)],'dark'),P(4.0,4.2,'cream',.48,0,1.32,1.36,'dark'),*B(4.2,[('wotemple',.48,.5),('wosmile',.46,.6)],'dark'),
 C(4.6,5.4,N,7.55,[(7.5,.52),(7.8,.47),(8.3,.49)],'dark'),*B(5.4,[('v7/look',.62,.5),('front',.585,.5)],'dark'),
 # 2 identity: Bayern red
 C(5.8,7.0,N,17.0,[(17,.5),(17.5,.48),(18,.56),(18.4,.50)],'red',shake=5.8),
 C(7.0,7.8,N,13.5,[(13,.45),(13.6,.38),(14.25,.44),(14.6,.53)],'red'),
 C(7.8,8.4,N,6.55,[(6.4,.595),(6.75,.585),(7.0,.63),(7.4,.72)],'red'),
 C(8.4,9.0,N,22.3,[(22,.69),(23.4,.69)],'red'),
 C(9.0,9.6,N,10.65,[(10.5,.47),(11.3,.45)],'red'),
 C(9.6,10.2,N,5.0,[(4.75,.62),(5.25,.54),(5.8,.55)],'red',raw=1),
 # 3 technique: dribble in the quiet bar, the shot lands on the hit
 C(10.2,12.8,N,hit(12.2,51.62,10.2),[(49.5,.53),(50.1,.54),(50.5,.60),(51,.66),(51.3,.60),(51.62,.56),(51.8,.52),(52.1,.56)],'neutral',shake=12.2),
 C(12.8,13.4,N,35.4,[(35,.63),(35.7,.62),(36.2,.6)],'neutral',z=1.12,cy=.6),
 C(13.4,14.6,N,hit(14.4,10.09,13.4),[(8.6,.46),(9.4,.47),(9.8,.50),(10.1,.53),(10.25,.54),(10.4,.56)],'neutral',punch=14.4),
 *B(14.6,[('woshot',.56,.5)],'neutral'),
 C(14.8,15.4,N,27.1,[(27,.61),(28,.62)],'neutral',z=1.1,cy=.56),
 C(15.4,16.0,N,37.6,[(37.2,.5),(39.6,.5)],'neutral'),
 C(16.0,17.2,N,hit(16.6,19.13,16.0),[(18.5,.36),(19.13,.40),(19.75,.46)],'neutral',punch=16.6),
 # short black and white burst on the stutter
 *B(17.2,[('psdrib',.52,.5),('v7/trophy',.5,.42),('brhood',.52,.5),('rmknee',.5,.5),('v7/street2',.5,.47),('koshush',.45,.5),('wofans',.52,.5)],'bw',bw=1),
 # 5 goals + 6 celebrations: Bayern red
 (18.6,20.6,'clip',N,[(18.6,31.25),(19.8,32.45),(20.6,33.19)],[(31.2,.57),(31.95,.60),(32.45,.63),(32.75,.57),(33.0,.50),(33.2,.47)],dict(look='red',z=1.06,cy=.54,punch=19.8)),
 C(20.6,21.8,N,40.5,[(40.5,.48),(40.9,.51),(41.3,.48),(41.8,.50)],'red',z=1.15,cy=.57,punch=20.8),
 C(21.8,22.4,N,42.5,[(42.6,.54),(43.0,.56),(43.4,.58)],'red',z=1.08,cy=.54),
 *B(22.4,[('psslide',.35,.55),('rmpotm',.54,.45),('rmshot',.47,.5)],'red'),
 C(23.0,23.8,'c1.mov',.1,[(.1,.55),(1.3,.526)],'red'),
 # free kick v Man United: run-up black and white, colour returns on the contact = phrase hit
 C(23.8,26.6,'c2.mov',hit(25.0,7.97,23.8),[(6.5,.9),(8.05,.9),(8.2,.80),(8.4,.63),(8.6,.44),(8.8,.28),(9.0,.22),(9.4,.22),(10.2,.25)],'mun',z=1.24,cy=1,bw=(23.8,25.0),shake=25.0),
 P(26.6,27.2,'mutl',.55,.5,1.0,1.08,'mun'),
 # 7 France
 P(27.2,27.8,'flag',.52,.5,1.0,1.08,'fra'),P(27.8,28.2,'eiffel',.502,0,1.26,1.34,'fra'),
 C(28.2,29.4,'c4.mov',.1,[(0,.40),(1.5,.40)],'fra'),
 # back to Bayern red, breath before the climax
 C(29.4,30.2,N,44.4,[(44.3,.68),(45,.66),(45.5,.67)],'red',z=1.15,cy=0),
 C(30.2,30.8,N,15.5,[(15.25,.41),(15.75,.38),(16.25,.41)],'red'),
 *B(30.8,[('brhood',.52,.5),('brbeanie',.6,.5),('kocoat',.55,.5)],'red'),
 P(31.4,32.0,'mubr',.47,.5,1.10,1.0,'climax'),P(32.0,32.6,'mutr',.5,.5,1.0,1.06,'climax'),P(32.6,33.0,'mubl',.44,.5,1.0,1.08,'climax'),
 # 8 climax: complete solo v Man United; shot on the last phrase hit, camera steps in on the beats
 C(33.0,39.0,'c5.mov',hit(37.8,6.72,33.0),[(1.6,.52),(2.0,.545),(2.4,.55),(2.8,.53),(3.2,.49),(3.6,.455),(4.0,.44),(4.4,.42),(4.8,.39),(5.2,.355),(5.6,.34),(6.0,.345),(6.3,.355),(6.72,.375),(6.85,.42),(7.0,.50),(7.3,.64),(7.55,.70),(8.3,.68)],'climax',
   steps=[(33.0,1.22),(34.0,1.36),(34.6,1.24),(35.8,1.38),(36.6,1.5),(37.2,1.26)],zend=(37.8,38.3,1.13),cy=.36,shake=37.8),
 C(39.0,40.0,'c5.mov',14.55,[(13.9,.53),(14.2,.55),(14.8,.585),(15.6,.59)],'climax',z=1.13,cy=0),
 # 9 end
 P(40.0,42.2,'front',.585,.5,1.14,1.0,'end',fout=(41.0,42.1)),
]
