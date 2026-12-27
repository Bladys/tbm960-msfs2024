# k133.py : lois du capot de bielles tirées des photos : bord à la peau (RIAT, D-FBNV), arête basse extérieure (cinq photos), silhouette du dessous (N14NX), par tranche t (distance en avant de la ligne du tab)
import numpy as np
from scipy.optimize import least_squares
from k132 import pr, ajuste, EC
(p,o),_=ajuste()
AR=dict(p2=[(3084,1231.6),(3094,1234.6),(3098.8,1236.8),(3106,1240.4),(3114,1242.8),(3122,1245.2),(3130.8,1247.6)],
 nx=[(3866.5,2176.1),(3877.4,2183.2),(3889,2189.6),(3900.6,2193.6),(3912,2197.3),(3925,2199.6),(3937.8,2200.9),(3950.7,2202),(3959,2202.7),(3970.8,2203.5)],
 ri=[(5012,1980.6),(5015.1,1979.5),(5022.6,1978.5),(5030.9,1977.6),(5039.1,1977.6),(5048,1977.3),(5054.9,1977.8),(5058.7,1978.6)],
 ds=[(358,932.5),(360.5,932.6),(371,932.6),(376.2,932.6),(381.4,932.8),(386.7,933.4),(391.9,933.9),(394.5,934.4)],
 fhahf554=[(3527,997.5),(3531.7,999.3),(3538.3,1001.3),(3545,1002.9),(3551.7,1004.6),(3558.3,1006.3),(3567,1008)])
SI=np.array([(3866.5,2177.4),(3872.3,2185.7),(3880,2193.4),(3890.3,2201.8),(3900.6,2207.3),(3912,2211.4),(3925,2214),(3937.8,2214.9),(3948,2214.4)])
def ec(n,x,t,d):
    u,v=pr(n,x,t,d)[0]+o[n]; C=np.array(AR[n]); C=C[np.argsort(C[:,0])]; L=C[:-1]; M=C[1:]-L; k=np.clip(((np.array([u,v])-L)*M).sum(1)/(M**2).sum(1),0,1); D=np.array([u,v])-(L+k[:,None]*M); i=np.argmin((D**2).sum(1)); nn=np.array([-M[i,1],M[i,0]])/np.hypot(*M[i]); return float(D[i]@nn)/EC[n]
if __name__=="__main__":
    print("bord a la peau : photo -> (x, t)")
    for n,L in (("ri",[(5020.6,1971.3),(5027.4,1968),(5034.3,1966.8),(5041.2,1966.5),(5048,1965.4),(5054.2,1962.7)]),("ds",[(365.7,920.8),(376.2,923.7),(381.4,926),(386.7,928.6),(391.9,931.8)])):
        print(n,[tuple(least_squares(lambda v:(pr(n,v[0],v[1],.05)[0]+o[n]-q)/EC[n],(43.5,2.)).x.round(2).tolist()) for q in L])
    print("arete basse exterieure : t, x, d, restes par photo (in)")
    for t in (0.,.5,1.,1.5,2.,2.5,3.,3.5,4.,4.3,4.6):
        s=least_squares(lambda v:np.r_[[ec(n,v[0],t,v[1])/.08 for n in AR],(v[0]-43.3)/3],(43.4,1.),loss="soft_l1"); print("%.1f  x %.2f  d %.2f "%(t,*s.x),{n:round(ec(n,s.x[0],t,s.x[1]),2) for n in AR})
