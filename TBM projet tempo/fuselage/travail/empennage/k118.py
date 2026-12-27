# k118.py : triangulation de points du capot de bielles sur deux photos du N2PD (bl de derriere, p2 de profil) ; inconnues x, a, d (distance sous la profondeur) dans le modele au neutre
import numpy as np
from scipy.optimize import least_squares
from sansblender import E
from h44 import cam
from cam45 import tourne
B,P=cam("bl"),cam("p2")
def pt(x,a,d): return np.array([[x,float(E.y_plan(x,a,-1))-d,a]])
def vues(x,a,d): Q=pt(x,a,d); return B(tourne(Q,-9.3))[0],P(tourne(Q,-10.0))[0]
if __name__=="__main__":
    F={"vis ar ext":((3061.5,1589.6),(3110.3,1226.0),.10),"coin haut ext de la bouche":((3071.5,1589),(3129.8,1223.5),.05),"coin bas ext de la bouche":((3077,1615.5),(3130.5,1246.5),1.4),"coin bas int":((3125.5,1621.5),(3155,1254),1.4)}
    for n,(b,p,d0) in F.items():
        r=lambda v:np.r_[(vues(*v)[0]-b)/18.5,(vues(*v)[1]-p)/13.7]
        s=least_squares(r,(43.5,-390.3,d0)); g=lambda v:r((v[0],v[1],d0)); t=least_squares(g,(43.5,-390.3))
        print(n,"x %.2f a %.2f d %.2f"%tuple(s.x),"reste (in)",r(s.x).round(2),"| d fixe %.2f : x %.2f a %.2f"%(d0,*t.x),"reste",g(t.x).round(2))
    p=(3082,1233); r=lambda v:(vues(v[0],v[1],.10)[1]-p)/13.7; s=least_squares(r,(42.3,-385)); print("vis avant (profil seul) x %.2f a %.2f"%tuple(s.x),r(s.x).round(3))
    for n,v in {"vis ar ext":(44.58,-390.47,.10),"vis av":(42.32,-384.95,.10),"bouche ext":(43.94,-391.13,.05)}.items(): b,p=vues(*v); print("modele",n,"bl",b.round(1),"p2",p.round(1))
