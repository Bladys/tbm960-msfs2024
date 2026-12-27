"""Compensation en faisceau : cameras des photos + points 3D dans le repere de l'avion H (x gauche, y haut, a vers le nez, pouces ; bras officiel = (43,25 - a) x 25,4 mm)."""
import json, os, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from releves import R
TAILLE = dict(usine=(4000, 2664), fhahf554=(3840, 2560), n330kt=(6000, 4000), n961pg=(6000, 4000), oeemh=(3800, 2534), n4md=(6000, 4000), fhahf651=(3840, 2560), n960dh=(3840, 2560), fhahf22=(6000, 4000))
K1 = dict(n330kt=(-.06, .03), n961pg=(-.05, .03), n4md=(-.06, .03), fhahf22=(-.07, .03), oeemh=(0, .05), usine=(0, .02))      # distorsion attendue
FOC = dict(usine=(5555, .03), oeemh=(28400, .05), fhahf22=(4843, .02))      # focale attendue en px (EXIF, ou 50 mm plein format pour l'usine)
SIG = dict(usine=2.5, n960dh=2.0)
arm = lambda a: (43.25 - a) * .0254
VOIE = 3.874 / .0254 / 2                                                        # 76,26 po
# points connus : (x, y, a, sx, sy, sa) en pouces ; None = libre
CONNUS = dict(RT_AR=(0, 105, -399.9, .15, 30, .8), CONE=(0, 0, 21.95, .1, .1, .15), NW=(2.2, -47.6, -46.3, .5, 3, .5), MD_in=(-(VOIE - 2.6), -47, -161.08, .8, 6, .4), J1xB=(20.24, -6.12, -35.45, .5, .3, .3), J2xB=(25.48, -7.28, -73.15, .4, .3, .3))
PLAN = {"CONE", "VHF_AV", "VHF_AR", "GPS2", "FT_AV", "RT_AV", "RT_AR", "RH_AV", "RH_AR", "DG_HAV", "DG_BAR", "FR_AR", "RB_AR", "TAB", "TE_TAB"}      # plan de symetrie (x ~ 0)
LARG = {"DG_BAR": 2.0, "FR_AR": 3.0, "RB_AR": 1.0, "TAB": 1.5, "RH_AV": 1.5, "RH_AR": 1.5, "DG_HAV": .6, "TE_TAB": .3}                                    # demi-epaisseur de la derive a ces points (cote vu)
SYM = {"NW", "J1xB", "J2xB", "MD_in"}                                           # memes cotes a gauche et a droite
ZS = np.array([0, .03, .095, .19, .38, .60, .81, 1.0, 1.20, 1.33, 1.427, 1.50, 1.56, 1.60, 1.62]); HW = np.array([0, .25, .455, .55, .62, .65, .661, .65, .62, .59, .535, .46, .36, .22, 0])
XA = np.array([3.0, 5.9, 6.6, 7.15, 8.05, 9.0, 9.82, 10.3]); FA = np.array([.96, .96, .93, .90, .763, .55, .36, .25]) / .96
def peau(y, a, y0=-24.3):                                                       # demi-largeur approchee (po) : coupe de face du dessin 700B
    return float(np.interp((y - y0) * .0254, ZS, HW) * np.interp(arm(a), XA, FA)) / .0254
PGX = dict(BAV=1.5, HAV=1.5, HAR=20, BAS=22)                                    # demi-largeurs lues sur la vue de face du dessin (ordre de grandeur)
def nom3d(n):
    """nom du releve -> (point 3D, cote) ; le cote -1 est le miroir."""
    if n in PLAN: return n, 0
    if n == "MG_in": return "MD_in", -1
    if n == "MD_in": return "MD_in", 1
    b, c = n.rsplit("_", 1); s = 1 if c == "G" else -1
    return (b, s) if b in SYM else (n, 1)
