"""profil.py <fonction> ... : triangles par aide et par ligne appelante, dans chaque piece"""
import sys, os
sys.argv = [sys.argv[0]] + sys.argv[1:]
L = sys.argv[1:]; sys.argv = sys.argv[:1]
from base_cm import *
from collections import defaultdict
import inspect
tri = lambda p: sum(len(f) - 2 for f in p.f)
Piece = PM.Piece; CP = defaultdict(lambda: [0, 0]); PILE = [0]
def enrobe(mod, nom, f):
    def g(*a, **k):
        PILE[0] += 1
        try: r = f(*a, **k)
        finally: PILE[0] -= 1
        q = r if isinstance(r, tuple) else (r,)
        n = sum(tri(p) for p in q if isinstance(p, Piece))
        if n:
            fr = sys._getframe(1)
            while fr.f_code.co_name in ("g", "<lambda>", "<listcomp>", "<genexpr>") : fr = fr.f_back
            if fr.f_code.co_name in CIBLE: c = CP[(fr.f_code.co_name, fr.f_lineno, nom)]; c[0] += 1; c[1] += n
        return r
    return g
CIBLE = set(x for q in L for x in q.split(':'))
for mod in (PM, PA):
    for n, f in list(vars(mod).items()):
        if callable(f) and not isinstance(f, type) and n not in CIBLE and not n.startswith("__") and n not in ("norme", "repere", "allege", "souple", "au_long", "longueur"):
            try: setattr(mod, n, enrobe(mod, n, f))
            except Exception: pass
for q in L:
    q = q.split(':')[0]; CP.clear(); m = PM if hasattr(PM, q) else PA; r = getattr(m, q)(); r = r if isinstance(r, tuple) else (r,); print("==", q, [tri(p) for p in r if isinstance(p, Piece)])
    src = inspect.getsource(m).split("\n")
    for (f, l, n), (c, t) in sorted(CP.items(), key=lambda x: -x[1][1])[:26]: print("  %5d tri %3d x %-14s l.%d %s" % (t, c, n, l, src[l - 1].strip()[:110]))
