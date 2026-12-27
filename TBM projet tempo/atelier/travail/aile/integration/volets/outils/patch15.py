# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain\n    return p\n', 'T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain\n    p.sens = True; return p      # coupelles et cordons sont des nappes ouvertes : elles gardent leur sens (celles du flanc cote fuselage etaient retournees, donc retirees comme cachees)\n'),
    ('rev([(.10, 8.2), (.95, 4.4)], 12, "cadmium_jaune")', 'rev([(.10, 8.2), (.95, 4.4)], 10, "cadmium_jaune")'),
    ('        for a in (0, 180): p = p + blo([polaire(21, a + u) for u in (-32, -11, 11, 32)] + [polaire(10.5, a + u) for u in (32, -32)], 2.6, 13, 0, CR).T(F)\n', ''),
    ('    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.8, 4.2), (3.8, 0)], 6, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))\n', ''),
])
patch("pieces_aile_volet.py", [
    ('b0, b1 = SU.bas(s, t0) + .1, SU.bas(s, t1) + .1; e = min(1.2, .3 * (SU.haut(s, t0) - b0)); A.append([(s, b0, t0), (s, b1, t1), (s, b1 + e, t1), (s, b0 + e, t0)])',
     'z = SU.s_bf(t1) - 2.0 if s == s1 else s; b0, b1 = SU.bas(s, t0) + .1, SU.bas(z, t1) + .1; e, g = min(1.2, .3 * (SU.haut(s, t0) - b0)), min(1.2, .3 * (SU.haut(z, t1) - b1)); A.append([(s, b0, t0), (z, b1, t1), (z, b1 + g, t1), (s, b0 + e, t0)])'),
])
