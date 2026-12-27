# -*- coding: utf-8 -*-
"""coupe_coque.py : ou la garniture de paroi (coque) et la casquette (planche_centre) coupent le plan de ma tole de fond : x de la garniture a chaque hauteur. Lecture seule."""
import sys, time
Z_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes"
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.path.insert(0, Z_ + "/src"); sys.dont_write_bytecode = True
import atelier as A
if "TBM960_ECRAN_HOR" not in A.ECRANS: A.ECRANS += ("TBM960_ECRAN_HOR",); A.COMMUNES += ("TBM960_ECRAN_HOR",)
import numpy as np, assemble as S
from assemble import *
vide(); Z, d = reunit(["planche_centre", "coque", "console"]); C = R.PLANS["colonne"]
for z in Z:
    for o in Z[z]:
        me = o.data; me.calc_loop_triangles(); v = R.blender_vers_h(np.array([o.matrix_world @ x.co for x in me.vertices])); q = C.uv(v); n = q[:, 2] + 1.5; T = np.array([t.vertices[:] for t in me.loop_triangles]); s = n[T]; k = (s.min(1) < 0) & (s.max(1) > 0)
        if not k.any(): continue
        P = []
        for t in T[k]:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                i, j = t[a], t[b]
                if n[i] * n[j] < 0: r = n[i] / (n[i] - n[j]); P.append(q[i] + r * (q[j] - q[i]))
        P = np.array(P); P = P[(P[:, 1] > -300) & (P[:, 1] < 160)]
        if len(P) < 2: continue
        g = P[np.argsort(P[:, 1])]; print("==", z, o.name, "u %.1f a %.1f" % (P[:, 0].min(), P[:, 0].max()), "y %.2f a %.2f" % (13.52 + P[:, 1].min() / 25.547, 13.52 + P[:, 1].max() / 25.547))
        L = g[np.abs(g[:, 0]) > 470]
        for y in np.arange(2.0, 18.6, .5):
            w = L[np.abs(L[:, 1] - (y - 13.52) * 25.547) < 6.4]
            if len(w): a, b = w[w[:, 0] < 0], w[w[:, 0] > 0]; print("   y %.1f" % y, "gauche x min %.2f max %.2f" % (-a[:, 0].max() / 25.4, -a[:, 0].min() / 25.4) if len(a) else "", "droite x min %.2f max %.2f" % (b[:, 0].min() / 25.4, b[:, 0].max() / 25.4) if len(b) else "")
print("fini", flush=True)
