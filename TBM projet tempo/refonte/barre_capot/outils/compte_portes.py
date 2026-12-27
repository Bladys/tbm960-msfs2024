# -*- coding: utf-8 -*-
"""bl compte_portes.py -- : triangles de mes pieces du capot, a leur source."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src"))
import bpy, geo; geo.SENS_SUIT = True
import pieces_capot as P, pieces_bati as B
t = lambda q: sum(len(x) - 2 for x in q.f)
print("coupelle", t(P.coupelle_event(1)))
for c in (1, -1):
    for n in ("dedans_porte", "feuille_charniere", "crochet_bas", "raidisseurs", "ferrures_tirant", "vis_porte"):
        if hasattr(P, n): q = getattr(P, n)(c); q = q if isinstance(q, tuple) else (q,); print(c, n, [t(x) for x in q])
    q = P.tirant_porte(c); print(c, "tirant_porte", [t(x) for x in q if isinstance(x, geo.Piece)])
print("cadre_joints", [t(x) for x in P.cadre_joints()]); print("bati_moteur", [t(x) for x in B.bati_moteur()]); q = B.rubans_bati(); print("rubans_bati", [t(x) for x in (q if isinstance(q, tuple) else (q,))])
