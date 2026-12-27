# -*- coding: utf-8 -*-
"""Reprend les rangs du bras et de la poignee de la grille basse : cinq rangs de plus (moyeu, bord du cuir), puis chaque sommet pose a mi-hauteur entre cordes et surface haute. Les deux panneaux de la tete ne changent pas."""
import sys, os; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from grilles import *
from scipy.spatial import cKDTree
RT2 = np.sort(np.r_[RT, 1.06, 1.49, 1.9, 2.29, 4.13]); IC, IB = int(np.flatnonzero(RT2 == 4.05)[0]), int(np.flatnonzero(RT2 == 8.97)[0])
if __name__ == "__main__":
    f = V + "travail/grille_bas.npz"; g = dict(np.load(f)); b = np.load(V + "travail/peau_base.npz"); D = b["P"].astype(float); A = np.stack([ech(D, np.full(NC + 1, t), angles(t)) for t in RT2]); A[0, :, 0] = 0; A[-1] = g["A"][-1]; z = np.load(V + "travail/haute.npz"); P = np.vstack([z[k].reshape(-1, 3).astype(float) for k in ("cuir0", "bague", "corps")]); T = cKDTree(P); cen = A[:, :-1].mean(1)
    for tour in range(3):
        H = np.concatenate([A[:, -2:-1], A, A[:, 1:2]], 1); du = np.gradient(H, axis=1)[:, 1:-1]; dv = np.gradient(A, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True); s = np.sign(((A - cen[:, None]) * n).sum(-1).mean()); n *= s; mx = 0
        for i in range(len(A) - 1):
            r = 1.0 if RT2[i] in (4.05, 4.13, 8.97) else 2.6
            for j in range(NC):
                q = T.query_ball_point(A[i, j], r)
                if len(q) < 4: d, q = T.query(A[i, j], 12)
                d = float(((P[q] - A[i, j]) @ n[i, j]).mean()) + (.05 if i not in (IC,) else .0); m = n[i, j].copy()
                if i == 0: m[0] = 0
                A[i, j] += m * np.clip(d, -1.2, 1.2) * .8; mx = max(mx, abs(d))
            A[i, -1] = A[i, 0]
        print("tour", tour, "plus grand ecart rattrape %.2f mm" % mx)
    g.update(A=A.astype(np.float32), ic=IC, ib=IB); np.savez_compressed(f + ".neuf.npz", **g); os.replace(f + ".neuf.npz", f); print("grille", A.shape, "cuir des rangs", IC, "a", IB, "; triangles par demi-volant", 2 * ((len(A) - 1) * NC + 2 * NR * 20))
