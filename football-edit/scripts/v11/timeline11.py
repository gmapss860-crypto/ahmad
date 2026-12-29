"""v11: follows the user's reference edit (d1): ~22 s, photo bursts at 0.1 s in themes, b-roll as metaphor before each action,
club clips 1.3x, broadcast slow motion brought back to about real speed. Ball contacts on 5.8 / 8.4 / 10.2 / 12.2 / 18.6."""
D=21.8
SHOTS=[]
def C(a,b,f,at,src,v,crop,**o):          # source time `src` lands on beat `at`, played at speed v (or (before,after))
    v0,v1=v if isinstance(v,tuple) else (v,v);k=[(a,src-(at-a)*v0)]+([(at,src)] if a<at<b else [])+[(b,src+(b-at)*v1)]
    SHOTS.append((a,b,'clip',f,k,crop,o))
def B(t,L,dt=.1):
    for x in L:
        x,d=(x if isinstance(x[0],tuple) else (x,dt));n,cx,cy,z=x[:4]
        SHOTS.append((round(t,2),round(t+d,2),'photo',n,None,(cx,cy,z,z*(1.03 if d<.15 else 1.07)),dict(bw=1) if len(x)>4 else {}));t+=d
W=lambda p:p+(1,)
N='n1.mp4'
shirt=('shirt',.5,.3,1.34);knee=('rmknee',.5,.42,1.0);goal=('brgoal',.5,.45,1.0);fans=('wofans',.5,.1,1.0);f17=('n/f1',.52,.29,1.02);wshot=('woshot',.5,.2,1.0)
beret=('n/beret',.5,.42,1.0);cap=('rmcap',.5,.45,1.0);panther=('n/panther',.5,.4,1.0);medal=('n/medal',.5,.505,1.0);mask=('komask',.5,.1,1.0);scarf=('psscarf',.5,.4,1.0)
drib=('psdrib',.5,.3,1.0);ctrl=('n/control',.5,.38,1.0);ctrl2=('n/control',.5,.62,1.05);slide=('psslide',.5,.5,1.0);act=('v7/action',.45,.5,1.25);car=('n/f1',.5,.83,1.0);arena=('n/arena',.5,.53,1.0)
boot=('boot',.5,.5,1.0);poster=('poster',.5,.5,1.0);london=('n/london',.5,.47,1.0);mubr=('mubr',.5,.0,1.0);mutr=('mutr',.5,.75,1.0);mutl=('mutl',.5,.25,1.0);mubl=('mubl',.5,.45,1.0)
shot=('rmshot',.5,.55,1.0);potm=('rmpotm',.5,.2,1.0);troph=('v7/trophy',.5,.12,1.0);hood=('brhood',.5,.0,1.0);tri=('n/tricolor',.42,.5,1.0);eif=('eiffel',.5,.0,1.24);flag=('flag',.52,.45,1.0)
fra=('v7/france',.4,.0,1.12);look=('v7/look',.6,.5,1.0);temple=('wotemple',.5,.62,1.0);side=('side',.55,.5,1.0);front=('front',.58,.5,1.0);shush=('koshush',.5,.45,1.0);cream=('cream',.45,.0,1.34);smile=('wosmile',.5,.6,1.0)
# 1 intro: halftone knee slide, then everything "17"
C(0,1.2,N,0,40.2,1.33,[(40.1,.5),(41.8,.5)],z=1.18,cy=1,half=1)
B(1.2,[shirt,W(knee),knee,W(goal),goal,W(fans),fans,f17])
SHOTS.append((2.0,3.0,'cards',None,None,None,{}))
C(3.0,3.8,'c1.mov',3.0,.1,1.3,[(0,.46),(1.9,.5)],z=1.14,cy=1)
# 2 cold: panther, masks
B(3.8,[W(beret),beret,(panther,.2),cap,mask,W(scarf),scarf])
C(4.6,6.0,N,5.8,51.62,(1.75,1.6),[(49.5,.53),(50.5,.58),(51,.62),(51.62,.55),(52.3,.52)],z=1.16,cy=1,shake=5.8)
B(6.0,[W(ctrl),ctrl,ctrl2,W(drib),drib,slide])
C(6.6,7.2,N,6.6,17.05,1.3,[(17,.5),(18.4,.52)],z=1.0,punch=7.0)
# 3 speed: race car, stadium, shot
B(7.2,[(car,.2),(arena,.2),boot,poster,W(look),look])
C(8.0,8.8,N,8.4,19.13,(1.5,1.5),[(18.5,.42),(19.13,.46),(19.95,.56)],z=1.0,punch=8.4)
# 4 London: Palace, free kick v Man United
B(8.8,[(london,.2),W(mubr),mubr,W(mutr),mutr,W(mutl),mutl])
C(9.6,11.0,'c2.mov',10.2,7.97,1.3,[(6.5,.7),(8.05,.7),(8.25,.66),(8.5,.54),(8.8,.38),(9.0,.32),(10,.32)],z=1.26,cy=1,bw=(9.6,10.2),shake=10.2)
B(11.0,[W(side),side,front,W(wshot),W(shot),shot])
# 5 Real Madrid goal, trophies
C(11.6,12.8,N,12.2,32.45,(2.0,1.25),[(31.2,.55),(32.45,.57),(32.9,.50),(33.2,.48)],z=1.16,cy=1,shake=12.2)
B(12.8,[W(potm),potm,W(troph),troph,(medal,.2)])
C(13.4,14.2,N,13.4,45.0,1.3,[(45,.60),(46.1,.62)],z=1.16,cy=1)
# 6 France
B(14.2,[(tri,.2),(eif,.2),flag,W(fra)])
C(14.8,15.6,'c4.mov',14.8,.1,1.3,[(0,.40),(1.5,.40)],z=1.12,cy=.456)
B(15.6,[W(temple),temple,W(hood),hood,W(shush),shush,smile,cream,mubl,front])
# 7 climax: solo v Man United
C(16.6,19.6,'c5.mov',18.6,6.72,1.3,[(4.0,.46),(4.8,.42),(5.6,.40),(6.72,.41),(6.9,.46),(7.1,.55),(7.4,.63),(8.2,.64)],steps=[(16.6,1.30),(17.0,1.45),(17.6,1.62),(18.0,1.42)],zend=(18.6,19.0,1.30),cy=.528,shake=18.6)
C(19.6,20.2,'c5.mov',19.6,14.55,1.3,[(14,.52),(16,.52)],z=1.12,cy=0)
# 8 ending like the reference: celebration, pictures pop in on the beat
C(20.2,D,N,20.2,42.15,1.0,[(42.1,.55),(43.0,.55),(43.8,.57)],z=1.16,cy=1,pop=1,fout=(21.5,21.78))
