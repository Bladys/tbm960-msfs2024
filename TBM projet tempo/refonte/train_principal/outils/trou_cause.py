# -*- coding: utf-8 -*-
"""trou_cause.py <TBM960_AILES.blend> <visibles_aile.npz> : ou sont les faces jugees « jamais vues » des portes du train, et pres du trou mesure par l'examen."""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); z = np.load(A[1])
IN = .0254
for nom in ("PORTE_JAMBE_CAISSON_G", "PORTE_JAMBE_DOUBLEUR_G", "PORTE_JAMBE_PANNEAU_G", "PORTE_BASSE_CAISSON_G", "PORTE_BASSE_PANNEAU_G"):
    o = bpy.data.objects[nom]; me = o.data; n = len(me.polygons); v = z[nom] if nom in z.files else None
    C = np.empty(n * 3); me.polygons.foreach_get("center", C); C = C.reshape(-1, 3); N = np.empty(n * 3); me.polygons.foreach_get("normal", N); N = N.reshape(-1, 3); a = np.empty(n); me.polygons.foreach_get("area", a)
    H = np.stack([C[:, 0], C[:, 2], -C[:, 1]], 1) / IN; NH = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); a = a / IN ** 2
    me.calc_loop_triangles(); nt = len(me.loop_triangles)
    if v is None or len(v) != n: print(nom, "pas la meme topologie", None if v is None else len(v), n); continue
    dedans = NH[:, 0] < -.3
    print("%-24s %5d faces %5d triangles ; jamais vues %4d ; dont tournees vers la jambe %4d (%.1f in2)" % (nom, n, nt, (~v).sum(), (~v & dedans).sum(), a[~v & dedans].sum()))
    if "CAISSON_G" in nom or "PANNEAU" in nom:
        for i in np.argsort(-a * (~v & dedans))[:6]:
            if not v[i] and dedans[i]:
                P = np.array([me.vertices[k].co for k in me.polygons[i].vertices]) / IN; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); print("   cachee : aire %.2f in2, centre H (%.2f, %.2f, %.2f), sommets (a, y) %s" % (a[i], *H[i], [(round(p[2], 2), round(p[1], 2)) for p in P]))
