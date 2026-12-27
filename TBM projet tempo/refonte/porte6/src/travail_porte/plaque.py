import sys; sys.path[:0]=["refonte/porte6/src"]
import numpy as np, peau as K, pieces6_porte as M
m,D=M.plaque()
for d in D:
    o,n,x=(np.array(d[k],float) for k in "onx"); n/=np.linalg.norm(n); x-=(x@n)*n; x/=np.linalg.norm(x); y=np.cross(n,x); P=m.V-o; u,v,h=P@x,P@y,P@n; g=(m.N@n)>.5
    for a in np.arange(-4.9,4.95,.7): k=g&(abs(u-a)<.22); print(d["nom"],a.round(1),(v[k].min().round(2),v[k].max().round(2)) if k.any() else None,end=" | ")
    print("\n il faut +-",d["h"]/2,"sur +-",d["l"]/2,"u",u.min().round(2),u.max().round(2))
