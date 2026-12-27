"""bord libre de chaque equipement : plonge-t-il sous la peau maillee ?  assise.py <npz>   hauteur (po) au-dessus de la peau, le long du rayon ; positive = jour visible sous le bord."""
import sys, os; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(ICI, "..", "src", "fuselage"), os.path.join(ICI, "factice")): sys.path.insert(0, p)
import numpy as np, bandes_lisses as PL, maille_peau as MP
Z = np.load(sys.argv[1]); P, K = Z["P"].astype(float), Z["K"]; noms = [str(x).split("|") for x in Z["noms"]]
for k, n in enumerate(noms):
    if n[1] != "Q" or not n[0].startswith("EQ_"): continue
    T = P[K == k]; q = np.round(T.reshape(-1, 3) / 1e-4).astype(np.int64); _, i0, u = np.unique(q, axis=0, return_index=True, return_inverse=True); X = T.reshape(-1, 3)[i0]; f = u.reshape(-1, 3); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); s, c = np.unique(e, axis=0, return_counts=True); b = np.unique(s[c == 1])
    if not len(b): print("%-24s ferme" % n[0]); continue
    t, a = PL.angle_de(X[b]); h = np.linalg.norm(X[b][:, :2] - np.c_[0 * a, [0] * len(a)], axis=1) * 0; S_ = MP.surface(t, a); d = np.stack([np.sin(t), np.cos(t)], 1); h = ((X[b][:, :2] - S_[:, :2]) * d).sum(1); i = h.argmax(); print("%-24s bord libre %4d points, hauteur %.3f a %.3f  (le plus haut en %s)%s" % (n[0], len(b), h.min(), h.max(), np.round(X[b][i], 2), "   JOUR" if h.max() > -.004 else ""))
