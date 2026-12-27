# k130.py : arête basse extérieure du capot : pour chaque a, le x et la profondeur d qui la mettent à la fois sur le N14NX et sur le N2PD de profil (décalage local calé au coin de la bouche)
import numpy as np
from scipy.optimize import brentq
from sansblender import E
from cam45 import tourne
from k129 import lire
def pr(P,x,a,d,de,c=1): return P(tourne(np.array([[c*x,float(E.y_plan(x,a,-1))-d,a]]),de))[0]
N,_=lire("nx"); P2,_=lire("p2")
nx=np.array([(3866.5,2176.1),(3877.4,2183.2),(3889,2189.6),(3900.6,2193.6),(3912,2197.3),(3925,2199.6),(3937.8,2200.9),(3950.7,2202),(3959,2202.7),(3970.8,2203.5)])
p2=np.array([(3084,1231.6),(3094,1234.6),(3098.8,1236.8),(3106,1240.4),(3114,1242.8),(3122,1245.2),(3130.8,1247.4)])
def prof(P,C,de,o,x,a):      # d tel que le point projeté tombe sur la courbe C
    def f(d): u,v=pr(P,x,a,d,de)+o; return v-np.interp(u,C[:,0],C[:,1])
    try: return brentq(f,-.8,2.6)
    except ValueError: return np.nan
if __name__=="__main__":
    for dn in (-10.,-11.):
        co=(43.8,-390.5,1.5); on=nx[-1]-pr(N,*co,dn); op=p2[-1]-pr(P2,*co,-10.); print("braquage nx",dn,"decalages nx",on.round(1),"p2",op.round(1))
        for nom,pt,(P,de,o,obs) in (("bout de bride nx",(42.32,-384.55,.05),(N,dn,on,(3842.5,2171))),("vis avant p2",(42.32,-385.13,.1),(P2,-10.,op,(3083,1232.7))),("vis arriere p2",(44.4,-389.05,.1),(P2,-10.,op,(3110.4,1226)))): print("  ",nom,"modele",(pr(P,*pt,de)+o).round(1),"photo",obs)
        for a in np.arange(-390.5,-385.4,.5):
            X=np.linspace(42.2,44.3,43); D=np.array([(prof(N,nx,dn,on,x,a),prof(P2,p2,-10.,op,x,a)) for x in X]); e=D[:,0]-D[:,1]; k=np.nanargmin(np.abs(e)); print("  a %.1f : x %.2f d nx %.2f p2 %.2f |"%(a,X[k],*D[k]),"x=43 -> %.2f %.2f"%tuple(D[16]),"| x=43.5 -> %.2f %.2f"%tuple(D[26]),"| x=43.8 -> %.2f %.2f"%tuple(D[32]))
