# k120.py : rotules des biellettes, trois vues du N2PD (gauche et droite de derriere, gauche de profil) ; x, a, d sous la peau du modele au neutre
import numpy as np
from scipy.optimize import least_squares
from k118 import B,P,E,tourne
def pt(x,a,d,s): return np.array([[s*x,float(E.y_plan(x,a,-1))-d,a]])
D={"A av":((3086.1,1612.7),(4592.2,1596.2),(3136,1243.5)),"A ar":((3093.5,1590.3),(4609,1581.8),(3166.5,1228.5)),"B av":((3118.5,1616.3),(4564.2,1600.2),(3152.5,1248)),"B ar":((3126.5,1593.0),(4586.6,1581.0),(3182.5,1232))}
O={"A av":(43.28,-390.72,1.24),"A ar":(43.22,-393.38,.12),"B av":(41.52,-390.83,1.24),"B ar":(41.46,-393.49,.12)}
def v3(v): return np.r_[B(tourne(pt(*v,1),-9.3))[0],B(tourne(pt(*v,-1),-9.3))[0],P(tourne(pt(*v,1),-10.))[0]]
for n,q in D.items():
    q=np.ravel(q); k=np.r_[np.full(4,18.5),13.7,13.7]; w=np.array([1,1,1,1,1,1.]); s=least_squares(lambda v:(v3(v)-q)/k*w,(42.5,-390.5,.6)); o=O[n]
    print(n,"x %.2f a %.2f d %.2f"%tuple(s.x),"reste",s.fun.round(2),"| modele",o,"reste",((v3(o)-q)/k).round(2))
print("bouche du capot")
G=lambda t:(3052+t[0]/15,1578+t[1]/15); H=lambda t:(4521.8+t[0]/12.5,1551.4+t[1]/12.5)
Q={"bas ext":(G((375,585)),H((960,635)),(3130.5,1246.5)),"bas int":(G((1110,665)),H((450,695)),(3156,1254)),"haut ext":(G((310,160)),H((1145,320)),(3129.8,1223.5)),"haut int":(G((1280,265)),H((365,435)),None)}
for n,q in Q.items():
    m=6 if q[2] else 4; q=np.concatenate([np.array(t) for t in q if t is not None]); k=np.r_[np.full(4,18.5),13.7,13.7][:m]
    s=least_squares(lambda v:(v3(v)[:m]-q)/k,(42.5,-390.5,.6)); print(n,"x %.2f a %.2f d %.2f"%tuple(s.x),"reste",s.fun.round(2))
from sansblender import E as M
for a in (-390.3,-391.13): print("modele section",a,{k:round(float(M._CAR[k](a)),2) for k in "TBCD"})
