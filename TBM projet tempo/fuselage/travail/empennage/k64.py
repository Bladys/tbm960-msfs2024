# k64.py : joint avant du cône dans l'espace (N2PD de derrière x de profil), et sections de la coque aux mêmes a
import numpy as np
from sansblender import E
from k39 import cam,J
from k59 import ray,demi
B=[(3635.3,1704.9),(3636.4,1716.7),(3637.3,1727.7),(3638.4,1741.8),(3639.7,1755.9),(3644.7,1778.6),(3647.1,1785.7),(3650.2,1792.0),(3653.3,1798.3),(3657.3,1803.7),(3660.4,1806.9),(3667,1818),(3673.7,1831),(3673.7,1838.3),(3699.6,1835.1),(3709.8,1837.2),(3719.2,1839.0),(3761.6,1831.2)]
Q=np.array([(3173.7,1322.7),(3173.7,1331.2),(3174.0,1345.3),(3174.3,1356.6),(3174.9,1366.5),(3176.0,1376.4),(3177.5,1386.3),(3179.0,1391.9),(3181.1,1398.3),(3183.9,1403.9),(3187.0,1408.2),(3191.0,1413.1),(3195.2,1416.6),(3198.7,1418.8)])
if __name__=="__main__":
    P2,_=cam("p2")
    for uv in B:
        o,d=ray("bl",uv); t=np.linspace(200,420,4401); X=o+t[:,None]*d; p=P2(X); best=None
        for i in range(len(Q)-1):
            A,Bq=Q[i],Q[i+1]; u=np.clip(((p-A)@(Bq-A))/((Bq-A)@(Bq-A)),0,1); e=np.linalg.norm(p-A-u[:,None]*(Bq-A),axis=1); k=np.argmin(e)
            if best is None or e[k]<best[0]: best=(e[k],X[k])
        q=best[1]; s="bl (%.1f,%.1f)  x p2 : %.2f %.2f a %.2f (%.1f px ; modele x %.2f)"%(*uv,*q,best[0],demi(q[1],q[2]))
        for a0 in (-365.3,-366.0): t=(a0-o[2])/d[2]; q=o+t*d; s+=" | plan %.1f : %.2f %.2f (%.2f)"%(a0,q[0],q[1],demi(q[1],a0))
        print(s)
