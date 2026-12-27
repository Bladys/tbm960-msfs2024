# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""Z_PR = B.norme(np.array([.60, -.78, .20]));""","""Z_PR = B.norme(np.array([.60, -.78, .10]));"""),
("""et retrouvee sur F-HAHF ; corps penche vers l'avant, 12 degres sur LVYd, 15 a 25 sur F-HAHF [M]""","""et retrouvee sur F-HAHF (a .1 pres) ; inclinaison calee sur LVYd : embouchure, patte blanche et capuchon du chargeur [M]"""),
("""    M = R_PR @ tra(0, 0, 2.05) @ G.rot("X", -10) @ tra(0, 0, -2.05); n = 26;""","""    M = R_PR @ tra(0, 0, 2.05) @ G.rot("X", -14) @ tra(0, 0, -2.05); n = 22;"""),
("""(51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], 2.4))""","""(51.0, -52.7, -48.2), (63.0, -52.7, -45.5)], 3.6))"""),
("""q = balaye(P + .285 * s, .275, 9, "silicone_orange") + balaye(P - .285 * s, .275, 9, "silicone_orange")""","""q = balaye(P + .285 * s, .275, 7, "silicone_orange") + balaye(P - .285 * s, .275, 7, "silicone_orange")"""),
("""(X0, Y0, -78.15), (X0, Y0, A_AV - 1.80)], 1.5))""","""(X0, Y0, -78.15), (X0, Y0, A_AV - 1.80)], 2.0))"""),
])
