# -*- coding: utf-8 -*-
"""mesure_cartes.py : couleur, rugosite et metal medians de chaque finition, lus dans les cartes livrees (index des finitions : passe NUM de la cuisson)."""
import json, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/"; j = json.load(open(Z + "travail/cuisson/cuisson.json", encoding="utf-8")); num = {v: k for k, v in j["finitions"].items()}
Q = [np.array(Image.open(Z + "travail/cuisson/NUM_%d.png" % q).convert("RGB"))[..., 0] for q in range(4)]; h = Q[0].shape[0]; t = 2 * h; N = np.zeros((t, t), np.uint8)
for q in range(4): i, k = q % 2, q // 2; N[t - (k + 1) * h:t - k * h, i * h:(i + 1) * h] = Q[q]
A, C = (np.array(Image.open(Z + "sortie/texture/CKP_CONSOLE_%s.png" % s).convert("RGB")) for s in ("ALBD", "COMP")); print("albedo", A.min(), A.max(), " occlusion", C[..., 0].min(), " rugosite", C[..., 1].min(), C[..., 1].max())
R = []
for i in np.unique(N):
    if not i: continue
    m = N == i; a = A[m]; c = C[m]; R.append((np.median(c[:, 1]) / 255, "%-18s %5.1f %% de la carte  couleur %3d %3d %3d  rugosite %.2f (5 a 95 %% : %.2f a %.2f)  metal %.2f  occlusion %.2f" % (num.get(int(i), "?"), 100 * m.mean(), *np.median(a, 0), np.median(c[:, 1]) / 255, *np.percentile(c[:, 1], (5, 95)) / 255, np.median(c[:, 2]) / 255, np.median(c[:, 0]) / 255)))
for r, s in sorted(R): print(s)
