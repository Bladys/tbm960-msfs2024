# -*- coding: utf-8 -*-
"""Couleurs du vrai 960 (video), rapportees au blanc du bati-moteur dans la meme image : ordre de grandeur, l'eclairage n'est pas mesure."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
import numpy as np
from PIL import Image, ImageDraw
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; O = T + "refonte/moteur/travail/"
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); E = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
import sys
def releve(f, blanc, pts, sortie, k=1.0):
    p = Image.open(T + f).convert("RGB"); A = np.asarray(p, float) / 255; m = lambda x, y, r=5: lin(A[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3)).mean(0); b = m(*blanc); d = ImageDraw.Draw(p); print(f, "blanc", (E(b) * 255).round().astype(int))
    for n, x, y in pts:
        c = m(x, y); print("  %-22s pixel %s  rapporte au blanc du bati (221,221,217) : %s" % (n, tuple((E(c) * 255).round().astype(int).tolist()), tuple((np.clip(E(c / b * lin(np.array([221, 221, 217]) / 255.)), 0, 1) * 255).round().astype(int).tolist()))); d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(255, 0, 255), width=3); d.text((x + 12, y - 8), n, fill=(255, 0, 255))
    p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS).save(O + sortie)
releve("compartiment/v854.jpg", (1124, 716), [("joint rouge montant", 1472, 1000), ("joint rouge seuil", 1167, 1722), ("joint rouge haut", 1590, 370), ("durite rouge", 965, 880), ("panneau de porte", 1040, 382), ("nervure de porte", 905, 390), ("charniere verte", 1180, 545), ("ruban brun", 1060, 1050), ("boitier", 760, 850), ("inox gros tube", 1254, 902), ("gaine noire", 980, 965)], "couleurs_854.png", .6)

from pbr import *
L = charge_pbr(["CAPOT"], {})
for s in L:
    if not s["alb"]: continue
    uv = s["UV"].mean(1); a = tex(s["alb"], uv)[:, :3]; o = tex(s["orm"], uv); ar = .5 * np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1) / IN ** 2; r = (a[:, 0] > 1.7 * a[:, 1]) & (a[:, 0] > .3)
    if r.sum() > 200: print(s["noeud"], s["mat"], "faces rouges", r.sum(), "aire %.0f in2" % ar[r].sum(), "couleur", tuple((E((lin(a[r]) * ar[r][:, None]).sum(0) / ar[r].sum()) * 255).round().astype(int).tolist()), "rugosite %.2f" % ((o[r, 1] * ar[r]).sum() / ar[r].sum()), "occlusion moyenne %.2f" % ((o[r, 0] * ar[r]).sum() / ar[r].sum()))
    if s["noeud"] == "PORTE_G_MESH":
        for nom, m in (("dedans clair", (a.mean(1) > .18) & (a.mean(1) < .35) & (a[:, 0] >= a[:, 2])), ("dedans sombre", (a.mean(1) > .05) & (a.mean(1) <= .18))):
            if m.sum() > 20: print(s["noeud"], s["mat"], nom, m.sum(), "aire %.0f in2" % ar[m].sum(), tuple((E((lin(a[m]) * ar[m][:, None]).sum(0) / ar[m].sum()) * 255).round().astype(int).tolist()), "rugosite %.2f" % ((o[m, 1] * ar[m]).sum() / ar[m].sum()))
