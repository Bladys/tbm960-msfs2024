# -*- coding: utf-8 -*-
"""coin_plan.py : dans le plan de la structure (face avant), traces des nappes de coque et des colonnes voisines autour des coins hauts, avec mon contour coupe (COIN)."""
import sys, json, numpy as np; sys.argv = ["x"]; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import essai as ES, construit as CN, ecrans as EC
from PIL import Image, ImageDraw
Mi = np.linalg.inv(CN.E.M()); D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"; z = np.load(D + "coque/travail/nappes.npz"); I = json.loads(z["info"].tobytes().decode()); x = np.load(D + "coque/travail/voisins.npz", allow_pickle=True); S = []
def tr(V, T, nom):
    L = V @ Mi[:3, :3].T + Mi[:3, 3]; t = L[T]; g = (t[:, :, 1].max(1) > 85) & (t[:, :, 1].min(1) < 175) & (np.abs(t[:, :, 0]).max(1) > 430); t = t[g]; h = t[:, :, 2] - EC.z_struct(t[:, :, 0])
    for a, k in zip(t, h):
        p = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (k[i] < 0) != (k[j] < 0): r = k[i] / (k[i] - k[j]); p.append(a[i] + r * (a[j] - a[i]))
        if len(p) == 2: S.append((nom, p[0][:2], p[1][:2]))
for k, n in enumerate(I):
    if "%d_b_v" % k in z.files and n["noeud"].startswith(("COQ_CASQ", "COQ_PAROI", "COQ_CAPOT")): Q = z["%d_b_q" % k]; tr(z["%d_b_v" % k].astype(float), np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), n["noeud"])
tr(x["planche_cotes|v"].astype(float), x["planche_cotes|t"], "cotes")
e = 14; W = Image.new("RGB", (1500, 700), (250, 250, 250)); d = ImageDraw.Draw(W); C = {"COQ_CASQUETTE": (160, 90, 20), "COQ_PAROI_G": (200, 60, 60), "COQ_PAROI_D": (200, 60, 60), "COQ_CAPOT_MONTANT": (120, 120, 0), "cotes": (30, 90, 200)}
for s, ox in ((-1, 30), (1, 780)):
    P = lambda q: (ox + (s * q[0] - 455) * e, 660 - (q[1] - 100) * e)
    for n, a, b in S:
        if a[0] * s > 0 and max(P(a)[0], P(b)[0]) < ox + 700 and min(P(a)[0], P(b)[0]) > ox - 10: d.line([*P(a), *P(b)], fill=C[n], width=2)
    K = [(-q[0], q[1]) if s < 0 else q for q in EC.COIN]; d.line([c for q in K for c in P(q)], fill=(0, 0, 0), width=3)
    for u in range(455, 506, 5): d.text((P((s * u, 100))[0], 672), str(u), fill=(90, 90, 90))
for v in range(100, 148, 5): d.text((2, 654 - (v - 100) * e), str(v), fill=(90, 90, 90))
W.save(ES.ICI + "../travail/images/coin_plan.png"); print("COIN", EC.COIN); print({n: sum(1 for s in S if s[0] == n) for n in C})
