# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("""def anneau_brise(p, n, R, r=.036, m=18): return G.tore(0, R, r, m, 5, "inox_poli")""","""def anneau_brise(p, n, R, r=.036, m=14): return G.tore(0, R, r, m, 4, "inox_poli")"""),
("""p = balaye(P, .40, 10, ga)
""","""p = balaye(P, .40, 8, ga)
"""),
("""def fiche(r, n=10):""","""def fiche(r, n=9):"""),
("""fiche(.50, 12).T(repere((X0, Y0, A_AV)""","""fiche(.50, 10).T(repere((X0, Y0, A_AV)"""),
])
