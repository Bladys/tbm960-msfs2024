# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_volet.py", [
    ('k = [(s, t) for s, t, _, _ in coin_i(16, 1.8)[1:] if s <= SI + 50 and t < T0["I"] - 11.5]; g = lambda s: q[1] + (D[-1][1] - q[1]) * (s - q[0]) / (D[-1][0] - q[0]); pied =', 'g = lambda s: q[1] + (D[-1][1] - q[1]) * (s - q[0]) / (D[-1][0] - q[0]); k = [(s, t) for s, t, _, _ in coin_i(16, 1.8)[1:] if s <= SI + 50 and g(s) + 2.0 < t < T0["I"] - 11.5]; pied ='),
    ('mur([(q[0] - 1.5, g(q[0] - 1.5) + 1.0)] + k, 2.4,', 'mur([(k[0][0] + 3.0, g(k[0][0] + 3.0) + .2)] + k, 2.4,'),
])
