# -*- coding: utf-8 -*-
"""Pourquoi le tube du noeud gauche est gris : ses texels sont-ils partages avec d'autres faces, ou bien l'occlusion a-t-elle ete cuite sur une face enfouie ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import pickle
S = [s for s in charge_pbr(["MOTEUR"], {}) if s["mat"].endswith("ALENTOUR")]; Z = pickle.load(open(TR + "rattache.pkl", "rb")); NOM = Z["nom"]; print({s["noeud"]: s["mat"] for s in S})
V_ = np.concatenate([s["V"] for s in S]) / IN; U = np.concatenate([s["UV"] for s in S]) % 1.0; q = np.concatenate([[s["noeud"]] * len(s["V"]) for s in S]); orm = S[0]["orm"]; A = image(orm); H, W = A.shape[:2]; print(orm, A.shape)
o = np.array([20.65, 10.60, -3.85 - 65.6]); e = np.array([21.15, 10.45, -3.85 - 70.9]); t = (e - o) / np.linalg.norm(e - o); c = V_.mean(1)
for cote in (1, -1):
    oo, tt = o * [cote, 1, 1], t * [cote, 1, 1]; a = (c - oo) @ tt; r = np.linalg.norm((c - oo) - a[:, None] * tt, axis=1); n = np.cross(V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]); ar = .5 * np.linalg.norm(n, axis=1); rad = (c - oo) - a[:, None] * tt; dehors = np.einsum("ij,ij->i", n, rad) > 0; m = (a > -.05) & (a < 5.4) & (np.abs(r - .59) < .05) & dehors; uv = U[m].mean(1); g = A[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1), 0] / 255.; print("cote", cote, "triangles de la peau du tube", m.sum(), "aire", ar[m].sum().round(2), "occlusion : part de l'aire sous 0,25 : %.2f" % (ar[m][g < .25].sum() / ar[m].sum()), "noeuds", set(q[m]))
    k = np.nonzero(m)[0]; sombre = k[g < .25]
    for w in sombre[np.argsort(-ar[sombre])][:6]:
        p = U[w].mean(0); d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; dd = p - U[:, 0]; de = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; de = np.where(np.abs(de) < 1e-16, 1e-16, de); u = (dd[:, 0] * d2[:, 1] - d2[:, 0] * dd[:, 1]) / de; v = (d1[:, 0] * dd[:, 1] - dd[:, 0] * d1[:, 1]) / de; au = np.nonzero((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6))[0]; ang = np.degrees(np.arctan2(rad[w] @ np.array([cote, 0, 0]), rad[w][1])); print("   face sombre s=%.2f angle %4.0f (0 = haut, 90 = dehors) aire %.2f uv %s ; memes texels :" % (-3.85 - c[w][2], ang, ar[w], np.round(p, 4)), [(q[z], tuple(float(round(h, 1)) for h in (c[z][0], c[z][1], -3.85 - c[z][2]))) for z in au if z != w][:4])
