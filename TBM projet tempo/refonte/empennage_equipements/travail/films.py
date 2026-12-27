"""jeu entre les films d'immatriculation et les toles de la queue :  films.py <npz immat> <npz queue>"""
import sys, numpy as np
A, B = np.load(sys.argv[1]), np.load(sys.argv[2]); na, nb = [[str(x).split("|")[0] for x in Z["noms"]] for Z in (A, B)]
def tri(Z, noms, L): return np.concatenate([Z["P"].astype(float)[Z["K"] == noms.index(n)] for n in L])
for f, L in (("IMMAT_DERIVE_G", ["QUEUE_DERIVE", "QUEUE_ARETE_DORSALE", "QUEUE_TOLE"]), ("IMMAT_DERIVE_D", ["QUEUE_DERIVE", "QUEUE_ARETE_DORSALE", "QUEUE_TOLE"]), ("IMMAT_GOUVERNE_G", ["QUEUE_DIRECTION_GOUVERNE"]), ("IMMAT_GOUVERNE_D", ["QUEUE_DIRECTION_GOUVERNE"])):
    T = tri(A, na, [f]); s = 1 if f[-1] == "G" else -1; bary = np.array([[1/3, 1/3, 1/3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.8, .1, .1]]); X = np.einsum("bk,tkc->tbc", bary, T).reshape(-1, 3)
    for q in L:
        M = tri(B, nb, [q]); m = (M[:, :, 0].mean(1) * s > .05) & (M[:, :, 1].min(1) < 45) & (M[:, :, 1].max(1) > 29); M = M[m]; Y = M[:, :, 1:]; d = (Y[:, 1, 0] - Y[:, 0, 0]) * (Y[:, 2, 1] - Y[:, 0, 1]) - (Y[:, 1, 1] - Y[:, 0, 1]) * (Y[:, 2, 0] - Y[:, 0, 0]); ok = np.abs(d) > 1e-9; M, Y, d = M[ok], Y[ok], d[ok]; h = np.full(len(X), np.inf)
        for i in range(0, len(X), 400):
            p = X[i:i + 400, None, 1:]; u = ((p[..., 0] - Y[None, :, 0, 0]) * (Y[:, 2, 1] - Y[:, 0, 1]) - (p[..., 1] - Y[None, :, 0, 1]) * (Y[:, 2, 0] - Y[:, 0, 0])) / d; v = ((Y[:, 1, 0] - Y[:, 0, 0]) * (p[..., 1] - Y[None, :, 0, 1]) - (Y[:, 1, 1] - Y[:, 0, 1]) * (p[..., 0] - Y[None, :, 0, 0])) / d; dedans = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); x = M[None, :, 0, 0] + u * (M[:, 1, 0] - M[:, 0, 0]) + v * (M[:, 2, 0] - M[:, 0, 0]); g = np.where(dedans, (X[i:i + 400, None, 0] - x) * s, np.inf); h[i:i + 400] = np.where(np.isfinite(g).any(1), np.min(g, 1), np.inf)
        j = np.isfinite(h); print("%-18s sur %-26s %5d points au-dessus, jeu min %.4f median %.4f max %.4f po   %s" % (f, q, j.sum(), h[j].min(), np.median(h[j]), h[j].max(), np.round(X[j][h[j].argmin()], 2)) if j.any() else "%-18s sur %-26s aucun point" % (f, q))
