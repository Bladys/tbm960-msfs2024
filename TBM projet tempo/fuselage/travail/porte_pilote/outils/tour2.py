"""enveloppe balayee par la porte (garnitures, ferrures, caisson) dans le repere de la baie : e maximal atteint par case (s, d), compare a l'habillage"""
from pts25 import *
import sys
z = np.load(sys.argv[1] if len(sys.argv) > 1 else "pt.npz"); A, B, ang = F.AXES["PORTE_PILOTE"]; s0, s1 = (float(v) for v in sys.argv[2:4]); noms = sys.argv[4].split(",") if len(sys.argv) > 4 else ["PP_GARNITURE_HAUT", "PP_GARNITURE_BAS"]
D_ = np.arange(-.9, -3.5, -.2); S_ = np.arange(s0, s1 + .01, float(sys.argv[5]) if len(sys.argv) > 5 else .5); E = np.full((len(S_), len(D_)), -9.0); rng = np.random.default_rng(3); pas = S_[1] - S_[0]
P0 = []
for n in noms:
    V, T_ = z[n + ":v"], z[n + ":t"]; X_ = V[T_]; ar = np.linalg.norm(np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]), axis=1) / 2; k = rng.choice(len(T_), 120000, p=ar / ar.sum()); u = rng.random((len(k), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P0.append(np.r_[V, X_[k, 0] + u[:, :1] * (X_[k, 1] - X_[k, 0]) + u[:, 1:] * (X_[k, 2] - X_[k, 0])])
P0 = np.concatenate(P0); c = K.point(Q.au(S_)[0]); P0 = P0[np.concatenate([(((g[:, None] - c) ** 2).sum(2).min(1) < 36) for g in np.array_split(P0, 40)])]
CS = Q.CF[(Q.LS[:-1] > s0 - 2) & (Q.LS[:-1] < s1 + 2)]; LSs = Q.LS[:-1][(Q.LS[:-1] > s0 - 2) & (Q.LS[:-1] < s1 + 2)]
for a in np.r_[np.arange(0, 1, .2), np.arange(1, 6, .33), np.arange(6, 16, 1.0)]:
    r = REL(F.applique(F.matrice(A, B, -a), P0)); m = (r[2] < -.8) & (r[2] > -3.6) & (np.abs(r[3]) < 2.5); r = r[:, m]; s = np.concatenate([LSs[((g[:, None] - CS) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 20)]); i = np.round((s - s0) / pas).astype(int); j = np.round((-.9 - r[2]) / .2).astype(int); ok = (i >= 0) & (i < len(S_)) & (j >= 0) & (j < len(D_)); np.maximum.at(E, (i[ok], j[ok]), r[3][ok])
H = Q.habit(S_); print("e max de la porte / habillage ; d :", " ".join("%11.1f" % d for d in D_))
for i, s in enumerate(S_):
    h = [np.interp(-d, -H[i, :7, 1], H[i, :7, 0]) if H[i, 0, 1] >= d >= H[i, 6, 1] else np.nan for d in D_]; print("s %5.1f  y %5.1f a %6.1f " % (s, *c[i][1:]), " ".join("%5.2f/%5.2f%s" % (max(e, -9), k, "*" if e > k - .02 else " ") for e, k in zip(E[i], h)))
