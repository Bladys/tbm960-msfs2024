import sys
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from arcs import *
import vecteur as V
R=sys.argv[1]+'/ref/'
for n,v0 in (('frein_couple',40.),('frein_plateau',21.)):
    L=[q for q in arcs(n,emax=.012,lmin=.7,v0=v0)]
    print('==',n)
    for q in sorted(L,key=lambda q:-q[2]):
        if abs(q[1])<.06: print('  r %6.3f  u %7.3f  v %7.3f  z %6.3f  L %5.2f  %6.0f %6.0f'%(q[0],q[1],q[2],-q[2]/math.sqrt(2),q[4],q[5],q[6]))
    P=np.concatenate(traits(n,v0=v0)); print(P.min(0),P.max(0))
