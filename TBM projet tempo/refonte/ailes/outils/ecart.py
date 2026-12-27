# -*- coding: utf-8 -*-
"""Ecart entre les faces des peaux et la surface exacte, et triangles en aiguille de la face visible (chants et biseaux exclus). bl ecart.py -- <mod_peau.blend> ; hauteur positive : la face passe AU-DESSUS de la surface, une bande s'y enfoncerait"""
import bpy, os, sys
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun")); import chemin
import numpy as np, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
W = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
L_ = []
for nom, j in (("AILE_EXTRADOS", G.X_JOINT_PEAU), ("AILE_INTRADOS", 109.0)):
    o = bpy.data.objects[nom]; me = o.data; me.calc_loop_triangles(); V = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / .0254; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; n = len(me.loop_triangles); T, L = np.zeros(3 * n, int), np.zeros(3 * n, int); me.loop_triangles.foreach_get("vertices", T); me.loop_triangles.foreach_get("loops", L); T, L = T.reshape(-1, 3), L.reshape(-1, 3); U = np.zeros(2 * len(me.loops)); me.uv_layers["UVMap"].data.foreach_get("uv", U); U = U.reshape(-1, 2)
    u = U[L]; g = (u[:, :, 0].max(1) < 0); u = u[g].copy(); X = V[T[g]]; k = u[:, :, 0].mean(1) < -j - 200; u[k, :, 0] += 400; P = np.einsum("wk,tkc->twc", W, u).reshape(-1, 2); Q = np.einsum("wk,tkc->twc", W, X).reshape(-1, 3); e = (((Q - G.PEAU.point(P)) * G.PEAU.normale(P)).sum(1) * 25.4).reshape(-1, 7); hi, lo = e.max(1), e.min(1); xc = -u[:, :, 0].mean(1); ac = X[:, :, 2].mean(1)
    a = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); a2 = np.linalg.norm(a, axis=1); l = np.linalg.norm(X - np.roll(X, 1, 1), axis=2).max(1); h = a2 / l
    print(nom, len(X), "triangles de face ; ecart mm : au-dessus max %.3f, dessous max %.3f ; au-dela de .08 : %d ; aiguilles (hauteur < 4 mm ou allongement > 25) %d" % (hi.max(), -lo.min(), (np.maximum(hi, -lo) > .08).sum(), ((h * 25.4 < 4) | (l / h > 25)).sum()))
    f = (h * 25.4 < 4) | (l / h > 25); q = np.nonzero(f)[0][np.argsort(h[f])]; print("   aiguilles :", " ".join("(%.0f,%.0f:%.1fx%.0f)" % (xc[i], ac[i], h[i] * 25.4, l[i] * 25.4) for i in q[:26]))
    for b0, b1 in ((29, 40), (40, 55), (55, 70), (70, 85), (85, 100), (100, 125), (125, 200), (200, 231), (231, 242)):
        m = (xc >= b0) & (xc < b1)
        if m.any(): i = np.nonzero(m)[0][np.argmax(np.maximum(hi, -lo)[m])]; print("   x %3d-%3d : %4d tri, au-dessus %.3f, dessous %.3f ; pire vers (%.1f, %.1f) ; plus fin %.1f mm" % (b0, b1, m.sum(), hi[m].max(), -lo[m].min(), xc[i], ac[i], h[m].min() * 25.4))
