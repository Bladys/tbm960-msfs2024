# N2PD : retour des points de l'image dans un plan a = constante
import sys, json; sys.path.insert(0,".")
import numpy as np
import pj, mouv_fus_escalier as K
v=json.load(open("n2_vues.json",encoding="utf8"))["vues"]["n2_rampe"]; k=1200/v["w"]; c=pj.C["n2_H"]; R=np.array(c["R"]); O=np.array(c["pos"])
from scipy.optimize import least_squares
def inv(p,a):
    """(x, y) du plan a vu au point p de l'image 1200 px"""
    q=np.array(p)/k+(v["x0"],v["y0"]); g=lambda u:pj.px("n2_H",np.array([[u[0],u[1],a]]))[0]-q
    return least_squares(g,[27.,5.]).x
def vue(P): return (pj.px("n2_H",np.atleast_2d(P))-(v["x0"],v["y0"]))*k
if __name__=="__main__":
    IM=dict(S=(322,662),K=(629,1047.5),K2=(810,1225),I=(1042.5,1457.5))
    for a in (-196.3,-196.7,-197.1):
        q={n:inv(p,a) for n,p in IM.items()}; d=lambda i,j:np.linalg.norm(q[i]-q[j]); an=lambda i,j:np.degrees(np.arctan2(*(q[j]-q[i])[::-1])); print("a %.1f"%a,{n:np.round(w,2).tolist() for n,w in q.items()},"S-K %.2f  K-K2 %.2f  K-I %.2f  S-I %.2f"%(d("S","K"),d("K","K2"),d("K","I"),d("S","I")),"angles SK %.1f KK2 %.1f KI %.1f"%(an("S","K"),an("K","K2"),an("K","I")))
    k2=K.R_K+2.68*(K.R_I-K.R_K)/np.linalg.norm(K.R_I-K.R_K); print("modele S",K.R_S,"K",np.round(K.R_K,2),"K2",np.round(k2,2),"I",K.R_I,"S-K",K.L_BIEL,"K-I",K.L_BAR,"angle SK %.1f KI %.1f"%(np.degrees(np.arctan2(*(K.R_K-K.R_S)[::-1])),np.degrees(np.arctan2(*(K.R_I-K.R_K)[::-1]))))