class Probleme:
    def __init__(s, photos, f0, sigma=None, libre_k=True):
        s.ph = photos; s.obs = []; s.noms = []
        for i, k in enumerate(photos):
            for n, p in R[k].items():
                b, c = nom3d(n)
                if b not in s.noms: s.noms.append(b)
                s.obs.append((i, s.noms.index(b), c, p, n))
        s.f0 = f0; s.sig = [(sigma or SIG).get(k, 1.5 * TAILLE[k][0] / 3840) for k in photos]; s.libre_k = libre_k
        s.cote = np.array([0 if n in PLAN else (-1 if n.endswith("_D") else 1) for n in s.noms])
    def proj(s, q, X, W):
        f = np.exp(q[0]) * 1000; Xc = Rot.from_rotvec(q[1:4]).as_matrix() @ (X - q[4:7]).T; u = Xc[:2] / Xc[2]; r2 = (u ** 2).sum(0); u = u * (1 + q[7] * r2); return np.stack([W[0] / 2 + f * u[0], W[1] / 2 + f * u[1]], 1), Xc[2]
    def res(s, v, tout=False):
        n = len(s.ph); C = v[:8 * n].reshape(n, 8); X = v[8 * n:].reshape(-1, 3); e = []; brut = []
        I = np.array([o[0] for o in s.obs]); J = np.array([o[1] for o in s.obs]); c = np.array([o[2] for o in s.obs]); P = np.array([o[3] for o in s.obs])
        for i in range(n):
            m = I == i; Y = X[J[m]].copy(); cc = c[m]; Y[cc == -1, 0] *= -1
            pl = cc == 0                                                        # plan de symetrie : epaisseur du cote de la camera
            if pl.any():
                sx = np.sign(C[i][4]); ep = np.array([LARG.get(s.noms[j], 0) for j in J[m]]); Y[pl, 0] = Y[pl, 0] + (sx * ep)[pl]
            u, z = s.proj(C[i], Y, TAILLE[s.ph[i]]); d = (u - P[m]); e.append((d / s.sig[i]).ravel()); brut.append((np.nonzero(m)[0], d))
        a = []
        for j, nm in enumerate(s.noms):
            if nm in CONNUS: k = CONNUS[nm]; a += [(X[j, t] - k[t]) / k[3 + t] for t in range(3)]
            elif nm in PLAN: a.append(X[j, 0] / .15)
            elif nm[:4] in ("PB_C", "FR_A"): a.append((abs(X[j, 0]) - 3) / 3.0)
            elif nm[:3] == "PG_": a.append((abs(X[j, 0]) - PGX[nm[3:-2]]) / 6.0)
            elif nm[:2] in ("F1", "F2", "F3", "F4"): a.append((abs(X[j, 0]) - peau(X[j, 1], X[j, 2])) / .8)
            else: a.append((abs(X[j, 0]) - peau(X[j, 1], X[j, 2])) / 3.0)
        b = [(C[i][7] - K1.get(s.ph[i], (0, .03))[0]) / K1.get(s.ph[i], (0, .03))[1] for i in range(n)]
        fo = [(C[i][0] - np.log(FOC[s.ph[i]][0] / 1000)) / FOC[s.ph[i]][1] for i in range(n) if s.ph[i] in FOC]
        if tout: return C, X, brut
        return np.concatenate(e + [np.array(a), np.array(b), np.array(fo)])
def base(pos, cible):
    f = np.array(cible, float) - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1.0, 0]); r /= np.linalg.norm(r); d = np.cross(f, r); return np.vstack([r, d, f])      # x droite, y bas, z avant
