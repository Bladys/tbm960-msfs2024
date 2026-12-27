# orientation en plan des carenages mobiles et du bord des volets sur la photo RIAT (camera deja resolue, lecture seule)
import sys; sys.argv=['x','riat_cam2.npy']; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riatpts import *
import numpy as np
L={'externe bord cote emplanture':((2365,1777),(2475,1778)),'externe arete cote bout':((2367.5,1741.3),(2480,1738.8)),
   'central bord cote emplanture':((2682.5,2284.5),(2812.5,2285)),'central bord cote bout':((2681.3,2240),(2815,2248)),
   'interne bord cote bout':((2972.5,2691),(3120,2700)),'interne bord cote emplanture':((2970,2733.8),(3107.5,2735.5))}
for n,(a,b) in L.items():
    for dz in (0.,-.045,-.09):
        q,r=surf(a,dz),surf(b,dz); d=np.array(r)-np.array(q)
        print('%-30s dz %+.3f  avant (bras %.3f |y| %.3f)  arriere (bras %.3f |y| %.3f)  angle %+.1f deg (+ = s ecarte du fuselage vers l arriere)'%(n,dz,q[0],abs(q[1]),r[0],abs(r[1]),np.degrees(np.arctan2(abs(r[1])-abs(q[1]),r[0]-q[0]))))
