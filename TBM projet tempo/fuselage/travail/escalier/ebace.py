# -*- coding: utf-8 -*-
"""camera de ebace23_656 (marchepied releve du F-HAHF, vu de dehors) calee sur la section haute ; meme repere que fly.py : X = dehors, Y = haut le long des montants, Z vers l'avant, origine sur l'axe P2"""
import numpy as np
from scipy.optimize import least_squares
E = 4.13
def Rm(r):
    az, el, ro = r; f = np.array([-np.cos(el)*np.cos(az), -np.sin(el), np.cos(el)*np.sin(az)]); rt = np.cross(f, (0,1,0)); rt /= np.linalg.norm(rt); up = np.cross(rt, f); c, s = np.cos(ro), np.sin(ro)
    return np.array([c*rt + s*up, s*rt - c*up, f])
def proj(q, X): Y = (np.atleast_2d(np.asarray(X, float)) - q[:3]) @ Rm(q[3:6]).T; return np.stack([1920 + q[6]*Y[:,0]/Y[:,2], 1280 + q[6]*Y[:,1]/Y[:,2]], 1)
def ligne(q, X, Z, pts):
    a, b = proj(q, [(X, .3, Z), (X, -3., Z)]); return np.array([(px - (a[0] + (py - a[1]) * (b[0]-a[0])/(b[1]-a[1]))) for px, py in pts])
def cercle(q, c, r, Z, n=72): t = np.linspace(0, 2*np.pi, n, endpoint=False); return proj(q, np.c_[c[0] + r*np.cos(t), c[1] + r*np.sin(t), np.full(n, Z)])
INB_AV = [(701,2290),(700,2325),(697,2350),(695,2375),(692,2425),(687,2475),(683,2525),(680,2550)]          # bord interieur (vers la cabine) de la face interieure du montant avant
# extremes lus (gauche, droite, haut, bas) des cercles
P2T = dict(g=624, d=691.5, h=2280, b=2350)                       # face doree de la tete P2 (montant avant)
P1T = dict(d=586, h=2528)                                        # face de la tete P1
AXAV, AXAR = (567,2266), (1064,2545)                             # bouts des axes P2 : avant, arriere
# q : camera 0-5, f 6 ; 7 X du bord interieur (negatif) ; 8 rayon de la face des tetes ; 9 saillie de la tete ; 10,11 P1 ; 12 demi-longueur des axes ; 13 epaisseur
def res(q):
    xf, r, h, px, py, lp, e = q[7:14]; zi = E/2 - e/2; c2 = cercle(q, (0,0), r, zi - h); c1 = cercle(q, (px,py), r, zi - h); a = proj(q, [(0,0,lp),(0,0,-lp)])
    R = [ligne(q, xf, zi, INB_AV)/1.5, (a[0]-AXAV)/3, (a[1]-AXAR)/2, [(c2[:,0].min()-P2T["g"])/1.5, (c2[:,0].max()-P2T["d"])/1.5, (c2[:,1].min()-P2T["h"])/1.5, (c2[:,1].max()-P2T["b"])/1.5, (c1[:,0].max()-P1T["d"])/2, (c1[:,1].min()-P1T["h"])/2]]
    R += [[(q[6]-2200)/500, (xf+.33)/.05, (r-.235)/.03, (h-.10)/.04, (lp-2.90)/.06, (e-.55)/.03, (px-.6)/.5, (py+1.8)/.4]]
    # arete exterieure du montant avant, de l'oeil P2 a l'oeil P1 : tangente commune (rayons .40)
    return np.concatenate([np.ravel(x) for x in R])
if __name__ == "__main__":
    best = None
    for az in (.2, .5, .8, 1.1):
        for el in (.2, .5, .8):
            for D in (18, 28, 40):
                f = np.array([-np.cos(el)*np.cos(az), -np.sin(el), np.cos(el)*np.sin(az)]); c = np.array([0, -1., 0]) - f*D
                for ro in (0, .4, -.4):
                    # on ajoute un decalage de visee : le marchepied est dans le coin de la photo
                    r0 = np.r_[c, az, el, ro, 2200, -.33, .235, .10, .6, -1.8, 2.9, .55]
                    try: r = least_squares(res, r0, loss="soft_l1", max_nfev=400, x_scale=np.r_[5,5,5,.1,.1,.1,300,.05,.03,.03,.1,.1,.05,.05])
                    except Exception: continue
                    if best is None or r.cost < best.cost: best = r
    q = best.x; np.save("cam_ebace.npy", q)
    print("cout %.2f camera %s az %.1f el %.1f roulis %.1f f %.0f" % (best.cost, np.round(q[:3],1), *np.degrees(q[3:6]), q[6])); print("xf %.3f rayon tete %.3f saillie %.3f P1 (%.3f;%.3f) demi-axe %.3f epaisseur %.3f" % tuple(q[7:14]))
    print("ecarts", np.round(res(q), 2))
