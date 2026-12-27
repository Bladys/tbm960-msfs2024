import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=True); pose(P); N_ = {p["nom"]: p for p in P}
print("=== rondelles du joint : ce qu'il y a sous leur bord (peau du bout d'aile, peau de l'aile, joint noir, vide)")
p = N_["SAUMON_VIS_JOINT"]; sh = coques(p["tri"], len(p["c"])); n, a = normales(p["c"], p["tri"]); sup = [N_[x] for x in ("SAUMON_WINGLET", "SAUMON_CADRE", "SAUMON_BORD", "AILE_EXTRADOS", "AILE_INTRADOS", "SAUMON_JOINTS")]
for s in sorted(set(sh)):
    t = sh == s
    if t.sum() < 20: continue
    c = p["c"][np.unique(p["tri"][t])]; w = (n[t] * a[t, None]).sum(0); w /= np.linalg.norm(w); m = c.mean(0); r = np.linalg.norm(c - m, axis=1)
    if r.max() < .25: continue
    b = c[r > r.max() * .93]; q_ = []; g_ = []
    for v in b:
        h = [(arbre(q).ray_cast(Vector(v + .2 * w), Vector(-w), .6), q["nom"]) for q in sup]; h = [(x[0][3] - .2, x[1]) for x in h if x[0][0] is not None]; z = min(h) if h else (9, "vide"); q_.append(z[1]); g_.append(z[0])
    d = min(np.linalg.norm(np.array(arbre(N_["AILE_EXTRADOS" if m[1] > 3 else "AILE_INTRADOS"]).find_nearest(Vector(v))[0]) - v) for v in b)
    print("  centre %s rayon %.3f : %s, vide %.3f a %.3f, distance du bord de la rondelle a la peau de l'aile %.3f" % (m.round(2), r.max(), {k: q_.count(k) for k in set(q_)}, min(g_), max(g_), d))
print("=== flexible de frein : rayon de courbure le plus serre sur la course")
import mouv_aile_jambe as MJ
for v in (0, .1, .2, .3, .4, .5, .6, .64, .7, .8, .9, .95, 1.0):
    C = np.asarray(MJ.courbe(v), float); C = C[np.r_[True, np.linalg.norm(np.diff(C, axis=0), axis=1) > 1e-6]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, s[-1], 121); Q = np.stack([np.interp(t, s, C[:, i]) for i in range(C.shape[1])], 1); k = 4; R = []
    for i in range(k, len(Q) - k):
        x, y, z = Q[i - k], Q[i], Q[i + k]; A_ = np.linalg.norm(np.cross(y - x, z - x)) / 2; R.append(np.linalg.norm(y - x) * np.linalg.norm(z - y) * np.linalg.norm(z - x) / (4 * A_ + 1e-12))
    print("  amorti %.2f : longueur %.2f, rayon mini %.2f a %.2f in du debut" % (v, s[-1], min(R), t[k + int(np.argmin(R))]))
print("=== contour de la glace (bord interieur du cadre)")
try:
    import pieces_aile_saumon as SA
    F_ = np.asarray(SA.FEN, float); X = SA.pt(F_[:, 0], F_[:, 1]); X = X[np.linalg.norm(X - np.roll(X, 1, 0), axis=1) > 1e-4]; d = np.roll(X, -1, 0) - X; d /= np.linalg.norm(d, axis=1)[:, None]; an = np.degrees(np.arccos(np.clip((d * np.roll(d, 1, 0)).sum(1), -1, 1))); k = int(np.argmax(an)); print("  %d sommets, angle max %.1f en %s, 90e centile %.1f" % (len(X), an.max(), X[k].round(2), np.percentile(an, 90)))
except Exception as ex: print("  non mesure :", repr(ex)[:200])
print("=== porte basse : hauteur du caisson au-dessus de la face interieure du panneau selon la distance au bord")
c = N_["PORTE_BASSE_CAISSON"]; q = N_["PORTE_BASSE_PANNEAU"]; e = []
nq, _ = normales(q["c"], q["tri"]); f = [i for i, m in enumerate(q["fin"]) if m == "train_blanc"]; dedans = np.isin(q["mat"], f)
B = BVHTree.FromPolygons(q["c"].tolist(), q["tri"][dedans].tolist()); nc, ac = normales(c["c"], c["tri"]); aire = 0
for i, t in enumerate(c["tri"]):
    m = c["c"][t].mean(0); h = B.find_nearest(Vector(m))
    if h[0] is not None and h[3] < .0079 and abs(Vector(nc[i]).dot(h[1])) > .9: aire += ac[i]
print("  aire de triangles du caisson dont le centre est a moins de .2 mm du panneau : %.2f in2" % aire)
print("=== tranchee et longeron au pied du verin : qui est devant (a) ?")
for x in (61.0, 61.5, 62, 63, 64, 65, 66):
    L = []
    for y in (-21.6, -21.5, -21.4, -21.3, -21.2, -21.1, -21.0, -20.9, -20.8, -20.6):
        z = []
        for nom in ("PUITS_TRANCHEE", "AILE_LONGERON_AR", "AILE_BORD_TRAIN"):
            h = arbre(N_[nom]).ray_cast(Vector((x, y, -165.2)), Vector((0, 0, -1)), 3); z.append(None if h[0] is None else round(h[0].z, 3))
        L.append("%.1f:%s" % (y, "/".join("-" if q_ is None else "%.3f" % q_ for q_ in z)))
    print("  x %.1f (tranchee/longeron/bord) " % x, "  ".join(L))
