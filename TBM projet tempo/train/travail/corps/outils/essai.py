# -*- coding: utf-8 -*-
"""Coule seulement une region de la fonderie, vite, pour juger une forme : essai.py -- <sortie.blend> [module=chemin.py] [lo=x,y,z] [hi=x,y,z] [n=triangles] [pas=.05] [vif=0|1]"""
import sys, os, time, importlib.util
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC)
import bpy
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); p = Q.get("module", SRC + "/pieces_train_corps.py")
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sp = importlib.util.spec_from_file_location("corps_essai", p); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
lo, hi = (tuple(float(v) for v in Q.get(k, d).split(",")) for k, d in (("lo", "-6.05,23.2,-3.0"), ("hi", "6.05,29.25,3.95"))); t = time.time()
f0 = C.champ_corps(); bo = C.pave(C.repere([(a + b) / 2 for a, b in zip(lo, hi)], (0, 0, 1), (1, 0, 0)), *[b - a - .02 for a, b in zip(lo, hi)], 0); f = lambda P: C.np.maximum(f0(P), bo(P))
o = C.fondues(C.fonderie(f, lo, hi, "CORPS_FUT", int(Q.get("n", 14000)), pas=float(Q.get("pas", .05)), **({"ronds": C.ronds(), "plat": (C.K.Y_SOMMET, 2.02), "plats": 200} if hasattr(C, "_plats") else {})), **({"f": f} if hasattr(C, "_plats") else {})); o["os"] = "JAMBE"; o["module"] = "corps"
bpy.ops.wm.save_as_mainfile(filepath=A[0]); print("ESSAI", A[0], len(o.data.polygons), "%.0f s" % (time.time() - t), flush=True)
