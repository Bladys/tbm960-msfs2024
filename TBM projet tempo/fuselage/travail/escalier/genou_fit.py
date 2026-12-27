# N2PD (photo entiere) : axes S, K, K2, I et contour de la genouillere ramenes dans le plan de la rampe, plan lace ou non
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
import pj, mouv_fus_escalier as K
from n2_tube import ideal, E, X0, Y0
from plan_n2 import v, k
c=pj.C["n2_H"]; O=np.array(c["pos"]); R=np.array(c["R"])
def rayon(p1200=None,ideal_px=None):
    """rayon (origine, direction) d'un point ; p1200 : px du recadrage ref/n2_rampe.jpg (deja sans distorsion)"""
    q=np.array(p1200)/k+(v["x0"],v["y0"]) if p1200 is not None else np.array(ideal_px); d=np.array([(q[0]-c["w"]/2)/c["f"],(q[1]-c["h"]/2)/c["f"],1.])@R; return O,d
def coupe_plan(p,x0,a0,psi,z=0.,**kw):
    """intersection avec le plan de la rampe : passe par x0, a0, lacet psi (deg, bout vers le nez) ; z : distance vers l'arriere (vers la camera). rend (s, y) : s = abscisse horizontale dans le plan, comptee comme x"""
    o,d=rayon(p,**kw); t=np.tan(np.radians(psi)); n=np.array([-np.sin(np.radians(psi)),0,np.cos(np.radians(psi))]); P0=np.array([x0,0,a0])-n*z; l=((P0-o)@n)/(d@n); X=o+l*d; return np.array([x0+(X-P0)@np.array([np.cos(np.radians(psi)),0,np.sin(np.radians(psi))]),X[1]])
if __name__=="__main__":
    IM=dict(S=(322,662),K=(629,1047.5),K2=(810,1225),I=(1042.5,1457.5)); an=lambda a,b:np.degrees(np.arctan2(*(b-a)[::-1])); L=lambda a,b:np.hypot(*(b-a))
    for nom,x0,a0,psi in (("actuel",24.2,-196.68,0.),("lace 3,6",24.2,-197.06,3.64),("lace 3,6 avance",24.2,-196.85,3.64)):
        for zS,zK,zI in ((.42,.42,.35),(.62,.42,.35),(.55,.35,.30)):
            S,k1,k2,I=(coupe_plan(IM[n],x0,a0,psi,z) for n,z in (("S",zS),("K",zK),("K2",zK),("I",zI)))
            print("%-16s z %s"%(nom,(zS,zK,zI)),"S",np.round(S,2),"K",np.round(k1,2),"K2",np.round(k2,2),"I",np.round(I,2),"SK %.2f %.1f  KK2 %.2f %.1f  KI %.2f %.1f  SI %.2f %.1f"%(L(S,k1),an(S,k1),L(k1,k2),an(k1,k2),L(k1,I),an(k1,I),L(S,I),an(S,I)))
