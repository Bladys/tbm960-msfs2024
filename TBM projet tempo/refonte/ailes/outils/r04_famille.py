# -*- coding: utf-8 -*-
"""famille.py, mes lignes : niveaux des bandes de tole ; plus de disque lointain pour les plaques de visite, qui font maintenant partie de la peau."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remplace import remplace
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv
s = open(A + "/famille.py", encoding="utf-8").read(); i = s.index("def _plaques_loin(radar):"); j = s.index("def _tube(c, axe, r, l0, l1, n3=9, n4=6):")
remplace(A + "/famille.py", [
(s[i:j], ""),
(', "AILE_PLAQUES": _plaques_loin(False), "AILE_PLAQUES_D": _plaques_loin(True), "AILE_PEAU_RADAR": _plaques_loin(True)}', '}'),
('REGLAGES = ((("ETIQUETTE_LOGO_WINGLET",), dict(loin=4)),', 'REGLAGES = ((("TOLE_",), dict(_SANS, part1=1.0, niv=2)), (("ETIQUETTE_LOGO_WINGLET",), dict(loin=4)),'),
('(("AILE_VIS_BOUDIN", "AILE_PLAQUES_VIS"), dict(_SANS, part1=.34, niv=2)),', '(("AILE_VIS_BOUDIN",), dict(_SANS, part1=.34, niv=2)),'),
('"AILE_BA_", "AILE_VIS", "AILE_TRAPPE", "AILE_PLAQUES", "AILE_PEAU_RADAR", "AILE_BORD_TRAIN"', '"AILE_BA_", "AILE_VIS", "TOLE_", "AILE_BORD_TRAIN"'),
], essai)
