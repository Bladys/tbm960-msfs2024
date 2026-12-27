import sys; sys.path.insert(0,".")
import numpy as np, itertools
from scipy.optimize import least_squares
from PIL import Image
from rangee3 import Rm, proj, N, ctr, loc, ray, tri
import aretes as AR
im=Image.open("../../recherche/portes/rampe_rangee.jpg").convert("RGB")
th=np.linspace(0,2*np.pi,73)[:-1]; TR=[np.array([ctr(w+1.33*np.cos(t),2.13+1.33*np.sin(t),-.10) for t in th]) for w in (-4.19,0,4.05)]
EA=[(201.5,243.5,362.5,449),(273.5,322.5,370,459),(355,412.5,375,477.5)]; EB=[(552,672,915,1025),(741,860,950,1059),(922,1039,990,1095)]
PA={"P1 av":(loc((7.27,-8.53,8.1)),(174,574),4),"P1 ar":(loc((7.27,-8.53,-8.1)),(440,655),5),"nez bas av":(N["nez bas av"],(222,533),4),"nez bas ar":(N["nez bas ar"],(452,590),4),"nez mi av":(N["nez mi av"],(240,745),5),"nez mi ar":(N["nez mi ar"],(445,812),5),"coin haut av":(N["coin haut av"],(168,470),5),"coin haut ar":(N["coin haut ar"],(478,522),5)}
PB={"P1 av":(loc((7.27,-8.53,8.1)),(428,1168),5),"P1 ar":(loc((7.27,-8.53,-8.1)),(990,1245),6),"nez bas av":(N["nez bas av"],(485,1117),4),"nez bas ar":(N["nez bas ar"],(990,1207),4),"nez mi av":(N["nez mi av"],(487,1337),4),"nez mi ar":(N["nez mi ar"],(885,1397),5),"coin haut av":(N["coin haut av"],(425,1037),6),"coin haut ar":(N["coin haut ar"],(1092,1160),6)}
def ex(q): return np.array([[f(P[:,j]) for f,j in ((np.min,0),(np.max,0),(np.min,1),(np.max,1))] for P in (proj(q,T) for T in TR)])
def cale(E,PT,c0,elev,f0,sauf=(),sc=(150,150,900),se=1.5):
    E=np.array(E,float); n=[k for k in PT if k not in sauf]; P=np.array([PT[k][0] for k in n]).reshape(-1,3); U=np.array([PT[k][1] for k in n],float).reshape(-1,2); W=np.array([PT[k][2] for k in n],float)
    res=lambda q:np.r_[((ex(q)-E)/se).ravel(),((proj(q,P)-U)/W[:,None]).ravel() if n else [],(q[7]-c0[0])/sc[0],(q[8]-c0[1])/sc[1],(q[6]-f0)/sc[2]]; best=None
    for az,d,el in itertools.product((-1.0,-.5,-.1,.3,.7,1.1),(35,70,140),elev):
        c=np.array([20,4,-208.]); f=np.array([-np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)])
        try: r=least_squares(res,np.r_[c-f*d,az,el,0,30*d,c0],loss="soft_l1",max_nfev=500,x_scale=np.r_[10,10,10,.1,.1,.1,300,100,100])
        except Exception: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f"%(*np.degrees(q[3:6]),q[6],q[7],q[8])); print("   trous",np.round(ex(q)-E,1).tolist()); print("   "," ; ".join("%s %s"%(k,np.round(proj(q,PT[k][0])[0]-PT[k][1],1).tolist()) for k in PT)); return q
if __name__=="__main__":
    O=AR.aretes(["ESC_CONTRE","ESC_LIMON_","ESC_MARCHE_BAS","ESC_MARCHE_MI","ESC_GALET","ESC_PALIERS"],sauf=["ESC_MARCHE_BAS_VIS","ESC_MARCHE_MI_VIS","ESC_PALIERS_AXES"])
    for nom,sauf in (("tout",()),("trous et P1",("nez bas av","nez bas ar","nez mi av","nez mi ar","coin haut av","coin haut ar"))):
        print("----",nom); qa=cale(EA,PA,(720,410),(.2,0,-.25),2200,sauf); qb=cale(EB,PB,(720,1230),(-.3,-.6,-.9),2200,sauf)
        np.save("cam_rA_%s.npy"%nom[:4],qa); np.save("cam_rB_%s.npy"%nom[:4],qb)
        AR.dessine(im,qb,"vues/rr_b_%s.png"%nom[:4],(0,830,1200,1640),1.3,O); AR.dessine(im,qa,"vues/rr_a_%s.png"%nom[:4],(0,120,600,820),2.0,O)
        X,e=tri(ray(qa,(158,745)),ray(qb,(313,1336))); print("bout du tube (pointe)",np.round(X,2),"ecart des rayons %.2f"%e)
        ta=[(22,220),(158,745)]; tb=[(205,970),(313,1336)]
        na=np.cross(ray(qa,ta[0])[1],ray(qa,ta[1])[1]); nb=np.cross(ray(qb,tb[0])[1],ray(qb,tb[1])[1]); na/=np.linalg.norm(na); nb/=np.linalg.norm(nb); u=np.cross(na,nb); u/=np.linalg.norm(u); u*=np.sign(u[1]); P0=np.linalg.lstsq(np.array([na,nb,u]),np.array([na@qa[:3],nb@qb[:3],u@X]),rcond=None)[0]
        print("tube : angle des plans %.1f ; inclinaison x-y %.1f deg, a %.1f deg"%(np.degrees(np.arccos(abs(na@nb))),np.degrees(np.arctan2(u[0],u[1])),np.degrees(np.arctan2(u[2],u[1])))," ".join("y %g:(%.2f;%.2f)"%(y,*(P0+u*(y-P0[1])/u[1])[[0,2]]) for y in (6,0,-6,-12)))
