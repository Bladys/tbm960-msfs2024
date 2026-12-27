import geo as G, numpy as np
np.set_printoptions(precision=4, suppress=True)
print("oeil", G.OEIL)
T = G.tris("TBM960_FUSELAGE", seulement=("VITRE_PILOTE",)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); n /= a[:, None]; print("vitre : %d triangles" % len(T))
# faces : interieure et exterieure ? epaisseur
c = T.mean(1); 
for s, nom in ((1, "tournee vers la gauche (dehors)"), (-1, "tournee vers la droite (dedans)")):
    q = n[:, 0] * s > .3; print(nom, q.sum(), "aire cm2 %.0f" % (a[q].sum() / 2 * 1e4), "normale moyenne", (n[q] * a[q, None]).sum(0) / a[q].sum() if q.any() else "", "boite", T[q].reshape(-1, 3).min(0) if q.any() else "", T[q].reshape(-1, 3).max(0) if q.any() else "")
q = n[:, 0] < -.3
if not q.any(): q = n[:, 0] > .3
V = T[q].reshape(-1, 3)
# contour : projete dans (z, y)
from collections import Counter
E = Counter()
K = lambda p: tuple(np.round(p, 5))
for t in T[q]:
    for i in range(3): E[tuple(sorted((K(t[i]), K(t[(i + 1) % 3]))))] += 1
B = [e for e, k in E.items() if k == 1]; print("bord :", len(B), "aretes")
P = np.array(sorted({p for e in B for p in e}, key=lambda p: np.arctan2(p[1] - .47, p[2] + 3.3))); print(P[::max(1, len(P) // 28)])
# surface x(z, y) ajustee
A = np.c_[np.ones(len(V)), V[:, 2] + 3.3, V[:, 1] - .47, (V[:, 2] + 3.3) ** 2, (V[:, 2] + 3.3) * (V[:, 1] - .47), (V[:, 1] - .47) ** 2]; co, *_ = np.linalg.lstsq(A, V[:, 0], rcond=None); print("x(z,y) =", co, "ecart max mm", 1000 * np.abs(A @ co - V[:, 0]).max())
