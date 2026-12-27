# -*- coding: utf-8 -*-
"""surfaces.py : ou va la texture. Surface depliee (cm2, ponderee par la densite) par noeud et par finition."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
CN.HAUTES = False; CN.construit(); X = {}
for o in ES.OBJ:
    if o.get("copie") or o.ou != "BAS": continue
    p = o.piece; d = float(o.get("densite", 1)); s = {}
    for f, m in zip(p.f, p.m):
        if m.startswith("CKP"): continue
        q = p.v[list(f)]; a = np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) / 2 / 100; s[m] = s.get(m, 0) + a
    X[o.name] = (sum(s.values()) * d * d, d, {k: round(v, 1) for k, v in sorted(s.items(), key=lambda t: -t[1])})
t = sum(v[0] for v in X.values()); print("total pondere %.0f cm2 ; 8 px/mm demande %.0f %% de la feuille" % (t, t * 100 * 64 / 4096 ** 2 * 100))
for k, v in sorted(X.items(), key=lambda z: -z[1][0])[:22]: print("%-20s %7.1f  x%.2f  %s" % (k, *v))
