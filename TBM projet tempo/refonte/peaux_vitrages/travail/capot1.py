# -*- coding: utf-8 -*-
"""capot1.py : bord arriere de la peau du capot (modele du projet) contre S : ecart radial et angle entre normales, selon theta."""
import sys, os, numpy as np
sys.dont_write_bytecode = True
SF, T_, OUT = sys.argv[1:4]; sys.path[:0] = [SF, os.path.dirname(SF), T_ + "/avion/src"]
import surface_fuselage as S
from gltf_np import Modele
M = Modele(T_ + "/refonte/avion/projet/model/TBM960_CAPOT_LOD0.gltf"); PO = 1 / .0254; V, N, NM = [], [], []
for n, (i, k), ma, X, I in M.morceaux(None):
    nm = ma.get("name", ""); p = M.j["meshes"][M.N[i]["mesh"]]["primitives"][k]; at = p["attributes"]
    if nm != "TBM960_CAPOT": continue
    WM = M.mondes(None)[i]; no = M.lit(at["NORMAL"]).astype(float) @ np.linalg.inv(WM[:3, :3]); no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-20; V.append(X * PO); N.append(no); NM += [n] * len(X)
V, N, NM = np.concatenate(V), np.concatenate(N), np.array(NM); print("sommets capot", len(V), "noeuds", sorted(set(NM))[:20], "z min", V[:, 2].min())
th = np.arctan2(np.abs(V[:, 0]), V[:, 1] - S.YC(V[:, 2])); r = np.hypot(V[:, 0], V[:, 1] - S.YC(V[:, 2])); R = S.rayon(th, V[:, 2]); ns = S.normale(np.where(V[:, 0] < 0, -th, th), V[:, 2]); c = (N * ns).sum(1); g = (V[:, 2] < -69) & (np.abs(r - R) < .12) & (c > .9); print("sommets de peau pres du joint", g.sum(), "a de %.2f a %.2f" % (V[g, 2].min(), V[g, 2].max()))
np.savez(OUT, V=V[g], N=N[g], th=th[g], d=(r - R)[g], ang=np.degrees(np.arccos(np.clip(c[g], -1, 1))), nom=NM[g])
b = g & (V[:, 2] < -72.6); o = np.argsort(th[b]); tt = np.degrees(th[b])[o]; dd = ((r - R)[b] * 25.4)[o]; aa = np.degrees(np.arccos(np.clip(c[b], -1, 1)))[o]; dn = N[b][o] - ns[b][o]; az = np.degrees(dn[:, 2]); az2 = V[b][o][:, 2]
for t0 in range(0, 180, 10):
    q = (tt >= t0) & (tt < t0 + 10)
    if q.any(): print("theta %3d : %3d sommets, ecart radial %.2f a %.2f mm, angle normales median %.2f max %.2f deg, pente le long de a (nz) %.2f a %.2f deg, a %.2f" % (t0, q.sum(), dd[q].min(), dd[q].max(), np.median(aa[q]), aa[q].max(), az[q].min(), az[q].max(), np.median(az2[q])))
