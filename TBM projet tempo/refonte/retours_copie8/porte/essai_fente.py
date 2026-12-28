import sys,time; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np; t=time.time()
c=sys.argv[1]
import pieces6_fente as PF
if c=="g": import pieces6_prise as PR; m=PR.ebrasement()
else: import pieces6_prise as PR; m=PR.ebrasement(-1)
print(c,m.V.shape,len(m.F),PF.mesures(),round(time.time()-t,1)); np.savez("refonte/retours_copie8/porte/fente_%s.npz"%c,V=m.V,N=m.N,F=m.F,T=m.T.astype(str))
