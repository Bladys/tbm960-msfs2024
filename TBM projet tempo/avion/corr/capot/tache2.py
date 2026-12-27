import numpy as np
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
d = np.load(C + "k_apres.npz"); u, p, o, noms, m = d["u"].astype(float), d["p"].astype(float), d["o"], d["noms"], d["m"]; im = np.asarray(Image.open(D + "projet/texture/TBM960_CAPOT_ALBD.png").convert("RGB")).astype(int); n = im.shape[0]; pos = np.load(D + "travail_m/capot_position.npy", mmap_mode="r"); k = pos.shape[0]; print("albedo", n, "position", k)
for cote in (1, -1):
    c = p.mean(1); q = np.nonzero((np.abs(c - np.array([cote * 10.1, 3.0, -4.1])) < np.array([1.3, 1.6, 1.3])).all(1) & (m == "capot_ext"))[0]; print("cote", cote, len(q), "triangles")
    for i in q:
        ar = np.linalg.norm(np.cross(p[i][1] - p[i][0], p[i][2] - p[i][0])) / 2
        if ar < .001: continue
        uu = u[i].mean(0); pp = c[i]; col = im[min(int((1 - uu[1]) * n), n - 1), min(int(uu[0] * n), n - 1)]; v = np.array(pos[min(int(uu[1] * k), k - 1), min(int(uu[0] * k), k - 1)]); v = np.array([v[0], v[2], -v[1]])
        b = (u[i] * k); L = [np.linalg.norm(b[a_] - b[(a_ + 1) % 3]) for a_ in range(3)]
        rouge = col[0] > 120 and col[1] < 60
        if rouge or np.linalg.norm(v - pp) > .15: print("  %-13s aire %.4f en %s coul %s cuit %s ecart %.2f uv %s cotes px %s" % (noms[o[i]], ar, pp.round(2), col, v.round(2), np.linalg.norm(v - pp), (uu * k).round(1), np.round(L, 1)))
