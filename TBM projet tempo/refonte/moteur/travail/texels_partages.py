# -*- coding: utf-8 -*-
"""Part des surfaces du compartiment dont les texels servent aussi a une autre piece (copie gauche/droite, piece repetee) ; et, parmi les surfaces vues presque noires, combien sont dans ce cas."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
Q = np.load(TR + "vus_tout.npz"); R = 2048; rng = np.random.default_rng(1)
import base, scene
S0 = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); deb = Q["deb"]; vu = {}
for i, s in enumerate(S0):
    if s["module"] == "MOTEUR": vu.setdefault((s["noeud"], s["mat"]), []).append(Q["nv"][deb[i]:deb[i + 1]])
L = [s for s in charge_pbr(["MOTEUR"], {}) if (s["noeud"], s["mat"]) in vu]
for mat in ("TBM960_ALENTOUR", "TBM960_MOTEUR"):
    G = [s for s in L if s["mat"] == mat]
    if not G: print(mat, "absent"); continue
    V_ = np.concatenate([s["V"] for s in G]) / IN; U = np.concatenate([s["UV"] for s in G]); nv = np.concatenate([vu[(s["noeud"], s["mat"])].pop(0) for s in G]); assert len(nv) == len(V_); d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = .5 * np.abs(d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]); ar = .5 * np.linalg.norm(np.cross(V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]), axis=1); n = np.clip(np.ceil(au * R * R * 2), 1, 4000).astype(int); k = np.repeat(np.arange(len(V_)), n); u, v = rng.random(len(k)), rng.random(len(k)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; uv = (U[:, 0][k] + u[:, None] * d1[k] + v[:, None] * d2[k]) % 1.0; P = V_[:, 0][k] + u[:, None] * (V_[:, 1] - V_[:, 0])[k] + v[:, None] * (V_[:, 2] - V_[:, 0])[k]
    te = (uv[:, 1] * R).astype(np.int64) * R + (uv[:, 0] * R).astype(np.int64); o = np.argsort(te, kind="stable"); te, P, k2 = te[o], P[o], k[o]; dq = np.nonzero(np.r_[True, te[1:] != te[:-1]])[0]; ec = np.linalg.norm(np.maximum.reduceat(P, dq) - np.minimum.reduceat(P, dq), axis=1); c = np.diff(np.r_[dq, len(te)]); part = np.repeat(ec > 1.5, c); frac = np.bincount(k2, part, len(V_)) / np.bincount(k2, minlength=len(V_)); A = image(G[0]["orm"]); H, W = A.shape[:2]; m = U.mean(1) % 1; oc = A[np.clip((m[:, 1] * H).astype(int), 0, H - 1), np.clip((m[:, 0] * W).astype(int), 0, W - 1), 0] / 255.
    vis = nv > 0; so = vis & (oc < .25); print("%s : %d triangles, surface vue %.0f in2 ; texels partages avec une piece a plus de 1,5 in : %.0f %% de la surface vue ; surface vue presque noire (< 0,25) : %.0f in2, dont texels partages %.0f %%" % (mat, len(V_), ar[vis].sum(), 100 * (ar * frac)[vis].sum() / ar[vis].sum(), ar[so].sum(), 100 * (ar * frac)[so].sum() / max(ar[so].sum(), 1e-9)))
