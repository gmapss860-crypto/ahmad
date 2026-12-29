# Keurt de timing van een edit. In events.json: {"wissels":[s,...],"klappen":[s,...]} in seconden vanaf het begin van de edit.
# python beatcheck.py lied.wav begin duur events.json
import sys,json
from slag import meet
f,a,d,ev=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),json.load(open(sys.argv[4]));U=meet(f,a,d);A=sorted((t,s,n) for n,z in U.items() for t,s in z)
fout=0;print('Wissels die niet op een hoorbare slag vallen (grens 30 ms):')
for w in ev['wissels']:
    if w>d:continue
    q=min(A,key=lambda q:abs(q[0]-w))
    if abs(q[0]-w)>.030:fout+=1;print(f'  {w:.3f}s  dichtstbij {q[2]} {(w-q[0])*1000:+.0f} ms')
print('Harde slagen waar niets in beeld gebeurt:');alle=ev['wissels']+ev['klappen'];gr=[]
for n,g in(('bas',.65),('snare',.90)):gr+=[(t,s,n) for t,s in U[n] if s>=g]
for t,s,n in sorted(gr):
    if min(abs(t-e) for e in alle)>.030:fout+=1;print(f'  {t:.3f}s {n} kracht {s}')
print('FOUTEN',fout,'van',len(ev['wissels']),'wissels en',len(gr),'harde slagen');sys.exit(fout>0)
