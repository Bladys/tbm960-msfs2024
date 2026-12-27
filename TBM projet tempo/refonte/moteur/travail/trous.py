# -*- coding: utf-8 -*-
"""Voit-on le jour a travers le compartiment ? Une seule porte ouverte, tous les modules exterieurs ; le vide sort en magenta. Taches fermees de vide (qui ne touchent pas le bord de l'image) comptees."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
from scipy import ndimage as N
L = []
for c in (1, -1):
    S = ensemble(3.33 if c > 0 else 0, 0 if c > 0 else 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); tri = np.concatenate([s["V"] for s in S]); qui = np.concatenate([[s["noeud"]] * len(s["V"]) for s in S])
    for az, el, d, v in ((0, 10, 46, V(c * 9, 0, 50)), (35, 32, 44, V(c * 9, -3, 46)), (-35, 32, 44, V(c * 9, -3, 58)), (0, 55, 42, V(c * 8, -4, 50))):
        x, e = np.radians(az), np.radians(el); o = v + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN; X = scene.lance(tri, regarde(o, v, .60), 900, 675, "t%d" % len(L)); t = X[..., 0].astype(int); n_ = X[..., 2:5] if X.shape[-1] > 4 else None
        im = np.zeros(t.shape + (3,)); nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; w = (o - v) / np.linalg.norm(o - v); g = .35 + .55 * np.abs(nn @ w); im[t >= 0] = np.repeat((g[t[t >= 0]] * 200)[:, None], 3, 1); im[t < 0] = (255, 0, 255)
        lab, k = N.label(t < 0); bord = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); q = [(int((lab == i).sum()), tuple(int(z) for z in np.round(N.center_of_mass(lab == i))[::-1])) for i in range(1, k + 1) if i not in bord]; print(c, az, el, "taches fermees :", sorted(q, reverse=True)[:8], flush=True); L.append(Image.fromarray(im.astype("uint8")))
W = Image.new("RGB", (4 * 606, 2 * 456), (255, 255, 255))
for i, q in enumerate(L): W.paste(q.resize((600, 450), Image.LANCZOS), ((i % 4) * 606, (i // 4) * 456))
W.save(TR + "trous.png")
