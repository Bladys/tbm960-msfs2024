# k75.py : cuvette du flanc et vis du bout, reportées sur la nouvelle coque (N2PD de derrière, décalage d'image 5.5, -3 compris)
import numpy as np
from sansblender import E
from k39 import cam
from k70 import coque_p
from scipy.optimize import least_squares
P,_=cam("bl"); P2,_=cam("p2"); LOI=(5.0,-377.5,-394,2.3,.3)
f=lambda T,A:coque_p(T,A,LOI)
def inv(uv,sh,fc,t0,a0):
    g=lambda x: P(fc(np.array([x[0]]),np.array([x[1]])))[0]+sh-uv
    r=least_squares(g,[t0,a0],x_scale=[.05,.5]); q=fc(np.array([r.x[0]]),np.array([r.x[1]]))[0]; return q,np.hypot(*r.fun)
C=E.CREUX; Q=E.coque(E.th_y(C[:,1],C[:,0]),C[:,0]); u=P(Q); print("ancien contour (a,y) -> px bl",u.round(1).tolist())
D=np.array([(3751,1709),(3754.7,1714),(3759.6,1718.9),(3764.6,1723.8),(3770.7,1727.5),(3776.9,1723.2),(3784.3,1719.5),(3789.3,1715.2),(3791.4,1709)])
print("bord bas lu sur la photo, sur la nouvelle coque :")
for uv in D: q,e=inv(uv,np.array([5.5,-3.0]),f,1.9,-383.0); print("  px",uv.tolist(),"-> x %.2f y %.2f a %.2f (%.2f px)"%(*q,e))
print("ancien contour, memes px sans decalage, sur la nouvelle coque :")
for uv,c in zip(u,C): q,e=inv(uv,np.zeros(2),f,1.8,c[0]); print("  (a %.2f y %.2f) -> x %.2f y %.2f a %.2f (%.2f px)"%(*c,*q,e))
V=E.VIS_RACINE[11:15]; Qa=E.coque(E.th_y(V[:,0],V[:,1]),V[:,1]); print("vis : ancien x",Qa[:,0].round(2).tolist())
from k66 import *
th=np.linspace(1.2,3.1,400)
for (y,a) in V:
    q=f(th,np.full(400,a)); i=np.argmin(np.abs(q[:,1]-y)); print("  vis y %.2f a %.2f : x nouveau %.2f ; px bl %s p2 %s"%(y,a,q[i,0],P(q[i:i+1])[0].round(1).tolist(),P2(q[i:i+1])[0].round(1).tolist()))
