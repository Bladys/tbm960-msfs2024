# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""    n = 9; en, dn, rn = K.NOEUD;""","""    n = 20; en, dn, rn = K.NOEUD;"""),
("""l = float(np.linalg.norm(b - a)) - .010; p += revolution([(0, 0), (0, rn - .005), (.005, rn), (l - .005, rn), (l, rn - .005), (l, 0)], 12, "fuselage_ext").T(repere(a + .005 * u, u, (1, 0, 0)))""",
"""l = float(np.linalg.norm(b - a)) - .010; p += revolution([(0, 0), (0, rn), (l, rn), (l, 0)], 10, "fuselage_ext").T(repere(a + .005 * u, u, (1, 0, 0)))"""),
("""Charnière à piano de la porte du coffre : neuf nœuds sur une broche, au ras de la peau", "[M] place, longueur et largeur : F-HAHF, N330KT ; [E] nombre de nœuds\"""",
"""Charnière à piano de la porte du coffre : vingt nœuds sur une broche, au ras de la peau", "[M] place, longueur et largeur : F-HAHF, N330KT ; pas des nœuds, un demi-pouce : LVYd\""""),
("""vi = tige(.05, .13, .10, 8, "visserie", .02);""","""vi = VIS6(.10, .05, .13);"""),
])
