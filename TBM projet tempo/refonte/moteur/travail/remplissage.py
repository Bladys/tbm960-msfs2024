# -*- coding: utf-8 -*-
"""Remplissage des planches 4K : part de la planche occupee, part occupee par des faces jamais vues portes ouvertes (60 vues), densite des faces vues, densite possible a planche egale."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
Q = np.load(TR + "vus_tout.npz"); R = 4096; rng = np.random.default_rng(1); S0 = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); deb = Q["deb"]; vu = {}
for i, s in enumerate(S0): vu.setdefault((s["module"], s["noeud"], s["mat"]), []).append(Q["nv"][deb[i]:deb[i + 1]])
L = [s for s in charge_pbr(["MOTEUR", "CAPOT"], {}) if (s["module"], s["noeud"], s["mat"]) in vu]
for mat in ("TBM960_ALENTOUR", "TBM960_MOTEUR", "TBM960_CAPOT", "TBM960_CAPOT_INT"):
    G = [s for s in L if s["mat"] == mat]
    if not G: continue
    V_ = np.concatenate([s["V"] for s in G]) * 1000; U = np.concatenate([s["UV"] for s in G]); nv = np.concatenate([vu[(s["module"], s["noeud"], s["mat"])].pop(0) for s in G]); r = image(G[0]["alb"]).shape[0]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = .5 * np.abs(d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]); ar = .5 * np.linalg.norm(np.cross(V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]), axis=1); vis = nv > 0; M = np.zeros((2, R // 2 * (R // 2)), bool); h = R // 2
    for z, m in enumerate((vis, ~vis)):
        j = np.nonzero(m)[0]; n = np.clip(np.ceil(au[j] * h * h * 4), 1, 60000).astype(int); k = np.repeat(j, n); u, v = rng.random(len(k)), rng.random(len(k)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; uv = (U[:, 0][k] + u[:, None] * d1[k] + v[:, None] * d2[k]) % 1.0; M[z][np.minimum((uv[:, 1] * h).astype(np.int64), h - 1) * h + np.minimum((uv[:, 0] * h).astype(np.int64), h - 1)] = True
    de = lambda m: np.sqrt((au[m] * r * r).sum() / ar[m].sum()); print("%-18s %d px : planche remplie %.0f %%, dont faces vues %.0f %%, faces jamais vues seulement %.0f %% ; aire vue %.2f m2, jamais vue %.2f m2 ; densite vue %.2f px/mm, jamais vue %.2f ; a planche egale, 75 %% remplie et faces cachees au quart de densite : %.2f px/mm" % (mat, r, 100 * (M[0] | M[1]).mean(), 100 * M[0].mean(), 100 * (M[1] & ~M[0]).mean(), ar[vis].sum() / 1e6, ar[~vis].sum() / 1e6, de(vis), de(~vis), np.sqrt(.75 * r * r / (ar[vis].sum() + ar[~vis].sum() / 16))))
