# -*- coding: utf-8 -*-
"""Cale une camera sur l'image d'origine (Livree_reference, vue reduite a 1400 x 707) : 7 inconnues (position, visee, roulis, focale), moindres carres robustes sur des points reperes a l'oeil."""
import numpy as np, json, avion as A
W, H = 1400, 707
PTS = [((78, 398), (0, 0, 26)), ((724, 214), (0, 103.5, -373)), ((757, 216), (0, 103.9, -398)), ((284, 557), (0, -51, -46.5)), ((651, 529), (75, -56.2, -161)), ((374, 494), (-75, -56.2, -161)), ((1138, 348), (252.4, 23.4, -184)), ((870, 333), (98, 33, -388)), ((311, 380), (25.4, 1.2, -38)), ((420, 377), (25.6, 1.2, -88)), ((679, 317), (1.8, 42.2, -322)), ((719, 317), (1.2, 42.2, -347)), ((1080, 406), (246, 4.5, -142))]
U = np.array([p[0] for p in PTS], float); X = np.array([p[1] for p in PTS], float)


def proj(q, X):
    o, yaw, pit, rol, f = q[:3] * 100, q[3], q[4], q[5], np.exp(q[6]); a = np.array([np.sin(yaw) * np.cos(pit), np.sin(pit), np.cos(yaw) * np.cos(pit)]); r = np.cross(a, [0, 1, 0]); r /= np.linalg.norm(r); h = np.cross(r, a); r2, h2 = r * np.cos(rol) + h * np.sin(rol), h * np.cos(rol) - r * np.sin(rol); d = X - o; z = d @ a; return np.c_[W / 2 + f * W * (d @ r2) / z, H / 2 - f * W * (d @ h2) / z], (o, a, h2, f)


def cale(q, n=300):
    w = np.ones(len(U)); lam = 1e-2; e = (proj(q, X)[0] - U).ravel()
    for k in range(n):
        J = np.zeros((len(e), 7))
        for j in range(7): d = np.zeros(7); d[j] = 1e-5; J[:, j] = ((proj(q + d, X)[0] - U).ravel() - e) / 1e-5
        r = np.hypot(*e.reshape(-1, 2).T); w = 1 / np.maximum(r, 6); ww = np.repeat(w, 2); A_ = J.T @ (J * ww[:, None]); g = J.T @ (e * ww); s = np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), -g); e2 = (proj(q + s, X)[0] - U).ravel()
        if (np.hypot(*e2.reshape(-1, 2).T)).sum() < r.sum(): q, e, lam = q + s, e2, lam * .5
        else: lam *= 3
        if lam > 1e9: break
    return q, np.hypot(*e.reshape(-1, 2).T)


best = None
for ox, oz, y in ((3, 3, -2.0), (4, 2, -1.9), (2.5, 3.5, -2.1), (5, 3, -2.0)):
    q0 = np.array([ox, .1, oz, y, 0., 0., np.log(.9)]); q, r = cale(q0)
    if best is None or r.sum() < best[1].sum(): best = (q, r)
q, r = best; _, (o, a, h, f) = proj(q, X); print("ecarts en pixels :", r.round(1), "mediane %.1f" % np.median(r)); print("oeil", o.round(1), "axe", a.round(4), "haut", h.round(4), "focale / largeur %.3f" % f, "distance au nez %.0f po" % np.linalg.norm(o - [0, 0, 26]))
json.dump({"oeil": o.tolist(), "vise": (o + a * 300).tolist(), "haut": h.tolist(), "champ": H / 2 / (f * W)}, open(A.TRAVAIL + "/cam_3q.json", "w"))
