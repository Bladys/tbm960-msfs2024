# -*- coding: utf-8 -*-
"""cartes_coque.py : etape 3/3. Repart des cartes livrees CKP_COQUE_{ALBD,COMP,NORM}.png et ne repeint QUE les ilots de moquette et la cloison derriere les palonniers (plus 6 px de debord dans les vides).
Moquette : teinte commune 62 56 52 (moquette/moquette_commune.py), plages brossees de 30 a 150 mm, usure legere devant les palonniers, ombre douce de travail/ombre.npz. Cloison : meme grain, presque noire (photo 09a)."""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; Q = T + "refonte/porte6/src/poste/coque/"; E = T + "cockpit_d/zones/coque/sortie/texture/CKP_COQUE_%s.png"; N = 4096; TEINTE = np.array([62, 56, 52.]); NOIR = np.array([25, 24.5, 24.])
im = {k: np.asarray(Image.open(E % k)).copy() for k in ("ALBD", "COMP", "NORM")}; print({k: (v.shape, Image.open(E % k).mode) for k, v in im.items()})
d = np.load(Q + "neuf.npz"); I = json.loads(str(d["info"])); qui = np.zeros((N, N), np.uint8); pos = np.zeros((N, N, 3), np.float32); occ = np.zeros((N, N), bool); touche = {}
for k, o in enumerate(I):
    if o["type"] != "MESH": continue
    co, vi, uv, ls, lt, mi = (d["%d_%s" % (k, s)] for s in ("co", "vi", "uv", "ls", "lt", "mi")); q = uv * [N, -N] + [0, N] - .5
    for a, b, m in zip(ls, lt, mi):
        nm = o["mats"][m]
        if not nm.startswith("CKP_COQUE"): continue
        c = 0 if "MOQUETTE" not in nm else 2 if o["nom"] == "COQ_CLOISON" else 1
        if c: touche[o["nom"]] = touche.get(o["nom"], 0) + 1
        for j in range(1, b - 1):
            t = [a, a + j, a + j + 1]; p = q[t]; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 2, N); D = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(D) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); u = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / D; v = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / D; e = (u >= -.002) & (v >= -.002) & (u + v <= 1.002)
            occ[y0:y1, x0:x1] |= e
            if c: w = co[vi[t]]; S = w[0] + u[e][:, None] * (w[1] - w[0]) + v[e][:, None] * (w[2] - w[0]); qui[y0:y1, x0:x1][e] = c; pos[y0:y1, x0:x1][e] = S
print("pieces repeintes", touche, "px moquette", (qui == 1).sum(), "px cloison", (qui == 2).sum()); dans = qui > 0
dist, (iy, ix) = nd.distance_transform_edt(~dans, return_indices=True); zone = dans | ((dist <= 6) & ~occ); yy, xx = np.where(zone); sy, sx = iy[yy, xx], ix[yy, xx]; c = qui[sy, sx]; p = pos[sy, sx]; mq = c == 1
O = np.load(Q + "travail/ombre.npz"); f = lambda g, v: (v - g[0]) / (g[1] - g[0]); sol, clo = nd.gaussian_filter(O["sol"], 1.4), nd.gaussian_filter(O["cloison"], 1.2)      # adouci : le siege coulisse, l'ombre est celle du repos
ao = np.where(mq, nd.map_coordinates(sol, [f(O["gy"], p[:, 1]), f(O["gx"], p[:, 0])], order=1, mode="nearest"), nd.map_coordinates(clo, [f(O["gz"], p[:, 2]), f(O["gx"], p[:, 0])], order=1, mode="nearest")); ao = .25 + .75 * np.clip(ao / .92, 0, 1)
def bruit(mm, g):       # bruit doux en metres, meme valeur au meme endroit quel que soit l'ilot
    r = np.random.default_rng(g).standard_normal((3000 // mm + 9,) * 2); h = nd.gaussian_filter(r, .75); h /= h.std(); b = np.where(mq, p[:, 1] - 2.2, p[:, 2] + .6); return nd.map_coordinates(h, [b * 1000 / mm + 2, (p[:, 0] + .8) * 1000 / mm + 2], order=3, mode="wrap")
bord = np.where(mq, np.clip((3.871 - p[:, 1]) / .12, 0, 1), 1); pl = np.tanh(1.1 * (.62 * bruit(75, 1) + .5 * bruit(34, 2) + .45 * bruit(150, 3))); t = 1 + np.where(mq, .15, .10) * pl * bord                 # plages brossees, eteintes en rejoignant la cabine
us = np.exp(-((p[:, 1] - 2.86) / .10) ** 2) * (np.exp(-((np.abs(p[:, 0]) - .30) / .13) ** 2)) * mq; t *= 1 + .10 * us      # la ou posent les talons
sombre = .80 + .20 * np.clip((ao - .25) / .75, 0, 1); col = np.where(mq[:, None], TEINTE, NOIR) * (t * sombre)[:, None]
g = np.random.default_rng(9).uniform(-.5, .5, len(col))[:, None]; im["ALBD"][yy, xx, :3] = np.clip(np.round(col + g), 0, 255).astype(np.uint8)
im["COMP"][yy[~mq], xx[~mq], 0] = 255;      # le rouge (ombre) de la moquette reste celui livre : socle/ensemble.py y multiplie deja l'ombre des sieges et de la console a l'export, la mettre ici la compterait deux fois
im["COMP"][yy, xx, 1] = np.round(255 * np.where(mq, .94 - .03 * pl * bord, .90)); im["COMP"][yy, xx, 2] = 0
n2 = c == 2; im["NORM"][yy[n2], xx[n2], :3] = im["NORM"][yy[n2], xx[n2], :3] * 0 + np.array([128, 128, 255], np.uint8)
os.makedirs(Q + "sortie/texture", exist_ok=True)
for k, v in im.items():
    o_ = np.asarray(Image.open(E % k)); hors = (o_ != v).any(-1) & ~zone; print(k, "pixels changes hors moquette et cloison :", int(hors.sum()), "; dans", int(((o_ != v).any(-1) & zone).sum())); Image.fromarray(v).save(Q + "sortie/texture/CKP_COQUE_%s.png" % k, compress_level=6)
A = im["ALBD"][qui == 1][:, :3].astype(float); B = im["ALBD"][qui == 2][:, :3].astype(float); print("base moquette moy", A.mean(0).round(1), "ecart type", A.std(0).round(1), "| cloison", B.mean(0).round(1), B.std(0).round(1), "| AO", np.percentile(ao[mq], [5, 50, 95]).round(2)); sain = ao > .8; print("moquette au clair", col[mq & sain].mean(0).round(1))
