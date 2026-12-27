# -*- coding: utf-8 -*-
"""camera de fly006_marche (marchepied releve, vu de l'interieur) calee sur la section haute ; repere X = dehors, Y = haut le long des montants, Z = a vers l'avant, origine sur l'axe P2 au milieu des deux montants"""
import numpy as np
from scipy.optimize import least_squares
E = 4.13                                                         # entraxe des montants hauts, mesure sur N960DH
L1 = [(331,450),(325,500),(318,550),(313,600),(306,650),(299,700),(289,750),(281,800)]                                       # montant arriere : bord gauche (vers l'arriere) de la face interieure
L2 = [(401,450),(397,500),(388,550),(379,600),(370,650),(361,700),(353,750),(344,800),(337,850),(327,900),(318,950),(309,1000),(300,1050),(291,1100),(283,1150),(274,1200),(265,1250)]
L3 = [(830,350),(820,400),(809,450),(797,500),(786,550),(774,600),(762,650),(750,700),(740,750),(729,800),(716,850),(702,900),(690,950),(677,1000),(665,1050),(652,1100),(641,1150),(630,1200)]
L4 = [(892,350),(881,400),(869,450),(857,500),(846,550),(834,600),(822,650),(808,700),(796,750),(782,800),(770,850),(757,900),(744,950),(731,1000),(718,1050),(704,1100),(692,1150),(679,1200),(665,1250)]
def Rm(r):
    az, el, ro = r; f = np.array([np.cos(el)*np.cos(az), -np.sin(el), np.cos(el)*np.sin(az)]); rt = np.cross(f, (0,1,0)); rt /= np.linalg.norm(rt); up = np.cross(rt, f); c, s = np.cos(ro), np.sin(ro)
    return np.array([c*rt + s*up, s*rt - c*up, f])
def proj(q, X): Y = (np.atleast_2d(np.asarray(X, float)) - q[:3]) @ Rm(q[3:6]).T; return np.stack([q[7] + q[6]*Y[:,0]/Y[:,2], q[8] + q[6]*Y[:,1]/Y[:,2]], 1)
def ligne(q, X, Z, pts):                                          # ecart horizontal entre les points lus et l'image de la droite (X, y, Z)
    a, b = proj(q, [(X, 0., Z), (X, -9., Z)]); return np.array([(px - (a[0] + (py - a[1]) * (b[0]-a[0])/(b[1]-a[1]))) for px, py in pts])
# q : camera 0-8 ; 9 epaisseur e ; 10 X de la face interieure (negatif) ; 11 demi-longueur des axes ; 12 diametre des axes
def res(q):
    e, xf, lp, d = q[9:13]; r = [ligne(q, xf, -E/2 - e/2, L1), ligne(q, xf, -E/2 + e/2, L2), ligne(q, xf, E/2 - e/2, L3), ligne(q, xf, E/2 + e/2, L4)]
    p = proj(q, [(0,0,-lp),(0,0,lp),(0,0,-E/2-e/2),(0,0,E/2+e/2)]); r += [(p[0]-(236,468))/1.5, (p[1]-(945,247))/1.5]
    R = Rm(q[3:6]); za = (np.array([0,0,-lp])-q[:3])@R[2]; zf = (np.array([0,0,lp])-q[:3])@R[2]; r += [[(q[6]*d/za-59)/2, (q[6]*d/zf-51)/2]]
    r += [[(q[7]+710)/60, (q[8]+220)/60, (q[6]-4000)/1500, (e-.5)/.15, (xf+.35)/.15, (lp-2.95)/.15, (d-.5)/.1]]
    return np.concatenate([np.ravel(x) for x in r])
def cale():
    best = None
    for az in (.2, .5, .8, 1.1):
        for el in (.3, .6, .9):
            for D in (20, 30, 45):
                f = np.array([np.cos(el)*np.cos(az), -np.sin(el), np.cos(el)*np.sin(az)]); c = np.array([0, -4., 0]) - f*D
                for ro in (0, .2, -.2):
                    r = least_squares(res, np.r_[c, az, el, ro, 110*D, -710, -220, .5, -.35, 2.95, .5], loss="soft_l1", max_nfev=300, x_scale=np.r_[5,5,5,.1,.1,.1,500,50,50,.05,.05,.05,.05])
                    if best is None or r.cost < best.cost: best = r
    return best
def rayon(q, p): R = Rm(q[3:6]); return np.array([(p[0]-q[7])/q[6], (p[1]-q[8])/q[6], 1]) @ R
def surZ(q, p, Z): d = rayon(q, p); t = (Z-q[2])/d[2]; return (q[:3] + t*d)[:2]
def surX(q, p, X): d = rayon(q, p); t = (X-q[0])/d[0]; return (q[:3] + t*d)
if __name__ == "__main__":
    b = cale(); q = b.x; np.save("cam_fly.npy", q)
    print("cout %.1f camera %s az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f | e %.3f xf %.3f lp %.3f d %.3f" % (b.cost, np.round(q[:3],1), *np.degrees(q[3:6]), q[6], q[7], q[8], *q[9:13]))
    e, xf = q[9], q[10]
    for n, X, Z, L in (("AR gauche", xf, -E/2-e/2, L1), ("AR droit", xf, -E/2+e/2, L2), ("AV gauche", xf, E/2-e/2, L3), ("AV droit", xf, E/2+e/2, L4)): print(n, np.round(ligne(q, X, Z, L), 1))
    print("axes", np.round(proj(q, [(0,0,-q[11]),(0,0,q[11])]), 0).tolist())
