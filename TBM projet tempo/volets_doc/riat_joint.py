# RIAT 2019 (TBM 700A no 125, volets TO) : ouverture du joint des trois carenages avec la camera resolue par l agent des cotes (lecture seule)
import sys; sys.argv=['x','riat_cam2.npy']; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from riatpts import *
# (u,v) lus sur les quadrillages g_XO125_* : arete arriere basse du fixe, arete avant basse du mobile, au meme niveau v
J={'interne':((2946.3,2712),(2968.8,2712),-.085),'central':((2657.5,2266),(2679.0,2266),-.09),'externe':((2351.5,1762),(2366.0,1762),-.075)}
for n,(a,b,dz) in J.items():
    for d in (dz,dz-.02):
        qa,qb=surf(a,d),surf(b,d); print('%-8s dz %.3f  fixe bras %.4f |y| %.3f z %.3f   mobile bras %.4f |y| %.3f   ouverture %.1f mm'%(n,d,qa[0],abs(qa[1]),qa[2],qb[0],abs(qb[1]),1000*(qb[0]-qa[0])))
