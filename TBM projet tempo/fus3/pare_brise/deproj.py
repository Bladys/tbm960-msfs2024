"""positions H et (u, a) des vis relevees a l'oeil sur trois photos, corrigees du decalage local de la glace (mesure sur les vues redressees)"""
import sys, os, numpy as np
from unittest.mock import MagicMock
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; src=W+"fus3/pare_brise/src"
for m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree"): sys.modules[m]=MagicMock()
sys.dont_write_bytecode=True; sys.path[:0]=[src]
import surface_fuselage as S, tolerie as T, pieces_fus_vitrage as V
sys.path[:0]=[W+"fuselage/pointage"]; os.chdir(W+"fuselage/pointage")
from calque import sur_surface
K0=V.K0; np.set_printoptions(precision=2,suppress=True,linewidth=220)
R={"n330kt":dict(coin=[(3107.9,1939.5),(3133.9,1959.0),(3156.9,1950.4),(3177.7,1928.5),(3199.9,1908.7),(3219.4,1886.8),(3237.6,1865.7),(3257.7,1846.2)],branche=[(3162.1,1997.3),(3186.8,1974.1),(3210.8,1948.6),(3235.6,1923.8),(3248.9,1895.9),(3262.4,1878.2),(3293.7,1842.5)],v=[(3157.9,2018.2),(3207.2,1967.3),(3267.6,1910.3),(3178.2,1902.5)]),
   "fhahf554":dict(coin=[(1303.7,1034.4),(1316.3,1032.8),(1330.0,1023.2),(1343.2,1014.7),(1355.8,1005.8),(1370.2,1010.0),(1380.0,1001.6)],branche=[(1314.9,1051.4),(1329.7,1041.8),(1344.7,1031.9),(1360.5,1021.3)],v=[(1312.4,1058.6)]),
   "n961pg":dict(coin=[(3861.7,1825.3),(3842.4,1836.6),(3820.0,1852.6),(3801.7,1867.5),(3781.5,1864.6),(3761.9,1879.5)],branche=[(3783.2,1895.9),(3742.6,1835.0),(3740.7,1865.7),(3724.2,1819.7),(3705.4,1804.0),(3685.7,1790.0),(3668.5,1776.7)])}
for n,d in R.items():
    for k,P in d.items():
        X=np.asarray(sur_surface(n,np.array(P,float),S.rayon),float); u=K0.de_points(X); print(n,k,"\n   u,a :",[tuple(q) for q in np.round(np.c_[-u[:,0]*np.sign(X[:,0])*1.0 if False else np.abs(u[:,0]),u[:,1]],2).tolist()],"\n   H :",[tuple(q) for q in np.round(np.c_[np.abs(X[:,0]),X[:,1:]],2).tolist()],flush=True)
u=K0.de_points(np.array(V.VIS_COIN,float)); print("modele VIS_COIN u,a",[tuple(q) for q in np.round(np.c_[np.abs(u[:,0]),u[:,1]],2).tolist()])
u=K0.de_points(np.array(V.VIS_PORTE,float)); print("modele VIS_PORTE u,a",[tuple(q) for q in np.round(np.c_[np.abs(u[:,0]),u[:,1]],2).tolist()])
