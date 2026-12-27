# -*- coding: utf-8 -*-
"""bout d'aile : vis a coupelle en vraie croix (rondelle a une pente, tete a 9 cotes), jonc de la cloison sans points en trop. Les optiques, les diodes et le cadre gardent tout leur detail : l'oeil s'en approche a 30 cm."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
F = R + "/aile/pieces_aile_saumon.py"
change(F, neufs={"coupelle": '''def coupelle(n=14, k=1.0, m=9):
    """rondelle cuvette (14,5 mm) affleurante et sa vis cruciforme, acier brun sombre [M] N2PD, N960DH ; k : echelle"""
    r = revolution([(.002, .285 * k), (.013, .268 * k), (.0105, .182 * k)] if n > 12 else [(.003, .285 * k), (.0115, .182 * k)], n, "acier_sombre"); r.sens = True; return r + RB.tete_croix(.36 * k, "acier_sombre", .0175, m, -.006)
'''}, textes=[
('jonc = balaye([tuple(x) for x in dans_cloison(c[:, 0], c[:, 1])], .075, 6, "joint_noir")', 'jonc = balaye([tuple(x) for x in dans_cloison(*np.concatenate([c[:-1:2], c[-1:]]).T)], .075, 6, "joint_noir")'),
('T.seme(coupelle(14, 1.0, 10), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(14, 1.2, 10),', 'T.seme(coupelle(12, 1.0, 8), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(14, 1.2, 9),'),
], essai=essai)
