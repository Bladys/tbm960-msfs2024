"""le premier rang du cone tombe-t-il sur les sommets du bord arriere de la peau ?"""
import sys, os; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(ICI, "..", "src", "fuselage"), os.path.join(ICI, "factice")): sys.path.insert(0, p)
import numpy as np, pieces_fus_empennage as E, pieces_fus_peau as PP, cotes_fuselage as F, surface_fuselage as S, maille_peau as MP
a = E.anneau_peau(); b = np.asarray(PP.bord_transversal(F.A_QUEUE)); print("a", E.A_CONE, F.A_QUEUE, len(a), len(b)); A = S.point(a, E.A_CONE); B = MP.surface(np.r_[-b[::-1], b[1:]] if b.min() >= 0 else b, np.full(2 * len(b) - 1 if b.min() >= 0 else len(b), F.A_QUEUE))
d = np.linalg.norm(A[:, None] - B[None], axis=2); print("ecart au sommet le plus proche : max %.5f po, moyen %.5f" % (d.min(1).max(), d.min(1).mean()), " et dans l'autre sens : max %.5f" % d.min(0).max())
