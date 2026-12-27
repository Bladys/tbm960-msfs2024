# -*- coding: utf-8 -*-
"""panneau.py : grain PANNEAU, peinture epoxy granitee des tableaux de bord (dessine par nous, bruit filtre raccordable). Carreau de 48 mm en 1024 : 0,047 mm par point, grains de 0,25 a 0,6 mm."""
import json, os
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "details"); N, COTE = 1024, 48.0; r = np.random.default_rng(960); pas = COTE / N
fx, fy = np.meshgrid(np.fft.fftfreq(N, pas), np.fft.fftfreq(N, pas)); f = np.hypot(fx, fy)
def bruit(taille, larg=.45): h = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * np.exp(-((np.log(np.maximum(f, 1e-6) * taille) / larg) ** 2) / 2)).real; return h / h.std()
a = bruit(.55); h = np.tanh(a * .9) + .45 * bruit(.28) + .25 * bruit(1.6)                              # bosses aplaties, comme une peinture projetee
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; k = .075 / np.hypot(gx, gy).std(); gx, gy = gx * k, gy * k
n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)             # normale DirectX : vert vers le bas de l'image
Image.fromarray(np.clip(np.round((n * .5 + .5) * 255), 0, 255).astype("uint8"), "RGB").save(os.path.join(D, "TBM960_DETAIL_PANNEAU_NORM.png"))
p = os.path.join(D, "details.json"); J = json.load(open(p, encoding="utf-8")); J["PANNEAU"] = {"cote_mm": COTE, "pixels": N}; json.dump(J, open(p, "w", encoding="utf-8"), indent=1)
v = n[..., :2] * 127.5; print("ecart type des pentes (sur 128) %.1f, maxi %.0f" % (v.std(), abs(v).max()), "raccord %.2f contre %.2f" % (np.abs(h[:, 0] - h[:, -1]).mean(), np.abs(h[:, 1] - h[:, 0]).mean()))

q = h - h.mean(); q /= q.std(); g = bruit(.30); g /= g.std()                                               # creux plus sombres et plus mats, bosses polies par les mains ; 128 = neutre
Image.fromarray(np.stack([np.clip(128 + 9 * q, 90, 150), np.clip(128 - 11 * q, 90, 170), np.full_like(q, 128)], -1).round().astype("uint8"), "RGB").save(os.path.join(D, "TBM960_DETAIL_PANNEAU_COMP.png"))
t = np.clip(128 + 11 * q + 7 * g, 84, 172); Image.fromarray(np.repeat(t[..., None], 3, -1).round().astype("uint8"), "RGB").save(os.path.join(D, "TBM960_DETAIL_PANNEAU_ALBD.png")); print("teinte", t.mean().round(1), t.std().round(1))
