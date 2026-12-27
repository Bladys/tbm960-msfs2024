# k59.py : le joint du bout de cône (a ~ -386) dans l'espace : N2PD de derrière x N2PD de profil
import numpy as np
from sansblender import E
from k39 import cam,J
def ray(n,uv):
    C=J[n]; R=np.array(C["R"]); d=np.array([(uv[0]-C["w"]/2)/C["f"],(uv[1]-C["h"]/2)/C["f"],1.])@R; return np.array(C["pos"]),d/np.linalg.norm(d)
def demi(y,a): s=E._section(a); m=s[:,1]; o=np.argsort(m); return float(np.interp(y,m[o],s[o,0]))
B=[(455,380),(470,440),(480,500),(487,560),(495,610),(505,650),(515,690),(535,725),(570,752),(620,775),(700,790),(800,796),(900,793),(1000,787),(1100,775),(1180,765),(1230,748)]; B=[(3730+x/8.1,1630+y/8.1) for x,y in B]
Q=[(510,1320),(530,1400),(552,1470),(575,1550),(595,1610),(618,1645)]; Q=[(3380+x/11.04,1270+(y-893.6)/11.04) for x,y in Q]+[(3442.5,1346.2),(3458.9,1350.0)]; Q=np.array(Q); print("p2",Q.round(1).tolist())
P2,c2=cam("p2"); print("p2 w,h",c2["w"],c2["h"],"pos",np.round(c2["pos"],1)); print("bl pos",np.round(J["bl"]["pos"],1))
for uv in B:
    o,d=ray("bl",uv); s="bl (%.1f,%.1f)"%uv
    # avec la photo de profil
    t=np.linspace(200,420,4401); X=o+t[:,None]*d; p=P2(X); best=None
    for i in range(len(Q)-1):
        A,Bq=Q[i],Q[i+1]; u=np.clip(((p-A)@(Bq-A))/((Bq-A)@(Bq-A)),0,1); e=np.linalg.norm(p-A-u[:,None]*(Bq-A),axis=1); k=np.argmin(e)
        if best is None or e[k]<best[0]: best=(e[k],X[k])
    q=best[1]; s+="  x p2 : %.2f %.2f a %.2f (ecart %.1f px ; modele x %.2f)"%(*q,best[0],demi(q[1],q[2]))
    t=(-386-o[2])/d[2]; q=o+t*d; s+="  | plan -386 : %.2f %.2f (modele %.2f)"%(q[0],q[1],demi(q[1],-386)); print(s)
