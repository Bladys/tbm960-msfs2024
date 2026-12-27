# -*- coding: utf-8 -*-
"""sens des faces des joints de porte (coques ouvertes) : part de l'aire tournee vers l'exterieur du contour / vers l'exterieur de la peau"""
import sys, importlib.util, numpy as np
W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, file_attente, bpy, cotes_aile as G, tolerie as T
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
for n, quoi in (("PORTE_JAMBE_JOINT", "porte_jambe"), ("PORTE_BASSE_JOINT", "porte_basse")):
    o = bpy.data.objects[n]; me = o.data; I = np.linalg.inv(np.asarray(G.de_ferme(quoi), float)); c = np.array([tuple(o.matrix_world @ p.center) for p in me.polygons]) / .0254; m3 = np.array(o.matrix_world)[:3, :3]; nn = np.array([p.normal for p in me.polygons]) @ m3.T; ar = np.array([p.area for p in me.polygons])
    H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1); NH = np.stack([nn[:, 0], nn[:, 2], -nn[:, 1]], 1); H = H @ I[:3, :3].T + I[:3, 3]; NH = NH @ I[:3, :3].T; m = H[:, [0, 2]].mean(0); w = H[:, [0, 2]] - m; w /= np.linalg.norm(w, axis=1, keepdims=True); ro = (NH[:, [0, 2]] * w).sum(1); bande = np.abs(H[:, 0] - 50.45) < .25 if quoi == "porte_basse" else np.zeros(len(H), bool)
    print(n, "faces", len(H), "| filet : aire tournee dehors %.3f, dedans %.3f" % (ar[~bande & (ro > 0)].sum(), ar[~bande & (ro < 0)].sum()), "| bande : vers le bas", int((NH[bande, 1] < 0).sum()), "vers le haut", int((NH[bande, 1] > 0).sum()))
