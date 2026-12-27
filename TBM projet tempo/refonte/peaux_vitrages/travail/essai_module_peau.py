# -*- coding: utf-8 -*-
"""bl essai_module_peau.py <sortie.blend> [neuf] : construit tout le module peau (neuf : version a l'essai de travail/neuf), mesure la maille et les bandes."""
import sys, os, time, importlib
A = sys.argv[sys.argv.index("--") + 1:]; ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(ICI)); SF = os.path.join(R, "avion", "src", "fuselage"); sys.path[:0] = ([os.path.join(ICI, "neuf")] if "neuf" in A else []) + [SF, os.path.dirname(SF)]; sys.dont_write_bytecode = True
import bpy, numpy as np
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t0 = time.time(); nom = next((a[4:] for a in A if a.startswith("mod=")), "peau"); M = importlib.import_module("pieces_fus_" + nom); print("module", M.__file__); from geo import objet
L = M.pieces(); tot = 0
for d in L:
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=35.0); o.name = d["nom"]; o["atlas"] = d.get("atlas", "D"); o["os"] = d["os_"]; o["niv"] = int(d.get("niv", 0))
    if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tot += n; V = np.array([v.co for v in me.vertices]) / .0254; tr = np.array([t.vertices for t in me.loop_triangles]); e = [V[tr[:, (i + 1) % 3]] - V[tr[:, i]] for i in range(3)]; l = [np.maximum(np.linalg.norm(x, axis=1), 1e-9) for x in e]; an = np.degrees(np.min([np.arccos(np.clip(-(e[i] * e[i - 1]).sum(1) / (l[i] * l[i - 1]), -1, 1)) for i in range(3)], axis=0)); uv = me.uv_layers[0].data; f = np.array([uv[t.loops[0]].uv[0] for t in me.loop_triangles]) < 1000
    print("%-22s %s niv %s %6d triangles (dehors %d) angle mini %.1f p5 %.1f aiguilles %d" % (o.name, o["atlas"], d.get("niv"), n, f.sum(), an[f].min() if f.any() else 0, np.percentile(an[f], 5) if f.any() else 0, (an[f] < 8).sum()), flush=True)
    if d.get("atlas") in "AFB" and o.name.startswith("PEAU_"):
        for t in np.nonzero(f & (an < 8))[0][:4]: print("     aiguille", np.round(V[tr[t]].mean(0), 2)[[0, 2, 1]] * (1, 1, -1))
print("total", tot, "%.1f s" % (time.time() - t0)); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[0])
