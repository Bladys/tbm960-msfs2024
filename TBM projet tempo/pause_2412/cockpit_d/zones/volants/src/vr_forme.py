# -*- coding: utf-8 -*-
"""Maille invisible des volants (choc de la main en realite virtuelle) et reperes des mains. Python de l'atelier (scipy). Ecrit travail/vr.npz et sortie/reperes_vr.json"""
import sys, json, os; V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; sys.path.insert(0, V + "src")
import numpy as np
from scipy.spatial import ConvexHull
from cotes import *
g = np.load(V + "travail/grille_bas.npz"); A, pil, nez = (g[k].astype(float) for k in ("A", "pil", "nez"))
# bras et poignees : 8 cotes, 11 rangs, 1,5 mm autour de la vraie forme (le polygone inscrit est regonfle)
B = A[:, :40][:, ::5]; c = A[:, :40].mean(1); d = B - c[:, None]; r = np.linalg.norm(d, axis=-1, keepdims=True); B = c[:, None] + d / r * (r / math.cos(math.pi / 8) + 1.0); L = [0, 2, 4, 7, 11, 14, 17, 20, 24]; B = B[L]; B[0, :, 0] = 0          # le coude interieur ne se replie pas
k_ = np.array([1, 1, 1, 1, .82, .86, 1, 1, 1.])[:, None, None]; m_ = B.mean(1)[:, None]; B = m_ + (B - m_) * k_
# tetes : enveloppe convexe reduite aux points extremes de 40 directions, compensateur compris pour la corne exterieure
def tete(plus):
    P = np.vstack([pil.reshape(-1, 3), nez.reshape(-1, 3)] + ([plus] if plus is not None else [])); k = np.arange(40) + .5; ph, th = np.arccos(1 - 2 * k / 40), np.pi * (1 + 5 ** .5) * k; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; Q = P[np.unique((P @ D.T).argmax(0))]; ce = Q.mean(0); Q = ce + (Q - ce) * 1.03; H = ConvexHull(Q); F = []
    for (a, b, e), n in zip(H.simplices, H.equations[:, :3]): F.append((a, b, e) if np.cross(Q[b] - Q[a], Q[e] - Q[a]) @ n > 0 else (a, e, b))
    return Q, np.array(F)
tc, tn, _ = TRIM; u = unit(np.cross(tn, [1., 0, 0])); w = np.cross(tn, u); an = np.linspace(0, 2 * np.pi, 9)[:-1]; boite = np.array([tc + tn * 31 + 12.5 * (math.cos(t) * u + math.sin(t) * w) for t in an]); morceaux = []
for s, plus in ((1, boite), (-1, None)):
    m, n = B.shape[:2]; F = []
    for i in range(m - 1):
        for j in range(n): a, b, e, f = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; F += [(a, b, e), (a, e, f)]
    F += [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n) for j in range(n)]; F = np.array(F); P = np.vstack([B.reshape(-1, 3), B[-1].mean(0)[None]]); q = P[F]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); dd = q.mean(1) - np.vstack([np.repeat(np.repeat(B.mean(1)[:-1], n, 0), 2, 0), np.repeat(B[-2].mean(0)[None], n, 0)]); F = F if (nn * dd).sum() > 0 else F[:, ::-1]; morceaux.append((P * [s, 1, 1], F if s > 0 else F[:, ::-1])); P, F = tete(plus); morceaux.append((P * [s, 1, 1], F if s > 0 else F[:, ::-1]))
o = np.cumsum([0] + [len(p) for p, _ in morceaux]); P = np.vstack([p for p, _ in morceaux]); F = np.vstack([f + k for (_, f), k in zip(morceaux, o)]); print("maille de choc", len(P), "sommets", len(F), "triangles, boite", P.min(0).round(1), P.max(0).round(1)); np.savez(V + "travail/vr.npz", V=P, F=F)
# reperes des mains : milieu de chaque poignee (rang 17), centre du moyeu sur l'axe de rotation
main = A[17, :40].mean(0); hub = np.array([0, -1.2, 16.]); t = (hub @ AXE); hub = AXE * t; O = {1: np.array([XV, YV, AV]), -1: np.array([-XV, YV, AV])}; N = []; C = []
for k, y, n in ((1, "VOL_001", 1), (-1, "VOL_012", 2)):
    for nom, p in (("Hand_Left", main), ("Hand_Right", main * [-1, 1, 1]), ("Wheel_Center", hub)): N.append(dict(nom="HANDLING_Yoke_%d_%s" % (n, nom), parent=y, H=(O[k] + p / 25.4).round(5).tolist()))
    C.append(dict(nom="HANDLING_Yoke_%d_COLLISION" % n, parent=y, origine_H=O[k].tolist(), matiere="CKP_COLLISION", sommets_mm=(P * [k, 1, 1]).round(3).tolist(), triangles=(F if k > 0 else F[:, ::-1]).tolist()))
f = V + "sortie/reperes_vr.json"; json.dump(dict(repere="H (pouces, x vers la gauche, y haut, a vers le nez) ; sommets en mm autour de origine_H, axes de H", noeuds=N, collisions=C, aircraft_cfg={"VR": {"yoke_collision_mesh": "HANDLING_Yoke_1_COLLISION"}}), open(f + ".neuf", "w", encoding="utf-8"), ensure_ascii=False, indent=0); os.replace(f + ".neuf", f); print(json.dumps(N))
