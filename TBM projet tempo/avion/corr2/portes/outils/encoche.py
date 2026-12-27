# -*- coding: utf-8 -*-
"""triangles de la garniture claire et de l'encadrement pres de l'encoche : sommets, champ de la garniture"""
import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; SRC, MODS = A[:2]; sys.path.insert(0, SRC)
import bpy, numpy as np
import pieces_fus_porte_pilote as PPm
IN = .0254; VB = np.array([[1, 0, 0], [0, 0, -1.0], [0, 1, 0]]); np.set_printoptions(precision=3, suppress=True, linewidth=200)
def lit(mod, nom):
    with bpy.data.libraries.load(os.path.join(MODS, "mod_%s.blend" % mod), link=False) as (s, d): d.objects = [nom]
    me = d.objects[0].data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", F); return (V.reshape(-1, 3) / IN) @ VB, F.reshape(-1, 3)
PPm.trous_(); C0 = np.array([20.0, 25.0, -135.2])
V, F = lit("porte_pilote", "PP_GARNITURE_HAUT"); T_ = V[F]; c = T_.mean(1); r = PPm.REL(V)
near = np.nonzero((np.linalg.norm(T_ - C0, axis=2).min(1) < .9))[0]
print("sommets proches : no, (x, y, a), f_haut, paroi q, d, d-dl, w")
k = np.unique(F[near]); q = PPm.paroi(r); f = PPm.f_haut(V)
for i in k: print(i, V[i], "f %.3f q %.3f d %.3f d-dl %.3f w %.3f" % (f[i], q[i], r[2, i], r[2, i] - r[12, i], r[4, i]))
N = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); a = np.linalg.norm(N, axis=1); N /= a[:, None]
for t in near: print("tri", t, F[t], "aire %.3f" % (a[t] / 2), "n", N[t], "f au centre %.3f" % PPm.f_haut(c[t][None])[0], "milieux", PPm.f_haut((T_[t] + np.roll(T_[t], 1, 0)) / 2))
V2, F2 = lit("vitrage", "VITRE_PILOTE_CADRE_INT"); k = np.nonzero(np.linalg.norm(V2 - C0, axis=1) < 1.3)[0]; r2 = PPm.REL(V2[k]); f2 = PPm.f_haut(V2[k])
print("encadrement :")
for i, j in enumerate(k): print(j, V2[j], "f_haut %.3f d %.3f d-dl %.3f w %.3f" % (f2[i], r2[2, i], r2[2, i] - r2[12, i], r2[4, i]))
