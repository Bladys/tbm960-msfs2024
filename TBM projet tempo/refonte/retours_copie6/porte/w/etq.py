import sys,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6"]
import peau as K,pieces6_porte as PO; IN=25.4
c=K.C("vitre_porte"); ext,_=K.decoupe("porte_haut",1.5,PO.COINS)
print(type(ext))
L=np.linspace(0,c.L if hasattr(c,"L") else c.l[-1],1); 
qg=c.a(np.arange(0,c.l[-1],2.0)); qe=np.asarray(ext.q if hasattr(ext,"q") else ext)
V=[np.array(v.a) if hasattr(v,'a') else None for v in []]
O=np.array([.32,.566,-3.62])/.0254
from scipy.spatial import cKDTree
import itertools
# repere local : S presque plan ; mesurer avec distances 3D des bords
Pg,Pe=K.point(qg),K.point(qe)
for x in range(480,720,10):
    P=K.point(c.a(np.array([x])))[0]; T=K.point(c.a(np.array([x+4.])))[0]-K.point(c.a(np.array([x-4.])))[0]; T/=np.linalg.norm(T); M=K.normale(c.a(np.array([x])))[0]; W=np.cross(M,T); W/=np.linalg.norm(W)
    f=lambda R:np.stack([(R-P)@W,(R-P)@T],1)*IN
    g,e=f(Pg),f(Pe); s=np.sign(np.median(e[abs(e[:,1])<60][:,0])); r=[]
    for h in (50,):
        m=abs(g[:,1])<h/2; me=(abs(e[:,1])<h/2)&(np.linalg.norm(e,axis=1)<250); r.append((round(float((s*g[m,0]).max()),1),round(float((s*e[me,0]).min()),1) if me.any() else None))
    v=O-P; print(x,P.round(1),"glace,bord",r,"oeil mm",round(np.linalg.norm(v)*IN),"incidence S",round(float(np.degrees(np.arcsin(abs(v@M)/np.linalg.norm(v)))),1))
