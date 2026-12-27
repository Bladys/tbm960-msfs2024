# petit carre rouge vu sur le bord roule, cote gauche : quel triangle, quelle place dans l'atlas, quelle position cuite ?
import numpy as np
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
d = np.load(C + "k_apres.npz"); u, p, o, noms, m = d["u"].astype(float), d["p"].astype(float), d["o"], d["noms"], d["m"]; im = np.asarray(Image.open(D + "projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB")).astype(int); n = im.shape[0]; pos = np.load(D + "travail_m/capot_position.npy", mmap_mode="r"); k = pos.shape[0]
r = np.array([(a, b, 1 - a - b) for a in np.linspace(.05, .9, 9) for b in np.linspace(.05, .9, 9) if a + b < .96])
q = np.nonzero((m == "capot_ext") & (p[..., 2].max(1) > -9))[0]; L = []
for i in q:
    uu = r @ u[i]; pp = r @ p[i]; c = im[np.clip(((1 - uu[:, 1]) * n).astype(int), 0, n - 1), np.clip((uu[:, 0] * n).astype(int), 0, n - 1)]; rouge = (c[:, 0] > 120) & (c[:, 1] < 60) & (c[:, 2] < 70)
    s = -pp[:, 2] - 3.85; haut = pp[:, 1]
    # rouge attendu : bande du haut ; on ne garde que ce qui est rouge bien au-dessus du bord haut de la bande
    v = np.array(pos[np.clip((uu[:, 1] * k).astype(int), 0, k - 1), np.clip((uu[:, 0] * k).astype(int), 0, k - 1)]); v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; e = np.linalg.norm(v - pp, axis=1)
    if rouge.any() and (e[rouge] > .15).any(): L.append((e[rouge].max(), i, rouge.mean(), pp[rouge].mean(0).round(2), v[rouge].mean(0).round(2), (u[i].mean(0) * n).round(0)))
L.sort(key=lambda t: -t[0]); print(len(q), "triangles ;", len(L), "avec du rouge pris ailleurs")
for e, i, f, a, b, uv in L[:24]: print("  %-14s ecart %.2f part %.2f en %s cuit %s uv %s" % (noms[o[i]], e, f, a, b, uv))
