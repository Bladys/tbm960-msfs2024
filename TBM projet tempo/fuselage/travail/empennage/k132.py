# k132.py : ajustement d'ensemble du capot de bielles sur six photos : points repères (x, t en avant de la ligne du tab, d sous la peau) et un petit décalage par photo ; puis arête basse extérieure
import numpy as np
from scipy.optimize import least_squares
from sansblender import E
from cam45 import tourne
from k129 import lire
V={"p2":(1,-10.),"bl":(1,-9.3),"ri":(1,-5.),"nx":(1,-10.),"fhahf554":(1,-10.),"ds":(-1,-2.6)}; EC={"p2":13.7,"bl":18.5,"ri":10.5,"nx":21.5,"fhahf554":8,"ds":8.3}; CAM={n:lire(n)[0] for n in V}
def pr(n,x,t,d):
    c,de=V[n]; x=np.atleast_1d(np.asarray(x,float)); a=E.ligne_tab_prof(x)+t; Q=np.stack([c*x,E.y_plan(x,a,-1)-d,a],1); return CAM[n](tourne(Q,de))
P0={"R":(44.4,1.2,.1),"Ri":(40.2,1.4,.1),"F":(42.2,5.26,.1),"Mt":(43.95,0,0),"Mb":(43.85,-.25,1.5),"Mi":(41.,.05,1.45),"T":(42.25,5.79,.05)}; DP={"R":.1,"Ri":.1,"F":.1,"Mt":0,"T":.05}
O=[("p2","R",3110.4,1226),("p2","F",3083,1232.5),("p2","Mt",3130.2,1224),("p2","Mb",3130.8,1247.4),("p2","Mi",3154.5,1254.5),
   ("bl","R",3061.5,1589.6),("bl","Ri",3138.8,1598.8),("bl","Mt",3073.8,1588),("bl","Mb",3077.0,1616.5),("bl","Mi",3125.8,1622.5),
   ("ri","R",5041.5,1963),("ri","F",5008,1983),("ri","Mt",5056,1960.5),("ri","Mb",5058.7,1978.6),
   ("nx","T",3842.5,2171),("nx","Mt",3968.7,2169),("nx","Mb",3970.8,2203),
   ("fhahf554","T",3520,997),("fhahf554","R",3558,994.5),("fhahf554","Mt",3566.5,993),("fhahf554","Mb",3567,1006),
   ("ds","R",369.5,921),("ds","Mb",358,932.5)]
K=list(P0); N=list(V)
def dep(v): return {k:v[3*i:3*i+3] for i,k in enumerate(K)},{n:v[3*len(K)+2*i:3*len(K)+2*i+2] for i,n in enumerate(N)}
def r(v):
    p,o=dep(v); L=[(pr(n,*p[k])[0]+o[n]-(u,w))/EC[n]/.06 for n,k,u,w in O]; L+=[[(p[k][2]-DP[k])/.05] for k in DP]; L+=[o[n]/EC[n]/(.35 if n!="ri" else .05) for n in N]; return np.concatenate(L)
def ajuste():
    v0=np.concatenate([np.concatenate([P0[k] for k in K]),np.zeros(2*len(N))]); s=least_squares(r,v0,loss="soft_l1"); return dep(s.x),s
if __name__=="__main__":
    (p,o),s=ajuste()
    for k in K: print("%-3s x %.2f t %.2f d %.2f   (a %.2f)"%(k,*p[k],float(E.ligne_tab_prof(p[k][0]))+p[k][1]))
    print({n:o[n].round(1).tolist() for n in N})
    for n,k,u,w in O: e=(pr(n,*p[k])[0]+o[n]-(u,w)); print("  %-9s %-3s reste px %5.1f %5.1f   in %5.2f %5.2f"%(n,k,*e,*(e/EC[n])))
