# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_volet.py", [
    ('+ [120, 142, 170, 205, 240, 285, 330, 375, 415, s1]:', '+ [x for x in (120, 142, 170, 205, 240, 285, 330, 360) if x < s1 - 8] + [s1]:      # jamais de station derriere le bord de fuite'),
])
