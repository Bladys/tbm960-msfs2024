# k131.py : guignols triangulaires des tabs de profondeur : points vus sur cinq photos rabattus sur le plan x de la plaque -> (t en arrière de la ligne du tab, d sous la peau)
import numpy as np
from scipy.optimize import least_squares
from sansblender import E
from cam45 import tourne
from k129 import lire
V={"p2":(1,-10.,(-.4,-.2)),"nx":(1,-10.,(1.5,11.2)),"fhahf554":(1,-10.,(-.5,3.6)),"ds":(-1,-2.6,(-.5,-1.5)),"ri":(1,-5.,(3.,0.)),"bl":(1,-9.3,(0,0))}
def plan(n,uv,x):
    c,de,o=V[n]; P,_=lire(n) if n not in _C else (_C[n],0); _C[n]=P
    f=lambda a,d:P(tourne(np.array([[c*x,float(E.y_plan(x,a,-1))-d,a]]),de))[0]+o
    s=least_squares(lambda v:f(v[0],v[1])-uv,(-391.5,.5)); return float(E.ligne_tab_prof(x))-s.x[0],s.x[1]
_C={}
if __name__=="__main__":
    F={"p2":{"pointe avant basse":(3135.5,1244.5),"bas milieu":(3150,1237.5),"bas arriere":(3166.5,1229.5),"bout":(3168.5,1226.5),"haut arriere":(3166,1224),"haut milieu":(3156,1224),"haut avant":(3146,1224),"boulon":(3147,1232)},
       "nx":{"bloc bas g":(3973,2195),"bloc bas d":(3977.5,2195),"bloc haut d":(3979,2189.5),"bas avant":(3974,2189),"bas milieu":(3987,2185),"bas arriere":(4001,2180.5),"haut arriere":(3998,2175.5),"haut milieu":(3985,2171),"haut avant":(3970,2167)},
       "fhahf554":{"bout":(3580.5,997.5),"point 1":(3574,995),"point 2":(3577,999.5),"bas avant":(3567,1004),"haut avant":(3567,993.5)},
       "ds":{"trou 1":(344,924),"trou 2":(347,926),"bas arriere":(341,926),"bas avant":(357,937),"haut arriere":(339.5,916)}}
    for x in (43.4,):
        for n in F: print(n,{k:tuple(round(float(q),2) for q in plan(n,uv,x)) for k,uv in F[n].items()})
