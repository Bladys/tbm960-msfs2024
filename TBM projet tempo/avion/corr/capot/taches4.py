# triangles peints dont les pixels appartiennent a un autre endroit de l'avion, et dont la couleur differe de celle attendue sur place
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
d = np.load(C + "k_apres.npz"); u, p, o, noms, m = d["u"].astype(float), d["p"].astype(float), d["o"], d["noms"], d["m"]; im = np.asarray(Image.open(D + "projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB")).astype(int); n = im.shape[0]; pos = np.load(D + "travail_m/capot_position.npy", mmap_mode="r"); k = pos.shape[0]
fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2; c = p.mean(1); uu = u.mean(1); q = np.nonzero((m == "capot_ext") & (ar > .004))[0]; N = fn / np.maximum(2 * ar, 1e-12)[:, None]
v = np.array(pos[np.clip((uu[q, 1] * k).astype(int), 0, k - 1), np.clip((uu[q, 0] * k).astype(int), 0, k - 1)]); v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; e = np.linalg.norm(v - c[q], axis=1)
col = im[np.clip(((1 - uu[q, 1]) * n).astype(int), 0, n - 1), np.clip((uu[q, 0] * n).astype(int), 0, n - 1)]; bon = q[e < .06]; T = cKDTree(np.c_[c[bon], N[bon] * .4]); cb = col[e < .06]; j = np.nonzero(e > .2)[0]; dd, ii = T.query(np.c_[c[q[j]], N[q[j]] * .4], k=3)
ec = np.abs(cb[ii].astype(int) - col[j][:, None]).max(2).min(1); w = ec > 45; print("triangles peints %d, position d'ailleurs %d (%.1f po2), couleur differente %d (%.2f po2)" % (len(q), len(j), ar[q[j]].sum(), w.sum(), ar[q[j[w]]].sum()))
for t in np.argsort(-ar[q[j]] * w)[:min(26, w.sum())]:
    i = q[j[t]]; print("  %-13s aire %.3f en %-24s normale %-22s couleur %s attendue %s ecart %.1f" % (noms[o[i]], ar[i], c[i].round(2), N[i].round(2), col[j[t]], cb[ii[t][0]], e[j[t]]))
