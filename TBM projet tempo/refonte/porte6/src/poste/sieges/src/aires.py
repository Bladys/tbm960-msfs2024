# -*- coding: utf-8 -*-
"""aires.py : quels ilots prennent la place dans la texture (aire x densite au carre)."""
import sys, io, contextlib, re; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import construire as K, rangement as RG; K.finitions(); U = RG.uniques(K.tous())
S = {}
for il, (t, d) in U.items():
    a = RG.forme(t, 4.0 * d)[0].sum(); k = re.sub(r"#.*$|_?\d+$", "", il); s = S.setdefault(k, [0, 0, d]); s[0] += a; s[1] += 1
for k, s in sorted(S.items(), key=lambda x: -x[1][0])[:44]: print("%-28s %5.2f %%  %3d ilots  densite %.2f" % (k, 100 * s[0] / 1024 ** 2, s[1], s[2]))
print("a 4 px/mm, marges comprises : %.1f %% de la texture" % (100 * sum(s[0] for s in S.values()) / 1024 ** 2))
