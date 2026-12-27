"""profondeur de l'encadrement de vitrage et de ma garniture sous la paroi theorique, le long de la fente d'air courbe"""
from pts25 import *
z = np.load("vitre.npz"); A = Q.FENTE_AIR; A = np.stack([np.interp(np.linspace(0, 7, 15), np.arange(8), A[:, k]) for k in range(3)], 1); h = np.eye(3) * .05; N = np.stack([Q.paroi(REL(A + v)) - Q.paroi(REL(A - v)) for v in h], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
print("paroi aux points de la ligne :", Q.paroi(REL(A)).round(3)); t = np.gradient(A, axis=0); t -= (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t)
def tir(nom, O, D):
    V, T_ = z[nom + ":v"], z[nom + ":t"]; a, e1, e2 = V[T_[:, 0]], V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]; p = np.cross(D, e2); det = (e1 * p).sum(1); k = np.abs(det) > 1e-12; inv = np.where(k, 1 / np.where(k, det, 1), 0); s = O - a; u = (s * p).sum(1) * inv; q = np.cross(s, e1); v = (q @ D) * inv; w = (e2 * q).sum(1) * inv; ok = k & (u >= 0) & (v >= 0) & (u + v <= 1) & (w > 0); return w[ok].min() if ok.any() else np.nan
for nom in ("VITRE_PILOTE_CADRE_INT", "VITRE_PILOTE_JOINT", "VITRE_PILOTE_AERATEUR", "PP_GARNITURE_HAUT", "PP_BORDS_EMBRASURE"):
    for x in (-.18, -.09, 0, .09, .18): print("%-24s x %5.2f " % (nom, x), " ".join("%6.3f" % (.5 - tir(nom, A[i] + x * b[i] + .5 * N[i], -N[i])) for i in range(len(A))))
