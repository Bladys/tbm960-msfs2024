from atelier import *
import neuf1 as N, inspect
suivi = []
def espion(nom):
    f = getattr(N, nom)
    def g(*a, **k):
        r = f(*a, **k); l = inspect.stack()[1].lineno; suivi.append((l, nom, compte(r))); return r
    return g
for n in ("_coque", "_tour", "_collier_v", "_rotule_haute", "feuillard", "aux"): setattr(N, n, espion(n))
t = N.tubes_prelevement(); a = list(suivi); suivi.clear(); c = N.colliers_prelevement(); b = list(suivi)
L = open(MOI + "essais/neuf1.py", encoding="utf-8").read().split("\n")
for S in (a, b):
    print("-----", sum(x[2] for x in S))
    for l, n, k in S: print(l, n, k, L[l - 1].strip()[:90])
