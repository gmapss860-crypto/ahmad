"""ball and player positions (from the real frames) -> output pixels for the overlays"""
import json,numpy as np,sys;sys.argv=['x'];sys.path.insert(0,'scripts/v7')
import edit as E;from timeline import SHOTS
r=E.R(.25,60)
def tr(T0,pts):
    sh=next(x for x in SHOTS if x[0]==T0);o=[];q=list(zip(*pts))
    for i in range(round((sh[1]-T0)*60)):
        T=T0+i/60;r.clip(sh,T);x,y,k=r.last;ts=np.interp(T,*zip(*sh[4]));f=r.cap[sh[3]][3].shape
        o.append([round(float((np.interp(ts,q[0],q[1])*f[1]-x)*k*4),1),round(float((np.interp(ts,q[0],q[2])*f[0]-y)*k*4),1)])
    return o
B=json.load(open('scripts/v7/ball.json'))
json.dump({k:tr(t,B[k]) for k,t in(('dgoal',18.6),('dduel',32.0),('dduelp',32.0),('ui',28.2))},open('work/fx/web/ov.json','w'))
