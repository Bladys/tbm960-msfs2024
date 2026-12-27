"""le cordon : distance de l'axe ancre-bague aux pieces, porte ouverte (t = .66)"""
from pts25 import *
import mouvement_fus as MK
z = np.load("pt.npz"); C = [np.array(p) for p in Q.MV.CORDON]
E = {t: MK.etat(pilote=t) for t in (0, .14, .2, .3, .4, .5, .6, .66)}
def nuage(noms, M=None, n=60000, cen=None, ray=4.5):
    L = []; rng = np.random.default_rng(1)
    for nm in noms:
        V, T_ = z[nm + ":v"], z[nm + ":t"]; A = V[T_]
        if M is not None: A = A @ M[:3, :3].T + M[:3, 3]
        c = A.mean(1); ok = np.linalg.norm(c - cen, axis=1) < ray; A = A[ok]
        if not len(A): continue
        ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); k = rng.choice(len(A), n, p=ar / ar.sum()); u = rng.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); L.append((nm, A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])))
    return L
FUS = ["PP_CADRE", "PP_CADRE_JOINT", "PP_HABILLAGE_GRIS", "PP_HABILLAGE_CLAIR", "PP_FERRURES_CADRE", "PP_SEUIL"] + [k[:-2] for k in z.files if k.endswith(":v") and k.startswith(("PEAU", "FUS"))]
POR = ["PP_PEAU", "PP_CAISSON", "PP_FERRURES_PORTE", "PP_GARNITURE_BAS", "PP_JOINT_TUBE", "PP_BRAS", "PP_POCHES"]
for t in (0, .14, .3, .5, .66):
    P = E[t]["PORTE_PILOTE"]; a = C[0]; b = P[:3, :3] @ C[1] + P[:3, 3]; print("\netat %.2f  bague %s  ancre %s  longueur %.2f   M cordon*C1 %s" % (t, a.round(2), b.round(2), np.linalg.norm(b - a), (E[t]["PP_CORDON"] @ np.r_[C[1], 1])[:3].round(2)))
    u = np.linspace(.04, .96, 24); X_ = a + u[:, None] * (b - a)
    for noms, M in ((FUS, None), (POR, P)):
        for nm, N in nuage(noms, M, cen=(a + b) / 2):
            d = np.array([np.linalg.norm(N - x, axis=1).min() for x in X_])
            if d.min() < .16: k = d.argmin(); j = np.linalg.norm(N - X_[k], axis=1).argmin(); print("   %-22s mini %.3f a u=%.2f, point du cordon %s, piece vers %s" % (nm, d.min(), u[k], X_[k].round(2), (N[j] - X_[k]).round(3)))
