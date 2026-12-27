# -*- coding: utf-8 -*-
"""Remplace la garniture arriere d'un essai rapide par la version actuelle du code, et dit ou elle s'arrete dans le coin bas.  bl q12.py <fus1.blend> <sortie.blend> [k=v remplacements]"""
import sys, os, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, "avion", "src", "fuselage"), os.path.join(R, "avion", "src")]
bpy.ops.wm.open_mainfile(filepath=A[0]); import pieces_fus_porte_cabine as M
# profondeur de la garniture vue de la cabine : premier x occupe, sur une grille (y, a) du coin
ys = np.arange(-11.0, -18.1, -.5); aa = np.arange(-233.0, -238.7, -.5); X = np.arange(12.0, 24.0, .02); M._CYL[:] = M._logements(); M._BOUR[:] = [M._bourrelet()]
print("y \\ a   " + " ".join("%6.1f" % a for a in aa))
for y in ys:
    L = []
    for a in aa:
        P = np.stack([X, np.full(len(X), y), np.full(len(X), a)], 1); f = M.champ_bosse(P); i = np.nonzero(f < 0)[0]; L.append("%6.2f" % X[i[0]] if len(i) else "   -  ")
    print("%6.1f  " % y + " ".join(L))
for y in (-11.0, -12.0, -13.0, -14.0, -15.0): s = M.lieu(y, "ar"); q = M.pts(s, float(M._sur(M.E_MUR, s)), float(M._sur(M.D_MUR, s)))[0]; print("mur du chant y", y, "point", np.round(q, 2), "e_levre", round(float(M.e_levre(y)), 2))
v = bpy.data.objects["PC_GARNI_BOSSE"]; at = {k: v[k] for k in v.keys()}; col = v.users_collection; q = M.garniture_basse(); n = q[1]
for k, x in at.items():
    try: n[k] = x
    except Exception: pass
v.name = "VIEUX"; bpy.data.objects.remove(v); n.name = "PC_GARNI_BOSSE"; w = bpy.data.objects["PC_GARNI_BAS"]; bpy.data.objects.remove(q[0]) ; bpy.ops.wm.save_as_mainfile(filepath=A[1]); print("ecrit")