def lance(photos, init, f_scale=2.0, depart=None, tours=300, **k):
    """depart : (cameras {photo: 8 valeurs}, points {nom: xyz}) deja connus."""
    p = Probleme(photos, None, **k); dc, dp = depart or ({}, {}); n = len(photos); C = []
    for i, q in enumerate(photos):
        if q in dc: C.append(np.array(dc[q])); continue
        pos, cible, f = init[q]; c0 = np.array([np.log(f / 1000), *Rot.from_matrix(base(np.array(pos, float), cible)).as_rotvec(), *pos, 0])
        L = [(o[3], np.array(dp[p.noms[o[1]]]) * ([-1, 1, 1] if o[2] == -1 else 1)) for o in p.obs if o[0] == i and p.noms[o[1]] in dp]
        if len(L) >= 6:                                                         # relevement sur les points deja connus
            U = np.array([l[0] for l in L]); Q = np.array([l[1] for l in L]); g = lambda v: np.r_[((p.proj(np.r_[v, 0], Q, TAILLE[q])[0] - U) / p.sig[i]).ravel(), (v[4:7] - c0[4:7]) / (.2 * np.linalg.norm(c0[4:7])), (v[0] - c0[0]) / .15]
            r = least_squares(g, c0[:7], loss="soft_l1", f_scale=3.0, x_scale=np.array([.05, .02, .02, .02, *([.015 * np.linalg.norm(c0[4:7])] * 3)]), max_nfev=400); c0 = np.r_[r.x, 0]; e = (g(r.x)[:2 * len(U)] * p.sig[i]); print("relevement %s : %d points, eqm %.1f px, f %.0f, position %s" % (q, len(U), np.sqrt((e ** 2).mean()), np.exp(r.x[0]) * 1000, np.round(r.x[4:7], 1)))
        C.append(c0)
    X = []
    for j, nm in enumerate(p.noms):
        if nm in dp: X.append(np.array(dp[nm])); continue
        if nm in CONNUS: X.append(np.array(CONNUS[nm][:3], float)); continue
        xc = 0.01 if nm in PLAN else (-24 if nm.endswith("_D") else 24); V = []
        for o in p.obs:                                                         # moyenne des rayons coupes par le plan x voulu
            if o[1] != j: continue
            q = C[o[0]]; W = TAILLE[photos[o[0]]]; f = np.exp(q[0]) * 1000; d = Rot.from_rotvec(q[1:4]).as_matrix().T @ np.array([(o[3][0] - W[0] / 2) / f, (o[3][1] - W[1] / 2) / f, 1.0])
            if abs(d[0]) > .05: V.append(q[4:7] + (xc - q[4]) / d[0] * d)
        X.append(np.mean(V, 0) if V else np.array([xc, 10, -200.0]))
    v = np.concatenate([np.ravel(C), np.ravel(X)])
    ech = np.concatenate([np.r_[.02, .01, .01, .01, [.01 * np.linalg.norm(c[4:7])] * 3, .03] for c in C] + [np.full(3 * len(X), 2.0)])
    r = least_squares(p.res, v, loss="soft_l1", f_scale=f_scale * 3, x_scale=ech, max_nfev=tours); r = least_squares(p.res, r.x, loss="soft_l1", f_scale=f_scale, x_scale=ech, max_nfev=tours); return p, r
def sortie(p, r):
    n = len(p.ph); C = r.x[:8 * n].reshape(n, 8); X = r.x[8 * n:].reshape(-1, 3); return {q: C[i] for i, q in enumerate(p.ph)}, {q: X[j] for j, q in enumerate(p.noms)}
if __name__ == "__main__":
    INIT = dict(fhahf554=((620, 15, -60), (0, -5, -130), 3900), n330kt=((250, 5, 130), (0, -10, -150), 3700), n961pg=((-560, 0, -20), (0, -5, -140), 5000), usine=((638, 30, -202), (0, 30, -202), 5130), oeemh=((2500, 40, 3190), (0, 10, -150), 28000))
    ph = sys.argv[1].split(",") if len(sys.argv) > 1 else ["fhahf554", "n330kt", "n961pg", "oeemh", "usine"]
    dep = None
    for k in range(min(3, len(ph)), len(ph) + 1):                               # photos ajoutees une a une
        p, r = lance(ph[:k], INIT, depart=dep); dep = sortie(p, r); print("photos", ph[:k], "cout %.1f" % r.cost)
    C, X, brut = p.res(r.x, True)
    print("cout", round(r.cost, 1), "eval", r.nfev)
    for i, k in enumerate(ph):
        idx, d = brut[i]; print("%-9s f=%.0f k1=%.4f position %s  eqm %.2f px (max %.1f)" % (k, np.exp(C[i][0]) * 1000, C[i][7], np.round(C[i][4:7], 1), np.sqrt((d ** 2).mean()), np.abs(d).max()))
        print("   ", "  ".join("%s(%.1f,%.1f)" % (p.obs[t][4], *e) for t, e in zip(idx, d) if np.abs(e).max() > 2.5 * p.sig[i]))
    print("%-10s %8s %8s %8s %8s" % ("point", "x po", "y po", "a po", "bras m"))
    for j, nm in enumerate(p.noms): print("%-10s %8.2f %8.2f %8.2f %8.3f   vu %s" % (nm, *X[j], arm(X[j, 2]), ",".join(ph[o[0]][:4] for o in p.obs if o[1] == j)))
    np.savez(os.path.join(ICI, "faisceau.npz"), C=C, X=X, noms=np.array(p.noms), photos=np.array(ph))
