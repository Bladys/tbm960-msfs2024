import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "mouv_aile_gauchissement.py", [
('    """boulon jaune d\'or, 14,5 mm sous la peau [M]"""\n    a = -178.40; return P3(x, G.y_bas(x, a) - mm(14.5), a)',
 '    """boulon jaune d\'or, 15 mm sous la peau : 14,5 mesures [M], un demi-millimetre de plus pour que la tige passe sous le bord avant du compensateur a +14 deg"""\n    a = -178.40; return P3(x, G.y_bas(x, a) - mm(15.0), a)'),
('return _repere_tige(B1, g) @ np.linalg.inv(_repere_tige(B0, g))', 'return _repere_tige(B1, g, DIR_TAB) @ np.linalg.inv(_repere_tige(B0, g, DIR_TAB))      # le boulon reste parallele a la charniere du compensateur'),
])
applique(FD + "pieces_aile_gauchissement.py", [
('M = K._repere_tige(K.BOULONS[i], K.GUIDES[i], (1, 0, 0)); e = .075; o = somme([bloc(enveloppe([(0, 0, .205), (.56, 0, .165)], 12)', 'M = K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB); e = .075; o = somme([bloc(enveloppe([(0, 0, .205), (.46, 0, .140)], 12)'),
('p = o + bloc(rect(.39, .33, .06), .47, .68, .03, "acier_usine", bas=.03) + tige(.62, 1.95, .078, 10,', 'p = o + bloc(rect(.39, .28, .06), .44, .61, .03, "acier_usine", bas=.03) + tige(.56, 1.95, .072, 10,'),
('p = p + boulon(.19, -.20, .20, "or_verin", ht=.11).T(repere(K.BOULONS[i], (1, 0, 0) if i else (-1, 0, 0), (0, 0, 1)))', 'p = p + boulon(.19, -.20, .20, "or_verin", ht=.11).T(repere(K.BOULONS[i], K.DIR_TAB if i else -K.DIR_TAB, (0, 0, 1)))'),
])
applique(FD + "pieces_aile_peau.py", [
('+ np.array([av, .4, -.06])], (-1, 1, 0)))', '+ np.array([av, .4, -.02])], (-1, 1, 0)))'),
])
