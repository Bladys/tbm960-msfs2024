import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
def rayon(c,p):
    q=np.array([c.m*(p[0]-c.cx)/c.f,(p[1]-c.cy)/c.f,1.]); d=c.R.T@q; return c.C,d/np.linalg.norm(d)
def tri(c1,p1,c2,p2):
    a,u=rayon(c1,p1); b,v=rayon(c2,p2); w=a-b
    M=np.array([[u@u,-u@v],[u@v,-v@v]]); t=np.linalg.solve(M,[-(u@w),-(v@w)])
    A=a+t[0]*u; B=b+t[1]*v; return (A+B)/2,np.linalg.norm(A-B)
A=charge("ain"); T=charge("7tg")
if __name__=="__main__":
    couples={"sommet montant AR (seuil)":((1001,452),(1258,672)),"marche mediane, angle AR ext":((1011,503),(1185,731)),"marche mediane, angle AV ext":((945,505),(1152,725)),
    "bout du montant AR":((1018,526),(1232,741)),"marche basse, angle AR ext":((1022,538),(1152,806)),"marche basse, angle AV ext":((951,541),(1112,798)),
    "marche basse angle AR (variante)":((1022,538),(1178,808)),"seuil sommet montant AV":((933,456),(1206,664))}
    for n,(p,q) in couples.items():
        P,g=tri(T,p,A,q); print(f"{n:36s} bras {P[0]:.3f} gauche {P[1]:.3f} Z {P[2]:.3f}  ecart des rayons {g:.3f}")
    # echelles locales AIN
    for P in ((6.5,1.1,0.),(6.5,.6,.35)):
        p0=A.proj(P); print("AIN echelle a",P,"par m de bras",np.round((A.proj((P[0]+.1,P[1],P[2]))-p0)*10,0),"par m vers la gauche",np.round((A.proj((P[0],P[1]+.1,P[2]))-p0)*10,0),"par m vers le haut",np.round((A.proj((P[0],P[1],P[2]+.1))-p0)*10,0))
