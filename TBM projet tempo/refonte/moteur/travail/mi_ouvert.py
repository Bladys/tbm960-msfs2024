# -*- coding: utf-8 -*-
"""Portes a mi-course : y a-t-il des faces vues de dos ou des trous (parties effacees parce qu'on ne les voit ni porte ouverte ni porte fermee) ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
FX = [s for s in charge(["MOTEUR", "FUSELAGE"], {}) if not s["noeud"].startswith(("MOTEUR_PUITS", "IMMAT"))]
R_ = []
for t in (.7, 1.2, 1.7, 2.2, 2.8):
    S = FX + [s for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_G": t, "CAPOT_PORTE_D": t})) if not s["noeud"].startswith("IMMAT")]; deux = np.array([s["deux"] for s in S]); tri = np.concatenate([s["V"] for s in S]); pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    for nom, o in (("gauche, bas", (75, -25, -40)), ("gauche, haut", (70, 45, -30)), ("droite, bas", (-75, -25, -40))):
        o = np.array(o, float) * IN; v = np.array([np.sign(o[0]) * 14 * IN, 6 * IN, -52 * IN]); im, Q, X = rend(S, regarde(o, v, 30 * IN / np.linalg.norm(o - v)), 640, 420, None); T_ = X[..., 0].astype(int); ok = T_ >= 0; d = np.zeros(T_.shape, bool); a = np.linalg.norm(o); pt = tri[T_[ok]].mean(1); q = ((N[T_[ok]] * (pt - o)).sum(1) > 0) & ~deux[pc[T_[ok]]]; d[ok] = q
        c = {}
        for k in Q[d]: c[S[k]["noeud"]] = c.get(S[k]["noeud"], 0) + 1
        print("t %.1f %-12s faces vues de dos : %4d px %s" % (t, nom, d.sum(), sorted(c.items(), key=lambda e: -e[1])[:4]), flush=True); R_.append(legende(im, "%.1f s, %s" % (t, nom)))
P = Image.new("RGB", (640 * 3 + 12, (R_[0].height + 6) * 5), (255, 255, 255))
for i, r in enumerate(R_): P.paste(r, ((i % 3) * 646, (i // 3) * (r.height + 6)))
P.save(TR + "mi_ouvert.png"); print(P.size)
