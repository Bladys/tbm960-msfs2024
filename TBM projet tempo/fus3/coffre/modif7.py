# -*- coding: utf-8 -*-
# prise et fiche de parc : inclinaison relevee sur F-HAHF et LVYd ; deux cables orange de F-HAHF
import sys, os, numpy as np
from modif1 import rempl
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W+"fuselage/pointage"); sys.path[:0]=[W+"fuselage/pointage"]
from calque import proj
from scipy.optimize import least_squares
n=lambda v: np.array(v,float)/np.linalg.norm(v)
AZ=.20; TIL=10.0
m=np.array([18.35,-20.68,-70.13]); Z=n([.60,-.78,AZ]); X=n(np.array([1,0,0])-Z[0]*Z); Y=np.cross(Z,X); t=np.radians(TIL); Z2=np.cos(t)*Z+np.sin(t)*Y; E=lambda z: m+(z-2.05)*Z2; print("bout de fiche",E(9.35).round(2), proj("fhahf651",np.array([E(9.35)])).round(1))
T=np.array([(1104.3,1422.9),(1094.3,1451.4),(1082.9,1485.7),(1080.0,1508.6),(1082.9,1528.6),(1091.4,1560.0),(1098.6,1588.6),(1098.6,1605.7),(1088.6,1620.0)])
xs=[23.6,24.0,24.2,24.2,24.1,23.9,23.9,24.2,25.0]; R=[]
for p,x in zip(T,xs):
    r=least_squares(lambda q: proj("fhahf651",np.array([[x,q[0],q[1]]]))[0]-p,[-40,-66],diff_step=1e-3); R.append((x,)+tuple(r.x.round(2)))
print(R)
