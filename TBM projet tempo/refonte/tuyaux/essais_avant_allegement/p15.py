from atelier import *
import neuf3 as N, collections
D = collections.Counter(); noms = ("_coque", "_silicone", "_manche", "_anneau", "_embase", "_collier_vis", "_collier_ferme", "_annelee", "_spirale", "ligature")
pile = []
def suit(n, f):
    def g(*a, **k):
        pile.append(n); q = f(*a, **k); pile.pop(); p = q[0] if isinstance(q, tuple) else q
        if not pile: D[n + " " + str([x for x in a if isinstance(x, str)] or k.get("fin", ""))] += compte(p)
        return q
    return g
for n in noms: setattr(N, n, suit(n, getattr(N, n)))
for f in (N.gaines_avant, N.gaines_fluides):
    D.clear(); q = f(); print(f.__name__, [compte(x) for x in q]); [print("   ", k, v) for k, v in D.most_common(16)]
