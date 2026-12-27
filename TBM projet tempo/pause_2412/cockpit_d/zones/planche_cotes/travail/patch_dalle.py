# -*- coding: utf-8 -*-
import os
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/familles.py"
s = open(F, encoding="utf-8").read()
q = "def anneau(l, h, r, k, cx=0., cy=0.):"; assert s.count(q) == 1
s = s.replace(q, '''def dalle(c, trous, e, ch, fin, z, haut=False, double=False):
    """Tole fermee des deux cotes. double : dos chanfreine comme le devant ; sinon dos plat a vif, jamais vu de pres."""
    if double:
        a = tole(c, trous, e / 2, ch, 0, fin, z=z, haut=haut); m = lambda q_: [(-x, y) for x, y in q_]; b = tole(m(c), [m(t) for t in trous], e / 2, ch, 0, fin, z=0, haut=haut).T(rot("Y", 180)).T(tra(0, 0, z - e)); b.uv = [[(u + 20000, v) for u, v in f] for f in b.uv]; return a + b
    p = tole(c, trous, e, ch, 0, fin, z=z, haut=haut); sens = lambda q_, s_: [tuple(x) for x in (q_ if (aire(q_) > 0) == (s_ > 0) else q_[::-1])]; d = PL.sans_filets(tole_([(-x, y) for x, y in c], [[(-x, y) for x, y in t] for t in trous], .01, 0, 0, fin, z=0)); g = [i for i, f in enumerate(d.f) if all(abs(d.v[j][2]) < 1e-6 for j in f)]; r = Piece(); r.v, r.f, r.uv, r.m = d.v, [d.f[i] for i in g], [[(u + 20000, v) for u, v in d.uv[i]] for i in g], [fin] * len(g)
    from formes import propre
    return p + propre(r).T(rot("Y", 180)).T(tra(0, 0, z - e))


''' + q)
x0 = "p = tole(c, [f], e, .4, 0, fin, z=z, dos=True, haut=haut)"; assert s.count(x0) == 1; s = s.replace(x0, "p = dalle(c, [f], e, .4, fin, z, haut)")
x1 = "b = tole(pr, (), o1 - o0, .3, 0, fin, z=(o1 - o0) / 2, dos=True, haut=haut)"; assert s.count(x1) == 1; s = s.replace(x1, "b = dalle(pr, (), o1 - o0, .3, fin, (o1 - o0) / 2, haut, True)")
x2 = "return tole(c, [t], e, 1.0 if not haut else 1.2, 0, \"plastique_gris\", z=h, dos=True, haut=haut)"; assert s.count(x2) == 1; s = s.replace(x2, "return dalle(c, [t], e, 1.0 if not haut else 1.2, \"plastique_gris\", h, haut)")
x3 = "pat = lambda k: coussin(6.4, 2.6, .5, [(0, 0), (0, zh - 2.3), (.5, zh - 1.8)], k, \"noir_satin\", cy=yh + .3)"; assert s.count(x3) == 1; s = s.replace(x3, "pat = lambda k: coussin(6.4, 2.2, .5, [(0, 0), (0, zh - 2.3), (.5, zh - 1.8)], k, \"noir_satin\", cy=yh)")
open(F + ".neuf", "w", encoding="utf-8").write(s); os.replace(F + ".neuf", F); print("ok"); print(s.count("dos=True"))
