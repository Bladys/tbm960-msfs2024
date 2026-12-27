# morceaux ranges l'un sur l'autre (memes pixels) alors que la peinture attendue differe : combien, ou ?
import numpy as np
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
for quoi, fi in (("avant", C + "avant/TBM960_CAPOT_ALBD.png"), ("apres", D + "projet/texture/TBM960_CAPOT_ALBD.png")):
    d = np.load(C + "k_%s.npz" % quoi); u, p, o, noms, m = d["u"].astype(float), d["p"].astype(float), d["o"], d["noms"], d["m"]; im = np.asarray(Image.open(fi).convert("RGB")).astype(int); n = im.shape[0]
    fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2; c = p.mean(1); uu = u.mean(1); q = np.nonzero((m == "capot_ext") & (ar > .004))[0]
    col = im[np.clip(((1 - uu[:, 1]) * n).astype(int), 0, n - 1), np.clip((uu[:, 0] * n).astype(int), 0, n - 1)]; rouge = (col[:, 0] > 120) & (col[:, 1] < 70); noir = col.max(1) < 60; cl = np.where(rouge, 2, np.where(noir, 0, 1))
    # meme place dans l'atlas, a 3 pixels pres, et positions distantes de plus de .4 po
    k = np.round(uu[q] * n / 3).astype(int); _, iv, nb = np.unique(k, axis=0, return_inverse=True, return_counts=True); iv = iv.ravel(); double = nb[iv] > 1; print(quoi, "triangles peints", len(q), "places partagees", double.sum(), "aire %.1f" % ar[q][double].sum())
    # couleur attendue : celle du plus proche triangle non partage, de meme sens
    from scipy.spatial import cKDTree
    s = q[~double]; T = cKDTree(np.c_[c[s], fn[s] / (2 * ar[s])[:, None] * .3]); j = q[double]; dd, ii = T.query(np.c_[c[j], fn[j] / (2 * ar[j])[:, None] * .3], k=5); att = np.median(cl[s][ii], axis=1); faux = (att != cl[j]) & (cl[s][ii].std(1) == 0) & (dd[:, 0] < .8)
    print("  couleur differente de tous ses voisins :", faux.sum(), "aire %.2f po2" % ar[j[faux]].sum())
    for i in j[faux][np.argsort(-ar[j[faux]])][:14]: print("    %-14s aire %.3f en %s classe %d normale %s uv %s" % (noms[o[i]], ar[i], c[i].round(2), cl[i], (fn[i] / (2 * ar[i])).round(2), (uu[i] * n).round(0)))
