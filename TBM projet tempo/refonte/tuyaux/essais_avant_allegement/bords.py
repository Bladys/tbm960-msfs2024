import sys; sys.dont_write_bytecode = True
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; sys.path[:0] = [B + "tuyaux/banc/avion/src"]; sys.path.append(B + "tuyaux/essais"); c = list(sys.path); import atelier; sys.path[:] = c
for m in [k for k in sys.modules if k == "pieces_alentour"]: del sys.modules[m]
import pieces_alentour as P, numpy as np
src = open(P.__file__, encoding="utf-8").read(); a = "    vus, F, UV, M, u0 = set()"; i = src.index("def _sans_bord("); j = src.index("def _fermees("); t = src[i:j]
t = t.replace(a, "    for k, b in enumerate(B):\n        if b['r'] > .25: print('  bord', k, 'n', len(b['c']), 'r %.2f' % b['r'], 'centre', (np.round(b['g'], 2)).tolist(), 'normale', np.round(b['n'], 1).tolist(), 'ecart au plan %.2f' % np.abs((V[b['c']] - b['g']) @ b['n']).max(), b['m'])\n" + a)
exec(t, P.__dict__); f = P._sans_bord
for n in ("plenum", "colliers_prelevement", "radiateur_huile", "climatisation_droite", "equipements_prise", "durites"): print(n); g = getattr(P, n); g.__globals__["_sans_bord"] = f; g()
