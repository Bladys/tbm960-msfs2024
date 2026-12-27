import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
def tri(p,q,dq=(0,0)):
    o1,d1=rayon("fhahf554",[p]); o2,d2=rayon("fhahf651",[np.array(q,float)+dq]); d1,d2=d1[0],d2[0]; A=np.c_[d1,-d2]; t=np.linalg.lstsq(A,o2-o1,rcond=None)[0]; X1,X2=o1+t[0]*d1,o2+t[1]*d2; return (X1+X2)/2,(X2-X1)
P={"disque":((1709.63,1611.71),(1898.06,1653.71)),"bande proche haut":((1692.0,1597.4),(1878.6,1640.0)),"bande proche bas":((1688.4,1605.6),(1876.6,1646.0)),"bande loin haut":((1679.8,1588.7),(1849.6,1629.3)),"bande loin bas":((1675.9,1593.0),(1848.0,1634.3)),
   "disque ar G":((1887.37,1610.95),(2066.41,1645.03)),"disque av D":((1603.14,1475.83),(1627.21,1499.58)),"moyeu D":((1666.0,1434.2),(1682.0,1457.9))}
X={}
for k,(p,q) in P.items():
    x,e=tri(p,q); X[k]=x; print("%-20s"%k,(x).round(2),"ecart",e.round(2))
mm=25.4
a=X["bande proche haut"];b=X["bande proche bas"];c=X["bande loin haut"];d=X["bande loin bas"]
print("longueur bande haut/bas mm",np.linalg.norm(a-c)*mm,np.linalg.norm(b-d)*mm); print("largeur bande proche/loin",np.linalg.norm(a-b)*mm,np.linalg.norm(c-d)*mm)
u=((a+b)-(c+d))/2; print("direction bande",u/np.linalg.norm(u),"lacet deg",np.degrees(np.arctan2(u[2],u[0])),"pente",np.degrees(np.arcsin(u[1]/np.linalg.norm(u))))
print("distance entre disques gauche mm",np.linalg.norm(X["disque"]-X["disque ar G"])*mm)
