# -*- coding: utf-8 -*-
"""Liste les noeuds a maillage d'une piece : triangles, matiere, boite, animations."""
import sys, numpy as np
sys.path.insert(0, "avion/src"); from gltf_np import Modele
f = sys.argv[1]; m = Modele(f); motifs = sys.argv[2:]
tot = 0
for n, k, ma, X, I in m.morceaux():
    tot += len(I)
    if motifs and not any(q in n for q in motifs): continue
    a, b = X.min(0), X.max(0); print("%-34s %6d t  %-26s x %7.3f %7.3f  y %7.3f %7.3f  z %7.3f %7.3f" % (n[:34], len(I), ma.get("name", "")[:26], a[0], b[0], a[1], b[1], a[2], b[2]))
print("total", tot, "| animations", [a["name"] for a in m.j.get("animations", [])][:80])
