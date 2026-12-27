# -*- coding: utf-8 -*-
"""bl essai_peau.py <sortie.blend> [AV_G,AV_D,...] : construit les panneaux avec maille_peau et mesure la maille."""
import sys, os, time, importlib
A = sys.argv[sys.argv.index("--") + 1:]; R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SF = os.path.join(R, "avion", "src", "fuselage"); sys.path[:0] = [SF, os.path.dirname(SF)]; sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
import cotes_fuselage as F, surface_fuselage as S, surface_lisse as SL, tolerie as T, maille_peau as MP, pieces_fus_peau as PP
quoi = A[1].split(",") if len(A) > 1 else ["%s_%s" % (t, c) for t in ("AV", "MI", "AR") for c in "GDV"]; t0 = time.time(); g = MP.grille(); print("grille %s, cellules coupees %d, %.1f s" % (g["TH"].shape, g["SP"].sum(), time.time() - t0)); tot = 0
for q in quoi:
    t1 = time.time(); tr, c = q.split("_"); o = PP.panneau_peau2("PEAU_" + q, tr, c) if hasattr(PP, "panneau_peau2") else None
    if o is None: import peau_essai as PE; o = PE.panneau_peau("PEAU_" + q, tr, c)
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tot += n; V = np.array([v.co for v in me.vertices]) / .0254; tr_ = np.array([t.vertices for t in me.loop_triangles]); e = [V[tr_[:, (i + 1) % 3]] - V[tr_[:, i]] for i in range(3)]; l = [np.linalg.norm(x, axis=1) for x in e]; an = np.degrees(np.min([np.arccos(np.clip(-(e[i] * e[i - 1]).sum(1) / (l[i] * l[i - 1]), -1, 1)) for i in range(3)], axis=0)); mi = np.array([t.material_index for t in me.loop_triangles]); face = np.array([len(me.polygons[t.polygon_index].vertices) for t in me.loop_triangles]); uv = me.uv_layers[0].data; u0 = np.array([uv[t.loops[0]].uv[0] for t in me.loop_triangles]); f = u0 < 1000
    qd = sum(1 for p in me.polygons if len(p.vertices) == 4 and uv[p.loop_start].uv[0] < 1000); print("%-6s %6d triangles (face %d dont %d quadrangles, chants et dos %d) ; angle mini face %.1f, p1 %.1f, p5 %.1f ; aiguilles < 8 deg : %d ; %.1f s" % (q, n, f.sum(), qd, (~f).sum(), an[f].min(), np.percentile(an[f], 1), np.percentile(an[f], 5), (an[f] < 8).sum(), time.time() - t1), flush=True)
    b = [t for t in np.nonzero(f & (an < 8))[0][:6]]
    for t in b: print("     aiguille", np.round(V[tr_[t]].mean(0) * (1, 1, 1), 2)[[0, 2, 1]] * (1, 1, -1))
print("total", tot, "%.1f s" % (time.time() - t0)); bpy.ops.wm.save_as_mainfile(filepath=A[0])
