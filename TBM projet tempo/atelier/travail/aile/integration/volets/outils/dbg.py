# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P, pieces_aile_volet as VO
np.set_printoptions(suppress=True, precision=2, linewidth=200)
for k in ("E", "C"):
    p = P.carenage(k, "mobile"); M = np.linalg.inv(P.MR[k]); m = p.m if hasattr(p, "m") else p.fin; f = p.f; z = [i for i, x in enumerate(m) if x == "cadmium_jaune"]; print(k, "faces", len(f), "coupelles", len(z), [a for a in dir(p) if not a.startswith("_")][:20])
    v = np.asarray(p.v)
    if z: q = np.array([v[list(f[i])].mean(0) for i in z]); q = (q @ M[:3, :3].T + M[:3, 3]) / P.K; print(q[:3], q[-3:])
    h = [i for i, x in enumerate(m) if x == "vis_peinte"]; q = np.array([v[list(f[i])].mean(0) for i in h]); q = (q @ M[:3, :3].T + M[:3, 3]) / P.K; print("tetes", len(h), q[:2], q[-2:])
for p in ((32.27, -23.72, -197.18), (33.97, -34.77, -202.35)): print("plaque I", p, G.RAIL_I.sht(np.array([p])))
from mouvement import etat
M = np.linalg.inv(np.asarray(etat(volet=1.0)["VOLET"])); q = M @ np.array([33.97, -34.77, -202.35, 1]); print("au repos", q[:3], G.RAIL_I.sht(q[None, :3]), "bf", VO.SU.s_bf(VO.VI + 1.8), VO._trace_i(3.1)[0])
