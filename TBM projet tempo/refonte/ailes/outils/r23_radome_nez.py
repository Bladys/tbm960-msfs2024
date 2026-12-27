# -*- coding: utf-8 -*-
"""radome : anneaux places a ecart a la corde constant (.22 mm au plus, 5 degres au plus) au lieu d'un angle constant : la silhouette ne montre plus de pans a 30 cm (vue p_radar de l'essai 2) ; soixante cotes comme avant.
bande de caoutchouc du nez de volet : sections tous les 200 mm au lieu de 680, le nez est releve pres du chariot interieur."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_equipement.py", textes=[
("# --- radome : génératrice (abscisse curviligne depuis le plan des vis) ; 24 anneaux entre lesquels la pente tourne chaque fois de 3,75 deg : serrés au nez, larges au raccord, la silhouette ne montre aucun pan\n_b = np.r_[np.arctan(11.1 / RR * np.tan(np.linspace(0, PI / 2, 17)[:-1])), PI / 2]; ",
"""# --- radome : génératrice (abscisse curviligne depuis le plan des vis) ; anneaux placés pour un écart à la corde de .22 mm au plus et une pente qui tourne de 5 deg au plus : la silhouette ne montre aucun pan
def _anneaux(e=.0087, pas=5.0):
    q = np.linspace(0, PI / 2, 2001); r = (11.1 * RR) ** 2 / np.hypot(11.1 * np.sin(q), RR * np.cos(q)) ** 3; s = np.r_[0, np.cumsum(1 / np.minimum(np.radians(pas), np.sqrt(8 * e / (r[1:] + r[:-1]) * 2)) * np.diff(q))]; return np.interp(np.linspace(0, s[-1], int(np.ceil(s[-1])) + 1), s, q)
_b = np.r_[np.arctan(11.1 / RR * np.tan(_anneaux()[:-1])), PI / 2]; """),
], essai=essai)
change(R + "/aile/pieces_aile_volet.py", textes=[('"joint_caoutchouc", 3, 6) for a, b in', '"joint_caoutchouc", 8, 4) for a, b in')], essai=essai)
