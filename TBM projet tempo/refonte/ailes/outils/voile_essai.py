import sys, types, re, numpy as np
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.path.insert(0,"refonte/atelier/commun"); import chemin
import cotes_aile as G
P = types.ModuleType("P"); t = open("refonte/atelier/aile/pieces_aile_saumon.py", encoding="utf-8").read(); exec(compile(t[:t.index("# ================================================================== 6. VIS")],"saumon","exec"),P.__dict__)
O,n=G.plan_bout("saumon"); n=np.asarray(n,float)/np.linalg.norm(n); O=np.asarray(O,float); e=.032
X=np.cross(n,[0,1.,0]); X/=np.linalg.norm(X); Y=np.cross(n,X); Y=Y if Y[1]>0 else -Y; X=np.cross(Y,n)
def yp(x,a,face):
    w=np.linspace(1,34,700)*(-1 if face=="h" else 1); q=np.full(len(w),float(x))
    for _ in range(6): Z=P.pt(q,w); q=q+(x-Z[:,0])
    i=np.argsort(Z[:,2]); return float(np.interp(a,Z[i,2],Z[i,1]))
U0=eval(re.search(r"U0 = (\[.*?\])\n",t).group(1))
for x,*Yy in U0:
    r=[]
    for y,z in zip(Yy,(.13,2.0,3.1)):
        p=O+x*X+y*Y+(z+e)*n; s=1 if y<11 else -1; r.append("%+.3f"%(s*(p[1]+.06*s-yp(p[0],p[2],"b" if s>0 else "h"))))
    print("x loc %6.2f a %.1f  marge interieure (in)"%(x,p[2]),r)
