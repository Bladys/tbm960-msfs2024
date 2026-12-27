# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("mouv_aile_mecavolet.py", [
    ('gousset=coins([(-108, 239.6, 8), (-62, 233.6, 8)] + arc(R_C - 19.5, -8.6, -8.5) + [(-46, 246, 8), (-89, 266, 12), (-104, 262.5, 9)])', 'gousset=coins([(-108, 239.6, 8), (-62, 233.6, 8), (-45, 246.5, 7), (-89, 266, 12), (-104, 262.5, 9)])'),
    ('[(1.5, 295.0, 4.0), (-60, 307.6, 5), (-69, 300, 5)]', '[(-1.0, 295.4, 5.0), (-60, 307.6, 5), (-69, 300, 5)]')])
