# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    # palier 3 : tout le bas passe au-dessus du pied du mat du pitot (8,3 mm au-dessus de la peau, X -24 a 29)
    ('.44 if j == 2 and -26 < X < -3 else .19))', '.40 if j == 2 and X > -26 else .19))'),
    ('[(-27, bas(-27, -99), 1), (-25, bas(-25, -99), 3), (-4, bas(-4, -99), 3), (-2, bas(-2, -99), 1)] if j == 2 else [])', '[(-27.5, bas(-27.5, -99), 1), (-25.5, bas(-25.5, -99), 2)] if j == 2 else [])'),
    # chape basse du rail externe : sous les cables de l'aileron (s -210, h 262)
    ('(-201.5, 211), (-202, 222), (-198, 238), (-204, 258), (-232.8, 276)]', '(-201.5, 211), (-202, 222), (-198, 238), (-201, 247), (-214, 252), (-232.8, 262)]'),
    ('fin="fuselage_ext", ch=.3), .9); o = np.array([1, 0, 0]);', 'fin="fuselage_ext", ch=.3), 1.2); o = np.array([1, 0, 0]);'),
    # pieces enfermees dans le fuselage : cotes en moins
    ('n=8 if i == 0 else 12, r=19.8 if i == 1 else 21.5)', 'n=6 if i == 0 else 12, r=19.8 if i == 1 else 21.5)'),
    ('n=8 if i == 0 else 12, r=10.6 if i == 4 else 21.5)', 'n=6 if i == 0 else 12, r=10.6 if i == 4 else 21.5)'),
    ('10 if i == 0 else 16, "bielle_alu")', '8 if i == 0 else 16, "bielle_alu")'),
    ('    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.4, 4.2), (3.8, 3.6), (3.8, 0)], 8, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))\n', '    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.8, 4.2), (3.8, 0)], 6, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))\n'),
    ('+ rev([(-1, 0), (-1, 5.5), (.6, 5.5), (.6, 0)], 12, "vis_noire").T(M @ FO.repere((-34 * K, 56 * K, 46 * K), (0, 1, 0)))', '+ rev([(-1, 0), (-1, 5.5), (.6, 5.5), (.6, 0)], 8, "vis_noire").T(M @ FO.repere((-34 * K, 56 * K, 46 * K), (0, 1, 0)))'),
])
