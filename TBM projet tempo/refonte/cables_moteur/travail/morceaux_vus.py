"""morceaux_vus.py PIECE [n] : par morceau (coque), triangles et part bien vue / fente / prudence / jamais, place ; d'apres le dernier tri des faces vues de l'essai."""
import sys, numpy as np
z = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/essais/cables_moteur/faces_vues.npz", allow_pickle=True); noms = [str(n) for n in z["noms"]]
for piece in sys.argv[1].split(","):
    i = noms.index(piece); X = z["X%d" % i] / .0254; X = np.stack([X[..., 0], X[..., 2], -X[..., 1]], -1); v = z["v%d" % i]; c = z["c%d" % i]; L = []
    for k in np.unique(c):
        m = c == k; q = X[m].reshape(-1, 3); g = (q.min(0) + q.max(0)) / 2; w = v[m]; a = np.linalg.norm(np.cross(X[m][:, 1] - X[m][:, 0], X[m][:, 2] - X[m][:, 0]), axis=1) / 2; L.append((int(m.sum()), int((w == 1).sum()), int((w == 2).sum()), int((w == 3).sum()), int((w == 0).sum()), g, q.max(0) - q.min(0), 100 * a[w == 1].sum() / a.sum()))
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 40; L.sort(key=lambda q: -q[0]); print("== %s : %d morceaux, %d triangles ; bien vus %d, fente %d, prudence %d, jamais %d" % (piece, len(L), len(v), *(int((v == k).sum()) for k in (1, 2, 3, 0))))
    for t in L[:N]: print("  %5d tri  bien %4d fente %4d prud %4d jamais %4d  aire bien vue %3.0f %%  centre (%6.2f;%6.2f;s%6.2f) th %4.0f  taille %.1f x %.1f x %.1f" % (*t[:5], t[7], t[5][0], t[5][1], -3.85 - t[5][2], np.degrees(np.arctan2(t[5][1], t[5][0])), *t[6]))
