# -*- coding: utf-8 -*-
# plusieurs vues dans un seul lancement ; grille des pieces touchees enregistree a cote de chaque image
import sys, os, json, time
sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; D = W + "/avion/revue3/travail_dehors"
A0 = sys.argv[sys.argv.index("--") + 1:]; LISTE = json.load(open(D + "/" + A0[0], encoding="utf8")); LIV = A0[1] if len(A0) > 1 else ""
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [W + "/avion/revue3/projet", D, "-", "1600", "40"] + (["livree=" + LIV] if LIV else [])
src = open(W + "/avion/src/rendre_avion.py", encoding="utf8").read(); src = src[:src.index("OUVERT = dict(")]
G = dict(__name__="__main__"); exec(compile(src, "rendre_avion", "exec"), G)
import numpy as np, math, bpy
from mathutils import Vector
SC, cam, VB, IN = G["SC"], G["cam"], G["VB"], G["IN"]; G["CHOIX"] = None
for v in LISTE:
    t = time.time(); L = int(v.pop("l", 1600)); G["LARGEUR"] = L; r = v.get("ratio", .7); nom = v.pop("nom"); c = v.pop("centre"); d = v.pop("dir"); lg = v.pop("large"); et = v.pop("etat", {}); rendu = v.pop("rendu", 1); v.setdefault("ratio", .7)
    G["vue"](nom, c, d, lg, **v, **et)
    dg = bpy.context.evaluated_depsgraph_get(); pas = 8; H = int(L * v["ratio"]); f = v.get("focale", 70); noms = {}; ident = []; pos = []
    o0 = cam.matrix_world.translation.copy(); R = cam.matrix_world.to_3x3()
    for py in range(pas // 2, H, pas):
        for px in range(pas // 2, L, pas):
            q = (R @ Vector(((px + .5) / L - .5, (.5 * H - py - .5) / L, -f / 36))).normalized(); ok, p, no, i, ob, mw = SC.ray_cast(dg, o0, q)
            if ok: h = VB.transposed() @ p / IN; ident.append(noms.setdefault(ob.name, len(noms))); pos.append((h.x, h.y, h.z))
            else: ident.append(-1); pos.append((0, 0, 0))
    np.savez_compressed(D + "/" + nom + ".npz", ident=np.array(ident, np.int16).reshape(-1, len(range(pas // 2, L, pas))), pos=np.array(pos, np.float32).reshape(-1, len(range(pas // 2, L, pas)), 3), noms=np.array(list(noms), dtype=object), pas=pas)
    print("VUE", nom, "%.0f s" % (time.time() - t), flush=True)
