import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from projette import *
np.set_printoptions(precision=2, suppress=True, linewidth=170)
for n,(im,k,sx,p) in {"E g ext":("E",1,1,[(2318,1800),(2345,1900),(2380,2040),(2420,2180),(2455,2300),(2485,2440)]),"E g int":("E",1,-1,[(3405,1820),(3440,1960),(3470,2100),(3465,2200),(3441,2241),(3400,2280),(3365,2306),(3310,2322),(3259,2329)]),
  "A d ext":("A",-1,1,[(4800,2200),(4800,2300)]),"D d ext":("D",-1,1,[(3742,2109)])}.items():
    r=rel(im,k,sx,p); print(n,"\n t",r[:,0].round(2),"\n angle",r[:,1].round(0),"\n ecart",r[:,5].round(1))
