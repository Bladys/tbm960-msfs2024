# -*- coding: utf-8 -*-
"""moquette_commune.py : la moquette du TBM 960, la meme au poste et en cabine (F2 et F3 de l'examen).
Carreau de 192 mm, 2048 px (10,7 px/mm), raccordable. Velours ras serre : touffes de 1,1 mm, fibres couchees chacune dans son sens, fil chine.
Teinte : photo 13a_plancher_sangle_secours_train.png, comparee au cuir creme de la meme photo : 76 70 66 au soleil, 37 32 30 a l'ombre entre les sieges ; retenu 62 56 52.
Sorties (ce dossier) :
  TBM960_MOQUETTE_{ALBD,NORM,COMP}.png          carreau complet, pour la cabine (equipe mobilier)
  TBM960_DETAIL_MOQUETTE_{ALBD,NORM,COMP}.png   le meme carreau ramene autour de 128, pose par-dessus la carte de la coque (cote 192 mm dans details.json)
  details.json                                  table commune avec MOQUETTE a 192 mm, 2048 px
Option : depuis=<dossier> : reprend un TBM960_MOQUETTE_* deja fait (celui du mobilier) et n'en tire que les cartes de detail."""
import json, os, sys
import numpy as np
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/commun"); sys.dont_write_bytecode = True
D = T + "refonte/porte6/src/poste/moquette/"; TEINTE = np.array([62, 56, 52.]); COTE, PX = 192.0, 2048
srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055); lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); u8 = lambda x: np.round(np.clip(x, 0, 255)).astype(np.uint8)
dep = next((a[7:] for a in sys.argv[1:] if a.startswith("depuis=")), None)
if dep: A, N, C = (np.asarray(Image.open(os.path.join(dep, "TBM960_MOQUETTE_%s.png" % s)).convert("RGB")).astype(float) for s in ("ALBD", "NORM", "COMP"))
else:
    from details import Carreau
    from scipy import ndimage as nd
    c = Carreau(COTE, PX, 960); d, b, i = c.cellules(1.10, .20, .92); n = int(i.max()) + 1; r = np.random.default_rng(13); q, t, sens = r.random(n)[i], r.normal(0, 1, n)[i], r.integers(0, 4, n)[i]
    f = np.fft.fftfreq(PX, COTE / PX); fx, fy = np.meshgrid(f, f); fib = np.zeros((PX, PX), np.float32)
    for k in range(4):                                       # fibres de 0,33 mm de large et 1,5 mm de long, quatre sens
        a = np.pi * (k + .35) / 4; u, v = fx * np.cos(a) + fy * np.sin(a), -fx * np.sin(a) + fy * np.cos(a); z = np.fft.ifft2(np.fft.fft2(r.standard_normal((PX, PX))) * np.exp(-(u * 1.5) ** 2) * np.exp(-((np.abs(v) - 1 / .62) / .75) ** 2)).real; fib = np.where(sens == k, z / z.std(), fib)
    bosse = 1 - np.exp(-(b / .24) ** 1.3); couche = c.bruit(15, .5, k=2); h = .20 * bosse * (.65 + .35 * q) + .035 * fib + .02 * couche; h = nd.gaussian_filter(h, .8, mode="wrap")
    ton = (.66 + .34 * bosse) * (1 + .13 * np.clip(t, -2, 2) + .17 * np.clip(fib, -2.5, 2.5) + .045 * couche); clair = (r.random(n) < .14)[i]; ton = ton * np.where(clair, 1.32, 1.0); chaud = 1 + .035 * np.clip(r.normal(0, 1, n), -2, 2)[i][..., None] * np.array([1.0, 0, -1.0]); L = ton[..., None] * chaud
    A = np.zeros((PX, PX, 3)); m = lin(TEINTE / 255)
    g = np.ones(3)
    for _ in range(6): A = srgb(np.clip(L * m * g, 0, 1)) * 255; g *= (lin(TEINTE / 255) / lin(A.reshape(-1, 3).mean(0) / 255))
    N = (c.normale(h) * .5 + .5) * 255; C = np.stack([(.60 + .40 * bosse) * 255, (.93 + .025 * np.clip(fib, -2, 2)) * 255, np.zeros_like(h)], -1)
    for X, s in ((A, "ALBD"), (N, "NORM"), (C, "COMP")): Image.fromarray(u8(X)).save(D + "TBM960_MOQUETTE_%s.png" % s)
moy = A.reshape(-1, 3).mean(0); De = 128 * A / moy; ao, ru = C[..., 0], C[..., 1]; Dc = np.stack([128 * ao / ao.mean(), 128 + (ru - ru.mean()), np.full_like(ao, 128)], -1)
for X, s in ((De, "ALBD"), (N, "NORM"), (Dc, "COMP")): Image.fromarray(u8(X)).save(D + "TBM960_DETAIL_MOQUETTE_%s.png" % s)
J = json.load(open(T + "refonte/commun/details/details.json")); J["MOQUETTE"] = dict(cote_mm=COTE, pixels=int(A.shape[0]), comp=1); json.dump(J, open(D + "details.json", "w"), indent=1)
nn = N / 127.5 - 1; print("teinte moyenne", moy.round(1), "ecart type", A.reshape(-1, 3).std(0).round(1), "; pente efficace du relief %.1f deg" % np.degrees(np.arctan(np.sqrt(((nn[..., 0] ** 2 + nn[..., 1] ** 2) / nn[..., 2] ** 2).mean()))), "; detail ALBD", De.mean().round(1), De.std().round(1))
